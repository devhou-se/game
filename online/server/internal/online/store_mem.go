package online

import (
	"bytes"
	"context"
	"encoding/json"
	"slices"
	"sort"
	"strings"
	"sync"
	"time"
)

// MemStore is a Store in memory, for tests and DEV_MEMORY=1. It follows the
// Postgres store's rules exactly.
type MemStore struct {
	Now func() time.Time // the clock sessions expire by; time.Now when nil

	mu       sync.Mutex
	users    map[int64]User
	sessions map[string]memSession
	saves    map[int64]map[string]Part
	writes   map[memWriteKey]memWrite
	hides    map[int64][]int64 // user -> hidden, oldest first
	bans     map[string]Ban    // lower-case login -> ban
	entries  []memPlaceEntry   // oldest first
	nextID   int64
}

type memPlaceEntry struct {
	id      int64
	kind    string
	place   string
	userID  int64
	day     time.Time
	choice  string
	created time.Time
}

type memSession struct {
	userID  int64
	expires time.Time
}

type memWriteKey struct {
	userID int64
	part   string
	wid    string
}

type memWrite struct {
	rev     int64
	created time.Time
}

// NewMemStore returns an empty MemStore.
func NewMemStore() *MemStore {
	return &MemStore{
		users:    map[int64]User{},
		sessions: map[string]memSession{},
		saves:    map[int64]map[string]Part{},
		writes:   map[memWriteKey]memWrite{},
		hides:    map[int64][]int64{},
		bans:     map[string]Ban{},
	}
}

func (m *MemStore) now() time.Time {
	if m.Now != nil {
		return m.Now()
	}
	return time.Now()
}

func (m *MemStore) Ping(context.Context) error { return nil }

func (m *MemStore) UpsertUser(_ context.Context, u User) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.users[u.ID] = u
	return nil
}

func (m *MemStore) CreateSession(_ context.Context, hash []byte, userID int64, expires time.Time) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	if _, ok := m.users[userID]; !ok {
		return ErrNotFound
	}
	m.sessions[string(hash)] = memSession{userID: userID, expires: expires}
	return nil
}

func (m *MemStore) GetSession(_ context.Context, hash []byte) (Session, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	s, ok := m.sessions[string(hash)]
	if !ok || !s.expires.After(m.now()) {
		return Session{}, ErrNotFound
	}
	u, ok := m.users[s.userID]
	if !ok {
		return Session{}, ErrNotFound
	}
	return Session{User: u, Expires: s.expires}, nil
}

func (m *MemStore) DeleteSession(_ context.Context, hash []byte) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	delete(m.sessions, string(hash))
	return nil
}

func (m *MemStore) LoadParts(_ context.Context, userID int64) (map[string]Part, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	out := map[string]Part{}
	for name, p := range m.saves[userID] {
		out[name] = clonePart(p)
	}
	return out, nil
}

func (m *MemStore) WritePart(_ context.Context, w Write) (WriteResult, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	if _, ok := m.users[w.UserID]; !ok {
		return WriteResult{}, ErrNotFound
	}
	key := memWriteKey{w.UserID, w.Part, w.WID}
	if done, ok := m.writes[key]; ok {
		return WriteResult{Rev: done.rev, Replayed: true}, nil
	}
	parts := m.saves[w.UserID]
	if parts == nil {
		parts = map[string]Part{}
		m.saves[w.UserID] = parts
	}
	cur, exists := parts[w.Part]
	if w.Base == 0 {
		if exists {
			return WriteResult{Conflict: true, Current: clonePart(cur)}, nil
		}
		if len(parts) >= MaxParts {
			return WriteResult{}, ErrTooManyParts
		}
	} else if !exists || cur.Rev != w.Base {
		if !exists {
			return WriteResult{Conflict: true}, nil
		}
		return WriteResult{Conflict: true, Current: clonePart(cur)}, nil
	}
	data := compactJSON(w.Data)
	rev := w.Base + 1
	parts[w.Part] = Part{Rev: rev, TS: w.TS, Data: data}
	m.writes[key] = memWrite{rev: rev, created: m.now()}
	return WriteResult{Rev: rev}, nil
}

func (m *MemStore) Cleanup(context.Context) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	now := m.now()
	for k, s := range m.sessions {
		if !s.expires.After(now) {
			delete(m.sessions, k)
		}
	}
	for k, w := range m.writes {
		if now.Sub(w.created) > WriteRetention {
			delete(m.writes, k)
		}
	}
	return nil
}

func (m *MemStore) Close() {}

func (m *MemStore) UserByLogin(_ context.Context, login string) (User, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, u := range m.users {
		if strings.EqualFold(u.Login, login) {
			return u, nil
		}
	}
	return User{}, ErrNotFound
}

func (m *MemStore) DeleteSessions(_ context.Context, userID int64) ([][]byte, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	var out [][]byte
	for k, s := range m.sessions {
		if s.userID == userID {
			out = append(out, []byte(k))
			delete(m.sessions, k)
		}
	}
	return out, nil
}

func (m *MemStore) Hide(_ context.Context, userID, hiddenID int64) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	if _, ok := m.users[userID]; !ok {
		return ErrNotFound
	}
	if _, ok := m.users[hiddenID]; !ok {
		return ErrNotFound
	}
	if slices.Contains(m.hides[userID], hiddenID) {
		return nil
	}
	if len(m.hides[userID]) >= MaxHides {
		return ErrTooManyHides
	}
	m.hides[userID] = append(m.hides[userID], hiddenID)
	return nil
}

func (m *MemStore) Unhide(_ context.Context, userID, hiddenID int64) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.hides[userID] = slices.DeleteFunc(m.hides[userID], func(id int64) bool { return id == hiddenID })
	return nil
}

func (m *MemStore) Hides(_ context.Context, userID int64) ([]User, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	out := []User{}
	for _, id := range m.hides[userID] {
		if u, ok := m.users[id]; ok {
			out = append(out, u)
		}
	}
	return out, nil
}

func (m *MemStore) HiddenBy(_ context.Context, userID int64) ([]int64, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	out := []int64{}
	for by, ids := range m.hides {
		if slices.Contains(ids, userID) {
			out = append(out, by)
		}
	}
	slices.Sort(out)
	return out, nil
}

func (m *MemStore) Ban(_ context.Context, login string, userID int64, reason string) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	key := strings.ToLower(login)
	b, ok := m.bans[key]
	if !ok {
		b = Ban{Login: key, Created: m.now()}
	}
	if userID != 0 {
		b.UserID = userID
	}
	b.Reason = reason
	m.bans[key] = b
	return nil
}

func (m *MemStore) Unban(_ context.Context, login string, userID int64) (bool, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	found := false
	for k, b := range m.bans {
		if k == strings.ToLower(login) || (userID != 0 && b.UserID == userID) {
			delete(m.bans, k)
			found = true
		}
	}
	return found, nil
}

func (m *MemStore) Bans(context.Context) ([]Ban, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	out := []Ban{}
	for _, b := range m.bans {
		out = append(out, b)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Login < out[j].Login })
	return out, nil
}

func (m *MemStore) IsBanned(_ context.Context, userID int64, login string) (bool, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, b := range m.bans {
		if userID != 0 && b.UserID == userID {
			return true, nil
		}
	}
	// by login only while the ban has not learnt whose it is: a login a
	// banned user has left behind is free for someone else
	b, ok := m.bans[strings.ToLower(login)]
	if !ok || b.UserID != 0 {
		return false, nil
	}
	b.UserID = userID
	m.bans[b.Login] = b
	return true, nil
}

// leftOut: an entry of a banned user, or of a player the viewer hid (m.mu held).
func (m *MemStore) leftOut(viewer, userID int64) bool {
	u := m.users[userID]
	for _, b := range m.bans {
		if b.UserID == userID || (b.UserID == 0 && b.Login == strings.ToLower(u.Login)) {
			return true
		}
	}
	return slices.Contains(m.hides[viewer], userID)
}

func (m *MemStore) Heard(_ context.Context, post string, userID int64, last int) (int, []string, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	if _, ok := m.users[userID]; !ok {
		return 0, nil, ErrNotFound
	}
	if !slices.ContainsFunc(m.entries, func(e memPlaceEntry) bool { return e.kind == "heard" && e.place == post && e.userID == userID }) {
		m.nextID++
		m.entries = append(m.entries, memPlaceEntry{id: m.nextID, kind: "heard", place: post, userID: userID, day: HeardDay, created: m.now()})
	}
	n, logins := 0, []string{}
	for i := len(m.entries) - 1; i >= 0; i-- {
		e := m.entries[i]
		if e.kind != "heard" || e.place != post || m.leftOut(userID, e.userID) {
			continue
		}
		n++
		if len(logins) < last {
			logins = append(logins, m.users[e.userID].Login)
		}
	}
	return n, logins, nil
}

func (m *MemStore) Entries(_ context.Context, q EntryQuery) (EntryPage, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	page := EntryPage{Entries: []Entry{}}
	day := q.Day.UTC().Truncate(24 * time.Hour)
	for i := len(m.entries) - 1; i >= 0; i-- {
		e := m.entries[i]
		if e.kind != q.Kind || !slices.Contains(q.Places, e.place) || m.leftOut(q.Viewer, e.userID) {
			continue
		}
		page.Total++
		if e.userID == q.Viewer && e.day.Equal(day) {
			page.Signed = true
		}
		if (q.Before == 0 || e.id < q.Before) && len(page.Entries) < q.Limit {
			page.Entries = append(page.Entries, Entry{ID: e.id, Login: m.users[e.userID].Login, At: e.created.UnixMilli(), Choice: e.choice})
		}
	}
	return page, nil
}

func (m *MemStore) Sign(_ context.Context, kind, place string, userID int64, day time.Time, choice string) (Entry, int, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	u, ok := m.users[userID]
	if !ok {
		return Entry{}, 0, ErrNotFound
	}
	day = day.UTC().Truncate(24 * time.Hour)
	at := -1
	today := 0
	for i, e := range m.entries {
		if e.userID == userID && e.day.Equal(day) && e.kind != "heard" {
			today++
			if e.kind == kind && e.place == place {
				at = i
			}
		}
	}
	if at >= 0 {
		m.entries[at].choice = choice
	} else {
		if today >= MaxEntriesADay {
			return Entry{}, 0, ErrTooManyEntries
		}
		m.nextID++
		m.entries = append(m.entries, memPlaceEntry{id: m.nextID, kind: kind, place: place, userID: userID, day: day, choice: choice, created: m.now()})
		at = len(m.entries) - 1
	}
	e := m.entries[at]
	total := 0
	for _, x := range m.entries {
		if x.kind == kind && x.place == place && !m.leftOut(userID, x.userID) {
			total++
		}
	}
	return Entry{ID: e.id, Login: u.Login, At: e.created.UnixMilli(), Choice: e.choice}, total, nil
}

func clonePart(p Part) Part {
	p.Data = append(json.RawMessage(nil), p.Data...)
	return p
}

func compactJSON(data json.RawMessage) json.RawMessage {
	var b bytes.Buffer
	if err := json.Compact(&b, data); err != nil {
		return append(json.RawMessage(nil), data...)
	}
	return b.Bytes()
}
