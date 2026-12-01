# Design: online mode, first drop (#559)

Paths are from the repository root. Read from the code at `941cc4bf`; the login page was mocked as static HTML
in the game's fonts and screenshotted (`/work/media/559-login-mock-*.png`). Nothing was built. The Workshop
container has no Go, Docker, Postgres or Redis; it does reach `go.dev`, `proxy.golang.org`, Maven Central and
`download.redis.io` (checked), which is what the Tests section relies on.

## Context

The game is a static site (`gamev2/`, built by `gamev2/tools/build_dist.js`, deployed to `game.devhou.se`) and
every save is `localStorage` (`gamev2_shop`, `gamev2_painted_tiles`, `gamev2_character`,
`gamev2_custom_character`). Where the player stands is not saved at all: every load starts beside the cast
(`GameScene.startPosition` -> `Trips.startFor`).

The ticket and the owner's answers ask for:

- a second site, **mmo.devhou.se** (Firebase site `devhouse-mmo`, checked at `devhouse-mmo.web.app` until the
  domain's certificate is ready), that needs a **GitHub sign-in** (an OAuth app, routed through the backend) and
  offers "Don't have a GitHub account? You can still play solo" linking to `game.devhou.se`;
- online players get **only the custom character**, named by their GitHub username, with no way to change it;
- a **Go backend** at **mmo.devh.se** on the owner's Docker host, state in **Postgres with Redis in front**, a
  sample compose file, image `registry.baileys.dev/devhouse-online:latest` (no registry credentials);
- the **server syncs the player's state** (money, items, everything saved, and the place they stand), so a
  phone opens where the laptop left off; a conflict that cannot be merged goes to the **earlier timestamp**;
- **the place is saved offline too**; offline saves stay in the browser, online saves go to the backend;
- a GitHub that can be **mocked** for tests;
- the regular pipeline keeps deploying only the offline game; a **new workflow** deploys the online frontend and
  pushes the backend image. Multiplayer is not in this drop.

`gamev2/docs/online.md` is the #543 plan (house codes, Node and SQLite, one site with a flag). The ticket
replaces its accounts, server and deployment; this design keeps its save model (parts with revisions, merge in
the browser, an opaque save on the server) and leaves its presence sections as the plan for later.

## Approach

**One game, two sites.** The online site is the offline build plus one extra script and a different
`index.html`. All online-only code lives in a new top-level `online/` (`web/`, `server/`), outside `gamev2/`:
the regular workflow watches `gamev2/**` and publishes a copy of `gamev2/`, so it cannot publish what is not
there, and `gamev2/tools/build_dist.js`, `firebase.json` and `firebase-hosting-gamev2.yml` are not edited.
`online/web/build.js` calls the existing build, then swaps the built page's bundle tag for a small **gate**
script. The gate signs the player in, pulls their save into `localStorage`, and only then loads the unchanged
game bundle. So the game still boots from `localStorage` exactly as today (`Shop.load`, `AchievementManager.load`,
`CharacterCreator.applySaved`), and nothing in it waits on the network. The online site has no unbuilt mode:
it is always the build (a few seconds; `serve.js --dist` is the precedent).

**The game knows it is online by `window.Online`**, which only that extra script defines. The seams in shared
code are four small `window.Online` checks (menu rows, the creator's name, the creator's first run, the title).
Changes to saves are found by the online script comparing the save keys with what the server last agreed, on a
2 s tick: no hook in `Shop.save` or any other writer, so no writer can be forgotten.

**Sign-in is a redirect through the backend, and the session is a bearer token**, not a cookie: the two hosts
are different sites (`devhou.se`, `devh.se`), where browsers drop third-party cookies. Login page ->
`GET <api>/auth/github/login` -> GitHub -> `GET <api>/auth/github/callback` -> back to the frontend with a
one-time code in the URL fragment -> `POST /v1/session` exchanges it for the token, kept in `localStorage`.
The code is bound to the browser that started the sign-in, PKCE-style: the gate keeps a random `verifier` in
`sessionStorage` and sends only its SHA-256 (`challenge`) to `/auth/github/login`; the exchange needs the
`verifier`. So a `#login=` link someone else sends cannot sign this browser into their account (which would
otherwise wipe this browser's unsent progress as "another account's cache").
The GitHub access token is used once to read `id`, `login`, `name`, `avatar_url` and dropped; no scope is asked.

**Saves are four parts** (`shop`, `painted`, `character`, `location`), each with a server revision. The server
stores a part as opaque JSON and accepts a write only against the revision the device last saw (compare and
swap); a stale write gets `409` with the current part. **Merging is in the browser**, three-way against the
last agreed copy: changes that compose are both kept (a ¥800 purchase on one device and a ¥300 sale on the
other are both applied; walked cells, stamps and counters add up); where they cannot compose, the side whose
change has the **earlier timestamp** wins, as the owner asked. Timestamps are the device's clock when it changed
the part, carried with the part. **Every write carries a write id (`wid`) and is idempotent**: a write whose
answer was lost (a dropped connection, a tab closed mid-request) is resent byte for byte with the same `wid`
and answered `200` with the revision it already got, never `409`. Without that, the retry would merge the
device's own committed change in a second time and double every purchase and sale in it.

**The backend is small**: sign-in, sessions, and compare-and-swap on parts. Postgres is the record: a write is
committed there before it is answered. Redis sits in front (sessions, the cached save, the short-lived OAuth
state and login codes) and is what the later multiplayer work will build on; losing Redis loses nothing, and
while Redis is down sessions and saves are served from Postgres (only a new sign-in waits for it).

**The place is one new key, `gamev2_location`, written by the game on both sites** and restored at boot when it
is still a real, walkable cell; otherwise the start is beside the cast as today. A Time Travel hop still lands
beside the cast of the day picked.

Not chosen: online code under `gamev2/src/` behind a flag (it would ship to `game.devhou.se`, and every
online-only edit would redeploy the offline site); a second entry in the root `firebase.json`
(`repo-layout.test.js` pins it to the one offline site, and editing it triggers the offline deploy); session
cookies (cross-site); merging on the server (it would need the game's rules; #543 fixed "the browser owns the
world"); pulling the save after the game is up (every system would need a live reload path; the gate makes the
pull a pre-boot step).

## Changes

### `gamev2/` (shared code: reaches both sites)

- **`src/utils/SavedPlace.js`** (new; add to the script list in `index.html` before `src/GameScene.js`, and to
  the load list in `tools/test_game.js`). Pure statics:
  - `KEY = 'gamev2_location'`; `read()` -> `{ room, x, y }` or null (needs `v === 1`, a string room, integer
    cells); `write(at)` stores `{ v: 1, room, x, y }`. Cells are district-local, like the painted cells.
  - `SKIP_KEY = 'gamev2_skip_place'` (sessionStorage, one-shot like `gamev2_skip_title`): `skipNext()` sets it,
    `skipped()` reads and removes it.
  - `resolve(saved, config, near)` -> `{ room, x, y }` or null: the room key followed through
    `config.roomRenames` (`AchievementManager.renamedKey`), null unless `config.rooms[room]` exists, then
    `near(room, x, y)` (the caller passes `GameScene.findWalkableNear`: floor, no collider, not a transporter,
    within 8 cells) gives the cell, or null.
- **`src/GameScene.js`**
  - `create()`: `const saved = SavedPlace.skipped() ? null : SavedPlace.resolve(SavedPlace.read(), this.config, near)`.
    `resolve` works in district cells (as `findWalkableNear` does), so its result goes through
    `roomManager.resolve(room, x, y)` like `bootStart` does today. With a saved place the player starts there and
    `this.bootStart = null` (a player put back where they chose to be is never resettled by
    `resettleNewPlayer`); without one, `bootStart = this.startPosition()` as now.
  - `update()`: beside the paint block, when the player's runtime room or cell differs from the last one
    written and `!roomManager.isTransitioning`, `SavedPlace.write(roomManager.localize(gridX, gridY))`. No
    special case for rides or seats: `resolve` re-checks the cell on the way back in.
- **`src/utils/NpcStates.js`** `setGameDate`: `SavedPlace.skipNext()` beside the skip-title flag.
- **`src/MenuManager.js`**: a static `MenuManager.forOnline(options)` returns the rows without `Character` and
  with `{ text: 'Sign Out', action: () => Online.signOut() }` before `Credits`; `create()` applies it when
  `window.Online && Online.user`. Eleven rows either way, so the panel does not change size.
- **`src/CharacterCreator.js`**
  - `static lockedName()`: `Online.user.login` when `window.Online && Online.user`, else null.
  - With a locked name: `show()` sets `data.name` to it; `castMatch()` returns null (no name Easter egg);
    `render()` draws the name as grey text (`#aaaaaa`) in a black box with the input's border where the input
    would be (330 x 40 at `px + 340, py + 68`; font `Math.min(20, Math.floor(330 / (name.length * 0.55)))` px,
    a GitHub login is at most 39 characters) and makes no DOM input; `confirm()` saves the locked name whole
    (no cut to 12).
  - `mustCreate()`: a locked name and no saved creation. While true, ESC and the ✕ call `confirm()` instead of
    `hide()` and the footer hint (through `Hints.text`) drops `ESC: cancel`: an online player always leaves the
    first-run creator as a custom character.
- **`src/TitleScreen.js`**: the title is `(window.Online && Online.title) || config.game.title`.
- `CharacterSelect.applySaved` needs no change: online, the gate keeps `gamev2_character` at `custom` or absent.

### `online/web/` (new; the online frontend's additions)

- **`Merge.js`** — `class OnlineMerge`, pure, no DOM: `canon(value)` (JSON text with sorted object keys: two
  blobs are the same save when their `canon` is equal, whatever order a writer used) and
  `merge(part, base, local, remote, localTs, remoteTs, live)` (rules under Data and interfaces).
- **`Online.js`** — `class Online`. Storage, `fetch` and the clock are reached through one replaceable
  `Online.env` so the unit tests run it with stubs; `Online.title` is `GAME_ONLINE.title` and `Online.user` is
  null until the gate has a session. Ends with
  `window.Online = Online; if (window.GAME_ONLINE) Online.boot();`.
  - **`boot()`, the gate**, with the HTML loader still on screen:
    0. **One tab at a time**: `navigator.locks.request('gamev2_online', { ifAvailable: true }, …)` held for the
       page's life. Not granted: the login page's status line reads "The game is already open in another tab.
       Close it, then reload." and nothing else runs (two games over one `localStorage` overwrite each other's
       saves, and a stale tab's write would read to the sync as undoing the other's progress). No
       `navigator.locks`: carry on.
    1. `#login=<code>` in the fragment: remove it (`history.replaceState`), `POST /v1/session { code, verifier }`
       with the `verifier` from `sessionStorage` (`gamev2_login_verifier`, removed after), store the session.
       No verifier, or a `400`: the login page with "Sign-in did not finish. Try again."
       `#login_error=<reason>`: remove it, show the login page with "Sign-in did not finish. Try again."
    2. No session (or one issued by another `api` than `GAME_ONLINE.api`): show the login page and stop.
    3. A session: add the two pack preload hints (`GAME_BUILD.data`, `.images`), set the loader status to
       `loading your save…`. When the cached record is this session's user and a part has a `pending` write
       (left by a tab closed mid-request), resend it first, byte for byte: `200 { rev }` makes its body the
       part's base at that `rev`; `409` means it never landed, so `pending` is dropped and the part stays dirty
       against its old base. Then `GET /v1/state` (8 s timeout). `401` (from either): forget the session, login
       page ("Your session ended. Sign in again."). Network error, timeout or 5xx: login page with "Can't reach
       the server." and its button reading `Try again` (it re-runs step 3).
    4. `200`: set `Online.user`, reconcile into `localStorage` (below), append
       `<script src="GAME_ONLINE.game">` to start the game, start the sync tick.
  - **The login page** is DOM built by this file (`#online-login`, `position: fixed; inset: 0`, above the
    loader), as in the mock-ups: the title in PressStart2P with the title screen's green drop shadow, then two
    full-width panel buttons (`#1a1a1a`, 2 px `#666`, max 440 px wide, at least 44 px tall): `Sign in with GitHub`
    (yellow, `<api>/auth/github/login?return_to=<location.origin>&challenge=<base64url SHA-256 of the verifier>`;
    the click makes a new 32-byte verifier, stores it, then navigates), a red status line, and
    `Don't have a GitHub account?` / `You can still play solo` (`https://game.devhou.se`). Fonts by `@font-face`
    from the site's own `fonts/`. Plain links: keyboard, mouse and touch all work; it must fit 390 x 844 and
    844 x 390.
  - **Reconcile at boot**, per part, from `gamev2_online`
    (`{ v: 1, user, parts: { <part>: { rev, ts, dirtyAt, pending } } }`, `pending` = `{ wid, base, ts, body }`
    while a write is unanswered) and `gamev2_online_base_<part>` (the `canon` text both sides last agreed). If
    `user` is not this session's user id, the cache is another account's: when any of its parts is dirty or
    pending, its four save keys, record and bases are first moved whole into `gamev2_online_stash_<old user id>`
    (one per account, replacing an older one); then the four save keys, `gamev2_character`,
    `gamev2_creator_seen`, `gamev2_intro_seen` and the bases are removed. When an account with a stash signs in,
    the stash is put back as its cache (and removed) before the steps below, so changes the first account had
    not sent are merged then instead of lost. A part is **dirty** when `canon(local) !== base`.

    | Server | Local | Result |
    |---|---|---|
    | has it | clean, or no data | server's data is written to the key; base and `rev` are the server's |
    | has it, same `rev` as last seen | dirty | local is kept; the tick pushes it |
    | has it, another `rev` | dirty | `merge(base, local, remote, dirtyAt or now, remote.ts)`, written to the key; base and `rev` are the server's; the tick pushes it if it differs |
    | has none | has data | dirty against `rev` 0: the tick creates it |

    The `character` part is the creation without its `name`. Writing it sets `gamev2_custom_character` (with
    `name: user.login`, refreshed every boot so a GitHub rename follows), `gamev2_character = 'custom'` and
    `gamev2_creator_seen = '1'`. With no creation on either side those three keys are removed, so
    `CharacterCreator.shouldAutoShow()` opens the first-run creator.
  - **The sync tick** (every 2 s; also on `visibilitychange` to hidden and `pagehide`). For each part: read the
    key (skip the `canon` when the raw text has not changed since the last tick); a changed part gets
    `dirtyAt = now`; a dirty part with no request in flight and at least its gap since its last push (`shop`,
    `character` 2 s; `location` 10 s; `painted` 30 s) is sent:
    `PUT /v1/state/<part> { wid, base: rev, ts: dirtyAt, data }`, `wid` 16 random bytes, base64url. Before it is
    sent the write is recorded as the part's `pending` in `gamev2_online`; any answer clears it.
    - `200 { rev }`: base becomes what was sent.
    - `409 { rev, ts, data }`: merged with `live = true`. The merge reads the key **again** at that moment (not
      the body that was sent: the game may have saved since) and the read, merge, write, base update and the
      live apply below run in one synchronous step, so no game write falls between them. The live apply:
      `shop` -> `scene.shop.load(); scene.updateHUD()`; `painted` -> `achievementManager.painted =
      achievementManager.load()` (its pending write is flushed with `write(painted)` before the merge reads the
      key); `character` waits for the next load; `location` is never applied live. While the player is in the
      middle of something that holds shop state (`Online.busy(scene)`: the shop or items screen, fishing, the
      drinking game or the career screen is open) a `shop` answer is kept in memory and merged and applied on
      the first tick after it closes, reading the key then.
    - `401`: stop the tick, toast `signed out: sign in again to keep saving` (the next load shows the login page;
      unsent changes stay in the cache and merge at the next sign-in by the same account).
    - Network error, timeout or 5xx: the same write (same `wid`, same body) is resent, with the gap doubling to
      60 s, until it is answered; only then is a newer change of that part sent. One toast when it starts
      (`can't reach the server: progress is kept on this device until it is back`) and one when it ends
      (`back online: progress saved`). Toasts go through `scene.shop.toast`.
    - On hide / `pagehide` the gaps are ignored and requests use `keepalive: true`, smallest part first, while
      their bodies add up to under 60 KB (the browser's budget is 64 KB for all keepalive requests together);
      the rest stay dirty, and an unanswered one stays `pending`, for the next load. The server sends
      `Access-Control-Max-Age: 7200`, so the preflight these `PUT`s need has normally been made by an earlier
      tick.
  - `signOut()`: push what is dirty (3 s at most), `DELETE /v1/session`, remove `gamev2_session`, reload. The
    cache stays; the gate clears it if another account signs in.
  - `idle()`: true when nothing is dirty, pending or in flight (for the browser test).
  - `busy(scene)`: true while `scene.shop.isVisible()`, `fishing.isActive()`, `drinkingGame.isActive()` or
    `career.isActive()` (the overlays `InputHandler` lists that hold shop state); read with guards, as
    `InputHandler` does, so a missing system is not busy.
- **`build.js`** — `node online/web/build.js --api <origin> [--out <dir>] [--commit <sha>]`; `build({ out, api, commit, copy })`
  for tests. `api` must be an http(s) origin with no path. Default `out` is `online/dist` (ignored by the root
  `.gitignore`'s `dist/`). It runs `require('../../gamev2/tools/build_dist').build(...)`, writes
  `pack/online.<hash>.js` (`Merge.js` then `Online.js`, joined as the bundle is), and rewrites `index.html`,
  failing unless each of these is found exactly once:
  - `<script src="pack/game.<hash>.js"></script>` becomes
    `<script>window.GAME_ONLINE = {"api":…,"game":"pack/game.<hash>.js","title":"mmo.devhou.se","solo":"https://game.devhou.se"};</script>`
    and `<script src="pack/online.<hash>.js"></script>`;
  - the two `<link rel="preload" …>` lines are removed (a visitor who never signs in does not download the packs);
  - `<title>` becomes `devhou.se online` and `#loader-title` the title.
- **`e2e.js`** — the browser check (Tests).

### `online/server/` (new; Go module `github.com/devhou-se/game/online/server`, binary `devhouse-online`)

Standard library HTTP (`net/http` method patterns, `log/slog`), `github.com/jackc/pgx/v5` (pool),
`github.com/redis/go-redis/v9`; tests add `github.com/alicebob/miniredis/v2`. The Go release current at
implementation (`go.dev/VERSION?m=text` said 1.27.4), pinned in `go.mod` and the Dockerfile.

- `cmd/devhouse-online/main.go`: config from the environment, the stores, the server with timeouts and a
  graceful stop on SIGTERM; `devhouse-online healthcheck` GETs its own `/healthz` and exits 0 or 1 (the image
  has no shell or curl).
- `internal/online/` (one package is enough):
  - `config.go`: the environment (table below), validated at start. `GITHUB_MOCK` and `DEV_MEMORY` are refused
    unless `PUBLIC_URL`'s host is `localhost`, `127.0.0.1` or `::1`.
  - `server.go`: routes; CORS for the origins in `FRONTEND_ORIGINS` only (`Vary: Origin`, `Access-Control-Max-Age: 7200`, headers
    `Authorization, Content-Type`, no credentials); 1 MB body limit; bearer auth; one log line per request
    (method, path without query, status, ms, user id) and never a token, code or body.
  - `auth.go`, `github.go`: the OAuth flow and the GitHub client (base URLs from config; 10 s timeout; a
    `User-Agent`; the token endpoint answers errors with `200`, read the body's `error`).
  - `state.go`: `GET /v1/state`, `PUT /v1/state/{part}`.
  - `store.go` (`Store` interface), `store_pg.go` (pgx; embedded numbered SQL migrations applied at start under
    an advisory lock, recorded in `schema_migrations`), `store_mem.go` (tests and `DEV_MEMORY`).
  - `cache.go` (`Cache` interface), `cache_redis.go`, `cache_mem.go`.
  - `repo.go`: what the handlers call: the cache backed by the store (below).
  - `mockgithub.go`: the mock GitHub, an `http.Handler` used by the Go tests and mounted at `/mock-github` by
    `GITHUB_MOCK=1` (the server's GitHub base URLs, by default `https://github.com` and
    `https://api.github.com`, then point at `<PUBLIC_URL>/mock-github`). `GET /login/oauth/authorize` shows a
    one-field form (`login`, default `octocat`, `^[A-Za-z0-9-]{1,39}$`) whose submit, or a `mock_login=`
    parameter, redirects to `redirect_uri` with a code and the `state`; `mock_deny=1` redirects with
    `error=access_denied`. `POST /login/oauth/access_token` and `GET /user` answer in GitHub's shapes; the user
    id is derived from the login.
- `Dockerfile`: `FROM --platform=$BUILDPLATFORM golang:<pin>` building with
  `CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath`, then
  `gcr.io/distroless/static-debian12:nonroot` with the binary, `EXPOSE 8080`.

### `online/` (other)

- **`compose.yaml`**: `online` (the registry image, `8080:8080`, the environment below from `${…:?}` variables,
  `depends_on` both others healthy, healthcheck `["/devhouse-online", "healthcheck"]`), `postgres`
  (`postgres:17-alpine`, a named volume, `pg_isready`), `redis` (`redis:7-alpine`, `redis-cli ping`). TLS is
  the owner's proxy in front of 8080. **`.env.example`** names the variables.
- **`firebase.json`**: `{ "hosting": { "site": "devhouse-mmo", "public": "dist", "ignore": […], "headers": […] } }`
  with the same `ignore` and `headers` as the root file.
- **`README.md`**: for the owner: the OAuth app's fields, the environment, compose up and update
  (`docker compose pull && up -d`), backing up Postgres (`pg_dump`), what Redis holds (nothing that is not
  also in Postgres or short-lived); for developers: run it locally with the mock, build the site, run the tests.

### Workflows and the Workshop image

- **`.github/workflows/deploy-online.yml`** ("Deploy Online"; new): on pushes to `master` touching `online/**`,
  `gamev2/**` or the workflow, and by hand. `env`: `ONLINE_API: https://mmo.devh.se`,
  `ONLINE_SITE: https://devhouse-mmo.web.app`. `concurrency: { group: deploy-online, cancel-in-progress: false }`,
  so two quick pushes deploy in order instead of racing. Two independent jobs:
  - `backend`: `postgres:17` and `redis:7` service containers; `actions/setup-go` (`go-version-file`);
    `go vet ./...`, `go test ./...` with `TEST_DATABASE_URL` and `TEST_REDIS_URL`; then
    `docker/setup-buildx-action` and `docker/build-push-action` (`context: online/server`,
    `platforms: linux/amd64,linux/arm64`, `push: true`, tags `registry.baileys.dev/devhouse-online:latest`
    and `:${{ github.sha }}`). No `docker login`: the registry takes anonymous pushes.
  - `frontend`: Node 24; `node online/web/build.js --api "$ONLINE_API" --commit "$GITHUB_SHA"`; then the
    regular workflow's deploy, verify, retry, verify steps with `entryPoint: online`, `target: devhouse-mmo`,
    the same `FIREBASE_SERVICE_ACCOUNT_DEVHOUSE_80936` secret, comparing `$ONLINE_SITE/index.html` with
    `online/dist/index.html` and checking a pack is `immutable`.
- **`.github/workflows/checks.yml`**: `online/**` in both path lists; a second job `online-server` running the
  `backend` job's `go vet` and `go test` with the same service containers (no image).
- **`.github/workflows/firebase-hosting-gamev2.yml`**: not changed.
- **`.workshop/Dockerfile`**: add the pinned Go toolchain (the tarball for the build's architecture, on `PATH`)
  and the `postgresql` and `redis-server` packages, check `go version` in the final `RUN`, and say in the label
  how to test the server. It takes effect once this is on `master`; this ticket's own run installs Go itself.

### Docs

`gamev2/docs/online.md` is rewritten for what is built (sites, sign-in, parts and merge, the gate, the server,
running it locally) and keeps the #543 presence plan marked as still a plan; `trips-and-dates.md` and
`title-intro-dialogue.md` (where a player starts: the saved place first); `cast-and-characters.md` (online:
custom only, the name is the login); `architecture.md` (`SavedPlace.js`; the online build); `gamev2/CLAUDE.md`
(index line, `gamev2_location`); root `CLAUDE.md` (`online/` under "Where things are", the Go tests, the new
workflow under CI/CD); `tools/browser/README.md` (the new regression check).

## Data and interfaces

**For the owner.** GitHub OAuth app: homepage `https://mmo.devhou.se`, authorization callback URL
**`https://mmo.devh.se/auth/github/callback`** (`<PUBLIC_URL>/auth/github/callback`). Container environment:

| Variable | Example | Meaning |
|---|---|---|
| `PUBLIC_URL` | `https://mmo.devh.se` | The backend's own public origin; builds the callback URL |
| `FRONTEND_ORIGINS` | `https://mmo.devhou.se,https://devhouse-mmo.web.app` | Origins allowed by CORS and as sign-in return targets; the first is the default |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | from the OAuth app | Required unless `GITHUB_MOCK=1` |
| `DATABASE_URL` | `postgres://devhouse:…@postgres:5432/devhouse?sslmode=disable` | Postgres |
| `REDIS_URL` | `redis://redis:6379/0` | Redis |
| `LISTEN_ADDR` | `:8080` (default) | Where it listens |
| `SESSION_TTL` | `720h` (default) | How long a sign-in lasts |
| `GITHUB_MOCK`, `DEV_MEMORY` | unset | Local only: the mock GitHub at `/mock-github`; in-memory store and cache instead of Postgres and Redis |

**HTTP API** (JSON; `Authorization: Bearer <token>` where marked):

| Method and path | Auth | Behaviour |
|---|---|---|
| `GET /healthz` | | `200 {"ok":true,"redis":true}`; `503` when Postgres does not answer (`redis: false` when only Redis does not) |
| `GET /auth/github/login?return_to=<origin>&challenge=<c>` | | `return_to` must be one of `FRONTEND_ORIGINS` (default the first) and `challenge` 43 base64url characters, else `400`. Random `state` kept in Redis for 10 min with the origin and the challenge and set as cookie `devhouse_oauth_state` (HttpOnly, SameSite=Lax, Path=/auth, Secure on https); `302` to GitHub's authorize URL with `client_id`, `redirect_uri`, `state` |
| `GET /auth/github/callback?code&state` | | `state` must equal the cookie and exist in Redis (taken once). Exchange the code, read `/user`, upsert the user, make a login code (Redis, 60 s, single use, holding the user id and the challenge); `302` to `<origin>/#login=<code>`. Any failure or a denial: `302` to `<origin>/#login_error=<denied or failed>` |
| `POST /v1/session` `{ code, verifier }` | | `200 { token, user }`; `400` for an unknown or used code, or when base64url(SHA-256(`verifier`)) is not the code's challenge (the code is used up either way). The token is 32 random bytes, base64url; only its SHA-256 is stored |
| `DELETE /v1/session` | yes | `204`; the session is gone from Postgres and Redis |
| `GET /v1/state` | yes | `200 { user: { id, login, name, avatar_url }, parts: { <part>: { rev, ts, data } } }` |
| `PUT /v1/state/{part}` `{ wid, base, ts, data }` | yes | Part names match `^[a-z]{1,16}$`, at most 8 per user, `wid` 1 to 64 base64url characters, `data` valid JSON up to 512 KB (`400` / `413`). A `wid` this user already wrote to this part answers `200 { rev }` with the `rev` that write got, whatever is stored now (a resent write). Otherwise `base` 0 creates; `200 { rev }` when `base` is the stored `rev` (the new `rev` is `base + 1`); else `409 { rev, ts, data }` with the stored part |

A missing, unknown or expired token is `401`. The server never reads inside `data` and never interprets `ts`.

**Postgres** (migration `001`):

```sql
CREATE TABLE users (
  id            BIGINT PRIMARY KEY,           -- GitHub's numeric user id (a rename keeps it)
  login         TEXT NOT NULL,                -- refreshed at every sign-in
  name          TEXT NOT NULL DEFAULT '',
  avatar_url    TEXT NOT NULL DEFAULT '',
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_login_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE sessions (
  token_hash BYTEA PRIMARY KEY,
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  expires_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE saves (
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  part       TEXT   NOT NULL,
  rev        BIGINT NOT NULL,
  ts         BIGINT NOT NULL,                 -- the device's clock (ms) when it changed the part
  data       JSONB  NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, part)
);
```

```sql
CREATE TABLE save_writes (                    -- makes a resent write idempotent
  user_id    BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  part       TEXT   NOT NULL,
  wid        TEXT   NOT NULL,
  rev        BIGINT NOT NULL,                 -- the rev this write produced
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, part, wid)
);
```

A write is one transaction: look up `(user, part, wid)` in `save_writes` (found: answer its `rev`); else
`INSERT … ON CONFLICT DO NOTHING` for `base` 0, or
`UPDATE … SET rev = rev + 1 … WHERE user_id = $1 AND part = $2 AND rev = $base`; no row changed is the `409`;
a row changed also inserts the `save_writes` row. `save_writes` rows older than 30 days are deleted with the
expired sessions.
Expired sessions (and old `save_writes`) are deleted at start and hourly.

**Redis, in front of Postgres** (`repo.go`):

| Key | Holds | Rule |
|---|---|---|
| `session:<hex hash>` | `{ uid, login, name, avatar_url, exp }`, TTL to `exp` | Read first; on a miss read Postgres and refill; deleted on sign-out |
| `save:<uid>` (hash) | `<part>` -> `{ rev, ts, data }`, `<part>:rev`, `_loaded`; TTL 24 h | `GET /v1/state` serves it when `_loaded` is set, else reads Postgres and fills it. After a committed write the part is set too. Both go through one Lua script that sets a part only when its `rev` is greater than the cached one, so the cache never goes backwards whatever order they arrive in. A `409` is always answered from Postgres |
| `oauth:state:<state>`, `oauth:code:<code>` | return origin and challenge; user id and challenge | 10 min; 60 s; read with `GETDEL` |

An error from Redis on a session or save is logged and the request goes to Postgres instead (a write still
commits; its cache update is skipped and the `save:<uid>` hash deleted when Redis answers again, or left to its
24 h TTL). Only the OAuth steps need Redis; `/healthz` reports it but answers `503` only when Postgres does not.

**Browser storage** (all on the site's own origin; `game.devhou.se` and `mmo.devhou.se` do not share any):

| Key | Site | Holds |
|---|---|---|
| `gamev2_location` | both | `{ v: 1, room, x, y }`, district-local |
| `gamev2_skip_place` (session) | both | One-shot: the next load starts beside the cast |
| `gamev2_session` | online | `{ v: 1, api, token, user }`; used only when `api` is `GAME_ONLINE.api` |
| `gamev2_login_verifier` (session) | online | The sign-in's PKCE verifier, from the button's click to the code exchange |
| `gamev2_online_stash_<user id>` | online | Another account's cache that still had unsent changes, put back at its next sign-in |
| `gamev2_online`, `gamev2_online_base_<part>` | online | Sync record (revisions, timestamps, pending writes) and last agreed copies (above) |

Parts and keys: `shop` = `gamev2_shop`; `painted` = `gamev2_painted_tiles`; `character` =
`gamev2_custom_character` without `name`; `location` = `gamev2_location`.

**Merge rules** (`OnlineMerge.merge`). `first` is local when `localTs < remoteTs`, else remote. A **register**
takes the side that changed from `base`; when both changed to different values it takes `first`'s.

| Part | Field | Rule |
|---|---|---|
| `shop` | `money`, `items` (one group) | `base + (local − base) + (remote − base)`, per item id. If the wallet or any count would go below 0, the changes do not compose: the whole group is `first`'s |
| `shop` | `used`, `caught`; `career.jobs.<id>.{merged, shifts, earned}` | The same sum of changes (they only grow) |
| `shop` | `stamps`, `hints` | Union of ids |
| `shop` | `energy`, `riding`, `omikuji`, `guestbook`, `career.job`, `effects.<slot>`, `v`, any other field | Register |
| `painted` | each room | Union of cells |
| `character` | the whole creation | Register |
| `location` | the whole value | Register at boot; `live`: local (the device being played is where the player is) |

With no `base` (both sides made the part independently): unions stay unions, summed fields take the greater
value, the wallet group and every register are `first`'s. A `career` without `jobs` (the old single record) is
a register.

## Tests

**Unit tests** (`gamev2/tools/tests/`, run by `node tools/test_game.js online place`, then the full suite once):

- `saved-place.test.js`: `SavedPlace.resolve` on the shipped config: a walkable cell comes back as it is; a
  cell under a collider or on a transporter moves to the nearest walkable one; a renamed room follows
  `roomRenames`; a room that is gone, a junk blob and `v: 2` give null; a district-local cell of a stitched
  district resolves. `read` / `write` round-trip and `skipped()` is one-shot (stub storages).
- `online.test.js` (loads `online/web/*.js` into a `vm` itself):
  - `canon` ignores key order; `merge` for every row of the table, including: ¥800 spent on one side and
    ¥300 earned on the other from ¥5,000 is ¥4,500 with both items; two purchases that overdraw give `first`'s
    wallet and bag; painted cells union in either order; a second merge against the same server copy changes
    nothing (`merge(r, m, r) = m`); a merged shop blob loads through `Shop.load` (`shopWith`) with the same
    values; the register goes to the earlier timestamp, and to the changed side when only one changed; `live`
    location is local.
  - Reconcile: each row of the boot table; another account's cache is wiped; the character part carries no
    name and is written with the login; a login change rewrites the saved name.
  - The tick with a stub `fetch`: a changed key is pushed with `wid`, `base` and `ts`; `200` clears dirty and
    `pending`; `409` merges and pushes again; a `409` merge uses the key as it is when the answer arrives (a
    purchase made while the request was in flight is kept, once); a `shop` `409` while `busy` is held and
    applied after; a network error backs off and resends the same `wid` and body even though the key changed
    meanwhile, then sends the newer change; a write answered `200` after a lost answer does not double a
    purchase (the money is spent once); `401` stops; the `pagehide` flush keeps under 60 KB, smallest first.
  - The gate: a `pending` write left in the record is resent before `GET /v1/state`; a `#login=` code with no
    verifier in `sessionStorage` shows the error and makes no request; a second tab that cannot take the lock
    shows the "already open" line and loads nothing; another account's dirty cache is stashed and comes back
    (and merges) when that account signs in again.
  - `MenuManager.forOnline` (no `Character`, `Sign Out` before `Credits`, same length);
    `CharacterCreator.lockedName` with and without `window.Online`.
  - The builds: `online/web/build.js` (`copy: false`, a temp folder) gives a page with `GAME_ONLINE`, the
    online pack, no direct bundle tag and no preload hint, and `pack/` holds exactly the offline build's files
    plus the online pack; the offline build's page has no `GAME_ONLINE` and no online pack, and its bundle
    defines no `class Online` and names no backend host (`devh.se`); `online/firebase.json` has the root
    file's `headers`; `firebase-hosting-gamev2.yml` names neither
    `online/` nor `devhouse-mmo`; `deploy-online.yml` names the image tag and `devhouse-mmo`.

**Go** (`cd online/server && go vet ./... && go test ./...`). Install Go for this run under `/tmp`
(`https://go.dev/dl/go<version>.linux-arm64.tar.gz`). Handler tests use the memory store, miniredis and the
mock GitHub: the whole sign-in (state cookie mismatch, reused state, reused login code, denial, a `return_to`
outside the list, a missing or malformed challenge, a code exchanged with the wrong verifier and then with the
right one); sessions (missing, expired, signed out; a Redis miss refilled from the store; Redis stopped: state
still read and written from the store); state (create, update, stale `base` gives `409` with the stored part, a
resent `wid` answers `200` with its first `rev` both when nothing was written since and after another device's
write, bad part name, oversize, ninth part, bad JSON, bad `wid`);
CORS (allowed, refused, preflight); the mock and memory flags refused on a public `PUBLIC_URL`; the cache
never going backwards when a fill and a write arrive out of order. Store and cache tests run against
`TEST_DATABASE_URL` / `TEST_REDIS_URL` when set and skip otherwise; CI sets both. To run them in this
container once: Postgres from Maven Central's `io.zonky.test.postgres:embedded-postgres-binaries-linux-arm64v8`
(a jar holding a `.txz`: `python3 -m zipfile -e`, `tar xJf`, `initdb`, `pg_ctl start` on a free port) and Redis
built from `https://download.redis.io/redis-stable.tar.gz` (`make`). Say in the summary if either could not be
had and the SQL was therefore not run. Also check `CGO_ENABLED=0 go build` for `GOARCH=amd64` and `arm64`.
Docker is not available: the Dockerfile, compose file and workflow are first exercised by CI and the owner.

**Browser, online** (`node online/web/e2e.js`; needs the Go binary): builds the site into a temp folder with
`--api http://127.0.0.1:<p1>`, serves it on `<p2>` (another origin, so CORS is real), starts the server with
`DEV_MEMORY=1 GITHUB_MOCK=1`, uses the shared Chrome of `gamev2/tools/browser/serve.js`, and stops everything
it started by pid. Checks, with screenshots to `/work/media/` on desktop (1280 x 960) and a phone (390 x 844,
844 x 390):
1. A fresh visit shows the login page, both buttons, the solo link's `href`; no pack was requested.
2. Sign in through the mock's form as `octocat` (the PKCE verifier round trip is real here): the game boots, the first-run creator shows the name
   `octocat` with no input; ESC confirms; the name label reads `octocat`; the menu has `Sign Out` and no
   `Character`.
3. Buy something at a konbini with real keys (put beside its counter with `switchRoomInstant`, as
   `regress.js` does) and walk a few cells; once `Online.idle()`, a second context (the phone) signs in as
   `octocat` and has the same wallet, bag, look and cell.
4. With both open: spend on one, earn on the other (through each page's `shop`); both end on the composed
   wallet after their next push and a reload.
5. Requests to the API aborted (`page.route`): the toast, play continues; released: `Online.idle()` again.
6. Sign out, sign in as `hubot`: a new save (¥5,000, the creator). Then `octocat` again: their save is back.
7. No console or page error in any context.

**Browser, offline** (`node tools/browser/regress.js` from `gamev2/`, with `REGRESS_TIME_SCALE` as the README
says): add `saved-place` (walk two cells, reload: the same cell; a Time Travel hop: beside the cast). Checks
that reload a page and assumed the cast start must be updated strictly, not loosened. Also the other four
no-browser checks, and `node tools/browser/smoke.js` on `serve.js start --dist` after `node tools/build_dist.js`
to show the offline build still boots.

## Risks and open questions

- **`mmo.devh.se`** is taken as written (a different domain from `devhou.se`). Nothing depends on it but
  `ONLINE_API` in the workflow and the owner's `PUBLIC_URL`; the bearer-token design works for any two origins.
- **The saved place changes the offline game** (#166 started everyone beside the cast on every load). As
  designed: a returning player is where they left, on any later day; only a first visit and a Time Travel hop
  start beside the cast. If the owner wants the cast start back on each new game day, `SavedPlace` gains the
  game date and `resolve` one comparison.
- **Not run before merge**: the image build, the anonymous push to `registry.baileys.dev`, the Firebase deploy
  to `devhouse-mmo` with the existing service account, and real GitHub. The first "Deploy Online" run and the
  owner's first sign-in are the test; `FRONTEND_ORIGINS` must list `devhouse-mmo.web.app` until the domain is live.
- **The frontend deploys itself, the backend is pulled by hand.** A frontend that needs a newer API can go
  live first. This drop has one API version; later changes must stay additive or check `/healthz`.
- **"The earlier timestamp wins" is applied as asked**, and has one surprising case: a device still holding an
  unsent older change (its last push failed as the tab closed, and it was not opened again before the other
  device played) wins over newer play elsewhere for whatever
  cannot be merged, the place included. Timestamps are device clocks, so a device with a wrong clock wins or
  loses conflicts it should not. Only the same account's devices are affected.
- **The offline bundle carries the inert online seams**: `SavedPlace` (wanted offline), and the four
  `window.Online` checks with the `Sign Out` row's text. None of them can run without the online script, the
  offline bundle names no backend and defines no `Online` (tested), so no online feature is reachable on
  `game.devhou.se`. Keeping even those out would mean the online script patching game classes from outside,
  which breaks silently when they change.
- **A second open device does not see the first's changes** until it pushes something itself or reloads; there
  is no polling. Presence (later) brings a live channel.
- **Progress on `game.devhou.se` cannot follow a player online**: another origin, another `localStorage`. An
  import would be its own ticket.
- **The save is the player's own** (as #543 fixed): `?debug` or an edited request can set any wallet. Nothing
  shared depends on it yet. There is no rate limit; the body, part-count and size limits bound what an account
  can store (4 MB).
- **`painted` is sent whole** (up to about 300 KB for a well-travelled save, at most every 30 s while new cells
  are walked). If that proves slow on a phone, split it by room in a later change.
- **Safari may clear a site's storage after 7 days without a visit**: the player signs in again (one click)
  and the save comes back from the server.

## Review

Design review (adversarial), read against the code at `13e9f7a0`: `gamev2/tools/build_dist.js`,
`gamev2/index.html`, `src/game.js`, `GameScene.create` / `startPosition` / `findWalkableNear` / `update`,
`RoomManager.localize`, `Shop.load` / `save`, `AchievementManager` (its 800 ms write throttle),
`CharacterCreator`, `Intro.isNewPlayer`, `MenuManager`, `InputHandler`'s overlay list, `NpcStates.setGameDate`,
`repo-layout.test.js` and the regular workflow. What the design says about them holds: the bundle tag and the
two preload hints are what `build()` writes, the game bundle starts Phaser as soon as it runs (so appending it
after the gate is fine), the menu has eleven rows, every save key is the four named plus the flags the gate
handles, and `build()` accepts `online/dist` as its output. The criticisms:

1. **A resent write double-counts.** *Problem:* a `PUT` that commits but whose answer is lost (a dropped
   connection; the `keepalive` push of a closing tab, whose answer nobody reads) is retried against the old
   `base`, gets `409` with the device's own write as "remote", and the sum merge adds the same purchase or sale
   a second time; the same happens when another device has merged that write and written on top. Money and
   items are wrong for good. *Fix:* every write has a `wid`; the server records `(user, part, wid) -> rev` in
   `save_writes` in the write's transaction and answers a known `wid` with `200` and its `rev`; the client
   resends an unanswered write byte for byte before anything newer, and keeps it as `pending` in the record so
   the next load resends it before `GET /v1/state`. **Adopted.**
2. **A `409` merge could drop or double changes made during the request.** *Problem:* the design did not say
   whether the merge's "local" is the body sent or the key now; the game may have saved in between. *Fix:* read
   the key when the answer arrives and do read, merge, write and live apply in one synchronous step.
   **Adopted.**
3. **Reloading the shop live mid-activity.** *Problem:* `shop.load()` replaces money, items, effects and
   `riding` under an open shop screen, a fishing round, the drinking game's stake or the career screen, which
   then save from what they showed. *Fix:* `Online.busy(scene)` holds a `shop` answer until those close, then
   merges against the key as it is then. **Adopted.**
4. **A `#login=` link from someone else signs this browser into their account** (login CSRF), and the gate then
   wipes this browser's cache as "another account's", losing what had not been sent. *Fix:* PKCE-style
   verifier in `sessionStorage`, its hash bound to the state and the login code. **Adopted.**
5. **Switching accounts loses unsent changes.** *Problem:* sign-out tries for 3 s; a failed push, an expired
   session or a fixated sign-in leaves dirty parts that the gate deleted. *Fix:* move a dirty cache into
   `gamev2_online_stash_<uid>` and restore it at that account's next sign-in. **Adopted.**
6. **Two tabs.** *Problem:* two games share one `localStorage`; each saves from its own memory, so the stale
   tab's next save reads to the sync as undoing the other tab's (or a merged remote) progress, and both tabs
   tick over one record. *Fix:* the gate takes a Web Lock for the page's life; a second tab says the game is
   already open. **Adopted.** (Offline keeps today's behaviour; out of scope.)
7. **`keepalive` limits.** *Problem:* Chrome's 64 KB budget is for all keepalive requests together, not each;
   a cross-origin `PUT` with `Authorization` needs a preflight. *Fix:* a 60 KB total, smallest part first,
   `Access-Control-Max-Age: 7200`, and the `pending` resend (1) for whatever does not land. **Adopted.**
8. **The saved place is in district cells**; the design put the player "there" without saying it goes through
   `roomManager.resolve`, as `bootStart` does. In a stitched city the raw cell would be wrong. *Fix:* said
   explicitly. **Adopted.**
9. **Redis down took the whole backend down** (`/healthz` 503, every session read through Redis). *Fix:* cache
   errors fall through to Postgres; only the OAuth steps need Redis; `/healthz` fails only for Postgres.
   **Adopted.**
10. **Two quick pushes race two deploys** of the online site. *Fix:* a `concurrency` group on the new workflow.
    **Adopted.**
11. **Online seams ship in the offline bundle** (the ticket says online features must not deploy through the
    regular pipeline). *Alternative:* the online script patches `MenuManager`, `CharacterCreator` and
    `TitleScreen` from `online/web/`. **Not adopted:** the seams are inert without `window.Online` (tested: no
    `Online` class, no backend host in the offline bundle), while patching from outside breaks silently when
    those classes change. Said under Risks.
12. **Drop the Redis save cache** (Postgres serves four rows per boot easily; the Lua ordering is the riskiest
    server code). **Not adopted:** the owner asked for Redis in front of Postgres, and the rev-guarded script
    is tested; with (9) a cache fault can no longer fail a request.
13. **Build the backend image only when `online/server/**` changes.** **Not adopted:** the owner asked for one
    workflow that does both, and a rebuild of an unchanged server is cheap and harmless.
14. **"Earlier timestamp wins" for the place.** The owner's rule, applied as asked; (1) makes the surprising
    case rarer (an unanswered last push is resent at the next load). Still listed under Risks for the owner,
    with the open question on the cast start each new day; neither blocks the build.

