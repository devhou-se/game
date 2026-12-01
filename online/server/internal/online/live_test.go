package online

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/coder/websocket"
)

// A player on the live socket in a test: messages arrive on ch until the
// socket closes (then ch is closed and status says how).
type liveClient struct {
	t      *testing.T
	c      *websocket.Conn
	ch     chan map[string]any
	status websocket.StatusCode
	user   User
	token  string
}

func (e *testEnv) wsURL() string { return "ws" + strings.TrimPrefix(e.srv.URL, "http") + "/v1/live" }

func (e *testEnv) dialLive(origin string) (*websocket.Conn, *http.Response, error) {
	h := http.Header{}
	if origin != "" {
		h.Set("Origin", origin)
	}
	ctx, cancel := context.WithTimeout(bg(), 5*time.Second)
	defer cancel()
	return websocket.Dial(ctx, e.wsURL(), &websocket.DialOptions{HTTPHeader: h})
}

func (e *testEnv) liveHub() *Hub {
	h := e.api.Hub()
	e.t.Cleanup(h.Close)
	return h
}

// connect dials and reads in the background, sending nothing.
func (e *testEnv) connect() *liveClient {
	e.t.Helper()
	c, _, err := e.dialLive(testOrigin)
	if err != nil {
		e.t.Fatal(err)
	}
	c.SetReadLimit(1 << 20)
	lc := &liveClient{t: e.t, c: c, ch: make(chan map[string]any, 256)}
	go func() {
		defer close(lc.ch)
		for {
			_, data, err := c.Read(bg())
			if err != nil {
				lc.status = websocket.CloseStatus(err)
				return
			}
			var m map[string]any
			if json.Unmarshal(data, &m) == nil {
				lc.ch <- m
			}
		}
	}()
	e.t.Cleanup(func() { c.CloseNow() })
	return lc
}

func at(g, room string, x, y int) map[string]any {
	return map[string]any{"g": g, "room": room, "x": x, "y": y, "f": "d", "h": false}
}

func look(hair string) map[string]any {
	return map[string]any{"parts": map[string]any{"hair": hair, "top": "james", "legs": "james", "beard": nil}, "colors": map[string]any{}}
}

// live signs login in and says hello at a place; it returns after `welcome` and `room`.
func (e *testEnv) live(login string, place map[string]any) *liveClient {
	e.t.Helper()
	token, user := e.signIn(login)
	return e.liveAs(token, user, place)
}

func (e *testEnv) liveAs(token string, user User, place map[string]any) *liveClient {
	e.t.Helper()
	lc := e.connect()
	lc.user, lc.token = user, token
	lc.send(map[string]any{"t": "hello", "v": 1, "token": token, "look": look("james"), "at": place})
	w := lc.expect("welcome")
	if you := w["you"].(map[string]any); you["login"] != user.Login || you["id"] != float64(user.ID) {
		e.t.Fatalf("welcome %v", w)
	}
	lc.expect("room")
	return lc
}

func (lc *liveClient) send(v any) {
	lc.t.Helper()
	raw, err := json.Marshal(v)
	if err != nil {
		lc.t.Fatal(err)
	}
	lc.sendRaw(raw)
}

func (lc *liveClient) sendRaw(raw []byte) {
	lc.t.Helper()
	ctx, cancel := context.WithTimeout(bg(), 2*time.Second)
	defer cancel()
	if err := lc.c.Write(ctx, websocket.MessageText, raw); err != nil {
		lc.t.Fatal(err)
	}
}

// expect is the next message, which must be of type typ.
func (lc *liveClient) expect(typ string) map[string]any {
	lc.t.Helper()
	select {
	case m, ok := <-lc.ch:
		if !ok {
			lc.t.Fatalf("closed (%d) waiting for %s", lc.status, typ)
		}
		if m["t"] != typ {
			lc.t.Fatalf("want %s, got %v", typ, m)
		}
		return m
	case <-time.After(3 * time.Second):
		lc.t.Fatalf("no %s", typ)
	}
	return nil
}

// quiet: nothing arrives for d.
func (lc *liveClient) quiet(d time.Duration) {
	lc.t.Helper()
	select {
	case m, ok := <-lc.ch:
		if ok {
			lc.t.Fatalf("want nothing, got %v", m)
		}
		lc.t.Fatalf("closed (%d)", lc.status)
	case <-time.After(d):
	}
}

// closed: the socket closes within 3 s (after any messages, which are returned).
func (lc *liveClient) closed() []map[string]any {
	lc.t.Helper()
	var got []map[string]any
	for {
		select {
		case m, ok := <-lc.ch:
			if !ok {
				return got
			}
			got = append(got, m)
		case <-time.After(3 * time.Second):
			lc.t.Fatalf("still open; got %v", got)
		}
	}
}

func (lc *liveClient) bye(why string) {
	lc.t.Helper()
	got := lc.closed()
	if len(got) == 0 || got[len(got)-1]["t"] != "bye" || got[len(got)-1]["why"] != why {
		lc.t.Fatalf("want bye %s, got %v", why, got)
	}
}

func idOf(m map[string]any) int64 { return int64(m["id"].(float64)) }

func TestLiveOrigin(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	for _, origin := range []string{"", "http://evil.test"} {
		_, resp, err := e.dialLive(origin)
		if err == nil || resp == nil || resp.StatusCode != http.StatusForbidden {
			t.Fatalf("origin %q: want 403, got %v %v", origin, resp, err)
		}
	}
	// the other frontend origin is allowed
	c, _, err := e.dialLive(otherOrigin)
	if err != nil {
		t.Fatal(err)
	}
	c.CloseNow()
}

func TestLiveHello(t *testing.T) {
	e := newEnv(t)
	h := e.liveHub()
	h.HelloTimeout = 200 * time.Millisecond
	// nothing said: closed
	e.connect().closed()
	// not a hello first
	lc := e.connect()
	lc.send(map[string]any{"t": "who"})
	lc.closed()
	// a bad token, a token nobody has
	lc = e.connect()
	lc.send(map[string]any{"t": "hello", "v": 1, "token": "nope", "look": look("james"), "at": at("Osaka", "Osaka", 1, 2)})
	lc.bye("auth")
	lc = e.connect()
	lc.send(map[string]any{"t": "hello", "v": 1, "token": RandomToken(32), "look": look("james"), "at": at("Osaka", "Osaka", 1, 2)})
	lc.bye("auth")
	// a bad place
	token, _ := e.signIn("octocat")
	lc = e.connect()
	lc.send(map[string]any{"t": "hello", "v": 1, "token": token, "look": look("james"), "at": at("Osaka", "Osaka", -1, 2)})
	lc.closed()
	// banned
	if _, err := e.repo.Ban(bg(), "octocat", "test"); err != nil {
		t.Fatal(err)
	}
	if err := e.store.CreateSession(bg(), HashToken(token), MockUserID("octocat"), time.Now().Add(time.Hour)); err != nil {
		t.Fatal(err)
	}
	lc = e.connect()
	lc.send(map[string]any{"t": "hello", "v": 1, "token": token, "look": look("james"), "at": at("Osaka", "Osaka", 1, 2)})
	lc.bye("banned")
}

func TestLiveTwoPlayersInOneRoom(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	alice := e.live("alice", at("TokyoCity", "Market", 3, 4))
	bob := e.live("bob", at("TokyoCity", "Park", 5, 6))
	carol := e.live("carol", at("Osaka", "Osaka", 1, 1))

	j := alice.expect("join")["peer"].(map[string]any)
	if j["login"] != "bob" || j["room"] != "Park" || j["x"] != 5.0 || j["away"] != false {
		t.Fatalf("join %v", j)
	}
	if _, ok := j["look"].(map[string]any)["parts"]; !ok {
		t.Fatalf("join without the look: %v", j)
	}
	carol.quiet(100 * time.Millisecond)

	// a step: the room gets `at`, the other room nothing
	bob.send(map[string]any{"t": "at", "g": "TokyoCity", "room": "Park", "x": 6, "y": 6, "f": "r", "ms": 200, "h": false})
	m := alice.expect("at")
	if idOf(m) != bob.user.ID || m["x"] != 6.0 || m["f"] != "r" || m["ms"] != 200.0 {
		t.Fatalf("at %v", m)
	}
	carol.quiet(100 * time.Millisecond)
	// the same place again says nothing
	bob.send(map[string]any{"t": "at", "g": "TokyoCity", "room": "Park", "x": 6, "y": 6, "f": "r", "ms": 200, "h": false})
	alice.quiet(100 * time.Millisecond)

	// away and look
	bob.send(map[string]any{"t": "away", "on": true})
	if m := alice.expect("away"); m["on"] != true || idOf(m) != bob.user.ID {
		t.Fatalf("away %v", m)
	}
	bob.send(map[string]any{"t": "look", "look": look("damian")})
	if m := alice.expect("look"); m["look"].(map[string]any)["parts"].(map[string]any)["hair"] != "damian" {
		t.Fatalf("look %v", m)
	}

	// into another room: `leave` with where to, a fresh `room` for the mover, `join` there
	bob.send(map[string]any{"t": "at", "g": "Osaka", "room": "Osaka", "x": 2, "y": 2, "f": "u", "ms": 0, "h": false})
	l := alice.expect("leave")
	if to := l["to"].(map[string]any); idOf(l) != bob.user.ID || to["g"] != "Osaka" || to["x"] != 2.0 {
		t.Fatalf("leave %v", l)
	}
	r := bob.expect("room")
	peers := r["peers"].([]any)
	if r["g"] != "Osaka" || len(peers) != 1 || peers[0].(map[string]any)["login"] != "carol" {
		t.Fatalf("room %v", r)
	}
	if m := carol.expect("join"); m["peer"].(map[string]any)["login"] != "bob" {
		t.Fatalf("join %v", m)
	}

	// who: everyone else, with their room
	alice.send(map[string]any{"t": "who"})
	w := alice.expect("who")["players"].([]any)
	if len(w) != 2 || w[0].(map[string]any)["login"] != "bob" || w[1].(map[string]any)["g"] != "Osaka" {
		t.Fatalf("who %v", w)
	}
}

func TestLiveDropsWhatIsWrongAndClosesAFlood(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	alice.expect("join")
	for _, bad := range []string{
		`{"t":"dance"}`,
		`{"t":"at","g":"Osaka","room":"Osaka","x":1,"y":1,"f":"d","ms":0}`,                      // no h
		`{"t":"at","g":"Osaka","room":"Osaka","x":1.5,"y":1,"f":"d","ms":0,"h":false}`,          // not a cell
		`{"t":"at","g":"Osaka","room":"Osaka","x":1,"y":1,"f":"q","ms":0,"h":false}`,            // no such facing
		`{"t":"at","g":"Os aka","room":"Osaka","x":1,"y":1,"f":"d","ms":0,"h":false}`,           // not an id
		`{"t":"at","g":"Osaka","room":"Osaka","x":1,"y":1,"f":"d","ms":5000,"h":false}`,         // too slow a step
		`{"t":"at","g":"Osaka","room":"Osaka","x":1,"y":1,"f":"d","ms":0,"h":false,"say":"hi"}`, // free text
		`{"t":"look","look":"a string"}`,
		`{"t":"look","look":{"pad":"` + strings.Repeat("x", 1100) + `"}}`,
		`{"t":"away","on":"yes"}`,
		`{"t":"at","pad":"` + strings.Repeat("x", 5000) + `"}`, // oversize
		`not json`,
	} {
		bob.sendRaw([]byte(bad))
	}
	alice.quiet(150 * time.Millisecond)
	bob.send(map[string]any{"t": "who"})
	bob.expect("who")

	// a flood is closed (80 at once is the burst)
	for i := 0; i < 200; i++ {
		ctx, cancel := context.WithTimeout(bg(), time.Second)
		err := bob.c.Write(ctx, websocket.MessageText, []byte(`{"t":"away","on":true}`))
		cancel()
		if err != nil {
			break
		}
	}
	bob.closed()
	if bob.status != websocket.StatusPolicyViolation {
		t.Fatalf("closed with %d", bob.status)
	}
}

func TestLiveOneConnectionPerUserAndTheGrace(t *testing.T) {
	e := newEnv(t)
	h := e.liveHub()
	h.Grace = 400 * time.Millisecond
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	alice.expect("join")

	// a second tab replaces the first: the room sees a move, not a leave and a join
	bob2 := e.liveAs(bob.token, bob.user, at("Osaka", "Osaka", 3, 2))
	bob.bye("replaced")
	if m := alice.expect("at"); idOf(m) != bob.user.ID || m["x"] != 3.0 {
		t.Fatalf("at %v", m)
	}

	// a reload (Time Travel): the socket drops and a hello comes back inside the grace
	bob2.c.Close(websocket.StatusNormalClosure, "")
	time.Sleep(100 * time.Millisecond)
	bob3 := e.liveAs(bob.token, bob.user, at("Osaka", "Osaka", 4, 2))
	if m := alice.expect("at"); m["x"] != 4.0 {
		t.Fatalf("at %v", m)
	}
	alice.quiet(h.Grace + 100*time.Millisecond)

	// a drop with nobody back: `leave` once the grace is over, with no `to`
	bob3.c.Close(websocket.StatusNormalClosure, "")
	alice.quiet(h.Grace / 2)
	l := alice.expect("leave")
	if _, ok := l["to"]; ok || idOf(l) != bob.user.ID {
		t.Fatalf("leave %v", l)
	}
	// and the next hello is a join
	e.liveAs(bob.token, bob.user, at("Osaka", "Osaka", 4, 2))
	alice.expect("join")
}

func TestLiveHideIsMutualAndKept(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	carol := e.live("carol", at("Kyoto", "Kyoto", 2, 2))
	alice.expect("join")

	alice.send(map[string]any{"t": "hide", "id": bob.user.ID})
	hl := alice.expect("hidden")["list"].([]any)
	if len(hl) != 1 || hl[0].(map[string]any)["login"] != "bob" {
		t.Fatalf("hidden %v", hl)
	}
	if idOf(alice.expect("leave")) != bob.user.ID || idOf(bob.expect("leave")) != alice.user.ID {
		t.Fatal("not left both ways")
	}
	// nothing passes either way, and neither is in the other's `who`
	bob.send(map[string]any{"t": "at", "g": "Osaka", "room": "Osaka", "x": 3, "y": 2, "f": "r", "ms": 200, "h": false})
	alice.send(map[string]any{"t": "away", "on": true})
	alice.quiet(100 * time.Millisecond)
	bob.quiet(100 * time.Millisecond)
	bob.send(map[string]any{"t": "who"})
	if w := bob.expect("who")["players"].([]any); len(w) != 1 || w[0].(map[string]any)["login"] != "carol" {
		t.Fatalf("who %v", w)
	}

	// it survives a reconnect: bob, back, gets a room without alice; alice's welcome lists bob
	bob.c.Close(websocket.StatusNormalClosure, "")
	time.Sleep(50 * time.Millisecond)
	b2 := e.connect()
	b2.send(map[string]any{"t": "hello", "v": 1, "token": bob.token, "look": look("james"), "at": at("Osaka", "Osaka", 3, 2)})
	b2.expect("welcome")
	if peers := b2.expect("room")["peers"].([]any); len(peers) != 0 {
		t.Fatalf("room %v", peers)
	}
	alice.quiet(100 * time.Millisecond)
	a2 := e.liveAs(alice.token, alice.user, at("Osaka", "Osaka", 1, 1))
	_ = a2

	// unhide: join both ways
	a2.send(map[string]any{"t": "unhide", "id": bob.user.ID})
	if hl := a2.expect("hidden")["list"].([]any); len(hl) != 0 {
		t.Fatalf("hidden %v", hl)
	}
	if a2.expect("join")["peer"].(map[string]any)["login"] != "bob" {
		t.Fatal("no join for alice")
	}
	if b2.expect("join")["peer"].(map[string]any)["login"] != "alice" {
		t.Fatal("no join for bob")
	}
	// hiding oneself or nobody does nothing
	a2.send(map[string]any{"t": "hide", "id": alice.user.ID})
	a2.send(map[string]any{"t": "hide", "id": 999})
	a2.quiet(100 * time.Millisecond)
	carol.quiet(10 * time.Millisecond)
}

func TestLiveKickAndBan(t *testing.T) {
	e := newEnv(t)
	h := e.liveHub()
	ctx, cancel := context.WithCancel(bg())
	defer cancel()
	go h.Control(ctx)
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	alice.expect("join")
	time.Sleep(100 * time.Millisecond) // the subscription is up

	// a kick published on the control channel (as `devhouse-online kick` does)
	m, err := e.repo.Kick(bg(), "BOB")
	if err != nil || !m.Published || m.Sessions != 1 || m.User.Login != "bob" {
		t.Fatalf("kick %+v %v", m, err)
	}
	bob.bye("kicked")
	if l := alice.expect("leave"); idOf(l) != bob.user.ID {
		t.Fatalf("leave %v", l)
	}
	wantStatus(t, e.do("GET", "/v1/state", bob.token, nil), http.StatusUnauthorized)

	// bob signs in again; a ban ends the socket and every session, and refuses the next sign-in
	bob = e.live("bob", at("Osaka", "Osaka", 2, 2))
	alice.expect("join")
	m, err = e.repo.Ban(bg(), "bob", "spam")
	if err != nil || !m.Published || m.Sessions != 1 {
		t.Fatalf("ban %+v %v", m, err)
	}
	bob.bye("banned")
	alice.expect("leave")
	wantStatus(t, e.do("GET", "/v1/state", bob.token, nil), http.StatusUnauthorized)
	c := e.browser()
	authURL := location(t, e.startLogin(c, testOrigin, ChallengeFor(RandomToken(32))))
	callback := e.authorize(c, authURL, map[string][]string{"mock_login": {"bob"}})
	if key, why := fragment(t, location(t, e.get(c, callback)), testOrigin); key != "login_error" || why != "banned" {
		t.Fatalf("callback: %s=%s", key, why)
	}
	// unban: in again
	if found, err := e.repo.Unban(bg(), "Bob"); err != nil || !found {
		t.Fatalf("unban %v %v", found, err)
	}
	e.live("bob", at("Osaka", "Osaka", 2, 2))
	alice.expect("join")
	// a ban of a login nobody has yet waits for them
	m, err = e.repo.Ban(bg(), "dave", "")
	if err != nil || m.User != nil {
		t.Fatalf("ban %+v %v", m, err)
	}
	c = e.browser()
	authURL = location(t, e.startLogin(c, testOrigin, ChallengeFor(RandomToken(32))))
	callback = e.authorize(c, authURL, map[string][]string{"mock_login": {"dave"}})
	if key, why := fragment(t, location(t, e.get(c, callback)), testOrigin); key != "login_error" || why != "banned" {
		t.Fatalf("callback: %s=%s", key, why)
	}
}

func TestLiveControlResubscribes(t *testing.T) {
	e := newEnv(t)
	h := e.liveHub()
	h.RetryEvery = 50 * time.Millisecond
	ctx, cancel := context.WithCancel(bg())
	defer cancel()
	go h.Control(ctx)
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	// Redis restarts: the subscription drops and comes back
	e.mr.Close()
	time.Sleep(100 * time.Millisecond)
	if err := e.mr.Restart(); err != nil {
		t.Fatal(err)
	}
	payload, _ := json.Marshal(ControlMessage{Kind: "kick", User: bob.user.ID})
	deadline := time.Now().Add(5 * time.Second)
	for {
		_ = e.cache.Publish(bg(), ControlChannel, payload)
		select {
		case m, ok := <-bob.ch:
			if !ok || m["t"] != "bye" || m["why"] != "kicked" {
				t.Fatalf("got %v", m)
			}
			return
		case <-time.After(100 * time.Millisecond):
		}
		if time.Now().After(deadline) {
			t.Fatal("the kick never arrived after Redis restarted")
		}
	}
}

func TestLiveOutlivesTheServerTimeoutsAndClosesOnShutdown(t *testing.T) {
	e := newEnv(t)
	log := slog.New(slog.NewTextHandler(e.logs, nil))
	api := NewServer(e.cfg, e.repo, NewGitHub(e.cfg), log)
	srv := httptest.NewUnstartedServer(api)
	srv.Config.ReadTimeout = 200 * time.Millisecond
	srv.Config.WriteTimeout = 200 * time.Millisecond
	srv.Config.RegisterOnShutdown(api.Hub().Close)
	srv.Start()
	defer srv.Close()
	e.srv = srv
	e.api = api
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	alice.expect("join")
	time.Sleep(700 * time.Millisecond)
	bob.send(map[string]any{"t": "away", "on": true})
	alice.expect("away")

	// shutdown closes the sockets with 1001
	ctx, cancel := context.WithTimeout(bg(), 3*time.Second)
	defer cancel()
	if err := srv.Config.Shutdown(ctx); err != nil && !errors.Is(err, http.ErrServerClosed) {
		t.Fatal(err)
	}
	alice.closed()
	if alice.status != websocket.StatusGoingAway {
		t.Fatalf("closed with %d", alice.status)
	}
}

func TestLiveEmote(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	carol := e.live("carol", at("Kyoto", "Kyoto", 2, 2))
	alice.expect("join")
	bob.send(map[string]any{"t": "emote", "id": "kanpai"})
	if m := alice.expect("emote"); idOf(m) != bob.user.ID || m["e"] != "kanpai" {
		t.Fatalf("emote %v", m)
	}
	carol.quiet(50 * time.Millisecond)
	// a second within the second is dropped, as is a bad id
	bob.send(map[string]any{"t": "emote", "id": "heart"})
	bob.send(map[string]any{"t": "emote", "id": "free text!"})
	bob.send(map[string]any{"t": "emote", "id": 7})
	alice.quiet(200 * time.Millisecond)
	time.Sleep(LiveEmoteGap)
	bob.send(map[string]any{"t": "emote", "id": "heart"})
	if m := alice.expect("emote"); m["e"] != "heart" {
		t.Fatalf("emote %v", m)
	}
	bob.quiet(10 * time.Millisecond)
	// hiding works on emotes too
	alice.send(map[string]any{"t": "hide", "id": bob.user.ID})
	alice.expect("hidden")
	alice.expect("leave")
	bob.expect("leave")
	time.Sleep(LiveEmoteGap)
	bob.send(map[string]any{"t": "emote", "id": "wave"})
	alice.quiet(200 * time.Millisecond)
}

func TestLiveDirected(t *testing.T) {
	e := newEnv(t)
	h := e.liveHub()
	clock := &fakeClock{t: time.Now()}
	h.Now = clock.Now
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 2))
	carol := e.live("carol", at("Kyoto", "Kyoto", 2, 2))
	alice.expect("join")

	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "follow", "d": map[string]any{}})
	if m := alice.expect("from"); idOf(m) != bob.user.ID || m["k"] != "follow" {
		t.Fatalf("from %v", m)
	}
	// not across rooms, not an unknown kind, not a d with fields it does not have, not to oneself
	bob.send(map[string]any{"t": "to", "id": carol.user.ID, "k": "follow", "d": map[string]any{}})
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "dance", "d": map[string]any{}})
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "follow", "d": map[string]any{"say": "hi"}})
	bob.send(map[string]any{"t": "to", "id": bob.user.ID, "k": "follow", "d": map[string]any{}})
	alice.quiet(100 * time.Millisecond)
	carol.quiet(10 * time.Millisecond)
	bob.quiet(10 * time.Millisecond)

	// shaken off: bob cannot follow alice again for ten minutes
	alice.send(map[string]any{"t": "to", "id": bob.user.ID, "k": "shake", "d": map[string]any{}})
	if m := bob.expect("from"); m["k"] != "shake" {
		t.Fatalf("from %v", m)
	}
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "follow", "d": map[string]any{}})
	alice.quiet(100 * time.Millisecond)
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "unfollow", "d": map[string]any{}})
	alice.expect("from")
	clock.Advance(LiveShakeCooling)
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "follow", "d": map[string]any{}})
	if m := alice.expect("from"); m["k"] != "follow" {
		t.Fatalf("from %v", m)
	}

	// never across a hide
	alice.send(map[string]any{"t": "hide", "id": bob.user.ID})
	alice.expect("hidden")
	alice.expect("leave")
	bob.expect("leave")
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "follow", "d": map[string]any{}})
	alice.quiet(100 * time.Millisecond)
}

func TestLiveTrade(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 1))
	alice.expect("join")
	to := func(c *liveClient, other *liveClient, k string, d map[string]any) {
		c.send(map[string]any{"t": "to", "id": other.user.ID, "k": k, "d": d})
	}
	to(alice, bob, "trade.ask", map[string]any{})
	bob.expect("from")
	to(bob, alice, "trade.ok", map[string]any{})
	alice.expect("from")
	to(alice, bob, "trade.offer", map[string]any{"stamp": "st:OsakaStation"})
	if m := bob.expect("from"); m["d"].(map[string]any)["stamp"] != "st:OsakaStation" {
		t.Fatalf("offer %v", m)
	}
	to(bob, alice, "trade.offer", map[string]any{"stamp": "lm:himeji"})
	alice.expect("from")
	// a confirmation that does not mirror the other's is relayed, and nothing is done
	to(alice, bob, "trade.confirm", map[string]any{"give": "st:OsakaStation", "get": "lm:himeji"})
	bob.expect("from")
	to(bob, alice, "trade.confirm", map[string]any{"give": "lm:todaiji", "get": "st:OsakaStation"})
	if m := alice.expect("from"); m["k"] != "trade.confirm" {
		t.Fatalf("got %v", m)
	}
	// bob changes his mind: an offer voids both confirmations
	to(bob, alice, "trade.offer", map[string]any{"stamp": "lm:himeji"})
	alice.expect("from")
	to(bob, alice, "trade.confirm", map[string]any{"give": "lm:himeji", "get": "st:OsakaStation"})
	alice.expect("from")
	to(alice, bob, "trade.confirm", map[string]any{"give": "st:OsakaStation", "get": "lm:himeji"})
	da, db := alice.expect("from"), bob.expect("from")
	if da["k"] != "trade.done" || db["k"] != "trade.done" {
		t.Fatalf("done %v %v", da, db)
	}
	if d := da["d"].(map[string]any); d["give"] != "st:OsakaStation" || d["get"] != "lm:himeji" || idOf(da) != bob.user.ID {
		t.Fatalf("alice's %v", da)
	}
	if d := db["d"].(map[string]any); d["give"] != "lm:himeji" || d["get"] != "st:OsakaStation" || idOf(db) != alice.user.ID {
		t.Fatalf("bob's %v", db)
	}
	// once: the same confirmation again is only a confirmation
	to(alice, bob, "trade.confirm", map[string]any{"give": "st:OsakaStation", "get": "lm:himeji"})
	if m := bob.expect("from"); m["k"] != "trade.confirm" {
		t.Fatalf("got %v", m)
	}
	// a client cannot send trade.done itself, nor an offer that is not an id
	to(alice, bob, "trade.done", map[string]any{"give": "a", "get": "b"})
	to(alice, bob, "trade.offer", map[string]any{"stamp": "a free text"})
	bob.quiet(100 * time.Millisecond)
}

func TestLiveGifts(t *testing.T) {
	e := newEnv(t)
	e.liveHub()
	alice := e.live("alice", at("Osaka", "Osaka", 1, 1))
	bob := e.live("bob", at("Osaka", "Osaka", 2, 1))
	alice.expect("join")
	gift := func(n string) {
		alice.send(map[string]any{"t": "to", "id": bob.user.ID, "k": "gift", "d": map[string]any{"item": "onigiri", "n": n}})
	}
	gift("g1")
	m := bob.expect("from")
	if d := m["d"].(map[string]any); m["k"] != "gift" || d["item"] != "onigiri" || d["n"] != "g1" {
		t.Fatalf("gift %v", m)
	}
	// taken: the giver is told, and only once
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "gift.got", "d": map[string]any{"n": "g1"}})
	if m := alice.expect("from"); m["k"] != "gift.ok" || m["d"].(map[string]any)["n"] != "g1" {
		t.Fatalf("ok %v", m)
	}
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "gift.got", "d": map[string]any{"n": "g1"}})
	bob.send(map[string]any{"t": "to", "id": alice.user.ID, "k": "gift.got", "d": map[string]any{"n": "never-sent"}})
	alice.quiet(100 * time.Millisecond)
	// five a day: the sixth is refused, to the giver, and never reaches the other
	for i := 2; i <= LiveGiftsADay; i++ {
		gift(fmt.Sprintf("g%d", i))
		bob.expect("from")
	}
	gift("g6")
	if m := alice.expect("from"); m["k"] != "gift.no" || m["d"].(map[string]any)["why"] != "cap" || m["d"].(map[string]any)["n"] != "g6" {
		t.Fatalf("no %v", m)
	}
	bob.quiet(100 * time.Millisecond)
	// the client cannot send what only the server sends
	alice.send(map[string]any{"t": "to", "id": bob.user.ID, "k": "gift.ok", "d": map[string]any{"n": "x"}})
	bob.quiet(100 * time.Millisecond)
}
