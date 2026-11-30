# Spice up the office: an open-plan tech floor up every tower (#551)

## Context

"The office" is the office floor up every tower's lift: 25 rooms, `Office<Town>_<x>_<y>` ("Office · Osaka"), all
one design, built by `gamev2/tools/generate_houses.py` (`OFFICE`, `build_office`) with its lobby. Today it is the
lobby's 11x6 marble floor under pink stone panelling with twelve desks in a grid and two palms
(`/work/media/551-before-office-*.png`). The owner wants a trendy open-plan tech office: windows, a kitchenette, a
water cooler, a beer fridge "etc".

The job depends on this room (`src/Career.js`): the lift is the only way in, and a shift starts from an
`office-chair` under an `office-desk-computer`. None of that changes.

## Approach

One new design for all 25 floors (they stay identical; `office-floor.test.js` holds that), on a bigger floor,
**16x7 instead of 11x6**, so it reads as open plan. The room's map stays 20x15, and the lift stays in the lobby's
shaft: the same room cell (6,3) on both floors, stepping out on (7,4). Everything about lifts, the floor list and
the phone camera therefore keeps working unchanged (a phone already follows the player through this room).

Three zones, left to right (`/work/media/551-design-layout-mockup.png` is a mock-up: placeholders for the new art):

- **Kitchen and play**, beside the lift core: a beer fridge and a kitchenette against the wall, a water cooler, a
  ping-pong table.
- **Desks**: two benches of five desks, every chair facing the windows, a palm at the end of each bench. Ten
  desks (twelve today).
- **Lounge** on a rug: the lobby's two sofas and glass table, a beanbag at each end of the table.

The back wall is six columns of the lobby's panelling (the kitchen stands in front of the first three, the lift is
the fifth), then ten columns of floor-to-ceiling glass: five panes of one view. The floor is timber boards.

Reuse what is drawn: `home-wood-floor`, `home-kitchen`, `office-watercooler` (drawn, placed by nothing until now),
`lobby-sofa`, `lobby-sofa-back`, `lobby-table`, `lobby-plant`, `lobby-wall`, `lobby-lift`, the desk and the chair.
New art only where nothing fits: the windows, the beer fridge, the beanbags, the ping-pong table, the rug. New keys
are `openplan-*`, not `office-*`: `office-art.test.js` fails on any `office-*.png` it does not list.

What you can do there: the cooler pours the konbini's free cup of water (`Shop.drinkWater`, the existing `water`
rule); the fridge, the kitchenette, a pane and the ping-pong table each say a line; the sofas and beanbags are
seats. Nothing is sold and nothing is given away (no free beer: it would be an endless free item).

Not done, on purpose: the room is not made `daylight`. It stays lit from inside like every interior that is not
all window, so the panes show a day view at any hour (see Risks). No pendant lamps or anything else on `Tops`:
the tests hold that nothing stands on a desk.

## Changes

All paths are under `gamev2/`.

### 1. Art: `tools/generate_house_art.py` (it draws the lobby kit, the desk and the chair)

Ten sprites from five builders, added to `SPRITES` and to the docstring's list. Draw them as the recent kits there
are drawn (`keep_view` / `keep_window`, the karaoke kit): `house_look` helpers, sheet colours only, rectangles and
single pixels, half size (32 px a cell; `main` doubles and registers them), light from the upper left, nothing lit
yellow.

| key (tileNames label) | cells | what it is |
|---|---|---|
| `openplan-window-1_0_0` .. `-5_0_0` (`openplan-window`) | 2x2 | Pane n of five, cut from one 320x64 canvas `openplan_view()` as `keep_window` cuts `keep_view`. The view: the towers across the avenue from the second floor. Sky with a cloud or two, tower fronts in steel and blue tones with rows of window dots (some rise out of the top of the pane), lower roofs between them, the crowns of street trees along the bottom. The frame: `lobby_wall_frame`'s slate cornice (rows 0-6) and skirting (rows 58-63) at the same rows, so a pane joins `lobby-wall` with no step; half a dark steel mullion down each side; the slanted `GLARE` over the glass. Fills its cells, no ink edge. |
| `openplan-beer-fridge_0_0` (`openplan-beer-fridge`) | 1x2 | The konbini cooler's cabinet restocked: brown and green bottles, gold cans, a gold name plate. In `tools/generate_cooler_art.py` split `cooler()` into `draw(shelves=SHELVES, plate=...)` (the half-size image) and `cooler()` (that, doubled; `office-fridge_0_0.png` must come out pixel-identical). The builder here calls `draw` with its own shelves and plate. |
| `openplan-beanbag-w_0_0`, `-e_0_0` (`openplan-beanbag`) | 1x1 | A slumped beanbag, one builder, two colours (red, green). `-w` stands west of the table and is dented for someone facing east; `-e` is its mirror. Ink silhouette. |
| `openplan-pingpong_0_0` (`openplan-pingpong`) | 3x2 | A table-tennis table: blue top, white edge and centre lines, the net across its middle, two bats and a ball on it, steel legs. Ink silhouette. |
| `openplan-rug_0_0` (`openplan-rug`) | 1x1 | A woven rug tile in muted blue that repeats in both directions with no border. Fills its cell. |

Also correct two docstrings: `generate_office_art.py` (`office-watercooler` is now placed by the office floors) and
`generate_cooler_art.py` (`draw`, and who else uses it).

### 2. Generator: `tools/generate_houses.py`

Replace `OFFICE` and give the office its own floor size and origin (the lobby keeps `LW, LH, LX, LY`):

```python
OW, OH = 16, 7
OFFICE = dict(wall='ppppLpWwWwWwWwWw',
              floor=['FKk.............',
                     '......DDDDDP....',
                     'C.....ccccc..Ss.',
                     '.Nnn........GTtH',
                     '.nnn..DDDDDP.Bb.',
                     '......ccccc.....',
                     'P..............P'],
              lift=4, rug=(12, 2, 4, 3))          # rug: column, row, cells wide, rows tall
OX, OY = LX + LOBBY['up'] - OFFICE['lift'], LY    # (2, 4): the lobby's shaft, the same room column on both floors
```

- **Wall** (two rows, `back_wall(..., 2, view=True)` as now): `p` `lobby-wall_0_0`; `L` the lift (skipped by
  `back_wall` and put with `it.prop('lobby-lift_0_0', lift, -2)`, as now); the n-th `W` is
  `openplan-window-<n>_0_0`, 2 wide; `w` places nothing.
- **Against the wall** (row 0 only, `it.stand(key, c, 0, w)`: foot on the floor row, top over the wall's lower
  row): `F` `openplan-beer-fridge_0_0` (1 wide), `K` `home-kitchen_0_0` (2 wide).
- **On the floor** (`it.prop(key, c, r, w, h)`): `D` `office-desk-computer_0_0`, `c` `office-chair_0_0`,
  `P` `lobby-plant_0_0`, `C` `office-watercooler_0_0`, `S` `lobby-sofa_0_0` (2x1), `B` `lobby-sofa-back_0_0`
  (2x1), `T` `lobby-table_0_0` (2x1), `G` `openplan-beanbag-w_0_0`, `H` `openplan-beanbag-e_0_0`,
  `N` `openplan-pingpong_0_0` (3x2). The lower-case `k s b t n` only show the cells a wide piece covers, as in
  the shop layouts. Keep these in tables (`OFFICE_WALL`, `OFFICE_AT_WALL`, `OFFICE_FURNITURE`) like the others.
- **Floor**: `home-wood-floor_0_0` on every cell; `openplan-rug_0_0` on `Over Floor` over the `rug` rectangle.
- `build_office(name, host, front)`: `Interior(OW, OH, ox=OX, oy=OY, w=ROOM_W, h=ROOM_H)`; drop the `lift`
  parameter (it is `OFFICE['lift']`) and the fourth argument at its two callers (`apply`, `office`), which keep
  passing `lift_exit(LOBBY['up'])` as `front`. `check_interior(name, it, flavour=('lobby-lift', 'openplan-window',
  'openplan-beer-fridge', 'home-kitchen', 'office-watercooler'), wide=('openplan-window', 'home-kitchen'))`. The
  ping-pong table is left out of that tuple (the helper knows no 3x2 shape); `play.js lint`'s `flavour-no-front`
  holds it, and the tests assert a clean lint for every office.
- **Module asserts**, replacing the three that tie `OFFICE` to the lobby's columns: `OX + OFFICE['lift'] == LX +
  LOBBY['up']` and `OY == LY`; `OFFICE['wall'][lift] == 'L'` with `'p'` on both sides of it (the test bumps the
  wall left of the lift and requires the wall right of it to say nothing); `OFFICE['floor'][0]` is `.` at
  `lift - 1`, `lift` and `lift + 1`; the lobby's own two asserts stay. Row 0 stays free under every pane (the
  walk along the glass; `check_interior` requires the cell in front of both halves of each).
- `office(cfg)` (`--office`) reports `'size': [OW, OH], 'origin': [OX, OY]`.
- Update the module docstring's "AN OFFICE FLOOR" paragraph and the comment above `OFFICE`.

The layout already satisfies what the tests and the browser regression need; keep it so if anything moves: every
desk has its chair below and nothing else beside it; the row below each row of chairs is free (a chair in the
middle of a bench is got on from below); no sofa or beanbag touches a desk (`Career.computer` takes any seat as
"sat down"); the first desk has a free cell above it and a free cell beside its chair (`regress.js`
`workstation`, and its "bumped from behind" step).

### 3. `src/utils/Interactions.js`

- `match`: a third room condition beside `konbini` and `venue`: `if (rule.room === 'office' && !roomConfig.office) continue;`.
- Rules, after the lobby's `career` rules:

```js
// an office floor (issue #551): the cooler pours the konbini's cup of water; the rest say a line
{ kind: 'water', group: 'water', pattern: /^office-watercooler/, footprint: true, room: 'office' },
{ kind: 'kitchenette', group: 'flavour', pattern: /^home-kitchen/, footprint: true, room: 'office', say: 'one clean mug on the rack and a sink full of the other kind. the kettle is still warm' },
{ kind: 'beer-fridge', group: 'flavour', pattern: /^openplan-beer-fridge/, footprint: true, say: 'the beer fridge. a note on the door says not before five. nobody has signed it' },
{ kind: 'office-view', group: 'flavour', pattern: /^openplan-window/, footprint: true, say: 'the towers across the avenue, glass to the top. on one floor somebody is looking back at you' },
{ kind: 'ping-pong', group: 'flavour', pattern: /^openplan-pingpong/, footprint: true, say: 'the ping-pong table. bats down, ball gone. the stand-up must have started' },
```

`home-kitchen` must stay silent everywhere else (homes, the Devhouses, the ramen bars): an unscoped rule would
make every one of them a bumpable that lint holds to `flavour-no-front`. No change to `GameScene`: the `water`
group already calls `shop.drinkWater()`.

### 4. `src/utils/Seats.js`

Two rules, beside the lobby sofa's (the arcade stools' naming: the side it stands on, facing the table):

```js
{ kind: 'beanbag', pattern: /^openplan-beanbag-w_/, pose: { face: 'right', dy: -8 } },
{ kind: 'beanbag', pattern: /^openplan-beanbag-e_/, pose: { face: 'left', dy: -8 } },
```

Tune `dy` by eye in the browser so the player sits in the dent.

### 5. Regenerate (from `gamev2/`)

```bash
python3 tools/generate_cooler_art.py && python3 tools/generate_house_art.py
python3 tools/generate_houses.py --lobbies        # every tower; prints the rooms it wrote
python3 tools/config_to_tiled.py <the 25 Office rooms>
node tools/play.js lint OfficeOsaka_5_17 && node tools/play.js render OfficeOsaka_5_17 /tmp/office.png
```

`git diff --stat` must show `config.json`, the 25 `tiled/office*.tmj`, the ten new PNGs and nothing else under
`assets/` or `tiled/`: the lobbies, `office-fridge_0_0.png` and every other sprite come out unchanged. The new
keys are appended to `tilePalette` by the generator.

### 6. Docs

- `docs/landmarks-and-towns.md`, "Tower lobbies": rewrite the "An office floor in every tower" bullet (size and
  origin, the three zones, what is bumped, `OX + lift` is the lobby's shaft) and add the `openplan-*` kit to "Art".
- `docs/shop-and-economy.md`: the water safety net also names the office cooler; the bump table gets the office rows.
- `docs/architecture.md`, "Sitting on furniture": the beanbags.
- `docs/generators-and-checks.md` (the office kit paragraph): `office-watercooler` is placed again; the
  `Interactions` room conditions now include `office`, if they are listed there.

## Data and interfaces

- `config.json`: the 25 `Office*` rooms' `layers`, `boundary` and nothing else of theirs (name, `office` marker,
  the one transporter at (6,3) to (7,4), `interior`, `shopEnabled: false`, no NPCs stay); ten `spriteMetadata` /
  `tileNames` entries; `tilePalette` appended. No room key, save key or runtime API changes.
- `Interactions` rules may carry `room: 'office'` (a room with an `office` marker).
- `generate_houses.py --office` JSON: `size` and `origin` are the office's own; `layout` has `rug`.

## Tests

Update:

- `tools/tests/office-floor.test.js`: the layout test reads the new letters and `size` (16x7, no longer "the
  lobby's floor") and adds: `origin[0] + layout.lift` is the lobby's lift column and `origin[1]` its floor row
  (read from a lobby's second transporter in `config.json`); the wall is `p` either side of the lift; no `S`, `B`,
  `G` or `H` cell touches a `D`. The `build_office` test maps every letter to its sprite (row-0 `F` / `K` one row
  up, on the wall's lower row), expects `home-wood-floor_0_0` on all 112 floor cells, the rug's twelve cells on
  `Over Floor`, the n-th `W` as `openplan-window-n`, and still an empty `Tops`. The other tests there must pass
  untouched (transporters `[6, 3, to, 7, 4, true]`, 25 identical floors, lint clean, the phone outline).
- `tools/tests/career.test.js`, "in every office every desk is a computer...": 10 desks; the kinds found are
  `career/computer`, `career/lift`, `flavour/beer-fridge`, `flavour/kitchenette`, `flavour/office-view`,
  `flavour/ping-pong`, `water/water`.
- `tools/tests/seats.test.js`: the two beanbags in `families` (`'beanbag'`, `'right'` / `'left'`, no cover).
- `tools/tests/office-art.test.js`: `office-watercooler_0_0` leaves `SPARE`.

Add `tools/tests/open-plan-office.test.js`:

- the rules: with an office room config, each of the five keys matches its kind and group, lines are lower case
  and at most 100 characters; `home-kitchen_0_0` is `null` in a home, and `office-watercooler_0_0` is `null` in a
  room that is neither an office nor a konbini and `water` in both;
- in a shipped office (`worldWith`): a step north from the floor under a pane bumps `office-view`; a step into the
  cooler bumps `water`; each beanbag and sofa cell is a seat that can be sat on from a reachable cell;
- the art (model: the art test in `himeji-keep.test.js`): the ten sprites' sizes, anchors and labels, pixel-doubled,
  alpha 0 or 255, every colour a GuttyKreum sheet colour (the `sheets` walk in `office-art.test.js`), windows and
  rug fill their cells, fridge, beanbags and table inked on the silhouette; the five panes differ from each other;
- `generate_cooler_art.py` still writes the committed `office-fridge_0_0.png` (covered by `check_generators.py`;
  no test needed if that check runs it).

Run, from `gamev2/`: while working `node tools/test_game.js office open-plan career seats house-art lobbies
konbini`; before committing, once each: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, and
`node tools/browser/regress.js` (its lift, shift and seat checks cross this room; no assertion should need an edit).

Then play it (`node tools/browser/serve.js start`, `stop` when done) on desktop, 844x390 and 390x844 with real keys
and the d-pad: lobby, desk, lift, office; walk the glass, drink at the cooler, bump the fridge, the kitchenette and
the table, sit on a sofa and a beanbag, sit at a desk and start a shift. Save screenshots of each to `/work/media/`
and look at them: the panes must join the panelling with no step, and the fridge and kitchenette must stand on
the floor row, not float on the wall.

## Risks and open questions

- **Day view at night.** The room is not graded by the hour, so the panes show daylight at any time. Making it
  `daylight` would dim the whole office at night like the street and then need glow spots for the panes and the
  monitors: a follow-up if the owner wants it, not part of this change.
- **"2F".** The lift calls this floor 2F, so the view is the towers across the street, not a skyline from above.
- **One view for nine towns**, San Franbourne and Sapporo included: generic towers and sky, no landmark in it.
- **Art is most of the work.** If time runs short, the ping-pong table is the piece to hold back (drop `N`/`n`
  from the layout, its rule and its tests together); the windows, the fridge and the reused kitchen and cooler are
  what the ticket names.
- **`home-wood-floor` across 112 cells** was drawn for a home's few board cells. If it reads too dark or busy at
  this size in the browser, draw a paler `openplan-floor_0_0` in the same tool instead and say so.
- **Map data**: this rewrites the 25 `Office*` rooms and their `.tmj` in nine towns' interiors; no town room, no
  lobby and no `devhouse.world` entry is touched.
