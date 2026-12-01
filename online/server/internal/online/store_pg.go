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

func (s *PGStore) UserByLogin(ctx context.Context, login string) (User, error) {
	var u User
	err := s.pool.QueryRow(ctx, `
		SELECT id, login, name, avatar_url FROM users WHERE lower(login) = lower($1)
		ORDER BY last_login_at DESC LIMIT 1`, login).Scan(&u.ID, &u.Login, &u.Name, &u.AvatarURL)
	if errors.Is(err, pgx.ErrNoRows) {
		return User{}, ErrNotFound
	}
	return u, err
}

func (s *PGStore) DeleteSessions(ctx context.Context, userID int64) ([][]byte, error) {
	rows, err := s.pool.Query(ctx, `DELETE FROM sessions WHERE user_id = $1 RETURNING token_hash`, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var out [][]byte
	for rows.Next() {
		var h []byte
		if err := rows.Scan(&h); err != nil {
			return nil, err
		}
		out = append(out, h)
	}
	return out, rows.Err()
}

// Hide is one transaction with the hider's row locked, so the count holds.
func (s *PGStore) Hide(ctx context.Context, userID, hiddenID int64) error {
	return pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		var n int
		if err := tx.QueryRow(ctx, `SELECT count(*) FROM users WHERE id = $1 OR id = $2`, userID, hiddenID).Scan(&n); err != nil {
			return err
		}
		if n != 2 {
			return ErrNotFound
		}
		if _, err := tx.Exec(ctx, `SELECT 1 FROM users WHERE id = $1 FOR UPDATE`, userID); err != nil {
			return err
		}
		var exists bool
		var count int
		if err := tx.QueryRow(ctx, `SELECT count(*), bool_or(hidden_id = $2) IS TRUE FROM hides WHERE user_id = $1`,
			userID, hiddenID).Scan(&count, &exists); err != nil {
			return err
		}
		if exists {
			return nil
		}
		if count >= MaxHides {
			return ErrTooManyHides
		}
		_, err := tx.Exec(ctx, `INSERT INTO hides (user_id, hidden_id) VALUES ($1, $2) ON CONFLICT DO NOTHING`, userID, hiddenID)
		return err
	})
}

func (s *PGStore) Unhide(ctx context.Context, userID, hiddenID int64) error {
	_, err := s.pool.Exec(ctx, `DELETE FROM hides WHERE user_id = $1 AND hidden_id = $2`, userID, hiddenID)
	return err
}

func (s *PGStore) Hides(ctx context.Context, userID int64) ([]User, error) {
	rows, err := s.pool.Query(ctx, `
		SELECT u.id, u.login, u.name, u.avatar_url FROM hides h JOIN users u ON u.id = h.hidden_id
		WHERE h.user_id = $1 ORDER BY h.created_at, u.id`, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []User{}
	for rows.Next() {
		var u User
		if err := rows.Scan(&u.ID, &u.Login, &u.Name, &u.AvatarURL); err != nil {
			return nil, err
		}
		out = append(out, u)
	}
	return out, rows.Err()
}

func (s *PGStore) HiddenBy(ctx context.Context, userID int64) ([]int64, error) {
	rows, err := s.pool.Query(ctx, `SELECT user_id FROM hides WHERE hidden_id = $1 ORDER BY user_id`, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []int64{}
	for rows.Next() {
		var id int64
		if err := rows.Scan(&id); err != nil {
			return nil, err
		}
		out = append(out, id)
	}
	return out, rows.Err()
}

func (s *PGStore) Ban(ctx context.Context, login string, userID int64, reason string) error {
	_, err := s.pool.Exec(ctx, `
		INSERT INTO bans (login, user_id, reason) VALUES (lower($1), NULLIF($2::bigint, 0), $3)
		ON CONFLICT (login) DO UPDATE SET user_id = COALESCE(EXCLUDED.user_id, bans.user_id), reason = EXCLUDED.reason`,
		login, userID, reason)
	return err
}

func (s *PGStore) Unban(ctx context.Context, login string, userID int64) (bool, error) {
	tag, err := s.pool.Exec(ctx, `DELETE FROM bans WHERE login = lower($1) OR (user_id = $2 AND $2 <> 0)`, login, userID)
	if err != nil {
		return false, err
	}
	return tag.RowsAffected() > 0, nil
}

func (s *PGStore) Bans(ctx context.Context) ([]Ban, error) {
	rows, err := s.pool.Query(ctx, `SELECT login, COALESCE(user_id, 0), reason, created_at FROM bans ORDER BY login`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []Ban{}
	for rows.Next() {
		var b Ban
		if err := rows.Scan(&b.Login, &b.UserID, &b.Reason, &b.Created); err != nil {
			return nil, err
		}
		out = append(out, b)
	}
	return out, rows.Err()
}

// IsBanned matches the id, or the login of a ban that has not learnt its id
// yet (and then records it): a login a banned user left is free for another.
func (s *PGStore) IsBanned(ctx context.Context, userID int64, login string) (bool, error) {
	var one int
	err := s.pool.QueryRow(ctx, `SELECT 1 FROM bans WHERE user_id = $1 AND $1 <> 0 LIMIT 1`, userID).Scan(&one)
	if err == nil {
		return true, nil
	}
	if !errors.Is(err, pgx.ErrNoRows) {
		return false, err
	}
	tag, err := s.pool.Exec(ctx, `UPDATE bans SET user_id = $1 WHERE login = lower($2) AND user_id IS NULL`, userID, login)
	if err != nil {
		return false, err
	}
	return tag.RowsAffected() > 0, nil
}

// pagesLeftOut is the SQL condition that leaves out an entry `e` (joined to its
// user `u`) of a banned user or of a player the viewer ($1) hid.
const pagesLeftOut = `NOT EXISTS (SELECT 1 FROM bans b WHERE b.user_id = e.user_id OR (b.user_id IS NULL AND b.login = lower(u.login)))
	AND NOT EXISTS (SELECT 1 FROM hides h WHERE h.user_id = $1 AND h.hidden_id = e.user_id)`

func (s *PGStore) Heard(ctx context.Context, post string, userID int64, last int) (int, []string, error) {
	if _, err := s.pool.Exec(ctx, `
		INSERT INTO place_entries (kind, place, user_id, day) VALUES ('heard', $1, $2, $3)
		ON CONFLICT (kind, place, user_id, day) DO NOTHING`, post, userID, HeardDay); err != nil {
		var pgErr *pgconn.PgError
		if errors.As(err, &pgErr) && pgErr.Code == "23503" {
			return 0, nil, ErrNotFound
		}
		return 0, nil, err
	}
	var n int
	if err := s.pool.QueryRow(ctx, `SELECT count(*) FROM place_entries e JOIN users u ON u.id = e.user_id
		WHERE e.kind = 'heard' AND e.place = $2 AND `+pagesLeftOut, userID, post).Scan(&n); err != nil {
		return 0, nil, err
	}
	rows, err := s.pool.Query(ctx, `SELECT u.login FROM place_entries e JOIN users u ON u.id = e.user_id
		WHERE e.kind = 'heard' AND e.place = $2 AND `+pagesLeftOut+` ORDER BY e.id DESC LIMIT $3`, userID, post, last)
	if err != nil {
		return 0, nil, err
	}
	defer rows.Close()
	logins := []string{}
	for rows.Next() {
		var l string
		if err := rows.Scan(&l); err != nil {
			return 0, nil, err
		}
		logins = append(logins, l)
	}
	return n, logins, rows.Err()
}

func (s *PGStore) Entries(ctx context.Context, q EntryQuery) (EntryPage, error) {
	page := EntryPage{Entries: []Entry{}}
	day := q.Day.UTC().Truncate(24 * time.Hour)
	where := `e.kind = $2 AND e.place = ANY($3) AND ` + pagesLeftOut
	if err := s.pool.QueryRow(ctx, `SELECT count(*), bool_or(e.user_id = $1 AND e.day = $4) IS TRUE
		FROM place_entries e JOIN users u ON u.id = e.user_id WHERE `+where, q.Viewer, q.Kind, q.Places, day).
		Scan(&page.Total, &page.Signed); err != nil {
		return page, err
	}
	rows, err := s.pool.Query(ctx, `SELECT e.id, u.login, e.created_at, e.choice
		FROM place_entries e JOIN users u ON u.id = e.user_id WHERE `+where+` AND ($4::date IS NOT NULL) AND ($5 = 0 OR e.id < $5)
		ORDER BY e.id DESC LIMIT $6`, q.Viewer, q.Kind, q.Places, day, q.Before, q.Limit)
	if err != nil {
		return page, err
	}
	defer rows.Close()
	for rows.Next() {
		var e Entry
		var at time.Time
		if err := rows.Scan(&e.ID, &e.Login, &at, &e.Choice); err != nil {
			return page, err
		}
		e.At = at.UnixMilli()
		page.Entries = append(page.Entries, e)
	}
	return page, rows.Err()
}

// Sign is one transaction with the user's row locked, so the daily cap holds.
func (s *PGStore) Sign(ctx context.Context, kind, place string, userID int64, day time.Time, choice string) (Entry, int, error) {
	day = day.UTC().Truncate(24 * time.Hour)
	var e Entry
	var total int
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		if err := tx.QueryRow(ctx, `SELECT login FROM users WHERE id = $1 FOR UPDATE`, userID).Scan(&e.Login); err != nil {
			if errors.Is(err, pgx.ErrNoRows) {
				return ErrNotFound
			}
			return err
		}
		var at time.Time
		err := tx.QueryRow(ctx, `UPDATE place_entries SET choice = $5 WHERE kind = $1 AND place = $2 AND user_id = $3 AND day = $4
			RETURNING id, created_at`, kind, place, userID, day, choice).Scan(&e.ID, &at)
		if errors.Is(err, pgx.ErrNoRows) {
			var today int
			if err := tx.QueryRow(ctx, `SELECT count(*) FROM place_entries WHERE user_id = $1 AND day = $2 AND kind <> 'heard'`,
				userID, day).Scan(&today); err != nil {
				return err
			}
			if today >= MaxEntriesADay {
				return ErrTooManyEntries
			}
			err = tx.QueryRow(ctx, `INSERT INTO place_entries (kind, place, user_id, day, choice) VALUES ($1, $2, $3, $4, $5)
				RETURNING id, created_at`, kind, place, userID, day, choice).Scan(&e.ID, &at)
		}
		if err != nil {
			return err
		}
		e.At = at.UnixMilli()
		e.Choice = choice
		return tx.QueryRow(ctx, `SELECT count(*) FROM place_entries e JOIN users u ON u.id = e.user_id
			WHERE e.kind = $2 AND e.place = $3 AND `+pagesLeftOut, userID, kind, place).Scan(&total)
	})
	return e, total, err
}
