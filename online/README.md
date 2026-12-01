# devhou.se online (#559)

The online site, **mmo.devhou.se**: the same game as game.devhou.se behind a GitHub sign-in, with the save
kept by a small Go backend at **mmo.devh.se** so it follows the player from one device to another. How it works
is in `gamev2/docs/online.md`.

- `web/` — the sign-in gate and save sync (`Online.js`, `Merge.js`), the other players over the live socket
  (`Live.js`, `Peers.js`, `Players.js`, the emote wheel `Wheel.js`, following `Follow.js`, who heard a blog post and the Devhouse guestbooks `Pages.js`, the shrines' ema `Ema.js`, swapping rally stamps `Trade.js`, gifts `Gift.js`: #561), the build that puts them in front of the offline build
  (`build.js`), and the browser checks (`e2e.js`, `e2e-live.js`, sharing `e2e-lib.js`).
- `server/` — the backend, `devhouse-online` (Go; Postgres is the record, Redis in front).
- `compose.yaml`, `.env.example` — a sample deployment: the backend, Postgres and Redis.
- `firebase.json` — the Firebase site `devhouse-mmo`, deployed by `.github/workflows/deploy-online.yml`.

## For the owner

**The GitHub OAuth app** belongs to the `devhou-se` org, not to a person's account (#571), so it does not go with
whoever registered it. An org owner registers it (github.com/organizations/devhou-se/settings/applications:
the org's Settings → Developer settings → OAuth Apps → New OAuth app) or moves an existing one there (the app's
settings → Transfer ownership → `devhou-se`, which keeps its client id and secret):

| Field | Value |
|---|---|
| Homepage URL | `https://mmo.devhou.se` |
| Authorization callback URL | `https://mmo.devh.se/auth/github/callback` (that is `<PUBLIC_URL>/auth/github/callback`) |

No scope is asked for: the backend reads the player's id, login, name and avatar once, at sign-in.

Players are keyed by their GitHub account id, not by the app, so a new app keeps every save: swap
`GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` for its own, restart the backend, then delete the old app. Each
player sees GitHub's authorise prompt once more.

**The container's environment** (`.env.example` has them all):

| Variable | Example | Meaning |
|---|---|---|
| `PUBLIC_URL` | `https://mmo.devh.se` | The backend's own public origin; builds the callback URL |
| `FRONTEND_ORIGINS` | `https://mmo.devhou.se,https://devhouse-mmo.web.app` | Origins allowed by CORS and as places to return to after sign-in; the first is the default. Keep `devhouse-mmo.web.app` while the custom domain is not live |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | from the OAuth app | Required (unless `GITHUB_MOCK=1`) |
| `DATABASE_URL` | `postgres://devhouse:…@postgres:5432/devhouse?sslmode=disable` | Postgres |
| `REDIS_URL` | `redis://redis:6379/0` | Redis |
| `LISTEN_ADDR` | `:8080` (default) | Where it listens |
| `SESSION_TTL` | `720h` (default) | How long a sign-in lasts |
| `GITHUB_MOCK`, `DEV_MEMORY` | unset | Local only (refused unless `PUBLIC_URL` is localhost): a mock GitHub at `/mock-github`; memory instead of Postgres and Redis |

**Run it**: copy `.env.example` to `.env` beside `compose.yaml` and fill it in (the sample compose file builds
`DATABASE_URL` and `REDIS_URL` itself, so there it asks for `POSTGRES_PASSWORD` instead), then

```bash
docker compose up -d                       # the backend on :8080, Postgres and Redis on the compose network
docker compose pull && docker compose up -d   # update to the image the last "Deploy Online" run pushed
```

Put TLS in front of port 8080 (your proxy) for `mmo.devh.se`. The proxy must pass **WebSocket upgrades** on
`/v1/live` (the other players are drawn over it; without it the game plays on alone). The image is
`registry.baileys.dev/devhouse-online:latest` (also tagged with each commit's sha), built for amd64 and arm64.

**Back up** Postgres: `docker compose exec postgres pg_dump -U devhouse devhouse > devhouse.sql`. Redis holds
nothing that is not also in Postgres or short-lived (sign-in state for 10 minutes, login codes for 60 s,
sessions and saves cached), so it needs no backup; while it is down the backend serves from Postgres and only a
new sign-in waits for it.

**Ban, unban and kick** a GitHub login (the player can type nothing others see, but a hide in Menu → Players is
every player's own answer to a nuisance; these are yours):

```bash
docker compose exec online /devhouse-online ban <login> [reason…]   # refuse sign-in, end every session, close the live socket
docker compose exec online /devhouse-online unban <login>           # also finds a banned player who was renamed since
docker compose exec online /devhouse-online kick <login>            # end every session and the live socket; they can sign in again
docker compose exec online /devhouse-online bans                    # list them
```

A ban follows the GitHub account, not the name, once it has seen it (a rename stays banned). The commands reach
the running server through Redis; they warn if it could not be reached (then an open socket stays open until it
reconnects, when it is refused).

The frontend deploys itself on every push to master that touches `online/` or `gamev2/`; the backend is pulled
by you. Until the domain's certificate is ready the site is at https://devhouse-mmo.web.app.

## For developers

```bash
# the backend's tests (Go 1.27): add TEST_DATABASE_URL / TEST_REDIS_URL to run the Postgres and Redis ones too
cd online/server && go vet ./... && go test ./...

# the backend with the mock GitHub and no database, on :8080
cd online/server && PUBLIC_URL=http://127.0.0.1:8080 FRONTEND_ORIGINS=http://127.0.0.1:8001 \
    DEV_MEMORY=1 GITHUB_MOCK=1 LISTEN_ADDR=127.0.0.1:8080 go run ./cmd/devhouse-online

# the site, built for that backend, served on :8001 (another origin, as in production)
node online/web/build.js --api http://127.0.0.1:8080
cd online/dist && python3 -m http.server 8001 --bind 127.0.0.1

# the unit tests of the gate, the merge, the live socket's client and the builds; the browser checks against the real backend
cd gamev2 && node tools/test_game.js online place
node online/web/e2e.js
node online/web/e2e-live.js   # two players: every #561 feature, with real keys and taps on a desktop and a phone
```

Sign in at http://127.0.0.1:8001 with any login in the mock's form. A local Postgres and Redis for the store
tests: `initdb -D /tmp/pg && pg_ctl -D /tmp/pg -o "-p 5433 -k /tmp" start`, `redis-server --port 6380 --daemonize yes`,
then `TEST_DATABASE_URL=postgres://$USER@127.0.0.1:5433/postgres?sslmode=disable TEST_REDIS_URL=redis://127.0.0.1:6380/0`.
