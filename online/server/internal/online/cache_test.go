package online

import (
	"encoding/json"
	"os"
	"testing"
	"time"

	"github.com/alicebob/miniredis/v2"
)

// caches runs f on every Cache there is: memory, Redis on miniredis, and the
// real Redis at TEST_REDIS_URL when it is set (its database is flushed).
func caches(t *testing.T, f func(t *testing.T, c Cache)) {
	t.Run("memory", func(t *testing.T) { f(t, NewMemCache()) })
	t.Run("miniredis", func(t *testing.T) {
		mr := miniredis.RunT(t)
		rc, err := NewRedisCache("redis://" + mr.Addr() + "/0")
		if err != nil {
			t.Fatal(err)
		}
		defer rc.Close()
		f(t, rc)
	})
	t.Run("redis", func(t *testing.T) {
		rc := testRedis(t)
		f(t, rc)
	})
}

// testRedis is the Redis at TEST_REDIS_URL, flushed, or a skip.
func testRedis(t *testing.T) *RedisCache {
	t.Helper()
	u := os.Getenv("TEST_REDIS_URL")
	if u == "" {
		t.Skip("TEST_REDIS_URL is not set")
	}
	rc, err := NewRedisCache(u)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { rc.Close() })
	if err := rc.Client().FlushDB(bg()).Err(); err != nil {
		t.Fatalf("TEST_REDIS_URL: %v", err)
	}
	return rc
}

func part(rev int64, data string) Part {
	return Part{Rev: rev, TS: rev * 10, Data: json.RawMessage(data)}
}

func TestCacheNeverGoesBackwards(t *testing.T) {
	caches(t, func(t *testing.T, c Cache) {
		const uid = 42
		// A write lands, then a fill read from the store before it commits.
		if err := c.SetPart(bg(), uid, "shop", part(5, `{"money":5}`)); err != nil {
			t.Fatal(err)
		}
		parts, loaded, err := c.GetSave(bg(), uid)
		if err != nil || loaded || parts["shop"].Rev != 5 {
			t.Fatalf("after a write alone: %+v %v %v", parts, loaded, err)
		}
		if err := c.FillSave(bg(), uid, map[string]Part{"shop": part(4, `{"money":4}`), "painted": part(2, `{"a":[]}`)}); err != nil {
			t.Fatal(err)
		}
		parts, loaded, err = c.GetSave(bg(), uid)
		if err != nil || !loaded {
			t.Fatalf("not loaded: %v", err)
		}
		if parts["shop"].Rev != 5 || string(parts["shop"].Data) != `{"money":5}` || parts["shop"].TS != 50 {
			t.Fatalf("shop went backwards: %+v", parts["shop"])
		}
		if parts["painted"].Rev != 2 {
			t.Fatalf("painted %+v", parts["painted"])
		}
		// Two writes arriving out of order.
		_ = c.SetPart(bg(), uid, "painted", part(4, `{"b":[]}`))
		_ = c.SetPart(bg(), uid, "painted", part(3, `{"c":[]}`))
		// The same rev again is not a change.
		_ = c.SetPart(bg(), uid, "shop", part(5, `{"money":-1}`))
		parts, _, _ = c.GetSave(bg(), uid)
		if parts["painted"].Rev != 4 || string(parts["painted"].Data) != `{"b":[]}` || string(parts["shop"].Data) != `{"money":5}` {
			t.Fatalf("parts %+v", parts)
		}
		if err := c.DelSave(bg(), uid); err != nil {
			t.Fatal(err)
		}
		parts, loaded, err = c.GetSave(bg(), uid)
		if err != nil || loaded || len(parts) != 0 {
			t.Fatalf("after delete: %+v %v %v", parts, loaded, err)
		}
	})
}

func TestCacheSessionsAndCodes(t *testing.T) {
	caches(t, func(t *testing.T, c Cache) {
		s := Session{User: User{ID: 7, Login: "octocat", Name: "The Octocat", AvatarURL: "https://a/7"}, Expires: time.Now().Add(time.Hour).Truncate(time.Millisecond)}
		if got, err := c.GetSession(bg(), "k"); got != nil || err != nil {
			t.Fatalf("miss: %v %v", got, err)
		}
		if err := c.SetSession(bg(), "k", s); err != nil {
			t.Fatal(err)
		}
		got, err := c.GetSession(bg(), "k")
		if err != nil || got == nil || got.User != s.User || !got.Expires.Equal(s.Expires) {
			t.Fatalf("got %+v %v", got, err)
		}
		_ = c.DelSession(bg(), "k")
		if got, _ := c.GetSession(bg(), "k"); got != nil {
			t.Fatal("not deleted")
		}

		if err := c.PutOAuthState(bg(), "st", OAuthState{Origin: "https://o", Challenge: "c"}); err != nil {
			t.Fatal(err)
		}
		st, err := c.TakeOAuthState(bg(), "st")
		if err != nil || st == nil || st.Origin != "https://o" || st.Challenge != "c" {
			t.Fatalf("state %+v %v", st, err)
		}
		if st, _ := c.TakeOAuthState(bg(), "st"); st != nil {
			t.Fatal("state taken twice")
		}
		if err := c.PutLoginCode(bg(), "cd", LoginCode{User: s.User, Challenge: "c"}); err != nil {
			t.Fatal(err)
		}
		lc, err := c.TakeLoginCode(bg(), "cd")
		if err != nil || lc == nil || lc.User != s.User || lc.Challenge != "c" {
			t.Fatalf("code %+v %v", lc, err)
		}
		if lc, _ := c.TakeLoginCode(bg(), "cd"); lc != nil {
			t.Fatal("code taken twice")
		}
	})
}

func TestRedisTTLs(t *testing.T) {
	mr := miniredis.RunT(t)
	rc, _ := NewRedisCache("redis://" + mr.Addr() + "/0")
	defer rc.Close()
	_ = rc.SetSession(bg(), "k", Session{User: User{ID: 1}, Expires: time.Now().Add(time.Hour)})
	_ = rc.FillSave(bg(), 1, map[string]Part{"shop": part(1, `{}`)})
	_ = rc.PutOAuthState(bg(), "s", OAuthState{})
	_ = rc.PutLoginCode(bg(), "c", LoginCode{})
	for key, want := range map[string]time.Duration{
		"session:k": time.Hour, "save:1": SaveCacheTTL, "oauth:state:s": OAuthStateTTL, "oauth:code:c": LoginCodeTTL,
	} {
		if got := mr.TTL(key); got <= 0 || got > want || got < want-time.Minute {
			t.Errorf("%s TTL %v, want about %v", key, got, want)
		}
	}
}

func TestCachePubSub(t *testing.T) {
	caches(t, func(t *testing.T, c Cache) {
		sub, err := c.Subscribe(bg(), "live:test")
		if err != nil {
			t.Fatal(err)
		}
		other, err := c.Subscribe(bg(), "live:other")
		if err != nil {
			t.Fatal(err)
		}
		defer other.Close()
		if err := c.Publish(bg(), "live:test", []byte(`{"kind":"kick","user":7}`)); err != nil {
			t.Fatal(err)
		}
		select {
		case m := <-sub.Messages():
			if string(m) != `{"kind":"kick","user":7}` {
				t.Fatalf("got %s", m)
			}
		case <-time.After(3 * time.Second):
			t.Fatal("nothing arrived")
		}
		select {
		case m := <-other.Messages():
			t.Fatalf("another channel got %s", m)
		case <-time.After(50 * time.Millisecond):
		}
		sub.Close()
		for range sub.Messages() {
		} // closed
	})
}

func TestCacheIncr(t *testing.T) {
	caches(t, func(t *testing.T, c Cache) {
		for want := int64(1); want <= 3; want++ {
			if n, err := c.Incr(bg(), "gifts:1:20261201", time.Hour); err != nil || n != want {
				t.Fatalf("incr %d %v, want %d", n, err, want)
			}
		}
		if n, _ := c.Incr(bg(), "gifts:2:20261201", time.Hour); n != 1 {
			t.Fatalf("another key: %d", n)
		}
	})
}
