package online

import (
	"context"
	"encoding/hex"
	"encoding/json"
	"errors"
	"strings"
)

// ControlChannel is the pub/sub channel the owner's commands (`ban`, `kick`,
// run as a second process) reach the running server on (#561).
const ControlChannel = "live:ctl"

// ControlMessage is one message on ControlChannel: close that user's socket.
type ControlMessage struct {
	Kind string `json:"kind"` // "kick" or "ban"
	User int64  `json:"user"`
}

// Moderation is what a ban or a kick did.
type Moderation struct {
	User      *User // nil when no user has the login (a ban waits for them)
	Sessions  int   // sessions ended
	Published bool  // the running server was told (false: Redis could not be reached)
}

// Ban bans a login: the row, then (for a known user) every session ended and
// the running server told to close their socket.
func (r *Repo) Ban(ctx context.Context, login, reason string) (Moderation, error) {
	login = strings.TrimSpace(login)
	if login == "" {
		return Moderation{}, errors.New("no login")
	}
	var m Moderation
	u, err := r.Store.UserByLogin(ctx, login)
	switch {
	case err == nil:
		m.User = &u
	case !errors.Is(err, ErrNotFound):
		return m, err
	}
	var uid int64
	if m.User != nil {
		uid = m.User.ID
	}
	if err := r.Store.Ban(ctx, login, uid, reason); err != nil {
		return m, err
	}
	if m.User == nil {
		return m, nil
	}
	return r.endUser(ctx, m, "ban")
}

// Kick ends a user's sessions and closes their socket; they can sign in again.
func (r *Repo) Kick(ctx context.Context, login string) (Moderation, error) {
	u, err := r.Store.UserByLogin(ctx, strings.TrimSpace(login))
	if err != nil {
		return Moderation{}, err
	}
	return r.endUser(ctx, Moderation{User: &u}, "kick")
}

// Unban lifts a ban by the login, or by the id of the user who has it now (a
// user renamed since the ban). It reports whether there was a ban.
func (r *Repo) Unban(ctx context.Context, login string) (bool, error) {
	login = strings.TrimSpace(login)
	var uid int64
	u, err := r.Store.UserByLogin(ctx, login)
	switch {
	case err == nil:
		uid = u.ID
	case !errors.Is(err, ErrNotFound):
		return false, err
	}
	return r.Store.Unban(ctx, login, uid)
}

func (r *Repo) endUser(ctx context.Context, m Moderation, kind string) (Moderation, error) {
	hashes, err := r.Store.DeleteSessions(ctx, m.User.ID)
	if err != nil {
		return m, err
	}
	m.Sessions = len(hashes)
	for _, h := range hashes {
		if err := r.Cache.DelSession(ctx, hex.EncodeToString(h)); err != nil {
			r.cacheError("session delete", err)
		}
	}
	payload, _ := json.Marshal(ControlMessage{Kind: kind, User: m.User.ID})
	if err := r.Cache.Publish(ctx, ControlChannel, payload); err != nil {
		r.cacheError("publish "+kind, err)
	} else {
		m.Published = true
	}
	return m, nil
}
