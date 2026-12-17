package online

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"strings"
	"time"
)

// MaxBodyBytes bounds every request body.
const MaxBodyBytes = 1 << 20

// Server is the HTTP API (see the routes in NewServer).
type Server struct {
	cfg     Config
	repo    *Repo
	home    *Home
	log     *slog.Logger
	origins map[string]bool
	hub     *Hub
	handler http.Handler
}

// NewServer wires the routes. With cfg.GitHubMock the mock GitHub is mounted
// at /mock-github.
func NewServer(cfg Config, repo *Repo, home *Home, log *slog.Logger) *Server {
	s := &Server{cfg: cfg, repo: repo, home: home, log: log, origins: map[string]bool{}}
	for _, o := range cfg.FrontendOrigins {
		s.origins[o] = true
	}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", s.handleHealth)
	mux.HandleFunc("GET /auth/github/login", s.handleLogin)
	mux.HandleFunc("GET /auth/github/callback", s.handleCallback)
	mux.HandleFunc("POST /v1/session", s.handleCreateSession)
	mux.HandleFunc("DELETE /v1/session", s.authed(s.handleDeleteSession))
	mux.HandleFunc("GET /v1/state", s.authed(s.handleGetState))
	mux.HandleFunc("PUT /v1/state/{part}", s.authed(s.handlePutPart))
	mux.HandleFunc("PUT /v1/heard/{post}", s.authed(s.handleHeard))
	mux.HandleFunc("GET /v1/pages/{kind}/{place}", s.authed(s.handleGetPage))
	mux.HandleFunc("PUT /v1/pages/{kind}/{place}", s.authed(s.handlePutPage))
	s.hub = NewHub(repo, log, s.origins)
	mux.HandleFunc("GET /v1/live", s.hub.handleLive)
	if cfg.GitHubMock {
		mux.Handle(MockGitHubPath+"/", http.StripPrefix(MockGitHubPath, NewMockGitHub()))
	}
	s.handler = s.logRequests(s.cors(limitBody(mux)))
	return s
}

func (s *Server) ServeHTTP(w http.ResponseWriter, r *http.Request) { s.handler.ServeHTTP(w, r) }

// Hub is the live socket's roster (main.go starts its control channel and
// closes it on shutdown).
func (s *Server) Hub() *Hub { return s.hub }

// requestInfo carries what the log line needs from inside a handler.
type requestInfo struct{ userID int64 }

type infoKey struct{}

func infoFrom(ctx context.Context) *requestInfo {
	if v, ok := ctx.Value(infoKey{}).(*requestInfo); ok {
		return v
	}
	return &requestInfo{}
}

type statusRecorder struct {
	http.ResponseWriter
	status int
}

func (r *statusRecorder) WriteHeader(code int) {
	if r.status == 0 {
		r.status = code
	}
	r.ResponseWriter.WriteHeader(code)
}

func (r *statusRecorder) Write(b []byte) (int, error) {
	if r.status == 0 {
		r.status = http.StatusOK
	}
	return r.ResponseWriter.Write(b)
}

func (r *statusRecorder) Unwrap() http.ResponseWriter { return r.ResponseWriter }

// logRequests writes one line per request: method, path (never the query,
// which can hold a code or state), status, milliseconds and user id. Never a
// token, a code or a body.
func (s *Server) logRequests(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		info := &requestInfo{}
		rec := &statusRecorder{ResponseWriter: w}
		next.ServeHTTP(rec, r.WithContext(context.WithValue(r.Context(), infoKey{}, info)))
		if rec.status == 0 {
			rec.status = http.StatusOK
		}
		s.log.Info("request",
			"method", r.Method,
			"path", r.URL.Path,
			"status", rec.status,
			"ms", time.Since(start).Milliseconds(),
			"user", info.userID)
	})
}

// cors allows the FRONTEND_ORIGINS only, without credentials (the session is a
// bearer token). Every OPTIONS is a preflight, answered 204.
func (s *Server) cors(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		h := w.Header()
		h.Add("Vary", "Origin")
		origin := r.Header.Get("Origin")
		allowed := origin != "" && s.origins[origin]
		if allowed {
			h.Set("Access-Control-Allow-Origin", origin)
		}
		if r.Method == http.MethodOptions {
			if allowed {
				h.Set("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
				h.Set("Access-Control-Allow-Headers", "Authorization, Content-Type")
				h.Set("Access-Control-Max-Age", "7200")
			}
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}

func limitBody(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Body != nil {
			r.Body = http.MaxBytesReader(w, r.Body, MaxBodyBytes)
		}
		next.ServeHTTP(w, r)
	})
}

func writeJSON(w http.ResponseWriter, status int, v any) {
	h := w.Header()
	h.Set("Content-Type", "application/json")
	h.Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func writeError(w http.ResponseWriter, status int, msg string) {
	writeJSON(w, status, map[string]string{"error": msg})
}

// decodeBody reads one JSON value into v. It answers 413 itself for a body
// over the limit and 400 for anything else wrong, and reports whether v is good.
func decodeBody(w http.ResponseWriter, r *http.Request, v any) bool {
	dec := json.NewDecoder(r.Body)
	err := dec.Decode(v)
	if err == nil && dec.More() {
		err = errors.New("trailing data")
	}
	var tooBig *http.MaxBytesError
	switch {
	case errors.As(err, &tooBig):
		writeError(w, http.StatusRequestEntityTooLarge, "body too large")
		return false
	case err != nil:
		writeError(w, http.StatusBadRequest, "body must be one JSON object")
		return false
	}
	return true
}

func (s *Server) handleHealth(w http.ResponseWriter, r *http.Request) {
	storeOK, cacheOK := s.repo.Health(r.Context())
	status := http.StatusOK
	if !storeOK {
		status = http.StatusServiceUnavailable
	}
	writeJSON(w, status, map[string]bool{"ok": storeOK, "redis": cacheOK})
}

type sessionHandler func(w http.ResponseWriter, r *http.Request, sess Session, tokenHash []byte)

// authed requires `Authorization: Bearer <token>` naming a live session.
func (s *Server) authed(next sessionHandler) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		token, ok := bearerToken(r.Header.Get("Authorization"))
		if !ok {
			unauthorized(w)
			return
		}
		hash := HashToken(token)
		sess, err := s.repo.Session(r.Context(), hash)
		if errors.Is(err, ErrUnauthorized) {
			unauthorized(w)
			return
		}
		if err != nil {
			s.log.Error("session lookup failed", "err", err.Error())
			writeError(w, http.StatusInternalServerError, "internal error")
			return
		}
		infoFrom(r.Context()).userID = sess.User.ID
		next(w, r, sess, hash)
	}
}

func unauthorized(w http.ResponseWriter) {
	w.Header().Set("WWW-Authenticate", "Bearer")
	writeError(w, http.StatusUnauthorized, "unauthorized")
}

// bearerToken takes the token from an Authorization header; a token is 32
// bytes, base64url without padding (43 characters).
func bearerToken(header string) (string, bool) {
	scheme, token, ok := strings.Cut(header, " ")
	if !ok || !strings.EqualFold(scheme, "Bearer") {
		return "", false
	}
	token = strings.TrimSpace(token)
	if len(token) != 43 || !isBase64URL(token) {
		return "", false
	}
	return token, true
}

func isBase64URL(s string) bool {
	for i := 0; i < len(s); i++ {
		c := s[i]
		if !(c >= 'A' && c <= 'Z' || c >= 'a' && c <= 'z' || c >= '0' && c <= '9' || c == '-' || c == '_') {
			return false
		}
	}
	return true
}
