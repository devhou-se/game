package online

import (
	"bytes"
	"context"
	"encoding/json"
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
