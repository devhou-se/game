# 519: Tsutenkaku opens — a lift lobby under the arch, and the Golden Deck with Billiken on it

Part 1 of 5 of #501. All paths are under `gamev2/`; commands run from `gamev2/`. Read from the code at
`aa268db2`; one in-memory `find_houses` call, three `play.js render`s and `inspect`s of existing rooms were
run, nothing was built. Commit the implementation as `gamev2: ... (#519)`.

Pictures: `/work/media/519-before-tower.png` (the tower today: paving shows through the arch, cells 24..25 x
39..41), `519-reference-fukuoka-deck.png` (`DeckFukuoka1`, the deck kit this reuses),
`519-reference-office-lobby.png` (`LobbyOsaka1`, the wall, floor and plants the lobby reuses).

## Context

`osaka-tsutenkaku_0_0` (8x13, stamped at Osaka 21,29) is `shut=LANDMARK` in `tools/shopfronts.py`. Its
archway cells (24,41), (25,41) are walkable; (24,40), (25,40) behind them are solid and nothing is drawn there.

Outcome: walk under the arch into a lit entrance; `Tsutenkaku · Osaka`, a lift lobby; walk into the lift on its
back wall and ride up (the lift ride, over Osaka, counter to 87 m) to `Golden Deck`: three panes of glass over
the town, Billiken in the middle of the floor to bump, two benches, the lift back down.

## Approach

- **Two rooms, two generators, each doing what it already does.** The lobby is a shop room
  (`generate_houses.py --shops`, a `SHOP_BUILDERS` builder, `FRONTS` row `interior='tsutenkaku'`), as the ticket
  asks. The deck is built by `generate_tower_deck.py`, generalised from one tower to a table of two: it owns
  the `deck` marker, the `Deck` prefix, the `deck-in-*` kit (`views.test.js` forbids any other generator to
  name it) and `roomgen.DECK_DOORS`. The lobby's lift is one sprite, `tsutenkaku-in-lift_0_0`, with a
  `DECK_DOORS` row: the lobby builder stamps it sealed, the deck generator finds it by sprite and opens its two
  cells, and `roomgen.keep_house_doors` puts them back whenever `generate_houses.py` rebuilds the lobby,
  exactly as a town keeps Fukuoka Tower's doors. No new door mechanism.
- **The ride is the lift's, with its own view.** `RoomManager.liftFor` already makes any door into a `deck`
  room a lift, but `ViewRide.lift` always plays `RIDES.lift` (Hakata Bay, 123 m). The deck marker gains an
  optional `ride` key naming a `ViewRide.RIDES` row; a new row `tsutenkaku` reuses the lift's frame, window and
  panel with `view: 'view-tsutenkaku'`, `top: 87`.
- **Art, kept small.** Reused as they are: `lobby-wall`, `lobby-floor_a/b`, `lobby-plant`, `lobby-mat`,
  `osaka-queue-rope` (lobby); `deck-in-floor-a/b`, `side-w/e`, `wall-front`, `lift-w/e`, `doorlight`, `bench`,
  `downlight` (deck); `view-lift` (the ride's frame). Not reused: `lobby-lift` / `lobby-desk` (the job's bump
  rules, `Interactions.js` L74-75), `deck-in-window-*` and `deck-in-lift-sign` (their lines are Fukuoka's).
  New: the lift (a variant of `lobby_lift`), Billiken, three panes and a sign made by the deck tool's own
  `pane()` and `lift_sign()`, the entrance seen through the arch, and one drawn canvas: the view north from
  the tower. Its far layer is the wheel's `far_layer()` mirrored.
- **Both leaves of the street door open**, each with its own mat (west in, west out). `apply()`'s shop branch
  gains the pair handling the lobby branch has (a `doors` list in the marker; `roomgen.owned_door` already
  reads it).
- **Keys.** The tower's door (24,40) sorts after every other Osaka front (row 37), so the lobby is the last
  shop room: `ShopOsaka8` today, nothing renumbered, no `roomRenames` row. If #482 / #487 are in when this is
  built the key's form may differ: **take the lobby's key from what `generate_houses.py --shops Osaka` prints
  for door (24, 40)**; nothing below hard-codes it (tests find the lobby by its door). The deck is
  `DeckOsaka1`.
- **`generate_osaka.py`** only lays the entrance sprite. The tower's prefab and colliders are unchanged: its
  stamp seals the door cells and the `SHOP_DOORS` row opens and keeps them.

## Changes

### Art

**`tools/generate_house_art.py`**: `tsutenkaku_lift()` beside `lobby_lift()` (L720), 2x2, key
`tsutenkaku-in-lift_0_0`, in `SPRITES` after `lobby-lift_0_0` (L2453). `lobby_wall_frame(d, 64)` behind it so
it joins `lobby-wall`; the doors stand **open** (it is walked into, unlike the job's lifts): a `GOLD` / `AMBER`
surround where `lobby_lift` has its slate frame (x 7..50, y 16..57), the two door leaves slid back as narrow
steel strips at either side, the cabin between them lit (pale floor, a darker back wall, a handrail), an amber
up-arrow in the indicator, the call button as `lobby_lift`'s. Add its row to `house-art.test.js`' tables
(L29-41) as `lobby-lift`'s.

**`tools/generate_tsutenkaku_deck_art.py`** (new; `ART_TOOLS += ['generate_tsutenkaku_deck_art']` in
`check_generators.py` after `generate_wheel_art`, before `WORLDMAP` is appended). In the manner of
`generate_wheel_art.py`: imports the view helpers and `pane`, `lift_sign`, `cut`, `picture`,
`register_pictures`, `night`, `framed`, `sheet`, `LIFT_WIN`, `PANE_BAND` from `generate_tower_deck_art`,
`far_layer`, `fade`, `board`, `VW`, `NEAR_H`, `SKYLINE` and its colour names from `generate_wheel_art`,
`register`, `new`, `box`, `bar`, `post`, `shadow` from `generate_pub_art`. Same rules as those two tools:
sheet colours only (named hexes, `tint()` for anything worked out), rectangles, level and upright lines, points,
`oval()` / `slant()`; no `ellipse(`, `polygon(`, `arc(`, `mix(`; its own seeded `random.Random`; nothing
lettered. It must not contain the text `'deck-in-`. `--preview out.png` as the wheel tool's (the ride at 0,
0.5, 1 by day and night, the wall of panes by day and night, the canvases, the sprites).

| output | size (px) | what |
|---|---|---|
| `view-tsutenkaku-far` | 576x480 | `far_layer().transpose(Image.FLIP_LEFT_RIGHT)`: the same plain, looking the other way |
| `view-tsutenkaku-near`, `-lights` | 576x800 | drawn `VW` x `NEAR_H` (288x400), transparent above row `SKYLINE` (119) so the far layer lines up as it does for the wheel. Looking north up the tower's axis (x 144; the lift shows columns 48..239). Bottom to top: **rows 330-399** Shinsekai at your feet: retro paving in two pink/cream sheet tones laid as brick, the tower garden's shrubs (`tree()`) across the bottom middle, a front either side of the street with an awning and a `board()` each (motifs `octopus`, `star`, `fish`, `rings`), paper-lantern posts (a warm lit point each), a dozen `person()`s; **rows 300-329** the Shinsekai gate across the street (two mint posts, a cream beam, red discs) and the avenue beyond it: a band of `ROAD` with a `LINE` centre, a zebra crossing on the axis, three `car()`s; **rows 119-299** roofs, row after row, by the wheel view's recipe (`rows` of `block()`s, back rows first and hazier, the street on the axis left clear and narrowing, lamps down it on `lights`); **about rows 150-156** the canal as a band of water across the town with the bridge on the axis; **on the skyline right of the axis** the ferris wheel (an `oval()` ring in the wheel's red with a hub and four spokes, about 28 px across, its rim lit on `lights`): the mirror of Tsutenkaku in the wheel's view. `lights` holds only what is lit: `block()`'s windows, lamps, lanterns, boards, cars, the wheel's rim, in the lamp and board colours the wheel's lights test allows (`views.test.js` L708) |
| `tsutenkaku-in-window-1..3_0_0` | 192x320 | `pane(n, top)`, `top` = far then near, each `cut(layer, 0, VW, PANE_BAND, 5 * C)`, as `panorama()` does |
| `tsutenkaku-in-sign_0_0` | 64x128 | `lift_sign` as it is (arrows and a tower), under its own key so it has its own line |
| `tsutenkaku-in-billiken_0_0` | 64x128 | Billiken on his plinth, facing you: a dark timber plinth in the lower cell with a brass plate (no letters) and his two bare feet sticking out over its edge, soles to you, paler than the rest (rubbed); above it the seated gold figure, arms at his sides, a pointed tuft on his head, slanted eyes and a wide grin; gold in three tones, lit from the upper left, navy outline; a ground shadow |
| `tsutenkaku-entrance_0_0` | 128x128 | the lift hall's front as it shows through the arch, drawn flat. Lower cell row (the door cells): a steel threshold and two open glass leaves with warm light on the floor between them. Upper row: a fascia in the tower's red with a gold up-arrow and a row of bulbs, dark glass above. The arch's curve hides its top corners: keep everything that matters in the middle 96 px |

Pictures go through `picture()` / `register_pictures()`; the six sprites through `register()`.

### `tools/roomgen.py`

- `SHOP_DOORS`: add `'osaka-tsutenkaku_0_0': [(3, 11), (4, 11)]`; name the tower and #519 in the comment above.
- `DECK_DOORS = {'fukuoka-tower_0_0': [(1, 11), (2, 11)],` + a second line
  `'tsutenkaku-in-lift_0_0': [(0, 1), (1, 1)]}` (the lift's lower row); comment: Tsutenkaku's lift stands in
  its lobby, a shop room, not on the street.

### `tools/shopfronts.py`

Replace the `'osaka-tsutenkaku': dict(shut=LANDMARK)` row and its "no door point" comment with
`'osaka-tsutenkaku': dict(interior='tsutenkaku'),` beside Osaka's other `interior` rows.

### `tools/generate_houses.py`

- After `BAR` (L374-386):

  ```python
  # Tsutenkaku's lift lobby (issue #519): a room of its own on a floor TW x TH cells, two door leaves wide:
  #   wall:  p panelling   Ll the lift up to the deck (2x2, stamped sealed: tools/generate_tower_deck.py opens
  #          its lower row, roomgen.DECK_DOORS, and roomgen keeps it open through a rebuild of this room)
  #   floor: . free   P a palm   S the sign by the lift (1x2, its foot here)   Q a length of queue rope
  TW, TH = 8, 5
  TOWER_LOBBY = dict(wall='pppLlppp',
                     floor=['P....S.P',
                            '........',
                            'QQ....QQ',
                            '........',
                            'P......P'],
                     door=3)
  ```
- `build_tower_lobby(name, host, front, family)` after `build_bar`, on `build_lobby`'s lines:
  `Interior(TW, TH, ox=(ROOM_W - TW) // 2, oy=5, w=ROOM_W, h=ROOM_H)` (floor cell (0,0) = room (6,5));
  `lobby-floor_a/b` chequered; `back_wall` of `lobby-wall_0_0` (1 wide, depth 2) on every column but the
  lift's; `it.prop('tsutenkaku-in-lift_0_0', 3, -2, 2, 2)` (solid: sealed) and
  `it.view |= {it.cell(3, -1), it.cell(4, -1)}` so the lift's two cells are inside the boundary and can be
  stepped onto once opened (not `view=True` for the whole wall: #481); `P` -> `it.prop('lobby-plant_0_0', ...)`,
  `Q` -> `it.prop('osaka-queue-rope_0_0', ...)`, `S` -> `it.stand('tsutenkaku-in-sign_0_0', c, r)`;
  `inside = it.doorway(TOWER_LOBBY['door'], host, front, n=2, mat='lobby-floor_a')` (`front` is one cell or a
  list of two; `doorway` takes either) and `lobby-mat_0_0` on `Over Floor` under both exit cells;
  `room = it.room(name, shopEnabled=False)` (no `shopMenu`: nothing is sold);
  `check_interior(name, it, flavour=('tsutenkaku-in-sign',), wide=())`; `return room, inside` (a list: the
  cell above each mat).
- `SHOP_BUILDERS = {'bar': build_bar, 'tsutenkaku': build_tower_lobby}`.
- `SHOP_TYPES`: `'osaka-tsutenkaku': ('Tsutenkaku', 'tower', None),    # a lobby, nothing sold: no shopMenu, no shelves (#519)`.
- `apply()`, shop branch (L762-766) and the door loop (L775-778): a front with more than one door cell
  (`len(h['all_doors']) > 1`) is a pair. For a pair, pass the builder `[(x, y + 1) for x, y in h['doors']]`
  when both leaves open (else `h['front']`, as now), and add `'doors': [list(d) for d in h['doors']]` to the
  marker. When the builder returns a list of arrival cells, door `i` of `h['doors']` is wired to cell `i`;
  a single cell is wired to every door, as now. Every existing shop has one door: its marker and room stay
  byte-identical.
- Docstring: one sentence for the tower lobby after the karaoke bar's (L102-103); the docstring's list of
  Osaka fronts.

### `tools/generate_tower_deck.py`

Two towers instead of one. Keep everything Fukuoka builds byte-identical.

- `build(doors)` becomes `build_fukuoka(host, key, name, doors)`; its constants keep their names. The module
  ends with a table and a loop instead of the single run:

  ```python
  # the sprite that carries a lift's doors (roomgen.DECK_DOORS) -> the deck's name, what builds it
  TOWERS = {'fukuoka-tower_0_0': ('Tower Deck', build_fukuoka),
            'tsutenkaku-in-lift_0_0': ('Golden Deck', build_tsutenkaku)}
  ```
  For each: `hosts` = the rooms where the sprite stands (`rg.find_sprites(room, sprite, rg.DOOR_LAYERS)`).
  Fukuoka Tower must stand in exactly one (the assertion as today). Tsutenkaku's lift in none is not an error
  (the lobby is not built yet, or the tower is gone): print it and go on. `town` = the host's
  `shop.host` if it is a shop room, else the host; `key = f'{rg.DECK_PREFIX}{town}1'`;
  `doors = rg.sprite_doors(cfg, host, {sprite: rg.DECK_DOORS[sprite]})`, two of them, side by side; build;
  `rg.open_door(cfg['rooms'][host], door, key, cell)` for each; the same `door ...` / `built ...` lines.
  After the loop, delete every room that carries `deck` and was not built this run (print `removed  <key>`;
  `save_config` deletes its map).
- `build_tsutenkaku(host, key, name, doors)`: `Interior(9, 5, oy=6)` (the floor centred: cell (0,0) = room
  (5,6); room 20x15), built call for call as `build_fukuoka`, with:

  ```
  FW, FH = 9, 5   WALL = 5   three panes (tsutenkaku-in-window-1..3) at fx 0, 3, 6, view=True
       0  1  2  3  4  5  6  7  8
   0   .  .  .  .  .  .  .  .  .
   1   .  .  .  .  K  .  .  .  .     K tsutenkaku-in-billiken: it.stand(..., 4, 1) - the middle of the room
   2   .  .  .  .  .  .  .  .  .       pendant lamps (deck-in-downlight on Tops) over (1,2) and (7,2)
   3   .  b  b  .  .  .  b  b  .     b deck-in-bench (2x1) at (1,3) and (6,3)
   4   .  .  .  .  .  S  .  .  .     S tsutenkaku-in-sign: it.stand(..., 5, 4)
  sill          L  L                 deck-in-lift-w / -e in the front wall at fx 3, 4; doorlight at (3, 2)
  ```
  Carpet, side walls, front wall and doorway as Fukuoka's (`DOOR_X = 3`). Marker
  `deck={'host': host, 'doors': [...], 'ride': 'tsutenkaku'}`, `daylight=True, shopEnabled=False`, NPCs kept.
  Fukuoka's marker gets no `ride` key.
- Docstring: the second tower, that its host is the lobby `generate_houses.py --shops Osaka` builds (run this
  tool after it, always: a rebuilt lobby under a new key leaves the deck's way down stale until then), and the
  `Then:` lines for both.

### `tools/generate_osaka.py`

After `b.stamp('tsutenkaku', *TOWER)` (L259):
`b.put('Over Floor', TOWER[0] + 3, TOWER[1] + 10, 'tsutenkaku-entrance_0_0')` with a comment: the lift hall's
front, flat, seen through the archway; the two door cells under it are opened by
`generate_houses.py --shops Osaka` (issue #519). Update the comments that count the opened fronts (L190-193,
L276-281) and the module docstring's Tsutenkaku line.

### `src/ViewRide.js`

- `static liftRide(deckRoom)`: `const ride = ViewRide.RIDES[deckRoom && deckRoom.deck && deckRoom.deck.ride];
  return ride && ride.top ? ride : ViewRide.RIDES.lift;` (a row with no `top` is not a lift).
- `lift(dir, trans)`: the deck is `scene.config.rooms[dir === 'up' ? trans.targetRoom : rooms.currentRoom]`;
  run `ViewRide.liftRide(deck)` instead of `ViewRide.RIDES.lift`. Nothing else changes; `RoomManager` is not
  touched (`views.test.js` L182 reads its call as text).
- `RIDES.tsutenkaku = { frame: 'view-lift', view: 'view-tsutenkaku', ms: 4500, top: 87, window: <lift's>,
  panel: <lift's> }`; a line in the comment above the table and in the header comment.

### `src/utils/Interactions.js` (after the deck's rows, L181)

```js
// Tsutenkaku in Osaka (issue #519): the sign by the lift on both floors; on the deck, the glass and Billiken
{ kind: 'tower-sign', group: 'flavour', pattern: /^tsutenkaku-in-sign/, footprint: true, say: 'the lift runs between the street and the golden deck, 87 metres up a tower of 103' },
{ kind: 'osaka-view', group: 'flavour', pattern: /^tsutenkaku-in-window/, footprint: true, say: 'osaka, 87 metres down, roofs all the way to the hills. somewhere under them is lunch' },
{ kind: 'billiken', group: 'flavour', pattern: /^tsutenkaku-in-billiken/, footprint: true, say: 'billiken, the god of things as they ought to be. you rub the soles of his feet. they are worn smooth' },
```

### `src/utils/Glows.js` (after `deck-in-window-6`, L302)

`'tsutenkaku-in-window-1..3_0_0'`: two or three spots each (`Glows.WARM` / `Glows.COOL`, `a` 0.45-0.7,
`r <= 1.3`), placed where the preview's night wall shows `view-tsutenkaku-lights` lit inside that pane (x 0..3,
y 1..4.6, as the Fukuoka rows). `'tsutenkaku-entrance_0_0'`: one warm spot over the doorway
(`{ x: 1, y: 1.4, r: 1.2, color: Glows.WARM, a: 0.6 }`).

### Docs

- `docs/landmarks-and-towns.md`: delete the `osaka-tsutenkaku` row of "Sealed landmarks" and add Tsutenkaku to
  its "Already open" list; a new section after "A turn on the Dotonbori wheel",
  `### Tsutenkaku's lobby and deck (issue #519)`: the door cells and the entrance sprite, the lobby (who builds
  it, its key by door order), the lift as a `DECK_DOORS` sprite inside a shop room and how it is kept, the
  `ride` key and `ViewRide.liftRide`, the deck's layout, the three bump lines, the art tool, the build order
  below; in "Fukuoka Tower's deck" change "another deck needs only the marker" to say a deck names its ride
  with `deck.ride`; L68: the archway stays see-through and the entrance shows through it; the Osaka paragraph
  (L84-92) and "Tower lobbies" (L1437) name Tsutenkaku as open.
- `docs/generators-and-checks.md`: `generate_tsutenkaku_deck_art` in the art-tool list (L13) with a sentence
  beside the wheel tool's.
- `CLAUDE.md` index row of `landmarks-and-towns.md`: add the new section's title.
- Comment only: `tools/tests/lobbies.test.js` L80 ("Tsutenkaku stays sealed").

### Build order

```bash
python3 tools/generate_house_art.py
python3 tools/generate_tsutenkaku_deck_art.py --preview /work/media/519-art.png    # look at it
python3 tools/generate_osaka.py
python3 tools/generate_houses.py --shops Osaka      # prints the lobby's key for door (24, 40)
python3 tools/generate_tower_deck.py
python3 tools/config_to_tiled.py Osaka <lobby> DeckOsaka1
python3 tools/make_worldmap.py --pil                # the entrance is on the street
node tools/play.js lint Osaka <lobby> DeckOsaka1
```

## Data and interfaces

- `config.json`: two rooms. The lobby: `shop: {host: 'Osaka', door: [24, 40], doors: [[24, 40], [25, 40]],
  type: 'tower'}`, `interior`, `shopEnabled: false`, no `shopMenu`. `DeckOsaka1`:
  `deck: {host: <lobby>, doors: [[9, 4], [10, 4]], ride: 'tsutenkaku'}`, `interior`, `daylight`,
  `shopEnabled: false`. Osaka: two hidden transporters and one `Over Floor` tile. Palette appended only.
- `deck.ride` (optional): a `ViewRide.RIDES` key. `shop.doors` (optional): the open leaves of a front with a
  pair. A `SHOP_BUILDERS` builder may be given a list of fronts and may return a list of arrival cells.
- Transporters (room cells): Osaka (24,40) -> lobby (9,9), (25,40) -> (10,9); lobby mats (9,10), (10,10) ->
  Osaka (24,41), (25,41); lobby lift (9,4), (10,4) -> deck (8,10), (9,10); deck sill (8,11), (9,11) -> lobby
  (9,5), (10,5).
- No save field, key binding or overlay.

## Tests

New, at the end of `tools/tests/views.test.js` (it has `V`, `RM`, `picture`, `sheetColours`, `offSheet` and
`./interiors`), under a `// ---- Tsutenkaku (issue #519)` heading. No coordinate of Osaka is written down: the
tower's cell is where `osaka-tsutenkaku_0_0` stands, the doors are it + (3,11), (4,11), the lobby is the room
whose `shop.host` is `Osaka` and whose `shop.door` is the first of them.

1. **The door**: both cells open, hidden, into the lobby, each to the cell above its own mat; the mats lead
   back to the cell under each; the marker as above; inside the tower's footprint the solid cells are the
   prefab's (`tiled/prefabs/tsutenkaku.tmj`) less the two door cells; `tsutenkaku-entrance_0_0` is on `Over Floor` at the tower + (3,10); no NPC base
   or dated position and no district stand is on a door or the cell in front of it.
2. **The lobby**: name `Tsutenkaku · Osaka`; `interior`, `shopEnabled === false`, no `shopMenu`; one
   `tsutenkaku-in-lift_0_0`; no `lobby-lift`, `lobby-desk` or `lobby-directory` and no `career` interaction in
   it, and `Career.where` does not list it; its only interaction is `tower-sign`.
3. **The lift and the deck**, through `require('./interiors')` with `{ HOST: <lobby>, KEY: 'DeckOsaka1', NAME:
   'Golden Deck', MARK: 'deck', SPRITE: 'tsutenkaku-in-lift_0_0', DOORS: [[0, 1], [1, 1]], PREFIX:
   'tsutenkaku-in-' }`: `walkThrough` with kinds `['billiken', 'osaka-view', 'osaka-view', 'osaka-view',
   'tower-sign']` (in by each lift cell, every bump reached and says a line, out below the cell you went in
   by, lint clean); `named(c, 'Golden Deck (in Osaka)')`; the marker `{ host, doors, ride: 'tsutenkaku' }`;
   `daylight`; three panes at room x 5, 8, 11, y 1; Billiken on the middle column; a bench is a seat;
   `RM.liftFor` up and down between the two rooms and `null` between Osaka and the lobby; north of each
   arrival cell on the deck is free floor and south of each in the lobby is not a door; the `glow` of each
   pane.
4. **The ride**: `V.liftRide(rooms.DeckOsaka1) === V.RIDES.tsutenkaku`; `V.liftRide(rooms.DeckFukuoka1)`,
   `V.liftRide({ deck: { ride: 'wheel' } })`, `V.liftRide({ deck: { ride: 'nope' } })` and `V.liftRide(null)`
   are `V.RIDES.lift`; the row has `top: 87` and the lift's `frame`, `window`, `panel`, `ms`; the three bump
   lines are lower-case, at most 100 characters, and the sign's and the pane's say `87 metres`; `ViewRide.js`
   names no room and no sprite of the deck. (The picture checks at L282, L348 and L605 loop over `V.RIDES` and
   cover the new row unchanged.)
5. **The art**: the ten new files (the tool's six sprites and three pictures, the lift from the house tool)
   have the sizes above, alpha 0 or 255 for the sprites, and no colour outside the sheets (`offSheet`; skipped
   where `art-source/GuttyKreum` is absent); `view-tsutenkaku-lights` uses only the lamp and board colours the
   wheel's lights test lists (L708); the tool's text has none of `ellipse(`, `polygon(`, `arc(`, `mix(`,
   `'deck-in-`.

Existing assertions that change on purpose:

- `views.test.js` L31: the `Deck` rooms are `[KEY, 'DeckOsaka1']`. L141: the `table` text is
  `"DECK_DOORS = {'fukuoka-tower_0_0': [(1, 11), (2, 11)],"`. L173: the world's lifts are Fukuoka's four and
  the lobby's two up and the deck's two down.
- `osaka.test.js` L138: the `ShopOsaka` rooms are the seven of `SHOPS` and the tower's lobby (found by its
  door).
- `house-art.test.js`: the lift's row.
- `shopfronts.test.js` needs no edit: with the row out of both the table and the `shut` rows its survey test
  passes, and the `FRONTS` / `SHOP_TYPES` / `SHOP_DOORS` / `SHOP_BUILDERS` test covers the new row. Add one
  assertion there that `osaka-tsutenkaku` is not in the survey table and declares `tsutenkaku`.

Run while working: `node tools/test_game.js views osaka shopfront house-art lobbies`,
`python3 tools/shopfronts.py` (one more front open, 0 problems),
`python3 tools/check_generators.py generate_osaka generate_houses generate_tower_deck config_to_tiled shopfronts generate_house_art generate_tsutenkaku_deck_art make_worldmap`.

Once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`node tools/browser/regress.js` (it rides the first deck in config, `DeckFukuoka1`, and needs no change).

By hand in the browser (`node tools/browser/serve.js start`, stop it after), desktop and a phone size
(`?touch=1`, landscape and portrait), day and `?tod=night`: walk from the plaza under the arch into the lobby
by each leaf, into the lift, ride up (let it play once, skip it once), bump Billiken, the glass and the sign,
sit on a bench, ride down, walk out. Save `/work/media/519-door-desktop.png`, `519-door-phone.png`,
`519-lobby-*.png`, `519-ride-*.png`, `519-deck-*.png`, `519-deck-night.png`. Look for: the entrance reading as
a door through the arch and not covering the player on (24,41); the lift cells enterable; the counter ending
at `87 m`; the panes lining up across their mullions.

## Risks and open questions

- **The view is the one piece of real drawing** and decides how the ride and the deck look. If it runs long,
  the composition may be simplified (fewer foreground fronts) but not replaced by the wheel's pictures:
  Tsutenkaku stands in those.
- **A lift opened by another generator inside a rebuilt shop room** is new for `keep_house_doors` (until now
  the host was always a town). Read from the code it holds: `owned_door` matches by the `Deck` prefix and
  `deck.doors`, `house_door_at` by the lift sprite. `check_generators.py generate_houses` is the proof; if it
  drifts, the fallback is for `build_tower_lobby` to keep the lift's transporters itself from the previous
  room, as a town keeps its konbini door (`rg.kept_door`).
- **Order matters**: `generate_houses.py --shops Osaka`, then `generate_tower_deck.py`. A lobby rebuilt under
  a new key (a renumbering) leaves the deck's sill pointing at the old one until the deck tool runs;
  `play.js check` reports it.
- **The entrance on `Over Floor`** follows `tokyo-tower-feet`; if lint objects to a 2x2 piece there, split it
  into two 2x1 rows or lay it on `Non-Collidables` and check it still draws under the player.
- **Billiken by name and likeness** is what the ticket asks for; the plaza's `osaka-lucky-idol` (an owl) stays
  as it is.
- **Heights**: 87 m is the fifth-floor deck of the 103 m tower (108 m with its mast).
- **A phone held sideways** shows a five-row glass wall cut by the camera as Fukuoka's deck is (#481); nothing
  new.
- Rooms touched, for whoever else is in Osaka: `Osaka` (two door cells, one flat tile), two new interiors;
  `assets/map` is rebuilt.
