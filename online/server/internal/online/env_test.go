package online

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"log/slog"
	"net/http"
	"net/http/cookiejar"
	"net/http/httptest"
	"net/url"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/alicebob/miniredis/v2"
)

const testOrigin = "http://frontend.test"
const otherOrigin = "http://phone.test"

// fakeClock is the clock of the memory store, the memory cache and the repo.
type fakeClock struct {
	mu sync.Mutex
	t  time.Time
}

func (c *fakeClock) Now() time.Time {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.t
}

func (c *fakeClock) Advance(d time.Duration) {
	c.mu.Lock()
	c.t = c.t.Add(d)
	c.mu.Unlock()
}

// syncBuffer collects the log, safely across the server's goroutines.
type syncBuffer struct {
	mu sync.Mutex
	b  bytes.Buffer
}

func (s *syncBuffer) Write(p []byte) (int, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.b.Write(p)
}

func (s *syncBuffer) String() string {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.b.String()
}

type testEnv struct {
	t     *testing.T
	cfg   Config
	api   *Server
	srv   *httptest.Server
	gh    *httptest.Server // the mock GitHub, on its own server
	store Store
	mr    *miniredis.Miniredis // nil when the cache is not miniredis
	cache Cache
	repo  *Repo
	clock *fakeClock
	logs  *syncBuffer
}

type envOptions struct {
	store Store // default: a MemStore on the fake clock
	cache Cache // default: a RedisCache on miniredis
	// mounted serves the mock GitHub from the server itself (GITHUB_MOCK=1)
	// instead of from a server of its own.
	mounted bool
}

func newEnv(t *testing.T, opts ...envOptions) *testEnv {
	t.Helper()
	var o envOptions
	if len(opts) > 0 {
		o = opts[0]
	}
	e := &testEnv{t: t, clock: &fakeClock{t: time.Now()}, logs: &syncBuffer{}}
	if o.store == nil {
		ms := NewMemStore()
		ms.Now = e.clock.Now
		o.store = ms
	}
	if o.cache == nil {
		e.mr = miniredis.RunT(t)
		rc, err := NewRedisCache("redis://" + e.mr.Addr() + "/0")
		if err != nil {
			t.Fatal(err)
		}
		t.Cleanup(func() { rc.Close() })
		o.cache = rc
	}
	e.store, e.cache = o.store, o.cache

	var handler http.Handler
	e.srv = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		handler.ServeHTTP(w, r)
	}))
	t.Cleanup(e.srv.Close)
	e.cfg = Config{
		PublicURL:       e.srv.URL,
		FrontendOrigins: []string{testOrigin, otherOrigin},
		GitHubClientID:  "client-id",
		GitHubSecret:    "client-secret",
		SessionTTL:      720 * time.Hour,
		ListenAddr:      ":0",
	}
	if o.mounted {
		e.cfg.GitHubMock = true
		e.cfg.GitHubWebBase = e.srv.URL + MockGitHubPath
		e.cfg.GitHubAPIBase = e.srv.URL + MockGitHubPath
	} else {
		e.gh = httptest.NewServer(NewMockGitHub())
		t.Cleanup(e.gh.Close)
		e.cfg.GitHubWebBase = e.gh.URL
		e.cfg.GitHubAPIBase = e.gh.URL
	}
	log := slog.New(slog.NewTextHandler(e.logs, nil))
	e.repo = NewRepo(e.store, e.cache, log, e.cfg.SessionTTL)
	e.repo.Now = e.clock.Now
	e.api = NewServer(e.cfg, e.repo, NewGitHub(e.cfg), log)
	handler = e.api
	return e
}

// browser is a client that keeps cookies and does not follow redirects.
func (e *testEnv) browser() *http.Client {
	jar, _ := cookiejar.New(nil)
	return &http.Client{
		Jar:           jar,
		CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
		Timeout:       10 * time.Second,
	}
}

func (e *testEnv) get(c *http.Client, u string) *http.Response {
	e.t.Helper()
	resp, err := c.Get(u)
	if err != nil {
		e.t.Fatal(err)
	}
	io.Copy(io.Discard, resp.Body)
	resp.Body.Close()
	return resp
}

func location(t *testing.T, resp *http.Response) string {
	t.Helper()
	if resp.StatusCode != http.StatusFound {
		t.Fatalf("want 302, got %d", resp.StatusCode)
	}
	return resp.Header.Get("Location")
}

// startLogin is GET /auth/github/login; it returns the response (302 to the
// authorize page when it worked).
func (e *testEnv) startLogin(c *http.Client, returnTo, challenge string) *http.Response {
	q := url.Values{}
	if returnTo != "" {
		q.Set("return_to", returnTo)
	}
	if challenge != "" {
		q.Set("challenge", challenge)
	}
	return e.get(c, e.srv.URL+"/auth/github/login?"+q.Encode())
}

// authorize answers the mock's authorize page with extra parameters and
// returns where it sends the browser (the callback).
func (e *testEnv) authorize(c *http.Client, authorizeURL string, extra url.Values) string {
	e.t.Helper()
	u, err := url.Parse(authorizeURL)
	if err != nil {
		e.t.Fatal(err)
	}
	q := u.Query()
	for k, v := range extra {
		q[k] = v
	}
	u.RawQuery = q.Encode()
	return location(e.t, e.get(c, u.String()))
}

// fragment reads `#login=` or `#login_error=` from a redirect to the frontend.
func fragment(t *testing.T, loc, wantOrigin string) (key, value string) {
	t.Helper()
	if !strings.HasPrefix(loc, wantOrigin+"/#") {
		t.Fatalf("redirect %q is not to %s/#…", loc, wantOrigin)
	}
	key, value, _ = strings.Cut(strings.TrimPrefix(loc, wantOrigin+"/#"), "=")
	return key, value
}

// loginCode signs in at the mock as login and returns the one-time code the
// callback hands the frontend.
func (e *testEnv) loginCode(login, verifier string) string {
	e.t.Helper()
	c := e.browser()
	authURL := location(e.t, e.startLogin(c, testOrigin, ChallengeFor(verifier)))
	callback := e.authorize(c, authURL, url.Values{"mock_login": {login}})
	key, code := fragment(e.t, location(e.t, e.get(c, callback)), testOrigin)
	if key != "login" {
		e.t.Fatalf("callback gave %s", key)
	}
	return code
}

type apiResponse struct {
	status int
	header http.Header
	body   []byte
}

func (r apiResponse) json(t *testing.T, v any) {
	t.Helper()
	if err := json.Unmarshal(r.body, v); err != nil {
		t.Fatalf("body %q: %v", r.body, err)
	}
}

func (e *testEnv) do(method, path, token string, body any, header ...string) apiResponse {
	e.t.Helper()
	var rd io.Reader
	switch b := body.(type) {
	case nil:
	case string:
		rd = strings.NewReader(b)
	case []byte:
		rd = bytes.NewReader(b)
	default:
		raw, err := json.Marshal(b)
		if err != nil {
			e.t.Fatal(err)
		}
		rd = bytes.NewReader(raw)
	}
	req, err := http.NewRequest(method, e.srv.URL+path, rd)
	if err != nil {
		e.t.Fatal(err)
	}
	if rd != nil {
		req.Header.Set("Content-Type", "application/json")
	}
	if token != "" {
		req.Header.Set("Authorization", "Bearer "+token)
	}
	for i := 0; i+1 < len(header); i += 2 {
		req.Header.Set(header[i], header[i+1])
	}
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		e.t.Fatal(err)
	}
	defer resp.Body.Close()
	raw, _ := io.ReadAll(resp.Body)
	return apiResponse{status: resp.StatusCode, header: resp.Header, body: raw}
}

// signIn goes through the whole sign-in as login and returns the token.
func (e *testEnv) signIn(login string) (string, User) {
	e.t.Helper()
	verifier := RandomToken(32)
	code := e.loginCode(login, verifier)
	resp := e.do("POST", "/v1/session", "", map[string]string{"code": code, "verifier": verifier})
	if resp.status != http.StatusOK {
		e.t.Fatalf("POST /v1/session: %d %s", resp.status, resp.body)
	}
	var s sessionResponse
	resp.json(e.t, &s)
	if s.Token == "" {
		e.t.Fatal("no token")
	}
	return s.Token, s.User
}

type putBody struct {
	WID  string          `json:"wid"`
	Base int64           `json:"base"`
	TS   int64           `json:"ts"`
	Data json.RawMessage `json:"data"`
}

func (e *testEnv) put(token, part string, b putBody) apiResponse {
	e.t.Helper()
	return e.do("PUT", "/v1/state/"+part, token, b)
}

func (e *testEnv) state(token string) stateResponse {
	e.t.Helper()
	resp := e.do("GET", "/v1/state", token, nil)
	if resp.status != http.StatusOK {
		e.t.Fatalf("GET /v1/state: %d %s", resp.status, resp.body)
	}
	var s stateResponse
	resp.json(e.t, &s)
	return s
}

func wantStatus(t *testing.T, r apiResponse, want int) {
	t.Helper()
	if r.status != want {
		t.Fatalf("want %d, got %d: %s", want, r.status, r.body)
	}
}

func revOf(t *testing.T, r apiResponse) int64 {
	t.Helper()
	wantStatus(t, r, http.StatusOK)
	var v struct {
		Rev int64 `json:"rev"`
	}
	r.json(t, &v)
	return v.Rev
}

func bg() context.Context { return context.Background() }
