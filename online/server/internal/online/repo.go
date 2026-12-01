package online

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"errors"
	"log/slog"
	"sync"
	"time"
)

// Repo is what the handlers call: the Cache in front of the Store. Postgres
// is the record (a write is committed there before it is answered); an error
// from the cache on a session or a save is logged and the Store answers
// instead. Only the OAuth steps need the cache.
type Repo struct {
	Store      Store
	Cache      Cache
	Log        *slog.Logger
	SessionTTL time.Duration
	Now        func() time.Time

	mu sync.Mutex
	// staleSaves are users whose cached save may have missed a write (the
	// cache failed while it committed). Their save:<uid> is deleted, not
	// used, until the cache answers again.
	staleSaves map[int64]struct{}
	// revoked are signed-out sessions whose cached copy could not be
	// deleted; they stay refused here until it is (or they expire).
	revoked map[string]time.Time
}

// NewRepo puts cache in front of store.
func NewRepo(store Store, cache Cache, log *slog.Logger, sessionTTL time.Duration) *Repo {
	return &Repo{
		Store: store, Cache: cache, Log: log, SessionTTL: sessionTTL, Now: time.Now,
		staleSaves: map[int64]struct{}{},
		revoked:    map[string]time.Time{},
	}
}

func (r *Repo) now() time.Time {
	if r.Now != nil {
		return r.Now()
	}
	return time.Now()
}

func (r *Repo) cacheError(op string, err error) {
	r.Log.Warn("cache unavailable, using the store", "op", op, "err", err.Error())
}

// ErrUnauthorized is a missing, unknown, expired or signed-out session.
var ErrUnauthorized = errors.New("unauthorized")

// HashToken is the SHA-256 of a bearer token: all that is stored of it.
func HashToken(token string) []byte {
	h := sha256.Sum256([]byte(token))
	return h[:]
}

// RandomToken is n random bytes, base64url without padding.
func RandomToken(n int) string {
	b := make([]byte, n)
	if _, err := rand.Read(b); err != nil {
		panic(err) // crypto/rand does not fail on supported platforms
	}
	return base64.RawURLEncoding.EncodeToString(b)
}

// Session finds the session for a token's hash, the cache first.
func (r *Repo) Session(ctx context.Context, hash []byte) (Session, error) {
	key := hex.EncodeToString(hash)
	now := r.now()
	r.mu.Lock()
	_, revoked := r.revoked[key]
	r.mu.Unlock()
	if revoked {
		r.retryRevoked(ctx)
		return Session{}, ErrUnauthorized
	}
	s, err := r.Cache.GetSession(ctx, key)
	if err != nil {
		r.cacheError("session get", err)
	} else if s != nil {
		if s.Expires.After(now) {
			return *s, nil
		}
		return Session{}, ErrUnauthorized
	}
	got, err := r.Store.GetSession(ctx, hash)
	if errors.Is(err, ErrNotFound) {
		return Session{}, ErrUnauthorized
	}
	if err != nil {
		return Session{}, err
	}
	if !got.Expires.After(now) {
		return Session{}, ErrUnauthorized
	}
	if cerr := r.Cache.SetSession(ctx, key, got); cerr != nil {
		r.cacheError("session fill", cerr)
	}
	return got, nil
}

// SaveUser records a user who has just signed in at GitHub.
func (r *Repo) SaveUser(ctx context.Context, u User) error { return r.Store.UpsertUser(ctx, u) }

// SignIn opens a session for a saved user, returning its token.
func (r *Repo) SignIn(ctx context.Context, u User) (string, error) {
	token := RandomToken(32)
	hash := HashToken(token)
	s := Session{User: u, Expires: r.now().Add(r.SessionTTL)}
	if err := r.Store.CreateSession(ctx, hash, u.ID, s.Expires); err != nil {
		return "", err
	}
	if err := r.Cache.SetSession(ctx, hex.EncodeToString(hash), s); err != nil {
		r.cacheError("session set", err)
	}
	return token, nil
}

// SignOut ends a session in the store and the cache.
func (r *Repo) SignOut(ctx context.Context, hash []byte, expires time.Time) error {
	if err := r.Store.DeleteSession(ctx, hash); err != nil {
		return err
	}
	key := hex.EncodeToString(hash)
	if err := r.Cache.DelSession(ctx, key); err != nil {
		r.cacheError("session delete", err)
		r.mu.Lock()
		r.revoked[key] = expires
		r.mu.Unlock()
	}
	return nil
}

// State is the user's whole save: the cache when it holds it all, else the
// store (and the cache is filled).
func (r *Repo) State(ctx context.Context, userID int64) (map[string]Part, error) {
	useCache := r.clearStale(ctx, userID)
	if useCache {
		parts, loaded, err := r.Cache.GetSave(ctx, userID)
		if err != nil {
			r.cacheError("save get", err)
			useCache = false
		} else if loaded {
			return parts, nil
		}
	}
	parts, err := r.Store.LoadParts(ctx, userID)
	if err != nil {
		return nil, err
	}
	if useCache {
		if err := r.Cache.FillSave(ctx, userID, parts); err != nil {
			r.cacheError("save fill", err)
		}
	}
	return parts, nil
}

// WritePart commits w to the store, then sets the part in the cache. A
// conflict is answered from the store.
func (r *Repo) WritePart(ctx context.Context, w Write) (WriteResult, error) {
	res, err := r.Store.WritePart(ctx, w)
	if err != nil {
		return res, err
	}
	var p Part
	switch {
	case res.Conflict && res.Current.Rev > 0:
		p = res.Current
	case !res.Conflict && !res.Replayed:
		p = Part{Rev: res.Rev, TS: w.TS, Data: compactJSON(w.Data)}
	default:
		return res, nil
	}
	if r.clearStale(ctx, w.UserID) {
		if err := r.Cache.SetPart(ctx, w.UserID, w.Part, p); err != nil {
			r.cacheError("save set", err)
			r.markStale(w.UserID)
		}
	}
	return res, nil
}

func (r *Repo) markStale(userID int64) {
	r.mu.Lock()
	r.staleSaves[userID] = struct{}{}
	r.mu.Unlock()
}

// clearStale reports whether the user's cached save may be used, deleting it
// first when it was marked stale.
func (r *Repo) clearStale(ctx context.Context, userID int64) bool {
	r.mu.Lock()
	_, stale := r.staleSaves[userID]
	r.mu.Unlock()
	if !stale {
		return true
	}
	if err := r.Cache.DelSave(ctx, userID); err != nil {
		return false
	}
	r.mu.Lock()
	delete(r.staleSaves, userID)
	r.mu.Unlock()
	return true
}

func (r *Repo) retryRevoked(ctx context.Context) {
	r.mu.Lock()
	keys := make(map[string]time.Time, len(r.revoked))
	for k, exp := range r.revoked {
		keys[k] = exp
	}
	r.mu.Unlock()
	now := r.now()
	for k, exp := range keys {
		if exp.After(now) {
			if err := r.Cache.DelSession(ctx, k); err != nil {
				return
			}
		}
		r.mu.Lock()
		delete(r.revoked, k)
		r.mu.Unlock()
	}
}

func (r *Repo) retryStale(ctx context.Context) {
	r.mu.Lock()
	users := make([]int64, 0, len(r.staleSaves))
	for u := range r.staleSaves {
		users = append(users, u)
	}
	r.mu.Unlock()
	for _, u := range users {
		if !r.clearStale(ctx, u) {
			return
		}
	}
}

// Health reports whether the store and the cache answer.
func (r *Repo) Health(ctx context.Context) (storeOK, cacheOK bool) {
	sctx, cancel := context.WithTimeout(ctx, 2*time.Second)
	defer cancel()
	storeOK = r.Store.Ping(sctx) == nil
	cctx, cancel2 := context.WithTimeout(ctx, time.Second)
	defer cancel2()
	cacheOK = r.Cache.Ping(cctx) == nil
	return
}

// Maintain cleans the store at once and hourly, and every minute retries the
// cache deletes that failed, until ctx ends.
func (r *Repo) Maintain(ctx context.Context) {
	cleanup := func() {
		cctx, cancel := context.WithTimeout(ctx, time.Minute)
		defer cancel()
		if err := r.Store.Cleanup(cctx); err != nil && ctx.Err() == nil {
			r.Log.Warn("cleanup failed", "err", err.Error())
		}
	}
	cleanup()
	hourly := time.NewTicker(time.Hour)
	defer hourly.Stop()
	minute := time.NewTicker(time.Minute)
	defer minute.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-hourly.C:
			cleanup()
		case <-minute.C:
			rctx, cancel := context.WithTimeout(ctx, 10*time.Second)
			r.retryStale(rctx)
			r.retryRevoked(rctx)
			cancel()
		}
	}
}
