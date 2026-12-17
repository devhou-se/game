package online

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"time"
)

// Home is the client of home.devhou.se, the one GitHub sign-in of every
// devhou.se app (OpenID Connect, code flow with PKCE). A player signs in at
// GitHub there, and home says who they are: its "sub" is GitHub's numeric
// account id, which players are keyed by. The access token is read once and
// dropped.
type Home struct {
	Base         string // https://home.devhou.se
	ClientID     string
	ClientSecret string
	HTTP         *http.Client
}

const userAgent = "devhouse-online"

// NewHome is the client for cfg's home (or its mock).
func NewHome(cfg Config) *Home {
	return &Home{
		Base:         strings.TrimRight(cfg.HomeURL, "/"),
		ClientID:     cfg.HomeClientID,
		ClientSecret: cfg.HomeClientSecret,
		HTTP:         &http.Client{Timeout: 10 * time.Second},
	}
}

// AuthorizeURL is where the browser is sent to sign in.
func (h *Home) AuthorizeURL(redirectURI, state, verifier string) string {
	q := url.Values{}
	q.Set("response_type", "code")
	q.Set("client_id", h.ClientID)
	q.Set("redirect_uri", redirectURI)
	q.Set("scope", "openid profile")
	q.Set("state", state)
	q.Set("code_challenge", ChallengeFor(verifier))
	q.Set("code_challenge_method", "S256")
	return h.Base + "/oauth/authorize?" + q.Encode()
}

// Exchange trades an authorization code for an access token.
func (h *Home) Exchange(ctx context.Context, code, redirectURI, verifier string) (string, error) {
	form := url.Values{}
	form.Set("grant_type", "authorization_code")
	form.Set("code", code)
	form.Set("redirect_uri", redirectURI)
	form.Set("code_verifier", verifier)
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, h.Base+"/oauth/token", strings.NewReader(form.Encode()))
	if err != nil {
		return "", err
	}
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.SetBasicAuth(url.QueryEscape(h.ClientID), url.QueryEscape(h.ClientSecret))
	var body struct {
		AccessToken string `json:"access_token"`
	}
	if err := h.do(req, &body); err != nil {
		return "", fmt.Errorf("token exchange: %w", err)
	}
	if body.AccessToken == "" {
		return "", errors.New("token exchange: no access_token")
	}
	return body.AccessToken, nil
}

// User reads the signed-in account.
func (h *Home) User(ctx context.Context, token string) (User, error) {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, h.Base+"/oauth/userinfo", nil)
	if err != nil {
		return User{}, err
	}
	req.Header.Set("Authorization", "Bearer "+token)
	var body struct {
		Sub     string `json:"sub"`
		Login   string `json:"preferred_username"`
		Name    string `json:"name"`
		Picture string `json:"picture"`
	}
	if err := h.do(req, &body); err != nil {
		return User{}, fmt.Errorf("user: %w", err)
	}
	id, err := strconv.ParseInt(body.Sub, 10, 64)
	if err != nil || id <= 0 || body.Login == "" {
		return User{}, errors.New("user: no id or login")
	}
	return User{ID: id, Login: body.Login, Name: body.Name, AvatarURL: body.Picture}, nil
}

func (h *Home) do(req *http.Request, into any) error {
	req.Header.Set("Accept", "application/json")
	req.Header.Set("User-Agent", userAgent)
	resp, err := h.HTTP.Do(req)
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
