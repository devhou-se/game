# Online: mmo.devhou.se (#559), and the plan for playing together (#543)

The online site, **mmo.devhou.se**, is the same game behind a GitHub sign-in, with the save kept on a server so
a phone opens where the laptop left off. It was built in #559 (first drop: sign-in, one custom character named
by the GitHub login, the save synced; no multiplayer). Part 1 is what is built. Part 2 is the #543 plan: its
accounts, server and deployment were replaced by part 1, and its presence sections (seeing other players) are
still a plan. [Game guide](../CLAUDE.md)

## Part 1: what is built (#559)

### Two sites, one game

| | Offline | Online |
|---|---|---|
| Address | game.devhou.se (Firebase site `devhouse-game-canvas`) | mmo.devhou.se (Firebase site `devhouse-mmo`; `devhouse-mmo.web.app` until the domain's certificate is ready) |
| Built by | `gamev2/tools/build_dist.js` | `online/web/build.js`: the same build, plus the gate |
| Deployed by | `firebase-hosting-gamev2.yml` (root `firebase.json`) | `deploy-online.yml` (`online/firebase.json`), which also pushes the backend image |
| Save | `localStorage` only | `localStorage`, synced to the backend at mmo.devh.se |

Everything online-only is in the top-level `online/` (`web/` the gate, `server/` the Go backend), outside
`gamev2/`: the regular deploy publishes a copy of `gamev2/`, so it cannot publish any of it (unit-tested: the
offline bundle defines no `Online` and names no backend). The game itself has four small seams that do
nothing without `window.Online`, which only the online build defines:

- `MenuManager.forOnline`: no **Character** row (online is the custom character only) and **Sign Out**
  before Credits; eleven rows either way.
- `CharacterCreator.lockedName()`: the GitHub login is the name, drawn in grey where the name box would be,
  with no name Easter egg; `mustCreate()`: an online player with no creation cannot leave the first-run
  creator but by playing the look shown (ESC and ✕ confirm, and the footer drops `ESC: cancel`).
- `TitleScreen`: the title is `Online.title` (`mmo.devhou.se`).

### The saved place (both sites)

`src/utils/SavedPlace.js`: `gamev2_location` = `{ v: 1, room, x, y }` in district cells, written by
`GameScene.update` whenever the player's cell changes (not mid room transition), once they have stepped off
where the game put them (a player who never moves starts beside the cast again). At boot `GameScene.create`
starts the player there when `SavedPlace.resolve` still finds it: the room through `roomRenames`, still in the
config, and a walkable cell within 8 (`findWalkableNear`), then `roomManager.resolve` as any district cell.
Otherwise, and after a Time Travel hop (`setGameDate` sets the one-shot `gamev2_skip_place`), the start is
beside the cast (`trips-and-dates.md`). A player put back at their place is never resettled (`bootStart` is null).

### The gate (`online/web/Online.js`)

The built page sets `window.GAME_ONLINE` (`api`, `game`, `title`, `solo`) and loads the online pack
(`Merge.js` + `Online.js`) instead of the game's bundle; the packs' preload hints are gone until there is a
session. The game reads `window.GAME_ONLINE` too: debug mode (`DebugManager.allowed`) never turns on there, by
`?debug` or by triple backtick, so every player online plays by the same rules (#563). `Online.boot()`, with the
loader on screen:

1. **One tab at a time**: a Web Lock (`gamev2_online`) held for the page's life. A second tab shows "The game is
   already open in another tab. Close it, then reload." and stops.
2. `#login=<code>`: taken out of the address and exchanged (`POST /v1/session { code, verifier }`) with the
   verifier this browser kept in `sessionStorage` (`gamev2_login_verifier`) when the player clicked Sign in;
   no verifier, or a refusal: "Sign-in did not finish. Try again." So a sign-in link from someone else
   cannot sign this browser into their account. `#login_error=`: the same line.
3. No session (`gamev2_session`, for this `api`): the login page. Otherwise resend any write a closed tab left
   unanswered, `GET /v1/state` (8 s), reconcile, then append the game's bundle and start the sync tick.
   `401`: "Your session ended. Sign in again."; no answer: "Can't reach the server." with **Try again**.

The login page is DOM (`#online-login`): the title as on the title screen, **Sign in with GitHub** (a new
32-byte verifier, its SHA-256 as `challenge`, then `<api>/auth/github/login?return_to=<origin>&challenge=…`),
a red status line, and **Don't have a GitHub account? You can still play solo** linking to game.devhou.se.

### Saves: four parts, merged in the browser

| Part | Key | Gap between pushes |
|---|---|---|
| `shop` | `gamev2_shop` | 2 s |
| `painted` | `gamev2_painted_tiles` | 30 s |
| `character` | `gamev2_custom_character` without `name` | 2 s |
| `location` | `gamev2_location` | 10 s |

The server keeps each part as opaque JSON with a revision. `gamev2_online` records, per part, the revision
last agreed (`rev`, `ts`), when it changed here (`dirtyAt`) and an unanswered write (`pending`);
`gamev2_online_base_<part>` is the copy both sides last agreed (`OnlineMerge.canon` text). A part is dirty
when the key's canon differs from its base. The tick (2 s, and on hide / `pagehide`) notices changes by
reading the keys, so no game writer needs a hook, and pushes `PUT /v1/state/<part> { wid, base, ts, data }`:

- `200 { rev }`: what was sent is the base.
- `409 { rev, ts, data }`: merged with the key **as it is then** (one synchronous step) and handed to the
  running game: `shop.load()` + `updateHUD()`, `achievementManager.painted = load()` (its throttled write
  flushed first). A shop answer waits while the shop, fishing, the drinking game or the career screen is open
  (`Online.busy`). The merged copy goes up on the next tick.
- No answer or `5xx`: the **same** write (same `wid`, same bytes) again, the gap doubling to 60 s, toasts
  "can't reach the server…" and "back online…". The server answers a known `wid` with its first `rev`, so a
  write whose answer was lost is never merged in twice. A write still pending when the tab closes is resent
  at the next load, before the state is read.
- `401`: the tick stops ("signed out: sign in again to keep saving").
- Hidden or closing: everything due goes with `keepalive`, smallest first, within 60 KB in all.

At boot, per part: clean (or no local data) takes the server's; dirty at the same `rev` stays and is pushed;
dirty at another `rev` is merged; a part the server lacks is created from `rev` 0. Another account's cache is
cleared (save keys, `gamev2_character`, `gamev2_creator_seen`, `gamev2_intro_seen`, bases, record); if it had
unsent changes it is first set aside in `gamev2_online_stash_<user id>` and put back when that account signs
in again. The character is written with `name` = the login (refreshed every boot), `gamev2_character =
custom`, `gamev2_creator_seen = 1`; with no creation anywhere those keys are removed so the creator opens.

**Merge rules** (`OnlineMerge.merge`, three-way against the base; `first` is the side whose change is earlier):

| Part | Field | Rule |
|---|---|---|
| `shop` | `money` + `items` | `base + (local − base) + (remote − base)` per item; if anything goes below 0 the group is `first`'s |
| `shop` | `used`, `caught`, `career.jobs.<id>` counters | the same sum |
| `shop` | `stamps`, `hints` | union |
| `shop` | everything else (`energy`, `riding`, `effects.<slot>`, `career.job`, …) | register: the side that changed; both: `first`'s |
| `painted` | each room | union of cells |
| `character` | whole | register |
| `location` | whole | register at boot; this device's while playing |

With no base: unions stay unions, counters take the greater, the wallet and registers are `first`'s.
"Earlier wins" was the owner's rule; it means a device still holding an old unsent change wins what cannot be
merged, the place included, and device clocks decide.

### The backend (`online/server`, Go)

`devhouse-online`: standard-library HTTP, Postgres (pgx) as the record, Redis (go-redis) in front for
sessions, the cached save and the short-lived sign-in state. A write commits in Postgres before it is
answered; a Redis fault falls back to Postgres (only a new sign-in needs Redis). `online/README.md` is the
owner's guide (the OAuth app, the environment, compose) and says how to run it locally with the mock GitHub
(`GITHUB_MOCK=1`, `DEV_MEMORY=1`).

| Method and path | What it does |
|---|---|
| `GET /healthz` | `{ ok, redis }`; 503 only without Postgres |
| `GET /auth/github/login?return_to&challenge` | to GitHub with a state cookie; `return_to` one of `FRONTEND_ORIGINS` |
| `GET /auth/github/callback` | back to `<origin>/#login=<code>` (60 s, once, bound to the challenge) or `#login_error=` |
| `POST /v1/session { code, verifier }` | `{ token, user }`; the token's SHA-256 is stored |
| `DELETE /v1/session` | sign out |
| `GET /v1/state` | `{ user, parts: { part: { rev, ts, data } } }` |
| `PUT /v1/state/{part} { wid, base, ts, data }` | `200 { rev }`, `409` with the stored part, idempotent by `wid` |

### Checks

- `node tools/test_game.js online place`: the merge, the gate, reconcile and the tick on stubs
  (`tools/tests/online.test.js`), the saved place (`saved-place.test.js`), and the builds.
- `cd online/server && go vet ./... && go test ./...` (`TEST_DATABASE_URL` / `TEST_REDIS_URL` for the
  Postgres and Redis tests; CI sets both).
- `node online/web/e2e.js`: the browser run against the real backend with the mock GitHub (needs the Go
  toolchain or a built `devhouse-online`); screenshots to `/work/media/` or `$E2E_SHOTS`.

## Part 2: the plan for accounts and playing together (#543)

Kept for its presence sections (g, h), which are still a plan. Its accounts (house codes, devices), server
(Node and SQLite) and single-site deployment were replaced by part 1; its save model (parts with revisions,
merged in the browser) is what part 1 built.

A player can take their yen, bag and character from a laptop to a phone. Later, two friends in Tokyo
can see each other walk down the street, stop for a greeting and go their separate ways.

This is a plan. Section b describes the game before #559. **Fixed** means a later ticket must keep the decision.
A **target** is a name, number or detail that ticket may tune while keeping the behaviour. Each ticket
updates the topic docs to describe what it shipped and marks its part here done.

#### a. The idea

The owner asked for a document only, with accounts and saved characters first, then a cosy shared space
for members and friends. They can run Docker and open ports. The game stays on Firebase Hosting. One
small service on the owner's server gives each account a save and relays the positions of visitors.

```text
Browser at game.devhou.se (static Firebase site)       Owner's Docker service
localStorage ←→ game merges ←→ HTTPS /v1/save          JSON parts with revisions ┐
Online menu                 → HTTPS /v1/accounts      accounts, devices, codes  ┴ SQLite volume
Remote characters           ↔ WSS   /v1/presence      players in rooms, in memory
```

Movement, collision, dates, purchases and NPCs already work in the browser. An authoritative world server
would need those rules and the maps, tying its releases to map edits. Peer-to-peer WebRTC would still need
a service to introduce browsers and would add a second connection type to troubleshoot. Firebase Auth
and Realtime Database would add a vendor SDK and security rules to a game with an owner-operated host
available. Passwords need credential management and email links need a mail sender. A shared invitation
and single-use device codes suit this group. GitHub sign-in would require an OAuth app and GitHub accounts
for friends. It could attach to the same account IDs later.

#### b. What is there today

The browser loads the game's static resources and Phaser. It has no game backend, request retry loop or
connection status to reuse. The repository's `firebase.json` sets cache headers and has no content
security policy. The hosted HTTPS page needs an HTTPS API and a secure WebSocket at a hostname with a
trusted certificate.

| Browser storage key | Contents | Writer | Where it goes |
|---|---|---|---|
| `gamev2_shop` | v4 wallet, bag, effects, energy, use and catch counts, stamps, hints, fortune, visitors' book, career, bicycle | `Shop.save()` on changes | `shop` |
| `gamev2_painted_tiles` | Walked cells by room | `AchievementManager.save()` coalesces writes over 800 ms | `painted` |
| `gamev2_character`, `gamev2_custom_character` | Cast selection or `custom`, and the saved creation with its name, parts and colours | `CharacterSelect.become`, `CharacterCreator.save` | One `character` part |
| `gamev2_journey` (planned in #542) | Pass, grants, encounters and reading progress | #542 ticket 2 introduces it | `journey` when present |
| `gamev2_intro_seen`, `gamev2_creator_seen` | First-visit choices | Intro and creator | Device only |
| `gamev2_voice_muted`, `gamev2_debug_settings`, `gamev2_debug_flags` | Sound and debug preferences | Voice and debug controls | Device only |

At the design revision, `play.js reach` counts 33,904 cells in 188 rooms. Budget around 300 KB for a
well-travelled painted save. The other parts are normally a few KB. At the start of `GameScene.create()`,
`CharacterSelect.applySaved` and `CharacterCreator.applySaved` configure the player. The constructors of
`AchievementManager` and `Shop` read their own keys. Their `load()` methods can read again. A character
change on disk takes effect on the next boot.

Position is session state. `GameScene.startPosition` uses `Trips.startFor` to place the player near the
cast. The date can be in the URL. Time Travel (`setGameDate`) reloads the page and would reconnect.
`Trips.defaultDate` gives everyone the same default for a real day today. #542 ticket 4 would choose it
using the player's open regions. NPC placement already depends on date, and `NPCManager.handleWander`
moves NPCs independently in each browser.

The player can select a cast look from `CharacterSelect.available` or make a character with a name of up
to 12 characters, including Japanese, in the creator's DOM input. `CharacterCreator.buildTextures` and
`injectMetadata` currently compose one set of `custom_front`, `custom_back` and `custom_side` frames.
A room has the scene's player and `rooms[currentRoom].npcs`. Collision, feet depth, occlusion and name
labels use those actors (`checkCharacterCollision`, `updateCharacterDepths`, `Occlusion.characters`,
`NPCManager.updateLabels`). `Character.startMovement` checks a step and tweens it over 200 ms divided by
the speed multiplier. `slideTo` moves to a cell without checking collision.

`roomManager.currentRoom` names the runtime room, which can be a stitched city. `localize(x, y)` gives
the owning district and its own cell. `resolve(room, x, y)` translates back. Swaps pass through
`RoomManager.applyRoomSwap`. The eleven-row Menu and overlays use arrows or WASD, SPACE or ENTER, SHIFT
and ESC. Touch synthesizes those keys. Bumps start world interactions, leaving a fresh SPACE press (A on
touch) available for a greeting during ordinary walking.

#### c. Rules for every ticket (fixed)

1. Play starts immediately from localStorage. Give each request a timeout. Show failures in the Online
   screen's status line and let the player keep walking and saving locally.
2. The browser owns the world. The server checks message shapes and sizes. It treats a room key as a
   string and a save as opaque JSON. Map, catalogue and date changes can ship with the game alone.
3. Each player controls only their own save. Trading, shared wallets and scoreboards would give edited
   local saves consequences for other players and are outside this design.
4. Production reads the service address only from `config.json`. Bind every token to its issuing URL.
   `?online=0` can disable everything. A URL parameter must never choose a token destination.
5. Start with `"online": { "live": false, "presence": false, "url": "" }`. With the block missing,
   `live` false or the opt-out set, omit the Menu row and make zero online requests. Studio, editor,
   terminal play and game unit tests stay offline. Presence also needs its own flag and server support.

#### d. Accounts

An account has a random ID. A visitor's displayed name comes from the character. In **Menu → Online →
make an account**, enter the owner's house code. Model the input on `CharacterCreator.createNameInput`
so it follows `UIScale` and typing stays out of Phaser. The owner distributes and can rotate the code.
An unset invite value allows public creation if the owner chooses that policy.

Issue a distinct random 32-byte token per device. Keep its SHA-256 hash on the server. Send the token in
the HTTP `Authorization: Bearer` header over TLS. Target localStorage key `gamev2_account`:

```json
{ "v": 1, "url": "<issuing service>", "account": "<id>", "token": "<device token>", "revs": {}, "dirty": {} }
```

`revs` records the last agreed revision of each part. An entry `part: 1` in `dirty` means the device
has changes to send. **Add a device** shows an eight-character code from an alphabet without look-alikes.
On the new device **I have a code** claims it within ten minutes. Consume it once, atomically, and issue
a fresh token for that device. After creating or joining, reconcile the saves, then reload with the
existing `gamev2_skip_title` session flag so the game reads the result.

**Sign out** revokes this device's token and keeps its local saves. **Delete account** removes all its
server saves, devices and link codes and ends its presence. The first code screen explains that if every
device is lost, recovery requires the owner to issue a link code for the account from the server CLI.

#### e. Saves

The working copy lives on the device. Each server part has its own revision. Accept lower-case letter
part names, at most eight per account and 512 KB per part. A future part such as `journey` can arrive
with a game release. Omit absent parts until their owning feature supplies data.

- **Pull.** Once startup has the configured URL and matching account, start `GET /v1/save` alongside
  loading. If it finishes before `create()` reads storage, reconcile there. For a late pull, include the
  current in-memory changes (including paint awaiting its 800 ms write), update storage, reload the live
  shop and assign the loaded painted sets to the achievement manager. Preserve open lists and notices.
  Apply a different character on the next boot. If a safe live refresh proves impractical, ticket 3
  defers application to the next boot while preserving edits made in the meantime.
- **First sync.** Seed a new account from existing local parts. On linking, take a part held on only one
  side from that side. Reconcile pre-existing local progress with the account if both have it. Prefer
  the account's character on that first join. A fresh installation can take the whole account copy.
- **Push.** Mark a changed part dirty as its owner saves. Coalesce pushes for about five seconds
  (`shop`, `character`, `journey`) or 30 seconds (`painted`). When the page becomes hidden, try the small
  dirty parts within the shared 64 KB keepalive body budget. Leave paint and any unacknowledged data
  dirty on disk for next time. Serialize writes per part. An acknowledgement advances its revision and
  clears dirty only if that exact snapshot is still current.
- **Conflicts.** `PUT /v1/save/<part>` carries `{ base, data }`. The server compares and increments
  the revision atomically. A stale base gets HTTP 409 with the current revision and data. A clean device
  takes the remote part whole. A dirty device with an unchanged server base pushes its own copy. When
  both changed since agreement, merge into the latest local state and retry against the returned revision.
  Thus yen spent on one device stays spent when a clean second device pulls.

Use pure merge functions in the game, where the catalogue, old save shapes and `roomRenames` are known.
These targets preserve earned records across a conflict. Normalize as the owners load them, preserve
one-sided records, and emit a blob that loads back with the same values.

| Part | Fields | When both sides changed |
|---|---|---|
| `painted` | Room → cells | Apply `AchievementManager.applyRenames` to both sets, union each room's cells and serialize once. |
| `shop` | `v` | Write the current understood save shape (today 4) after normalization. |
| `shop` | `used`, `caught` | Keep the greater count for each item or fish ID. |
| `shop` | `stamps`, `hints` | Union the IDs. Apply `Stamps.renamed` to stamps first. |
| `shop` | `career` | Within each job take the maximum of each of `merged`, `shifts` and `earned`. Keep the device's current job when present. Normalize the old single-job record as `Shop.careerOf` does. |
| `shop` | `guestbook`, `omikuji` | Keep the later game date for each. For the book also take the greater lifetime `n`. For the fortune keep the `i` belonging to the chosen date (device on a tie). |
| `shop` | `money`, `items`, `energy` | Greater wallet, greater quantity per item ID and greater energy. |
| `shop` | `effects` | Per slot retain the valid effect with the later `until`, including its ID. Use the loader's expiry and duration rules. |
| `shop` | `riding`, unknown fields | Keep the device's values. Validate riding against the merged inventory as `Shop.load` does. |
| `character` | Selection and creation | Choose the two keys together. Account look on joining, otherwise the currently played device's look. |
| `journey` | Pass and encounters | Union region IDs and encounter/read records, take maxima for counters and `settled`. Preserve a completed grant. Follow the eventual #542 shape. [Progression, section h](progression.md#h-saves) |

Maxima preserve the higher recorded balance or count. They can refund a purchase during concurrent
offline play, or count two devices' independent increases only once. This is a personal game save. Ticket
2 should test the trade-off with concrete balances. Normal single-device spending follows revisions and
takes no maximum.

#### f. The server

Place the service in `server/` at the repository root. The Firebase build copies the game directory and
both current workflows watch `gamev2/**`. The target is Node 24, built-in HTTP and `node:sqlite`, with
`ws` for the socket. One application process listens on one port and owns a SQLite file on one data
volume. Ticket 1 can use `better-sqlite3` if the Node 24 SQLite API proves unsuitable.

| Table | Fields and identity |
|---|---|
| `accounts` | Random `id`, `created`, `seen` |
| `devices` | Unique `token_hash`, owning `account`, `created`, `seen` |
| `saves` | One row per `(account, part)`, with `rev` and JSON `data` |
| `link_codes` | Single-use `code`, `account`, `expires` |

All HTTP routes use JSON under `/v1`. Scope authenticated operations to the bearer token's account.

| Method and path | Purpose |
|---|---|
| `GET /health` | Public `{ v, features }` for compatibility. |
| `POST /accounts` | Check `{ invite }`, create an account and its first token. |
| `POST /link` and `POST /link/claim` | A signed-in device requests a code. The new device exchanges `{ code }` for its token. |
| `POST /signout` and `DELETE /account` | Revoke one device or delete the whole account. |
| `GET /save` and `PUT /save/<part>` | Fetch parts with revisions or conditionally replace one as in section e. |

Configure `PORT`, `DATA_DIR`, `ORIGINS`, `INVITE_CODE` and `MAX_PLAYERS` through the environment.
Check the origin allowlist for CORS and the WebSocket upgrade. Enforce body and part limits, expire
link codes and rate-limit invite and claim attempts by address in memory.

Ship a Dockerfile and a `compose.yaml` example with the data volume and Caddy in front for TLS. The server
README should let the owner run it, update it, back up and restore a consistent SQLite file, issue a
recovery code and delete an account. Build an image to GitHub Container Registry on `server/**` pushes.
Extend the Checks workflow's paths and job to run `node --test` in the service directory.

#### g. Presence

Open `/v1/presence` over WSS only for signed-in, visible players after the title, creator and intro
dismiss. Confirm `presence` in the health response. Cap simultaneous accounts at `MAX_PLAYERS` (target
32). A second tab takes over the account's connection. Tell the displaced tab to stop reconnecting.
With `?stitch=0`, leave presence off. Room membership spans game dates so friends can meet even as their
NPCs, trip dates and open regions differ.

| Direction | JSON message | Meaning |
|---|---|---|
| Game → server | `hello { v, token, build, look, at }` | Authenticate within five seconds. The token goes in this first message. |
| Game → server | `at { g, room, x, y, f, ms }` | Runtime room group, district-local room and destination cell, facing and step duration. Zero duration places the player. |
| Game → server | `look { name, cast }` or `look { name, parts, colors }` | Replace the displayed look. |
| Game → server | `emote { id }`, `away { on }` | One of the greeting pictures, or tab visibility. |
| Server → game | `welcome { id, peers }`, then `join`, `leave`, `at`, `look`, `emote`, `away` | Snapshot followed by updates tagged with public peer IDs. |

Limit messages to under 1 KB and to 20 per second per sender. Relay ordinary steps to the same `g`.
Relay joins, departures and other updates, including any change of group or district, to all connected
players so the Online list can track towns. Draw greetings in the sender's room. Keep a dropped peer
for five seconds before announcing departure. A Time Travel reload within that window replaces its
position. Reconnect after transient failures starting at one second, doubling to 30 seconds.

Send the destination once `Character.startMovement` accepts a player step, and send placement after
`RoomManager.applyRoomSwap`. Use `localize` before sending. Observe the player's cell alongside the
painted-cell update in `GameScene.update` to catch other moves, including a tram or seat slide, without
duplicating steps. Suppress updates during train rides and flights, then place the player on arrival.

On receipt, resolve district coordinates into this browser's runtime room. Draw only peers in the current
group whose room exists and whose finite, in-bounds cell is walkable or a seat. Two builds may disagree
about a wall. Keep peers as separate `Character` instances outside `room.npcs`. An idle player must
leave even a one-cell shop doorway usable (#184). Delayed positions and independent NPC wandering also
make remote collision unreliable. Peers pass through everyone and take no part in NPC talk or wandering.

Use the `slideTo` movement path with the sender's duration (it takes only a destination today). Follow
the latest target if another step arrives mid-slide. Snap on placement, a room swap or a gap over three
cells. Include peers in `updateCharacterDepths` and occlusion, with the usual feet depth. Fit names
through `JapaneseFont.fit`, follow the NPC label style and hide labels during dialogue. Target colours
are pale blue (`#9fe8ff`) for friends, white for NPCs and yellow (`#ffe97f`) for the player. Draw a
standing visitor on a seat. Seat poses, bicycles, fishing and ride animations can come later.

Cast looks reuse shipped sprite sets. For a creation, give `buildTextures` and `injectMetadata` a
peer-specific prefix for textures, animations and metadata. Release them on look replacement or leave.
Check donors and beard against the creator's lists, allow its default colours or six-digit hex colours,
strip control characters and limit names to 12 characters. Unknown or invalid looks get the default
sprite with an empty name. A creation takes about ten 64-pixel frames. Ticket 6 should measure a roomful
on a phone.

#### h. What the player sees

Add **Online** to the Menu and register the list overlay in `InputHandler`. Use arrows to select, SPACE
or ENTER to act, ESC to return, and tappable rows. Wording here is a target. Route key hints through
`Hints.text`. Keep the status in this panel because `layoutHUD` already budgets the bar to the pixel.

```text
ONLINE                         ONLINE
not signed in                  signed in · saved 12s ago
> make an account              Mika       Osaka
  I have a code                Tom        Tokyo · away
saves stay on this device      > add a device
                                 visible to others: ON
                                 sign out
```

Use the same status line for a pending save or an unavailable server. With presence enabled the list
shows each friend's town via `Places.of`. This supplies location without changing the Map's label layout.
A room arrival gets one toast through the shop's `notices` queue. Steps and reloads within the grace
period get none. A hidden tab's character dims and returns to normal when the player comes back.

Near a friend, a fresh SPACE (touch A) in the open world opens a row of four pictures drawn like
`ItemIcons`: wave, bow, heart and beer. A choice shows over the sender for three seconds for everyone
in the room. Holding SPACE as an overlay closes must never trigger the greeting (#220). Pictures work
with the existing controls and avoid typed-chat moderation. A mockup is attached to #543.

For local development, allow a debug server override only when the game page itself is on `localhost`.
Keep the token bound to its issuer even in this mode.

#### i. Safety and privacy

Persist only the account and device records, opaque save parts and temporary link codes in section f.
A custom character save can contain its chosen name. The service needs no separate name, email, IP or
position record. Keep the roster, locations and greeting traffic in memory and exclude credentials,
codes, payloads and addresses from persistent logs, including proxy logs. Render validated names on the
canvas. Never insert peer data as page HTML.

The house code controls admission. Rotating it affects new accounts, and the owner's CLI can remove an
existing account. A modified client could claim any position or a member's look (typing a cast name in
the creator already selects it). The receiving game's checks and the small invited circle are the limits
of trust here. The map stays in the browser. **Visible to others: OFF** closes presence, removes the
player from the roster and keeps account saves syncing.

Make `tools/browser/browser.js` refuse the configured service by default. Only a regression that starts
its own local service and routes the game's configuration to that service may exercise online play.

#### j. Ticket order

These are proposed tickets. All are code-only, with map, room and palette data outside their scope.
Tickets 1–4 deliver cross-device saves as a complete release. Tickets 5–8 add the shared space.

1. **Server accounts and saves.** Build section f, including deployment instructions. Test creation,
   single-use links, revocation, deletion and competing conditional saves with `node --test`.
2. **Pure game-side merge.** Add `src/utils/Online.js` to the script list in `index.html` and the load
   list in `tools/test_game.js`. Map parts to keys, read the flags and implement section e. Start both
   flags off. In `tools/tests/online.test.js` cover idempotence, counters/cells/stamps in either order,
   renamed rooms and stamps, old blob shapes, clean-device spending and a merged blob round-tripping
   through `Shop.load`.
3. **Online screen and sync.** Add the accounts UI, device record, pull, batched pushes and 409 retry.
   Keep `live` false on master. In a browser scenario start the server on a free port with a scratch
   data directory and route `config.json` to it. Link two browser contexts. Spend yen in one, reload
   the other and assert its lower balance. Exercise offline writes and a late pull during play.
4. **Enable saves.** Mark this future ticket `blocked-external` until the owner runs the container and
   `GET /v1/health` answers at the chosen HTTPS hostname. Set `url` and `live` and watch the deploy.
5. **Server presence.** Implement the relay, origin check, account takeover, group routing, limits and
   five-second reconnect window. Test with two `ws` clients. Advertise the feature in health.
6. **Seeing each other.** Add `src/Peers.js` with the hooks, look validation, drawing and reconnect in
   section g. In two browser contexts, observe a step in the other window, pass both players through
   the same cell, and hide a peer on a blocked cell. Check desktop and phone. Switch on `presence`
   after those checks pass, keeping health negotiation for older servers.
7. **Who's online.** Add the town list, visibility switch and arrival toast. Check hiding a peer removes
   it from the other browser while its saves still sync.
8. **Greetings and away.** Add the picker, timed bubble and dimming. Verify the greeting in both browsers,
   tab visibility, touch and the held-SPACE rule.

Tickets 3, 6, 7 and 8 need the Workshop label `workshop/needs:browser`. Full painted saves travel as
one part initially. If a measured phone upload is slow, ticket 3 can chunk by room. The timings,
limits and texture budget are design targets. The online system has yet to be built or exercised.
Typed chat, solid players, gifts or trading, competitive mini-games, extra poses, map markers and GitHub
sign-in each need a separate decision and ticket.

#### k. For the owner to confirm

Decisions 1–3 guide ticket 1. Settle the rest before ticket 5. None blocks this document.

| # | Decision | Recommendation |
|---|---|---|
| 1 | How should a friend sign in? | House code to create an account and single-use codes to link devices. GitHub sign-in would require an OAuth app and a GitHub account for every friend. |
| 2 | Who may create an account? | Holders of the house code. Public creation is the alternative if the owner leaves the invite unset. |
| 3 | Which hostname and TLS setup can the owner supply? | Point a name under `devhou.se` at the host and let Caddy obtain its certificate, or terminate TLS at the owner's existing proxy. The HTTPS game needs a trusted endpoint. |
| 4 | Can players pass through one another? | Yes, so one idle visitor cannot shut a doorway. Solid visitors would change collision and require a door policy. |
| 5 | Can friends on different game dates see each other? | Yes. Each keeps their own trip and NPCs, and both can meet in the same place. |
| 6 | How should friends greet each other? | Four picture greetings, with typed chat outside the first release. |
| 7 | How does the owner update the service? | Pull the workflow-built container image. Building on the host from a checkout is also possible. |
| 8 | What size and wording fit the group? | Start at 32 simultaneous players and use “Online” and “house code”. |
