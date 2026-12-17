package online

import (
	"encoding/json"
	"hash/fnv"
	"html/template"
	"net/http"
	"net/url"
	"regexp"
	"strconv"
	"strings"
	"sync"
)

// MockGitHub stands in for the GitHub sign-in at home.devhou.se in tests and local
// runs (GITHUB_MOCK=1 mounts it at /mock-github). Routes, relative to where
// it is mounted:
//
//	GET  /oauth/authorize           a one-field form (login, default octocat);
//	                                its submit, or mock_login=<login>, redirects to
//	                                redirect_uri?code=..&state=..; mock_deny=1
//	                                redirects with error=access_denied&state=..
//	POST /oauth/token               code and PKCE verifier -> {"access_token",
//	                                "token_type"} (errors as 400 {"error"})
//	GET  /oauth/userinfo            {sub, preferred_username, name, picture};
//	                                the sub is derived from the login
type MockGitHub struct {
	mu     sync.Mutex
	codes  map[string]mockCode // single use
	tokens map[string]string   // access token -> login
}

type mockCode struct{ login, challenge, redirect string }

// NewMockGitHub returns a mock with no codes or tokens.
func NewMockGitHub() *MockGitHub {
	return &MockGitHub{codes: map[string]mockCode{}, tokens: map[string]string{}}
}

var mockLoginRe = regexp.MustCompile(`^[A-Za-z0-9-]{1,39}$`)

// MockUserID is the id the mock gives a login: an FNV-1a hash of the
// lower-cased login (GitHub logins ignore case) folded into a positive int53.
func MockUserID(login string) int64 {
	h := fnv.New64a()
	h.Write([]byte(strings.ToLower(login)))
	id := int64(h.Sum64() & (1<<53 - 1))
	if id == 0 {
		id = 1
	}
	return id
}

// MockUser is the account the mock signs in for a login.
func MockUser(login string) User {
	id := MockUserID(login)
	return User{
		ID:        id,
		Login:     login,
		Name:      login,
		AvatarURL: "https://avatars.githubusercontent.com/u/" + strconv.FormatInt(id, 10),
	}
}

func (m *MockGitHub) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	switch {
	case r.URL.Path == "/oauth/authorize" && (r.Method == http.MethodGet || r.Method == http.MethodHead):
		m.authorize(w, r)
	case r.URL.Path == "/oauth/token" && r.Method == http.MethodPost:
		m.accessToken(w, r)
	case r.URL.Path == "/oauth/userinfo" && r.Method == http.MethodGet:
		m.user(w, r)
	default:
		http.NotFound(w, r)
	}
}

var mockAuthorizePage = template.Must(template.New("authorize").Parse(`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mock GitHub: authorize</title>
<style>
body { font-family: sans-serif; background: #0d1117; color: #e6edf3; display: flex; justify-content: center; padding: 48px 16px; }
form { background: #161b22; border: 1px solid #30363d; border-radius: 6px; padding: 24px; width: 100%; max-width: 340px; }
h1 { font-size: 20px; margin: 0 0 16px; }
label { display: block; margin-bottom: 8px; }
input[type=text] { width: 100%; box-sizing: border-box; padding: 8px; font-size: 16px; margin-bottom: 16px; }
button { padding: 10px 16px; font-size: 16px; margin-right: 8px; }
.error { color: #f85149; }
</style></head>
<body><form method="get" action="authorize">
<h1>Mock GitHub</h1>
<p>Sign in to the devhouse game as any login. This is the test stand-in for GitHub.</p>
{{if .Error}}<p class="error">{{.Error}}</p>{{end}}
<label for="login">Login</label>
<input type="text" id="login" name="login" value="{{.Login}}" autocomplete="off" autocapitalize="off" spellcheck="false">
{{range .Hidden}}<input type="hidden" name="{{.Name}}" value="{{.Value}}">
{{end}}<button type="submit" id="authorize">Authorize</button>
<button type="submit" id="deny" name="mock_deny" value="1">Deny</button>
</form></body></html>
`))

type mockHidden struct{ Name, Value string }

func (m *MockGitHub) authorize(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query()
	redirect, err := url.Parse(q.Get("redirect_uri"))
	if err != nil || (redirect.Scheme != "http" && redirect.Scheme != "https") || redirect.Host == "" {
		http.Error(w, "redirect_uri must be an absolute http(s) URL", http.StatusBadRequest)
		return
	}
	if q.Get("response_type") != "code" || q.Get("code_challenge_method") != "S256" || !validChallenge(q.Get("code_challenge")) {
		http.Error(w, "a code with an S256 challenge is required", http.StatusBadRequest)
		return
	}
	state := q.Get("state")
	back := func(params url.Values) {
		rq := redirect.Query()
		for k, v := range params {
			rq[k] = v
		}
		rq.Set("state", state)
		redirect.RawQuery = rq.Encode()
		http.Redirect(w, r, redirect.String(), http.StatusFound)
	}
	if q.Get("mock_deny") == "1" {
		back(url.Values{
			"error":             {"access_denied"},
			"error_description": {"The user has denied your application access."},
		})
		return
	}
	login := q.Get("mock_login")
	if login == "" {
		login = q.Get("login")
	}
	_, submitted := q["login"]
	if login == "" && !submitted {
		m.form(w, q, "octocat", "", http.StatusOK)
		return
	}
	if !mockLoginRe.MatchString(login) {
		m.form(w, q, login, "A login is 1 to 39 letters, digits or dashes.", http.StatusBadRequest)
		return
	}
	code := RandomToken(16)
	m.mu.Lock()
	m.codes[code] = mockCode{login, q.Get("code_challenge"), q.Get("redirect_uri")}
	m.mu.Unlock()
	back(url.Values{"code": {code}})
}

func (m *MockGitHub) form(w http.ResponseWriter, q url.Values, login, msg string, status int) {
	var hidden []mockHidden
	for _, k := range []string{"response_type", "client_id", "redirect_uri", "state", "scope", "code_challenge", "code_challenge_method"} {
		if v := q.Get(k); v != "" {
			hidden = append(hidden, mockHidden{k, v})
		}
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_ = mockAuthorizePage.Execute(w, struct {
		Login, Error string
		Hidden       []mockHidden
	}{login, msg, hidden})
}

func (m *MockGitHub) accessToken(w http.ResponseWriter, r *http.Request) {
	r.Body = http.MaxBytesReader(w, r.Body, 1<<16)
	code := r.PostFormValue("code")
	m.mu.Lock()
	c, ok := m.codes[code]
	delete(m.codes, code)
	ok = ok && r.PostFormValue("grant_type") == "authorization_code" &&
		r.PostFormValue("redirect_uri") == c.redirect && ChallengeFor(r.PostFormValue("code_verifier")) == c.challenge
	var token string
	if ok {
		token = RandomToken(24)
		m.tokens[token] = c.login
	}
	m.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	if !ok {
		w.WriteHeader(http.StatusBadRequest)
		_, _ = w.Write([]byte(`{"error":"invalid_grant"}`))
		return
	}
	_ = json.NewEncoder(w).Encode(map[string]string{"access_token": token, "token_type": "Bearer"})
}

func (m *MockGitHub) user(w http.ResponseWriter, r *http.Request) {
	token := strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer ")
	m.mu.Lock()
	login, ok := m.tokens[token]
	m.mu.Unlock()
	w.Header().Set("Content-Type", "application/json")
	if !ok {
		w.WriteHeader(http.StatusUnauthorized)
		_, _ = w.Write([]byte(`{"error":"invalid_token"}`))
		return
	}
	u := MockUser(login)
	_ = json.NewEncoder(w).Encode(map[string]string{
		"sub": strconv.FormatInt(u.ID, 10), "preferred_username": u.Login, "name": u.Name, "picture": u.AvatarURL,
	})
}
