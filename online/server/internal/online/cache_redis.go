package online

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"strconv"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
)

// RedisCache is the Redis Cache. Keys:
//
//	session:<hex hash>     {uid, login, name, avatar_url, exp}, TTL to exp
//	save:<uid> (hash)      <part> -> {rev, ts, data}; <part>:rev -> rev; _loaded; TTL 24 h
//	oauth:state:<state>    {origin, challenge}, 10 min, read with GETDEL
//	oauth:code:<code>      {user, challenge}, 60 s, read with GETDEL
//	live:ctl (pub/sub)     the live socket's control channel (#561)
//	gifts:<uid>:<yyyymmdd> the gifts a player gave that UTC day (#561), 48 h
type RedisCache struct {
	rdb *redis.Client
}

// NewRedisCache connects lazily to redisURL (redis://host:port/db).
func NewRedisCache(redisURL string) (*RedisCache, error) {
	opt, err := redis.ParseURL(redisURL)
	if err != nil {
		return nil, fmt.Errorf("REDIS_URL: %w", err)
	}
	opt.DialTimeout = 2 * time.Second
	opt.ReadTimeout = 2 * time.Second
	opt.WriteTimeout = 2 * time.Second
	opt.MaxRetries = 1
	opt.DialerRetries = 1 // while Redis is down, fall through to Postgres at once
	return &RedisCache{rdb: redis.NewClient(opt)}, nil
}

// Client is the underlying client (tests flush the test database through it).
func (c *RedisCache) Client() *redis.Client { return c.rdb }

func (c *RedisCache) Ping(ctx context.Context) error { return c.rdb.Ping(ctx).Err() }

func (c *RedisCache) Close() error { return c.rdb.Close() }

type redisSession struct {
	UID       int64  `json:"uid"`
	Login     string `json:"login"`
	Name      string `json:"name"`
	AvatarURL string `json:"avatar_url"`
	Exp       int64  `json:"exp"` // unix milliseconds
}

func (c *RedisCache) GetSession(ctx context.Context, key string) (*Session, error) {
	raw, err := c.rdb.Get(ctx, "session:"+key).Bytes()
	if errors.Is(err, redis.Nil) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var v redisSession
	if err := json.Unmarshal(raw, &v); err != nil || v.UID <= 0 {
		return nil, nil // unreadable: treat as a miss and refill
	}
	return &Session{
		User:    User{ID: v.UID, Login: v.Login, Name: v.Name, AvatarURL: v.AvatarURL},
		Expires: time.UnixMilli(v.Exp),
	}, nil
}

func (c *RedisCache) SetSession(ctx context.Context, key string, s Session) error {
	ttl := time.Until(s.Expires)
	if ttl <= 0 {
		return nil
	}
	raw, _ := json.Marshal(redisSession{
		UID: s.User.ID, Login: s.User.Login, Name: s.User.Name, AvatarURL: s.User.AvatarURL,
		Exp: s.Expires.UnixMilli(),
	})
	return c.rdb.Set(ctx, "session:"+key, raw, ttl).Err()
}

func (c *RedisCache) DelSession(ctx context.Context, key string) error {
	return c.rdb.Del(ctx, "session:"+key).Err()
}

func saveKey(userID int64) string { return "save:" + strconv.FormatInt(userID, 10) }

// setPartsScript sets each part only when its rev is greater than the cached
// one, so a fill read from Postgres before a write committed cannot replace
// that write, whichever reaches Redis first.
//
//	KEYS[1] = save:<uid>
//	ARGV[1] = TTL in milliseconds, ARGV[2] = "1" to mark the save loaded,
//	then triples of part name, rev, {rev, ts, data} JSON.
var setPartsScript = redis.NewScript(`
local key = KEYS[1]
for i = 3, #ARGV, 3 do
  local part = ARGV[i]
  local rev = tonumber(ARGV[i + 1])
  local cur = tonumber(redis.call('HGET', key, part .. ':rev') or '0') or 0
  if rev > cur then
    redis.call('HSET', key, part, ARGV[i + 2], part .. ':rev', ARGV[i + 1])
  end
end
if ARGV[2] == '1' then
  redis.call('HSET', key, '_loaded', '1')
end
redis.call('PEXPIRE', key, ARGV[1])
return 1
`)

func (c *RedisCache) setParts(ctx context.Context, userID int64, parts map[string]Part, loaded bool) error {
	flag := "0"
	if loaded {
		flag = "1"
	}
	args := []any{SaveCacheTTL.Milliseconds(), flag}
	for name, p := range parts {
		raw, err := json.Marshal(p)
		if err != nil {
			return err
		}
		args = append(args, name, p.Rev, raw)
	}
	return setPartsScript.Run(ctx, c.rdb, []string{saveKey(userID)}, args...).Err()
}

func (c *RedisCache) FillSave(ctx context.Context, userID int64, parts map[string]Part) error {
	return c.setParts(ctx, userID, parts, true)
}

func (c *RedisCache) SetPart(ctx context.Context, userID int64, name string, p Part) error {
	return c.setParts(ctx, userID, map[string]Part{name: p}, false)
}

func (c *RedisCache) GetSave(ctx context.Context, userID int64) (map[string]Part, bool, error) {
	all, err := c.rdb.HGetAll(ctx, saveKey(userID)).Result()
	if err != nil {
		return nil, false, err
	}
	parts := map[string]Part{}
	loaded := false
	for field, raw := range all {
		switch {
		case field == "_loaded":
			loaded = true
		case strings.HasSuffix(field, ":rev"):
		default:
			var p Part
			if err := json.Unmarshal([]byte(raw), &p); err != nil {
				return nil, false, fmt.Errorf("cached part %q: %w", field, err)
			}
			parts[field] = p
		}
	}
	return parts, loaded, nil
}

func (c *RedisCache) DelSave(ctx context.Context, userID int64) error {
	return c.rdb.Del(ctx, saveKey(userID)).Err()
}

func (c *RedisCache) put(ctx context.Context, key string, v any, ttl time.Duration) error {
	raw, err := json.Marshal(v)
	if err != nil {
		return err
	}
	return c.rdb.Set(ctx, key, raw, ttl).Err()
}

func (c *RedisCache) take(ctx context.Context, key string, v any) (bool, error) {
	raw, err := c.rdb.GetDel(ctx, key).Bytes()
	if errors.Is(err, redis.Nil) {
		return false, nil
	}
	if err != nil {
		return false, err
	}
	if err := json.Unmarshal(raw, v); err != nil {
		return false, nil
	}
	return true, nil
}

func (c *RedisCache) PutOAuthState(ctx context.Context, state string, v OAuthState) error {
	return c.put(ctx, "oauth:state:"+state, v, OAuthStateTTL)
}

func (c *RedisCache) TakeOAuthState(ctx context.Context, state string) (*OAuthState, error) {
	var v OAuthState
	ok, err := c.take(ctx, "oauth:state:"+state, &v)
	if !ok {
		return nil, err
	}
	return &v, nil
}

func (c *RedisCache) PutLoginCode(ctx context.Context, code string, v LoginCode) error {
	return c.put(ctx, "oauth:code:"+code, v, LoginCodeTTL)
}

func (c *RedisCache) TakeLoginCode(ctx context.Context, code string) (*LoginCode, error) {
	var v LoginCode
	ok, err := c.take(ctx, "oauth:code:"+code, &v)
	if !ok {
		return nil, err
	}
	return &v, nil
}

// incrScript adds one and sets the TTL of a new counter, in one step.
var incrScript = redis.NewScript(`
local n = redis.call('INCR', KEYS[1])
if n == 1 then redis.call('PEXPIRE', KEYS[1], ARGV[1]) end
return n
`)

func (c *RedisCache) Incr(ctx context.Context, key string, ttl time.Duration) (int64, error) {
	return incrScript.Run(ctx, c.rdb, []string{key}, ttl.Milliseconds()).Int64()
}

func (c *RedisCache) Publish(ctx context.Context, channel string, payload []byte) error {
	return c.rdb.Publish(ctx, channel, payload).Err()
}

// Subscribe confirms the subscription before it returns, so a Redis that is
// down is an error here; once subscribed, go-redis reconnects by itself.
func (c *RedisCache) Subscribe(ctx context.Context, channel string) (Subscription, error) {
	ps := c.rdb.Subscribe(ctx, channel)
	if _, err := ps.Receive(ctx); err != nil {
		ps.Close()
		return nil, err
	}
	s := &redisSub{ps: ps, ch: make(chan []byte, 64)}
	go func() {
		defer close(s.ch)
		for m := range ps.Channel() {
			s.ch <- []byte(m.Payload)
		}
	}()
	return s, nil
}

type redisSub struct {
	ps *redis.PubSub
	ch chan []byte
}

func (s *redisSub) Messages() <-chan []byte { return s.ch }
func (s *redisSub) Close() error            { return s.ps.Close() }
