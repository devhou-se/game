package online

import (
	"context"
	"sync"
	"time"
)

// MemCache is a Cache in memory, for tests and DEV_MEMORY=1. It keeps the
// Redis cache's rules, the rev guard included.
type MemCache struct {
	Now func() time.Time // the clock entries expire by; time.Now when nil

	mu       sync.Mutex
	sessions map[string]Session
	saves    map[int64]*memSave
	states   map[string]memEntry[OAuthState]
	codes    map[string]memEntry[LoginCode]
	subs     map[string]map[*memSub]bool
	counts   map[string]memEntry[int64]
}

type memSub struct {
	m       *MemCache
	channel string
	ch      chan []byte
	once    sync.Once
}

func (s *memSub) Messages() <-chan []byte { return s.ch }

func (s *memSub) Close() error {
	s.once.Do(func() {
		s.m.mu.Lock()
		delete(s.m.subs[s.channel], s)
		s.m.mu.Unlock()
		close(s.ch)
	})
	return nil
}

type memSave struct {
	parts   map[string]Part
	loaded  bool
	expires time.Time
}

type memEntry[T any] struct {
	v       T
	expires time.Time
}

// NewMemCache returns an empty MemCache.
func NewMemCache() *MemCache {
	return &MemCache{
		sessions: map[string]Session{},
		saves:    map[int64]*memSave{},
		states:   map[string]memEntry[OAuthState]{},
		codes:    map[string]memEntry[LoginCode]{},
		subs:     map[string]map[*memSub]bool{},
		counts:   map[string]memEntry[int64]{},
	}
}

func (m *MemCache) Incr(_ context.Context, key string, ttl time.Duration) (int64, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	e, ok := m.counts[key]
	if !ok || !e.expires.After(m.now()) {
		e = memEntry[int64]{0, m.now().Add(ttl)}
	}
	e.v++
	m.counts[key] = e
	return e.v, nil
}

func (m *MemCache) Publish(_ context.Context, channel string, payload []byte) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	for s := range m.subs[channel] {
		select {
		case s.ch <- append([]byte(nil), payload...):
		default: // a subscriber that does not read loses messages, as on Redis
		}
	}
	return nil
}

func (m *MemCache) Subscribe(_ context.Context, channel string) (Subscription, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	s := &memSub{m: m, channel: channel, ch: make(chan []byte, 64)}
	if m.subs[channel] == nil {
		m.subs[channel] = map[*memSub]bool{}
	}
	m.subs[channel][s] = true
	return s, nil
}

func (m *MemCache) now() time.Time {
	if m.Now != nil {
		return m.Now()
	}
	return time.Now()
}

func (m *MemCache) Ping(context.Context) error { return nil }

func (m *MemCache) Close() error { return nil }

func (m *MemCache) GetSession(_ context.Context, key string) (*Session, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	s, ok := m.sessions[key]
	if !ok {
		return nil, nil
	}
	if !s.Expires.After(m.now()) {
		delete(m.sessions, key)
		return nil, nil
	}
	return &s, nil
}

func (m *MemCache) SetSession(_ context.Context, key string, s Session) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	if s.Expires.After(m.now()) {
		m.sessions[key] = s
	}
	return nil
}

func (m *MemCache) DelSession(_ context.Context, key string) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	delete(m.sessions, key)
	return nil
}

func (m *MemCache) save(userID int64) *memSave {
	s := m.saves[userID]
	if s != nil && !s.expires.After(m.now()) {
		s = nil
	}
	if s == nil {
		s = &memSave{parts: map[string]Part{}}
		m.saves[userID] = s
	}
	return s
}

func (m *MemCache) GetSave(_ context.Context, userID int64) (map[string]Part, bool, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	s := m.saves[userID]
	if s == nil || !s.expires.After(m.now()) {
		return map[string]Part{}, false, nil
	}
	out := make(map[string]Part, len(s.parts))
	for k, p := range s.parts {
		out[k] = clonePart(p)
	}
	return out, s.loaded, nil
}

func (m *MemCache) setParts(userID int64, parts map[string]Part, loaded bool) {
	m.mu.Lock()
	defer m.mu.Unlock()
	s := m.save(userID)
	for name, p := range parts {
		if cur, ok := s.parts[name]; !ok || p.Rev > cur.Rev {
			s.parts[name] = clonePart(p)
		}
	}
	if loaded {
		s.loaded = true
	}
	s.expires = m.now().Add(SaveCacheTTL)
}

func (m *MemCache) FillSave(_ context.Context, userID int64, parts map[string]Part) error {
	m.setParts(userID, parts, true)
	return nil
}

func (m *MemCache) SetPart(_ context.Context, userID int64, name string, p Part) error {
	m.setParts(userID, map[string]Part{name: p}, false)
	return nil
}

func (m *MemCache) DelSave(_ context.Context, userID int64) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	delete(m.saves, userID)
	return nil
}

func (m *MemCache) PutOAuthState(_ context.Context, state string, v OAuthState) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.states[state] = memEntry[OAuthState]{v, m.now().Add(OAuthStateTTL)}
	return nil
}

func (m *MemCache) TakeOAuthState(_ context.Context, state string) (*OAuthState, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	e, ok := m.states[state]
	delete(m.states, state)
	if !ok || !e.expires.After(m.now()) {
		return nil, nil
	}
	return &e.v, nil
}

func (m *MemCache) PutLoginCode(_ context.Context, code string, v LoginCode) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.codes[code] = memEntry[LoginCode]{v, m.now().Add(LoginCodeTTL)}
	return nil
}

func (m *MemCache) TakeLoginCode(_ context.Context, code string) (*LoginCode, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	e, ok := m.codes[code]
	delete(m.codes, code)
	if !ok || !e.expires.After(m.now()) {
		return nil, nil
	}
	return &e.v, nil
}
