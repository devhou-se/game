// Package online is the backend of the online site (mmo.devhou.se): GitHub
// sign-in, bearer sessions, and compare-and-swap on the parts of a player's
// save. Postgres is the record; Redis sits in front of it.
package online

import (
	"errors"
	"fmt"
	"net"
	"net/url"
	"strconv"
	"strings"
	"time"
)

// Config is the server's environment, validated by ConfigFromEnv.
type Config struct {
	PublicURL        string   // the backend's own origin, no trailing slash
	FrontendOrigins  []string // CORS and sign-in return targets; the first is the default
	HomeURL          string   // https://home.devhou.se, which signs players in, or <PUBLIC_URL>/mock-github
	HomeClientID     string
	HomeClientSecret string
	DatabaseURL      string
	RedisURL         string
	ListenAddr       string
	SessionTTL       time.Duration
	GitHubMock       bool
	DevMemory        bool
}

// MockGitHubPath is where GITHUB_MOCK=1 mounts the mock GitHub.
const MockGitHubPath = "/mock-github"

// DefaultHomeURL and DefaultHomeClientID are HOME_URL and HOME_CLIENT_ID when
// they are not set.
const (
	DefaultHomeURL      = "https://home.devhou.se"
	DefaultHomeClientID = "online"
)

// DefaultListenAddr is LISTEN_ADDR when it is not set.
const DefaultListenAddr = ":8080"

// ConfigFromEnv reads and checks the environment through getenv (os.Getenv).
func ConfigFromEnv(getenv func(string) string) (Config, error) {
	var errs []error
	c := Config{
		HomeClientID:     strings.TrimSpace(getenv("HOME_CLIENT_ID")),
		HomeClientSecret: strings.TrimSpace(getenv("HOME_CLIENT_SECRET")),
		DatabaseURL:      strings.TrimSpace(getenv("DATABASE_URL")),
		RedisURL:         strings.TrimSpace(getenv("REDIS_URL")),
		ListenAddr:       strings.TrimSpace(getenv("LISTEN_ADDR")),
		SessionTTL:       720 * time.Hour,
	}
	if c.HomeClientID == "" {
		c.HomeClientID = DefaultHomeClientID
	}
	if c.ListenAddr == "" {
		c.ListenAddr = DefaultListenAddr
	}
	if _, _, err := net.SplitHostPort(c.ListenAddr); err != nil {
		errs = append(errs, fmt.Errorf("LISTEN_ADDR %q: %v", c.ListenAddr, err))
	}

	pub, err := parseOrigin(getenv("PUBLIC_URL"))
	if err != nil {
		errs = append(errs, fmt.Errorf("PUBLIC_URL: %v", err))
	}
	c.PublicURL = pub

	for _, o := range strings.Split(getenv("FRONTEND_ORIGINS"), ",") {
		if strings.TrimSpace(o) == "" {
			continue
		}
		origin, err := parseOrigin(o)
		if err != nil {
			errs = append(errs, fmt.Errorf("FRONTEND_ORIGINS %q: %v", strings.TrimSpace(o), err))
			continue
		}
		c.FrontendOrigins = append(c.FrontendOrigins, origin)
	}
	if len(c.FrontendOrigins) == 0 {
		errs = append(errs, errors.New("FRONTEND_ORIGINS: at least one origin is required"))
	}

	if v := strings.TrimSpace(getenv("SESSION_TTL")); v != "" {
		d, err := time.ParseDuration(v)
		if err != nil || d <= 0 {
			errs = append(errs, fmt.Errorf("SESSION_TTL %q: a positive duration such as 720h", v))
		} else {
			c.SessionTTL = d
		}
	}

	if c.GitHubMock, err = parseFlag(getenv("GITHUB_MOCK")); err != nil {
		errs = append(errs, fmt.Errorf("GITHUB_MOCK: %v", err))
	}
	if c.DevMemory, err = parseFlag(getenv("DEV_MEMORY")); err != nil {
		errs = append(errs, fmt.Errorf("DEV_MEMORY: %v", err))
	}
	if (c.GitHubMock || c.DevMemory) && pub != "" && !isLocalOrigin(pub) {
		errs = append(errs, errors.New("GITHUB_MOCK and DEV_MEMORY are for local runs only: PUBLIC_URL's host must be localhost, 127.0.0.1 or ::1"))
	}

	if c.GitHubMock {
		c.HomeURL = pub + MockGitHubPath
		if c.HomeClientSecret == "" {
			c.HomeClientSecret = "mock-secret"
		}
	} else {
		home := getenv("HOME_URL")
		if strings.TrimSpace(home) == "" {
			home = DefaultHomeURL
		}
		if c.HomeURL, err = parseOrigin(home); err != nil {
			errs = append(errs, fmt.Errorf("HOME_URL: %v", err))
		}
		if c.HomeClientSecret == "" {
			errs = append(errs, errors.New("HOME_CLIENT_SECRET is required unless GITHUB_MOCK=1"))
		}
	}

	if !c.DevMemory {
		if c.DatabaseURL == "" {
			errs = append(errs, errors.New("DATABASE_URL is required unless DEV_MEMORY=1"))
		}
		if c.RedisURL == "" {
			errs = append(errs, errors.New("REDIS_URL is required unless DEV_MEMORY=1"))
		}
	}
	if len(errs) > 0 {
		return Config{}, errors.Join(errs...)
	}
	return c, nil
}

// CallbackURL is the return address home.devhou.se has for the game.
func (c Config) CallbackURL() string { return c.PublicURL + "/auth/github/callback" }

// SecureCookies is true when the backend is served over https.
func (c Config) SecureCookies() bool { return strings.HasPrefix(c.PublicURL, "https://") }

// parseOrigin accepts an http(s) origin with no path, query or fragment and
// returns it without a trailing slash.
func parseOrigin(s string) (string, error) {
	s = strings.TrimSpace(s)
	if s == "" {
		return "", errors.New("required")
	}
	u, err := url.Parse(s)
	if err != nil {
		return "", err
	}
	if u.Scheme != "http" && u.Scheme != "https" {
		return "", errors.New("must be an http or https origin")
	}
	if u.Host == "" || u.User != nil || (u.Path != "" && u.Path != "/") || u.RawQuery != "" || u.Fragment != "" {
		return "", errors.New("must be an origin such as https://example.com, with no path")
	}
	return u.Scheme + "://" + strings.ToLower(u.Host), nil
}

func isLocalOrigin(origin string) bool {
	u, err := url.Parse(origin)
	if err != nil {
		return false
	}
	switch u.Hostname() {
	case "localhost", "127.0.0.1", "::1":
		return true
	}
	return false
}

func parseFlag(v string) (bool, error) {
	v = strings.TrimSpace(v)
	if v == "" {
		return false, nil
	}
	b, err := strconv.ParseBool(v)
	if err != nil {
		return false, fmt.Errorf("%q: use 1 or 0", v)
	}
	return b, nil
}

// HealthURL is the URL `devhouse-online healthcheck` asks: /healthz on the
// loopback address at LISTEN_ADDR's port.
func HealthURL(listenAddr string) (string, error) {
	if listenAddr == "" {
		listenAddr = DefaultListenAddr
	}
	_, port, err := net.SplitHostPort(listenAddr)
	if err != nil {
		return "", err
	}
	if port == "" {
		port = "8080"
	}
	return "http://127.0.0.1:" + port + "/healthz", nil
}
