-- The guestbooks, the ema walls and who heard a post (#561): one list of entries per place.
CREATE TABLE place_entries (
  id         BIGSERIAL PRIMARY KEY,
  kind       TEXT   NOT NULL,                  -- 'guestbook' | 'ema' | 'heard'
  place      TEXT   NOT NULL,                  -- 'devhouse:Tokyo', 'shrine:<room key>', a post id
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  day        DATE   NOT NULL,                  -- the UTC day; 1970-01-01 for 'heard' (once ever)
  choice     TEXT   NOT NULL DEFAULT '',       -- an emote id, a wish id, or ''
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (kind, place, user_id, day)
);
CREATE INDEX place_entries_place ON place_entries (kind, place, id DESC);
CREATE INDEX place_entries_user_day ON place_entries (user_id, day);
