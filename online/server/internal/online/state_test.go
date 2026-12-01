package online

import (
	"context"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"testing"
	"time"
)

func TestSessions(t *testing.T) {
	e := newEnv(t)
	tok, _ := e.signIn("octocat")

	t.Run("missing or malformed", func(t *testing.T) {
		wantStatus(t, e.do("GET", "/v1/state", "", nil), http.StatusUnauthorized)
		wantStatus(t, e.do("GET", "/v1/state", "", nil, "Authorization", "Basic "+tok), http.StatusUnauthorized)
		wantStatus(t, e.do("GET", "/v1/state", "short", nil), http.StatusUnauthorized)
		wantStatus(t, e.do("GET", "/v1/state", RandomToken(32), nil), http.StatusUnauthorized)
		wantStatus(t, e.put(RandomToken(32), "shop", putBody{WID: "w", TS: 1, Data: json.RawMessage(`{}`)}), http.StatusUnauthorized)
		wantStatus(t, e.do("DELETE", "/v1/session", "", nil), http.StatusUnauthorized)
	})
	t.Run("a Redis miss is refilled from the store", func(t *testing.T) {
		key := "session:" + hex.EncodeToString(HashToken(tok))
		e.mr.Del(key)
		e.state(tok)
		if !e.mr.Exists(key) {
			t.Fatal("not refilled")
		}
	})
	t.Run("signed out", func(t *testing.T) {
		tok2, _ := e.signIn("octocat")
		r := e.do("DELETE", "/v1/session", tok2, nil)
		wantStatus(t, r, http.StatusNoContent)
		wantStatus(t, e.do("GET", "/v1/state", tok2, nil), http.StatusUnauthorized)
		if e.mr.Exists("session:" + hex.EncodeToString(HashToken(tok2))) {
			t.Fatal("still cached")
		}
		if _, err := e.store.GetSession(bg(), HashToken(tok2)); err != ErrNotFound {
			t.Fatalf("still stored: %v", err)
		}
		// The other session of the same user is untouched.
		e.state(tok)
	})
	t.Run("expired", func(t *testing.T) {
		e.clock.Advance(e.cfg.SessionTTL + time.Second)
		wantStatus(t, e.do("GET", "/v1/state", tok, nil), http.StatusUnauthorized)
		e.mr.FastForward(e.cfg.SessionTTL + time.Second)
		wantStatus(t, e.do("GET", "/v1/state", tok, nil), http.StatusUnauthorized)
	})
}

func TestRedisStopped(t *testing.T) {
	e := newEnv(t)
	tok, _ := e.signIn("octocat")
	rev := revOf(t, e.put(tok, "shop", putBody{WID: "w1", Base: 0, TS: 10, Data: json.RawMessage(`{"money":5000}`)}))
	e.state(tok) // fills the cache

	e.mr.Close()
	// Sessions and saves come from the store while Redis is down.
	st := e.state(tok)
	if st.Parts["shop"].Rev != rev {
		t.Fatalf("state %+v", st)
	}
	rev2 := revOf(t, e.put(tok, "shop", putBody{WID: "w2", Base: rev, TS: 11, Data: json.RawMessage(`{"money":4200}`)}))
	if st := e.state(tok); st.Parts["shop"].Rev != rev2 || string(st.Parts["shop"].Data) != `{"money":4200}` {
		t.Fatalf("state %+v", st)
	}
	r := e.do("GET", "/healthz", "", nil)
	wantStatus(t, r, http.StatusOK)
	if string(r.body) != "{\"ok\":true,\"redis\":false}\n" {
		t.Fatalf("healthz %s", r.body)
	}
	// A new sign-in needs Redis: it fails cleanly.
	c := e.browser()
	resp := e.startLogin(c, testOrigin, ChallengeFor("v"))
	if key, v := fragment(t, location(t, resp), testOrigin); key != "login_error" || v != "failed" {
		t.Fatalf("%s=%s", key, v)
	}

	// Redis comes back holding the save from before the write it missed:
	// that copy is deleted, not served.
	if err := e.mr.Restart(); err != nil {
		t.Fatal(err)
	}
	if st := e.state(tok); st.Parts["shop"].Rev != rev2 {
		t.Fatalf("stale cache served: %+v", st.Parts["shop"])
	}
	parts, loaded, err := e.cache.GetSave(bg(), st.User.ID)
	if err != nil || !loaded || parts["shop"].Rev != rev2 {
		t.Fatalf("cache after recovery: %+v %v %v", parts, loaded, err)
	}
	wantStatus(t, e.do("GET", "/healthz", "", nil), http.StatusOK)
}

func TestHealthStoreDown(t *testing.T) {
	e := newEnv(t, envOptions{store: downStore{NewMemStore()}})
	r := e.do("GET", "/healthz", "", nil)
	wantStatus(t, r, http.StatusServiceUnavailable)
	if string(r.body) != "{\"ok\":false,\"redis\":true}\n" {
		t.Fatalf("healthz %s", r.body)
	}
}

type downStore struct{ *MemStore }

func (downStore) Ping(context.Context) error { return fmt.Errorf("down") }

func TestState(t *testing.T) {
	e := newEnv(t)
	tok, user := e.signIn("octocat")
	shop := func(s string) json.RawMessage { return json.RawMessage(s) }

	// Create, then update.
	if rev := revOf(t, e.put(tok, "shop", putBody{WID: "a1", Base: 0, TS: 100, Data: shop(`{"money":5000}`)})); rev != 1 {
		t.Fatalf("create rev %d", rev)
	}
	if rev := revOf(t, e.put(tok, "shop", putBody{WID: "a2", Base: 1, TS: 200, Data: shop(`{"money":4200,"items":{"onigiri":1}}`)})); rev != 2 {
		t.Fatalf("update rev %d", rev)
	}
	st := e.state(tok)
	if st.User.ID != user.ID || st.Parts["shop"].Rev != 2 || st.Parts["shop"].TS != 200 ||
		string(st.Parts["shop"].Data) != `{"money":4200,"items":{"onigiri":1}}` {
		t.Fatalf("state %+v", st)
	}

	// A stale base gets 409 with the stored part.
	r := e.put(tok, "shop", putBody{WID: "b1", Base: 1, TS: 150, Data: shop(`{"money":1}`)})
	wantStatus(t, r, http.StatusConflict)
	var cur Part
	r.json(t, &cur)
	if cur.Rev != 2 || cur.TS != 200 || string(cur.Data) != `{"money":4200,"items":{"onigiri":1}}` {
		t.Fatalf("409 body %s", r.body)
	}
	// base 0 on a stored part is stale too.
	wantStatus(t, e.put(tok, "shop", putBody{WID: "b2", Base: 0, TS: 1, Data: shop(`{}`)}), http.StatusConflict)
	// A base on a part that does not exist: 409 with rev 0 and no data.
	r = e.put(tok, "painted", putBody{WID: "b3", Base: 4, TS: 1, Data: shop(`{}`)})
	wantStatus(t, r, http.StatusConflict)
	if string(r.body) != "{\"rev\":0,\"ts\":0,\"data\":null}\n" {
		t.Fatalf("409 body %s", r.body)
	}

	// A resent wid answers its first rev, with nothing written since...
	if rev := revOf(t, e.put(tok, "shop", putBody{WID: "a2", Base: 1, TS: 200, Data: shop(`{"money":4200,"items":{"onigiri":1}}`)})); rev != 2 {
		t.Fatalf("resent rev %d", rev)
	}
	// ...and after another device's write.
	revOf(t, e.put(tok, "shop", putBody{WID: "phone1", Base: 2, TS: 300, Data: shop(`{"money":4500}`)}))
	if rev := revOf(t, e.put(tok, "shop", putBody{WID: "a2", Base: 1, TS: 200, Data: shop(`{"money":4200,"items":{"onigiri":1}}`)})); rev != 2 {
		t.Fatalf("resent rev after another write %d", rev)
	}
	if st := e.state(tok); st.Parts["shop"].Rev != 3 || string(st.Parts["shop"].Data) != `{"money":4500}` {
		t.Fatalf("a resent write changed the save: %+v", st.Parts["shop"])
	}
	// The same wid on another part is another write.
	if rev := revOf(t, e.put(tok, "location", putBody{WID: "a2", Base: 0, TS: 1, Data: shop(`{"v":1,"room":"park","x":3,"y":4}`)})); rev != 1 {
		t.Fatalf("location rev %d", rev)
	}

	t.Run("bad part name", func(t *testing.T) {
		for _, p := range []string{"Shop", "sh0p", "a_b", strings.Repeat("a", 17)} {
			wantStatus(t, e.put(tok, p, putBody{WID: "x", TS: 1, Data: shop(`{}`)}), http.StatusBadRequest)
		}
	})
	t.Run("bad wid", func(t *testing.T) {
		for _, w := range []string{"", strings.Repeat("a", 65), "a/b", "a=", "a b"} {
			wantStatus(t, e.put(tok, "shop", putBody{WID: w, Base: 3, TS: 1, Data: shop(`{}`)}), http.StatusBadRequest)
		}
		wantStatus(t, e.put(tok, "shop", putBody{WID: strings.Repeat("a", 64), Base: 3, TS: 1, Data: shop(`{}`)}), http.StatusOK)
	})
	t.Run("bad JSON and missing fields", func(t *testing.T) {
		for _, body := range []string{
			`{"wid":"x","base":0,"ts":1,"data":{]}`,
			`not json`,
			`{"wid":"x","base":0,"ts":1,"data":{}} {}`,
			`{"base":0,"ts":1,"data":{}}`,
			`{"wid":"x","ts":1,"data":{}}`,
			`{"wid":"x","base":0,"data":{}}`,
			`{"wid":"x","base":0,"ts":1}`,
			`{"wid":"x","base":-1,"ts":1,"data":{}}`,
			`{"wid":"x","base":0,"ts":1.5,"data":{}}`,
			`{"wid":7,"base":0,"ts":1,"data":{}}`,
		} {
			r := e.do("PUT", "/v1/state/mood", tok, body)
			if r.status != http.StatusBadRequest {
				t.Errorf("%s: %d", body, r.status)
			}
		}
	})
	t.Run("oversize", func(t *testing.T) {
		big := `"` + strings.Repeat("x", MaxDataBytes) + `"`
		wantStatus(t, e.put(tok, "big", putBody{WID: "o1", TS: 1, Data: json.RawMessage(big)}), http.StatusRequestEntityTooLarge)
		huge := `{"wid":"o2","base":0,"ts":1,"data":"` + strings.Repeat("x", MaxBodyBytes) + `"}`
		wantStatus(t, e.do("PUT", "/v1/state/big", tok, huge), http.StatusRequestEntityTooLarge)
		just := `"` + strings.Repeat("x", MaxDataBytes-2) + `"`
		wantStatus(t, e.put(tok, "big", putBody{WID: "o3", TS: 1, Data: json.RawMessage(just)}), http.StatusOK)
	})
	t.Run("ninth part", func(t *testing.T) {
		have := len(e.state(tok).Parts)
		for i := have; i < MaxParts; i++ {
			name := "part" + string(rune('a'+i))
			wantStatus(t, e.put(tok, name, putBody{WID: "n" + name, TS: 1, Data: shop(`1`)}), http.StatusOK)
		}
		wantStatus(t, e.put(tok, "ninth", putBody{WID: "n9", TS: 1, Data: shop(`1`)}), http.StatusBadRequest)
		// Writing a stored part is still fine.
		cur := e.state(tok).Parts["shop"].Rev
		wantStatus(t, e.put(tok, "shop", putBody{WID: "n10", Base: cur, TS: 1, Data: shop(`{}`)}), http.StatusOK)
	})
	t.Run("another user's save is separate", func(t *testing.T) {
		tok2, _ := e.signIn("hubot")
		if n := len(e.state(tok2).Parts); n != 0 {
			t.Fatalf("hubot sees %d parts", n)
		}
		wantStatus(t, e.put(tok2, "shop", putBody{WID: "a2", Base: 0, TS: 1, Data: shop(`{"money":5000}`)}), http.StatusOK)
	})
}

func TestStateServedFromCache(t *testing.T) {
	e := newEnv(t)
	tok, user := e.signIn("octocat")
	revOf(t, e.put(tok, "shop", putBody{WID: "w1", TS: 1, Data: json.RawMessage(`{"money":1}`)}))
	e.state(tok)
	if !e.mr.Exists(fmt.Sprintf("save:%d", user.ID)) {
		t.Fatal("save not cached")
	}
	// Change the store behind the cache's back: the cache answers.
	ms := e.store.(*MemStore)
	ms.mu.Lock()
	ms.saves[user.ID]["shop"] = Part{Rev: 1, TS: 1, Data: json.RawMessage(`{"money":999}`)}
	ms.mu.Unlock()
	if got := string(e.state(tok).Parts["shop"].Data); got != `{"money":1}` {
		t.Fatalf("not from the cache: %s", got)
	}
	// A committed write updates the cached part.
	revOf(t, e.put(tok, "shop", putBody{WID: "w2", Base: 1, TS: 2, Data: json.RawMessage(`{"money":2}`)}))
	if got := e.state(tok).Parts["shop"]; got.Rev != 2 || string(got.Data) != `{"money":2}` {
		t.Fatalf("cache after write: %+v", got)
	}
}

// The game's fifth save part, journey (gamev2_journey, #564), is one the backend has no list for: any name of
// the part pattern is stored and returned beside the other four.
func TestFifthPartJourney(t *testing.T) {
	e := newEnv(t)
	tok, _ := e.signIn("octocat")
	for _, part := range []string{"shop", "painted", "character", "location"} {
		revOf(t, e.put(tok, part, putBody{WID: "w-" + part, Base: 0, TS: 10, Data: json.RawMessage(`{}`)}))
	}
	journey := `{"granted":[],"picked":["kansai"],"prologue":"done","settled":1,"v":1}`
	rev := revOf(t, e.put(tok, "journey", putBody{WID: "w-journey", Base: 0, TS: 11, Data: json.RawMessage(journey)}))
	st := e.state(tok)
	if len(st.Parts) != 5 {
		t.Fatalf("parts %d, want 5", len(st.Parts))
	}
	got := st.Parts["journey"]
	if got.Rev != rev || string(got.Data) != journey {
		t.Fatalf("journey %+v", got)
	}
}
