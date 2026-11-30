# 518: Sapporo's Akarenga and Clock Tower open (a history hall with a red-carpet stair; the clock's hall)

Part 4 of 4 of #499. All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `7c82b091`
(master; this branch was fast-forwarded to it before the design was written, so build on the branch as it is).
Read from the code; run for facts only: `play.js render` of Sapporo and three existing rooms, `shopfronts.py`,
and `find_houses` / `find_spots` / `stand_cell` / `wanders_in_way` in memory with the two doors opened and the
blog cell moved. Nothing was built or prototyped. Commit the implementation as `gamev2: ... (#518)`.

Pictures: `/work/media/518-before-akarenga-and-clock-tower.png` (both fronts today, doors shut),
`/work/media/518-reference-rooms.png` (the foyer, Zuihoden and Okayama's keep: the size and manner to match).

## Context

`sapporo-akarenga` (7x6 at (2,11), prefab door (5,16)) and `sapporo-clock-tower` (5x8 at (37,11), prefab door
(39,18)) are `shut=LANDMARK` in `tools/shopfronts.py` L68-69. #513's lane is gone again: master replaced it
with Route 12 (`13bcd6cf`), and the Clock Tower block is where the ticket says (`CLOCK = (37, 11)`,
`generate_sapporo.py` L228). Room keys no longer shift (#487 is built: `Shop<Town>_<x>_<y>`).

Outcome: from the forecourt (5,17) into `Akarenga · Sapporo` (`ShopSapporo_5_16`), a hall with a red runner up
to a roped stair, two portraits, a case with an old map and a model of the hall; from the pavement (39,19) into
`Clock Tower · Sapporo` (`ShopSapporo_39_18`), the clock's hall: the movement behind glass, a window onto the
pendulum, two exhibit boards and four benches to sit on. Nothing is sold in either.

## Approach

- **Two `SHOP_LAYOUTS` rows built by `build_shop` as it is**, on `FOYER`'s pattern (L482-492: `sells=False`,
  a two-row wall of kit pieces, the 7x5 floor, door column 3). Keys `akarenga` and `tokeidai` (the tower's
  Japanese name; `clock-in-*` would read as the job's clocking in). No builder, no `build_shop` change.
- **`generate_sapporo.py` changes in comments only.** "Its door cell in the Sapporo generator" is, in this
  code, the prefab's door point (both have one, `make_prefabs.py` L197-199, L219-221) plus a
  `roomgen.SHOP_DOORS` row: the town's stamp seals the door, `generate_houses.py --shops Sapporo` opens it, and
  `roomgen.OWNED_DOORS` keeps it through a town rebuild, as for Tanukikoji's shops.
- **The blog spot moves one cell west**: `LANDMARKS` `(2, 8)` becomes `(1, 8)`, so `the Sapporo Clock Tower`
  is (38,19), beside the door, as the izakaya's and the crab shop's spots are. Checked in memory: the door is
  then not skipped; with it open an author stands on (38,19), a second on (37,19), the district on (37,19);
  no Sapporo NPC and neither of those cells is in the way by `wanders_in_way`. No one shipped stands there.
- **Art: twelve sprites in `tools/generate_house_art.py`**, not `generate_sapporo_art.py` as the ticket says.
  Every room `generate_houses.py` builds has its art there, Sapporo's own shop floors and the karaoke bar
  included, with the house-look helpers the pieces need (`hl`, `f`, `dot`, `lit`, `glass`, the ramps, `TIMBER`,
  `foyer_wall_on` / `zuihoden_case` / `keep_stair_up` to copy from). `generate_sapporo_art.py` draws street
  pieces under snow through `PIECES` (district, manifest, scenes). #515 made the same call for Zuihoden.
- **Reused as they are**: `home-wood-floor_0_0`, `lobby-mat_0_0`, `lobby-plant_0_0`, and for the benches
  `station-bench-back_0_0` (2x2, timber, seen from behind: its top row is the open seat, `Seats.js` L71, its
  bottom row solid; stood as Flinders stands it, `generate_flinders.py` L103). So **no `Seats.js` change**.
- **The stair is furniture**, roped off, as the gassho farmhouse's ladder: one room per building.
- No NPC, no `shopMenu`, no `Shop.VENUES` row, no light flag (lit day and night, as the foyer).

The rooms (floor cells; room cell = (6 + c, 5 + r); `^` the mat on room (9,10), you arrive on (9,9)):

```
Akarenga (AKARENGA)                          Clock Tower (TOKEIDAI)
wall   w P S s s Q w                         wall   B w M m m V D
  0    . . . # . . .                           0    . . . . . . .
  1    . . . # . m .                           1    . h h . h h .     h the bench's seat (open floor)
  2    . E e # . M .                           2    . H h . H h .     Hh its back (solid)
  3    . . . # . . .                           3    . h h . h h .
  4    L . . # . . L                           4    . H h . H h .
             ^                                            ^
w wall   P Q a portrait (1x2)                w boards   B D an exhibit board (1x2)
Sss the stair (3x2)   # the runner (floor)   Mmm the movement behind glass (3x2)
Ee the map case (2x1)   L a palm             V the window onto the pendulum (1x2)
M the model (1x2: foot here, top on m)       Hh station-bench-back (2x2: foot row here)
```

## Changes

### `tools/generate_house_art.py`

A new section after the keep's (`keep_window`, L4594-4610), headed `# ---- inside Sapporo's Akarenga and Clock
Tower (issue #518; tools/generate_houses.py AKARENGA, TOKEIDAI) ----`. The foyer's rules: half size (32 px a
cell, `hl.canvas`), `f` / `dot` / `lit` only (no `ImageDraw`), tones of `hl.RAMPS`, `TIMBER` and `GLARE` only
(none a `SWAP` key), light from the upper left, `hl.outline(im)` on the case and the model, the wall pieces
and the carpet fill their box. Also: at most 24 colours a sprite (16 for the two plain walls, 8 for the
carpet); `GD[3]` (`f3d890`) only as frame highlights and glints, under 3% of a sprite; no colour on more than
half of a sprite's pixels, the carpet excepted. Every pattern's sideways period divides 32. Add the twelve to
`SPRITES` (L4612) after the keep's rows (label: the key less `_0_0`, and less `-a` / `-b` for the portraits and
the boards) and to the docstring (after Zuihoden's list, L165). Coordinates below
are a guide: tune the pixels on a contact sheet, keep the compositions.

Two helpers, as `foyer_wall_on(im, w)` (L2271), 64 px tall, so each town's wall pieces join:

- `akarenga_wall_on(im, w)`: the foyer's cornice (rows 0-3); white plaster rows 4-37 (`CR[3]`, row 4 `CR[2]`,
  and in every 16 px a moulded panel, a `CR[2]` outline x+2..x+13, y 8..33, which keeps `CR[3]` under half);
  a timber rail (rows 38-39, `TIMBER[3]`, `TIMBER[1]`); a dado of red brick, rows 40-60: courses of 4 rows
  (three of `RD[1]`, the top one of each brick `RD[2]`, then a joint row `OR[0]`), a vertical joint every 8 px,
  shifted 4 px on alternate courses; a skirting (rows 61-63, `TIMBER[1]`, `TIMBER[0]`, `TIMBER[0]`).
- `tokeidai_wall_on(im, w)`: the same cornice; white weatherboards rows 4-39 (boards of 6 rows: five `CR[3]`,
  the lowest `CR[2]`; row 4 `CR[2]`); a rail (rows 40-41, `GN[2]`, `GN[0]`); a painted green wainscot of
  upright boards, rows 42-60 (`GN[2]`, a `GN[1]` groove every 4 px, a `GN[3]` column after it); the skirting.

| key (`_0_0`) | cells | what |
|---|---|---|
| `akarenga-in-wall` | 1x2 | `akarenga_wall_on(im, 32)` |
| `akarenga-in-wall-portrait-a` / `-b` | 1x2 | one function `akarenga_portrait(picture)` as `foyer_poster` (L2426): the wall, a gilt frame `lit(im, 4, 6, 27, 35, GD[2], GD[3], GD[0])`, a 20x26 `hl.pixmap` at (6, 8), the frame's shadow row. Two hand-set head-and-shoulders portraits in oils (as `OPERA` / `SWAN` are set, L2370): **a** a moustached official in a navy uniform (`BL[0]`, `BL[1]`) with gold epaulettes and buttons (`GD[2]`) on a dark brown ground (`TIMBER[1]`); **b** a white-bearded man (`CR[3]`, `CR[2]`) in a black frock coat (`ST[0]`, `ST[1]`) on dark green (`GN[1]`). Faces `CR[2]` shaded `CR[1]`, hair `NT[2]` |
| `akarenga-in-wall-stair` | 3x2 | `akarenga_wall_on(im, 96)`, then a timber surround `lit(im, 10, 6, 85, 63, TIMBER[3], TIMBER[4], TIMBER[1])` round the stairwell (x 14..81, y 10..63, `NT[2]`, the landing in the dark at its top). Eight treads from y 63 up, 5 rows each as `keep_stair_up`'s (L4378: lip, tread, riser; the lower four `TIMBER[5]`, `[4]`, `[2]`, the upper four `[4]`, `[3]`, `[1]`), tread i from x 18+i to 77-i. **The runner** up the middle cell, on tread i x 33+i..62-i: `RD[2]`, `RD[1]`, `RD[0]` (upper four one tone darker), a `GD[1]` pixel column one px inside each edge, so it meets the carpet tile under it. A newel post each side (x 12..17, 78..83, y 34..63, `TIMBER[3]`, lit `[4]`, shaded `[1]`, a ball cap) and a handrail stepping up and inward from each (`TIMBER[4]`, underside `[1]`), balusters hinted under it. **A cord across the foot** between the newels, sagging (the foyer rope's curve, L2462), cream (`CR[2]`, underside `CR[1]`) so it shows on the red, a small card hung at its middle |
| `akarenga-in-carpet` | 1x1 | Floor, fills, tiles up and down: `RD[1]`, the foyer carpet's figure (L2442), a `RD[0]` border on x 0..1 and 30..31, a `GD[1]` stripe on x 3 and x 28 |
| `akarenga-in-case` | 2x1 | `zuihoden_case`'s build (L4218) in timber: a steel frame and cream lining under glass; in it an old map (a `CR[3]` sheet, Hokkaido's outline as a small pixmap in `GN[3]` / `GN[2]`, one `RD[2]` dot for Sapporo), a brass compass (`GD[2]` ring, `GD[1]` shade, `NT[1]` needle) and a pen; the slanted glare; a body `lit(im, 3, 18, 60, 27, TIMBER[2], TIMBER[4], TIMBER[0])` with a brass edge, a label card, short legs. Outlined |
| `akarenga-in-model` | 1x2 | a timber plinth in the foot cell (x 5..26, y 44..61, a label card) under a glass box (x 4..27, y 14..43: `BL[5]` panes, `ST[4]` edges, two `CR[3]` glare streaks) holding the hall in miniature: a stone base, a red-brick body (`RD[1]`, lit `RD[2]`) with two rows of window dots, a slate roof (`ST[1]`, `ST[2]`), the centre gable, the green dome (`GN[3]`, `GN[2]`) on its drum. Outlined |
| `tokeidai-in-wall` | 1x2 | `tokeidai_wall_on(im, 32)` |
| `tokeidai-in-wall-works` | 3x2 | `tokeidai_wall_on(im, 96)`, then a glazed bay: a frame `lit(im, 6, 5, 89, 60, TIMBER[3], TIMBER[4], TIMBER[1])`, inside it (x 9..86, y 8..57) `NT[3]` above row 32 and `NT[2]` below (two tones, so neither passes half). The movement: an iron bed plate (`ST[3]`, y 30..32, x 20..75) on two A-legs (`ST[2]`, `ST[1]`); on it three meshing brass wheels by integer circle test (one helper `wheel(im, cx, cy, r)`: a 2 px rim `GD[2]`, its lower right `GD[1]`, alternate rim pixels dropped for teeth, a cross of spokes, a hub) at (30,22) r 8, (47,20) r 10, (64,23) r 7, an escape wheel (56,13) r 3 and a small white setting dial (`CR[3]`, r 4, `NT[1]` hands) at (18,14); the pendulum below the plate (rod x 47..48 to y 50, a bob r 4 at (47,52), `GD[2]`, `GD[1]`, a `CR[3]` glint); two weights on cables at x 78 and 82 (`ST[3]` lines, `ST[2]` blocks). Over it two glazing bars (`TIMBER[3]`, x 34..35, 60..61) and two slanted `GLARE` streaks 2 px wide |
| `tokeidai-in-wall-window` | 1x2 | the wall and a small window: frame `lit(im, 5, 9, 26, 37, TIMBER[3], TIMBER[4], TIMBER[1])`, the shaft `NT[2]` (x 8..23, y 12..34), the pendulum in mid-swing (a `GD[1]` rod from (15,12) stepping 1 px east every 4 rows, a bob r 3 at (20,30), `GD[2]`, `GD[1]`, a `CR[3]` glint), a `GLARE` streak in its upper left corner, a timber sill (rows 38-39) |
| `tokeidai-in-wall-board-a` / `-b` | 1x2 | one function `tokeidai_board(picture)`: the wall and a notice in a thin `TIMBER[2]` frame (4,7)-(27,37): a `CR[2]` sheet, a picture x 7..24, y 10..23, a `RD[1]` heading stroke and three `ST[2]` text strokes under it. **a** an old sepia photograph (`CR[1]` ground, the hall, its gable and the tower with its pyramid roof in `CR[0]` / `TIMBER[1]`, a `CR[3]` dial); **b** a drawing of the dial (`CR[3]` disc r 6, an `NT[1]` ring, twelve tick pixels, the hands at ten past ten) |

`main()` re-saves every PNG of the file: afterwards `git status` must show only the twelve new PNGs under
`assets/sprites/`. Restore any other PNG that changed in bytes only (`check_generators.py` compares pixels).
Look at them beside what they join before building the rooms:
`python3 tools/house_look.py --sheet /work/media/518-sprites.png --scale 3 assets/sprites/sapporo-akarenga_0_0.png assets/sprites/sapporo-clock-tower_0_0.png assets/sprites/home-wood-floor_0_0.png assets/sprites/station-bench-back_0_0.png assets/sprites/akarenga-in-*.png assets/sprites/tokeidai-in-*.png`.

### `tools/roomgen.py`

`SHOP_DOORS` (L82-99): add `'sapporo-akarenga_0_0': [(3, 5)], 'sapporo-clock-tower_0_0': [(2, 7)]` (the
prefabs' own door cells; `shopfronts.door_sprites` asserts they match) and name Sapporo's two landmarks and
#518 in the comment above (L71-81).

### `tools/shopfronts.py`

L63 comment and L68-69: `'sapporo-akarenga': dict(interior='akarenga'),` and
`'sapporo-clock-tower': dict(interior='tokeidai'),`. `sapporo-tv-tower` and every other row stay.

### `tools/blog_to_npc.py`

L228: `('sapporo-clock-tower_', 'the Sapporo Clock Tower', (1, 8)),   # the pavement west of its door, not in front of it (#518)`.

### `tools/generate_houses.py`

- After `FOYER` (L492), with a comment each (what the room is, the legend above, issue #518, nothing sold):

  ```python
  AKARENGA = dict(wall='wPSssQw',
                  floor=['.......',
                         '.......',
                         '.Ee..M.',
                         '.......',
                         'L.....L'],
                  door=3, sells=False, back='akarenga-in-wall_0_0',
                  ground=lambda c, r: 'akarenga-in-carpet_0_0' if c == 3 else 'home-wood-floor_0_0',
                  kit={'P': ('akarenga-in-wall-portrait-a_0_0', 1, 2), 'Q': ('akarenga-in-wall-portrait-b_0_0', 1, 2),
                       'S': ('akarenga-in-wall-stair_0_0', 3, 2), 'E': ('akarenga-in-case_0_0', 2),
                       'M': ('akarenga-in-model_0_0', 1, 2), 'L': ('lobby-plant_0_0', 1)})
  assert AKARENGA['wall'][AKARENGA['door'] - 1:AKARENGA['door'] + 2] == 'Sss', 'the runner does not lead to the stair'
  TOKEIDAI = dict(wall='BwMmmVD',
                  floor=['.......',
                         '.......',
                         '.Hh.Hh.',
                         '.......',
                         '.Hh.Hh.'],
                  door=3, sells=False, back='tokeidai-in-wall_0_0',
                  ground=lambda c, r: 'home-wood-floor_0_0',
                  kit={'B': ('tokeidai-in-wall-board-a_0_0', 1, 2), 'D': ('tokeidai-in-wall-board-b_0_0', 1, 2),
                       'M': ('tokeidai-in-wall-works_0_0', 3, 2), 'V': ('tokeidai-in-wall-window_0_0', 1, 2),
                       'H': ('station-bench-back_0_0', 2, 2)})
  ```

  A wall entry with rows is a length of the wall; a floor entry with rows is stood on its letter's row, its
  top over the row above (`build_shop` L924-929): the model's glass box, and each bench's seat row.
- `SHOP_LAYOUTS` (L495): add `'akarenga': AKARENGA, 'tokeidai': TOKEIDAI`.
- `SHOP_TYPES` (L499), under a comment (Sapporo's two landmarks, #518: sell nothing; the second field is the
  marker's `type` only): `'sapporo-akarenga': ('Akarenga', 'akarenga', None),` and
  `'sapporo-clock-tower': ('Clock Tower', 'tokeidai', None),`.
- `SHOP_FLAVOUR` (L580): add `'akarenga-in-wall-stair', 'akarenga-in-wall-portrait', 'akarenga-in-case',
  'tokeidai-in-wall-works', 'tokeidai-in-wall-window', 'tokeidai-in-wall-board'`. Not the model: it stands on
  the floor, and `play.js lint` (`flavour-no-front`) holds its front, as the comment at L600 says of the mic.
- Module docstring (L78-159): the two fronts in the list of shopfronts, and a sentence each for `AKARENGA` and
  `TOKEIDAI` after `FOYER`'s.

### `src/utils/Interactions.js`

After Toyama's rules (L172-175), under a comment (Sapporo's Akarenga and Clock Tower, issue #518;
`tools/generate_houses.py` AKARENGA, TOKEIDAI; nothing is sold):

```js
{ kind: 'akarenga-stair', group: 'flavour', pattern: /^akarenga-in-wall-stair/, footprint: true, say: "the red carpet runs up to the governor's old office. the rope across it says not today" },
{ kind: 'akarenga-portrait', group: 'flavour', pattern: /^akarenga-in-wall-portrait/, footprint: true, say: 'a governor of hokkaido in oils and a gilt frame. the moustache alone took a week to paint' },
{ kind: 'akarenga-case', group: 'flavour', pattern: /^akarenga-in-case/, footprint: true, say: 'a map of hokkaido from 1869, the year it got the name. the coast is right. the middle is a guess' },
{ kind: 'akarenga-model', group: 'flavour', pattern: /^akarenga-in-model/, footprint: true, say: 'the hall in miniature, under glass. the real one took two and a half million red bricks' },
{ kind: 'tokeidai-works', group: 'flavour', pattern: /^tokeidai-in-wall-works/, footprint: true, say: 'brass wheels behind glass, turning since 1881. the weights are wound by hand, twice a week' },
{ kind: 'tokeidai-pendulum', group: 'flavour', pattern: /^tokeidai-in-wall-window/, footprint: true, say: 'through the little window: the pendulum, swinging since 1881. it has never once hurried' },
{ kind: 'tokeidai-board', group: 'flavour', pattern: /^tokeidai-in-wall-board/, footprint: true, say: "built in 1878 as the farm college's drill hall. the clock was added three years later" },
```

No other `src/` change.

### `tools/generate_sapporo.py` (comments only)

The docstring (L19-23, L34-36, L90) and the two stamps (L201-208, L226-229): the hall opens into its history
hall and the Clock Tower into the clock's hall, by `generate_houses.py --shops Sapporo` (`roomgen.SHOP_DOORS`,
#518); neither is "sealed: a landmark" any more.

### Map data (rooms touched: `Sapporo`, new `ShopSapporo_5_16`, `ShopSapporo_39_18`; say so in the summary)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Sapporo
python3 tools/config_to_tiled.py ShopSapporo_5_16 ShopSapporo_39_18 Sapporo
node tools/play.js lint ShopSapporo_5_16 ShopSapporo_39_18 Sapporo HokkaidoCity
for r in ShopSapporo_5_16 ShopSapporo_39_18; do node tools/play.js render $r /work/media/518-$r.png; done
```

The generator prints `built    ShopSapporo_5_16 "Akarenga · Sapporo" - sapporo-akarenga, door (5, 16), ...` and
`built    ShopSapporo_39_18 "Clock Tower · Sapporo" - sapporo-clock-tower, door (39, 18), ...`, and no
`skipped` line. Expect in `git diff --stat`: `config.json`, twelve new PNGs, two new `tiled/*.tmj`,
`tiled/sapporo.tmj`. In `config.json`: twelve keys appended to `tilePalette`, twelve entries each in
`spriteMetadata` and `tileNames`; the two rooms; in `Sapporo` only the colliders on 5,16 and 39,18 gone and
two transporters appended (5,16 and 39,18, each to 9,9 of its room). The four other `ShopSapporo_*` rooms, the
lobbies, every other room, `districts` and `devhouse.world` do not change: if anything else does, stop and
find out why. `check_generators.py` says if `assets/map` is stale (not expected: no tile moves); only then
run `python3 tools/make_worldmap.py --pil`.

### Tests

**New `tools/tests/sapporo-landmarks.test.js`** (on `zuihoden.test.js`'s pattern; rooms found by marker:
`r.shop && r.shop.host === 'Sapporo' && String(r.shop.door) === '5,16'` / `'39,18'`). Five tests, each name
starting `sapporo landmarks:` and ending `(#518)`:

1. **The doors**: each prefab has one door point (`[224, 352]` for the hall, `[160, 480]` for the tower);
   `roomgen.py`, `shopfronts.py` include the rows as written above and neither family with `dict(shut=`;
   `generate_houses.py` matches `/SHOP_LAYOUTS = \{[^}]*'akarenga': AKARENGA[^}]*'tokeidai': TOKEIDAI/`. In
   `Sapporo`: no collider on `5,16`, `5,17`, `39,18`, `39,19`; one hidden transporter on each door to its room
   at 9,9; `4,16`, `6,16`, `38,18`, `40,18` solid. `blog_to_npc.py` includes the `(1, 8)` row, and (38,19) is
   neither a door nor the cell south of one.
2. **The Akarenga's hall** (layout key `akarenga`): name `Akarenga · Sapporo`; `interior`,
   `shopEnabled === false`, no `shopMenu`, `npcs` empty; `shop` exactly `{ host: 'Sapporo', door: [5, 16], type: 'akarenga' }`;
   boundary `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters
   `[[9, 10, 'Sapporo', 5, 17, true]]`. Collidables exactly: `6,3` and `12,3` wall, `7,3` portrait-a, `8,3`
   stair, `11,3` portrait-b, `7,7` case, `11,6` model, `6,9` and `12,9` `lobby-plant_0_0`. Over Floor
   `[['9,10', 'lobby-mat_0_0']]`; Other and Tops empty. Floor: `akarenga-in-carpet_0_0` on x 9, y 5..10,
   `home-wood-floor_0_0` on the rest of x 6..12, y 5..9. Colliders exactly: x 6..12 on rows 3-4, `7,7`, `8,7`,
   `11,7`, `6,9`, `12,9`. No other room holds an `akarenga-in-` tile.
3. **The clock's hall** (layout key `tokeidai`): name `Clock Tower · Sapporo`; the same flags; `shop`
   `{ host: 'Sapporo', door: [39, 18], type: 'tokeidai' }`; the same boundary; transporters
   `[[9, 10, 'Sapporo', 39, 19, true]]`. Collidables exactly: `6,3` board-a, `7,3` wall, `8,3` works, `11,3`
   window, `12,3` board-b, `station-bench-back_0_0` on `7,6`, `10,6`, `7,8`, `10,8`. Floor
   `home-wood-floor_0_0` on x 6..12, y 5..9 and `9,10`. Colliders exactly: x 6..12 on rows 3-4 and `7,7`,
   `8,7`, `10,7`, `11,7`, `7,9`, `8,9`, `10,9`, `11,9`. `world.seatAt` on each of `7,6`, `8,6`, `10,6`,
   `11,6`, `7,8`, `8,8`, `10,8`, `11,8` is kind `bench`, not solid. No other room holds a `tokeidai-in-` tile.
4. **Walked, and what says a line** (`worldWith(true)`, as the concourse test of
   `landmark-interiors.test.js` L124-141): `enter('Sapporo', 5, 17)`, `step('n')` is transported into the hall
   at 9,9; four more move to 9,5 and the fifth does not move and its interaction is `akarenga-stair`; from
   `enter(key, x, y)` a `step('n')` gives `akarenga-portrait` at 7,5 and 11,5, `akarenga-case` at 7,8,
   `akarenga-model` at 11,8; `step('s')` from 9,9 lands on Sapporo 5,17. The same for the tower from
   `enter('Sapporo', 39, 19)`: `tokeidai-works` from 9,5, `tokeidai-pendulum` from 11,5, `tokeidai-board` from
   6,5 and 12,5, out onto 39,19. `Interactions.match` gives the seven kinds, group `flavour`, `footprint`,
   `say` lower case and 1..100 characters; `null` for the two plain walls, the carpet and
   `station-bench-back_0_0`; no hit in either room has group `shop` or `career`. `world.lint(key)` has no
   errors and no warns for both rooms.
5. **The art** (`zuihoden.test.js` L141-189, with `4b6396` added to the palette as the foyer's test does):
   sizes in cells `wall` [1,2], `wall-portrait-a` / `-b` [1,2], `wall-stair` [3,2], `carpet` [1,1], `case`
   [2,1], `model` [1,2]; `tokeidai` `wall` [1,2], `wall-works` [3,2], `wall-window` [1,2], `wall-board-a` /
   `-b` [1,2]; exactly these twelve keys under the two prefixes in `spriteMetadata`; anchors; `tileNames`
   (the key less `_0_0` and a trailing `-a` / `-b`); pixel-doubled; alpha 0 or 255; only ramp tones, `TIMBER`,
   the ink and the glare; the case and the model edged in ink, the rest fill their cells; the colour limits
   above; `f3d890` under 3%; no colour over half but on the carpet. Each town's wall pieces share rows 0-3 and
   61-63 (half size) with its plain wall; the two portraits differ, and so do the two boards.

**`tools/tests/sapporo.test.js`**: L82-83, the hall is open: `!solid(5, 16)` and `doorAt(5, 16).targetRoom`
is the room whose marker door is 5,16 (comment naming #518). L398, the list of `ShopSapporo` rooms gains
`ShopSapporo_39_18` and `ShopSapporo_5_16` (sorted as strings: after `_36_37`, and last). Update the header
comment where it calls the hall sealed.

**`tools/test_blog_to_npc.py`**, in `test_spots`: `b.find_spots(cfg)['Sapporo · the Sapporo Clock Tower']` is
`('Sapporo', 38, 19)`, and no transporter of Sapporo stands on that cell or the one north of it.

`shopfronts.test.js` needs no edit once the two rows leave the docs table. If the full run shows another test
that counts Sapporo's doors or sprites, update the count, not what it asserts.

### Docs

- `docs/landmarks-and-towns.md`: delete the two Sapporo rows of "Sealed landmarks" (L181-182; the test fails
  otherwise) and add both to "Already open" (L201-206). The Sapporo bullet (L960-968): the hall's door (5,16)
  opens into `Akarenga · Sapporo` and the Clock Tower's (39,18) into `Clock Tower · Sapporo` (#518, see Shop
  floors). L1224: `the Sapporo Clock Tower` stands beside the door, (38,19). "Shop floors": the two rooms in
  "Applied to Sapporo" (L1470-1471); after the "Two landmarks" bullet (L1588) a bullet for `AKARENGA` and
  `TOKEIDAI`: the plans in a sentence each, the twelve sprites, the seven lines, the benches being
  `station-bench-back` (the seat is its top row), the stair being furniture; in "It sells" (L1703) the two
  among the rooms with no `shopMenu`.
- `docs/generators-and-checks.md`: after Zuihoden's paragraph (L638-641), the twelve `akarenga-in-*` /
  `tokeidai-in-*` sprites, their rules and `tools/tests/sapporo-landmarks.test.js`.

## Data and interfaces

- `config.json`: `tilePalette` +12 (appended), `spriteMetadata` +12 (`anchorX = 32 / width`,
  `anchorY = 32 / height`), `tileNames` +12.
- Rooms: `ShopSapporo_5_16` (`shop: {host: 'Sapporo', door: [5, 16], type: 'akarenga'}`) and
  `ShopSapporo_39_18` (`shop: {host: 'Sapporo', door: [39, 18], type: 'tokeidai'}`); both `interior: true`,
  `shopEnabled: false`, no `shopMenu`. `Sapporo`: two hidden transporters, two colliders fewer.
- `roomgen.SHOP_DOORS` +2, `SHOP_TYPES` +2, `SHOP_LAYOUTS` +2, `SHOP_FLAVOUR` +6, `FRONTS`: two rows from
  `shut` to `interior`; `LANDMARKS`: one stand cell; `Interactions`: seven `flavour` rules. No save field, key
  binding, overlay, seat rule or room rename.

## Tests

While working: `node tools/test_game.js sapporo landmarks shopfronts seats hokkaido clerks`. Once, before
committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
python3 tools/rehearse_blog.py        # two rehearsal posts stand at the Clock Tower spot
node tools/play.js check              # `node tools/play.js wanderers Sapporo` must still name nobody
python3 tools/check_generators.py     # generate_sapporo, generate_houses and generate_house_art must be no-ops
python3 tools/sync_cities.py --check
python3 tools/shopfronts.py           # both listed `open -> ShopSapporo_... (akarenga | tokeidai)`, 0 problems
node tools/browser/regress.js         # nothing in it enters these rooms; run it unchanged
```

In `play.js`: `goto Sapporo 5 17`, `move n` (in the hall at 9,9), `move n 5` (the stair's line), out;
`goto Sapporo 39 19`, `move n`, `move n 5` (the movement's line), out; `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), with real keys at desktop size,
then `?touch=1` at 667x375 and 375x667 with touches: from Sapporo Station walk west to the hall's forecourt
and in at (5,16); bump both portraits, the stair, the case from two sides and the model; walk behind the
model (5,1 of the floor); walk out. Walk to the Clock Tower along Kita-Odori's pavement and in at (39,18);
bump the movement, the window and both boards; walk onto a bench's seat from the side and from the north
(you sit facing the movement, the back drawn over your legs) in both rows; walk out. Once, come the other
way: from Route 12 over the seam (Sapporo 55,31..33; #513's lane no longer exists) along Minami-Odori, up the
east street and in at the tower. Look that the whole back wall shows on the landscape phone from the top
rows, and that nothing sits under the HUD bar. Screenshots to `/work/media/`: each door from the street, each
room at desktop and both phone sizes, somebody seated. `node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **The art file is not the one the ticket names** (see Approach). If the owner wants it in
  `generate_sapporo_art.py`, the functions move as they are; nothing else changes.
- **The art is specified, not drawn.** Likeliest failures: the half rule on the plain walls (the plaster's
  panels and the weatherboards' shadow rows are what keep white under half) and on the movement's dark ground
  (two tones); 24 colours on the stair and the movement (drop the balusters, then the setting dial). The stair
  must read as a stair seen from in front: compare it with `okayama-keep-in-stair-up`.
- **Names**: `Akarenga · Sapporo` follows the district (`Akarenga block`) and fits a phone's bar; "Government
  hall" (15) also fits if the owner prefers English. `tokeidai` is only a key and a sprite prefix.
- **Benches by the door**: the back row's benches stand either side of the arrival cell. If that reads as
  cramped in the screenshots, drop the last floor row's two (`'.......'`) and update test 3; do not move the door.
- **A bench reused from the station kit**: timber and from behind, so it suits the hall, and it needs no seat
  rule. If it looks out of place beside the green wainscot, say so rather than drawing a new one here.
- **The model is walked behind** (its top cell is floor), as the Toyama museum's works are.
- **Other Sapporo work** (#479's survey, #485's board, anything on `config.json`): whoever lands second
  re-runs the map commands after merging instead of merging `config.json` by hand.
- **The TV Tower stays shut** (`sapporo-tv-tower`, no door point): not this ticket.
