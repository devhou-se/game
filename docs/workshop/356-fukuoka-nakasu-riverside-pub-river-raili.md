# Fukuoka Nakasu riverside: the pub, the river railing and the gate in the house look (#356, part 1 of 4 of #311)

## Context

`gamev2/tools/generate_fukuoka_town_art.py` draws four Nakasu pieces that predate the house look: the
mock-Tudor pub, the riverside railing, the same railing with a lantern post, and the district's neon gate.
Today the pub has a side-view roof and lit amber windows, the gate is drawn in `ff5fa8` / `5fe6f0` /
`ffd84a` with `ellipse` and `polygon`, the outline is `INK`, and almost no colour is one of the pack's.

The outcome is the same four sprites redrawn in the house look ("House look: GuttyKreum" in
`gamev2/docs/generators-and-checks.md`), with the same keys, sizes, anchors, solid and walk cells and glow
data. `neon_bar` (#354) and every other sprite are not touched.

Facts the implementer needs:

- **None of these sprites is in the game yet.** No `fukuoka-*` town-art key is in `config.json` or a room.
  Nothing a player sees changes, the world map does not change, no map data is touched. "A render of
  Nakasu" is the tool's own preview (Tests).
- **Line numbers and helpers below are `origin/master`'s.** This branch was cut 39 commits behind it and
  lacks what #318 and #362 landed: `pane` imported at the Momochi section (line 1914),
  `_slant(d, x0, y0, x1, y1, w, c, lo)`, `_ground_shadow(px, x0, x1, y0, insets)` (lines 1931-1945), and
  the tool in `check_generators.py`'s `ART_TOOLS`. If the branch has them when you start, use them
  (`_slant` with `lo` equal to `c`; `_ground_shadow` paints `B_SHADE`, the same colour as `N_SHADE`, and
  Python resolves both at call time, so the Nakasu functions may sit above them). If it does not, do not
  copy the Momochi block: add `from generate_sendai_art import pane  # noqa: E402` to the Nakasu palette
  block and two helpers there, `_n_slant` and `_n_shadow`, with the bodies given below.
- Every run rewrites all of the tool's PNGs with the same pixels in a different encoding (#379). Commit only
  the four PNGs whose pixels changed (Tests).
- Sibling tickets edit the same file (#348, #349, #351, #353, #354, #358, #360). Keep the diff inside
  `leaded`, `pub`, `rail_run`, `river_rail`, `nakasu_gate` (master lines 1109-1286), the palette block put
  directly above `leaded`, and the four `PIECES` rows. Do not edit `neon`, `dim`, `kana`, `text`, `star`,
  `footing`, `lit_window`, `bar`, `grounded` or the file-level imports and colours (`PUBG*`, `NEON_*`,
  `GRAN*` stay, unused by these four).

## Approach

The look as the pieces already on master have it (Sendai's `pub`, `kushida_hall`, `beach_house`, the yatai):

- **Pack colours only** (a colour found in a sheet under `art-source/GuttyKreum`); no `ffffff`, `000000`,
  `2b373c`.
- The pub's roof is **seen from above**; walls, the gate and the railing from the front; lit from the upper
  left (lit top rows and left columns, shaded bottom rows and right columns, far east end one tone darker).
- Glass is `pane()`: dark `2c2d51`, slanted glare, shaded head. Lamps, bulbs and lantern light are the
  pack's dim gold `c6a663` with a `f3d890` heart. The night glow comes from the unchanged `lit` spots.
- Neon by day is the pack's own sign colours on a dark scanline board: pink `ff9b92`, blue `7db9fa`.
- `outline(im, NAVY)`, then a shadow of `rgb('2a3151', 90)` painted only into still-transparent pixels on
  the bottom two rows. No `grounded(...)`. The railing gets no shadow: it fills its cell to the bottom row
  and tiles.
- **Rectangles, points and per-pixel integer tests only.** No `ellipse`, `polygon`, `star()`, slanted or
  `width=` `d.line`, no `math` in these functions.
- Composition is kept: every window, the door, the board, the moon and the post lights stay where the `lit`
  spots are, so the glow data is unchanged.

Prototyped (the numbers below are from it; images in `/work/media/`, named in Tests): all four are 100%
pack colours; pub 28 opaque colours, gate 14, railing 6, lantern railing 15.

One choice: the railing's pickets become **2 px balusters every 8 px** instead of 1 px every 4 px. With an
outline round each, 4 px spacing closes into a mesh; at 8 px the bank shows through, as the pack's own
guard rail does.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

Coordinates are drawn pixels (32 a cell; `build()` doubles), inclusive, a guide to within 2 px except
where a cell or a join is named.

**Palette, directly above `leaded`** (section-local names, as #318's `B_*`):

```python
N_SHADE = rgb('2a3151', 90)
N_SLATE_HI, N_SLATE, N_SLATE_LO, N_SLATE_DK = rgb('698592'), rgb('5b6c79'), rgb('444f5e'), rgb('2a3151')
N_STONE_HI, N_STEEL_HI, N_STEEL, N_STEEL_LO, N_IRON, N_IRON_LO = (
    rgb(c) for c in ('dae2e4', 'a4b0b5', '848295', '575f79', '47485d', '2a2636'))
N_BRICK_HI, N_BRICK, N_BRICK_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
N_PLASTER, N_PLASTER_LO, N_PLASTER_DK = rgb('fafcfd'), rgb('e4cecc'), rgb('be9e8c')
N_GREEN_HI, N_GREEN, N_GREEN_LO, N_GREEN_DK = rgb('6c8e7f'), rgb('506b6b'), rgb('395050'), rgb('2e4040')
N_GOLD_HI, N_GOLD, N_GOLD_LO = rgb('f3d890'), rgb('c6a663'), rgb('a7843b')
N_OX, N_OX_LO = rgb('83374f'), rgb('5b283b')
N_WOOD, N_LEAF = rgb('86624f'), rgb('93c297')
N_PINK, N_PINK_DK = rgb('ff9b92'), rgb('83374f')
N_CYAN, N_CYAN_LO = rgb('7db9fa'), rgb('314b8e')
N_NIGHT, N_NIGHT_HI = rgb('191c2a'), rgb('2c2d51')
```

`N_SHADE` is needed only by the fallback. Fallback helper bodies (only if the branch lacks #318's):
`_n_slant(d, x0, y0, x1, y1, w, c)`: for `n` in `0..steps` (`steps = max(|dx|, |dy|)`), a `w`-wide one-row
rectangle at `(x0 + dx * n // steps, y0 + dy * n // steps)`. `_n_shadow(px, x0, x1, y0, insets)`: for each
row from `y0`, one per inset, fill `x0 + inset .. x1 - inset` with `N_SHADE` where `px[x, y][3] == 0`.

**`leaded(d, x0, y0, x1, y1, nx, ny)`** (replaces the lit one; `pub` is its only caller): the box in
`N_IRON_LO`, `pane()` inset 1 px, then `nx - 1` vertical and `ny - 1` horizontal 1 px glazing bars in
`N_IRON_LO` at even divisions.

**`pub()`**, `canvas(4, 4)`, door still cell `[2, 3]`:

| Rows | What |
|---|---|
| 1-38, x 2-125 | The roof seen from above. Ridge cap rows 1-3 (`N_STEEL`, top row `N_STEEL_HI`, bottom `N_STEEL_LO`). Slates rows 4-34, per pixel with `k = (y - 4) % 4`, `j = (x + ((y - 4) // 4) * 3) % 6`: `N_SLATE_LO` if `k == 3 or j == 0`, `N_SLATE_HI` if `k == 0 and j == 1`, else `N_SLATE`. Eave rows 35-36 `N_SLATE_LO`, 37-38 `N_SLATE_DK`. A short cross ridge x 62-65, rows 2-8, running to the gable's peak. Columns 120-125 one tone darker. |
| 4-23, x 97-114 | The brick stack on the roof: `N_BRICK` x 98-111, rows 6-20, courses every 3 rows and staggered joints in `N_BRICK_LO`, left column `N_BRICK_HI`; a steel cap rows 4-6 with two `N_IRON_LO` pots; its shadow in `N_SLATE_LO` 3 px below and to the right. |
| 5-39 | The gable standing in front of the roof: rows 8-39, `half = (y - 6) * 26 // 34` either side of x 64, `N_PLASTER`; 4 px barge boards along both rakes (`N_IRON` left with an `N_STEEL_LO` outer pixel, `N_IRON_LO` right); king post x 63-64; collar rows 28-29 with one `N_PLASTER_LO` row under it; two 2 px struts from (62, 30) to (52, 39) and (65, 30) to (75, 39); `leaded(58, 14, 69, 25, 2, 2)`. |
| 40-73, x 6-121 | The upper storey: `N_PLASTER`; plates rows 40-42 and 70-73 and 3 px posts at x 6, 30, 54, 73, 97, 119 in `N_IRON_LO`, their top row / left column `N_IRON`; one row (43) and one column right of each post in `N_PLASTER_LO`; braces 2 px wide, (9, 69)-(28, 43), (100, 69)-(119, 43), (33, 43)-(52, 69), (76, 43)-(95, 69); plaster in x 110-121 turned to `N_PLASTER_LO`. Windows `leaded(x0, 46, x0 + 15, 62, 3, 3)` at `x0` 34 and 79; a flower box under each, rows 63-66, `N_GREEN_LO` over `N_GREEN_DK`, flowers `N_BRICK_HI` / `N_GOLD_HI` and `N_LEAF` points. |
| 46-67, x 57-71 | The hanging sign on an `N_IRON_LO` bracket: `N_GOLD` frame (right and bottom `N_GOLD_LO`), `N_GREEN_LO` field, an oak: the disc `dx² + dy² <= 17` about (64, 56), `N_LEAF` where `dx + dy < -1` else `N_GREEN_HI`, trunk `N_WOOD`. |
| 74-88, x 4-123 | The fascia: `N_GREEN_LO`, row 74 `N_GREEN_HI`, row 75 `N_GREEN`, rows 87-88 and x 118-123 `N_GREEN_DK`; `N_GOLD_LO` rules on rows 77 and 85; `ctext(d, 'THE OLD OAK', 64, 78, N_GOLD_HI)`. |
| 89-122, x 6-121 | The front: `N_GREEN_LO`, rows 89-90 `N_GREEN_DK` (the fascia's shade); 4 px pilasters at x 6, 60, 92, 118 (`N_GREEN_HI`, `N_GREEN`, `N_GREEN`, `N_GREEN_DK` columns, a gold capital rows 89-91). `leaded(11, 93, 58, 111, 6, 2)` with a 2 px mullion at x 34-35; `leaded(97, 93, 116, 111, 3, 2)`; an `N_WOOD` bar seen through the bottom of each (rows 108-110); recessed stall-riser panels rows 114-120. |
| 91-122, x 65-90 | The door (cell 2): case `N_GREEN_DK`; fanlight `leaded(66, 91, 89, 98, 4, 1)`; leaf x 67-88, rows 99-122 in `N_OX`, right column and four sunk panels edged `N_OX_LO`; knob `N_GOLD_HI`, kick plate `N_GOLD`. Lamps at x 62 and 93, rows 92-98: `N_IRON_LO` cap, `N_GOLD` body, `N_GOLD_HI` heart. |
| 108-123, x 44-56 | The ALE board: `N_WOOD` frame, `N_SLATE_DK` slate, `text(d, 'ALE', 46, 111, N_PLASTER_LO)`, an `N_GOLD` rule. |
| 123-125, x 4-123 | The step: `N_STEEL_HI`, bottom row and a joint every 16 px `N_STEEL`. |

Then `outline(im, NAVY)` and the shadow: rows 126-127, x 3-124, insets `(0, 2)`.

**`rail_run(d, y, x0=0, x1=31)`**, signature and footprint unchanged (stands on `y + 19`; rails and kerb
run the full width so cells join):

- Kerb rows `y+15..y+19`: `N_STEEL_HI`, top row `N_STONE_HI`, bottom row `N_STEEL`, an `N_STEEL` joint
  every 16 px.
- Balusters at `x0 + 8, + 16, + 24`, 2 px wide, rows `y+3..y+14`: `N_STEEL_LO` then `N_IRON`.
- Lower rail row `y+11` in `N_IRON`. Top rail rows `y..y+2`: `N_STEEL`, `N_STEEL_LO`, `N_IRON`.
- West post x `x0..x0+1`, rows `y-1..y+14`: `N_STEEL` then `N_STEEL_LO`, cap row `y-2` `N_STEEL_HI`.

**`river_rail(lanterns=False)`**: canvas, `oy` and `rail_run(d, oy + 11)` as now; `outline(im, NAVY)`. With
lanterns (1x2):

- Standard x 15-17, rows 10 to `oy + 25` (`N_STEEL`, `N_STEEL_LO`, `N_IRON`); foot x 14-18, rows
  `oy+22..oy+26`; cross arm x 3-29, rows 11-13 (lit top, `N_IRON` underside); collar x 14-18, rows 7-9; an
  `N_GOLD` finial at (16, 5)-(16, 6); braces as points, (9 + k, 14 + k) and (23 - k, 14 + k), k 0-5.
- Two paper lanterns at x 3 and x 20, each 9 wide from row 14: hanger and cap rows 14-17 in `N_IRON_LO`;
  drum rows 18-31 with the corner pixels clear, left column `hi`, right column `lo`, a dim gold middle
  (`N_GOLD` x+1..x+7, rows 21-28, `N_GOLD_HI` heart), `lo` ribs every 2 rows, a small mark; cap rows 32-33;
  an `N_GOLD` tassel rows 34-36. Left: body `N_BRICK_HI`, hi `e78d7b`, lo `N_BRICK`. Right: body
  `N_PLASTER_LO`, hi `N_PLASTER`, lo `N_PLASTER_DK`, mark `N_BRICK_HI`.

**`nakasu_gate()`**, `canvas(4, 4)`:

| Where | What |
|---|---|
| Posts, `x0` 7 and 113, 8 wide, rows 30-122 | `N_STEEL_LO`, left 2 columns `N_STEEL`, right 3 `N_IRON`. Feet x `x0-3..x0+10`, rows 118-125: `N_IRON`, top row `N_STEEL`, right 3 columns `N_IRON_LO`. Lights rows 62-117: a point at `x0 + (y - 62) % 8`, `N_PINK` / `N_CYAN` by `((y - 62) // 8) % 2`. |
| Arc, rows 6-30 only (it springs from the board's top) | `band(x, y)`, with `dx = x - 64`, `dy = y - 62`: `dx² * 3025 + dy² * 3600 <= 3600 * 3025 and dx² * 2401 + dy² * 2916 > 2916 * 2401`. A band pixel is `N_STEEL` if the pixel above is not in the band, `N_IRON` if the pixel below is not, else `N_STEEL_LO`. Bulbs: for x 16, 24 .. 112, a 2x2 square 2 rows under the band's top at that column, `N_GOLD` and `N_GOLD_HI` alternately. |
| Board (10, 30)-(117, 62) | Steel housing 1 px (`N_STEEL_HI` top, `N_STEEL` left, `N_IRON` right and bottom); face rows 31-61 in scanlines of `N_NIGHT` / `N_NIGHT_HI`; a frame at (12, 32)-(115, 60) with `N_CYAN` top and bottom rows and `N_CYAN_LO` sides; `neon(d, lambda dx, dy, c: kana(d, ['na', 'ka', 'su'], 30 + dx, 36 + dy, c, 3), N_PINK, N_PINK_DK)`. |
| Moon and stars, rows 9-27 | Moon per pixel: inside `(x - 64)² + (y - 18)² <= 68` and outside `(x - 69)² + (y - 16)² <= 62`; `N_GOLD_HI` where `(x - 64) + (y - 18) < 2`, else `N_GOLD`. Three four-point stars built from rectangles: (79, 17) `N_CYAN`, (46, 21) `N_PINK`, (89, 25) `N_GOLD_HI`. |
| Under-board (30, 67)-(97, 78) | 1 px chains at x 34 and 93, rows 63-66, `N_IRON`; housing and scanline face as the board; `neon(d, lambda dx, dy, c: ctext(d, 'NAKASU', 64 + dx, 69 + dy, c), N_CYAN, N_CYAN_LO)`. |

Then `outline(im, NAVY)` and a shadow at each foot: rows 126-127, x 3-18 and x 109-124, insets `(0, 2)`.
`neon()` is called as it is (it only draws the tube twice); `dim()` is not used.

**`PIECES`**: keys, functions, sizes, `door`, `solid`, `walk`, `lit` unchanged. Rewrite the four
descriptions to say what is drawn:

- pub: a slate roof seen from above with a brick stack; a black-and-white half-timbered gable standing in
  front of it and a half-timbered upper storey; leaded windows of dark glass with flower boxes; the rest as
  now (bottle-green front, THE OLD OAK in gold, an invented name; the oak sign; oxblood door with brass
  under a fanlight, third cell; brass lamps; the ALE board; not Sendai's red-fascia pub).
- railing: steel balusters under a round top rail on a granite kerb; the rest as now.
- lantern railing: a steel standard with a cross arm and two paper lanterns lit dim gold through the middle
  (red, and cream paper with a red mark); keep the `-lanterns` / DayNight sentence and the spacing advice.
- gate: "pink and cyan" becomes "pink and blue", "bulbs" becomes "gold bulbs", "cyan" becomes "blue"; the
  rest as now.

The docstrings of `pub` and `nakasu_gate` are brought in line. The file header's four Nakasu lines stay as
they are: they remain true.

### `gamev2/assets/sprites/`

Four PNGs change: `fukuoka-pub_0_0`, `fukuoka-river-rail_0_0`, `fukuoka-river-rail-lanterns_0_0`,
`fukuoka-nakasu-gate_0_0`. Every other PNG the tool rewrites is restored with `git checkout`.

### `gamev2/tools/tests/fukuoka-nakasu-art.test.js` (new)

Its own file, so sibling tickets' tests do not conflict; modelled on `fukuoka-beach-art.test.js` (copy its
`read`, `hex` and `packColours`; if the branch lacks that file, take it from `origin/master`).

## Data and interfaces

None. No `config.json`, `tiled/`, `devhouse.world`, world map or `src/` change; no rooms are touched. The
tool's `--manifest` output changes only in the four descriptions. `leaded`'s signature changes; `pub` is
its only caller. `rail_run` and `river_rail` keep theirs.

## Tests

The new test file, one test, for the four keys:

1. Sizes: pub and gate 256 x 256, railing 64 x 64, lantern railing 64 x 128.
2. Every pixel with alpha > 0 is a pack colour and not `ffffff` / `000000`; each sprite has `172459` (the
   outline); the only half-clear pixels are `2a3151` at alpha 90, present in the pub and the gate and
   absent from both railings.
3. Distinct colours (alpha > 0): pub at most 30, gate at most 18, railing at most 8, lantern railing at
   most 16.
4. The pub has more than 2500 px of `2c2d51` (dark glass; 3696 in the prototype) and has `c6a663`; the gate
   has `ff9b92` and `7db9fa`; the lantern railing has `c6a663`.
5. The run joins: in both railings, columns 0 and 63 are opaque on the top rail (file rows 22-27, plus 64 in
   the lantern one) and the kerb (file rows 52-61, plus 64).

Run, from `gamev2/`:

```bash
python3 tools/generate_fukuoka_town_art.py --scenes /tmp/fk --sheet /tmp/fk/sheet.png   # rewrites every PNG (#379)
node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check
python3 tools/check_generators.py; python3 tools/sync_cities.py --check
```

- **Pixel comparison before committing**: for each PNG `git status` lists under `assets/sprites`, compare
  its RGBA bytes with `git show HEAD:gamev2/<path>` (Pillow, `convert('RGBA').tobytes()`). Exactly the four
  keys may differ; `git checkout` every other one. The tool must print the same keys and sizes as before.
- `check_generators.py` shows no DRIFT once the four PNGs are committed (on master it runs this tool; on
  this branch it does not yet, and the pixel comparison stands in for it).
- **Look at the renders**: `/tmp/fk/fukuoka_art_nakasu.png` and `_night.png`, and the pieces on the
  `--sheet`, at full size (desktop) and at half size or a 390 px wide crop (a phone). Check: the roof reads
  as seen from above with the gable in front; the pub is not Sendai's; the bank shows through the railing
  and a run has no seam; the lantern halos and every glow spot sit on a lamp, window, the board, the moon
  or the post lights at night. Compare against the sheets on a contact sheet
  (`tools/house_look.py --sheet`), keeping pack crops out of the repository and out of `/work/media/`.
  Save the renders to `/work/media/`. Already there: `356-before-nakasu-scene.png`,
  `356-four-sprites-before-above-prototype-below.png`, `356-prototype-nakasu-scene.png`,
  `356-prototype-nakasu-scene-night.png`, `356-prototype-nakasu-phone-width.png`.
- **Browser**: nothing in the game uses these sprites, so the browser regression has nothing new to
  assert. Boot the game once in Fukuoka on desktop and a phone size, confirm it is unchanged and the console
  is clean, and say in the summary that the sprites are not yet placed.

Commit: `gamev2: <what changed, in plain words> (#291)`, one commit, no attribution lines, no rooms touched.

## Risks and open questions

- **Balusters instead of pickets** (Approach) changes the railing's look more than a recolour. If the owner
  wants the fine pickets back, restore `range(x0 + 4, x1, 4)` with 1 px pickets; nothing else depends on it.
- **Neon by day is quieter**: the pack has no saturated magenta or cyan, so the gate's tubes are `ff9b92`
  and `7db9fa` and the night glow (unchanged `lit` spots, `PINK_C` / `CYAN_C`) carries the colour. #354
  redraws `neon_bar` beside it; whichever lands second should check the two read as one street.
- **Colour count**: the pub's 28 is over the recipe's 24 for a large sprite, in line with what is on master
  (Kushida 27, the beach cafe 32). Test 3 holds it at 30.
- **Merge conflicts** with the sibling tickets in the same file: kept low by the section-local palette, by
  not touching shared helpers, and by the test having its own file. If the fallback helpers are added and
  #318's are then merged in, both sets exist under different names; a later tidy can drop the `_n_` pair.
- **Encoding churn (#379)**: committing every rewritten PNG would bury the change and conflict with every
  sibling; the pixel comparison prevents it.
- The `lit` spots are only used by the tool's night preview until #219 registers the sprites; they stay
  right because no lit part moved.
