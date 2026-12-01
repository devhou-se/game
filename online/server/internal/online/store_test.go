package online

import (
	"encoding/json"
	"errors"
	"os"
	"sync"
	"testing"
	"time"
)

// stores runs f on the memory store and on Postgres at TEST_DATABASE_URL when
// it is set (its tables are emptied: use a throwaway database).
func stores(t *testing.T, f func(t *testing.T, s Store)) {
	t.Run("memory", func(t *testing.T) { f(t, NewMemStore()) })
	t.Run("postgres", func(t *testing.T) { f(t, testPG(t)) })
}

func testPG(t *testing.T) *PGStore {
	t.Helper()
	u := os.Getenv("TEST_DATABASE_URL")
	if u == "" {
		t.Skip("TEST_DATABASE_URL is not set")
	}
	s, err := OpenPGStore(bg(), u)
	if err != nil {
		t.Fatalf("TEST_DATABASE_URL: %v", err)
	}
	t.Cleanup(s.Close)
	if _, err := s.pool.Exec(bg(), `TRUNCATE users, bans CASCADE`); err != nil {
		t.Fatal(err)
	}
	return s
}

func TestPGMigrations(t *testing.T) {
	s := testPG(t)
	// Applying again, from two servers at once, changes nothing.
	var wg sync.WaitGroup
	errs := make([]error, 3)
	for i := range errs {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			errs[i] = s.Migrate(bg())
		}(i)
	}
	wg.Wait()
	for _, err := range errs {
		if err != nil {
			t.Fatal(err)
		}
	}
	migs, _ := loadMigrations()
	var n, max int
	if err := s.pool.QueryRow(bg(), `SELECT count(*), max(version) FROM schema_migrations`).Scan(&n, &max); err != nil {
		t.Fatal(err)
	}
	if n != len(migs) || max != migs[len(migs)-1].version {
		t.Fatalf("schema_migrations has %d rows up to %d; %d migrations", n, max, len(migs))
	}
	for _, table := range []string{"users", "sessions", "saves", "save_writes", "bans", "hides", "place_entries"} {
		var ok bool
		if err := s.pool.QueryRow(bg(), `SELECT to_regclass($1) IS NOT NULL`, table).Scan(&ok); err != nil || !ok {
			t.Errorf("no table %s (%v)", table, err)
		}
	}
}

func TestMigrationFiles(t *testing.T) {
	migs, err := loadMigrations()
	if err != nil {
		t.Fatal(err)
	}
	for i, m := range migs {
		if m.version != i+1 {
			t.Fatalf("migration %s is not number %d", m.name, i+1)
		}
	}
}

func TestStore(t *testing.T) {
	stores(t, func(t *testing.T, s Store) {
		if err := s.Ping(bg()); err != nil {
			t.Fatal(err)
		}
		u := User{ID: 583231, Login: "octocat", Name: "The Octocat", AvatarURL: "https://a/583231"}
		if err := s.UpsertUser(bg(), u); err != nil {
			t.Fatal(err)
		}
		u.Login = "octocat2"
		if err := s.UpsertUser(bg(), u); err != nil {
			t.Fatal(err)
		}

		// Sessions.
		hash := HashToken("token")
		exp := time.Now().Add(time.Hour).Truncate(time.Microsecond)
		if err := s.CreateSession(bg(), hash, u.ID, exp); err != nil {
			t.Fatal(err)
		}
		got, err := s.GetSession(bg(), hash)
		if err != nil || got.User != u || !got.Expires.Equal(exp) {
			t.Fatalf("session %+v %v", got, err)
		}
		old := HashToken("old")
		if err := s.CreateSession(bg(), old, u.ID, time.Now().Add(-time.Second)); err != nil {
			t.Fatal(err)
		}
		if _, err := s.GetSession(bg(), old); !errors.Is(err, ErrNotFound) {
			t.Fatalf("expired session: %v", err)
		}
		if _, err := s.GetSession(bg(), HashToken("nobody")); !errors.Is(err, ErrNotFound) {
			t.Fatalf("unknown session: %v", err)
		}
		if err := s.Cleanup(bg()); err != nil {
			t.Fatal(err)
		}
		if err := s.DeleteSession(bg(), hash); err != nil {
			t.Fatal(err)
		}
		if _, err := s.GetSession(bg(), hash); !errors.Is(err, ErrNotFound) {
			t.Fatalf("deleted session: %v", err)
		}

		// Parts.
		parts, err := s.LoadParts(bg(), u.ID)
		if err != nil || len(parts) != 0 {
			t.Fatalf("parts %v %v", parts, err)
		}
		w := func(part, wid string, base, ts int64, data string) WriteResult {
			t.Helper()
			res, err := s.WritePart(bg(), Write{UserID: u.ID, Part: part, WID: wid, Base: base, TS: ts, Data: json.RawMessage(data)})
			if err != nil {
				t.Fatalf("write %s %s: %v", part, wid, err)
			}
			return res
		}
		if r := w("shop", "a", 0, 100, `{"money": 5000, "items": {"onigiri": 2}}`); r.Rev != 1 || r.Conflict || r.Replayed {
			t.Fatalf("create %+v", r)
		}
		if r := w("shop", "b", 1, 200, `{"money":4000}`); r.Rev != 2 || r.Conflict {
			t.Fatalf("update %+v", r)
		}
		r := w("shop", "c", 1, 300, `{"money":1}`)
		if !r.Conflict || r.Current.Rev != 2 || r.Current.TS != 200 || string(r.Current.Data) != `{"money": 4000}` && string(r.Current.Data) != `{"money":4000}` {
			t.Fatalf("stale %+v", r)
		}
		if r := w("shop", "d", 0, 300, `{}`); !r.Conflict || r.Current.Rev != 2 {
			t.Fatalf("base 0 on a stored part %+v", r)
		}
		if r := w("painted", "e", 3, 1, `{}`); !r.Conflict || r.Current.Rev != 0 || r.Current.Data != nil {
			t.Fatalf("base on a missing part %+v", r)
		}
		// Resent writes answer their first rev.
		if r := w("shop", "a", 0, 100, `{"money":5000}`); r.Rev != 1 || !r.Replayed || r.Conflict {
			t.Fatalf("resent a %+v", r)
		}
		if r := w("shop", "b", 1, 200, `{"money":4000}`); r.Rev != 2 || !r.Replayed {
			t.Fatalf("resent b %+v", r)
		}
		// A refused write is not remembered: its wid can still land.
		if r := w("shop", "c", 2, 300, `{"money":3}`); r.Rev != 3 || r.Replayed {
			t.Fatalf("c after its conflict %+v", r)
		}
		parts, _ = s.LoadParts(bg(), u.ID)
		var data map[string]any
		_ = json.Unmarshal(parts["shop"].Data, &data)
		if len(parts) != 1 || parts["shop"].Rev != 3 || parts["shop"].TS != 300 || data["money"] != 3.0 {
			t.Fatalf("parts %+v", parts)
		}

		// At most MaxParts.
		for i := 1; i < MaxParts; i++ {
			w("p"+string(rune('a'+i)), "x", 0, 1, `1`)
		}
		if _, err := s.WritePart(bg(), Write{UserID: u.ID, Part: "ninth", WID: "x", TS: 1, Data: json.RawMessage(`1`)}); !errors.Is(err, ErrTooManyParts) {
			t.Fatalf("ninth part: %v", err)
		}
		if r := w("shop", "f", 3, 400, `{}`); r.Rev != 4 {
			t.Fatalf("update at the limit %+v", r)
		}
		if _, err := s.WritePart(bg(), Write{UserID: 999, Part: "shop", WID: "x", TS: 1, Data: json.RawMessage(`1`)}); err == nil {
			t.Fatal("a write for an unknown user")
		}
	})
}

func TestPGConcurrentWrites(t *testing.T) {
	s := testPG(t)
	u := User{ID: 1, Login: "a"}
	if err := s.UpsertUser(bg(), u); err != nil {
		t.Fatal(err)
	}
	const n = 12
	results := make([]WriteResult, n)
	errs := make([]error, n)
	var wg sync.WaitGroup
	for i := 0; i < n; i++ {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			results[i], errs[i] = s.WritePart(bg(), Write{UserID: u.ID, Part: "shop", WID: RandomToken(8), Base: 0, TS: int64(i), Data: json.RawMessage(`{}`)})
		}(i)
	}
	wg.Wait()
	won := 0
	for i := range results {
		if errs[i] != nil {
			t.Fatal(errs[i])
		}
		if !results[i].Conflict {
			won++
		}
	}
	if won != 1 {
		t.Fatalf("%d of %d creates won", won, n)
	}
	// Two different new parts at the limit: only one fits.
	for i := 1; i < MaxParts-1; i++ {
		if _, err := s.WritePart(bg(), Write{UserID: u.ID, Part: "p" + string(rune('a'+i)), WID: "x", TS: 1, Data: json.RawMessage(`1`)}); err != nil {
			t.Fatal(err)
		}
	}
	for i := range errs {
		errs[i] = nil
	}
	for i := 0; i < 4; i++ {
		wg.Add(1)
		go func(i int) {
			defer wg.Done()
			_, errs[i] = s.WritePart(bg(), Write{UserID: u.ID, Part: "q" + string(rune('a'+i)), WID: "x", TS: 1, Data: json.RawMessage(`1`)})
		}(i)
	}
	wg.Wait()
	fit := 0
	for i := 0; i < 4; i++ {
		if errs[i] == nil {
			fit++
		} else if !errors.Is(errs[i], ErrTooManyParts) {
			t.Fatal(errs[i])
		}
	}
	if fit != 1 {
		t.Fatalf("%d new parts fit in one free place", fit)
	}
}

func TestPGRefusesWhatJSONBCannotKeep(t *testing.T) {
	s := testPG(t)
	if err := s.UpsertUser(bg(), User{ID: 1, Login: "a"}); err != nil {
		t.Fatal(err)
	}
	_, err := s.WritePart(bg(), Write{UserID: 1, Part: "shop", WID: "x", TS: 1, Data: json.RawMessage(`{"a":"\u0000"}`)})
	if !errors.Is(err, ErrBadData) {
		t.Fatalf("got %v", err)
	}
}

func TestPGCleanup(t *testing.T) {
	s := testPG(t)
	if err := s.UpsertUser(bg(), User{ID: 1, Login: "a"}); err != nil {
		t.Fatal(err)
	}
	_ = s.CreateSession(bg(), HashToken("old"), 1, time.Now().Add(-time.Minute))
	_ = s.CreateSession(bg(), HashToken("new"), 1, time.Now().Add(time.Hour))
	if _, err := s.WritePart(bg(), Write{UserID: 1, Part: "shop", WID: "old", TS: 1, Data: json.RawMessage(`1`)}); err != nil {
		t.Fatal(err)
	}
	if _, err := s.WritePart(bg(), Write{UserID: 1, Part: "shop", WID: "new", Base: 1, TS: 1, Data: json.RawMessage(`2`)}); err != nil {
		t.Fatal(err)
	}
	if _, err := s.pool.Exec(bg(), `UPDATE save_writes SET created_at = now() - interval '31 days' WHERE wid = 'old'`); err != nil {
		t.Fatal(err)
	}
	if err := s.Cleanup(bg()); err != nil {
		t.Fatal(err)
	}
	var sessions, writes int
	_ = s.pool.QueryRow(bg(), `SELECT count(*) FROM sessions`).Scan(&sessions)
	_ = s.pool.QueryRow(bg(), `SELECT count(*) FROM save_writes`).Scan(&writes)
	if sessions != 1 || writes != 1 {
		t.Fatalf("after cleanup: %d sessions, %d writes", sessions, writes)
	}
}

// TestRealBackends runs a sign-in and a few writes through the server on
// Postgres and Redis, when both are given.
func TestRealBackends(t *testing.T) {
	pg := testPG(t)
	rc := testRedis(t)
	e := newEnv(t, envOptions{store: pg, cache: rc})
	tok, user := e.signIn("octocat")
	rev := revOf(t, e.put(tok, "shop", putBody{WID: "w1", TS: 1, Data: json.RawMessage(`{"money":5000}`)}))
	wantStatus(t, e.put(tok, "shop", putBody{WID: "w2", Base: 0, TS: 2, Data: json.RawMessage(`{}`)}), 409)
	if rev2 := revOf(t, e.put(tok, "shop", putBody{WID: "w1", TS: 1, Data: json.RawMessage(`{"money":5000}`)})); rev2 != rev {
		t.Fatalf("resent rev %d", rev2)
	}
	st := e.state(tok)
	if st.User.ID != user.ID || st.Parts["shop"].Rev != 1 {
		t.Fatalf("state %+v", st)
	}
	parts, loaded, err := rc.GetSave(bg(), user.ID)
	if err != nil || !loaded || parts["shop"].Rev != 1 {
		t.Fatalf("cache %+v %v %v", parts, loaded, err)
	}
	wantStatus(t, e.do("DELETE", "/v1/session", tok, nil), 204)
	wantStatus(t, e.do("GET", "/v1/state", tok, nil), 401)
}

func TestStoreHidesAndBans(t *testing.T) {
	stores(t, func(t *testing.T, s Store) {
		users := []User{{ID: 1, Login: "Alice"}, {ID: 2, Login: "bob"}, {ID: 3, Login: "carol"}}
		for _, u := range users {
			if err := s.UpsertUser(bg(), u); err != nil {
				t.Fatal(err)
			}
		}
		if u, err := s.UserByLogin(bg(), "ALICE"); err != nil || u.ID != 1 {
			t.Fatalf("by login %+v %v", u, err)
		}
		if _, err := s.UserByLogin(bg(), "dave"); !errors.Is(err, ErrNotFound) {
			t.Fatalf("unknown login: %v", err)
		}

		// Hides: kept per hider, read both ways; again is nothing; an unknown user is ErrNotFound.
		for _, id := range []int64{2, 3, 2} {
			if err := s.Hide(bg(), 1, id); err != nil {
				t.Fatal(err)
			}
		}
		if err := s.Hide(bg(), 1, 99); !errors.Is(err, ErrNotFound) {
			t.Fatalf("hide unknown: %v", err)
		}
		hid, err := s.Hides(bg(), 1)
		if err != nil || len(hid) != 2 || hid[0].Login != "bob" || hid[1].Login != "carol" {
			t.Fatalf("hides %+v %v", hid, err)
		}
		if by, err := s.HiddenBy(bg(), 2); err != nil || len(by) != 1 || by[0] != 1 {
			t.Fatalf("hidden by %v %v", by, err)
		}
		if err := s.Unhide(bg(), 1, 2); err != nil {
			t.Fatal(err)
		}
		if by, err := s.HiddenBy(bg(), 2); err != nil || len(by) != 0 {
			t.Fatalf("hidden by after unhide %v %v", by, err)
		}

		// Sessions of one user end together.
		for _, tok := range []string{"a", "b"} {
			if err := s.CreateSession(bg(), HashToken(tok), 2, time.Now().Add(time.Hour)); err != nil {
				t.Fatal(err)
			}
		}
		if err := s.CreateSession(bg(), HashToken("c"), 3, time.Now().Add(time.Hour)); err != nil {
			t.Fatal(err)
		}
		hashes, err := s.DeleteSessions(bg(), 2)
		if err != nil || len(hashes) != 2 {
			t.Fatalf("deleted %d %v", len(hashes), err)
		}
		if _, err := s.GetSession(bg(), HashToken("a")); !errors.Is(err, ErrNotFound) {
			t.Fatal("a session is left")
		}
		if _, err := s.GetSession(bg(), HashToken("c")); err != nil {
			t.Fatal("another user's session went")
		}

		// Bans: by id once known; by login until then (and the id is learnt); a rename stays banned.
		if err := s.Ban(bg(), "Bob", 2, "spam"); err != nil {
			t.Fatal(err)
		}
		if err := s.Ban(bg(), "dave", 0, ""); err != nil {
			t.Fatal(err)
		}
		check := func(id int64, login string, want bool) {
			t.Helper()
			if got, err := s.IsBanned(bg(), id, login); err != nil || got != want {
				t.Fatalf("IsBanned(%d, %s) = %v %v", id, login, got, err)
			}
		}
		check(2, "bob", true)
		check(2, "bobby", true) // renamed
		check(9, "BOB", false)  // the login bob left is free
		check(1, "alice", false)
		check(4, "Dave", true) // learns dave's id
		check(4, "dave-renamed", true)
		bans, err := s.Bans(bg())
		if err != nil || len(bans) != 2 || bans[0].Login != "bob" || bans[0].UserID != 2 || bans[0].Reason != "spam" || bans[1].UserID != 4 {
			t.Fatalf("bans %+v %v", bans, err)
		}
		// unban by the id of a user renamed since
		if found, err := s.Unban(bg(), "bobby", 2); err != nil || !found {
			t.Fatalf("unban %v %v", found, err)
		}
		if found, err := s.Unban(bg(), "nobody", 0); err != nil || found {
			t.Fatalf("unban nobody %v %v", found, err)
		}
		check(2, "bob", false)
	})
}
