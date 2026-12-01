package online

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strings"
	"time"
)

// GitHub is the OAuth client: the authorize URL, the code exchange and the
// one read of /user. No scope is asked; the access token is dropped after.
type GitHub struct {
	WebBase      string // https://github.com
	APIBase      string // https://api.github.com
	ClientID     string
	ClientSecret string
	HTTP         *http.Client
}

const userAgent = "devhouse-online"

// NewGitHub is the client for cfg's GitHub (or its mock).
func NewGitHub(cfg Config) *GitHub {
	return &GitHub{
		WebBase:      strings.TrimRight(cfg.GitHubWebBase, "/"),
		APIBase:      strings.TrimRight(cfg.GitHubAPIBase, "/"),
		ClientID:     cfg.GitHubClientID,
		ClientSecret: cfg.GitHubSecret,
		HTTP:         &http.Client{Timeout: 10 * time.Second},
	}
}

// AuthorizeURL is where the browser is sent to sign in.
func (g *GitHub) AuthorizeURL(redirectURI, state string) string {
	q := url.Values{}
	q.Set("client_id", g.ClientID)
	q.Set("redirect_uri", redirectURI)
	q.Set("state", state)
	return g.WebBase + "/login/oauth/authorize?" + q.Encode()
}

// Exchange trades an authorization code for an access token. GitHub answers
// its errors with 200 and an "error" in the body.
func (g *GitHub) Exchange(ctx context.Context, code, redirectURI string) (string, error) {
	form := url.Values{}
	form.Set("client_id", g.ClientID)
	form.Set("client_secret", g.ClientSecret)
	form.Set("code", code)
	form.Set("redirect_uri", redirectURI)
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, g.WebBase+"/login/oauth/access_token",
		strings.NewReader(form.Encode()))
	if err != nil {
		return "", err
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.Header.Set("Accept", "application/json")
	req.Header.Set("User-Agent", userAgent)
	var body struct {
		AccessToken string `json:"access_token"`
		Error       string `json:"error"`
	}
	if err := g.do(req, &body); err != nil {
		return "", fmt.Errorf("token exchange: %w", err)
	}
	if body.Error != "" {
		return "", fmt.Errorf("token exchange: %s", body.Error)
	}
	if body.AccessToken == "" {
		return "", errors.New("token exchange: no access_token")
	}
	return body.AccessToken, nil
}

// User reads the signed-in account.
func (g *GitHub) User(ctx context.Context, token string) (User, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, g.APIBase+"/user", nil)
	if err != nil {
		return User{}, err
	}
	req.Header.Set("Authorization", "Bearer "+token)
	req.Header.Set("Accept", "application/vnd.github+json")
	req.Header.Set("X-GitHub-Api-Version", "2022-11-28")
	req.Header.Set("User-Agent", userAgent)
	var body struct {
		ID        int64   `json:"id"`
		Login     string  `json:"login"`
		Name      *string `json:"name"`
		AvatarURL string  `json:"avatar_url"`
	}
	if err := g.do(req, &body); err != nil {
		return User{}, fmt.Errorf("user: %w", err)
	}
	if body.ID <= 0 || body.Login == "" {
		return User{}, errors.New("user: no id or login")
	}
	u := User{ID: body.ID, Login: body.Login, AvatarURL: body.AvatarURL}
	if body.Name != nil {
		u.Name = *body.Name
	}
	return u, nil
}

func (g *GitHub) do(req *http.Request, into any) error {
	resp, err := g.HTTP.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	raw, err := io.ReadAll(io.LimitReader(resp.Body, 1<<20))
	if err != nil {
		return err
	}
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("status %d", resp.StatusCode)
	}
	if err := json.Unmarshal(raw, into); err != nil {
		return fmt.Errorf("unreadable answer: %w", err)
	}
	return nil
}
