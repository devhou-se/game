package online

import (
	"errors"
	"fmt"
	"net/http"
	"testing"
	"time"
)

func TestStorePages(t *testing.T) {
	stores(t, func(t *testing.T, s Store) {
		for i := int64(1); i <= 5; i++ {
			if err := s.UpsertUser(bg(), User{ID: i, Login: fmt.Sprintf("u%d", i)}); err != nil {
				t.Fatal(err)
			}
		}
		// heard: once a user, the newest first
		for _, id := range []int64{1, 2, 3, 2, 4} {
			if _, _, err := s.Heard(bg(), "693", id, HeardLast); err != nil {
				t.Fatal(err)
			}
		}
		n, last, err := s.Heard(bg(), "693", 5, HeardLast)
		if err != nil || n != 5 || fmt.Sprint(last) != "[u5 u4 u3]" {
			t.Fatalf("heard %d %v %v", n, last, err)
		}
		if n, _, _ := s.Heard(bg(), "700", 1, HeardLast); n != 1 {
			t.Fatalf("another post: %d", n)
		}

		// a guestbook: one line a user a day, again that day changes the stamp
		day := time.Date(2026, 12, 3, 15, 0, 0, 0, time.UTC)
		sign := func(id int64, place, choice string, d time.Time) (Entry, int) {
			t.Helper()
			e, total, err := s.Sign(bg(), "guestbook", place, id, d, choice)
			if err != nil {
				t.Fatal(err)
			}
			return e, total
		}
		e1, total := sign(1, "devhouse:Tokyo", "heart", day)
		if total != 1 || e1.Login != "u1" || e1.Choice != "heart" {
			t.Fatalf("sign %+v %d", e1, total)
		}
		e1b, total := sign(1, "devhouse:Tokyo", "beer", day.Add(time.Hour))
		if total != 1 || e1b.ID != e1.ID || e1b.Choice != "beer" {
			t.Fatalf("again the same day %+v %d", e1b, total)
		}
		sign(1, "devhouse:Tokyo", "", day.Add(24*time.Hour))
		for id := int64(2); id <= 5; id++ {
			sign(id, "devhouse:Tokyo", "wave", day)
		}
		sign(2, "devhouse:Osaka", "wave", day)
		q := EntryQuery{Kind: "guestbook", Places: []string{"devhouse:Tokyo"}, Limit: 4, Viewer: 1, Day: day}
		page, err := s.Entries(bg(), q)
		if err != nil || page.Total != 6 || len(page.Entries) != 4 || !page.Signed {
			t.Fatalf("page %+v %v", page, err)
		}
		if page.Entries[0].Login != "u5" || page.Entries[3].Login != "u2" {
			t.Fatalf("newest first %+v", page.Entries)
		}
		q.Before = page.Entries[3].ID
		next, _ := s.Entries(bg(), q)
		if len(next.Entries) != 2 || next.Entries[0].Choice != "" || next.Entries[1].ID != e1.ID || next.Entries[1].Choice != "beer" {
			t.Fatalf("next page %+v", next.Entries)
		}
		// older keys of a place are read with it
		q = EntryQuery{Kind: "guestbook", Places: []string{"devhouse:Tokyo", "devhouse:Osaka"}, Limit: 50, Viewer: 9, Day: day}
		if page, _ := s.Entries(bg(), q); page.Total != 7 || page.Signed {
			t.Fatalf("with also %+v", page)
		}
		// a ban and a hide leave entries out, of the page and the count
		if err := s.Ban(bg(), "u5", 5, ""); err != nil {
			t.Fatal(err)
		}
		if err := s.Hide(bg(), 1, 4); err != nil {
			t.Fatal(err)
		}
		page, _ = s.Entries(bg(), EntryQuery{Kind: "guestbook", Places: []string{"devhouse:Tokyo"}, Limit: 50, Viewer: 1, Day: day})
		if page.Total != 4 {
			t.Fatalf("left out %+v", page)
		}
		for _, e := range page.Entries {
			if e.Login == "u5" || e.Login == "u4" {
				t.Fatalf("%s is shown", e.Login)
			}
		}
		if n, _, _ := s.Heard(bg(), "693", 1, HeardLast); n != 3 {
			t.Fatalf("heard without the banned and the hidden: %d", n)
		}
		// the daily cap
		for i := 0; i < MaxEntriesADay; i++ {
			_, _, err := s.Sign(bg(), "ema", fmt.Sprintf("shrine:S%d", i), 3, day, "luck")
			if i < MaxEntriesADay-1 && err != nil {
				t.Fatal(err)
			}
			if i == MaxEntriesADay-1 && !errors.Is(err, ErrTooManyEntries) {
				t.Fatalf("past the cap: %v", err)
			}
		}
		if _, _, err := s.Sign(bg(), "ema", "shrine:S1", 3, day, "love"); err != nil {
			t.Fatalf("changing one of today's is not a new one: %v", err)
		}
	})
}

func TestPagesRoutes(t *testing.T) {
	e := newEnv(t)
	token, _ := e.signIn("octocat")
	other, _ := e.signIn("hubot")
	var heard struct {
		Count int      `json:"count"`
		Last  []string `json:"last"`
	}
	e.do("PUT", "/v1/heard/693", other, nil).json(t, &heard)
	r := e.do("PUT", "/v1/heard/693", token, nil)
	wantStatus(t, r, http.StatusOK)
	r.json(t, &heard)
	if heard.Count != 2 || fmt.Sprint(heard.Last) != "[octocat hubot]" {
		t.Fatalf("heard %+v", heard)
	}
	wantStatus(t, e.do("PUT", "/v1/heard/bad%20post", token, nil), http.StatusBadRequest)
	wantStatus(t, e.do("PUT", "/v1/heard/693", "", nil), http.StatusUnauthorized)

	r = e.do("PUT", "/v1/pages/guestbook/devhouse:Tokyo", token, map[string]any{"choice": "heart"})
	wantStatus(t, r, http.StatusOK)
	var signed struct {
		Entry Entry `json:"entry"`
		Total int   `json:"total"`
	}
	r.json(t, &signed)
	if signed.Total != 1 || signed.Entry.Login != "octocat" || signed.Entry.Choice != "heart" {
		t.Fatalf("signed %+v", signed)
	}
	for _, bad := range []any{map[string]any{"choice": "I love you"}, map[string]any{}, map[string]any{"choice": 3}} {
		wantStatus(t, e.do("PUT", "/v1/pages/guestbook/devhouse:Tokyo", token, bad), http.StatusBadRequest)
	}
	wantStatus(t, e.do("PUT", "/v1/pages/diary/devhouse:Tokyo", token, map[string]any{"choice": ""}), http.StatusBadRequest)
	r = e.do("GET", "/v1/pages/guestbook/devhouse:Tokyo?limit=5&also=devhouse:Old", other, nil)
	wantStatus(t, r, http.StatusOK)
	var page EntryPage
	r.json(t, &page)
	if page.Total != 1 || page.Signed || page.Entries[0].Login != "octocat" {
		t.Fatalf("page %+v", page)
	}
	for _, q := range []string{"limit=0", "limit=51", "before=-1", "also=a,b,c,d,e,f,g,h,i", "also=bad%20place"} {
		wantStatus(t, e.do("GET", "/v1/pages/ema/shrine:X?"+q, token, nil), http.StatusBadRequest)
	}
	for i := 0; i < MaxEntriesADay-1; i++ {
		wantStatus(t, e.do("PUT", fmt.Sprintf("/v1/pages/ema/shrine:S%d", i), token, map[string]any{"choice": "luck"}), http.StatusOK)
	}
	wantStatus(t, e.do("PUT", "/v1/pages/ema/shrine:last", token, map[string]any{"choice": "luck"}), http.StatusTooManyRequests)
}
