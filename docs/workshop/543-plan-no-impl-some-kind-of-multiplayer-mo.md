# Some kind of multiplayer mode: the plan (#543)

Checked against `master` at `a3d49c30`. Paths are under `gamev2/` unless they start with `docs/workshop` or
`server/`. Everything quoted was read from the code; nothing was built or run against a server.

## Context

#543: the owner wants "some kind of multiplayer": walk around with people, walk up to people. There is no
clear vision. A separate part: logins, to save money and character details. The owner can host a backend.

The owner's answers (30 Nov 2026), which this design follows:

1. **A document only.** Screenshots and mockups allowed, no prototype.
2. **Accounts and saved characters first, then seeing each other** ("prob b then a"). The sizing comment on
   the ticket has the order the other way round; the owner's answer wins.
3. **The backend is a Docker container** on the owner's server, ports can be opened, the technology is free.
4. **A small, cosy shared space** for members and friends, not an MMO.

This ticket writes `gamev2/docs/online.md` and one index row, and makes one mockup picture. No code, config
or map changes.

## Approach

**One small server that knows nothing about the world, and a game that plays exactly as today without it.**

- **The browser keeps deciding everything**: movement, collision, shops, dates. The server stores each
  account's saves as opaque JSON and passes position messages between players. It has no map, no item list
  and no dates, so a game deploy never needs a server deploy, and the static Firebase site stays as it is.
- **Accounts with no password and no email**: an account is made with a house code the owner hands out; each
  device holds its own token; a second device joins with a short one-time code shown on the first.
- **localStorage stays the working copy.** The server is a mirror other devices pull from; the game merges
  the two so that nothing earned is lost. Offline, or with the server down, the game is today's game.
- **Other players are drawn, not simulated**: they pass through everyone (an idle friend must not shut a
  shop door), are seen whatever game date each player is on, and greet with pictures, not typed text.
- **Off until switched on**, as #542's gate is: flags in a `config.online` block.

Close calls, each put to the owner in the plan's last section: house code against GitHub sign-in (GitHub
needs an OAuth app and leaves out friends without GitHub; it can be added to the same account table later);
an own server against Firebase Auth and Realtime Database (the project exists, but the owner offered a
server, and it would put a vendor SDK and security rules into a game that loads one CDN script).

## Changes

### 1. Add `gamev2/docs/online.md`

Title `# Online: the plan for accounts and playing together (#543)`, a two-line summary, the usual
`A "see X" in the text names a section...` line, then the convention paragraph of `progression.md`: this is a
plan, not what is built; **fixed** means a ticket may not change it; a **target** is the number or name the
plan was drawn with, which a ticket's own design may tune but not change in kind; each ticket rewrites the
topic docs for what it built and marks its part here done. Then sections a to k below. **The facts are
fixed; the wording is free.** Write it for a reader who has not seen this file. Do not use the path-like
words `repo-layout.test.js` rejects.

**a. The idea** - the Context (the owner's four answers) and the Approach above, in the plan's own words,
with this picture and the rejected alternatives:

```
browser (game.devhou.se, static, Firebase)            owner's server (one Docker container)
  localStorage saves  <-- merge -->  HTTPS  /v1/save      accounts, device tokens, link codes
  Account overlay      ----------->  HTTPS  /v1/accounts  saves: opaque JSON parts with a revision
  Peers (other players) <--------->  WSS    /v1/presence  relay: who is where, nothing kept
                                                          SQLite file on a volume
```

Rejected: a server that runs the world (authoritative movement means the map, collision and dates on the
server, and a server deploy with every map change); peer-to-peer WebRTC (still needs a server to introduce
the browsers, and a second kind of connection to debug); Firebase Auth and Realtime Database (above);
passwords or email links (a password store or a mail sender for a game whose save is a wallet of pretend yen).

**b. What is there today** (so a later ticket need not rediscover it):

- **No backend and no network code.** The site is static files on Firebase Hosting (`firebase.json`). Apart
  from loading its own files the game makes no request, so there are no timeouts, retries or offline states
  to reuse. `firebase.json` sets no content security policy. A page served over HTTPS may only open `https:`
  and `wss:` connections, so the server needs a hostname and a certificate.
- **The saves** are all in the browser, one device each:

  | Storage key | Holds | Written by | In the plan |
  |---|---|---|---|
  | `gamev2_shop` | wallet, bag, effects, energy, counters (`used`, `caught`), `stamps`, `hints`, `omikuji`, `guestbook`, `career`, `riding` (`v: 4`) | `Shop.save()`, on every change | part `shop` |
  | `gamev2_painted_tiles` | cells walked, per room | `AchievementManager.save()`, at most every 800 ms | part `painted` |
  | `gamev2_character`, `gamev2_custom_character` | who is played (a cast name or `custom`); the creation `{ name, parts, colors }` | `CharacterSelect.become`, `CharacterCreator.save` | part `character` |
  | `gamev2_journey` | #542's pass and who was met (not built yet) | #542 ticket 2 | part `journey` |
  | `gamev2_intro_seen`, `gamev2_creator_seen`, `gamev2_voice_muted`, `gamev2_debug_settings`, `gamev2_debug_flags` | this device's settings | their owners | stay on the device |

- **The painted save is the big one**: 33,904 reachable cells in 188 rooms (`play.js reach`), so up to about
  300 KB of JSON. The others are a few KB.
- **The owners read storage once.** `CharacterSelect.applySaved` and `CharacterCreator.applySaved` at the top
  of `GameScene.create()`, `AchievementManager` and `Shop` in their constructors. A save that arrives later
  needs them to read again (`Shop.load()` and `AchievementManager.load()` exist; the character is set at boot).
- **No position is saved.** Every boot starts the player beside the cast (`GameScene.startPosition` ->
  `Trips.startFor`). The date is in the URL, and Time Travel reloads the page (`setGameDate`), so a
  connection is dropped and made again on every date hop.
- **The default date is the same for everyone on one real day** (`Trips.defaultDate`), until #542's ticket 4
  makes it depend on each player's open regions. NPCs are placed by date and wander at random in each
  browser (`NPCManager.handleWander`), so no two browsers agree where an NPC stands.
- **A character** is one of the cast (a name in `CharacterSelect.available`) or a creation: a name of up to
  12 characters, typed into a DOM `<input>` (the game's only text entry; it may be Japanese), and parts and
  colours composed in the browser into ONE texture set, `custom_front` / `_back` / `_side`
  (`CharacterCreator.buildTextures`, `injectMetadata`).
- **Who is in a room** is `scene.player` and `rooms[currentRoom].npcs`. Those are what
  `CollisionSystem.checkCharacterCollision`, `GameScene.updateCharacterDepths`, `Occlusion.characters` and
  `NPCManager.updateLabels` go through. A step is `Character.startMovement(dx, dy, speedMultiplier)`, 200 ms
  a cell divided by the multiplier (sprint, drinks, the bicycle); `Character.slideTo` moves a character with
  no collision asked.
- **Rooms**: `roomManager.currentRoom` is the runtime room (a stitched city's key inside one);
  `roomManager.localize(x, y)` gives the district and its own cell, `resolve(room, x, y)` the way back, and
  `RoomManager.applyRoomSwap` is the one place the room changes.
- **Keys**: WASD / arrows, SPACE / ENTER, SHIFT, ESC, and nothing else. In the open world SPACE (the touch A
  button) does nothing today: everything starts with a bump. The Menu has eleven rows.

**c. Rules for everything below** (fixed):

1. **The game without the server is today's game.** No request holds the boot; every request has a time
   limit; a failure is silent apart from the Online screen's status line.
2. **The server knows nothing about the world.** It checks sizes and shapes, never meaning: room names are
   strings to it, saves are JSON it does not read.
3. **Nothing one player does changes another player's game or save.** No trading, no shared wallet, no
   scoreboard: so a save edited by its owner (possible today in localStorage) harms nobody, and the server
   need not police it.
4. **The server's address comes from `config.json` only.** A URL parameter can switch online off
   (`?online=0`) but never point the game elsewhere, and a token is only ever sent to the address that
   issued it (stored beside it).
5. **Flags**: with no `online` block, or `live` false, nothing below exists: no Menu row, no request. The
   Studio, the editor, `play.js` and the unit tests never go online.

**d. Accounts** (fixed in kind; names and numbers are targets):

- An account is a random id. It has **no user name, password or email**. The name other players see is the
  name of the character being played.
- **Making one**: Menu -> Online -> `make an account`, and the house code typed into a DOM input built as
  the creator's name box is (`CharacterCreator.createNameInput`: it keeps typed keys from Phaser and follows
  `UIScale`). The house code is one value in the server's environment; the owner hands it out. With it
  unset, anyone may make an account.
- **A device token**: 32 random bytes, kept in `localStorage.gamev2_account`
  (`{ v: 1, url, account, token, revs: { part: n }, dirty: { part: 1 } }`: the revision each part last
  agreed with the server at, and which parts changed since), sent as `Authorization: Bearer`. The server
  keeps only its SHA-256.
- **A second device**: on a signed-in device `add a device` shows a code (8 characters, no look-alike
  letters, 10 minutes, one use); on the new device `I have a code` takes it and gets a token of its own.
- **Sign out** drops this device's token and leaves the saves on the device. **Delete account** removes the
  account, its saves and every token from the server.
- **All devices lost**: the owner can make a link code from the server's command line. There is no other
  recovery. Say so on the screen that shows the first code.
- Signing in or joining reloads the page (as Time Travel does, with `gamev2_skip_title`), so the owners in b
  read the merged saves.

**e. Saves** (fixed: what syncs, that merging happens in the game, that nothing earned is lost; the field
rules are targets):

- A save is **parts**: `shop`, `painted`, `character`, `journey`. Each has a revision on the server. The
  server takes any part name of lower-case letters (so a new save key needs no server change), up to eight
  parts, 512 KB each.
- **Pull**: `GET /v1/save` is sent as the page starts. If the answer lands before `GameScene.create()` reads
  the saves (the assets take longer than one small request), it is merged into localStorage and nothing else
  changes. If it lands later it is merged into storage and `Shop` and `AchievementManager` read again; a
  character from another device waits for the next boot.
- **Push**: a part that changed is sent a few seconds later (`shop`, `character`, `journey`: target 5 s;
  `painted`: target 30 s), and the small parts again as the page is hidden. Browsers cap a request sent while
  a page closes at 64 KB, so `painted` is not sent then; it is still on the device and goes next time.
- **A stale push**: `PUT /v1/save/<part>` carries the revision it was based on. If the server has moved on it
  answers 409 with its copy; the game merges and sends again.
- **Merge**, in the game (it knows the catalogue and `roomRenames`; the server does not), pure functions:

  | Part | Field | Rule |
  |---|---|---|
  | `painted` | every room | union of the cells, after `AchievementManager.applyRenames` |
  | `shop` | `used`, `caught` | the larger count per id |
  | `shop` | `stamps`, `hints` | union (`stamps` after `Stamps.renamed`) |
  | `shop` | `career.jobs` | per job, the larger of `merged`, `shifts`, `earned`; `job` from the device |
  | `shop` | `guestbook`, `omikuji` | the later `date`; the larger `n` |
  | `shop` | `money`, `items`, `energy` | the larger (a merge never takes away; see the soft spots) |
  | `shop` | `effects` | per slot, the later `until` |
  | `shop` | `riding`, unknown fields | the device's |
  | `character` | all | the account's copy when the device has just joined; else the device's (it is the one being played) |
  | `journey` | all | union and maximum, `settled` included (as `progression.md` h promises) |

  A merge happens only when both copies changed since they last agreed. A device with no changes takes the
  server's copy whole, so money spent on one device is spent on the other.
- The merge works on the blobs as the owners load them (`Shop.load`'s tolerance of old shapes), and a merged
  blob must load unchanged.

**f. The server** (fixed: one container, one volume, no game rules; the rest are targets):

- **`server/` at the repository root**, not under `gamev2/`: the deploy publishes all of `gamev2/`, and both
  workflows trigger on `gamev2/**`.
- **Node 24** (what the Checks workflow and the tools already use), the built-in `http` and `node:sqlite`,
  and one dependency, `ws`. One process, one port, one SQLite file on a volume.
- **Tables**: `accounts (id, created, seen)`, `devices (token_hash, account, created, seen)`,
  `saves (account, part, rev, data)`, `link_codes (code, account, expires)`.
- **HTTP**, JSON, under `/v1`: `POST /accounts { invite }`, `POST /link`, `POST /link/claim { code }`,
  `POST /signout`, `DELETE /account`, `GET /save`, `PUT /save/<part> { base, data }`, `GET /health`
  (`{ v, features }`, so a newer game can tell what an older server lacks).
- **Limits**: allowed origins from the environment (CORS, and the WebSocket `Origin`); body sizes as in e;
  attempts at the house code and at link codes limited per address; no address stored.
- **Environment**: `PORT`, `DATA_DIR`, `ORIGINS`, `INVITE_CODE`, `MAX_PLAYERS`.
- **Shipping**: `server/Dockerfile`, a `compose.yaml` example with the volume and a Caddy container in front
  for the certificate, and a `README.md` for the owner (run, update, back up the one file, make a link code).
  An image built by a workflow on pushes to `server/**` and published to the GitHub container registry.
- **Tests**: `node --test` in `server/`, added to the Checks workflow with `server/**` in its paths.

**g. Presence** (fixed in kind; numbers and names are targets):

- **Who**: signed-in players, once the title, creator and intro are out of the way. One connection an
  account: a second tab takes over and the first stops. At most `MAX_PLAYERS` (32) at once.
- **Not by date.** A player is shown wherever they stand, whatever date either player is on: the map is the
  same on every date, and after #542 two players rarely share a default date.
- **Messages** (JSON, under 1 KB, at most 20 a second from one player):

  | From | Message | Meaning |
  |---|---|---|
  | game | `hello { v, token, build, look, at }` | first, within 5 s |
  | game | `at { g, room, x, y, f, ms }` | a step begun or a room entered: `g` the group (the runtime room), `room, x, y` the district's own cell, `f` the facing, `ms` the step's length (0: placed, not walked) |
  | game | `look { name, cast }` or `{ name, parts, colors }` | the character changed |
  | game | `emote { id }`, `away { on }` | a greeting; the tab hidden |
  | server | `welcome { id, peers }`, `join`, `leave`, `at`, `look`, `emote`, `away` (each with the sender's `id`) | the same, passed on |

  The server passes `at` to the players in the same `g`, and everything else, and any `at` that changes `g`
  or `room`, to all (that is what the list of who is online reads). A player who drops is kept for 5 s
  before `leave`, so a Time Travel reload is a jump, not a goodbye.
- **Sending**: the cell the player is heading for, when a step starts (`Character.startMovement`); the room
  in `RoomManager.applyRoomSwap`; anything else that moves the player (a tram, a seat slide) by the same
  watch on the player's cell that paints tiles in `GameScene.update`. Nothing during a train ride or a flight.
  Coordinates are district-local (`roomManager.localize`), as everything authored is. Presence is off under
  `?stitch=0`.
- **Drawing**: a `Character` each, in a list of their own and **not in `room.npcs`**, so nothing treats them
  as NPCs: they do not wander, are not talked to, and **never block** (`checkCharacterCollision` does not
  see them). Moved with `slideTo` at the sender's `ms`; more than three cells behind, placed. Given the same
  feet depth as everyone (`updateCharacterDepths`), tested by `Occlusion`, labelled in the NPC label's style
  in a colour of their own (target `#9fe8ff`; NPCs are white, the player's own name is `#ffe97f`), through
  `JapaneseFont.fit`, hidden with the other labels during a dialogue.
- **Looks**: a cast look uses that sprite set. A creation is composed on arrival into a texture set of its
  own (`buildTextures` and `injectMetadata` take a key prefix instead of writing `custom_`), and removed on
  `leave`. What arrives is checked as `CharacterCreator.load` checks a saved creation (known donors, beard,
  six-digit colours, a name of at most 12 characters with control characters removed); a look that fails is
  drawn as the default sprite with no name.
- **Never trusted**: a player in a room this game does not have, or on a cell nobody can stand on here
  (blocked and not a seat), is not drawn. That also covers two browsers on different builds after a map change.
- **Why they pass through**: an idle player on the one cell in front of a door would shut the shop for
  everyone (#184 was an NPC doing that); a position is always a little old; and NPCs are not shared, so a
  solid player could be standing inside somebody's NPC anyway.
- **Not shown in the first version**: sitting, the bicycle, fishing, riding. A player on a seat's cell is
  drawn standing on it.

**h. What the player sees** (fixed in kind; strings are targets, all through `Hints.text`):

- **One new Menu row, `Online`**, an overlay in the list idiom (arrows, SPACE / ENTER, ESC, rows that can be
  tapped), registered in `InputHandler`'s overlay list:

  ```
  ONLINE                                   ONLINE
  not signed in                            signed in · saved 12s ago
  > make an account                        Mika      Osaka
    I have a code                          Tom       Tokyo · away
  saves stay on this device                > add a device
                                             visible to others: ON
                                             sign out
  ```

  Signed in, it lists who is online and the town each is in (`Places.of`), then the rows. No HUD element
  (the bar is measured to the pixel by `layoutHUD`).
- **In the world**: other players walking, each under their name. A toast through the shop's `notices` queue
  when someone arrives in the room (not for each step, not on a reload inside the 5 s).
- **Walking up to someone**: SPACE (the A button) in the open world, while online, opens a short row of
  greetings drawn as pictures (a wave, a bow, a heart, a beer; drawn in code as `ItemIcons` are). The one
  chosen shows over the player's head for three seconds, in every browser in the room. No typed chat: no
  free keys, and nothing to moderate. SPACE held as an overlay closes must not open it (the #220 rule).
- **Away**: a player whose tab is hidden is drawn at part strength.
- **The Map** is not changed in the first version (its label layout is held by many tests); the town names
  in the Online list do that job.
- **Debug**: a server address for local work can be set in the debug settings, and is honoured only when the
  page itself is on `localhost`.

**i. Safety and privacy** (fixed):

- The server stores an account id, token hashes, the save parts and two timestamps. No name, email, address
  or position is stored; presence is kept in memory only.
- Names and looks from other players are data: checked on arrival, drawn on the canvas, never put in the page
  as HTML.
- The house code is the gate on who can appear in someone else's game. The owner can change it and can
  delete an account from the command line.
- `visible to others: OFF` keeps the saves syncing and sends no presence.
- The browser regression never reaches the real server: `tools/browser/browser.js` refuses requests to the
  configured address unless a scenario has started its own local server and routed `config.json` to it.

**j. Tickets**, in order. All are code only (no room, palette, `tiled/` or `devhouse.world` edit). File and
function names are targets. None is built or filed yet.

1. **Server: accounts and saves.** `server/` as in f, without presence. No game change.
2. **Game: the merge, pure.** `src/utils/Online.js` (in the script list of `index.html` and the load list
   of `tools/test_game.js`): parts and their storage keys, the merge rules of e, reading `config.online` and `?online=0`.
   `config.online = { live: false, presence: false, url: "" }`. `tools/tests/online.test.js`: merging a copy
   with itself changes nothing; either order gives the same counters, cells and stamps; none is ever lost;
   a renamed room's cells and stamps land under the new key; a merged `shop` blob loads through `Shop.load`
   unchanged. Nothing a player sees.
3. **Game: the Online screen and syncing.** The overlay of h (accounts only), `gamev2_account`, pull, push
   and the 409 path of e. Browser regression against a server the scenario starts from `server/` on a free
   port with a scratch data folder, `config.json` routed to it: two browser contexts as two devices, yen
   spent on one is spent on the other after a reload. `live` stays false on `master`.
4. **Switch saves on.** Needs the owner: the container running and its hostname. Sets `url` and `live`, and
   whoever merges watches. `blocked-external` until `GET /v1/health` answers.
5. **Server: presence.** The WebSocket relay of g: groups, the caps, the 5 s, one connection an account.
   Tests with two `ws` clients.
6. **Game: seeing each other.** `src/Peers.js`: the socket and reconnecting (1 s doubling to 30 s), the send
   hooks, drawing, looks, the checks of g. Browser regression with two contexts in one room: a step on one
   is a step on the other; a player on a blocked cell is not drawn; neither blocks the other. Behind
   `presence`, switched on in the same ticket once the regression holds on desktop and a phone size: the
   socket is only opened when `GET /v1/health` lists `presence`, so the flag is safe before the owner has
   updated the container.
7. **Game: who is online.** The list and `visible to others` in the Online screen, the arrival toast.
8. **Game: greetings and away.** SPACE in the world, the pictures, the bubble, the dimmed player.

Tickets 3, 6, 7 and 8 change what a player sees and need a browser (under Workshop: the
`workshop/needs:browser` label).

Not planned, each a ticket of its own if the owner wants it: typed chat; players who block; gifts or trading
(breaks rule c3); a mini-game against another player (the drinking table is the obvious one); poses on
seats, bicycles and trains; marks on the Map; GitHub sign-in.

**k. For the owner to confirm** - the plan's recommendation in each case; a different answer changes only
the part named. 1 to 3 before ticket 1, the rest before ticket 5.

1. **Signing in**: a house code and device codes, no password or email (recommended), or GitHub sign-in
   (an OAuth app to register; friends need GitHub). Changes d.
2. **Who can make an account**: holders of the house code (recommended), or anyone. One environment value.
3. **The hostname and the certificate**: a name under `devhou.se` pointed at the server, with Caddy in the
   compose file getting the certificate (recommended), or the owner's own proxy. Without one of them a
   browser will not connect from the HTTPS site.
4. **Other players pass through** (recommended), or block like NPCs. Changes g and the door problem.
5. **Seen across game dates** (recommended), or only by players on the same date.
6. **Greetings as pictures, no typed chat** (recommended).
7. **How the server is updated**: an image built by a workflow, pulled by the owner (recommended), or built
   on the server from a checkout.
8. **32 players at once**, and the names `Online`, `house code`.

Known soft spots, for the tickets that build it:

- **Read, not built.** The hook points, sizes and limits were read from the code; none was run.
- **"The larger wallet" can undo a purchase**, and only when two devices both played without syncing in
  between. Accepted so that a merge never takes yen away; ticket 2 may choose the copy changed last instead.
- **A late pull meets a running game**: `Shop` and `AchievementManager` must read again without disturbing
  an open shop list or a toast. Ticket 3 designs it; the fallback is to apply a late pull on the next boot.
- **`painted` at 300 KB** is sent whole. If that is slow on a phone, ticket 3 sends it a room at a time.
- **Per-player textures**: ten 64 px frames a creation. Fine at 32 players; ticket 6 measures a phone.
- **A modified game can appear anywhere or send nonsense.** The house code and the checks in g are the
  defence; the server does not know the map and cannot check a position.
- **Members' names can be taken**: typing "Bailey" in the creator plays as Bailey (the Easter egg), so a
  player can look like a member. Accepted inside a house-code circle; GitHub sign-in would be the fix.
- **`node:sqlite`** is still marked as under development in Node 24. Ticket 1 may take `better-sqlite3`.

### 2. `gamev2/CLAUDE.md`

One row in the index table, after `progression.md`:
`online.md` | The plan for accounts and playing together (#543): the server, accounts with no password, how
saves sync and merge, seeing other players, ticket order | any work on a save key, the Menu, a network
request, or drawing another character.

### 3. One mockup picture, `/work/media/543-presence-mockup.png`

Not committed; `online.md` says "a mockup is attached to #543". Made offline with a throwaway script (not
committed), no browser:

1. From `gamev2/`: `node tools/play.js render Tokyo /tmp/tokyo.png` (64 px a cell).
2. With Pillow: crop cells x 22..36, y 33..42 (960x640, the game's view around the Tokyo start, cell 29,38).
3. Paste 64x64 frames from `assets/sprites/` at `cell * 64`: `james_front_frame_0` at (29,38),
   `julia_side_frame_0` at (31,38), `dylan_back_frame_0` at (30,40), `damian_front_frame_0` at (25,36).
   All four cells are walkable (`play.js look`); if a sprite file is missing use another cast frame.
4. A name label over each, in the game's label style: `fonts/PixelOperatorMono-Bold.ttf` 16 px on a black
   box, bottom centre at (`x * 64 + 32`, `y * 64 - 5`). `you` in `#ffe97f`; the others `Mika`, `Tom`, `Aki`
   in `#9fe8ff` (made-up names: not members).
5. Over `Mika`'s label a white 28x24 bubble with a small red pixel heart: the greeting.
6. Open the result with the Read tool and check the sprites stand on the pavement and the labels read. List
   it in `media` with a caption saying it is a mockup composed from a render, that nothing is built, and
   what the three label colours and the bubble mean.

## Data and interfaces

None in this ticket. The plan fixes, for later tickets, the `config.json` block
`"online": { "live": false, "presence": false, "url": "" }`, the `gamev2_account` blob in d, the save parts
and merge rules in e, the HTTP paths in f and the presence messages in g. All names in them are targets.

## Tests

Docs only. From `gamev2/`, once: `node tools/test_game.js` (`repo-layout.test.js` reads every `.md` under
`gamev2/`). No browser run: nothing a player sees changes. By hand:

- `online.md` has sections a to k. Every key `grep -rhoE "gamev2_[a-z_]+" src | sort -u` finds is in the
  storage-key table, bar the two session keys (`gamev2_skip_title`, `gamev2_rotate_prompt`) and the download
  name `gamev2_debug_flags_`; `gamev2_journey` is in the table and not yet in the code. The merge table has
  a rule for every field `Shop.save()` writes.
- The `CLAUDE.md` row is in the table, after `progression.md`.
- The mockup was looked at, and is in `/work/media/` and in the result's `media` list.
- `git status` shows only `gamev2/docs/online.md` and `gamev2/CLAUDE.md` changed.

## Risks and open questions

- **The eight owner questions in k.** None blocks writing the plan. 1 to 3 decide what ticket 1 builds, and
  3 (a hostname and a certificate) is the one thing only the owner can supply.
- **The plan is long for a small feature.** It is two features (saves, presence) and a server; the tickets
  are cut so that 1 to 4 can ship and stop there.
- **Nothing was run.** Pull timing against `create()`, the 64 KB limit on a closing page and
  `node:sqlite` are stated from how browsers and Node are documented, not from a test here.
- **#542 is not built.** `journey` is listed as a part so its ticket 2 need not come back here; if #542
  changes its blob, only the last row of the merge table moves.
- **Mockup fidelity**: a composed picture, not the game. If the Implementation run has no Pillow, it says so
  and ships the document without the picture.
