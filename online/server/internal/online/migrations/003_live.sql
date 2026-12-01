-- Playing together (#561): logins the owner banned, and players hidden from each other.
CREATE TABLE bans (
  login      TEXT PRIMARY KEY,                -- lower case, as banned
  user_id    BIGINT,                          -- when known: a rename stays banned
  reason     TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX bans_user_id ON bans (user_id);

-- A hide is mutual where it is read (neither sees the other); the row says who hid whom.
CREATE TABLE hides (
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  hidden_id  BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, hidden_id)
);
CREATE INDEX hides_hidden_id ON hides (hidden_id);
