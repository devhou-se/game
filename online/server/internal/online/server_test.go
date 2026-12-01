package online

import (
	"net/http"
	"strconv"
	"strings"
	"testing"
	"time"
)

func TestCORS(t *testing.T) {
	e := newEnv(t)
	tok, _ := e.signIn("octocat")

	t.Run("allowed", func(t *testing.T) {
		for _, origin := range []string{testOrigin, otherOrigin} {
			r := e.do("GET", "/v1/state", tok, nil, "Origin", origin)
			wantStatus(t, r, http.StatusOK)
			if r.header.Get("Access-Control-Allow-Origin") != origin || !strings.Contains(strings.Join(r.header.Values("Vary"), ","), "Origin") {
				t.Fatalf("headers %v", r.header)
			}
			if r.header.Get("Access-Control-Allow-Credentials") != "" {
				t.Fatal("credentials allowed")
			}
		}
	})
	t.Run("refused", func(t *testing.T) {
		for _, origin := range []string{"https://evil.test", "http://frontend.test:8080", "null"} {
			r := e.do("GET", "/v1/state", tok, nil, "Origin", origin)
			if r.header.Get("Access-Control-Allow-Origin") != "" {
				t.Fatalf("%s allowed", origin)
			}
			if r.header.Get("Vary") != "Origin" {
				t.Fatalf("no Vary for %s", origin)
			}
			p := e.do("OPTIONS", "/v1/state/shop", "", nil, "Origin", origin, "Access-Control-Request-Method", "PUT")
			wantStatus(t, p, http.StatusNoContent)
			if p.header.Get("Access-Control-Allow-Origin") != "" || p.header.Get("Access-Control-Allow-Methods") != "" {
				t.Fatalf("preflight for %s allowed: %v", origin, p.header)
			}
		}
	})
	t.Run("preflight", func(t *testing.T) {
		for _, path := range []string{"/v1/state/shop", "/v1/session", "/v1/state"} {
			p := e.do("OPTIONS", path, "", nil, "Origin", testOrigin,
				"Access-Control-Request-Method", "PUT", "Access-Control-Request-Headers", "authorization,content-type")
			wantStatus(t, p, http.StatusNoContent)
			want := map[string]string{
				"Access-Control-Allow-Origin":  testOrigin,
				"Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
				"Access-Control-Allow-Headers": "Authorization, Content-Type",
				"Access-Control-Max-Age":       "7200",
			}
			for k, v := range want {
				if got := p.header.Get(k); got != v {
					t.Errorf("%s %s = %q, want %q", path, k, got, v)
				}
			}
		}
	})
}

func TestHealthz(t *testing.T) {
	e := newEnv(t)
	r := e.do("GET", "/healthz", "", nil)
	wantStatus(t, r, http.StatusOK)
	if string(r.body) != "{\"ok\":true,\"redis\":true}\n" {
		t.Fatalf("healthz %s", r.body)
	}
}

func TestMockGitHubNotMountedByDefault(t *testing.T) {
	e := newEnv(t)
	r := e.do("GET", "/mock-github/login/oauth/authorize?redirect_uri=http://x/&state=s", "", nil)
	wantStatus(t, r, http.StatusNotFound)
}

func TestLogLine(t *testing.T) {
	e := newEnv(t)
	tok, user := e.signIn("octocat")
	e.do("GET", "/v1/state?secret=xyz", tok, nil)
	logs := e.logs.String()
	var line string
	for _, l := range strings.Split(logs, "\n") {
		if strings.Contains(l, "method=GET path=/v1/state ") {
			line = l
		}
	}
	if line == "" || strings.Contains(logs, "xyz") || strings.Contains(logs, tok) {
		t.Fatalf("log:\n%s", logs)
	}
	for _, want := range []string{"status=200", "ms=", "user=" + strconv.FormatInt(user.ID, 10)} {
		if !strings.Contains(line, want) {
			t.Fatalf("line %q lacks %s", line, want)
		}
	}
}

func env(m map[string]string) func(string) string {
	return func(k string) string { return m[k] }
}

func TestConfig(t *testing.T) {
	base := func() map[string]string {
		return map[string]string{
			"PUBLIC_URL":           "https://mmo.devh.se",
			"FRONTEND_ORIGINS":     "https://mmo.devhou.se, https://devhouse-mmo.web.app/",
			"GITHUB_CLIENT_ID":     "id",
			"GITHUB_CLIENT_SECRET": "secret",
			"DATABASE_URL":         "postgres://x@postgres/devhouse",
			"REDIS_URL":            "redis://redis:6379/0",
		}
	}
	c, err := ConfigFromEnv(env(base()))
	if err != nil {
		t.Fatal(err)
	}
	if c.ListenAddr != ":8080" || c.SessionTTL != 720*time.Hour || c.GitHubWebBase != "https://github.com" ||
		c.GitHubAPIBase != "https://api.github.com" || c.CallbackURL() != "https://mmo.devh.se/auth/github/callback" ||
		!c.SecureCookies() || strings.Join(c.FrontendOrigins, " ") != "https://mmo.devhou.se https://devhouse-mmo.web.app" {
		t.Fatalf("%+v", c)
	}

	t.Run("mock and memory refused on a public PUBLIC_URL", func(t *testing.T) {
		for _, flag := range []string{"GITHUB_MOCK", "DEV_MEMORY"} {
			m := base()
			m[flag] = "1"
			if _, err := ConfigFromEnv(env(m)); err == nil || !strings.Contains(err.Error(), "local runs only") {
				t.Errorf("%s=1 on https://mmo.devh.se: %v", flag, err)
			}
			for _, pub := range []string{"http://localhost.evil.test:8080", "http://10.0.0.1:8080"} {
				m["PUBLIC_URL"] = pub
				if _, err := ConfigFromEnv(env(m)); err == nil {
					t.Errorf("%s=1 on %s accepted", flag, pub)
				}
			}
		}
	})
	t.Run("mock and memory on localhost", func(t *testing.T) {
		for _, pub := range []string{"http://localhost:8080", "http://127.0.0.1:9000", "http://[::1]:8080"} {
			c, err := ConfigFromEnv(env(map[string]string{
				"PUBLIC_URL": pub, "FRONTEND_ORIGINS": "http://127.0.0.1:8000",
				"GITHUB_MOCK": "1", "DEV_MEMORY": "1",
			}))
			if err != nil {
				t.Fatalf("%s: %v", pub, err)
			}
			if c.GitHubWebBase != pub+"/mock-github" || c.GitHubAPIBase != pub+"/mock-github" || !c.DevMemory {
				t.Fatalf("%+v", c)
			}
		}
	})
	t.Run("required", func(t *testing.T) {
		for _, k := range []string{"PUBLIC_URL", "FRONTEND_ORIGINS", "GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET", "DATABASE_URL", "REDIS_URL"} {
			m := base()
			delete(m, k)
			if _, err := ConfigFromEnv(env(m)); err == nil {
				t.Errorf("no %s accepted", k)
			}
		}
	})
	t.Run("malformed", func(t *testing.T) {
		for k, v := range map[string]string{
			"PUBLIC_URL":       "https://mmo.devh.se/api",
			"FRONTEND_ORIGINS": "mmo.devhou.se",
			"SESSION_TTL":      "forever",
			"LISTEN_ADDR":      "8080",
			"GITHUB_MOCK":      "yes please",
		} {
			m := base()
			m[k] = v
			if _, err := ConfigFromEnv(env(m)); err == nil {
				t.Errorf("%s=%q accepted", k, v)
			}
		}
	})
}

func TestHealthURL(t *testing.T) {
	for in, want := range map[string]string{
		"":               "http://127.0.0.1:8080/healthz",
		":8080":          "http://127.0.0.1:8080/healthz",
		"0.0.0.0:9000":   "http://127.0.0.1:9000/healthz",
		"127.0.0.1:1234": "http://127.0.0.1:1234/healthz",
	} {
		got, err := HealthURL(in)
		if err != nil || got != want {
			t.Errorf("HealthURL(%q) = %q, %v", in, got, err)
		}
	}
}
