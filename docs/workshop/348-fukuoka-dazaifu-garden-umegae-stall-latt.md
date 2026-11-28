# Fukuoka Dazaifu garden: umegae stall, lattice cafe, stone lantern and ox in the house look (#348)

## Context

Part 1 of 5 of #323 (parent #291). `gamev2/tools/generate_fukuoka_town_art.py` draws four Dazaifu pieces
in the old look: off-pack colours (56 in the stall, 40 in the cafe), frontal roofs, lamplit glass, a black
`INK` outline, alpha-blended steam and ellipse shadows. They are to be redrawn in place in the house look
("House look: GuttyKreum", `gamev2/docs/generators-and-checks.md`), as #303 did for the yatai and lantern
post in `generate_fukuoka_art.py`:

| Function | Key | Cells | Drawn px |
|---|---|---|---|
| `umegae_stall()` | `fukuoka-umegae-stall_0_0` | 3x3 | 96 x 96 |
| `lattice_cafe()` | `fukuoka-lattice-cafe_0_0` | 4x4 | 128 x 128 |
| `stone_lantern()` | `fukuoka-stone-lantern_0_0` | 1x2 | 32 x 64 |
| `ox_statue()` | `fukuoka-ox-statue_0_0` | 2x2 | 64 x 64 |

Facts found while exploring, which change how "done" is checked:

- **Nothing in the game uses these sprites.** None of the four keys is in `config.json`, a `.tmj`, a prefab
  or a test (#219 will place them). So no map, world map or `config.json` change, and nothing a player sees
  changes. There is also **no "Dazaifu" room** (Fukuoka's rooms are `Fukuoka`, `FukuokaStation`, ...): the
  ticket's `play.js render Dazaifu` cannot show them. The tool's own preview does: `--scenes` writes
  `fukuoka_art_dazaifu.png` and `fukuoka_art_dazaifu_night.png` with all four placed.
- **The tool is not in `check_generators.py`, and rerunning it rewrites all 112 of its PNGs** with a
  different encoding and identical pixels (#379, open). Only the four PNGs may be committed.
- Eight sibling tickets edit the same file (#318, #349, #351, #353, #354, #356, #358, #360).

A design-stage prototype was drawn and rendered to settle the palettes and coordinates below
(`/work/media/348-prototype-sprites.png`, `348-prototype-dazaifu-scene.png`, `...-scene-night.png`; before:
`348-before-sprites.png`, `348-before-dazaifu-scene.png`). It is not in the repository; the specification
below is what it drew.

## Approach

Rewrite the four function bodies only. Rules, the same as #303 and the sibling design for #318:

- **Pack colours only** (the palette below; any other colour of the sheets may be used). Never `ffffff`,
  `000000` or `2b373c` (not in the pack, #378). So no file-level `WHITE`, `WARM`, `LIT`, `GRAN*`, `CEDAR*`,
  `DWOOD*`, `BRONZE*`, `XRED*`, `PAPER*`, `SOOT`, `DZ_P` in these four functions.
- **Rectangles, points and pixel access only**: no `ellipse`, `polygon`, `arc`, `chord`, slanted or wide
  `line` (they vary by Pillow version). Round shapes come from whole-number loops (`g_mound`, row spans).
  So these functions no longer call `roof()`, `bar()`, `noren()`, `person()`, `plum_crest()`, `footing()`,
  `timber_posts()`, `puff()`, `shade()` or `grounded()`. `kana()` and `text()` (rectangles) stay.
- **Roofs seen from above**; dark glass by `pane()`; lamps `c6a663` with a `f3d890` heart; light from the
  upper left; no flat face (courses, boards, ribs, or a lit row and a darker part joined by one dithered row).
- **Finish**: `outline(im, NAVY)` (`172459`: the ticket's "navy outline", as the yatai), then the ground
  shadow `rgb('2a3151', 90)` painted into still-transparent pixels along the bottom and right (`g_shadow`).
- **Lamps stay where the `lit` spots are**, so `solid`, `door` and `lit` in `PIECES` are untouched.
- Local names (`G_` prefix) and a section-local import, so sibling tickets do not conflict. Do not touch
  `plum_crest`, `DZ_P`, `hedge`, `plum_autumn`, the plum tree, any shared helper, or the file-level imports
  and colours.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

Coordinates are drawn pixels (32 a cell; `build()` doubles), boxes are inclusive `(x0, y0)-(x1, y1)`, and
are a guide to within 2 px except the canvas sizes, the cafe's door, and the lamps under `lit` spots.

**After `plum_crest`, before `umegae_stall`** (if a sibling has landed the same things at file level by
then, use those instead):

```python
from generate_sendai_art import pane, roof_tile                         # noqa: E402
G_SHADE = rgb('2a3151', 90)
G_WOOD = [rgb(c) for c in ('be9e8c', 'bb8971', 'aa775f', '86624f', '71412a', '5a3827', '3f210f', '191c2a')]   # W0..W7, light to dark
G_DARK = rgb('191c2a')
G_STONE_HI, G_STONE, G_STONE_LO, G_STONE_DK, G_IRON = (rgb(c) for c in ('dae2e4', 'a4b0b5', '848295', '575f79', '47485d'))
G_LAMP, G_LAMP_HI = rgb('c6a663'), rgb('f3d890')
G_PAPER, G_PAPER_LO = rgb('fafcfd'), rgb('e4cecc')
G_RED_HI, G_RED, G_RED_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
G_RIDGE, G_RIDGE_HI = rgb('434857'), rgb('53596d')
G_MOSS, G_MOSS_LO = rgb('83af6f'), rgb('678e57')
G_BRONZE = [rgb(c) for c in ('6c8e7f', '506b6b', '395050', '2e4040')]   # lit to dark
G_RUB = [rgb(c) for c in ('f3da98', 'c6aa71', '6d574e', '4d3326')]      # bronze rubbed bright: the pack's gold statues
G_SKIN = rgb('d7b6ab')
G_SHEET_CAP, G_SHEET_HI, G_SHEET, G_SHEET_RIB = (rgb(c) for c in ('a68777', '8e7366', '6d574e', '4d3326'))


def g_shadow(im, rows):
    """The shadow on the ground: `rows` of (y, x0, x1), painted only where nothing is drawn."""
    px = im.load()
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            if not px[x, y][3]:
                px[x, y] = G_SHADE


def g_crest(d, cx, cy, c, heart=G_LAMP_HI):
    """The shrine's plum as five petals round a heart, 7 x 4, in points."""
    d.point((cx, cy - 2), fill=c)
    for x0, y in ((cx - 3, cy - 1), (cx + 2, cy - 1), (cx - 2, cy + 1), (cx + 1, cy + 1)):
        d.rectangle([x0, y, x0 + 1, y], fill=c)
    d.point((cx, cy), fill=heart)
```

**`umegae_stall()`** (at most 24 colours; back to front):

- Roof seen from above: ridge `(3,3)-(92,5)` `G_RIDGE`, top row `G_RIDGE_HI`, a 2 px `G_DARK` joint every
  12 px; kawara `(3,6)-(92,26)` filled with `roof_tile(x, y - 6)`, columns 3 and 92 `NAVY`; the eave's
  underside `(3,27)-(92,28)` `G_DARK`.
- Body `(5,29)-(90,90)` W5. Fascia board `(7,30)-(88,43)` W0, top row `G_PAPER_LO`, rows 42-43 W1 with a
  dithered row 41; `kana(['u','me'], 22, 33, G_RED_LO)`, `kana(['mo','chi'], 46, 33, W6)`;
  `g_crest` in `G_RED` at (14,36) and (80,36).
- Posts at x 5-8 and 87-90, y 44-90: W4, left column W2, right column W6.
- Open front `(9,44)-(86,71)` `G_DARK`; rows 55-71 W6 (lamplight on the back boards) with a `G_DARK`
  joint every 9 px; rod row 44 W6. Noren: six panels 12 wide every 13 px from x 9, y 45-53, `G_PAPER`,
  top row, right column and hem `G_PAPER_LO`, a `g_crest(…, G_RED_HI, G_RED_LO)` on each.
- **The bulb** `(46,55)-(49,58)` `G_LAMP`, `G_LAMP_HI` at (47,56): under the first `lit` spot (48,61).
- Keeper, inline: kerchief `(15,55)-(23,57)` `G_PAPER`, band row 58 `G_RED_HI`, face `(16,59)-(22,64)`
  `G_SKIN` with W6 eyes at (18,61), (21,61), coat `(14,65)-(24,71)` `G_PAPER` shaded `G_PAPER_LO` on the right.
- Three steamers `(66, 56+5k)-(82, 60+5k)`: W1, top row W0, bottom row and right 2 px W3.
- Counter top `(7,72)-(88,76)` `G_LAMP`, row 72 `G_LAMP_HI`, row 76 W3. Griddle `(27,64)-(63,73)`
  `G_RIDGE`, top row `G_RIDGE_HI`, rows 72-73 `G_DARK`; four cakes at x 32, 40, 48, 56 (a 5x5 and a 7x3
  rectangle crossed, y 65-69): `G_PAPER` with a `G_PAPER_LO` underside, the third browned (W0, W1), each
  with three W2 points (the stamp); **coals** on row 71, x 30-60 every 3 px, alternately `G_LAMP` and
  `G_RED_HI`: under the second `lit` spot (45,70).
- Counter front `(7,77)-(88,90)`: upright boards 5 wide (W4, lit arris W2, joint W5), the lowest third W5
  joined by one dithered row; row 77 W6 (the lip's shadow). On it: banner `(12,78)-(24,89)` `G_RED`, lit
  `G_RED_HI` top and left, `G_RED_LO` bottom and right, `g_crest` in `G_PAPER` at (18,83); menu
  `(34,79)-(60,87)` `G_PAPER_LO`, top row `G_PAPER`, bottom and right W0, two W3 rules; tray `(68,79)-(84,86)`
  W1 with three 4x4 `G_PAPER` cakes.
- Footing `(3,91)-(92,94)` `G_STONE_LO`, top row `G_STONE`, a `G_RIDGE` joint every 16 px.
- Steam: about 14 single `G_PAPER` points rising from the griddle and the steamers (x 36-58 and 72-74,
  y 50-62). Opaque; no `puff`.
- `outline(im, NAVY)`; `g_shadow(im, [(95, 5, 93)] + [(y, 94, 95) for y in range(30, 95)])`.

**`lattice_cafe()`** (at most 24 colours). Keep the three-layer lattice: `layer()` as it is, writing
`px[x, y]`; boxes `doors=(50,72,77,122)`, `h2=(38,60,89,122)`, `h1=(24,48,103,122)` and the periods,
widths and phases unchanged.

- Roof seen from above, standing-seam bronze: `(1,8)-(126,39)` `NAVY`; inside `(2,9)-(125,38)` `G_SHEET`;
  every 7 px a `G_SHEET_RIB` column (y 12-38) with a `G_SHEET_HI` column right of it (y 12-35); ridge cap
  rows 9-11 `G_SHEET_HI`, row 9 `G_SHEET_CAP`; the eave turned down, rows 36-38 `G_SHEET_RIB`, joined by
  a dithered row 35.
- Wall `(6,40)-(121,122)` W6. Layer palettes `(hi, mid, lo, shadow)`: back `(W3, W4, W5, W7)`, middle
  `(W2, W3, W5, W7)`, front `(W0, W1, W3, W5)`.
- `step(hole, pal)` without `shade()`: every `G_WOOD` pixel in the hole's top 3 rows and left 3 columns
  moves two steps down the ramp (`G_WOOD[min(7, i + 2)]`); then the rim as now (left and top `hi`/`mid`,
  right `lo`/`shadow`). Rows 40-41 W6 after the front layer (the eave's shadow).
- Doors (cells `[1,3]`, `[2,3]`, unchanged): frame `(50,72)-(77,122)` W5, top row and left column W3;
  `pane(d, 52, 75, 62, 120)` and `pane(d, 65, 75, 75, 120)`; a W5 rail on row 100; brass pulls
  `(61,93)-(61,99)` and `(66,93)-(66,99)` `G_LAMP`, top pixel `G_LAMP_HI`; two pendant lamps seen through
  the glass, cord x 57 and 70, y 77-84 in `2a3151`, shade `(x-2,85)-(x+2,88)` `G_LAMP` with a 2x2
  `G_LAMP_HI` heart. The `lit` spots (64,96) and (64,70) stay: at night the room glows through the doors.
- Sign: cords x 14 and 42, y 40-42 `G_DARK`; board `(10,43)-(46,56)` W6, face `(11,44)-(45,55)`
  `G_PAPER_LO`, top row `G_PAPER`, rows 54-55 W0 with a dithered row 53; `text(d, 'CAFE', 17, 46, W6)`.
- Footing `(4,123)-(122,126)` `G_STONE_LO`, top row `G_STONE`, a `G_IRON` joint every 16 px; doorstep
  `(50,123)-(77,126)` `G_STONE`, top row `G_STONE_HI`.
- `outline(im, NAVY)`; `g_shadow(im, [(127, 6, 124)] + [(y, 123, 124) for y in range(42, 127)])`.

**`stone_lantern()`** (at most 16 colours; the prototype has 10). Same build as now, in the pack's stone
(`hi, g, lo, dk` = `G_STONE_HI, G_STONE, G_STONE_LO, G_STONE_DK`). A local `block(x0, y0, x1, y1)` draws
a dressed stone: `g`, top row and left column `hi`, the right 3 px `lo` with the last column `dk`, bottom
row `dk`.

- Jewel: `(15,3)-(16,3)` `hi`, `(14,4)-(17,6)` `g` (right column `lo`), `(15,7)-(16,7)` `lo`; neck
  `(14,8)-(18,10)` `lo`, left `g`, right `dk`.
- Roof rows 11-18, half-width `3 + (y - 11) * 9 // 7` about x 16: `g` (rows 17-18 `lo`), the right half
  `lo` (rows 17-18 `dk`), the left 2 px `hi`; upturned corners `hi` at (3,16), (4,17), `lo` (29,16), `dk`
  (28,17); four ribs at x 9, 13 (`lo`) and 19, 23 (`dk`) from row `13 + abs(16 - x) // 3` to 17.
- Fire box `block(10,19,22,30)`; **opening `(13,21)-(19,28)` `G_LAMP`, heart `(14,22)-(15,24)`
  `G_LAMP_HI`**, a `dk` cross on column 16 and row 25, row 21 `G_IRON`: under the `lit` spot (16,25).
- Platform `block(8,31,24,33)`; neck `(11,34)-(21,36)` `lo`, top row and right 2 px `dk`; shaft
  `block(13,37,19,52)` with a band `(12,43)-(20,45)` (`g`, `hi` above, `dk` below); bases
  `block(9,53,23,56)` and `block(6,57,26,61)`.
- Moss: the existing 12 points in `G_MOSS` and 3 in `G_MOSS_LO`, same places.
- `outline(im, NAVY)`; `g_shadow(im, [(62, 27, 29), (63, 7, 28)])`.

**`ox_statue()`** (at most 24 colours; the prototype has 22). With `px = im.load()`, add a local

```python
def mound(cx, cy, rx, ry, ramp, lit=(-0.5, -0.7), dither=True):
    """A rounded mass, lit from the upper left down a ramp of four."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            u, v = (x - cx) / rx, (y - cy) / ry
            if u * u + v * v > 1:
                continue
            t = u * lit[0] + v * lit[1]
            k = 0 if t > 0.62 else 1 if t > 0.05 else 2 if t > -0.55 else 3
            if dither and k in (1, 2) and abs(t - (0.05, -0.55)[k - 1]) < 0.05 and (x + y) % 2:
                k += 1
            px[x, y] = ramp[k]
```

- Plinth, as the pack's statue slabs: top seen from above `(2,42)-(61,46)` `G_STONE`, row 42
  `G_STONE_HI`, row 46 `G_PAPER` (the lip); face `(4,47)-(59,60)` `G_STONE_LO`, row 47 `G_STONE_DK`,
  rows 57-60 `G_STONE_DK` joined by a dithered row 56, the right end x 52-59 `G_STONE_DK`, x 57-59
  `G_IRON`; plaque `(22,49)-(42,56)` `G_IRON`, inside `2c2d51` with a `2a3151` top row, `g_crest` in
  `G_LAMP` at (32,53).
- Body in `G_BRONZE` (B0..B3): `mound(38, 32, 22, 12, B)`; haunch `mound(51, 32, 9, 10, B, lit=(-0.7, -0.6))`;
  tail `(59,30)-(60,37)` B2, tuft `(60,38)-(62,41)` B3; folded legs `(20,38)-(34,43)` and `(44,39)-(56,43)`
  B2 (first one's top row B1), hooves `(18,40)-(24,43)`, `(42,41)-(47,43)` B3; B3 points every 2 px on
  row 43 (its shadow on the slab).
- Behind the head, in bronze: far horn as three stepped blocks `(19,12)-(22,15)`, `(21,9)-(24,12)`,
  `(23,6)-(25,9)` B1 with a B0 left column; ear `(21,17)-(28,20)` B1, top row B0, bottom row B2.
- Head, rubbed bright, `H = (R0, R1, R1, R2)` of `G_RUB`: `mound(14, 24, 10, 10, H, dither=False)`;
  muzzle `mound(8, 31, 6, 5, H, lit=(-0.4, -0.8), dither=False)`; near horn `(8,12)-(12,15)`,
  `(6,9)-(9,12)`, `(5,6)-(7,9)` R0 with an R1 right column; eye `(11,22)-(13,24)` R3 with a `G_PAPER`
  point at (11,22); nostril (4,30) and mouth `(3,34)-(9,34)` R3; under the jaw `(17,30)-(22,33)` R2.
- Rope: eight 2x2 blocks, block `k` at `(21 + k // 2, 28 + 2 * k)`, alternately `G_PAPER` and `G_RED`,
  each with its lower right pixel in `G_PAPER_LO` or `G_RED_LO`.
- `outline(im, NAVY)`;
  `g_shadow(im, [(61, 60, 62), (62, 6, 62), (63, 9, 60)] + [(y, 61, 62) for y in range(48, 61)])`.

**Text only**: two `PIECES` descriptions change to say what is now drawn: the stall's "a tiled pent"
becomes "a kawara roof seen from above"; the cafe's "a pair of glass doors with the lamplit room behind"
becomes "a pair of dark glass doors, two pendant lamps seen through them". The lantern's and the ox's
stay true. Keys, functions, sizes, `solid`, `door`, `lit` and the module docstring's four lines are
unchanged.

### `gamev2/assets/sprites/`

Exactly four PNGs change, at their present sizes (192x192, 256x256, 64x128, 128x128). Every other PNG the
tool rewrites is restored with `git checkout`.

### `gamev2/tools/tests/fukuoka-dazaifu-art.test.js` (new)

Its own file, so sibling tickets' tests do not conflict. See Tests.

## Data and interfaces

None. No `config.json`, `tiled/`, `devhouse.world`, world map or `src/` change; no rooms are touched. The
tool's `--manifest` output changes only in the two descriptions.

## Tests

New test file (found by name), using `require('./png')` as the 7-Eleven test in `konbini.test.js` does
and building the pack's colour set as `house-look.test.js` does (every PNG under `art-source/GuttyKreum`
except `preview*`). For the four sprites:

1. Sizes are 192x192, 256x256, 64x128 and 128x128.
2. Every pixel is whole 2x2 blocks; every pixel of alpha 255 has a pack colour, none `ffffff` or
   `000000`; the only other alpha values are 0 and 90, and alpha 90 is always `2a3151` (the shadow, present
   in each); each has `172459`.
3. Opaque colour counts: stall, cafe and ox at most 24, lantern at most 16.
4. The cafe has more than 1000 px of `2c2d51` inside cells `[1,3]` and `[2,3]` (dark glass where the door
   is; the prototype has 1840) and some `4b6396` (the glare).
5. The lantern has `c6a663` in its upper cell (the fire box under the `lit` spot); the stall has `c6a663`
   and, in its top cell row, `395050` (roof tile); the ox has `c6aa71` only in its west half.

Run, from `gamev2/`:

```bash
python3 tools/generate_fukuoka_town_art.py                      # rewrites all 112 PNGs (#379)
mkdir -p /tmp/fk && python3 tools/generate_fukuoka_town_art.py --scenes /tmp/fk --sheet /tmp/fk/sheet.png
node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check
python3 tools/check_generators.py; python3 tools/sync_cities.py --check
```

- **Pixel comparison before committing**: for each PNG `git status` lists under `assets/sprites`, compare
  its RGBA bytes with `git show HEAD:gamev2/<path>` (Pillow, `convert('RGBA').tobytes()`). Exactly the four
  keys may differ; `git checkout` every other one.
- **Look at the renders** in place of the ticket's room render: `/tmp/fk/fukuoka_art_dazaifu.png` and
  `..._night.png`, the `--sheet`, and a contact sheet of the four beside the yatai and Sendai's lantern
  (`python3 tools/house_look.py --sheet OUT.png --scale 2 PNG...`). Check at full size: the roofs read as
  seen from above, the ox reads as an ox with a bright head, the night glows sit on the lantern boxes, the
  stall's bulb and coals, and the cafe's doors. Save them to `/work/media/`.
- `check_generators.py` must show no DRIFT (the tool is not in it: this confirms nothing else moved).
- **Browser**: nothing in the game uses these sprites, so the browser regression has nothing new to
  assert. Boot the game once in Fukuoka at desktop and a phone size and confirm it is unchanged and the
  console is clean; say in the summary that the sprites are not yet placed.

Commit: `gamev2: <what changed, in plain words> (#291)`, one commit, no rooms touched.

## Risks and open questions

- **The ticket's room render cannot be done** (no Dazaifu room, sprites unplaced); the tool's Dazaifu
  preview scene stands in for it. No owner decision needed.
- **Outline colour**: `172459` follows the ticket and the yatai. The house-look doc's rule and the pack's
  own statues use ink (`0a1627` / `080d16`); if the owner prefers that for the lantern and ox it is one
  argument per sprite and the test's `172459` clause.
- **The ox** is the one freehand shape; the mounds above gave a readable ox in the prototype, but the
  implementer should judge it at full size and adjust the head within the palette rather than keep
  coordinates that read badly.
- **Merge conflicts** with the eight sibling tickets in the same file: kept low by `G_` names, a local
  import and not touching shared code. If one lands first with file-level house-look names, rebase and
  reuse them.
- **Encoding churn (#379)**: committing all 112 rewritten PNGs would bury the change and conflict with
  every sibling; the pixel comparison prevents it.
- **Cross-platform pixels**: `mound` uses float division and comparison only (no `sin`, no rounding), and
  the cafe's lattice is integer arithmetic, so results do not depend on the Pillow version.
- The `lit` spots are used only by the tool's night preview until #219 places the sprites; they still need
  to be right, because the manifest hands them on.
