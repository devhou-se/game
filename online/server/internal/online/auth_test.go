package online

import (
	"encoding/hex"
	"io"
	"net/http"
	"net/url"
	"strings"
	"testing"
)

func TestChallengeFor(t *testing.T) {
	// RFC 7636 appendix B.
	got := ChallengeFor("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk")
	if got != "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM" {
		t.Fatalf("ChallengeFor = %s", got)
	}
}

func TestSignInWholeFlow(t *testing.T) {
	e := newEnv(t)
	c := e.browser()
	verifier := RandomToken(32)
	challenge := ChallengeFor(verifier)

	resp := e.startLogin(c, otherOrigin, challenge)
	authURL := location(t, resp)
	u, _ := url.Parse(authURL)
	if got := u.Scheme + "://" + u.Host + u.Path; got != e.gh.URL+"/oauth/authorize" {
		t.Fatalf("authorize URL %s", got)
	}
	q := u.Query()
	if q.Get("client_id") != "client-id" || q.Get("redirect_uri") != e.srv.URL+"/auth/github/callback" || len(q.Get("state")) != 43 ||
		q.Get("response_type") != "code" || q.Get("scope") != "openid profile" ||
		q.Get("code_challenge_method") != "S256" || !validChallenge(q.Get("code_challenge")) || q.Get("code_challenge") == challenge {
		t.Fatalf("authorize query %v", q)
	}
	var cookie *http.Cookie
	for _, ck := range resp.Cookies() {
		if ck.Name == StateCookie {
			cookie = ck
		}
	}
	if cookie == nil || cookie.Value != q.Get("state") || cookie.Path != "/auth" || !cookie.HttpOnly ||
		cookie.SameSite != http.SameSiteLaxMode || cookie.Secure {
		t.Fatalf("state cookie %+v", cookie)
	}

	callback := e.authorize(c, authURL, url.Values{"mock_login": {"octocat"}})
	if !strings.HasPrefix(callback, e.srv.URL+"/auth/github/callback?") {
		t.Fatalf("mock sent the browser to %s", callback)
	}
	key, code := fragment(t, location(t, e.get(c, callback)), otherOrigin)
	if key != "login" || len(code) != 43 {
		t.Fatalf("fragment %s=%s", key, code)
	}

	r := e.do("POST", "/v1/session", "", map[string]string{"code": code, "verifier": verifier})
	wantStatus(t, r, http.StatusOK)
	var s sessionResponse
	r.json(t, &s)
	want := MockUser("octocat")
	if s.User != want || len(s.Token) != 43 {
		t.Fatalf("session %+v", s)
	}
	st := e.state(s.Token)
	if st.User != want || len(st.Parts) != 0 {
		t.Fatalf("state %+v", st)
	}
	if !strings.Contains(string(e.do("GET", "/v1/state", s.Token, nil).body), `"parts":{}`) {
		t.Fatal("parts is not {} when there are none")
	}

	// Only the token's hash is stored.
	sess, err := e.store.GetSession(bg(), HashToken(s.Token))
	if err != nil || sess.User.ID != want.ID {
		t.Fatalf("stored session %+v %v", sess, err)
	}
	if !e.mr.Exists("session:" + hex.EncodeToString(HashToken(s.Token))) {
		t.Fatal("session not cached")
	}

	// The log never carries the token, the codes or the state.
	logs := e.logs.String()
	for name, secret := range map[string]string{"token": s.Token, "code": code, "state": q.Get("state"), "verifier": verifier} {
		if strings.Contains(logs, secret) {
			t.Errorf("the log holds the %s", name)
		}
	}
	if !strings.Contains(logs, "path=/auth/github/callback") || !strings.Contains(logs, "path=/v1/state status=200") {
		t.Errorf("request lines missing:\n%s", logs)
	}
}

func TestSignInWithMountedMock(t *testing.T) {
	e := newEnv(t, envOptions{mounted: true})
	c := e.browser()
	verifier := RandomToken(32)
	authURL := location(t, e.startLogin(c, testOrigin, ChallengeFor(verifier)))
	if !strings.HasPrefix(authURL, e.srv.URL+"/mock-github/oauth/authorize?") {
		t.Fatalf("authorize URL %s", authURL)
	}
	// The form: one login input (octocat), the submit button, the parameters carried hidden.
	resp, err := c.Get(authURL)
	if err != nil {
		t.Fatal(err)
	}
	page, _ := io.ReadAll(resp.Body)
	resp.Body.Close()
	for _, want := range []string{`id="login" name="login" value="octocat"`, `id="authorize"`, `name="state"`, `name="redirect_uri"`, `action="authorize"`} {
		if !strings.Contains(string(page), want) {
			t.Fatalf("form lacks %s:\n%s", want, page)
		}
	}
	// Submitting the form: a GET to the same path with login and the hidden fields.
	u, _ := url.Parse(authURL)
	q := u.Query()
	q.Set("login", "hubot")
	u.RawQuery = q.Encode()
	callback := location(t, e.get(c, u.String()))
	key, code := fragment(t, location(t, e.get(c, callback)), testOrigin)
	if key != "login" {
		t.Fatalf("got %s", key)
	}
	r := e.do("POST", "/v1/session", "", map[string]string{"code": code, "verifier": verifier})
	wantStatus(t, r, http.StatusOK)
	var s sessionResponse
	r.json(t, &s)
	if s.User.Login != "hubot" || s.User.ID != MockUserID("hubot") {
		t.Fatalf("user %+v", s.User)
	}
	// A bad login re-shows the form.
	q.Set("login", "not a login!")
	u.RawQuery = q.Encode()
	if r := e.get(c, u.String()); r.StatusCode != http.StatusBadRequest {
		t.Fatalf("bad login: %d", r.StatusCode)
	}
}

func TestSignInRefusals(t *testing.T) {
	e := newEnv(t)
	good := ChallengeFor("v")

	t.Run("return_to outside the list", func(t *testing.T) {
		for _, rt := range []string{"https://evil.test", "http://frontend.test/path", "javascript:alert(1)"} {
			if r := e.startLogin(e.browser(), rt, good); r.StatusCode != http.StatusBadRequest {
				t.Errorf("%s: %d", rt, r.StatusCode)
			}
		}
	})
	t.Run("return_to defaults to the first origin", func(t *testing.T) {
		c := e.browser()
		authURL := location(t, e.startLogin(c, "", good))
		callback := e.authorize(c, authURL, url.Values{"mock_login": {"octocat"}})
		fragment(t, location(t, e.get(c, callback)), testOrigin)
	})
	t.Run("missing or malformed challenge", func(t *testing.T) {
		for _, ch := range []string{"", "short", good + "A", strings.Repeat("+", 43), good[:42] + "="} {
			if r := e.startLogin(e.browser(), testOrigin, ch); r.StatusCode != http.StatusBadRequest {
				t.Errorf("challenge %q: %d", ch, r.StatusCode)
			}
		}
	})
	t.Run("state cookie mismatch", func(t *testing.T) {
		c := e.browser()
		authURL := location(t, e.startLogin(c, otherOrigin, good))
		callback := e.authorize(c, authURL, url.Values{"mock_login": {"octocat"}})
		// Another browser (no cookie) follows the callback.
		key, v := fragment(t, location(t, e.get(e.browser(), callback)), otherOrigin)
		if key != "login_error" || v != "failed" {
			t.Fatalf("%s=%s", key, v)
		}
		// A wrong cookie value.
		c2 := e.browser()
		authURL = location(t, e.startLogin(c2, testOrigin, good))
		callback = e.authorize(c2, authURL, url.Values{"mock_login": {"octocat"}})
		su, _ := url.Parse(e.srv.URL + "/auth")
		c2.Jar.SetCookies(su, []*http.Cookie{{Name: StateCookie, Value: RandomToken(32), Path: "/auth"}})
		key, v = fragment(t, location(t, e.get(c2, callback)), testOrigin)
		if key != "login_error" || v != "failed" {
			t.Fatalf("%s=%s", key, v)
		}
	})
	t.Run("reused state", func(t *testing.T) {
		c := e.browser()
		authURL := location(t, e.startLogin(c, testOrigin, good))
		callback := e.authorize(c, authURL, url.Values{"mock_login": {"octocat"}})
		if key, _ := fragment(t, location(t, e.get(c, callback)), testOrigin); key != "login" {
			t.Fatal("first use failed")
		}
		// The same callback again, with the cookie put back.
		u, _ := url.Parse(callback)
		su, _ := url.Parse(e.srv.URL + "/auth")
		c.Jar.SetCookies(su, []*http.Cookie{{Name: StateCookie, Value: u.Query().Get("state"), Path: "/auth"}})
		key, v := fragment(t, location(t, e.get(c, callback)), testOrigin)
		if key != "login_error" || v != "failed" {
			t.Fatalf("reuse gave %s=%s", key, v)
		}
	})
	t.Run("denial", func(t *testing.T) {
		c := e.browser()
		authURL := location(t, e.startLogin(c, otherOrigin, good))
		callback := e.authorize(c, authURL, url.Values{"mock_deny": {"1"}})
		if !strings.Contains(callback, "error=access_denied") {
			t.Fatalf("mock deny went to %s", callback)
		}
		key, v := fragment(t, location(t, e.get(c, callback)), otherOrigin)
		if key != "login_error" || v != "denied" {
			t.Fatalf("%s=%s", key, v)
		}
	})
	t.Run("bad code at home", func(t *testing.T) {
		c := e.browser()
		authURL := location(t, e.startLogin(c, testOrigin, good))
		callback := e.authorize(c, authURL, url.Values{"mock_login": {"octocat"}})
		u, _ := url.Parse(callback)
		q := u.Query()
		q.Set("code", "forged")
		u.RawQuery = q.Encode()
		key, v := fragment(t, location(t, e.get(c, u.String())), testOrigin)
		if key != "login_error" || v != "failed" {
			t.Fatalf("%s=%s", key, v)
		}
	})
	t.Run("a code from another sign-in", func(t *testing.T) {
		// Home binds a code to the verifier of the sign-in that asked for it.
		c := e.browser()
		other := e.authorize(c, location(t, e.startLogin(c, testOrigin, good)), url.Values{"mock_login": {"octocat"}})
		mine := e.authorize(c, location(t, e.startLogin(c, testOrigin, good)), url.Values{"mock_login": {"octocat"}})
		ou, _ := url.Parse(other)
		u, _ := url.Parse(mine)
		q := u.Query()
		q.Set("code", ou.Query().Get("code"))
		u.RawQuery = q.Encode()
		key, v := fragment(t, location(t, e.get(c, u.String())), testOrigin)
		if key != "login_error" || v != "failed" {
			t.Fatalf("%s=%s", key, v)
		}
	})
	t.Run("no state at all", func(t *testing.T) {
		key, v := fragment(t, location(t, e.get(e.browser(), e.srv.URL+"/auth/github/callback?code=x")), testOrigin)
		if key != "login_error" || v != "failed" {
			t.Fatalf("%s=%s", key, v)
		}
	})
}

func TestSessionExchange(t *testing.T) {
	e := newEnv(t)
	post := func(code, verifier string) apiResponse {
		return e.do("POST", "/v1/session", "", map[string]string{"code": code, "verifier": verifier})
	}

	t.Run("wrong verifier, then the right one", func(t *testing.T) {
		verifier := RandomToken(32)
		code := e.loginCode("octocat", verifier)
		wantStatus(t, post(code, RandomToken(32)), http.StatusBadRequest)
		// The code was used up by the failed try.
		wantStatus(t, post(code, verifier), http.StatusBadRequest)
	})
	t.Run("right verifier", func(t *testing.T) {
		verifier := RandomToken(32)
		code := e.loginCode("octocat", verifier)
		wantStatus(t, post(code, verifier), http.StatusOK)
	})
	t.Run("reused login code", func(t *testing.T) {
		verifier := RandomToken(32)
		code := e.loginCode("octocat", verifier)
		wantStatus(t, post(code, verifier), http.StatusOK)
		wantStatus(t, post(code, verifier), http.StatusBadRequest)
	})
	t.Run("expired login code", func(t *testing.T) {
		verifier := RandomToken(32)
		code := e.loginCode("octocat", verifier)
		e.mr.FastForward(LoginCodeTTL + 1)
		wantStatus(t, post(code, verifier), http.StatusBadRequest)
	})
	t.Run("unknown code, missing verifier, junk body", func(t *testing.T) {
		wantStatus(t, post(RandomToken(32), "v"), http.StatusBadRequest)
		verifier := RandomToken(32)
		code := e.loginCode("octocat", verifier)
		wantStatus(t, post(code, ""), http.StatusBadRequest)
		wantStatus(t, post("", verifier), http.StatusBadRequest)
		wantStatus(t, e.do("POST", "/v1/session", "", "{not json"), http.StatusBadRequest)
	})
	t.Run("a login change follows", func(t *testing.T) {
		// GitHub renames keep the id; the mock derives the id from the
		// lower-cased login, so a change of case stands in for a rename.
		_, u1 := e.signIn("Octocat")
		tok, u2 := e.signIn("octocat")
		if u1.ID != u2.ID || u2.Login != "octocat" || e.state(tok).User.Login != "octocat" {
			t.Fatalf("%+v %+v", u1, u2)
		}
	})
}
