-- Accounts, sessions and the save, one row per part (#559).
CREATE TABLE users (
  id            BIGINT PRIMARY KEY,           -- GitHub's numeric user id (a rename keeps it)
  login         TEXT NOT NULL,                -- refreshed at every sign-in
  name          TEXT NOT NULL DEFAULT '',
  avatar_url    TEXT NOT NULL DEFAULT '',
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_login_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE sessions (
  token_hash BYTEA PRIMARY KEY,               -- SHA-256 of the bearer token; the token is never stored
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  expires_at TIMESTAMPTZ NOT NULL
);
CREATE INDEX sessions_expires_at ON sessions (expires_at);
CREATE INDEX sessions_user_id ON sessions (user_id);

CREATE TABLE saves (
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  part       TEXT   NOT NULL,
  rev        BIGINT NOT NULL,
  ts         BIGINT NOT NULL,                 -- the device's clock (ms) when it changed the part
  data       JSONB  NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, part)
);
