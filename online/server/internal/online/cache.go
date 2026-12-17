package online

import (
	"context"
	"time"
)

// OAuthState is what a sign-in's state names: where to send the player back
// and the challenge their browser's verifier must match.
type OAuthState struct {
	Origin    string `json:"origin"`
	Challenge string `json:"challenge"`
	Verifier  string `json:"verifier"` // the PKCE verifier of the sign-in at home
}

// LoginCode is what a one-time login code stands for.
type LoginCode struct {
	User      User   `json:"user"`
	Challenge string `json:"challenge"`
}

// Lifetimes of the cached entries.
const (
	OAuthStateTTL = 10 * time.Minute
	LoginCodeTTL  = 60 * time.Second
	SaveCacheTTL  = 24 * time.Hour
)

// Cache sits in front of the Store (Redis in production, memory for tests and
// DEV_MEMORY). Losing it loses nothing: sessions and saves are refilled from
// the Store; only the OAuth state and login codes live here alone, and they
// are short-lived. A miss is (nil or false, nil); an error is the cache failing.
type Cache interface {
	Ping(ctx context.Context) error

	// GetSession returns nil on a miss. Entries expire at the session's end.
	GetSession(ctx context.Context, key string) (*Session, error)
	SetSession(ctx context.Context, key string, s Session) error
	DelSession(ctx context.Context, key string) error

	// GetSave returns the cached parts and whether the whole save was loaded
	// (by FillSave) rather than only some parts written since.
	GetSave(ctx context.Context, userID int64) (parts map[string]Part, loaded bool, err error)
	// FillSave stores the save read from the Store and marks it loaded;
	// SetPart stores one part after a committed write. Both keep a cached part
	// whose rev is greater or equal, so the cache never goes backwards
	// whichever arrives first. Both renew the 24 h TTL.
	FillSave(ctx context.Context, userID int64, parts map[string]Part) error
	SetPart(ctx context.Context, userID int64, name string, p Part) error
	DelSave(ctx context.Context, userID int64) error

	PutOAuthState(ctx context.Context, state string, v OAuthState) error
	// TakeOAuthState returns nil when the state is unknown, used or expired.
	TakeOAuthState(ctx context.Context, state string) (*OAuthState, error)
	PutLoginCode(ctx context.Context, code string, v LoginCode) error
	// TakeLoginCode returns nil when the code is unknown, used or expired.
	TakeLoginCode(ctx context.Context, code string) (*LoginCode, error)

	// Incr adds one to a counter and returns it; a new counter lives for ttl
	// (#561: the gifts a player has given on a day).
	Incr(ctx context.Context, key string, ttl time.Duration) (int64, error)

	// Publish sends payload to every subscriber of channel (#561: the live
	// socket's control channel, how `ban` and `kick` reach the server).
	Publish(ctx context.Context, channel string, payload []byte) error
	// Subscribe listens on channel; the messages arrive on Messages() until
	// Close. An error is the cache failing (the caller retries).
	Subscribe(ctx context.Context, channel string) (Subscription, error)

	Close() error
}

// Subscription is a channel subscribed to. Messages() is closed when the
// subscription is closed.
type Subscription interface {
	Messages() <-chan []byte
	Close() error
}
