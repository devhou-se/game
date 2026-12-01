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
	// ErrTooManyHides is a hide past MaxHides.
	ErrTooManyHides = errors.New("too many hidden players")
)

// ErrTooManyEntries is a signature past MaxEntriesADay.
var ErrTooManyEntries = errors.New("too many entries today")

// MaxEntriesADay is how many entries (signatures, plaques) a user may write a UTC day.
const MaxEntriesADay = 50

// HeardDay is the day of every `heard` entry: a post is heard once ever.
var HeardDay = time.Date(1970, 1, 1, 0, 0, 0, 0, time.UTC)

// Entry is one line of a guestbook or one plaque of an ema wall.
type Entry struct {
	ID     int64  `json:"id"`
	Login  string `json:"login"`
	At     int64  `json:"at"` // unix ms
	Choice string `json:"choice"`
}

// EntryQuery asks for a page of a place's entries.
type EntryQuery struct {
	Kind   string
	Places []string
	Before int64
	Limit  int
	Viewer int64
	Day    time.Time
}

// EntryPage is the answer: the entries, how many there are, and whether the
// viewer signed on the day asked.
type EntryPage struct {
	Total   int     `json:"total"`
	Entries []Entry `json:"entries"`
	Signed  bool    `json:"signed"`
}

// MaxHides is how many players one user may hide.
const MaxHides = 200

// Ban is a login the owner banned (#561). UserID is 0 until the banned
// account is known (it signed in before, or tries to again).
type Ban struct {
	Login   string    `json:"login"`
	UserID  int64     `json:"user_id"`
	Reason  string    `json:"reason"`
	Created time.Time `json:"created"`
}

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

	// UserByLogin finds a user by login, any case (ErrNotFound when none has it).
	UserByLogin(ctx context.Context, login string) (User, error)
	// DeleteSessions ends every session of a user, returning their token hashes.
	DeleteSessions(ctx context.Context, userID int64) ([][]byte, error)

	// Hide records that userID hid hiddenID (again: nothing changes). It
	// returns ErrNotFound for an unknown user and ErrTooManyHides past MaxHides.
	Hide(ctx context.Context, userID, hiddenID int64) error
	Unhide(ctx context.Context, userID, hiddenID int64) error
	// Hides are the players userID hid, oldest first.
	Hides(ctx context.Context, userID int64) ([]User, error)
	// HiddenBy are the ids of the players who hid userID.
	HiddenBy(ctx context.Context, userID int64) ([]int64, error)

	// Ban bans a login (lower-cased), with the user's id when known (0 when
	// not); banning again replaces the reason.
	Ban(ctx context.Context, login string, userID int64, reason string) error
	// Unban lifts the ban on a login, or on the user id (when not 0) of a user
	// who was renamed since; it reports whether there was one.
	Unban(ctx context.Context, login string, userID int64) (bool, error)
	Bans(ctx context.Context) ([]Ban, error)
	// Heard records that userID heard a post (once ever) and answers how many
	// have, and the logins of the `last` newest, as `viewer` may see them.
	Heard(ctx context.Context, post string, userID int64, last int) (int, []string, error)
	// Entries are a place's entries, newest first, over `places` (the place and
	// older keys of it), before the entry id `before` (0: from the newest), at
	// most `limit`; total counts them all; signed says whether viewer has one
	// on `day`. Entries of banned users and of players the viewer hid are left out.
	Entries(ctx context.Context, q EntryQuery) (EntryPage, error)
	// Sign writes the user's entry of `day` at a place (again that day: the
	// choice changes). ErrTooManyEntries past MaxEntriesADay a user a day.
	Sign(ctx context.Context, kind, place string, userID int64, day time.Time, choice string) (Entry, int, error)

	// IsBanned reports whether the user is banned, by id or by login; a ban
	// found by login learns the id, so a later rename stays banned.
	IsBanned(ctx context.Context, userID int64, login string) (bool, error)
	Close()
}
