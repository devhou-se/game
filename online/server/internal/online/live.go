package online

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"regexp"
	"sort"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"github.com/coder/websocket"
)

// The live socket (#561): GET /v1/live, one WebSocket per signed-in player,
// carrying small typed JSON events (gamev2/docs/online.md, part 2). No field
// is free text. The hub keeps who is where in memory and fans out in this
// process; Redis pub/sub only carries the control channel (kick and ban).

// Limits of the live socket (targets in the design).
const (
	LiveMaxMessage   = 4096
	LiveMaxConns     = 256
	LiveQueue        = 128
	LiveRate         = 40 // messages a second...
	LiveBurst        = 80 // ...with a burst of
	LiveMaxLook      = 1024
	LiveMaxCoord     = 4095
	LiveMaxStepMs    = 2000
	LiveReadLimit    = 64 << 10 // a frame past this closes; past LiveMaxMessage it is dropped
	LiveEmoteGap     = time.Second
	LiveShakeCooling = 10 * time.Minute // a follower shaken off cannot follow that leader again for this long
	liveWriteTimeout = 10 * time.Second
)

var liveID = regexp.MustCompile(`^[A-Za-z0-9_.:-]{1,64}$`)

// Hub is the roster of the live socket: players by user id, and the players
// of each runtime room (`g`).
type Hub struct {
	repo    *Repo
	log     *slog.Logger
	origins map[string]bool

	// Tunables (the tests shorten them).
	Grace        time.Duration // a dropped socket keeps its place this long
	HelloTimeout time.Duration
	PingEvery    time.Duration
	PingTimeout  time.Duration
	RetryEvery   time.Duration // the control channel's resubscribe
	Now          func() time.Time

	mu      sync.Mutex
	players map[int64]*livePlayer
	rooms   map[string]map[int64]*livePlayer
	shaken  map[[2]int64]time.Time // [follower, leader] -> when the leader shook them off
	confirm map[[2]int64][2]string // [from, to] -> the {give, get} `from` confirmed to `to`
	gifts   map[giftKey]time.Time  // gifts relayed and not yet taken
	given   map[string]int64       // gifts given a day, when the cache cannot count them
	closed  bool
}

// livePlayer is one signed-in player: what the room is told about them. It
// outlives its socket by the grace.
type livePlayer struct {
	user   User
	look   json.RawMessage
	at     liveAt
	placed bool // has a place (hello sets it)
	away   bool
	active time.Time
	emoted time.Time        // the last emote relayed
	hid    map[int64]string // whom this player hid: id -> login
	hidBy  map[int64]bool   // who hid this player
	sock   *liveSocket      // nil during the grace
	grace  *time.Timer
}

func (p *livePlayer) hides(id int64) bool { return p.hid[id] != "" || p.hidBy[id] }

type liveAt struct {
	G    string `json:"g"`
	Room string `json:"room"`
	X    int    `json:"x"`
	Y    int    `json:"y"`
	F    string `json:"f"`
	Ms   int    `json:"ms"`
	H    bool   `json:"h"`
}

type giftKey struct {
	from, to int64
	n        string
}

type liveFrame struct {
	b     []byte
	final bool // close after it is written
}

type liveSocket struct {
	c      *websocket.Conn
	out    chan liveFrame
	done   chan struct{}
	once   sync.Once
	player *livePlayer // set by hello
	uid    int64       // the player's user id, for the socket's own goroutine
	ending atomic.Bool // a bye is queued: the socket closes once it is written
	tokens float64
	last   time.Time
}

// NewHub makes the hub for a server (FRONTEND_ORIGINS are the origins allowed).
func NewHub(repo *Repo, log *slog.Logger, origins map[string]bool) *Hub {
	return &Hub{
		repo: repo, log: log, origins: origins,
		Grace: 5 * time.Second, HelloTimeout: 5 * time.Second,
		PingEvery: 25 * time.Second, PingTimeout: 10 * time.Second, RetryEvery: 5 * time.Second,
		Now:     time.Now,
		players: map[int64]*livePlayer{},
		rooms:   map[string]map[int64]*livePlayer{},
		shaken:  map[[2]int64]time.Time{},
		confirm: map[[2]int64][2]string{},
		gifts:   map[giftKey]time.Time{},
		given:   map[string]int64{},
	}
}

func (h *Hub) now() time.Time { return h.Now() }

// ------------------------------------------------------------------ the socket

// handleLive: GET /v1/live. The token is the first message (a browser cannot
// set a header on a WebSocket), so the route is not behind authed.
func (h *Hub) handleLive(w http.ResponseWriter, r *http.Request) {
	origin := r.Header.Get("Origin")
	if origin == "" || !h.origins[origin] {
		writeError(w, http.StatusForbidden, "origin not allowed")
		return
	}
	// main.go gives every connection read and write deadlines; a hijacked one keeps them
	rc := http.NewResponseController(w)
	_ = rc.SetReadDeadline(time.Time{})
	_ = rc.SetWriteDeadline(time.Time{})
	c, err := websocket.Accept(w, r, &websocket.AcceptOptions{InsecureSkipVerify: true}) // the origin is checked above
	if err != nil {
		return
	}
	c.SetReadLimit(LiveReadLimit)
	s := &liveSocket{c: c, out: make(chan liveFrame, LiveQueue), done: make(chan struct{}), tokens: LiveBurst, last: h.now()}
	h.mu.Lock()
	closed := h.closed
	h.mu.Unlock()
	if closed {
		c.Close(websocket.StatusGoingAway, "shutting down")
		return
	}
	ctx := context.Background()
	go h.writer(ctx, s)
	go h.pinger(ctx, s)
	defer s.close(websocket.StatusNormalClosure)

	// hello first, within the timeout
	hctx, cancel := context.WithTimeout(ctx, h.HelloTimeout)
	typ, data, err := c.Read(hctx)
	cancel()
	if err != nil || typ != websocket.MessageText || len(data) > LiveMaxMessage {
		return
	}
	if !h.hello(r.Context(), s, data) {
		if s.ending.Load() {
			// the bye goes out before the socket closes
			select {
			case <-s.done:
			case <-time.After(liveWriteTimeout):
			}
		}
		return
	}
	infoFrom(r.Context()).userID = s.uid
	for {
		typ, data, err := c.Read(ctx)
		if err != nil {
			break
		}
		if !h.allow(s) {
			s.close(websocket.StatusPolicyViolation)
			break
		}
		if typ != websocket.MessageText || len(data) > LiveMaxMessage {
			continue
		}
		h.handle(s, data)
	}
	h.dropped(s)
}

// allow is the socket's token bucket: LiveRate a second, LiveBurst at most.
func (h *Hub) allow(s *liveSocket) bool {
	now := h.now()
	s.tokens += now.Sub(s.last).Seconds() * LiveRate
	if s.tokens > LiveBurst {
		s.tokens = LiveBurst
	}
	s.last = now
	if s.tokens < 1 {
		return false
	}
	s.tokens--
	return true
}

func (h *Hub) writer(ctx context.Context, s *liveSocket) {
	for {
		select {
		case <-s.done:
			return
		case f := <-s.out:
			wctx, cancel := context.WithTimeout(ctx, liveWriteTimeout)
			err := s.c.Write(wctx, websocket.MessageText, f.b)
			cancel()
			if err != nil {
				s.close(websocket.StatusGoingAway)
				return
			}
			if f.final {
				s.close(websocket.StatusNormalClosure)
				return
			}
		}
	}
}

func (h *Hub) pinger(ctx context.Context, s *liveSocket) {
	t := time.NewTicker(h.PingEvery)
	defer t.Stop()
	for {
		select {
		case <-s.done:
			return
		case <-t.C:
			pctx, cancel := context.WithTimeout(ctx, h.PingTimeout)
			err := s.c.Ping(pctx)
			cancel()
			if err != nil {
				s.close(websocket.StatusGoingAway)
				return
			}
		}
	}
}

// close ends the socket once; the handshake runs on its own goroutine.
func (s *liveSocket) close(code websocket.StatusCode) {
	s.once.Do(func() {
		close(s.done)
		go func() {
			if code == websocket.StatusNormalClosure || code == websocket.StatusGoingAway || code == websocket.StatusPolicyViolation {
				_ = s.c.Close(code, "")
			} else {
				_ = s.c.CloseNow()
			}
		}()
	})
}

// send queues a frame; a socket whose queue is full is closed.
func (s *liveSocket) send(b []byte) {
	select {
	case <-s.done:
	case s.out <- liveFrame{b: b}:
	default:
		s.close(websocket.StatusPolicyViolation)
	}
}

// bye tells the socket why and closes it once that is written.
func (s *liveSocket) bye(why string) {
	s.ending.Store(true)
	b, _ := json.Marshal(map[string]string{"t": "bye", "why": why})
	select {
	case <-s.done:
	case s.out <- liveFrame{b: b, final: true}:
	default:
		s.close(websocket.StatusPolicyViolation)
	}
}

func marshal(v any) []byte {
	b, _ := json.Marshal(v)
	return b
}

// ------------------------------------------------------------------ messages in

// decodeStrict reads one JSON object into v with no field it does not name.
func decodeStrict(data []byte, v any) bool {
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.DisallowUnknownFields()
	if err := dec.Decode(v); err != nil {
		return false
	}
	return !dec.More()
}

type atIn struct {
	G    *string `json:"g"`
	Room *string `json:"room"`
	X    *int    `json:"x"`
	Y    *int    `json:"y"`
	F    *string `json:"f"`
	Ms   *int    `json:"ms"`
	H    *bool   `json:"h"`
}

// valid turns a received place into an liveAt; ms is absent in a hello.
func (a *atIn) valid(withMs bool) (liveAt, bool) {
	if a == nil || a.G == nil || a.Room == nil || a.X == nil || a.Y == nil || a.F == nil || a.H == nil {
		return liveAt{}, false
	}
	if !liveID.MatchString(*a.G) || !liveID.MatchString(*a.Room) || *a.X < 0 || *a.X > LiveMaxCoord ||
		*a.Y < 0 || *a.Y > LiveMaxCoord || !strings.Contains("udlr", *a.F) || len(*a.F) != 1 {
		return liveAt{}, false
	}
	out := liveAt{G: *a.G, Room: *a.Room, X: *a.X, Y: *a.Y, F: *a.F, H: *a.H}
	if withMs {
		if a.Ms == nil || *a.Ms < 0 || *a.Ms > LiveMaxStepMs {
			return liveAt{}, false
		}
		out.Ms = *a.Ms
	} else if a.Ms != nil {
		return liveAt{}, false
	}
	return out, true
}

// validLook is a JSON object of at most LiveMaxLook bytes (the game checks what is in it).
func validLook(raw json.RawMessage) (json.RawMessage, bool) {
	if len(raw) == 0 || len(raw) > LiveMaxLook {
		return nil, false
	}
	var obj map[string]json.RawMessage
	if json.Unmarshal(raw, &obj) != nil || obj == nil {
		return nil, false
	}
	return compactJSON(raw), true
}

type helloIn struct {
	T     string          `json:"t"`
	V     *int            `json:"v"`
	Token *string         `json:"token"`
	Look  json.RawMessage `json:"look"`
	At    *atIn           `json:"at"`
}

// hello signs the socket in: the session, the ban, the cap, then the player
// (a new one, or the one a reload left in its grace).
func (h *Hub) hello(ctx context.Context, s *liveSocket, data []byte) bool {
	var in helloIn
	if !decodeStrict(data, &in) || in.T != "hello" || in.V == nil || *in.V != 1 || in.Token == nil {
		return false
	}
	at, ok := in.At.valid(false)
	look, lookOK := validLook(in.Look)
	if !ok || !lookOK {
		return false
	}
	if len(*in.Token) != 43 || !isBase64URL(*in.Token) {
		s.bye("auth")
		return false
	}
	sess, err := h.repo.Session(ctx, HashToken(*in.Token))
	if err != nil {
		if errors.Is(err, ErrUnauthorized) {
			s.bye("auth")
		} else {
			h.log.Error("live: session lookup failed", "err", err.Error())
		}
		return false
	}
	u := sess.User
	banned, err := h.repo.Store.IsBanned(ctx, u.ID, u.Login)
	if err != nil {
		h.log.Error("live: ban lookup failed", "err", err.Error())
		return false
	}
	if banned {
		s.bye("banned")
		return false
	}
	hid, err := h.repo.Store.Hides(ctx, u.ID)
	if err != nil {
		h.log.Error("live: hides lookup failed", "err", err.Error())
		return false
	}
	hidBy, err := h.repo.Store.HiddenBy(ctx, u.ID)
	if err != nil {
		h.log.Error("live: hides lookup failed", "err", err.Error())
		return false
	}

	h.mu.Lock()
	defer h.mu.Unlock()
	if h.closed {
		return false
	}
	p := h.players[u.ID]
	live := 0
	for _, q := range h.players {
		if q.sock != nil {
			live++
		}
	}
	if (p == nil || p.sock == nil) && live >= LiveMaxConns {
		s.bye("full")
		return false
	}
	now := h.now()
	if p != nil && p.sock != nil {
		p.sock.bye("replaced")
	}
	if p != nil && p.grace != nil {
		p.grace.Stop()
		p.grace = nil
	}
	taken := p != nil
	if !taken {
		p = &livePlayer{user: u, active: now}
		h.players[u.ID] = p
	}
	p.user = u
	p.sock = s
	s.player = p
	s.uid = u.ID
	p.hid = map[int64]string{}
	for _, x := range hid {
		p.hid[x.ID] = x.Login
	}
	p.hidBy = map[int64]bool{}
	for _, id := range hidBy {
		p.hidBy[id] = true
	}
	// the others' sets follow this player's hides (a hide made while one was away)
	for id, q := range h.players {
		if id == u.ID {
			continue
		}
		if p.hid[id] != "" {
			q.hidBy[u.ID] = true
		} else {
			delete(q.hidBy, u.ID)
		}
		if q.hid[u.ID] != "" {
			p.hidBy[id] = true
		}
	}
	s.send(marshal(map[string]any{"t": "welcome", "you": map[string]any{"id": u.ID, "login": u.Login}, "hidden": hiddenList(p)}))
	lookChanged := !bytes.Equal(p.look, look)
	wasAway := p.away
	p.look = look
	p.away = false
	if taken && p.placed {
		// a reload inside the grace: the room sees a move, not a leave and a join
		if lookChanged {
			h.roomcast(p, marshal(map[string]any{"t": "look", "id": u.ID, "look": p.look}))
		}
		if wasAway {
			h.roomcast(p, marshal(map[string]any{"t": "away", "id": u.ID, "on": false}))
		}
		h.move(p, at, false)
		if at.G == p.at.G {
			s.send(h.snapshot(p))
		}
		return true
	}
	h.move(p, at, true)
	return true
}

func hiddenList(p *livePlayer) []map[string]any {
	out := []map[string]any{}
	for id, login := range p.hid {
		out = append(out, map[string]any{"id": id, "login": login})
	}
	sort.Slice(out, func(i, j int) bool { return out[i]["login"].(string) < out[j]["login"].(string) })
	return out
}

type msgIn struct {
	T    string          `json:"t"`
	G    *string         `json:"g"`
	Room *string         `json:"room"`
	X    *int            `json:"x"`
	Y    *int            `json:"y"`
	F    *string         `json:"f"`
	Ms   *int            `json:"ms"`
	H    *bool           `json:"h"`
	Look json.RawMessage `json:"look"`
	On   *bool           `json:"on"`
	ID   json.RawMessage `json:"id"` // a user id (hide, to) or an emote id (emote)
	K    *string         `json:"k"`
	D    json.RawMessage `json:"d"`
}

// liveKinds are the directed events (`to`) and the fields of their `d`; a kind
// the server only sends is not here. Later stages add theirs.
var liveKinds = map[string][]string{
	"follow":   {},
	"unfollow": {},
	"shake":    {},
	// a stamp swap (stage 7): asked, answered, an offer each, and a confirmation each; the server sends
	// trade.done to both when two confirmations mirror each other
	"trade.ask":     {},
	"trade.ok":      {},
	"trade.no":      {},
	"trade.cancel":  {},
	"trade.offer":   {"stamp"},
	"trade.confirm": {"give", "get"},
	// a gift (stage 8): offered with a nonce, taken (gift.got); the server answers the giver gift.ok, or
	// gift.no past the day's cap
	"gift":     {"item", "n"},
	"gift.got": {"n"},
}

// LiveGiftsADay is how many gifts a player may give a UTC day.
const LiveGiftsADay = 5

// validDirected checks `d` against its kind: exactly its fields, each an id.
func validDirected(k string, raw json.RawMessage) (map[string]string, bool) {
	fields, ok := liveKinds[k]
	if !ok {
		return nil, false
	}
	d := map[string]string{}
	if json.Unmarshal(raw, &d) != nil || len(d) != len(fields) {
		return nil, false
	}
	for _, f := range fields {
		if v, ok := d[f]; !ok || !liveID.MatchString(v) {
			return nil, false
		}
	}
	return d, true
}

// userID reads a user id; emoteID an id of the `liveID` shape.
func userID(raw json.RawMessage) (int64, bool) {
	var id int64
	if json.Unmarshal(raw, &id) != nil || id <= 0 {
		return 0, false
	}
	return id, true
}

func emoteID(raw json.RawMessage) (string, bool) {
	var id string
	if json.Unmarshal(raw, &id) != nil || !liveID.MatchString(id) {
		return "", false
	}
	return id, true
}

// handle is one message after the hello; a wrong one is dropped.
func (h *Hub) handle(s *liveSocket, data []byte) {
	var in msgIn
	if !decodeStrict(data, &in) {
		return
	}
	// each type names exactly its own fields
	has := func(fields ...string) bool {
		var raw map[string]json.RawMessage
		if json.Unmarshal(data, &raw) != nil || len(raw) != len(fields)+1 {
			return false
		}
		for _, f := range fields {
			if _, ok := raw[f]; !ok {
				return false
			}
		}
		return true
	}
	switch in.T {
	case "at":
		if !has("g", "room", "x", "y", "f", "ms", "h") {
			return
		}
		at, ok := (&atIn{G: in.G, Room: in.Room, X: in.X, Y: in.Y, F: in.F, Ms: in.Ms, H: in.H}).valid(true)
		if !ok {
			return
		}
		h.mu.Lock()
		if s.player.sock == s {
			h.move(s.player, at, false)
		}
		h.mu.Unlock()
	case "look":
		look, ok := validLook(in.Look)
		if !has("look") || !ok {
			return
		}
		h.mu.Lock()
		if p := s.player; p.sock == s && !bytes.Equal(p.look, look) {
			p.look = look
			h.roomcast(p, marshal(map[string]any{"t": "look", "id": p.user.ID, "look": p.look}))
		}
		h.mu.Unlock()
	case "away":
		if !has("on") || in.On == nil {
			return
		}
		h.mu.Lock()
		if p := s.player; p.sock == s && p.away != *in.On {
			p.away = *in.On
			if !p.away {
				p.active = h.now()
			}
			h.roomcast(p, marshal(map[string]any{"t": "away", "id": p.user.ID, "on": p.away}))
		}
		h.mu.Unlock()
	case "who":
		if !has() {
			return
		}
		h.mu.Lock()
		if s.player.sock == s {
			s.send(h.who(s.player))
		}
		h.mu.Unlock()
	case "hide", "unhide":
		id, ok := userID(in.ID)
		if !has("id") || !ok || id == s.uid {
			return
		}
		h.hide(s, id, in.T == "hide")
	case "to":
		id, ok := userID(in.ID)
		if !has("id", "k", "d") || !ok || in.K == nil || id == s.uid {
			return
		}
		d, ok := validDirected(*in.K, in.D)
		if !ok {
			return
		}
		h.directed(s, id, *in.K, d)
	case "emote":
		e, ok := emoteID(in.ID)
		if !has("id") || !ok {
			return
		}
		h.mu.Lock()
		if p := s.player; p.sock == s {
			now := h.now()
			// one a second; the others are dropped (the sender's game keeps the same rule)
			if now.Sub(p.emoted) >= LiveEmoteGap {
				p.emoted = now
				p.active = now
				h.roomcast(p, marshal(map[string]any{"t": "emote", "id": p.user.ID, "e": e}))
			}
		}
		h.mu.Unlock()
	}
}

// directed relays `to` as `from` to one player in the sender's room, never
// across a hide. A shake starts the cooling: that follower's `follow` to
// that leader is dropped for LiveShakeCooling.
func (h *Hub) directed(s *liveSocket, to int64, k string, d map[string]string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	p := s.player
	q := h.players[to]
	if p.sock != s || q == nil || q.sock == nil || !p.placed || !q.placed || q.at.G != p.at.G || p.hides(to) {
		return
	}
	now := h.now()
	switch k {
	case "shake":
		h.shaken[[2]int64{to, p.user.ID}] = now
		for key, at := range h.shaken {
			if now.Sub(at) >= LiveShakeCooling {
				delete(h.shaken, key)
			}
		}
	case "follow":
		if at, ok := h.shaken[[2]int64{p.user.ID, to}]; ok && now.Sub(at) < LiveShakeCooling {
			return
		}
	case "trade.ask", "trade.ok", "trade.no", "trade.cancel", "trade.offer":
		// anything but a confirmation makes the pair's confirmations void
		delete(h.confirm, [2]int64{p.user.ID, to})
		delete(h.confirm, [2]int64{to, p.user.ID})
	case "gift":
		// the day's cap, counted when the gift goes (Redis; this process when Redis cannot)
		day := now.UTC().Format("20060102")
		key := fmt.Sprintf("gifts:%d:%s", p.user.ID, day)
		ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
		count, err := h.repo.Cache.Incr(ctx, key, 48*time.Hour)
		cancel()
		if err != nil {
			h.given[key]++
			count = h.given[key]
		}
		if count > LiveGiftsADay {
			p.sock.send(marshal(map[string]any{"t": "from", "id": to, "k": "gift.no", "d": map[string]string{"n": d["n"], "why": "cap"}}))
			return
		}
		for g, at := range h.gifts {
			if now.Sub(at) > 10*time.Minute {
				delete(h.gifts, g)
			}
		}
		h.gifts[giftKey{p.user.ID, to, d["n"]}] = now
	case "gift.got":
		// the receiver took it: only now does the giver hand it over
		g := giftKey{to, p.user.ID, d["n"]}
		if _, ok := h.gifts[g]; ok {
			delete(h.gifts, g)
			q.sock.send(marshal(map[string]any{"t": "from", "id": p.user.ID, "k": "gift.ok", "d": map[string]string{"n": d["n"]}}))
		}
		return
	case "trade.confirm":
		mine := [2]string{d["give"], d["get"]}
		theirs, ok := h.confirm[[2]int64{to, p.user.ID}]
		if ok && theirs[0] == mine[1] && theirs[1] == mine[0] {
			// the two mirror each other: done, for both, each in their own words
			delete(h.confirm, [2]int64{to, p.user.ID})
			p.active = now
			p.sock.send(marshal(map[string]any{"t": "from", "id": to, "k": "trade.done", "d": map[string]string{"give": mine[0], "get": mine[1]}}))
			q.sock.send(marshal(map[string]any{"t": "from", "id": p.user.ID, "k": "trade.done", "d": map[string]string{"give": theirs[0], "get": theirs[1]}}))
			return
		}
		h.confirm[[2]int64{p.user.ID, to}] = mine
	}
	p.active = now
	q.sock.send(marshal(map[string]any{"t": "from", "id": p.user.ID, "k": k, "d": d}))
}

// ------------------------------------------------------------------ the roster (h.mu held)

// peerOf is a player as the others see them.
func (h *Hub) peerOf(p *livePlayer) map[string]any {
	return map[string]any{
		"id": p.user.ID, "login": p.user.Login, "look": p.look,
		"room": p.at.Room, "x": p.at.X, "y": p.at.Y, "f": p.at.F, "h": p.at.H,
		"away": p.away, "idle": h.now().Sub(p.active).Milliseconds(),
	}
}

func (h *Hub) snapshot(p *livePlayer) []byte {
	peers := []map[string]any{}
	for id, q := range h.rooms[p.at.G] {
		if id != p.user.ID && !p.hides(id) {
			peers = append(peers, h.peerOf(q))
		}
	}
	sort.Slice(peers, func(i, j int) bool { return peers[i]["id"].(int64) < peers[j]["id"].(int64) })
	return marshal(map[string]any{"t": "room", "g": p.at.G, "peers": peers})
}

func (h *Hub) who(p *livePlayer) []byte {
	players := []map[string]any{}
	for id, q := range h.players {
		if id != p.user.ID && !p.hides(id) && q.placed {
			players = append(players, map[string]any{"id": id, "login": q.user.Login, "g": q.at.G, "room": q.at.Room})
		}
	}
	sort.Slice(players, func(i, j int) bool { return players[i]["login"].(string) < players[j]["login"].(string) })
	return marshal(map[string]any{"t": "who", "players": players})
}

// roomcast sends b to everyone else in p's room who is not hidden from p either way.
func (h *Hub) roomcast(p *livePlayer, b []byte) {
	for id, q := range h.rooms[p.at.G] {
		if id != p.user.ID && q.sock != nil && !p.hides(id) {
			q.sock.send(b)
		}
	}
}

// move puts p at a place: a new room sends the old one `leave` (with where to),
// the mover `room` and the new one `join`; the same room sends `at`.
func (h *Hub) move(p *livePlayer, at liveAt, arriving bool) {
	now := h.now()
	if arriving || !p.placed || at.G != p.at.G {
		if p.placed {
			to := map[string]any{"g": at.G, "room": at.Room, "x": at.X, "y": at.Y}
			h.roomcast(p, marshal(map[string]any{"t": "leave", "id": p.user.ID, "to": to}))
			h.leaveRoom(p)
		}
		p.at = at
		p.placed = true
		p.active = now
		if h.rooms[at.G] == nil {
			h.rooms[at.G] = map[int64]*livePlayer{}
		}
		h.rooms[at.G][p.user.ID] = p
		if p.sock != nil {
			p.sock.send(h.snapshot(p))
		}
		h.roomcast(p, marshal(map[string]any{"t": "join", "peer": h.peerOf(p)}))
		return
	}
	if at == p.at {
		return
	}
	if at.Ms > 0 {
		p.active = now
	}
	p.at = at
	h.roomcast(p, marshal(map[string]any{"t": "at", "id": p.user.ID,
		"g": at.G, "room": at.Room, "x": at.X, "y": at.Y, "f": at.F, "ms": at.Ms, "h": at.H}))
}

func (h *Hub) leaveRoom(p *livePlayer) {
	if r := h.rooms[p.at.G]; r != nil {
		delete(r, p.user.ID)
		if len(r) == 0 {
			delete(h.rooms, p.at.G)
		}
	}
}

// remove takes p off the roster at once, telling the room.
func (h *Hub) remove(p *livePlayer) {
	if p.grace != nil {
		p.grace.Stop()
		p.grace = nil
	}
	if h.players[p.user.ID] != p {
		return
	}
	for pair := range h.confirm {
		if pair[0] == p.user.ID || pair[1] == p.user.ID {
			delete(h.confirm, pair)
		}
	}
	if p.placed {
		h.roomcast(p, marshal(map[string]any{"t": "leave", "id": p.user.ID}))
		h.leaveRoom(p)
	}
	delete(h.players, p.user.ID)
}

// dropped: a socket closed. Its player keeps their place for the grace (a
// Time Travel reload), then leaves.
func (h *Hub) dropped(s *liveSocket) {
	h.mu.Lock()
	defer h.mu.Unlock()
	p := s.player
	if p == nil || p.sock != s {
		return
	}
	p.sock = nil
	if h.closed {
		return
	}
	p.grace = time.AfterFunc(h.Grace, func() {
		h.mu.Lock()
		defer h.mu.Unlock()
		if p.sock == nil {
			h.remove(p)
		}
	})
}

// hide or unhide `id` for the player on s: the store, both sets, `hidden` to
// the sender, and `leave` or `join` both ways when they share a room.
func (h *Hub) hide(s *liveSocket, id int64, on bool) {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	uid := s.uid
	var login string
	if on {
		if err := h.repo.Store.Hide(ctx, uid, id); err != nil {
			if !errors.Is(err, ErrNotFound) && !errors.Is(err, ErrTooManyHides) {
				h.log.Error("live: hide failed", "err", err.Error())
			}
			return
		}
		hid, err := h.repo.Store.Hides(ctx, uid)
		if err != nil {
			h.log.Error("live: hides lookup failed", "err", err.Error())
			return
		}
		for _, u := range hid {
			if u.ID == id {
				login = u.Login
			}
		}
	} else if err := h.repo.Store.Unhide(ctx, uid, id); err != nil {
		h.log.Error("live: unhide failed", "err", err.Error())
		return
	}
	h.mu.Lock()
	defer h.mu.Unlock()
	p := s.player
	if p.sock != s {
		return
	}
	q := h.players[id]
	before := p.hides(id)
	if on {
		p.hid[id] = login
		if q != nil {
			q.hidBy[uid] = true
		}
	} else {
		delete(p.hid, id)
		if q != nil {
			delete(q.hidBy, uid)
		}
	}
	s.send(marshal(map[string]any{"t": "hidden", "list": hiddenList(p)}))
	after := p.hides(id)
	if q == nil || !q.placed || !p.placed || q.at.G != p.at.G || before == after {
		return
	}
	if after {
		s.send(marshal(map[string]any{"t": "leave", "id": id}))
		if q.sock != nil {
			q.sock.send(marshal(map[string]any{"t": "leave", "id": uid}))
		}
	} else {
		s.send(marshal(map[string]any{"t": "join", "peer": h.peerOf(q)}))
		if q.sock != nil {
			q.sock.send(marshal(map[string]any{"t": "join", "peer": h.peerOf(p)}))
		}
	}
}

// ------------------------------------------------------------------ control and shutdown

// Control listens on the control channel until ctx ends, closing the socket
// of a kicked or banned user. A failed or dropped subscription is retried
// every RetryEvery, so a Redis restart does not leave kick and ban deaf.
func (h *Hub) Control(ctx context.Context) {
	for ctx.Err() == nil {
		sub, err := h.repo.Cache.Subscribe(ctx, ControlChannel)
		if err != nil {
			h.log.Warn("live: cannot subscribe to the control channel, retrying", "err", err.Error())
		} else {
			h.listen(ctx, sub)
			sub.Close()
			if ctx.Err() == nil {
				h.log.Warn("live: the control channel dropped, resubscribing")
			}
		}
		select {
		case <-ctx.Done():
		case <-time.After(h.RetryEvery):
		}
	}
}

func (h *Hub) listen(ctx context.Context, sub Subscription) {
	for {
		select {
		case <-ctx.Done():
			return
		case b, ok := <-sub.Messages():
			if !ok {
				return
			}
			var m ControlMessage
			if json.Unmarshal(b, &m) != nil || m.User == 0 || (m.Kind != "kick" && m.Kind != "ban") {
				continue
			}
			h.Kick(m.User, m.Kind)
		}
	}
}

// Kick closes a user's socket with `bye` kicked or banned and takes them off
// the roster at once.
func (h *Hub) Kick(userID int64, kind string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	p := h.players[userID]
	if p == nil {
		return
	}
	if p.sock != nil {
		why := "kicked"
		if kind == "ban" {
			why = "banned"
		}
		p.sock.bye(why)
		p.sock = nil
	}
	h.remove(p)
}

// Close closes every socket with 1001 (going away), so clients reconnect to
// the next server; http.Server.Shutdown does not close hijacked connections.
func (h *Hub) Close() {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.closed = true
	for _, p := range h.players {
		if p.grace != nil {
			p.grace.Stop()
		}
		if p.sock != nil {
			p.sock.close(websocket.StatusGoingAway)
		}
	}
}
