# Design: Fukuoka's canal strip, quay ends and footbridge in the house look (#358, part 2 of 4 of #311)

## Context

`gamev2/tools/generate_fukuoka_town_art.py` draws five opaque 1x2 canal pieces for the plaza in front of
Canal City: `fukuoka-canal_0_0`, `-jets`, `-end-e`, `-end-w`, `-bridge`. They predate the house look
(`docs/generators-and-checks.md`, "House look: GuttyKreum"): only `ffffff` of their colours is a sheet colour
(the bridge has 19), the ends' quays are one flat cream fill, the wall's reflection and the jets' rings are
`d.line` / `d.ellipse`, and nothing is lit from one side.

Outcome: the same five keys, 64x128, opaque, with the same `PIECES` rows (solid, walk, layer), redrawn in
sheet colours with the light from the upper left. The water stays teal and is not `pond-autotile`.
`canal-city_0_0` is not touched.

Two facts that shape the work:

- **The five sprites are placed nowhere.** They are not in `config.json`, `tiled/` or the world map (the tool
  "writes the PNGs and nothing else", for Fukuoka's rebuild). No room, map or game screen changes. The only
  render that places them is the tool's own preview, `--scenes DIR` -> `DIR/fukuoka_art_canalcity.png` (and
  `_night`), which lays `-end-w`, runs, jets, two bridges and `-end-e` in front of `canal-city_0_0`.
- **The tool is not in `check_generators.py` and a rerun re-encodes about 110 other PNGs** with no pixel
  change (open ticket #379). Only the five canal PNGs may be committed.

A prototype was drawn at design time to settle palette and geometry (images on the ticket:
`358-canal-scene-before-after.png`, `358-canal-sprites-prototype.png`, `358-canal-scene-night-prototype.png`).
The code under Changes is that prototype, run against this tree; it is the specification.

## Approach

Replace `water_px`, `quay_cap` and `canal` (lines 1285-1374) with one per-pixel painter. A piece is decided
from a set of "open" cells (the basin at quay level): the coping is every cell within 3 of the opening, the
wall is the first 9 open rows under a coping, the water is the rest, and everything else is quay. A straight
piece's opening is rows 11-52 at every column; an end's opening stops at a column given per row by one table
(`CANAL_END`), so the coping, the wall and its shadow turn round the end by the same rules, and the columns
next to the neighbour are the run's own by construction (the opening is defined past the piece's edge).
`-end-w` is `-end-e` with the column count reversed, but shaded from the same side and textured by real `x`,
so it is not a mirror image. Jets and the bridge are painted over the run.

Rows of a straight piece, half size (32 px a cell, doubled by `build()` as now):

| rows | what | colours |
|---|---|---|
| 0-7, 56-63 | the quay: cream setts 8x4 in running bond, lit top row, joints, a few stones a tone down | `fafcfd` `e4cecc` `d7b6ab` `be9e8c` |
| 8-10, 53-55 | the coping: red kerb stones 16 long, lit / base / shaded rows | `e78d7b` `d16b56` `aa4d31`, joints `aa4d31` / `8a3a22` |
| 11-19 | the far wall: the coping's shadow (row 11), a lit brick course, a shaded one | `8a3a22`, `d16b56`/`aa4d31`, `aa4d31`/`8a3a22` |
| 20-21 | the wall's shadow on the water | `334b53` |
| 22-51 | teal water, flat, with short ripples | `3f827f`, `4a9488`, `b1dfdc` |
| 52 | the waterline against the near coping | `b1dfdc` (broken by `3f827f`) |

Rules kept: every colour is a sheet colour and a constant of the canal's own. `TEAL*`, `TERRA*` and `HONEY*`
stay as they are, because the beach house, the huts and the department store (sibling tickets) still use
them. Pixel access only: no `ImageDraw` call, no `math`. No outline, since the pieces are opaque ground.
Shade is by rows and courses; there is no dithering. Measured on the prototype: 12 colours (jets 13, bridge
15), the commonest colour 44% of the run (`3f827f`), 24% of the bridge.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

1. Replace lines 1285-1374 (`water_px`, `quay_cap`, `canal`; they have no other caller) with:

```python
# ---- Canal City's canal: GuttyKreum colours only, the canal's own (not TEAL / TERRA / HONEY) ----
Q_HI, Q, Q_MID, Q_LO = rgb('fafcfd'), rgb('e4cecc'), rgb('d7b6ab'), rgb('be9e8c')          # the quay's cream setts
K_HI, K, K_LO, K_DK = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')           # the coping and the wall
CW_HI, CW_LT, CW, CW_LO = rgb('b1dfdc'), rgb('4a9488'), rgb('3f827f'), rgb('334b53')       # teal water
JET_HI, JET = rgb('fafcfd'), rgb('bbe9ff')
DECK_HI, DECK, DECK_LO, DECK_DK = rgb('d7b6ab'), rgb('bb8971'), rgb('aa775f'), rgb('86624f')

CANAL_RIM = (11, 52)      # the basin's opening at quay level: these rows, both included
CANAL_DROP = 9            # the water lies this many rows below the quay: the far wall's height
CANAL_COPE = 3            # the coping's width
# an end closes in from the edge that meets the next piece: its last open column, for each row of CANAL_RIM
CANAL_END = [12, 15, 17, 18, 19, 20, 20, 21, 21, 22, 22, 22] + [23] * 18 + [22, 22, 22, 21, 21, 20, 20, 19, 18, 17, 15, 12]
JET_RING = ((-4, 0), (-3, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (3, -2), (4, -1), (5, 0),
            (4, 1), (3, 2), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-3, 1))


def quay_px(x, y):
    """Cream setts, 8 x 4 (a 7 x 3 stone, its joint to the right and below), courses set off by 4."""
    v, course = y % 4, y // 4
    if v == 3 or (x + course * 4) % 8 == 7:
        return Q_LO
    if v == 0:
        return Q_HI
    return Q_MID if h3((x + course * 4) // 8 % 4, course, 7) < 70 else Q


def canal_wall_px(x, v):
    """The far wall, v rows below the coping: the coping's shadow, then two courses of brick, the lower in shade."""
    if v == 0:
        return K_DK
    course, w = (v - 1) // 4, (v - 1) % 4
    joint = w == 3 or (x + course * 4) % 8 == 7
    return (K_LO if joint else K) if course == 0 else (K_DK if joint else K_LO)


def water_px(x, y):
    """Teal water: flat, with a few short ripples (they repeat every 16 across)."""
    k, r = (x + (y // 12) * 7) % 16, y % 12
    if r == 3 and k < 6:
        return CW_HI if k in (1, 2) else CW_LT
    if r == 9 and 8 <= k < 13:
        return CW_LT
    return CW


def canal_basin(kind):
    """The opening as a set of (m, y): m counts columns from the edge that meets the next piece, and runs on past it."""
    y0, y1 = CANAL_RIM
    last = (lambda y: CANAL_END[y - y0]) if kind in ('end-e', 'end-w') else (lambda y: 39)
    return {(m, y) for y in range(y0, y1 + 1) for m in range(-8, last(y) + 1)}


def canal(kind='run'):
    im, _ = canvas(1, 2)
    px = im.load()
    o = canal_basin(kind)
    near = range(-CANAL_COPE, CANAL_COPE + 1)
    cope = {(m + i, y + j) for m, y in o for i in near for j in near} - o
    e = -1 if kind == 'end-w' else 1                                  # which way east is, in m
    for y in range(64):
        for x in range(32):
            m = 31 - x if kind == 'end-w' else x
            if (m, y) in o:
                v = next(k for k in range(CANAL_DROP + 3) if (m, y - k - 1) not in o or k == CANAL_DROP + 2)
                if v < CANAL_DROP:
                    c = canal_wall_px(x, v)                           # the far wall, under its coping
                elif v < CANAL_DROP + 2 or (m - e, y - CANAL_DROP) not in o or (m - 2 * e, y - CANAL_DROP) not in o:
                    c = CW_LO                                         # the wall's shadow, and that of an end to the west
                elif (m, y + 1) not in o:
                    c = CW_HI if x % 8 < 6 else CW                    # the waterline along the near coping
                elif (m + e, y) not in o or (m + e, y - CANAL_DROP) not in o:
                    c = CW_HI                                         # ... and round an end to the east
                else:
                    c = water_px(x, y)
            elif (m, y) in cope:                                      # lit from the upper left
                if (m, y + 1) not in cope or (m + e, y) not in cope:
                    c = K_LO
                elif (m, y - 1) not in cope or (m - e, y) not in cope:
                    c = K_HI
                else:
                    c = K
                if x % 16 == 15 and (kind not in ('end-e', 'end-w') or m <= 8):
                    c = K_DK if c == K_LO else K_LO                   # the joint between two kerb stones
            else:
                c = quay_px(x, y)
            px[x, y] = c
    if kind == 'jets':
        canal_jets(px)
    if kind == 'bridge':
        canal_bridge(px)
    return im   # no outline(): the pieces are opaque


def canal_jets(px):
    """Three jets standing in the water, lit on the left, their heads falling back, a ring where each lands."""
    def pt(x, y, c):
        if 0 <= x < 32 and 0 <= y < 64:
            px[x, y] = c
    foot = 46
    for cx, h in ((6, 20), (16, 30), (26, 20)):
        top = foot - h
        for dx, dy in JET_RING:
            pt(cx + dx, foot + dy, CW_HI if dy <= 0 else CW_LT)
        for y in range(top - 1, foot + 1):
            pt(cx, y, JET_HI)
            pt(cx + 1, y, JET if y >= top and (y - top) % 3 else JET_HI)
        for k in range(1, 6):
            dy = (k * k) // 3
            pt(cx - k, top + dy, JET_HI)
            pt(cx + 1 + k, top + dy, JET)
            if k % 2 == 0:
                pt(cx - k, top + dy + 2, JET)
                pt(cx + 1 + k, top + dy + 3, JET_HI)


def canal_bridge(px):
    """A timber deck sitting on the two quays, rows 3-60, between red rails with cream posts."""
    for y in range(CANAL_RIM[0] + CANAL_DROP, CANAL_RIM[1] + 1):      # its shadow on the water, to the east
        px[29, y] = px[30, y] = CW_LO
    for y in range(3, 61):
        v = (y - 3) % 5                                               # a board is 5 rows, laid across the way you walk
        for x in range(6, 26):
            if v == 4 or x == 25 or y == 60:
                c = DECK_DK
            elif x == 6:
                c = DECK_LO                                           # the west rail's shadow
            elif v == 0:
                c = DECK_HI
            else:
                c = DECK_LO if h3(x // 5, y // 5, 3) < 60 else DECK
            px[x, y] = c
    for x0 in (3, 26):
        for y in range(3, 61):                                        # a rail
            px[x0, y], px[x0 + 1, y], px[x0 + 2, y] = (K_DK,) * 3 if y == 60 else (K_HI, K, K_LO)
        for y in range(3, 61, 11):                                    # its posts
            for yy in range(y, y + 3):
                for xx in range(x0 - 1, x0 + 4):
                    px[xx, yy] = Q_HI if yy == y else Q_LO if yy == y + 2 or xx == x0 + 3 else Q
```

2. Module docstring, lines 31-33: "between red and cream quays" becomes "between red copings and cream sett
   quays"; nothing else.
3. `PIECES` (lines 2890-2904): rows unchanged except the descriptions. `fukuoka-canal_0_0`: "... tiling
   east-west: a quay of cream setts, a red coping, the red brick wall down to the water and its shadow,
   teal water (not the river's blue), the near coping and quay. ..." (keep the last two sentences).
   `-bridge`: "a honey timber deck" becomes "a timber deck"; the rest holds. `-jets`, `-end-e`, `-end-w`
   and the `NOTES` canal line hold as written.

Do not touch `fan_tex` / `fan_kerb`, `scenes()`, `assembled()` or any other sprite's function.

### Generated files

From `gamev2/`: `python3 tools/generate_fukuoka_town_art.py`, then keep only the five canal PNGs:

```bash
git diff --name-only --relative -- assets/sprites | grep -vE 'fukuoka-canal(-jets|-end-e|-end-w|-bridge)?_0_0\.png$' | xargs git checkout --
git status --short      # exactly five PNGs under assets/sprites/, plus the tool, the test and the doc
```

The restored files differ from `HEAD` in encoding only (#379). If `git diff --stat` before the restore lists
a sprite outside this tool's keys, stop and find out why.

### `gamev2/tools/tests/fukuoka-canal.test.js` (new; its own file so it cannot conflict with the sibling tickets)

One test, in the style of `house-look.test.js` (copy its `sheets()` walk of `art-source/GuttyKreum`; decode
with `tools/png`), over the five PNGs in `assets/sprites/`:

- 64x128, every pixel opaque, every 2x2 block one colour;
- every colour is a sheet colour; 8 to 16 colours; no colour on half the pixels or more;
- the water is teal and not the pond's: `3f827f` is the run's commonest colour and `425faa` is in none;
- the ends meet the straight piece: columns 0-15 of `-end-e` and columns 48-63 of `-end-w` equal the run's;
  columns 0-3 and 62-63 of `-bridge` equal the run's;
- the ends' quays are setts, not a fill: columns 54-63 of `-end-e` and 0-9 of `-end-w` hold exactly
  `fafcfd e4cecc d7b6ab be9e8c`;
- the tool's source from `def quay_px` to `def fan_tex` has no `ellipse(`, `arc(`, `polygon(`, `.line(` or
  `math.`, and none of `TEAL`, `TERRA`, `HONEY`.

### `gamev2/docs/landmarks-and-towns.md`

Line 1486, the mall's canal: "the same teal water, cream coping with a terracotta band and brick quay as the
street canal `generate_fukuoka_town_art.py` draws for #219" becomes "teal water, cream coping with a
terracotta band and brick quay, as the street canal `generate_fukuoka_town_art.py` drew for #219 before its
house-look redraw (#358; the mall's own redraw is #315)". Nothing else in the docs names these sprites.

## Data and interfaces

None. Keys, sizes, anchors, `solid` / `walk` cells and layers are what `PIECES` already writes. No change to
`config.json`, `tiled/`, `devhouse.world`, `assets/map` or `--manifest`'s shape. No room is touched.

## Tests

From `gamev2/`, all five must pass: `node tools/test_game.js` (runs the new test),
`python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py` (no
DRIFT: it does not run this tool, and no checked tool reads these PNGs), `python3 tools/sync_cities.py --check`.
Rehearsed at design time with the block above and a test of the listed assertions in place:
`test_game.js` passed (491), `check_generators.py` exited 0, and the test fails on today's art.

By eye, since no room places the sprites:

- `python3 tools/generate_fukuoka_town_art.py --scenes /tmp/fk` (then restore the other PNGs again) and look
  at `/tmp/fk/fukuoka_art_canalcity.png` and `_night.png` at full size (desktop) and scaled to half with
  nearest-neighbour (about what a phone shows). Compare with the three images on the ticket.
- `python3 tools/house_look.py --sheet /tmp/fk/canal.png --scale 4 assets/sprites/fukuoka-canal-end-w_0_0.png
  assets/sprites/fukuoka-canal_0_0.png assets/sprites/fukuoka-canal-end-e_0_0.png`: the coping, the wall
  courses, the shadow and the waterline must run across both joins without a step.
- The browser regression (`tools/browser/regress.js`) has nothing of this to show; run it if a Chromium is
  there, and say in the summary that the sprites are unplaced so it cannot cover them.

Commit as the ticket asks, `gamev2: <what changed, in plain words> (#291)`, with no attribution lines. Save
renders to `/work/media/`, never under the repository, and no crop of an `art-source/` sheet anywhere.

## Risks and open questions

- **The teal is quieter.** The pack's teal is `3f827f`; the old `3f9fb0` was more vivid. This is the look
  the ticket asks for, shown in the before/after image. If the owner wants it brighter, `508582` and
  `4a9488` are the only other mid teals in the sheets.
- **The surroundings are still in the old colours** until their own tickets: the fan paving and its kerb
  (same tool), and the mall interior's canal, which copied the old canal's colours as literals (#315). The
  comments at `generate_mall_art.py` lines 14 and 46 ("the water inside is the water outside") go stale with
  this change; that file is #315's to rewrite, so leave it.
- **Sibling tickets edit the same tool** (#348, #349, #351, #353, #354, #356, #360), each a different
  function. This change is one contiguous block plus three description strings, so a rebase conflict is
  textual only. Whoever lands second regenerates and again commits only their own PNGs.
- **#379** (the tool is unchecked and re-encodes its PNGs): until it lands, nothing but the new test and the
  restore step above guards these files.
- The rightmost jet's landing ring touches the piece's east edge (one pixel at column 31), as the old
  ellipse did; it is not a seam, since the next piece's water starts there.
