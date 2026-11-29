# #464 Office floor rooms in every lobby tower, the lift to reach them, and the reachability test

## Context

`gamev2/tools/generate_houses.py` builds one lobby per tower (`Lobby<Town><n>`, 24 of them in nine towns) and,
since #463, can build an office floor in memory (`OFFICE`, `build_office`, `--office`): desks with a computer, an
office chair (a seat, #462) in front of each, a lift on the back wall whose two door cells are the only way out.
No office floor is in the world, and nothing leads up from a lobby: both lobby lifts are solid wall pieces that
are bumped for the job (`Career.check`).

Wanted: every tower has one office floor above its lobby, in `config.json` and `tiled/`, built by the generator;
you walk into a lobby lift and are on the office floor, walk into the office's lift and are back; a test holds
that for every tower. #452 (floor picker) and #454 (the computer starts the shift) build on these rooms and are
not part of this.

## Approach

**One office floor per tower, built with its lobby.** `apply(cfg, host, 'lobby')` builds, for every lobby it
builds, the room `Office<Town><n>` (the lobby's key with `Lobby` replaced), named as the lobby is
(`Lobby · Fukuoka 2` -> `Office · Fukuoka 2`), marked `office: {host, lobby, floor: 2}`. No new kind, no new
command: `generate_houses.py --lobbies [<Town>]` and the no-argument run that `check_generators.py` makes rebuild
both. A tower that is skipped or gone loses both rooms and both maps. One floor only: a walked-into lift has one
destination; more floors need #452's picker.

**The lobby's left-hand lift is the way up** (changed in review, see Review 1). `LOBBY`'s wall is
`pLlpLlppDpp`: lifts on floor columns 1-2 and 4-5. The lift at column 1 (`LOBBY['up'] = 1`) is built the way
`build_office` builds its own: the sprite stays where it is, only its top row is solid, and its lower row is two
hidden exit cells into the office. It is the same shaft as the office's lift (`OFFICE['lift']` becomes 1, and
both rooms share `LX, LY, LW, LH`), so every cell below has the same coordinates in both rooms. The right lift,
on the street door's column, is unchanged: solid, bumped, the job's - so a key held from the street still ends
against the job's lift as today, and never skips the lobby. (#463's `office()` already sends its floor down to
the lobby's first lift.)

```
room x      4  5  6  7  8  9 10 11 12 13 14
y=2,3       p  L  l  p  L  l  p  p  D  p  p     lobby wall (office: all p but the lift at 5-6)
               ^^^^^                            (5,3) (6,3): the lift's doors, hidden exits, entered going north
y=4         P  .  .  A  .  .  .  .  .  .  P     A = (7,4): where you step out of either door, in both rooms
                                                (9,9): above the street mat; Up from there bumps the job's lift at (9,3)
```

**You step out beside the doors, not in front of them** (the Devhouses' held-key rule, `generate_devhouses.py`:
a room change does not let go of a held key, so the step that took you through an exit is taken again from the
arrival cell and must not land on another exit). Both lifts are on a north wall and entered going north, so an
arrival in front of the doors would ride straight back for as long as Up is held. Both door cells lead to
`(7,4)` of the other room, floor column `up + 2`: free floor in both layouts, under plain panelling, which says
nothing when bumped. (Column `up - 1`, the other side, is a palm in both layouts.) `build_office`'s own returned
arrival cell (in front of its lift) is not used for wiring.

**The office's back wall is inside its outline** (Review 2). On a landscape phone (844x390, measured: a view
480 px tall, the HUD bar over the top 34 px) a room of up to 7 rows is held with its floor's top under the bar,
so the rows above it are off screen: today's lobby shows none of its back wall, neither lift
(`/work/media/464-review-lobby-844x390.png`), and the office, 7 rows with its lift's doors, would show only the
lower half of its only way out. `build_office` passes `view=True` to `back_wall` (the 7-Eleven's fix, #221): its
outline is 8 rows and the camera follows the player, so the lift comes on screen as you walk up to it. The
lobby's outline is 8 rows anyway once the lift's doors are in it, so it follows too, and its lifts come on screen
for the first time on that phone. Both rooms are 11 columns, wider than that view's 640 px, so they already
scroll sideways there.

**`RoomManager.liftFor` answers for the tower's lift, and only a deck's lift plays the ride.** `liftFor` reads
the `office` marker (the lobby is floor 1 of its tower): `'up'` to a higher floor of the same tower, `'down'`
to a lower one. The ride with a view (`ViewRide.lift`, Fukuoka's glass lift and its `123 m` counter) must not
play for an office, so `checkTransporter` asks a second static, `RoomManager.liftView`, true only when one end
is a `deck`. An office lift is a door like any other: the ordinary fade. `WorldModel.step` then reports
`lift: 'up' | 'down'` for it and `play.js` prints `(the lift goes up)` with no further change.

Not changed, on purpose: `Interactions.js` (the `lift` rule still matches the sprite; the way-up lift and the
office's lift cannot be bumped: their solid top row's only neighbours are wall and their own exit cells), `Career.js`, `Seats.js` (the
chair's row is there since #462), `HUD_KINDS` (an office's short HUD name is its first part, `Office`, 6
characters: it counts down on both phones and `hud-phone-layout.test.js`'s lists stay as they are), the towns
(the lobby's arrival cell and street doors do not move), `devhouse.world` and `assets/map` (interiors are in
neither), the palette (`office-desk-computer_0_0` and `office-chair_0_0` are in it since #462).

## Changes

All paths under `gamev2/`.

### `tools/roomgen.py`
- `OFFICE_PREFIX = 'Office'` beside `LOBBY_PREFIX`, with a comment: `rooms.Office<Town><n>`, the floor up the
  tower of `Lobby<Town><n>`; reached by the lift only, so no town door and no `OWNED_DOORS` row.

### `tools/generate_houses.py`
- `LOBBY` gains `up=1`; the legend says it is the lift walked into, and the other (on the door's column) is
  the job's. `OFFICE['lift']` becomes 1.
- `lift_exit(lift)`: `(LX + lift + 2, LY)`, the one cell both doors lead to, with the held-key reason in its
  docstring. Module-level asserts: `LOBBY['up'] == OFFICE['lift']`, `LOBBY['wall'][up] == 'L'`,
  `LOBBY['up'] + 1 != LOBBY['door']` and `LOBBY['up'] != LOBBY['door']` (a key held from the street must not reach
  the doors), and for both layouts the floor character at row 0 of column `up + 2` is `.` and the wall
  character above it is `p`.
- `build_lobby(name, host, front, office)`: `office` is the office room's key. The back wall skips the piece at
  column `LOBBY['up']` and places it as `build_office` does (`it.prop('lobby-lift_0_0', up, -2, 2, 1)`). The
  street mat's `doorway` stays the first call (callers read `transporters[0]` as the mat: `lobbies.test.js`,
  `career.test.js`, `regress.js`); after it, `it.doorway(up, office, lift_exit(up), n=2, fy=-1, inward=1)`.
  Still returns the arrival cell above the mat.
- `build_office`: `back_wall(..., 2, view=True)` (the lift's two columns are not wall pieces, so the outline
  has a notch over the lift's top; it is solid either way). Docstring: `host` is the lobby's key and `front` the
  cell you step out on.
- `apply`, kind `lobby`: `upstairs = rg.OFFICE_PREFIX + h['key'][len(prefix):]`; build the lobby with it; build
  `build_office('Office' + h['name'][len(K['label']):], h['key'], lift_exit(LOBBY['up']), LOBBY['up'])`, set
  its `office` marker, store it under `upstairs`. Append both keys to `built` (lobby, then office) and print a
  second line: `built    OfficeOsaka1 "Office · Osaka" - floor 2 of LobbyOsaka1`. `stale` also takes every room
  whose `office.host` is this host and whose key is not in `built`, so `rg.drop_stale` prints `removed` for it
  and `save_config` deletes its map. Kinds `house` and `shop` do not look at `office` rooms.
- `office(cfg)` / `--office`: build with the same arguments as `apply` (same output keys).
- Module docstring: "AN OFFICE FLOOR" says every tower has one and how the lift is wired; the run instructions
  list the `Office` rooms with the `Lobby` rooms.

### `config.json`, `tiled/` (generated; do not hand-edit)
From `gamev2/`:
```
python3 tools/generate_houses.py --lobbies
python3 tools/config_to_tiled.py <the 48 room keys the run prints>
node tools/play.js lint <the same 48>
```
- Rebuilt, 24: `LobbyFukuoka1-4`, `LobbyKanazawa1-2`, `LobbyMarket1`, `LobbyOsaka1`, `LobbyPalace1-2`,
  `LobbySanFranbourne1`, `LobbySapporo1-3`, `LobbySendai1`, `LobbyShinjuku1-9`. Each loses the colliders on
  `(5,3)` and `(6,3)`, gains two transporters after the mat, and its boundary takes in those two cells. Tile
  layers other than `Colliders` are identical to today's.
- New, 24: `Office…` with the same suffixes, and `tiled/office….tmj` for each.
- The nine towns must come out byte-identical; `git diff --stat` should show only the 24 lobby maps, 24 new
  maps and `config.json`.

### `src/systems/RoomManager.js`
- `static floorOf(configRooms, key)`: `{ lobby, floor }` - `{ lobby: room.office.lobby, floor: room.office.floor }`
  for an office floor, `{ lobby: key, floor: 1 }` for a room with `lobby`, else `null`.
- `liftFor`: after the two `deck` lines, `a = floorOf(from)`, `b = floorOf(to)`; when both exist, share a
  `lobby` and differ in `floor`, return `'up'` if `b.floor > a.floor` else `'down'`. Doc comment updated.
- `static liftView(configRooms, from, to)`: true when `rooms[to]` or `rooms[from]` carries `deck`.
- `checkTransporter`: keep the `liftFor(this.scene.config.rooms, this.currentRoom, trans.targetRoom)` call text
  (`views.test.js` reads it) and ride only when
  `dir && this.scene.viewRide && RoomManager.liftView(this.scene.config.rooms, this.currentRoom, trans.targetRoom)`;
  otherwise fall through to `switchRoom`.

### `tools/world-model.js`
- `lint`: `homely` also takes `roomConfig.office` (an office is held to `house-sealed-floor` and
  `flavour-no-front`, as a lobby is). Comments at `step()` and `lint` say a tower's office lift is a lift too.

### Tests (details under Tests)
`tools/tests/office-floor.test.js` (new tests), `lobbies.test.js`, `stale-interiors.test.js`, `views.test.js`,
`seats.test.js`, `career.test.js`.

### Docs
- `docs/landmarks-and-towns.md`, "Tower lobbies": the lobby bullet (the left lift is walked into and goes up,
  the right one, on the door's column, is the job's), the office bullet (in every tower: key, name, marker, the shared shaft, where you
  step out and why, pruned with its lobby); "Fukuoka Tower's deck", "The door is a lift": `liftFor` also answers
  for a tower's office lift, `liftView` decides the ride.
- `docs/tools-play-test-studio.md` (the lift paragraph), `docs/shop-and-economy.md` "Career" (the job's lift is
  the right one), `docs/hud-input-touch.md` (a line under the 7-Eleven's: the lobby and office outlines are 8 rows
  so a landscape phone follows the player and shows the lifts).

## Data and interfaces

- Room marker, new: `rooms.Office<Town><n>.office = { "host": "<town room>", "lobby": "Lobby<Town><n>", "floor": 2 }`.
  Also `interior: true`, `shopEnabled: false`, `npcs: []`, name `Office · <town name>[ <n>]`.
  Transporters: `(5,3) -> lobby (7,4)`, `(6,3) -> lobby (7,4)`, hidden. Boundary rows 2-9 (the back wall in it).
- `rooms.Lobby<Town><n>`: marker unchanged. Transporters: `[0]` the mat as now, then
  `(5,3) -> office (7,4)`, `(6,3) -> office (7,4)`, hidden. Boundary rows 3-10.
- `RoomManager.floorOf`, `RoomManager.liftView`: new statics. `RoomManager.liftFor`: same signature, more doors
  answer.
- No palette, `spriteMetadata`, `cities`, `places` or `devhouse.world` change. No new CLI flag.

## Tests

Add to `tools/tests/office-floor.test.js` (fix its header: the floors are in the world now):

1. **Every tower has its office floor.** For every room with `lobby`: `Office` + its suffix exists, its `office`
   marker is `{ host: lobby.host, lobby: <lobby key>, floor: 2 }`, its name is the lobby's with `Office`,
   `interior === true`, `shopEnabled === false`, `npcs` empty, `tiled/<key lower-cased>.tmj` exists (the maps
   are lower-case: `tiled/officeosaka1.tmj`). The rooms with `office`
   are exactly those (24). No room without `lobby` has a transporter into an office. All office rooms have
   identical `layers`.
2. **Every desk has one chair and one computer.** In each office's `Collidables`: every
   `office-desk-computer_0_0` (the computer is that sprite) has an `office-chair_0_0` on the cell below and no
   other chair beside or above it; every chair has a desk on the cell above; counts are equal and at least 6;
   nothing is on `Tops` or `Other`.
3. **The lift goes up and back, and every chair can be sat on** (`worldWith(false)`). Per lobby:
   `transporters[0]` is still the mat; the other two target the office and each stands on the lower row of a
   `lobby-lift_0_0` (the sprite is on `(x, y-1)` or `(x-1, y-1)`); `liftFor(config.rooms, lobby, office)` is
   `'up'`, the reverse `'down'`, `liftView` false both ways. `world.enter` above the mat; the cell under each
   lift door is in `world.reachable()`; from it `world.step('n')` returns
   `transported: { from: lobby, to: office, lift: 'up' }` and `world.here()` is the transporter's target. From
   above the mat, the straight walk north ends in a bump on the job's lift (`interactionAt` kind `lift`), not in a
   room change: a key held from the street never skips the lobby. In the
   office: every chair has a cell beside or below it in `reachable()` from which `world.canSit` is true, and
   `world.seatAt` on it is a `chair` facing `up`; a step north onto each office lift door is transported
   `lift: 'down'` to the lobby cell it names. `world.lint` of both rooms is `[{},{}]`.
4. **The held-key rule.** For every exit of every lobby and office, and each direction it can be entered from
   (`devhouse.test.js`'s `bounces` is the model): the same step from the arrival cell lands on no exit; for the
   four lift exits it does not move at all and `world.interactionAt` of the bumped cell is null.
   Also: each office's `boundary` reaches row 2 (the wall is in its outline), and
   `RoomManager.heldRows(contentRows, 480, 34.4)` is null for a lobby and for an office (the landscape phone's
   measured view: neither is held with its lifts off screen) - computed from the boundary in the test, no browser.
5. **`liftFor` / `floorOf` / `liftView` on made-up rooms**: lobby -> office up, back down, floor 2 -> floor 3 up,
   another tower's lobby -> this office null, town -> lobby null, a `deck` pair unchanged and the only pair with
   a view; `null` and `{}` rooms.

Update:
- `lobbies.test.js`: a lobby has three transporters and `[0]` is the mat (was: exactly one); the dry run of the
  eight towns writes `46 interior(s)` (was 23); in the skip test the two sealed Fukuoka towers lose
  `OfficeFukuoka1` / `2` as well, and `OfficeFukuoka3` / `4` equal the original like their lobbies.
- `stale-interiors.test.js`, the tower test: the rooms that go are the lobby and its office.
- `views.test.js`, the list of every lift in the world: the pairs with `liftView` are the deck's four as now;
  every other pair is a lobby and its office. Add the source check that `checkTransporter` asks `liftView`.
- `seats.test.js`: `UNPLACED` is empty (the office chair is placed).
- `career.test.js`, "in every lobby the desk and both lifts are the job": both lift sprites still answer kind
  `lift` (the rule matches the sprite), but rename it and add, strictly, that only the right lift can be bumped
  from a cell the player can stand on (the left one's doors are exits), and that `kinds['career/lift'][0]`'s
  description is still the job's.
- `office-floor.test.js`'s #463 tests read `layout.lift`, so `OFFICE['lift'] = 1` needs no change there; check
  its boundary assertions, if any, against the wall now being in the outline.
- Anything else the full run names; fix the assertion strictly, do not loosen it.

Run, from `gamev2/`: while working `node tools/test_game.js office lobbies stale views seats career`;
once before committing `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py` (the image has Pillow), `python3 tools/sync_cities.py --check`, and
`node tools/browser/regress.js` (its career, lobby, seat and tower-lift checks must stay green unchanged;
`tools/browser/README.md` for a slow machine). No new regress scene.

In a browser (`node tools/browser/serve.js start`, a script on `tools/browser/browser.js`, `serve.js stop` at
the end), with real keys at desktop size and with the d-pad at 844x390 (`?touch=1`), screenshots to
`/work/media/` and looked at: from above the mat of `LobbyOsaka1` `(9,9)` hold Up: it ends against the right
(job's) lift at `(9,4)` with the pass toast, as today. Down to `(9,5)`, Left x3 to `(6,5)`, then hold Up: into the
left lift at `(6,3)`, a fade (no ride picture), `OfficeOsaka1` at `(7,4)`, and the held key does not take you
back down. Right, Down, Down, Left: seated on the chair at `(7,6)` facing the desk, its back drawn over you.
Back: Right, Up, Up, Left, Left, Up into the lift, the lobby at `(7,4)`. On the landscape phone, the lift is on
screen in both rooms when you stand beside it (today it is not, in the lobby). Also once in a lobby of the
stitched Tokyo (`LobbyShinjuku1`), and check the right lift still gives the pass toast / opens a shift.

## Risks and open questions

- **Two lifts, two behaviours, until #452 / #454.** The left lift takes anyone up with no pass; the right still
  says it wants a pass and opens the shift - and its toast ("the lift wants a pass") is now said beside a lift
  that needs none. `play.js` still describes every lift cell as "the lift up to work".
  Both are for #452 / #454 to settle; say so in the summary.
- **Phone camera in lobbies and offices.** Both outlines are 8 rows (512 px), taller than a landscape phone's
  480 px view, so the camera follows the player instead of holding the room (`RoomManager.heldRows`), as in a
  7-Eleven. That is wanted: held, today's lobby has its whole back wall off that screen. Look at both phone
  screenshots; the general case is #481.
- **Map data is serial** with #448, #444, #436 (and #487, which renames generated keys; the office key follows
  the lobby's). On a conflict in `config.json` or `tiled/`, take the other side and re-run the three commands
  above rather than merging by hand. Rooms touched: the 24 lobbies and 24 offices listed under Changes.
- **Unknown until built:** `play.js lint` has never seen a `build_office` room. If it reports something, fix
  the layout or builder in the generator, not the map.

## Review

Design review, read against the code (`generate_houses.py`, `interiors.py`, `RoomManager.js`, `GameScene.js`,
`Character.js`, `Career.js`, `world-model.js`, `regress.js` and the lobby, career, seats, views and office tests)
and one measurement in a browser (the landscape phone's view in `LobbyOsaka1`).

1. **A key held from the street skipped the lobby.** The right lift's right door `(9,3)` is on the street door's
   column `x = 9`, and nothing stands between `(9,9)` and it, so every player who walks into a tower holding Up
   (the usual way: tower doors are entered going north, on keys or the d-pad) went straight through the lobby
   and up, two fades in a row, without seeing the desk that hands out the job. Today the same walk ends with a
   bump on that lift. *Fix:* the walk-in lift is the left one (`up = 1`, `OFFICE['lift'] = 1`); the job keeps
   the right one on the door's column, so the street walk is unchanged, and an assert keeps the walk-in lift off
   the door's column. The designer's reason against it (a palm where its second step-out cell would be) goes
   away with one step-out cell for both doors, `(7,4)`, which `doorway` already takes. #463's `office()` already
   pointed its floor at the first lift. *Adopted.*
2. **On a landscape phone the lift was off screen.** Measured at 844x390: a 480 px view under a 34 px bar; a
   room of 7 rows or fewer is held with the top of its floor under the bar. Today's lobby shows none of its back
   wall there (`/work/media/464-review-lobby-844x390.png`), and the design's office, 7 rows held the same way,
   would show only the doors half of its only way out. The design listed the lobby's camera change as a risk;
   it is the fix. *Fix:* `build_office` puts its back wall in the outline (`view=True`, the 7-Eleven's #221
   fix), so both rooms are 8 rows and followed; a unit test holds `heldRows` to null for both. *Adopted.*
3. **The test asked for `tiled/<key>.tmj`.** The maps are lower-cased (`check_generators.room_maps`).
   *Fix:* say so in test 1. *Adopted.*
4. **`career.test.js` was missing from the updates.** Its "both lifts are the job" test still passes (the
   `lift` rule matches the sprite) but would then state something false. *Fix:* rename it and assert which lift
   can be bumped. *Adopted.*
5. **Checked and fine, no change:** the regress career scenes pick their lift from cells `__t.open` allows,
   which excludes transporters, so they find the job's lift; the avenue scenes let go of the key once the fade
   starts and still land above the mat; a bump only happens when a step is blocked (`Character.startMovement`),
   so walking onto a lift door is a room change, not a career bump; `flavour-no-front` is met by the cells in
   front of each lift; the door cells have no `Floor` tile, so `lobbies.test.js`'s free-cell walk does not count
   them; `drop_stale` deletes the office through `stale` with no door to shut.
6. **The HUD's short name on a narrow phone is `Office`, where a lobby's is `Osaka lobby`** (`hudBrief`,
   `HUD_KINDS`). *Not adopted:* it is short, true, and adding `Office` to `HUD_KINDS` changes
   `hud-phone-layout.test.js`'s lists for a naming question #452 (more floors, a picker) will settle better.
7. **Simpler: leave `liftFor` alone and wire the floors as plain doors.** It would pass the reachability test
   through `world.step`, but the ticket names `liftFor`, and #452 needs a lift that knows its floors.
   *Not adopted.*
