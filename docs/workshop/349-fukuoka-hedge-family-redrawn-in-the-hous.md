# Design: Fukuoka's hedge family in the house look, keeping the edge joins (#349, part 2 of 5 of #323)

## Context

`hedge(conn)` in `gamev2/tools/generate_fukuoka_town_art.py` draws the ten `fukuoka-hedge*` pieces (straight,
`-v`, four corners, four ends; all 1x1, `solid=[[0, 0]]`). It was drawn before the house look: a flat-topped
box in four greens that are in no GuttyKreum sheet, speckled, with an ink outline. The plum trees and the
hall that stand inside the hedge were redrawn by #350, so the hedge is now the odd one out in Dazaifu's court.

Outcome: the same ten keys, sizes and solid cells, redrawn as ragged clumps of foliage shaded pale green to
teal to blue to purple with a navy outline, GuttyKreum colours only, and every piece still meeting every
neighbour its connection string allows, leaf for leaf and outline for outline.

**The hedge is placed in no room.** No `fukuoka-hedge*` key is in `config.json` (palette, metadata) or in any
`tiled/*.tmj`, so `node tools/play.js render <room>` cannot show it, and no map, the world map or the game
changes. The joins are looked at in the tool's own Dazaifu scene instead (see Tests).

A prototype was drawn, applied to a copy of `origin/master`'s tool and checked (images on the ticket:
`349-dazaifu-scene-before/-after.png`, `349-hedge-pieces-before-after.png`, `349-hedge-joins-zoom.png`).
The block below is that prototype, as it goes into the file: with it the tool rewrites the ten PNGs and no
other, each has 10 or 11 colours with none over 22%, and all five checks pass.

## Approach

**A length of hedge is one row of clumps repeated every 32px; a piece is cut out of the lengths it joins.**
The old code joined because it filled rectangles to the cell's edge. Ragged clumps lit one by one do not join
that way: a clump on a seam must be the same pixels in both cells, and the outline must not close across the
seam. So:

- An east-west length is two rows of clumps on a 32px period: a lit top row and a south-face row half a
  clump out of step. A north-south length is one column of wide clumps, each lit on its west and top.
- A piece is drawn in the middle cell of a 3x3-cell plane (96x96 at half size). Each arm named in `conn`
  gets its length's clumps from near the cell's middle (`HEDGE_CUT`) on through the next cell, so every clump
  that reaches the seam is there whole.
- Each clump is drawn once by `generate_sendai_art.foliage()` on its own small image and stamped, so its
  ragged edge and shading do not depend on where it lands (`foliage`'s noise is keyed on image coordinates).
- All stamps are painted north to south, then west to east: the same overlap order in every piece.
- `outline(im, NAVY)` runs on the plane, then the middle cell is cropped. The outline at an open edge is the
  endless hedge's: no ink across a seam, no notch.

Why the seams are exact: an east-west length draws only rows 4-30 and a north-south one only columns 7-25,
so at an east or west edge (columns 31|32) only that arm's clumps are near, and at a north or south edge
(rows 31|32) only that arm's. Both pieces on a seam therefore hold the same clumps there, in the same order.
The margin is one pixel at the south edge of the two north corners (the east-west length's outline is on row
30): **do not make the east-west clumps reach lower than row 29 or the north-south ones wider than columns
8-24**, and keep every clump within its radius + 1 of a seam in that side's arm (`HEDGE_CUT` `e` <= 24,
`w` >= 4, `s` <= 27, `n` >= 3 with these clumps).

Outline: the tool's `NAVY` (`172459`), as #350's plum and hall beside it, not ink. Flowers: sasanqua blooms in
November, so six clumps of the period carry a 2px flower in the pack's pink ramp with a darker pixel under it.
No ground shadow: the purple foot of the south face is the grounding, and a cast shadow would need its own
joins.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py` (line numbers are `origin/master`'s)

1. Line 84: `from generate_sendai_art import foliage, LEAF`.
2. Delete line 118 (`HEDGE, HEDGE_HI, HEDGE_LO, HEDGE_DK = ...`); only `hedge()` used them.
3. Replace `def hedge(conn):` (lines 2408-2449, up to the `# ====` banner) with:

```python
# The sasanqua hedge is in the house look (#349): leafy clumps in the pack's tree colours, pale green on
# top turning teal, blue and purple down the south face, a navy outline. A length is the same row of
# clumps every 32px, and a piece is cut out of the lengths it joins, so its open edges are theirs.
HEDGE_RAMPS = dict(top=[LEAF[0], LEAF[1], LEAF[1], LEAF[2], LEAF[3], LEAF[4]],     # an east-west length's lit top
                   face=LEAF[2:] + [tone('purple', 0)],                            # its south face, down to 2a233b
                   col=LEAF)                                                       # a north-south length
# one 32px period of each length: (cx, cy, rx, ry, ramp)
HEDGE_EW = [(x, 11, 6, 6, 'top') for x in (4, 12, 20, 28)] + [(x, 22, 6, 7, 'face') for x in (0, 8, 16, 24)]
HEDGE_NS = [(16, y, 8, 6, 'col') for y in (3, 11, 19, 27)]
HEDGE_CAP = [(13, 24, 5, 5, 'face'), (19, 24, 5, 5, 'face')]      # the south face of a north-south length's south end
HEDGE_CUT = dict(e=12, w=20, s=11, n=19)                          # an arm to that side has the clumps centred from here on
HEDGE_BLOOM = {0: (5, 6, 2), 2: (8, 4, 3), 3: (4, 8, 2), 10: (6, 5, 2), 12: (10, 7, 3), 13: (5, 4, 2)}   # clump -> x, y, pink tone
_HEDGE_CLUMPS = {}


def hedge_clump(rx, ry, ramp, k):
    """Clump k of the hedge on its own image, so it is the same pixels wherever it is stamped."""
    key = (rx, ry, ramp, k)
    if key not in _HEDGE_CLUMPS:
        im = hl.canvas(2 * rx + 3, 2 * ry + 3)
        foliage(im, [(rx + 1, ry + 1, rx, ry)], HEDGE_RAMPS[ramp], seed=k)
        if k in HEDGE_BLOOM:                                      # sasanqua, in flower in November
            x, y, t = HEDGE_BLOOM[k]
            hl.fill(im, (x, y, x + 1, y), tone('pink', t)); hl.fill(im, (x, y + 1, x, y + 1), tone('pink', 1))
        _HEDGE_CLUMPS[key] = im
    return _HEDGE_CLUMPS[key]


def hedge(conn):
    """A sasanqua hedge in leafy clumps, one cell, joining to the sides named in
    `conn` (letters of n, e, s, w): its lit top from above, its south face below.
    Drawn in the middle of a 3x3-cell plane with each arm run on through the
    next cell, outlined there and cut out, so the leaves and the outline at an
    open edge are the ones the neighbour has."""
    stamps = set()
    for cell in (-32, 0, 32):
        for k, (cx, cy, rx, ry, ramp) in enumerate(HEDGE_EW):
            x = cx + cell
            if ('e' in conn and x >= HEDGE_CUT['e']) or ('w' in conn and x <= HEDGE_CUT['w']):
                stamps.add((cy, x, rx, ry, ramp, k))
        for k, (cx, cy, rx, ry, ramp) in enumerate(HEDGE_NS):
            y = cy + cell
            if ('s' in conn and y >= HEDGE_CUT['s']) or ('n' in conn and y <= HEDGE_CUT['n']):
                stamps.add((y, cx, rx, ry, ramp, 10 + k))
    if conn == 'n':
        stamps.update((cy, cx, rx, ry, ramp, 20 + k) for k, (cx, cy, rx, ry, ramp) in enumerate(HEDGE_CAP))
    im, _ = canvas(3, 3)
    for cy, cx, rx, ry, ramp, k in sorted(stamps):                # north to south, then west to east: the same order in every piece
        hl.stamp(im, hedge_clump(rx, ry, ramp, k), 32 + cx - rx - 1, 32 + cy - ry - 1)
    outline(im, NAVY)
    return im.crop((32, 32, 64, 64))
```

   The pixels may be tuned by eye (ramps, a radius, a flower), inside the row and column limits above and
   with the tests below still passing. Keep the structure.
4. Docstring header, lines 55-56: `a sasanqua hedge in leafy clumps: straight, -v, four` / `corners, four ends`.
5. `PIECES`, the `fukuoka-hedge_0_0` description (line 3133): replace `dark green, a few pink and white
   flowers (it blooms in November), its lit top from above and its shaded south face` with `leafy clumps,
   pale green on top turning teal, blue and purple down its shaded south face, a few pink and white flowers
   (it blooms in November)`. The ten rows' keys, lambdas, sizes, district and `solid` are not touched.

`sheet()` and `scenes()` already lay the hedge out (a ring with a gap, a free length); no change.

### `gamev2/assets/sprites/fukuoka-hedge*.png`

Rerun `python3 tools/generate_fukuoka_town_art.py` from `gamev2/`. On `origin/master` a rerun rewrites
exactly these ten files and nothing else; if `git status` shows any other PNG, restore it.

### `gamev2/tools/tests/fukuoka-hedge-art.test.js` (new)

In the form of `kanazawa-art.test.js` (`module.exports = ({ test, assert, fs, path, GV2 }) => ...`,
`tools/png`), over the ten committed PNGs, with `CONN` mapping each key suffix to its connection string
(`'' ew, -v ns, -corner-nw es, -corner-ne ws, -corner-sw en, -corner-se wn, -end-e w, -end-w e, -end-n s,
-end-s n`). Four tests, names ending `(#349)`:

1. **Size**: 64x64, every 2x2 block one colour, alpha 0 or 255.
2. **Colours**: every colour is in a GuttyKreum sheet (walk `art-source/GuttyKreum`, skip `preview*`, as
   the Kanazawa test does); 8 to 16 colours; none on more than half the drawn pixels; `83af6f`, `508582`,
   `425faa`, `3c396d` (green, teal, blue, purple) present; none of the old `3f6f4c 5f9458 2f5644 213f38`.
3. **Outline and joins**, read at half size (pixel `(2x, 2y)`; the outline is 1px there), navy = `172459`:
   - an open edge's row or column (`e` column 31, `w` column 0 against `fukuoka-hedge_0_0`; `s` row 31,
     `n` row 0 against `fukuoka-hedge-v_0_0`) equals the length's; a closed edge is clear;
   - in each piece, no drawn pixel other than navy has a clear 4-neighbour inside the canvas;
   - for all 16 pairs (a piece with `e`, a piece with `w`) set side by side and all 16 (`s` above `n`),
     in the 6 pixels each side of the seam: no drawn non-navy pixel has a clear 4-neighbour, and every
     navy pixel has a drawn non-navy 4-neighbour (the outline is whole and does not cross the seam).
4. **Source**: the tool still holds the ten rows `('<key>', lambda: hedge('<conn>'), (1, 1), DZ,
   dict(solid=[[0, 0]]),`; the bodies of `hedge_clump` and `hedge` contain none of `.polygon(`, `.ellipse(`,
   `.arc(`, `.pieslice(`, `.chord(`, `.line(`, `.point(`, `ImageDraw`.

No rebuild test: `check_generators.py` runs the tool (`ART_TOOLS`, #362) and compares the PNGs by pixels.
Test 3 holds the outline across every seam and each piece's edge to the length's; that a length's leaves
run on into the next cell of the same length follows from the construction and is checked by eye. All four
were run against the prototype (pass), and against the old art and an arm cut short of its seam (fail).

## Data and interfaces

None. Keys, 64x64 size, `solid=[[0, 0]]`, district and the `--manifest` shape are unchanged; nothing in
`config.json`, `tiled/`, `devhouse.world` or `assets/map` changes. Rooms touched: none.

## Tests

From `gamev2/`:

```bash
python3 tools/check_generators.py     # after the code edit, before the rerun: DRIFT on exactly the ten hedge PNGs
mkdir -p /tmp/fk && python3 tools/generate_fukuoka_town_art.py --scenes /tmp/fk --sheet /tmp/fk/sheet.png
node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check
python3 tools/check_generators.py; python3 tools/sync_cities.py --check     # all five pass; make_worldmap is ok
```

By eye, since no room holds the hedge: `/tmp/fk/fukuoka_art_dazaifu.png` (the court ringed by the hedge with
its gap at the torii, both verticals, four corners, two gap ends, and a free north-south length with both
ends) and the ring on `sheet.png`. Look at each join at 2x or more: leaves run through, the outline is whole,
no navy line across a seam. Look at the hedge beside the plum trees, and beside the pack's trees with
`python3 tools/house_look.py --sheet` (keep pack crops out of the repository and the ticket). Save the scene
to `/work/media/` in place of the ticket's `play.js render`, and say so in the summary.

Commit: `gamev2: ... (#291)`, as the ticket asks; the tool, the ten PNGs and the test in one commit.

## Risks and open questions

- **The ticket's render check cannot be done as written** (no room places the hedge); the tool's Dazaifu
  scene stands in for it. Placing the hedge in Fukuoka is map work outside this ticket.
- **This branch was cut 34 commits before `origin/master`.** The design is written against master's file:
  the `hl`, `foliage` and `tone` imports (lines 83-85), `NAVY`, and the tool's entry in `check_generators.py`
  are there and not on the stale branch. Bring the branch up to `origin/master` before editing.
- **Look**: the top is the pack's palest leaf colour (`b1dfdc` on about a fifth of a piece), so the hedge is
  much lighter than the old one; that is the pack's foliage, and it matches the plum court. If it reads too
  pale in the scene, drop `LEAF[0]` from `top` and `col` (`top=LEAF[1:2] + LEAF[1:5]`, `col=LEAF[1:]`):
  joins and tests hold (tried; `349-hedge-top-ramp-options.png`, chosen on the left).
- **`foliage()` is shared**: a change to it or to `speck()` in `generate_sendai_art.py` redraws the hedge
  (and Sendai's and the plum's trees); `check_generators.py` would show it.
