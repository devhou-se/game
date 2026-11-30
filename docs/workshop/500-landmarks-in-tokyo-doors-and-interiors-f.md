# 500: Tokyo Tower opens — Foot Town under the waist (the lift and a gift counter), and the Main Deck

Part 3 of 5 of #436. All paths are under `gamev2/`; commands run from `gamev2/`. Read from the code at
`7f07d58b`; renders, `inspect`s and two in-memory calls of `blog_to_npc.wanders_in_way` were run, nothing was
built. Commit the implementation as `gamev2: ... (#500)`.

Pictures in `/work/media/`: `500-before-tower-desktop.png`, `500-before-tower-phone.png` (the tower today: the
white band of row 29 is solid lattice, the Jogger stands under it on (12,30)); `500-reference-tsutenkaku.png`
(the entrance under Tsutenkaku's arch, its lobby and its deck: the kit and the mechanism this reuses).

## Context

The survey (`docs/landmarks-and-towns.md`, "Sealed landmarks") lists one Tokyo landmark, `tokyo-tower`
(`shut=LANDMARK` in `tools/shopfronts.py`). #504-#508 have landed; the door cells were re-checked against the
moved site and hold: `tokyo-tower_0_0` (8x15) stands on Park `Collidables` at (8,17); (11,29) and (12,29),
`+(3,12)` and `+(4,12)`, are the middle of the waist, solid, with no door drawn; (11,30) and (12,30) under them
are open, see-through and walked to. Two things are in the way and are this ticket's:

- **The Jogger** (a `local` wanderer, #467) has his home on (12,30). `generate_houses.py` would skip that
  leaf, and `play.js wanderers` reports a home in a doorway (confirmed in memory with the doors open).
- **Nothing shows a door.** The tower's picture is the team's line drawing and its alpha is pinned; the cells
  are opaque lattice two rows above the sprite's feet.

Outcome: a lit entrance in the tower's waist; walk in under it to `Tokyo Tower · Shiba Park` (Foot Town: the
lift, a wall of tower souvenirs either side of it, a gift counter that sells); walk into the lift and ride up
(the lift ride, over Tokyo, counter to 150 m) to `Main Deck`: three panes over the palace and Shinjuku, the
skywalk window in the floor, the deck's little shrine, two benches, the lift back down.

## Approach

Tsutenkaku's mechanism (#519, "Tsutenkaku's lobby and deck"), a third time, with nothing new in it:

- **Foot Town is a shop room** (`generate_houses.py --shops Park`, a `SHOP_DOORS` row, the `FRONTS` row from
  shut to `interior`). `build_tower_lobby` builds it from a second layout; it is the "gift room": its counter
  is `omiyage-in-counter_0_0`, already a `venue` till, and the room's `shopMenu` is the existing `souvenirs`
  list (`Shop.VENUES`). No new item, venue or bump rule for the till. No clerk (`shop_clerk` is tied to the 7x5
  shop floor).
- **The lift is a `DECK_DOORS` sprite in that room**, `tokyo-tower-in-lift_0_0`; `generate_tower_deck.py`
  gets a third `TOWERS` row and builds `DeckPark1`. The deck names its ride (`deck.ride: 'tokyo-tower'`), a new
  `ViewRide.RIDES` row with `top: 150` and its own view.
- **The door is drawn by a sprite of its own over the tower**, `tokyo-tower-entrance_0_0` (2x1), on Park
  `Collidables` at (11,29) with `depthBias: 25`: the tower sorts at its feet (row 32, depth 320), the entrance
  at 300 + 25. The tower's PNG and prefab are not touched, so the placeholder tests hold and the team's
  redrawn tower (#70) keeps its door. Not `Over Floor` as Tsutenkaku's: these cells are behind opaque art.
- **Park is a ported map**: the Jogger's move and the entrance are a one-off scripted edit of `config.json`
  (as #504-#507 did), then the two generators, then `config_to_tiled.py`. Nothing in Park is regenerated; the
  tests below pin what was done.
- **Art, kept small.** Reused as they are: `lobby-wall`, `lobby-floor_a/b`, `lobby-plant`, `lobby-mat`,
  `osaka-queue-rope`, `omiyage-in-counter` (Foot Town); `deck-in-floor-a/b`, `side-w/e`, `wall-front`,
  `lift-w/e`, `doorlight`, `bench`, `downlight`, `view-lift` (deck and ride). Not reused: `omiyage-in-rack`
  and `-boxes` (their lines are Hokkaido's), `lobby-lift` / `lobby-desk` (the job), `deck-in-window-*`,
  `deck-in-lift-sign`, `tsutenkaku-in-*`. New: two lobby wall pieces in `generate_house_art.py`, and one new
  art tool for the view, the panes, the sign, the shrine, the skywalk window and the entrance.

## Changes

### Art

**`tools/generate_house_art.py`** (both use `lobby_wall_frame(d, 64)` so they join `lobby-wall`; add both to
`SPRITES` after `tsutenkaku-in-lift_0_0`, and to `house-art.test.js`' size table and `UNEDGED` as that row is):

- `tokyo-tower-in-lift_0_0` (2x2): `tsutenkaku_lift()` with its surround in a four-tone red where that one is
  gold (make the ramp a parameter of one function; Tsutenkaku's PNG stays pixel-identical). Reds from colours
  the tool already has (`A_RED_HI`, `A_RED`, `A_RED_LO`, `K_RED`).
- `tokyo-tower-in-wall-gifts_0_0` (2x2): a white steel shelf unit on the panelling, three shelves: a row of
  small red-and-white tower models on top, plush toys and boxed sweets (red, white, navy boxes) in the
  middle, tins and paper bags below; a red pennant on the wall above. Nothing lettered.

**`tools/generate_tokyo_tower_deck_art.py`** (new; `ART_TOOLS += ['generate_tokyo_tower_deck_art']` in
`check_generators.py` after `generate_tsutenkaku_deck_art`). Written in the manner of
`generate_tsutenkaku_deck_art.py` and under its rules, which its docstring states: imports the view helpers,
`pane`, `lift_sign`, `cut`, `picture`, `register_pictures`, `night`, `framed`, `sheet`, `lift_frame`,
`LIFT_WIN`, `PANE_BAND` from `generate_tower_deck_art`; `fade`, `VW`, `NEAR_H`, `FAR_H`, `HORIZON`, `SKYLINE`,
`HILL`, `HILL_HI`, `PLAIN`, `GROUND` from `generate_wheel_art`; `register`, `new`, `box`, `bar`, `post` from
`generate_pub_art`. Sheet colours only (`tint()` for anything worked out); rectangles, level and upright
lines, points, `oval()`, `slant()`; none of `ellipse(`, `polygon(`, `arc(`, `chord(`, `pieslice(`,
`rounded_rectangle(`, `mix(`; its own seeded `random.Random`s; nothing lettered; the text `'deck-in-` never
appears in it. `--preview out.png` as the Tsutenkaku tool's.

| output | size (px) | what |
|---|---|---|
| `view-tokyo-tower-far` | 576x480 | drawn `VW` x `FAR_H`, opaque. Its own `far_layer()` on the wheel tool's recipe (sky, clouds, the pale hills, the plain by `fade(PLAIN)`, hazed `block()` rows), plus **Mount Fuji** left of the axis (about x 60..110): a broad cone of level lines in `HILL` rising about 30 rows over the hills, its top third `WHITE` with a ragged lower edge |
| `view-tokyo-tower-near`, `-lights` | 576x800 | drawn `VW` x `NEAR_H`, transparent above row `SKYLINE` but for what stands over it. Looking north up the tower's axis (x 144; the lift shows columns 48..239). Bottom to top: **rows 330-399** Shiba Park at your feet: gravel in the two `PATH` tones, the round plaza's green border, tree crowns (`tree()`), a five-tier pagoda's roofs small at the right, a dozen `person()`s, and in the two bottom corners the tower's own legs running out of frame (red `slant()`s with a white band); **rows 300-329** the avenue: pavement, `ROAD` with a `LINE` centre, a zebra crossing on the axis, three `car()`s, lamps; **rows 235-299** the Imperial Palace: the moat as a band of `water()` between stone banks with the bridge on the axis, behind it a white wall under dark tiles (`tiled()`), the hall's wide roof on the axis, pines either side; **rows 119-234** the town: roofs row after row by the Tsutenkaku view's `roofs()` recipe (back rows first and hazier), with **Shinjuku's towers** left (five or six tall glass `block()`s standing over the skyline), **Tokyo Station** right in the middle distance (a long low red-brick front with two small domes), and on the skyline right of the axis the **Skytree** (a thin tapering mast of upright lines with two deck bulges, lit at night). `lights` holds only what is lit: `block()`'s windows, lamps, cars, the Skytree, in the lamp colours the Tsutenkaku lights test lists (`views.test.js`: `c6a663`, `f3d890`, `d1e2eb`, `d16b56`) |
| `tokyo-tower-in-window-1..3_0_0` | 192x320 | `pane(n, top)`, `top` = far then near, each `cut(layer, 0, VW, PANE_BAND, 5 * C)`, as `panorama()` does |
| `tokyo-tower-in-sign_0_0` | 64x128 | `lift_sign` as it is, under its own key so it has its own line |
| `tokyo-tower-in-shrine_0_0` | 64x128 | Tower Daijingu, the deck's small shrine, facing you: a steel-grey plinth in the lower cell with a slatted offering box on its front; on it a miniature shrine in pale timber under a grey-green roof with crossed finials, a straw rope with three white paper streamers across its front, a small vase either side; a ground shade (`2a3151` at alpha 90, as Billiken's) |
| `tokyo-tower-in-skywalk_0_0` | 128x64 | the look-down window: a steel frame set in the carpet with a short brass post at each corner and a rail between them, glass inside, and straight down through it the tower's red lattice crossing on the diagonal (`slant()`), far below it the park's gravel and three small tree crowns; one slanted glare |
| `tokyo-tower-entrance_0_0` | 128x64 | Foot Town's doors as they show in the tower's waist, **opaque all over**: the top 9 rows (as drawn) a canopy in the tower's red (`bar()` in `RED`) with a row of bulbs (`GLOW_HI`); under it the lower half of the Tsutenkaku tool's `entrance()`: dark glass, the two glass leaves open against steel posts, the hall's lit floor between them, a steel threshold on the last 3 rows |

`register(sprites(top), {'tokyo-tower-entrance': 25})` (the pub tool's `register` writes `depthBias`), with a
comment: the tower's feet are two rows below the door, 320; 300 + 25 draws the entrance over it. Pictures
through `picture()` / `register_pictures()`.

### `tools/roomgen.py`

- `SHOP_DOORS`: add `'tokyo-tower_0_0': [(3, 12), (4, 12)]`; name the tower and #500 in the comment above.
- `DECK_DOORS`: a third line, `'tokyo-tower-in-lift_0_0': [(0, 1), (1, 1)]` (the first line's text is pinned
  by `views.test.js`: leave it); comment: Tokyo Tower's lift stands in Foot Town, as Tsutenkaku's in its lobby.

### `tools/shopfronts.py`

Replace `'tokyo-tower': dict(shut=LANDMARK)` and its "no door point" comment with
`'tokyo-tower': dict(interior='tokyo-tower'),      # Foot Town, its lift up to the Main Deck (issue #500)`.

### `tools/generate_houses.py`

- `build_tower_lobby` builds either tower's lobby from a table instead of from `TOWER_LOBBY` alone:
  `TOWER_LOBBIES = {'osaka-tsutenkaku': TOWER_LOBBY, 'tokyo-tower': FOOT_TOWN}`, looked up by `family`. The
  floor's size is the layout's own (`len(wall)`, `len(floor)`; `TLW`, `TLH` go), `ox=(ROOM_W - width) // 2`,
  `oy=5`. `TOWER_LOBBY` gains `lift='tsutenkaku-in-lift_0_0'`, `sign='tsutenkaku-in-sign_0_0'`,
  `kit=TOWER_LOBBY_FURNITURE`; Osaka's room stays byte-identical.

  ```python
  # Tokyo Tower's Foot Town (issue #500): the tower lobby's kit on a floor ten wide, its street door two leaves
  # wide under the lift. The gift counter sells (the room's shopMenu, SHOP_TYPES); the shelves say a line.
  #   wall:  p panelling   Gg a wall of tower souvenirs (2x2)   Ll the lift up to the deck (as TOWER_LOBBY's)
  #   floor: . free   P a palm   S the sign by the lift (1x2, its foot here)   Kk the gift counter (2x1, the till)
  #          Q a length of queue rope
  FOOT_TOWN = dict(wall='pGgpLlpGgp',
                   floor=['P.....S..P',
                          '..........',
                          '.Kk....QQ.',
                          '..........',
                          'P........P'],
                   door=4, lift='tokyo-tower-in-lift_0_0', sign='tokyo-tower-in-sign_0_0',
                   kit={'P': ('lobby-plant_0_0', 1), 'Q': ('osaka-queue-rope_0_0', 1), 'K': ('omiyage-in-counter_0_0', 2)},
                   walls={'G': 'tokyo-tower-in-wall-gifts_0_0'}, sells=True)
  ```
  In the builder: a `walls` piece is `it.prop(key, c, -2, 2, 2)` (solid, not in `view`); a `kit` piece
  `it.prop(key, c, r, w)`; with `sells`, `it.room(name, shopEnabled=False, shopMenu=SHOP_TYPES[family][1])`;
  `check_interior(name, it, flavour=(the sign, *walls, 'omiyage-in-counter') as prefixes, wide=the walls')`.
  Keep the two assertions (nothing in front of the lift; the layout fits) and add: the door's two columns are
  the lift's.
- `SHOP_BUILDERS['tokyo-tower'] = build_tower_lobby`.
- `SHOP_TYPES`: `'tokyo-tower': ('Tokyo Tower', 'souvenirs', None),    # Foot Town: the gift counter sells the souvenirs list (FOOT_TOWN)`.
- `apply()` needs no change (`build is build_tower_lobby` already hands a pair its two fronts and the marker
  its `doors`).
- Docstring: the list of fronts, and a sentence for Foot Town after Tsutenkaku's.

### `tools/generate_tower_deck.py`

- `build_tsutenkaku` becomes `build_small(host, key, name, doors, spec)`, the same calls in the same order,
  with what differs taken from a table; Osaka's room stays byte-identical:

  ```python
  SMALL = {'tsutenkaku-in-lift_0_0': dict(p='tsutenkaku-in-', ride='tsutenkaku', stands=[('billiken', 4, 1)],
                                          props=[], lamps=((1, 2), (7, 2))),
           'tokyo-tower-in-lift_0_0': dict(p='tokyo-tower-in-', ride='tokyo-tower', stands=[('shrine', 7, 1)],
                                           props=[('skywalk', 1, 1, 2, 1)], lamps=((3, 2), (5, 2)))}
  ```
  ```
  the Main Deck, 9x5 (three panes tokyo-tower-in-window-1..3 at fx 0, 3, 6, view=True)
       0  1  2  3  4  5  6  7  8
   0   .  .  .  .  .  .  .  .  .
   1   .  W  W  .  .  .  .  J  .     W the skywalk window (it.prop, 2x1, solid)   J the shrine (it.stand, foot here)
   2   .  .  .  .  .  .  .  .  .       pendant lamps over (3,2) and (5,2)
   3   .  b  b  .  .  .  b  b  .     b deck-in-bench at (1,3) and (6,3)
   4   .  .  .  .  .  S  .  .  .     S tokyo-tower-in-sign
  sill          L  L                 the lift; a key held up it walks on up columns 3 / 4 to the glass
  ```
- `TOWERS`: a third row, `'tokyo-tower-in-lift_0_0': ('Main Deck', ...)`; rows two and three call
  `build_small` with their `SMALL` row. The key is `DeckPark1` (the lobby's `shop.host`), as the loop already
  works it out. A lift that stands nowhere is still "no deck built", not an error.
- Docstring: a TOKYO TOWER paragraph after TSUTENKAKU's; `DeckPark1 ShopPark_11_29` in both `Then:` lines.

### `src/`

- `ViewRide.js`: `RIDES['tokyo-tower'] = { frame: 'view-lift', view: 'view-tokyo-tower', ms: 4500, top: 150,
  window: <lift's>, panel: <lift's> }`; a line in the comment above the table. Nothing else.
- `utils/Interactions.js`, after Tsutenkaku's rows:

  ```js
  // Tokyo Tower (issue #500): the sign by the lift on both floors; in Foot Town the souvenir shelves; on the Main Deck the glass, the window in the floor, the shrine
  { kind: 'tokyo-tower-sign', group: 'flavour', pattern: /^tokyo-tower-in-sign/, footprint: true, say: 'the lift runs between foot town and the main deck, 150 metres up a tower of 333' },
  { kind: 'tower-gifts', group: 'flavour', pattern: /^tokyo-tower-in-wall-gifts/, footprint: true, say: 'tower-shaped everything: keyrings, biscuits, a pen with a tower afloat in it. pay at the counter' },
  { kind: 'tokyo-view', group: 'flavour', pattern: /^tokyo-tower-in-window/, footprint: true, say: 'tokyo, 150 metres down: the palace moat, the towers of shinjuku and, on a clear day, fuji' },
  { kind: 'skywalk', group: 'flavour', pattern: /^tokyo-tower-in-skywalk/, footprint: true, say: 'a window in the floor and shiba park straight down through it. your knees have opinions' },
  { kind: 'tower-shrine', group: 'flavour', pattern: /^tokyo-tower-in-shrine/, footprint: true, say: 'tower daijingu, the highest shrine in tokyo. students come up here to pray for high marks' },
  ```
- `utils/Glows.js`, after Tsutenkaku's rows: `'tokyo-tower-in-window-1..3_0_0'`, two or three spots each
  (`Glows.WARM` / `Glows.COOL`, `a` 0.45-0.7, `r <= 1.3`, x 0..3, y 1..4.6) where the preview's night wall
  shows `view-tokyo-tower-lights` lit in that pane; `'tokyo-tower-entrance_0_0': [{ x: 1, y: 0.6, r: 1.0,
  color: Glows.WARM, a: 0.6 }]`.

### Park: the one-off edit and the build (in this order)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_tokyo_tower_deck_art.py --preview /work/media/500-art.png    # look at it
```
A throwaway script, not committed:
```python
import json
cfg = json.load(open('config.json')); pal, park = cfg['tilePalette'], cfg['rooms']['Park']
(jogger,) = [n for n in park['npcs'] if n['name'] == 'Jogger']
assert (jogger['gridX'], jogger['gridY']) == (12, 30)
jogger['gridX'], jogger['gridY'] = 18, 35            # the south walk, off the doorway
L = {l['name']: l['tiles'] for l in park['layers']}
key = 'tokyo-tower-entrance_0_0'
if key not in pal: pal.append(key)
assert pal[L['Collidables']['8,17']] == 'tokyo-tower_0_0' and '11,29' not in L['Collidables']
L['Collidables']['11,29'] = pal.index(key)           # the tower's cell + (3, 12)
open('config.json', 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
```
```bash
python3 tools/generate_houses.py --shops Park       # built ShopPark_11_29 "Tokyo Tower · Shiba Park", both leaves
python3 tools/generate_tower_deck.py                # built DeckPark1 - Main Deck (always after the line above)
python3 tools/config_to_tiled.py Park ShopPark_11_29 DeckPark1
python3 tools/make_worldmap.py --pil                # the entrance is on the map
node tools/play.js lint Park ShopPark_11_29 DeckPark1
```
(18,35) passes #467's home rules and `wanders_in_way` with the doors open; if `play.js wanderers` objects all
the same, (19,35) and (6,34) pass too. If `generate_houses.py` prints `skipped` for a leaf, fix its cause;
do not ship one leaf.

### Docs and comments

- `docs/landmarks-and-towns.md`: delete the `tokyo-tower` row of "Sealed landmarks" and add Tokyo Tower (#500)
  to "Already open"; the landmark table's Tokyo Tower row and "Tokyo Tower's site" say the waist's two middle
  cells are a door, the entrance is its own sprite drawn over the tower, and where the Jogger went; the
  placeholder paragraph ("the cells you walk through between Tokyo Tower's feet ...") notes the entrance; a
  new section after "Tsutenkaku's lobby and deck", `### Tokyo Tower's Foot Town and Main Deck (issue #500)`:
  the door and the `depthBias`, Foot Town (the table of lobbies, what sells), the lift, the deck's layout and
  `SMALL`, the ride, the five lines, the art tool, the one-off edit and the build order above; "Shiba Park and
  Marunouchi": Park has the tower's door.
- `docs/generators-and-checks.md`: the new art tool beside `generate_tsutenkaku_deck_art.py`'s sentence.
- `docs/tokyo-redesign.md` (L121, L134): #500 is built. `CLAUDE.md` index row: the new section's title.
- `tools/blog_to_npc.py` L217 comment: "where the door is (#500)".

## Data and interfaces

- `config.json`: two rooms. `ShopPark_11_29`: `shop: {host: 'Park', door: [11, 29], doors: [[11, 29],
  [12, 29]], type: 'souvenirs'}`, `interior`, `shopEnabled: false`, `shopMenu: 'souvenirs'`. `DeckPark1`:
  `deck: {host: 'ShopPark_11_29', doors: [[9, 4], [10, 4]], ride: 'tokyo-tower'}`, `interior`, `daylight`,
  `shopEnabled: false`. Park: two hidden transporters appended after its seams, two colliders lifted, one
  `Collidables` tile, the Jogger's cell. `spriteMetadata['tokyo-tower-entrance_0_0'].depthBias: 25`. Palette
  appended only.
- Transporters (room cells): Park (11,29) -> lobby (9,9), (12,29) -> (10,9); lobby mats (9,10), (10,10) ->
  Park (11,30), (12,30); lobby lift (9,4), (10,4) -> deck (8,10), (9,10); deck sill (8,11), (9,11) -> lobby
  (9,5), (10,5).
- `TOWER_LOBBIES`, `SMALL`: tables inside the two generators. No new marker key, save field, key binding or
  overlay.

## Tests

New block at the end of `tools/tests/views.test.js`, `// ---- Tokyo Tower (issue #500)`, on the Tsutenkaku
block's pattern (a `tokyoTower(c)` finder like `tsutenkaku(c)`: the tower is where `tokyo-tower_0_0` stands,
its doors `+(3,12)`, `+(4,12)`, the lobby the `shop` room of `Park` with that first door; and
`require('./interiors')` with `{ HOST: <lobby>, KEY: 'DeckPark1', NAME: 'Main Deck', MARK: 'deck', SPRITE:
'tokyo-tower-in-lift_0_0', DOORS: [[0, 1], [1, 1]], PREFIX: 'tokyo-tower-in-' }`):

1. **The door**: both cells open, hidden, into the lobby, each to the cell above its own mat, the mats back
   under each leaf; the marker as above; inside the tower's footprint the solid cells are the prefab's
   (`tiled/prefabs/tokyo-tower.tmj`) less the two doors; `tokyo-tower-entrance_0_0` stands once, on
   `Collidables`, at the tower + (3,12), is 2x1 and has `depthBias` over `(15 - 13) * 10` (it sorts over the
   tower); no NPC base or dated position and no district stand is on a door or the cell in front of it; the
   Jogger is in Park, a wanderer, off both, and `world.wanderers()` has no finding whose `where` is in Park.
2. **Foot Town**: name `Tokyo Tower · Shiba Park`; `interior`, `shopEnabled === false`, `shopMenu ===
   'souvenirs'`, no `lobby` marker; one `tokyo-tower-in-lift_0_0`, two gift walls, one `omiyage-in-counter`;
   none of `lobby-lift`, `lobby-desk`, `lobby-directory`, and `Career.where` does not list it; entered from
   the street, `world.interactions()` is `souvenirs` (group `shop`), `tokyo-tower-sign`, `tower-gifts` twice;
   lint clean.
3. **The lift and the deck**: `walkThrough` with kinds `['skywalk', 'tokyo-tower-sign', 'tokyo-view',
   'tokyo-view', 'tokyo-view', 'tower-shrine']`; `named(c, 'Main Deck (in Tokyo)')`; the marker `{ host,
   doors, ride: 'tokyo-tower' }`; `daylight`; panes at room x 5, 8, 11, y 1; a bench is a seat; `RM.liftFor`
   up and down between the two rooms and `null` between Park and the lobby, `liftView` true; north of each
   arrival cell on the deck is free floor and south of each in the lobby is no door; each pane's and the
   entrance's glow.
4. **The ride**: `V.liftRide(rooms.DeckPark1) === V.RIDES['tokyo-tower']`; the row is `top: 150`, `view:
   'view-tokyo-tower'` and the lift's `frame`, `window`, `panel`, `ms`; `V.metres` 0 and 150; the five lines
   are lower-case, at most 100 characters, one rule per kind, and the sign's and the pane's say `150 metres`;
   `ViewRide.js` has none of `tokyo-tower-in-`, `DeckPark`, `ShopPark`. (The loops over `V.RIDES` cover the
   new pictures unchanged.)
5. **The art**: the eleven files have the sizes above (the lift and the gift wall 128x128); sprite alpha 0,
   255 or the one shade; no colour off the sheets (`offSheet`, skipped without `art-source/GuttyKreum`); the
   entrance is opaque in every pixel; `view-tokyo-tower-lights` uses only the four lamp colours; the tool's
   text has none of the forbidden calls nor `'deck-in-`, and is in `ART_TOOLS`.

Existing assertions that change on purpose:

- `views.test.js`: the `Deck` rooms (L31) gain `DeckPark1`; the world's lifts (L173) gain the lobby's two up
  and the deck's two down.
- `tokyo-tower.test.js`, first test: the waist is solid on (9,29), (10,29), (13,29), (14,29); (11,29) and
  (12,29) are open and carry the tower's doors.
- `park-marunouchi.test.js`: the door list gains `[11, 29, 'ShopPark_11_29'], [12, 29, 'ShopPark_11_29']`
  at its end; the seams are `park.transporters.slice(-8, -2)` ("last but the tower's two doors, #500").
- `house-art.test.js`: the two new rows. `shopfronts.test.js`: add that `tokyo-tower` left the survey table
  and declares `interior='tokyo-tower'` (the rest passes as it is).

Run while working: `node tools/test_game.js views tokyo-tower park shopfront house-art townsfolk hud`,
`python3 tools/shopfronts.py` (one more front open, 0 problems), `python3 tools/check_distinct.py`,
`python3 tools/check_generators.py generate_houses generate_tower_deck config_to_tiled shopfronts
generate_house_art generate_tokyo_tower_deck_art generate_tsutenkaku_deck_art make_worldmap`.

Once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`node tools/browser/regress.js` (it rides the first deck in config, `DeckFukuoka1`; no change expected).

By hand in the browser (`node tools/browser/serve.js start`, stop it after), desktop and a phone size
(`?touch=1`, landscape and portrait), day and `?tod=night`: from the plaza walk under the waist and in by
each leaf, buy something at the counter, bump the shelves and the sign, into the lift, ride up (once played,
once skipped), bump a pane, the skywalk window and the shrine, sit on a bench, ride down, walk out. Save
`/work/media/500-door-desktop.png`, `500-door-phone.png`, `500-foot-town-*.png`, `500-ride-*.png`,
`500-deck-*.png`, `500-deck-night.png`. Look for: the entrance reading as a door in the waist and never
drawn over a player on (11,30) or (12,30); what the tower does in the instant you step into the door (below);
the counter ending at `150 m`; the panes lining up across their mullions; the Jogger out on the south walk.

## Risks and open questions

- **Stepping into the door, the tower fades for a moment.** On (11,29) the player is behind the tower and the
  entrance (both sort in front), so `Occlusion` starts fading them as the room fades out. It is the game's
  rule for tall art and lasts a fraction of a second. If it reads badly in the browser, say so in the summary
  rather than changing `Occlusion` here.
- **The entrance covers two cells of the team's lattice.** If 2x1 looks pasted on, the fallback is the same
  sprite 2x2 at (11,28) with only the canopy's top showing in its upper cell (then `depthBias` 25 still
  holds: its feet are the same row). Keep it opaque over the door cells.
- **The view is the one piece of real drawing.** It may be simplified (fewer landmarks in the town rows) but
  not replaced by another tower's pictures. Fuji from the north-facing glass is a liberty.
- **Park is ported.** The entrance tile and the Jogger's cell exist only in the map; the tests pin them.
  `stamp_prefab.py` will refuse to re-stamp the tower over its doors: shut them first if it ever moves.
- **Order**: `generate_houses.py --shops Park`, then `generate_tower_deck.py`; `play.js check` reports a
  deck whose way down is stale.
- **No clerk at the gift counter**, as at half the shop floors; a staff NPC there is a follow-up if wanted.
- **Heights**: the Main Deck is at 150 m of the tower's 333.
- Rooms touched, for whoever else is in Tokyo: `Park` (two door cells, one tile, one NPC's home), two new
  interiors; `assets/map` is rebuilt. #484's redesign has landed, so nothing waits on it.
