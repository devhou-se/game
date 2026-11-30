# Online: the plan for accounts and playing together (#543)

A player can take their yen, bag and character from a laptop to a phone. Later, two friends in Tokyo
can see each other walk down the street, stop for a greeting and go their separate ways.

A "see X" in the text names a section. The index identifies the topic file for sections elsewhere. [Game guide](../CLAUDE.md)

This is a plan. Section b describes the game today. **Fixed** means a later ticket must keep the decision.
A **target** is a name, number or detail that ticket may tune while keeping the behaviour. Each ticket
updates the topic docs to describe what it shipped and marks its part here done.

### a. The idea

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

### b. What is there today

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

### c. Rules for every ticket (fixed)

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

### d. Accounts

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

### e. Saves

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

### f. The server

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

### g. Presence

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

### h. What the player sees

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

### i. Safety and privacy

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

### j. Ticket order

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

### k. For the owner to confirm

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
