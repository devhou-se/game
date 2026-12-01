package online

import (
	"context"
	"encoding/json"
	"errors"
	"time"
)

// User is a GitHub account as the game knows it.
type User struct {
	ID        int64  `json:"id"`
	Login     string `json:"login"`
	Name      string `json:"name"`
	AvatarURL string `json:"avatar_url"`
}

// Session is a signed-in browser: its user and when it ends.
type Session struct {
	User    User
	Expires time.Time
}

// Part is one stored part of a save. The server never reads inside Data and
// never interprets TS (the device's clock when it changed the part).
type Part struct {
	Rev  int64           `json:"rev"`
	TS   int64           `json:"ts"`
	Data json.RawMessage `json:"data"`
}

// Write is a compare-and-swap write of one part.
type Write struct {
	UserID int64
	Part   string
	WID    string // the write id: a resent write answers what it got the first time
	Base   int64  // the rev the device last saw; 0 creates
	TS     int64
	Data   json.RawMessage
}

// WriteResult is the answer to a Write: Rev when it was applied (or had
// already been), else Conflict with the stored part (Rev 0 and no Data when
// there is none).
type WriteResult struct {
	Rev      int64
	Replayed bool // the wid had been written before: Rev is what it got then
	Conflict bool
	Current  Part
}

// MaxParts is how many parts one user may store.
const MaxParts = 8

// WriteRetention is how long a write id is remembered.
const WriteRetention = 30 * 24 * time.Hour

var (
	// ErrNotFound is a missing (or expired) row.
	ErrNotFound = errors.New("not found")
	// ErrTooManyParts is a write that would create a ninth part.
	ErrTooManyParts = errors.New("too many parts")
	// ErrBadData is data the store cannot keep (such as a \u0000 in a string, which JSONB refuses).
	ErrBadData = errors.New("data cannot be stored")
)

// Store is the record: Postgres in production, memory for tests and DEV_MEMORY.
type Store interface {
	Ping(ctx context.Context) error
	// UpsertUser creates the user or refreshes login, name and avatar.
	UpsertUser(ctx context.Context, u User) error
	CreateSession(ctx context.Context, tokenHash []byte, userID int64, expires time.Time) error
	// GetSession returns ErrNotFound for an unknown or expired session.
	GetSession(ctx context.Context, tokenHash []byte) (Session, error)
	DeleteSession(ctx context.Context, tokenHash []byte) error
	LoadParts(ctx context.Context, userID int64) (map[string]Part, error)
	// WritePart applies w in one transaction (see WriteResult). It returns
	// ErrTooManyParts when w would create a part past MaxParts.
	WritePart(ctx context.Context, w Write) (WriteResult, error)
	// Cleanup deletes expired sessions and write ids older than WriteRetention.
	Cleanup(ctx context.Context) error
	Close()
}
