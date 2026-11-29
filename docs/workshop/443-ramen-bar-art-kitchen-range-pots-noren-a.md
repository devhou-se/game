# #443 Ramen bar art: range, pots, noren, counter and stools in the house look

## Context

The two ramen bars, `ShopAsahikawa4` and `ShopOsaka4`, are `build_shop`'s `RAMEN` layout in
`gamev2/tools/generate_houses.py` (#441). The layout is right; the pieces are borrowed: a home's kitchen twice,
Asahikawa's outdoor stock pot (snow at its foot), the Izakaya's bar (beer and edamame on it) and the Izakaya's
stool (`/work/media/443-before-desktop.png`, `443-before-phone.png`).

Wanted: the bar's own kit, drawn in the house look by a new `tools/generate_ramen_bar_art.py`, placed by the
same layout: a range with steaming stock pots, a noren over the kitchen pass, a counter with bowls on it, bar
stools. Floor plan, door, colliders, boundary, room names and the `ramenya` list do not change.

## Approach

Five new sprites, `ramenya-in-*` (the layout key and the venue id are `ramenya`; no existing pattern matches the
prefix), swapped into `RAMEN` one for one:

```
room x   6 7 8 9 10 11 12
y=3,4    w w N n n  w  w     the Izakaya's wall; in the middle the kitchen pass under its noren (3x2, a wall piece)
y=5      G g g g M  m  R     the range (4x2), the prep table (2x2), home-fridge (kept); heads over wall row 4
y=6      _ _ _ _ _  _  _     the cook's aisle, closed (unchanged)
y=7      K k k k k  k  Q     the counter with bowls (6x1, the till), izakaya-in-casks (kept)
y=8      U U U U U  U  .     the ramen bar's stool at every place
y=9      . . . . .  .  .
```

| Key | Cells | What |
|---|---|---|
| `ramenya-in-range_0_0` | 4x2 | steel range: fryer, noodle boiler, two stock pots, steam |
| `ramenya-in-prep_0_0` | 2x2 | steel prep table: board, toppings, stacked bowls |
| `ramenya-in-wall-noren_0_0` | 3x2 | the Izakaya's wall with a dark hatch (the pass) and a red ラーメン noren over it |
| `ramenya-in-counter_0_0` | 6x1 | the counter: a serving ledge, three bowls of ramen, condiments; the till |
| `ramenya-in-stool_0_0` | 1x1 | a red vinyl stool on a chrome post |

Kept: `izakaya-in-wall`, `home-fridge`, `izakaya-in-casks`, both floors, the mat. Gone from these two rooms:
`home-kitchen`, `ramen-stockpot`, `izakaya-in-bar`, `izakaya-stool` (all still used elsewhere).

Decisions:

- **The noren is a piece of the wall**, not a hung `Other` tile. A one-row tile on the wall's top row sorts
  behind the two-row wall (`RoomManager` sorts by feet row: 4 against 5), and on the lower row it is hidden by the
  kitchen. The Izakaya does the same with `izakaya-in-wall-menu`. It is drawn on `generate_izakaya_art.bay()`
  (imported), so it joins `izakaya-in-wall` either side. `build_shop` gets one generalisation for it (below).
- **The stool gets its own seat rule with `face: 'up'`** (what #441 left to this ticket): sliding along the stools
  keeps you facing the bar. It is the karaoke stool's build, so the karaoke stool's proven `dy: -10` fits.
- **The counter is the till**: one more name in an `Interactions.js` venue pattern. Nothing in the kitchen
  matches a rule (it cannot be reached; a `flavour` rule there is lint's `flavour-no-front`).
- No glow, no `lanternLight`, no world-map change (interiors are not on it).

## Changes

All paths under `gamev2/`.

### `tools/generate_ramen_bar_art.py` (new)

Model: `generate_izakaya_art.py` (docstring listing the sprites, `SPRITES` dict of name -> draw function, `main`
that doubles, saves `assets/sprites/ramenya-in-<name>_0_0.png`, prints sizes, `art_register.register(built)`,
`--sheet out.png`). Imports `art_register`, `house_look as hl`, `generate_izakaya_art as iz` (for `iz.W` the
timber ramp, `iz.bay`, `iz.rows`, `iz.dot`; importing it runs nothing). House-look rules: draw at 32px a cell
and `hl.double`; rectangles, points, `hl.pixmap` and `hl.text` only; fixed seeds; every colour from `hl.RAMPS`,
`iz.W` or the ink; alpha 0 or 255 only. Coordinates below are half size, corners inclusive.

- **`stool`** (32x32): `fill (10,28,21,28)` `W[0]` (its shadow), stamp this pixmap at `(8, 11)`, `hl.outline`.
  `h` `RED[3]`, `r` `RED[2]`, `l` `RED[1]`, `s` `STEEL[3]`, `d` `STEEL[2]`, `g` `STEEL[4]`. The cushion may get
  a glint or a seam, but its rows stay where they are (the pose depends on them).
  ```
  ....hhhhhhhh....
  ..hhrrrrrrrrrl..
  .hrrrrrrrrrrrll.
  .rrrrrrrrrrrrrl.
  .lrrrrrrrrrrrll.
  ..llllllllllll..
  ....sdddddds....
  .......gd.......
  .......gd.......
  .......gd.......
  .....sgggdds....
  .......gd.......
  .......gd.......
  .......gd.......
  ....ssssssss....
  ...dddddddddd...
  ```
- **`counter`** (192x32), built as `iz.bar()` is: ink box `(0,0,191,30)`, row 31 clear.
  - `y 1..3` a raised serving ledge along the kitchen side (`W[5]`, its under-edge `W[3]` on row 3);
    `y 4..12` the top in `W[4]` with seeded grain strokes of `W[5]` / `W[3]`, rows 11-12 `W[3]` / `W[2]`;
    `y 13` `W[0]`; `y 14..28` the front in `W[1]` boards (a joint every 16px: `W[0]` then `W[2]`), a steel foot
    rail on rows 23-24 (`STEEL[3]`, `STEEL[4]`), `W[0]` on row 29 and column 190.
  - On the top, a place every 32px (seat centres `x = 16 + 32 i`): a bowl of ramen at seats 0, 2 and 5; a
    chopstick box and a glass of water at 1; nothing but a glass at 3 (the door's column, where the player sits
    first); a water jug at 4; a condiment set (red shichimi tin, soy bottle) between seats 1-2 and 3-4.
  - A bowl is about 11x7 on rows 4..10, drawn with `iz.rows`: a `CREAM[3]` bowl with a `RED[1]` band and a
    `CREAM[1]` shaded foot, broth `GOLD[1]` with a `GOLD[2]` lit side, a `PINK` slice of chashu, two `GREEN[4]`
    dots of negi, a dark sheet of nori (`NIGHT[2]`) standing at the back rim.
- **`range`** (128x64), stands on its lower cell; everything above the hob is clear but the pots and the steam.
  The drawn body spans `x 1..126` and ends at `y 61`: `hl.outline` then inks columns 0 and 127 and row 62, and
  row 63 stays clear.
  - `y 28..37` the hob seen from above (`STEEL[4]`, lit back edge `STEEL[5]`, front lip `STEEL[2]` on row 37);
    `y 38..42` a control strip (`STEEL[2]`) with a `RED[1]` / `NIGHT[2]` knob under each burner;
    `y 43..59` four steel doors (`hl.shade` with `hl.material('steel', 3)`, a handle bar each); `y 60..61` feet
    and the dark gap under it (`NIGHT[2]`).
  - Cell 0 (`x 3..30`): a fryer, a steel well of oil (`GOLD[2]` / `GOLD[1]`) flush in the hob with a wire basket
    of karaage (`GOLD[1]`, `W[3]`) hooked on its rim.
  - Cell 1 (`x 35..62`): the noodle boiler, a square well of water (`STEEL[5]`, `BLUE[5]` glints) with four
    tebo baskets on its rim, their timber handles (`W[4]`) towards the bar; one small wisp of steam.
  - Cell 2 (`x 67..94`): the big stock pot, about 26 wide, rim at `y 8`, foot on the hob at `y 33`: `STEEL` body
    lit on the left, two side handles, the broth (`GOLD[1]`, `W[3]`) seen in its mouth, a ladle leaning out to
    the upper right, a ring of `BLUE[3]` / `BLUE[4]` flame under it.
  - Cell 3 (`x 99..124`): a second pot, lower (rim at `y 13`), its lid ajar.
  - Steam, drawn AFTER `hl.outline` so it is not inked: opaque stepped puffs (the manner of
    `generate_osaka_art.dt_steam`: `fafcfd`, the lower right of each `dae2e4`), a column from the big pot's mouth
    to `y 0`, a shorter one from the second pot's lid. No puff below `y 32`.
- **`prep`** (64x64), the same build and heights as the range so the two read as one line (hob/top `y 28..37`,
  front `y 38..59`, feet to 61, body `x 1..62`, `hl.outline`): a steel worktop with a timber cutting board
  (`W[4]`), a slab of chashu and a knife on it, a tub of negi (`GREEN`), a tray of noodle nests (`CREAM`); at
  the back of the top a stack of three ramen bowls (the counter's bowl, from the side) and two tare bottles,
  rising to about `y 14`; the front is an open under-shelf (`NIGHT[2]` inside) with a steel pot and a crate.
  Nothing fixed to the wall: the pass is behind its west cell.
- **`wall_noren`** (96x64), not outlined: `iz.bay(im, 0, 96)`, then
  - the hatch: `hl.scanlines (4, 7, 95, 41)` in `NIGHT[2]` / `NIGHT[3]` (the bay's own post, `x 0..3`, is its
    west jamb; the next wall tile's post is its east one), row 7 `INK_DEEP` (the beam's shadow); the bay's rail
    under it is the sill;
  - the pole: `(2, 8, 93, 9)` `GOLD[2]`, row 8 `GOLD[3]`;
  - four red panels, `x = 5 + 23 i .. + 20`, `y 10..30`: `hl.shade(box, hl.material('red', 1))`, the right
    column `RED[0]`; one glyph a panel, `ラ` `ー` `メ` `ン`, `hl.text` in `CREAM[3]` with a `RED[0]` shadow,
    centred in the panel, top at `y 14`.

Look at `--sheet` beside the committed kit (`python3 tools/house_look.py --sheet OUT.png --scale 3
assets/sprites/izakaya-in-wall_0_0.png assets/sprites/home-fridge_0_0.png …`) and at the rendered room, and
adjust pixels until it reads; the sizes, keys, heights named above and the test's limits are the fixed part.

### `tools/generate_izakaya_art.py`

One line in `bay`'s comment: `generate_ramen_bar_art.py` draws its pass on it (a change here drifts that tool).

### `tools/check_generators.py`

After the `generate_mos_art` line:
`ART_TOOLS += ['generate_ramen_bar_art']    # the ramen bars' kit: range, prep table, noren, counter, stool (issue #443)`.

### `tools/generate_houses.py`

- `RAMEN`:
  ```python
  RAMEN = dict(wall='wwNnnww',          # the Izakaya's wall, two rows; in the middle the kitchen pass under its noren
               floor=['GgggMmR',     # the kitchen: the range (fryer, noodle boiler, stock pots), the prep table, a fridge
                      '_______',     # the cook's aisle: floor nobody walks
                      'KkkkkkQ',     # the counter (the till), closed by a stack of sake casks
                      'UUUUUU.',     # a stool at every place
                      '.......'],    # the customers' side, open
               door=3, back='izakaya-in-wall_0_0',
               ground=<unchanged>,
               kit={'N': ('ramenya-in-wall-noren_0_0', 3, 2), 'G': ('ramenya-in-range_0_0', 4, 2),
                    'M': ('ramenya-in-prep_0_0', 2, 2), 'R': ('home-fridge_0_0', 1, 2),
                    'K': ('ramenya-in-counter_0_0', 6), 'Q': ('izakaya-in-casks_0_0', 1, 2),
                    'U': ('ramenya-in-stool_0_0', 1)})
  ```
- `build_shop`, the wall: a `kit` entry with rows on the `wall` string is a length of the wall itself.
  ```python
  depth = rg.sprite_cells(back)[1]
  pieces, c = [], 0                 # west to east: the wall's tile, or a kit piece with rows in place of it
  while c < SW:
      piece = kit.get(layout['wall'][c], ())
      key, w = piece[:2] if len(piece) == 3 else (back, 1)
      assert len(piece) < 3 or piece[2] == depth, f'{key} is not as deep as the wall'
      pieces.append((c, key, w))
      c += w
  it.back_wall(pieces, depth, view=depth > 1)
  ```
  and in the loop under it, hang only two-part entries: `elif ch in kit and len(kit[ch]) == 2:`. Every other
  layout's wall is the same list as today. The floor loop is unchanged (`U` is a plain kit prop; `T` stays for
  layouts that want the Izakaya's stool).
- `SHOP_FLAVOUR`: `'izakaya-in-bar'` becomes `'ramenya-in-counter'`.
- `check_interior`: the stool test takes both stools: a module constant `STOOLS = ('izakaya-stool',
  'ramenya-in-stool')` and `.startswith(STOOLS)`.
- Legend comment above `SW, SH` (a kit entry with rows on `wall` is a length of the wall, as deep as it) and the
  module docstring's RAMEN sentence: the Izakaya's wall with the pass and its noren, the range and prep table,
  the counter and stools of `generate_ramen_bar_art.py`, a home's fridge, the Izakaya's casks, the crab shop's
  tile (#367, #441, #443). "Art:" paragraph: name the new tool.

### `src/utils/Interactions.js`

`/^(omiyage|drugstore)-in-counter/` becomes `/^(omiyage|drugstore|ramenya)-in-counter/` (comment: the ramen
bars' counter, bumped from its stools, #443). `izakaya-in-bar` stays in its rule: the Izakaya uses it.

### `src/utils/Seats.js`

Under the karaoke stool's row:
`// the ramen bars' stool (issue #443): at the counter to its north, the karaoke stool's build`
`{ kind: 'stool', pattern: /^ramenya-in-stool_/, pose: { face: 'up', dy: -10 } },`

### Regenerate (from `gamev2/`, in this order)

1. `python3 tools/generate_ramen_bar_art.py --sheet /tmp/ramen-kit.png` (five PNGs; `spriteMetadata` and
   `tileNames` gain five keys).
2. `python3 tools/generate_houses.py --shops Asahikawa Osaka`
3. `python3 tools/config_to_tiled.py ShopAsahikawa4 ShopOsaka4`

Expected diff: the five PNGs; `config.json` `spriteMetadata` / `tileNames` (five keys each), `tilePalette` (five
keys appended at the end), the `Collidables` of the two rooms; `tiled/shopasahikawa4.tmj`, `tiled/shoposaka4.tmj`.
Anything else in `config.json`, `tiled/` or `assets/` changing: stop and find out why.

### Tests and docs

- `tools/tests/ramen-bar.test.js`, `tools/tests/osaka.test.js`, `tools/tests/seats.test.js`: see Tests.
- `tools/browser/regress.js`: no change (it asks for a `stool` seat at `(9,8)` and the `ramenya` list).
- `docs/generators-and-checks.md`: add `_ramen_bar_art` to the tool list in "check_generators.py"; a paragraph
  after `generate_coco_art.py`'s under "Asset Generation" naming the tool, the five keys with their sizes, that
  the noren piece is drawn on `generate_izakaya_art.bay` (so a change there shows as `DRIFT
  generate_ramen_bar_art.py`: re-run it), and that `ramen-bar.test.js` holds them to the look.
- `docs/landmarks-and-towns.md`, Shop floors, "A few layouts": the `RAMEN` sentences name the new pieces
  (the pass and noren in the wall, range, prep table, `home-fridge`, counter as the till, casks, six
  `ramenya-in-stool` seats that face the bar), drop "All of it is sprites the game already had; #443 draws the
  bar's own art", and the `kit` sentence gains: on `wall`, an entry with rows is a length of the wall itself.
- `docs/shop-and-economy.md`: the `ramenya` row names `ramenya-in-counter` (issues … #443); in the
  `izakaya-in-bar` row remove the "(the same sprite is the ramen bars' till …)" note.

## Data and interfaces

- New sprite keys (each `spriteMetadata` `{frameCount: 1, anchorX: 32 / width, anchorY: 32 / height}`, rounded
  to four places, and `tileNames` = the key without `_0_0`): the five in the table above; PNG sizes 256x128,
  128x128, 192x128, 384x64, 64x64. `tilePalette` grows by those five, appended.
- Both rooms, room coordinates. `Collidables` becomes: `izakaya-in-wall_0_0` at `6,3` `7,3` `11,3` `12,3`;
  `ramenya-in-wall-noren_0_0` at `8,3`; `ramenya-in-range_0_0` at `6,4`; `ramenya-in-prep_0_0` at `10,4`;
  `home-fridge_0_0` at `12,4`; `izakaya-in-casks_0_0` at `12,6`; `ramenya-in-counter_0_0` at `6,7`;
  `ramenya-in-stool_0_0` at `6..11,8`. `Floor`, `Over Floor`, `Colliders` (41 cells), `boundary`, flags,
  `shop`, transporters: unchanged. `Other`, `Tops`: empty.
- `Seats.RULES` and `Interactions` as above. No `Shop.js`, palette-order, schema or save change.

## Tests

`tools/tests/ramen-bar.test.js` (header comment: the kit is `generate_ramen_bar_art.py`'s, #443):

1. *one bar* test: the `Collidables` map above; everything else it asserts stays.
2. *the till* test: `I.match('ramenya-in-counter_0_0', r, venues)` is `{ kind: 'ramenya', group: 'shop',
   footprint: true }` and every other placed key matches no rule; `S.match('ramenya-in-stool_0_0')` has
   `kind 'stool'`, `pose.face 'up'`, `pose.dy -10`; a `ramenya-in-stool_0_0` at each `x,8`.
3. *walk in, sit, order, leave*: unchanged.
4. New, *the kit is drawn in the house look (#443)*, modelled on the Izakaya's (`izakaya.test.js`, sheet
   colours read from `../art-source/GuttyKreum`): for each of the five keys, the PNG size and
   `spriteMetadata` / `tileNames` above; every 2x2 block one colour; alpha 0 or 255; every colour in a sheet;
   8 to 16 colours for the stool, 8 to 24 for the others; no colour over half the opaque pixels; for the stool,
   counter, prep table and range every opaque pixel 4-adjacent to a clear one is `0a1627`, except, on the range
   above `y = 64`, the steam's `fafcfd` / `dae2e4`; the bottom two rows of each standing piece are clear;
   `check_generators.py` names `'generate_ramen_bar_art'` before `ART_TOOLS += [WORLDMAP]`.

`tools/tests/osaka.test.js`: `SHOPS.ShopOsaka4`'s till is `'ramenya-in-counter_0_0'`; the six stools are
filtered by `'ramenya-in-stool_0_0'`. `tools/tests/seats.test.js`: add `['ramenya-in-stool_0_0', 'stool', 'up',
false]` to `families`.

Run, from `gamev2/`:
- while working: `node tools/play.js lint ShopAsahikawa4 ShopOsaka4`; `node tools/play.js render ShopAsahikawa4
  <file>.png` (look at it); `node tools/test_game.js ramen seats osaka houses izakaya`;
- once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js
  check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `python3
  tools/rehearse_blog.py` (a Hokkaido room changed), `node tools/browser/regress.js`.
- In a browser (`node tools/browser/serve.js start`; `stop` when done), desktop 1280x960, phone portrait and
  landscape (`?touch=1`), both rooms (Asahikawa door `(5,13)`, Osaka door `(45,37)`): walk in, get on a stool,
  slide along the stools (you keep facing the bar), Up opens RAMEN SHOP, order, get off, leave. Look at: the
  player sitting on the cushion, not above or sunk into it (tune `dy` if not, and the test with it); the range,
  prep table and fridge reading as one line with ink between them; the steam against the dark pass; the noren's
  ラーメン legible on the phone; the wall joining either side of the noren piece; bowls not hidden by a seated
  player's head. Screenshots to `/work/media/` (the `443-before-*` pair is the comparison).

## Risks and open questions

- **The art is judged by eye.** The compositions above fix sizes, heights and content; the pixels are the
  implementer's, checked on the contact sheet and in the room. If a piece will not come in under 24 colours,
  simplify it; do not raise the limit.
- **`dy: -10`** is the karaoke stool's and holds only while the cushion keeps the pixmap's rows.
- **The noren piece depends on `iz.bay`**: a later change to the Izakaya's wall drifts this tool until it is
  re-run (documented in both files).
- **`config.json` `tilePalette` tail**: another branch appending palette keys conflicts on merge; re-run steps
  2 and 3 after merging rather than hand-resolving.
- #481 (phone-landscape camera on two-row walls) touches the same rooms' camera, not their tiles.
- Rooms touched (map data, serial): `ShopAsahikawa4`, `ShopOsaka4`. Asahikawa and Osaka themselves are not.
