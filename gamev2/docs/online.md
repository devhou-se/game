# Online: mmo.devhou.se (#559), and playing together (#561)

The online site, **mmo.devhou.se**, is the same game behind a GitHub sign-in, with the save kept on a server so
a phone opens where the laptop left off. It was built in #559 (sign-in, one custom character named by the
GitHub login, the save synced), and #561 made it a place to play together: other players drawn where they
are, an emote wheel, following, "X was here" on blog NPCs, the Devhouse guestbooks, ema at the shrines, the
stamp rally with swaps, and gifts. Part 1 is what is built; part 2 is the #561 design it was built from, with
the message tables (it replaced the #543 plan). [Game guide](../CLAUDE.md)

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
offline bundle defines no `Online` and names no backend). The game itself has a few small seams that do
nothing without `window.Online`, which only the online build defines (the #561 ones are under Playing together):

- `MenuManager.forOnline`: no **Character** row (online is the custom character only), and **Players** (#561)
  and **Sign Out** before Credits. `MenuManager.rows` adds the prologue's (#564): **Checklist** for
  Time Travel, and **Skip Prologue** only offline (`Journey.canSkip`, `Journey.online(window)`: there is no
  skip online, and the first live boot of an online save grants no region, so only the prologue and the rail
  pass open one there).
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

### Saves: five parts, merged in the browser

| Part | Key | Gap between pushes |
|---|---|---|
| `shop` | `gamev2_shop` | 2 s |
| `painted` | `gamev2_painted_tiles` | 30 s |
| `character` | `gamev2_custom_character` without `name` | 2 s |
| `location` | `gamev2_location` | 10 s |
| `journey` | `gamev2_journey` (the prologue and the rail pass, #564: `progression.md`) | 2 s |

The server keeps each part as opaque JSON with a revision. `gamev2_online` records, per part, the revision
last agreed (`rev`, `ts`), when it changed here (`dirtyAt`) and an unanswered write (`pending`);
`gamev2_online_base_<part>` is the copy both sides last agreed (`OnlineMerge.canon` text). A part is dirty
when the key's canon differs from its base. The tick (2 s, and on hide / `pagehide`) notices changes by
reading the keys, so no game writer needs a hook, and pushes `PUT /v1/state/<part> { wid, base, ts, data }`:

- `200 { rev }`: what was sent is the base.
- `409 { rev, ts, data }`: merged with the key **as it is then** (one synchronous step) and handed to the
  running game: `shop.load()` + `updateHUD()`, `achievementManager.painted = load()` (its throttled write
  flushed first), `journey.reload()` (a prologue finished on another device ends here where the player
  stands). A shop answer waits while the shop, fishing, the drinking game, the career screen or an ema wall is open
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
| `shop` | `rally.got` (#561) | the same sum; `rally.last`: the later day of each |
| `shop` | everything else (`energy`, `riding`, `effects.<slot>`, `career.job`, …) | register: the side that changed; both: `first`'s |
| `painted` | each room | union of cells |
| `character` | whole | register |
| `location` | whole | register at boot; this device's while playing |
| `journey` | `picked`, `granted` | sorted union (one slot spent on two devices keeps both regions; free slots stop at 0) |
| `journey` | `asked`, `tasks`, `met`, `read`, `locals` | union |
| `journey` | `settled`, `v` | the greater; `prologue` is `done` if either side's is |

With no base: unions stay unions, counters take the greater, the wallet and registers are `first`'s.
"Earlier wins" was the owner's rule; it means a device still holding an old unsent change wins what cannot be
merged, the place included, and device clocks decide.

### The backend (`online/server`, Go)

`devhouse-online`: standard-library HTTP, Postgres (pgx) as the record, Redis (go-redis) in front for
sessions, the cached save and the short-lived sign-in state. A write commits in Postgres before it is
answered; a Redis fault falls back to Postgres (only a new sign-in needs Redis). `online/README.md` is the
owner's guide (the sign-in, the environment, compose) and says how to run it locally with the mock GitHub
(`GITHUB_MOCK=1`, `DEV_MEMORY=1`).

| Method and path | What it does |
|---|---|
| `GET /healthz` | `{ ok, redis }`; 503 only without Postgres |
| `GET /auth/github/login?return_to&challenge` | to GitHub through home.devhou.se (the shared sign-in of the devhou.se apps) with a state cookie; `return_to` one of `FRONTEND_ORIGINS` |
| `GET /auth/github/callback` | back to `<origin>/#login=<code>` (60 s, once, bound to the challenge) or `#login_error=` |
| `POST /v1/session { code, verifier }` | `{ token, user }`; the token's SHA-256 is stored |
| `DELETE /v1/session` | sign out |
| `GET /v1/state` | `{ user, parts: { part: { rev, ts, data } } }` |
| `PUT /v1/state/{part} { wid, base, ts, data }` | `200 { rev }`, `409` with the stored part, idempotent by `wid` |
| `GET /v1/live` | the live socket (#561, below) |
| `PUT /v1/heard/{post}` | `{ count, last }`: records the caller as having heard a blog post (#561) |
| `GET`, `PUT /v1/pages/{kind}/{place}` | a guestbook's or an ema wall's entries; sign one (#561, part 2) |

### Playing together: presence (#561)

Players in the same runtime room see each other: each as their custom character, their GitHub login over them
in pale blue (`#9fe8ff`), walking as they walk; idle for 3 minutes or with the tab hidden, at half opacity.
Peers pass through everyone and scenery fades for them as for the cast. **Menu → Players** lists who else is
online and in which town, and hides a player: a hide is mutual (neither sees the other anywhere) and kept by
the server. The owner bans, unbans and kicks logins (`online/README.md`). Part 2 has the message tables.

- **The seams** (`src/utils/OnlineSeam.js`: `OnlineSeam.call(name, ...)` calls `window.Online[name]` when it
  is a function, else nothing): `attach(scene)` at the end of `GameScene.create`; `overlay()` last in
  `InputHandler`'s overlay list; `action(scene)` for a fresh SPACE/ENTER in the open world (the wheel, below); `peers()` in `Occlusion.characters()`; the Players row calls
  `window.Online.players()`. For the peers the game also has `GameScene.feetDepth(sprite, rows)`,
  `Character.slideTo(x, y, speedMultiplier)` and a texture prefix on `CharacterCreator.injectMetadata` and
  `buildTextures`. Tests that run `InputHandler.js`, `GameScene.js` or `Occlusion.js` in a `vm` context of their
  own load `OnlineSeam.js` there too.
- **`online/web/Live.js`, `OnlineLive`**: connects (`cfg.api` as `ws(s)://…/v1/live`) once the title, creator
  and intro are gone and a creation exists, never with `?stitch=0`; `hello { v, token, look, at }`, then `at`
  each frame the place changed (`OnlineLive.where`: the runtime room, the district cell of the cell the player
  is stepping to, facing, the step's ms, `h` on a train, flight, tram or view ride), `look` when the creation
  changes (checked each second), `away` with the tab. Reconnects after 1 s doubling to 30 s; `bye auth`,
  `banned` or `full` stops it, `replaced` and `kicked` wait for the tab to be shown again; `Online.ended()`, a
  401 on a save and Sign Out stop it. A failure shows nothing: play is unaffected.
- **`online/web/Peers.js`, `OnlinePeers`**: the room's peers as data (`room` replaces, `join`, `leave`, `at`,
  `look`, `away` change), the 24 nearest drawn (chosen each second, 2 new looks a frame at most). A look is
  checked (`cleanLook`: creator parts and beards, `#rrggbb` colours, else the default look) and built under
  `peer<id>` (released on leave, a new look or a room change). The `Character` copies the player's room
  bounds. `place` reads the room through `roomRenames`, resolves it, and hides a peer riding, in another
  room, off the boundary or on a blocked cell that is not a seat; `step`: a placement, a hidden peer or a gap
  over 3 cells snaps, a step queues and is walked with `slideTo` at the sender's pace, a queue past 3 snaps.
  The label is a container (Occlusion fades it) holding the text (idleness fades it with the sprite).
- **`online/web/Players.js`, `OnlinePlayers`**: the overlay; `who` on opening and every 5 s; `login · town`
  (`Places.of`), this room first; the hidden in grey; SPACE, ENTER or a tap hides or shows; ESC or a tap on
  the dimmer closes.
- **The backend** (`online/server/internal/online/live.go`, `moderation.go`, `migrations/003_live.sql`): the
  `Hub` holds the roster in memory; the `Origin` must be one of `FRONTEND_ORIGINS`; the token comes in
  `hello`; banned users get `bye banned`; one socket a user; a 5 s grace keeps a dropped player (a Time Travel
  reload comes back as a move); limits 4 KB a message (bigger dropped), 40 a second with a burst of 80 (then
  closed), 256 players, a queue of 128, a ping every 25 s. `hides` and `bans` are tables; the sign-in callback
  refuses a banned user (`#login_error=banned`: "This account can't play online."). The `ban`, `unban`,
  `kick`, `bans` subcommands publish on `live:ctl`, which `Hub.Control` subscribes to (again every 5 s after
  a failure). On shutdown the hub closes every socket with 1001.

### The emote wheel (#561)

In place of chat: a fresh SPACE or ENTER (touch A) with the player free (`InputHandler`'s last branch,
`InputHandler.freshAction`, then `OnlineSeam.call('action', scene)`) opens the wheel (`online/web/Wheel.js`,
`OnlineWheel`, an overlay through `Online.overlay()`). Two rings of eight: **emotes**, pictures drawn from
16x16 pixel grids in the file (`OnlineEmotes.PIXELS`, made into canvas textures `emote-<id>`: heart, wave,
ramen, beer, question, sleep, laugh, exclaim), and **phrases** in English and Japanese (Kanpai! 乾杯!, Follow me
ついてきて, Over here こっちこっち, Hello! こんにちは, Thanks! ありがとう, Let's go 行こう, Wait for me 待って,
Delicious! おいしい!). ←/→ go round, ↑/↓ change ring, SPACE/ENTER sends, ESC closes; a tap on a slot sends it, on
a ring name switches, on the dimmer closes; it reopens where it was left. The sender's bubble (world space,
depth 901, over the name label) shows at once and `emote { id }` goes to the room, which draws the same bubble
over that peer for 3 s, fading over the last 300 ms; one a second from each player (the server drops the rest);
an id this build does not know shows nothing. An entry can carry `unlock` (none does yet): one nobody holds is
grey and cannot be sent. It opens with nobody else online too.

### Following (#561)

Facing another player (or on their cell), SPACE / A opens the wheel on a ring named by their login
(`OnlineWheel.target`, `ringsFor`): **Follow** (or **Stop following**) and **Hide**. While anyone follows the
player the wheel also has a **followers** ring with **Lose followers**. `online/web/Follow.js`, `OnlineFollow`:

- Follow sends `to { id, k: 'follow' }`; the leader is told ("octocat is following you") and keeps the list.
- The follower keeps the leader's trail (the cells of their `at` in this room) and, while free and not moving,
  slides to its first cell at the leader's pace (`OnlineFollow.step`): one cell behind, where they walked, never
  onto them. More than 6 cells behind, or not beside the next cell (a tram, a teleport), it is put beside the
  leader (`beside`: a walkable neighbour of their cell, else the nearest walkable cell).
- A leader who changes room arrives as `leave` with `to`: the follower `switchRoom`s after them, beside their
  cell, with the usual fade. That covers doors, lifts, trains (`TrainTravel` swaps the room at the end of a ride)
  and flights. `scene.led` is set while following, and `GameScene.checkTransporter` then opens nothing: a led
  player takes no door of their own.
- It ends ("stopped following hubot") when the follower presses a direction, chooses Stop following, is shaken
  off (the leader's Lose followers sends `shake`; the server then drops that follower's `follow` to that
  leader for 10 minutes), the leader disconnects or is hidden (`leave` without `to`), or the leader is not in
  the follower's room 5 s after they arrive. Server: `to { id, k, d }` is relayed as `from` only within one
  runtime room and never across a hide; `k` must be in its table and `d` hold exactly its fields.

### "X was here" (#561)

Talking to a dated blog NPC, a line whose post is recorded shows under the dialogue panel how many players
have heard that story and the last few others who did: "1 player has heard this story: you are the first",
"14 players have heard this story · last: alice, bob, carol" (`DialogueManager.heardNote`, through the
`heard(postId)` seam). `online/web/Pages.js`, `OnlinePages.heard` asks `PUT /v1/heard/<post>` once a post a
session (it records the listener once ever) and redraws the open caption when the answer comes; a failure is
asked again the next time. The backend's `place_entries` (`migrations/004_pages.sql`, `pages.go`) is one list
of entries per place for the heard posts and, later, the guestbooks and ema walls: `GET` and
`PUT /v1/pages/{kind}/{place}` are built too (part 2 has their shapes). Logins are read from `users` at read
time, and entries of a banned user and of players the reader hid are left out of every answer and count.

### The signature book (#561)

A guestbook lies on a table in each Devhouse (`landmarks-and-towns.md`, The Devhouses). Bumped on the online
site (`GameScene.checkNPCInteraction` offers a `social` hit to `OnlineSeam.call('bump', scene, hit)` before it
would say its line) it opens that house's book: `online/web/Pages.js`, `OnlineBook`, an overlay reached
through `Online.overlay()`. Every floor of a house is one book (`devhouse:<House>`, `OnlineBook.placeOf`). Two
cream pages in a red cover, six lines a page, newest first: `login · 3 Dec 2026` and the stamp signed with;
←/→ turn the page (older entries are fetched as they are reached, 48 at a time); SPACE signs, or changes
today's stamp: a row of the eight emote pictures and "none", ←/→ and SPACE or a tap, then
`PUT /v1/pages/guestbook/<place> { choice }`. One line a player a house a UTC day (the server keeps it so); ESC
closes. A key held against the book after it closes does not open it again until it is let go. If the server
cannot be reached: "the guestbook can't be opened right now".

### Ema (#561)

Every shrine hall's rack of ema (`shrine-in-ema`, rule `ema`, group `social`) opens, on the online site, the
shrine's wall of plaques (`online/web/Ema.js`, `OnlineEma`; offline it says "wooden plaques, each one a wish.
the ink on the newest is still wet"). A wall is `shrine:<room key>`, read with the keys `roomRenames` turns
into it (`also=`, at most 8), so a hall that is renamed keeps its plaques. Five plaques by three on a rack,
newest first (older ones fetched 45 at a time as they are reached), each a wooden pentagon with its wish in
kanji and the login under it; the chosen one's wish in Japanese and English, login and date show under the
wall. The first place is **hang an ema · ¥300**: one of ten fixed wishes (旅行安全 safe travels, 健康祈願 good
health, 合格祈願 passing the exam, バグ退散 begone, bugs, 開運招福 good fortune, 良縁祈願 a good match, 商売繁盛
thriving business, 家内安全 a safe home, 世界平和 world peace, また皆で旅行 travel together again), then
`PUT /v1/pages/ema/<place> { choice }`; only once it is hung does ¥300 leave the wallet (`shop.money`,
`shop.save()`, `updateHUD()`). One a player a shrine a UTC day; with less than ¥300 it says so and asks
nothing. `Online.busy` is true while the wall is open, so a synced shop answer waits for it to close.

### Swapping stamps (#561)

The stamp rally is in the game on both sites (`shop-and-economy.md`, The stamp rally); swapping its duplicates
is online and face to face. Facing another player, the wheel's ring of them has **Swap stamps**
(`online/web/Trade.js`, `OnlineTrade`): with a duplicate to give and within one cell, `to trade.ask`; they get a
prompt ("octocat wants to swap rally stamps with you", SPACE yes, ESC no; with no duplicate of their own they
decline and are told why). On yes both get the swap screen: your duplicates on the left (↑/↓, or a tap, puts
one up: `trade.offer { stamp }`), theirs on the right ("new for your book!" when you lack it), SPACE or a tap
confirms (`trade.confirm { give, get }`). The server voids both confirmations on any other trade message and
sends both `trade.done` when the two mirror each other; each browser then applies `Rally.swap` once
`Online.busy` is false (the screen is part of it) and says "swapped with hubot: gave …, got …". ESC, the two
more than one cell apart, the other leaving, or 60 s with no swap calls it off (`trade.cancel`). Swaps are not
atomic (a browser that closes between the two halves misses its own): stamps only, no yen.

### Gifts (#561)

Facing another player within one cell, the wheel's ring of them has **Give** (`online/web/Gift.js`,
`OnlineGift`): a list of what in the bag can be given (`OnlineGift.giftable`: food and drink you carry, not
kept for good, not ridden, not eaten in, nothing with a sell price, so a gift can never become yen), less what
is already on offer. Choosing one sends `to gift { item, n }` (a nonce). The receiver, once `Online.busy` is
false, gets one in the bag, a bubble of its icon over the giver and "octocat gave you Onigiri", and answers
`gift.got { n }`; only then does the server tell the giver `gift.ok` and one leaves the giver's bag ("hubot took
your Onigiri"). An item the receiver's build does not sell is not taken. Five gifts given a UTC day: the server
counts them when they go (`Cache.Incr`, Redis key `gifts:<uid>:<yyyymmdd>`, this process when Redis cannot)
and answers the sixth `gift.no { why: 'cap' }` ("five gifts a day: give more tomorrow").

### Checks

- `node tools/test_game.js online place`: the merge, the gate, reconcile and the tick on stubs
  (`tools/tests/online.test.js`), the live socket's client on a fake socket and a stub scene
  (`online-live.test.js`), the saved place (`saved-place.test.js`), and the builds.
- `cd online/server && go vet ./... && go test ./...` (`TEST_DATABASE_URL` / `TEST_REDIS_URL` for the
  Postgres and Redis tests; CI sets both).
- `node online/web/e2e.js`: the browser run against the real backend with the mock GitHub (needs the Go
  toolchain or a built `devhouse-online`); screenshots to `/work/media/` or `$E2E_SHOTS`.
- `node online/web/e2e-live.js`: two players (a desktop and a phone) see each other, step, change room, go
  idle, send emotes and phrases from the wheel (keys and a tap), follow one another through a door and a train
  ride, hear the same blog post (the second is told who heard it first), sign and read a Devhouse guestbook, hang and read an ema, take a station stamp and swap duplicates, give a gift (and meet the day's cap), and hide each other through Menu → Players. Both share their setup, `online/web/e2e-lib.js`.

## Part 2: playing together (#561)

The design for seeing and meeting other players on mmo.devhou.se. It replaces the #543 plan, whose accounts,
server and deployment part 1 replaced; what still held of it is kept here (the browser owns the world, peers
pass through everyone, looks are validated, room membership spans game dates, `?stitch=0` turns presence off,
a 5 s grace for a reload). **Fixed** means a later stage keeps the decision; a **target** is a number or a
name that stage may tune. Each stage that is built moves what it built into part 1 and is marked built here.

### Rules for every stage (fixed)

- **Nothing a player types reaches another player.** Everything is preset emotes and phrases, GitHub logins,
  dates and game actions, so nothing needs moderating. There is still a per-player **hide**, and the owner can
  **kick** or **ban** a login.
- **Online-only code stays out of the offline build.** Client code is new files in `online/web/`, listed in
  `SOURCES` in `online/web/build.js` between `Merge.js` and `Online.js`, each one `Online…` class that names
  game classes only inside methods (the pack runs before the game's bundle exists). The game reaches it only
  through `src/utils/OnlineSeam.js`: `OnlineSeam.call(name, ...args)` calls `Online[name]` when it is a
  function and otherwise does nothing. The seam statics are one-line delegates declared in `Online.js`.
- **Painted tiles stay private.** The `painted` part is never shown to another player.
- **The browser owns the world.** The server treats room keys, looks and emote, item and stamp ids as opaque
  validated strings and never edits a save. A swap or a gift is applied by each browser to its own save.
- **Peers are drawn, not simulated**: a `Character` outside `room.npcs`, so no collision and no NPC talk, under
  a texture prefix of its own. Scenery fades for a peer as for the cast (`Occlusion`).
- **Room keys follow renames**: a key from another browser goes through `AchievementManager.renamedKey(key,
  config.roomRenames)` before `roomManager.resolve`.
- **Things that are part of the map** (the guestbook on a Devhouse table, the stamp stand in a station) are in
  the offline game too, where a bump says a line.

### Stages

| # | Stage | Status |
|---|---|---|
| 0 | this design | built |
| 1 | presence, with hide, kick and ban | built (part 1, Playing together) |
| 2 | the emote wheel | built (part 1, The emote wheel) |
| 3 | following | built (part 1, Following) |
| 4 | "X was here" on blog NPCs | built (part 1, "X was here") |
| 5 | the signature book in the Devhouses | built (part 1, The signature book) |
| 6 | ema at the shrines | built (part 1, Ema) |
| 7 | the stamp rally and swaps | built (`shop-and-economy.md`, The stamp rally; part 1, Swapping stamps) |
| 8 | gifts | built (part 1, Gifts) |

Built in that order, each leaving every check green; after any stage the site is shippable.

### The live socket (fixed)

`GET /v1/live` on the Go backend is a WebSocket (`github.com/coder/websocket`) carrying JSON text frames
`{ "t": type, … }`, each checked against a fixed table of shapes: integers, enumerations and ids matching
`^[A-Za-z0-9_.:-]{1,64}$`. No field is free text, so a new emote, wish or stamp ships with the game alone.
Room-scoped events go to everyone in the same runtime room (`g`); directed events (`to`) go to one player in it.

**One process holds the roster.** The compose file runs one container, so the hub keeps who is where in memory
and fans out in process: a Redis outage cannot stop presence. Redis pub/sub carries only the **control
channel** `live:ctl`, which is how `ban` and `kick`, run as a second process, reach the running server (a
dropped subscription is retried every 5 s). A second instance would need the roster and the fan-out behind
the same pub/sub; nothing needs it yet.

| From the game | Fields | Meaning |
|---|---|---|
| `hello` | `v: 1, token, look, at` | within 5 s of connecting (a browser cannot set a header on a WebSocket); `at` as below |
| `at` | `g, room, x, y, f, ms, h` | `g` the runtime room; `room, x, y` the district cell (`localize`); `f` one of `u d l r`; `ms` 0 to 2000, 0 places; `h` hidden (riding) |
| `look` | `look` | a JSON object of at most 1024 bytes, relayed as it is |
| `away` | `on` | the tab is hidden |
| `who` | | ask for everyone online |
| `hide`, `unhide` | `id` | |
| `emote` | `id` | stage 2 |
| `to` | `id, k, d` | stage 3 on |

| From the server | Fields | Meaning |
|---|---|---|
| `welcome` | `you: { id, login }, hidden: [{ id, login }]` | signed in |
| `room` | `g, peers: [{ id, login, look, room, x, y, f, h, away, idle }]` | after `hello` and every change of `g`; `idle` in ms |
| `join` | `peer` | someone entered this `g` |
| `leave` | `id, to?` | `to: { g, room, x, y }` when they changed room; absent when they went (after the grace) or were hidden |
| `at`, `look`, `away`, `emote` | `id, …` | as sent, with the sender's `id` (`emote` carries the id as `e`) |
| `from` | `id, k, d` | a directed event |
| `who` | `players: [{ id, login, g, room }]` | |
| `hidden` | `list: [{ id, login }]` | after `hide` or `unhide` |
| `bye` | `why` | `auth`, `banned`, `kicked`, `replaced`, `full` |

`x`, `y` are integers 0 to 4095; a message of an unknown type or a wrong shape is dropped. Limits (targets):
4096 bytes a message; 40 a second with a burst of 80, then the socket is closed (1008); 256 connections
(`bye full`); a write queue of 128 (a full one closes that peer); a ping every 25 s. The `Origin` must be one
of `FRONTEND_ORIGINS` (a missing one is refused too). One connection per user: a newer one sends the older
`bye replaced`. **A 5 s grace** (target): Time Travel reloads the page, so a dropped socket keeps its place
for 5 s and a `hello` from the same user inside it takes it over: the room sees `at`, not `leave` and `join`,
the idle clock carries on, and a follower is not lost. The hijacked connection's read and write deadlines
(`main.go` sets 30 s and 60 s on every connection) are cleared before the upgrade, and on shutdown the hub
closes every socket with 1001 so the clients reconnect to the new container.

Directed kinds (`k`: `d`): `follow`, `unfollow`, `shake`: `{}`; `trade.ask`, `trade.ok`, `trade.no`,
`trade.cancel`: `{}`; `trade.offer`: `{ stamp }`; `trade.confirm`: `{ give, get }`; `trade.done` (server
only): `{ give, get }`; `gift`: `{ item, n }`; `gift.got`: `{ n }`; `gift.ok`, `gift.no` (server only):
`{ n }`, `{ n, why }`.

**Hide** is mutual and kept by the server (`hides`): neither player sees the other in rooms, in `who`, or (for
the one who hid) in pages, and the hidden player is not told. At most 200 a user. **Ban** (`bans`, by the
lower-case login and the user id once known, so a rename stays banned) refuses sign-in (`#login_error=banned`,
"This account can't play online.") and the socket, ends every session and leaves out their entries; **kick**
ends sessions and the socket only. The owner runs `ban <login> [reason…]`, `unban <login>`, `kick <login>` and
`bans` as `docker compose exec online /devhouse-online …` (they need `DATABASE_URL` and `REDIS_URL`).

### Stage 1: presence (built)

Players in the same runtime room see each other as their custom characters with their GitHub login above
them, in `#9fe8ff`; anyone idle for `IDLE_MS` = 3 minutes (target), or whose tab is hidden, fades to half
opacity over 600 ms, and comes back over 200 ms when they act.

- **The game's seams**: `attach(scene)` at the end of `GameScene.create`; `overlay()` last in
  `InputHandler`'s overlay list (the open online overlay); `peers()` in `Occlusion`'s list of characters
  (pairs of `[character, label]`); a **Players** row before Sign Out in `MenuManager.forOnline` (twelve rows).
  `GameScene.feetDepth(sprite, rows)` is a method the peers use; `Character.slideTo(x, y, speedMultiplier)`
  takes the sender's pace; `CharacterCreator.injectMetadata` and `buildTextures` take a texture prefix.
- **`OnlineLive`** (`Live.js`): connects to `cfg.api` (`http` → `ws`) + `/v1/live` once the title, creator and
  intro are gone and a creation exists, never with `?stitch=0`; sends `hello`, then each frame `where(scene)`
  (the runtime room, the player's target cell through `localize`, the facing, `ms` = the step's duration while
  moving, `h` while on a train, a flight, a tram or a view ride or hidden) and `at` when any of it changed, so
  a step is sent the frame it starts and no game writer needs a hook. `away` on `visibilitychange`; `look`
  when the creation changes (checked once a second). Reconnects 1 s doubling to 30 s; `bye` `auth`, `banned`
  or `full` stops it, `replaced` and `kicked` wait for the tab to be shown again. No toast for a socket
  failure: play is unaffected, and an older backend just leaves presence off.
- **`OnlinePeers`** (`Peers.js`): a peer's look is checked (`cleanLook`: parts in `CharacterCreator.DONORS`,
  beard in `BEARDS` or none, colours `#rrggbb` or none; anything else is the default look) and built under
  `peer<id>` (ten textures, three metadata entries, three animations, all released when it goes), at most 2 a
  frame. The `Character` copies the player's room bounds (without them it clamps at cell 58). `place` (pure)
  reads the room through the renames, resolves it, and hides the peer when it is riding, in another room, off
  the room's boundary, or on a blocked cell that is not a seat; otherwise a placement, a gap over 3 cells or a
  hidden peer snaps, and a step is queued and walked with `slideTo` at the sender's pace (a queue past 3
  snaps to its end). At most 24 peers are drawn (target), the nearest, chosen again once a second.
- **`OnlinePlayers`** (`Players.js`): Menu → **Players**, an overlay like Character: `PLAYERS`, `3 online` or
  `not connected`, a row per player (`login · town`, through `Places.of`, players in this room first), then
  the hidden ones in grey; SPACE, ENTER or a tap hides or shows the row. Asked again every 5 s while open.

### Stage 2: the emote wheel (built)

A fresh SPACE or ENTER (touch A) with the player free opens the wheel (`OnlineSeam.call('action', scene)`;
a key still held from whatever just closed never does, #220). Two rings of eight: pictures (heart, wave,
ramen, beer, question, sleep, laugh, exclaim) drawn as 16x16 pixel grids in the file, and phrases in English
and Japanese (`kanpai` "Kanpai! 乾杯!", `follow` "Follow me ついてきて", `here` "Over here こっちこっち",
`hello` "Hello! こんにちは", `thanks` "Thanks! ありがとう", `go` "Let's go 行こう", `wait` "Wait for me
待って", `yum` "Delicious! おいしい!"). ←/→ choose, ↑/↓ change ring, SPACE sends, ESC closes; a tap on a slot
sends it. The bubble shows over the sender for everyone in the room for 3 s (target), one a second at most.
An entry can carry an `unlock` (an achievement or a shop item) for later. Server: `emote` relayed to the room.

### Stage 3: following (built)

Facing a peer (or on their cell), the wheel opens on a ring named by their login: **Follow** / **Stop
following** and **Hide**. The follower walks the leader's trail one cell behind (`OnlineFollow.step`), is
switched after them through doors, lifts, trains and flights (`leave` carries `to`), and is caught up when
more than 6 cells behind. A led player opens no door of their own (`scene.led`). It ends on a direction key,
Stop following, the leader's **Lose followers** (`shake`; that follower cannot follow them again for 10
minutes, target), a disconnect, a hide or a leader lost for 5 s. Server: `to` relayed as `from` within one `g`
and never across a hide.

### The async features: one table of entries per place

```sql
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
```

| Method and path | Answer |
|---|---|
| `PUT /v1/heard/{post}` | `{ count, last: [login] }`: records the caller once; `last` the 3 newest |
| `GET /v1/pages/{kind}/{place}?before&limit&also` | `{ total, entries: [{ id, login, at, choice }], signed }`, newest first, over `place` and up to 8 older keys in `also` |
| `PUT /v1/pages/{kind}/{place} { choice }` | `{ entry, total }`; one entry a user a place a UTC day (again: the choice changes); 429 past 50 a day |

Logins are read from `users` (a rename follows); entries of a banned user and of anyone the caller hides are
left out of every answer and count.

- **Stage 4, "X was here"**: talking to a dated blog NPC shows a plate under the dialogue, "14 players have
  heard this story · last: alice, bob, carol" (or "you are the first"), from `OnlineSeam.call('heard',
  post.id)` in `DialogueManager.updatePostCaption`.
- **Stage 5, the signature book**: a `devhouse-guestbook` book on a table in `DevhouseTokyo3F`,
  `DevhouseOsaka1F`, `DevhouseShiogama1F`, `DevhouseKita1F`, `DevhouseKanazawa1F` and `DevhouseFukuoka1F`
  (`generate_devhouses.py`; interaction kind `house-book`, group `social`; the palace's visitors' book is
  already `guestbook`). Bumped online it opens the house's book (`devhouse:<Name>`, every floor one book): two
  paper pages of `login · 3 Dec 2026 · stamp` lines, ←/→ to leaf back, SPACE to sign with one of the eight
  emote pictures or none. Offline the bump says a line.
- **Stage 6, ema**: the `shrine-in-ema` rack in every shrine hall opens a wall of wooden plaques
  (`shrine:<room key>`, older keys through `roomRenames` as `also=`), each a fixed wish (`travel` 旅行安全,
  `health` 健康祈願, `exam` 合格祈願, `bugs` バグ退散, `luck` 開運招福, `love` 良縁祈願, `business` 商売繁盛,
  `family` 家内安全, `peace` 世界平和, `together` また皆で旅行) with its login and date; hanging one costs ¥300
  (target).

### Stage 7: the stamp rally and swaps

One stamp for each of the stations and for 8 to 12 landmarks (`config.json` `rally.landmarks`), collected on
both sites by bumping a stamp stand (`station-stamp-stand` in the station rooms) or a landmark's fixture, once a
real day per place, so a return visit gives a duplicate. Kept in `gamev2_shop` `rally: { got, last }` (`got`
merged by the sum rule, `last` the later date); a second page of the Stamp Card shows the book. Rally stamps
pay no yen and do not count towards the store card's milestones. **Swapping** is online and face to face: the
peer ring's **Swap stamps**, a prompt, then a fixed screen where each offers one duplicate and both confirm;
mirrored confirmations make `trade.done` for both. Within one cell of each other; ESC, walking away or 60 s
cancels.

### Stage 8: gifts

The peer ring's **Give**: a food or drink from the bag with no sell price (so a gift cannot become yen) goes to
a player within one cell. The receiver gets it and a bubble "bailey gave you 🍙" over the giver; only after
their `gift.got` does the server tell the giver `gift.ok`, and the giver's bag loses it. 5 gifts given a UTC
day (target), counted by the server (`gifts:<uid>:<day>` in Redis). Gifts and swaps that arrive while a shop
list is open wait for it to close (`Online.busy`).

### Risks

- **The backend is pulled by the owner after the frontend deploys.** Until then the socket fails quietly and
  the HTTP features say they are unavailable. The owner's TLS proxy must pass WebSocket upgrades on
  `/v1/live`.
- **Swaps are not atomic** (one browser can miss `trade.done`); stamps only, no yen.
- **`who` shows every online player's town** to every signed-in player who is not hidden either way.
- **Trust**: positions, looks, swaps and gifts are claimed by clients; the receiving game validates what it
  draws, the server caps rates and gifts, and hide, kick and ban answer a nuisance.
