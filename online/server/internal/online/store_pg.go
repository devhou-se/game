package online

import (
	"context"
	"embed"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
	"github.com/jackc/pgx/v5/pgxpool"
)

//go:embed migrations/*.sql
var migrationFiles embed.FS

// migrationLock is the pg_advisory_lock key held while migrations run, so two
// servers starting together do not both apply them.
const migrationLock int64 = 559_0001

// PGStore is the Postgres Store.
type PGStore struct {
	pool *pgxpool.Pool
}

// OpenPGStore connects to databaseURL and applies any migration not yet applied.
func OpenPGStore(ctx context.Context, databaseURL string) (*PGStore, error) {
	cfg, err := pgxpool.ParseConfig(databaseURL)
	if err != nil {
		return nil, fmt.Errorf("DATABASE_URL: %w", err)
	}
	pool, err := pgxpool.NewWithConfig(ctx, cfg)
	if err != nil {
		return nil, err
	}
	s := &PGStore{pool: pool}
	if err := s.Migrate(ctx); err != nil {
		pool.Close()
		return nil, err
	}
	return s, nil
}

type migration struct {
	version int
	name    string
	sql     string
}

func loadMigrations() ([]migration, error) {
	entries, err := fs.ReadDir(migrationFiles, "migrations")
	if err != nil {
		return nil, err
	}
	var out []migration
	seen := map[int]string{}
	for _, e := range entries {
		name := e.Name()
		num, _, ok := strings.Cut(name, "_")
		v, err := strconv.Atoi(num)
		if !ok || err != nil || v <= 0 {
			return nil, fmt.Errorf("migration %s: the name must start with its number, as 001_name.sql", name)
		}
		if prev, dup := seen[v]; dup {
			return nil, fmt.Errorf("migrations %s and %s share a number", prev, name)
		}
		seen[v] = name
		body, err := migrationFiles.ReadFile("migrations/" + name)
		if err != nil {
			return nil, err
		}
		out = append(out, migration{version: v, name: name, sql: string(body)})
	}
	sort.Slice(out, func(i, j int) bool { return out[i].version < out[j].version })
	return out, nil
}

// Migrate applies the embedded migrations in order under an advisory lock,
// recording each in schema_migrations.
func (s *PGStore) Migrate(ctx context.Context) error {
	migs, err := loadMigrations()
	if err != nil {
		return err
	}
	conn, err := s.pool.Acquire(ctx)
	if err != nil {
		return err
	}
	defer conn.Release()
	if _, err := conn.Exec(ctx, `SELECT pg_advisory_lock($1)`, migrationLock); err != nil {
		return fmt.Errorf("migration lock: %w", err)
	}
	defer func() {
		// A fresh context: the caller's may be done, and the lock must go.
		uctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancel()
		_, _ = conn.Exec(uctx, `SELECT pg_advisory_unlock($1)`, migrationLock)
	}()
	if _, err := conn.Exec(ctx, `CREATE TABLE IF NOT EXISTS schema_migrations (
		version    INTEGER PRIMARY KEY,
		name       TEXT NOT NULL,
		applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
	)`); err != nil {
		return fmt.Errorf("schema_migrations: %w", err)
	}
	applied := map[int]bool{}
	rows, err := conn.Query(ctx, `SELECT version FROM schema_migrations`)
	if err != nil {
		return err
	}
	for rows.Next() {
		var v int
		if err := rows.Scan(&v); err != nil {
			rows.Close()
			return err
		}
		applied[v] = true
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return err
	}
	for _, m := range migs {
		if applied[m.version] {
			continue
		}
		err := pgx.BeginFunc(ctx, conn.Conn(), func(tx pgx.Tx) error {
			if _, err := tx.Exec(ctx, m.sql); err != nil {
				return err
			}
			_, err := tx.Exec(ctx, `INSERT INTO schema_migrations (version, name) VALUES ($1, $2)`, m.version, m.name)
			return err
		})
		if err != nil {
			return fmt.Errorf("migration %s: %w", m.name, err)
		}
	}
	return nil
}

func (s *PGStore) Ping(ctx context.Context) error { return s.pool.Ping(ctx) }

func (s *PGStore) Close() { s.pool.Close() }

func (s *PGStore) UpsertUser(ctx context.Context, u User) error {
	_, err := s.pool.Exec(ctx, `
		INSERT INTO users (id, login, name, avatar_url) VALUES ($1, $2, $3, $4)
		ON CONFLICT (id) DO UPDATE SET login = EXCLUDED.login, name = EXCLUDED.name,
			avatar_url = EXCLUDED.avatar_url, last_login_at = now()`,
		u.ID, u.Login, u.Name, u.AvatarURL)
	return err
}

func (s *PGStore) CreateSession(ctx context.Context, hash []byte, userID int64, expires time.Time) error {
	_, err := s.pool.Exec(ctx,
		`INSERT INTO sessions (token_hash, user_id, expires_at) VALUES ($1, $2, $3)`,
		hash, userID, expires)
	return err
}

func (s *PGStore) GetSession(ctx context.Context, hash []byte) (Session, error) {
	var out Session
	err := s.pool.QueryRow(ctx, `
		SELECT u.id, u.login, u.name, u.avatar_url, s.expires_at
		FROM sessions s JOIN users u ON u.id = s.user_id
		WHERE s.token_hash = $1 AND s.expires_at > now()`, hash).
		Scan(&out.User.ID, &out.User.Login, &out.User.Name, &out.User.AvatarURL, &out.Expires)
	if errors.Is(err, pgx.ErrNoRows) {
		return Session{}, ErrNotFound
	}
	return out, err
}

func (s *PGStore) DeleteSession(ctx context.Context, hash []byte) error {
	_, err := s.pool.Exec(ctx, `DELETE FROM sessions WHERE token_hash = $1`, hash)
	return err
}

func (s *PGStore) LoadParts(ctx context.Context, userID int64) (map[string]Part, error) {
	rows, err := s.pool.Query(ctx, `SELECT part, rev, ts, data::text FROM saves WHERE user_id = $1`, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := map[string]Part{}
	for rows.Next() {
		var name, data string
		var p Part
		if err := rows.Scan(&name, &p.Rev, &p.TS, &data); err != nil {
			return nil, err
		}
		p.Data = json.RawMessage(data)
		out[name] = p
	}
	return out, rows.Err()
}

// WritePart is one transaction: the user's row is locked first, so writes of
// one user (and the count of their parts) are serialised.
func (s *PGStore) WritePart(ctx context.Context, w Write) (WriteResult, error) {
	var res WriteResult
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		res = WriteResult{}
		var one int
		if err := tx.QueryRow(ctx, `SELECT 1 FROM users WHERE id = $1 FOR UPDATE`, w.UserID).Scan(&one); err != nil {
			if errors.Is(err, pgx.ErrNoRows) {
				return ErrNotFound
			}
			return err
		}
		err := tx.QueryRow(ctx, `SELECT rev FROM save_writes WHERE user_id = $1 AND part = $2 AND wid = $3`,
			w.UserID, w.Part, w.WID).Scan(&res.Rev)
		if err == nil {
			res.Replayed = true
			return nil // a resent write: what it got the first time
		}
		if !errors.Is(err, pgx.ErrNoRows) {
			return err
		}

		var rev int64
		if w.Base == 0 {
			var count int
			var exists bool
			if err := tx.QueryRow(ctx,
				`SELECT count(*), bool_or(part = $2) IS TRUE FROM saves WHERE user_id = $1`,
				w.UserID, w.Part).Scan(&count, &exists); err != nil {
				return err
			}
			if !exists && count >= MaxParts {
				return ErrTooManyParts
			}
			err = tx.QueryRow(ctx, `
				INSERT INTO saves (user_id, part, rev, ts, data) VALUES ($1, $2, 1, $3, $4::jsonb)
				ON CONFLICT (user_id, part) DO NOTHING RETURNING rev`,
				w.UserID, w.Part, w.TS, string(w.Data)).Scan(&rev)
		} else {
			err = tx.QueryRow(ctx, `
				UPDATE saves SET rev = rev + 1, ts = $4, data = $5::jsonb, updated_at = now()
				WHERE user_id = $1 AND part = $2 AND rev = $3 RETURNING rev`,
				w.UserID, w.Part, w.Base, w.TS, string(w.Data)).Scan(&rev)
		}
		if errors.Is(err, pgx.ErrNoRows) {
			res.Conflict = true
			var data string
			err := tx.QueryRow(ctx, `SELECT rev, ts, data::text FROM saves WHERE user_id = $1 AND part = $2`,
				w.UserID, w.Part).Scan(&res.Current.Rev, &res.Current.TS, &data)
			if errors.Is(err, pgx.ErrNoRows) {
				return nil // no part stored: rev 0
			}
			res.Current.Data = json.RawMessage(data)
			return err
		}
		if err != nil {
			return err
		}
		res.Rev = rev
		_, err = tx.Exec(ctx, `
			INSERT INTO save_writes (user_id, part, wid, rev) VALUES ($1, $2, $3, $4)
			ON CONFLICT DO NOTHING`, w.UserID, w.Part, w.WID, rev)
		return err
	})
	var pgErr *pgconn.PgError
	if errors.As(err, &pgErr) && (pgErr.Code == "22P05" || pgErr.Code == "22P02") {
		// JSONB refuses what JSON allows in a few corners (a \u0000 in a string).
		return WriteResult{}, ErrBadData
	}
	if err != nil {
		return WriteResult{}, err
	}
	return res, nil
}

func (s *PGStore) Cleanup(ctx context.Context) error {
	if _, err := s.pool.Exec(ctx, `DELETE FROM sessions WHERE expires_at <= now()`); err != nil {
		return err
	}
	_, err := s.pool.Exec(ctx, `DELETE FROM save_writes WHERE created_at < now() - $1::interval`,
		fmt.Sprintf("%d seconds", int64(WriteRetention/time.Second)))
	return err
}
