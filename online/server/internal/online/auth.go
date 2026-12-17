package online

import (
	"context"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"net/http"
	"time"
)

// StateCookie holds a sign-in's state between /auth/github/login and the callback.
const StateCookie = "devhouse_oauth_state"

// ChallengeFor is the PKCE-style challenge of a verifier: base64url without
// padding of the SHA-256 of the verifier's UTF-8 text.
func ChallengeFor(verifier string) string {
	h := sha256.Sum256([]byte(verifier))
	return base64.RawURLEncoding.EncodeToString(h[:])
}

func validChallenge(c string) bool { return len(c) == 43 && isBase64URL(c) }

// handleLogin: GET /auth/github/login?return_to=<origin>&challenge=<c>.
func (s *Server) handleLogin(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query()
	origin := s.cfg.FrontendOrigins[0]
	if rt := q.Get("return_to"); rt != "" {
		norm, err := parseOrigin(rt)
		if err != nil || !s.origins[norm] {
			http.Error(w, "return_to is not an allowed origin", http.StatusBadRequest)
			return
		}
		origin = norm
	}
	challenge := q.Get("challenge")
	if !validChallenge(challenge) {
		http.Error(w, "challenge must be 43 base64url characters", http.StatusBadRequest)
		return
	}
	state, verifier := RandomToken(32), RandomToken(32)
	if err := s.repo.Cache.PutOAuthState(r.Context(), state, OAuthState{Origin: origin, Challenge: challenge, Verifier: verifier}); err != nil {
		s.log.Error("sign-in: cannot keep the state", "err", err.Error())
		s.loginError(w, r, origin, "failed")
		return
	}
	http.SetCookie(w, &http.Cookie{
		Name:     StateCookie,
		Value:    state,
		Path:     "/auth",
		MaxAge:   int(OAuthStateTTL / time.Second),
		HttpOnly: true,
		Secure:   s.cfg.SecureCookies(),
		SameSite: http.SameSiteLaxMode,
	})
	w.Header().Set("Cache-Control", "no-store")
	http.Redirect(w, r, s.home.AuthorizeURL(s.cfg.CallbackURL(), state, verifier), http.StatusFound)
}

func (s *Server) loginError(w http.ResponseWriter, r *http.Request, origin, reason string) {
	w.Header().Set("Cache-Control", "no-store")
	http.Redirect(w, r, origin+"/#login_error="+reason, http.StatusFound)
}

// handleCallback: GET /auth/github/callback?code&state, from home.devhou.se,
// which has signed the player in at GitHub.
func (s *Server) handleCallback(w http.ResponseWriter, r *http.Request) {
	q := r.URL.Query()
	state := q.Get("state")
	cookie, _ := r.Cookie(StateCookie)
	http.SetCookie(w, &http.Cookie{
		Name: StateCookie, Value: "", Path: "/auth", MaxAge: -1,
		HttpOnly: true, Secure: s.cfg.SecureCookies(), SameSite: http.SameSiteLaxMode,
	})
	origin := s.cfg.FrontendOrigins[0]
	fail := func(reason, why string) {
		s.log.Info("sign-in did not finish", "reason", why)
		s.loginError(w, r, origin, reason)
	}
	if state == "" {
		fail("failed", "no state")
		return
	}
	st, err := s.repo.Cache.TakeOAuthState(r.Context(), state)
	if err != nil {
		s.log.Error("sign-in: cannot read the state", "err", err.Error())
		fail("failed", "cache unavailable")
		return
	}
	if st == nil {
		fail("failed", "unknown or used state")
		return
	}
	origin = st.Origin
	if cookie == nil || subtle.ConstantTimeCompare([]byte(cookie.Value), []byte(state)) != 1 {
		fail("failed", "state cookie mismatch")
		return
	}
	if e := q.Get("error"); e != "" {
		if e == "access_denied" {
			fail("denied", "denied at home")
		} else {
			fail("failed", "home error")
		}
		return
	}
	code := q.Get("code")
	if code == "" {
		fail("failed", "no code")
		return
	}
	ctx, cancel := context.WithTimeout(r.Context(), 25*time.Second)
	defer cancel()
	token, err := s.home.Exchange(ctx, code, s.cfg.CallbackURL(), st.Verifier)
	if err != nil {
		fail("failed", err.Error())
		return
	}
	user, err := s.home.User(ctx, token)
	if err != nil {
		fail("failed", err.Error())
		return
	}
	banned, err := s.repo.Store.IsBanned(ctx, user.ID, user.Login)
	if err != nil {
		s.log.Error("sign-in: cannot read the bans", "err", err.Error())
		fail("failed", "store unavailable")
		return
	}
	if banned {
		fail("banned", "banned")
		return
	}
	if err := s.repo.SaveUser(ctx, user); err != nil {
		s.log.Error("sign-in: cannot save the user", "err", err.Error())
		fail("failed", "store unavailable")
		return
	}
	infoFrom(r.Context()).userID = user.ID
	loginCode := RandomToken(32)
	if err := s.repo.Cache.PutLoginCode(ctx, loginCode, LoginCode{User: user, Challenge: st.Challenge}); err != nil {
		s.log.Error("sign-in: cannot keep the login code", "err", err.Error())
		fail("failed", "cache unavailable")
		return
	}
	w.Header().Set("Cache-Control", "no-store")
	http.Redirect(w, r, origin+"/#login="+loginCode, http.StatusFound)
}

type sessionResponse struct {
	Token string `json:"token"`
	User  User   `json:"user"`
}

// handleCreateSession: POST /v1/session {code, verifier} -> {token, user}.
// The code is used up whether or not the verifier matches.
func (s *Server) handleCreateSession(w http.ResponseWriter, r *http.Request) {
	var body struct {
		Code     string `json:"code"`
		Verifier string `json:"verifier"`
	}
	if !decodeBody(w, r, &body) {
		return
	}
	if body.Code == "" || len(body.Code) > 128 || !isBase64URL(body.Code) {
		writeError(w, http.StatusBadRequest, "unknown or used code")
		return
	}
	lc, err := s.repo.Cache.TakeLoginCode(r.Context(), body.Code)
	if err != nil {
		s.log.Error("session: cannot read the login code", "err", err.Error())
		writeError(w, http.StatusServiceUnavailable, "sign-in is unavailable")
		return
	}
	if lc == nil {
		writeError(w, http.StatusBadRequest, "unknown or used code")
		return
	}
	if body.Verifier == "" || len(body.Verifier) > 256 ||
		subtle.ConstantTimeCompare([]byte(ChallengeFor(body.Verifier)), []byte(lc.Challenge)) != 1 {
		writeError(w, http.StatusBadRequest, "the verifier does not match")
		return
	}
	token, err := s.repo.SignIn(r.Context(), lc.User)
	if err != nil {
		s.log.Error("session: cannot create", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	infoFrom(r.Context()).userID = lc.User.ID
	writeJSON(w, http.StatusOK, sessionResponse{Token: token, User: lc.User})
}

// handleDeleteSession: DELETE /v1/session.
func (s *Server) handleDeleteSession(w http.ResponseWriter, r *http.Request, sess Session, hash []byte) {
	if err := s.repo.SignOut(r.Context(), hash, sess.Expires); err != nil {
		s.log.Error("sign-out failed", "err", err.Error())
		writeError(w, http.StatusInternalServerError, "internal error")
		return
	}
	w.WriteHeader(http.StatusNoContent)
}
