-- Makes a resent write idempotent: (user, part, wid) -> the rev that write produced (#559).
CREATE TABLE save_writes (
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  part       TEXT   NOT NULL,
  wid        TEXT   NOT NULL,
  rev        BIGINT NOT NULL,                 -- the rev this write produced
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, part, wid)
);
CREATE INDEX save_writes_created_at ON save_writes (created_at);
