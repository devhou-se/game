# Design: the rest of the office kit redrawn in the house look (#415)

## Context

#301 redrew the four `office-*` sprites that were off the 2x2 grid (`gamev2/tools/generate_office_art.py`:
the till, the snake plant, the calendar, the framed picture). The rest of the kit is still slices of the old
office pack: Material colours (`424242`, `e51c23`, ...), no ink silhouette, flat faces. It now stands beside
house-look art in the same rooms. Measured on this branch:

| sprite | size | anchor | placed in |
|---|---|---|---|
| `office-plant-a_0_0` | 64x64 | .5/.5 | DonTakoteMarket, DonTakoteOsaka, ShopAsahikawa1-4, ShopKaruizawa1-3 |
| `office-shelf-drinks_0_0`, `-shelf-snacks_0_0`, `-shelf-glass_0_0` | 64x64 | .5/.5 | both Don Takote; each of the seven shop floors has one of the three |
| `office-freezer_0_0`, `office-cabinet_0_0` | 64x64 | .5/.5 | both Don Takote |
| `office-counter2_0_0` | 128x64 | .25/.5 | both Don Takote, the seven shop floors (the till stands on it) |
| `office-counter_0_0` | 192x64 | .1667/.5 | nothing |
| `office-boxes-small_0_0` | 128x128 | .25/.25 | both Don Takote |
| `office-boxes-large_0_0` | 192x128 | .1667/.25 | both Don Takote |
| `office-watercooler_0_0` | 64x64 | .5/.5 | nothing |
| `office-wall-white_0_0` | 64x64 | .5/.5 | the seven shop floors and ShopSapporo3 (the drugstore's back wall) |
| `office-floor-autotile_center` | 64x64 | .5/.5 | DonTakoteOsaka's floor |
| `office-warm-autotile_center` | 64x64 | .5/.5 | DonTakoteMarket's and the seven shop floors' floor |
| `office-void-autotile_center` | 64x64 | .5/.5 | the dark round every interior: 99 rooms |

The ticket's "11 shop floors and three Don Takote" is out of date: #370 to #373 gave Sapporo's shops and its Don
Takote their own art. The kit is now in **ShopAsahikawa1-4, ShopKaruizawa1-3, DonTakoteMarket, DonTakoteOsaka,
and ShopSapporo3 (wall only)**.

Outcome: the 14 sprites above the void's row are drawn by `generate_office_art.py` in the house look, at the
same keys, sizes and anchors. As the owner said: `office-clock`, `office-poster-chart` and `office-fridge` are
left alone.

## Approach

Extend `generate_office_art.py`. It still writes PNGs only: every key is already in `tilePalette` and
`spriteMetadata`, so `config.json`, the maps, the generators and `src/` do not change, and
`check_generators.py` already runs the tool. `SPRITES` becomes keyed by file name (the two floors end
`_center`, not `_0_0`).

The code was prototyped, measured and looked at in the rooms and in the browser (images on the ticket). It is
Appendices A1 and A2, complete: implement it as written. Pixels may be touched up if the test still holds and the rooms
are looked at again. What is drawn, and what must stay true:

- **The three shelves** share one steel display case (`case`): drinks is bottles over cans; snacks is red and
  gold packs; glass has two glass doors with the cooler's slanted glare and tall dim bottles. They must stay
  tellable apart: a bump opens DRINKS on drinks, glass and the freezer and SNACKS on snacks.
- **freezer**: a steel cabinet, blue tubs under frosted glass, a vent. **cabinet**: a timber cupboard, two
  panelled doors. **plant-a**: a rubber plant in a terracotta pot (plant-b, the snake plant, stands the other
  side of Osaka's door). **watercooler**: blue bottle on a white cabinet.
- **counter2**: a boarded timber table. Its top stays at rows 16..43 with **nothing on it and no left/right
  difference that matters**: `generate_discount_stores.py` mirrors the room at random, so the till stands on
  either cell. The silhouette's rows stay 14..63. **counter** is the same drawing 16px into a 192px canvas,
  as the old one was.
- **boxes**: cardboard cartons (the pack's dim golds, so they do not read as the timber counter beside them)
  piled back to front, a dark line of the board's own family where one covers another. The piles now fill
  their 2x2 / 3x2 cells; the old ones floated in the middle. The whole footprint was already solid
  (`roomgen.prop`), so nothing changes for walking.
- **Tiles** (wall, the two floors) fill the cell and take no ink. The floors are four vinyl tiles a cell, as
  `generate_discount_art.floor`: cool is the snow ramp; warm is `d7d0ba` / `c2ac9e` (the sheets have no
  cream-olive like the old floor; `e4cecc` / `d7b6ab` was tried and reads pink). The wall is plaster over a
  rail and a boarded dado, so no colour covers half of it.
- **The void is not redrawn.** `0c0c11` is not a sheet colour, but `generate_pagoda_art.py` and
  `generate_temple_art.py` paint their wall pieces in it to meet it without a seam, `pagodas.test.js` and
  `temple.test.js` hold it, and it is under 99 rooms. Changing it to the nearest sheet colour (`080d16`) would
  be invisible and would mean regenerating those two tools' art and editing their tests.
- `office-counter` and `office-watercooler` are placed by nothing but are redrawn (the ticket lists them; the
  counter is one extra line), so no old-pack art is left under an `office-*` name except the two the owner
  excluded.

## Changes

All under `gamev2/`.

1. **`tools/generate_office_art.py`**: the module docstring replaced by Appendix A1; everything from
   `SPRITES = {` to the end of the file replaced by Appendix A2. The four #301 builders and the constants above
   them are not touched.
2. **`assets/sprites/`**: the 14 PNGs (`office-plant-a_0_0`, `-shelf-drinks_0_0`, `-shelf-snacks_0_0`,
   `-shelf-glass_0_0`, `-freezer_0_0`, `-cabinet_0_0`, `-counter2_0_0`, `-counter_0_0`, `-boxes-small_0_0`,
   `-boxes-large_0_0`, `-watercooler_0_0`, `-wall-white_0_0`, `office-floor-autotile_center`,
   `office-warm-autotile_center`) rewritten by `python3 tools/generate_office_art.py`. The four #301 PNGs come
   out pixel-identical. No other asset changes: interiors are not on the world map.
   To confirm the transcription, sha256 over the RGBA bytes of the 18 PNGs in `SPRITES` order is
   `823fd3c3b1f32cc1de72d7cc3591388d8f303a1e82383692c48909d4823b1623`
   (`hashlib.sha256`, fed `Image.open(...).convert('RGBA').tobytes()` of each).
3. **`tools/tests/office-art.test.js`**: replaced by Appendix B.
4. **`tools/check_generators.py`**: the comment on the `generate_office_art` line becomes
   `# the office kit of the shop floors and Don Takote (till, plants, shelves, counter, cartons, wall, floors) in the house look (issues #301, #415)`.
5. **`docs/generators-and-checks.md`**, "Asset Generation": the `tools/generate_office_art.py` paragraph
   becomes: it draws the office kit of the shop floors and Don Takote in the house look at the old keys, sizes
   and anchors and writes PNGs only: the till, the two plants, the calendar, the framed picture (#301), and
   the three shelves, the freezer, the cabinet, the counter (`office-counter2`; `office-counter` is the same
   table), the two piles of cartons, the water cooler, the back wall and the two vinyl floors (#415). The
   wall and floors are tiles: opaque, no ink. Not drawn there: `office-fridge` (`generate_cooler_art.py`),
   `office-void-autotile` (the pagodas' and the temple's walls are painted to meet its `0c0c11`), and
   `office-clock` / `office-poster-chart`, placed by nothing: redraw one before placing it again.
   `office-art.test.js` holds all of it and fails on any other `office-*` PNG.

Not changed: `config.json`, `tiled/`, `devhouse.world`, the room generators, `src/`, `assets/map`.

## Data and interfaces

None. No schema, config, palette, save or API change.

## Tests

`tools/tests/office-art.test.js` (Appendix B) replaces the two #301 tests and holds, for all 18 sprites: size
and `spriteMetadata` as in the table; in `tilePalette`; named in the tool; on the 2x2 grid; alpha 0 or 255;
every colour in a GuttyKreum sheet; no colour over half the opaque pixels. Objects: 8..16 colours (up to 24
over two cells), every silhouette pixel ink `0a1627`, the till's rows, the counter's rows 14..63,
`office-counter` equal to `office-counter2` shifted 16px. Tiles: fully opaque, at least 4 colours, no ink.
The `office-*` PNGs are exactly the 18 plus the four left alone. Placement: every drawn sprite but the two
spares is placed by a room; every placed `office-*` sprite is on the grid; the clock and chart are placed by
none.

Run from `gamev2/`:

```bash
python3 tools/generate_office_art.py --sheet /tmp/office.png   # look at the sheet
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py
python3 tools/sync_cities.py --check
```

Then the browser regression (`tools/browser/README.md`; `REGRESS_TIME_SCALE=2` or more in a Workshop
container). It enters none of these rooms, so no assertion should change. Verify by playing, desktop and a
phone size, screenshots looked at: DonTakoteOsaka (the door between the two plants, the cartons in both
corners, the floor), DonTakoteMarket (warm floor under the gold wall), one shop floor of each town
(ShopAsahikawa1, ShopKaruizawa2) and ShopSapporo3 (the wall); in a Don Takote bump a drinks shelf, a snacks
shelf and the counter, in a shop the counter and the wall calendar, and see each open what it did.
`node tools/play.js render <Room> out.png` gives stills.

On the prototype: `test_game.js` 693 passed, `check_generators.py`, `play.js check`, `sync_cities.py --check`
and `test_blog_to_npc.py` passed; in Chromium at 1280x960 and 844x390 the six rooms loaded with no console
error and a shelf bump opened DRINKS and sold a can.

## Risks and open questions

- **The void stays `0c0c11`** (above). If the owner wants it on a sheet colour, that is a separate change
  across the pagoda and temple art tools and their tests.
- **The look changes more than colour**: Osaka's floor is paler, the warm floor goes from cream-olive to
  beige, the carton piles are larger (same solid cells), the drugstore's wall (ShopSapporo3) gains a dado.
  The before/after pictures are on the ticket for the owner to object to.
- At half size a display case's window is 24 by 10 pixels: the goods are a few pixels each. Bigger goods
  would need a different case, not more detail.
- No map data is touched, so this does not collide with a town rebuild. Rooms whose look changes:
  DonTakoteMarket, DonTakoteOsaka, ShopAsahikawa1-4, ShopKaruizawa1-3, ShopSapporo3.
- `test_game.js` took over ten minutes while the container's host was loaded (load 30 on 12 cores) and far
  less before: a slow run is the machine.

## Appendix A1: the module docstring of `gamev2/tools/generate_office_art.py`

```python
"""generate_office_art.py — the office kit of the shop floors and Don Takote, drawn on the
game's 2x2 grid in the house look (issues #301 and #415).

  office-register_0_0       the till on a counter (Tops, over an office-counter2 cell)
  office-plant-b_0_0        a snake plant in a blue glazed pot (the Don Takote door)
  office-poster-menu_0_0    the wall calendar: bumped, it opens Time Travel
  office-poster-photo_0_0   a framed night landscape
  office-plant-a_0_0        a rubber plant in a terracotta pot
  office-shelf-drinks_0_0   a display case of bottles and cans   } bumped, a shelf
  office-shelf-snacks_0_0   the case, packs of snacks            } opens its list
  office-shelf-glass_0_0    the case behind glass doors          } (src/utils/Interactions.js)
  office-freezer_0_0        the frozen-food case
  office-cabinet_0_0        a timber stock cupboard
  office-counter2_0_0       the counter, two cells: a bare timber table, the till on either cell
  office-counter_0_0        the same table in a canvas a cell wider (placed by nothing)
  office-boxes-small_0_0    cartons of stock, 2x2 cells
  office-boxes-large_0_0    cartons of stock, 3x2 cells
  office-watercooler_0_0    a water cooler (placed by nothing)
  office-wall-white_0_0     the shop floors' back wall: a tile
  office-floor-autotile_center   Osaka's Don Takote floor, cool vinyl: a tile
  office-warm-autotile_center    the shop floors' and Market's Don Takote floor, warm vinyl: a tile

They were slices of the old office pack: Material colours, no ink, four of them
pasted a pixel off the grid; nothing drew them. The keys, sizes and anchors
stay, so no map or config.json changes: tools/generate_houses.py (the shop
floors) and tools/generate_discount_stores.py place them as before. Not drawn
here: office-fridge (tools/generate_cooler_art.py); office-void-autotile, the
dark round every interior, which other tools' walls are drawn to meet; and
office-clock and office-poster-chart, which no room places.

Drawn in the house look (docs/generators-and-checks.md, "House look:
GuttyKreum"; the helpers are tools/house_look.py): every colour one of the
GuttyKreum sheets', light from the upper left, each object closed with the
pack's ink (the three tiles fill their cell and take none), at half size (32px
a cell) and doubled. Rectangles and single pixels only, so a re-run paints the
same pixels on any Pillow. Nothing is lit.

Run from gamev2/:  python3 tools/generate_office_art.py [--sheet out.png]
Needs Pillow. Writes the PNGs only: the sprites are in config.json already.
"""
```

## Appendix A2: `gamev2/tools/generate_office_art.py` from `SPRITES = {` to the end

```python
# ---- the rest of the kit (issue #415): the shop floors' and Don Takote's furniture, wall and floors ----
SNOW = hl.RAMPS['snow']
BEIGE = [hl.rgb(t) for t in 'ac9f96 c2ac9e d7d0ba e6d6cd'.split()]     # the warm floor: seam, the darker tile, the lighter, the lit edge


def case(im):
    """The display case the three shelves share: a steel top, a window on two shelves, a cupboard under it."""
    fill(im, (1, 1, 30, 6), STEEL[4])               # the top, seen from above: lit far edge, the lip's face
    fill(im, (1, 1, 30, 1), STEEL[5])
    fill(im, (1, 5, 30, 5), STEEL[5])
    fill(im, (1, 6, 30, 6), STEEL[3])
    fill(im, (1, 7, 30, 19), STEEL[2])              # the window's frame, the lip's shadow along it
    fill(im, (1, 7, 30, 7), STEEL[1])
    fill(im, (1, 8, 1, 19), STEEL[3])
    fill(im, (30, 8, 30, 19), STEEL[1])
    fill(im, (4, 8, 27, 17), NIGHT[3])              # the window
    fill(im, (4, 13, 27, 13), STEEL[4])             # its shelf
    fill(im, (2, 18, 29, 18), STEEL[4])             # the sill
    fill(im, (1, 20, 30, 20), STEEL[0])
    fill(im, (1, 21, 30, 28), STEEL[3])             # the cupboard: two doors, a pull on each, the kick under them
    fill(im, (1, 21, 30, 21), STEEL[4])
    fill(im, (1, 22, 1, 28), STEEL[4])
    fill(im, (30, 22, 30, 28), STEEL[2])
    fill(im, (15, 22, 16, 28), STEEL[1])
    fill(im, (13, 24, 13, 25), STEEL[5])
    fill(im, (18, 24, 18, 25), STEEL[5])
    fill(im, (1, 29, 30, 30), STEEL[1])
    fill(im, (1, 29, 30, 29), STEEL[2])


def shelf_drinks():
    """The display case, bottles on its upper shelf and cans on its lower."""
    im = hl.canvas(32, 32)
    case(im)
    for i, x in enumerate(range(5, 27, 3)):         # bottles: a cap, a lit side and a dark one
        lit, dark = ((BLUE[4], BLUE[3]), (GREEN[4], GREEN[3]))[i // 2 % 2]
        dot(im, x, 9, P[3])
        fill(im, (x, 10, x, 12), lit)
        fill(im, (x + 1, 10, x + 1, 12), dark)
    for i, x in enumerate(range(5, 27, 3)):         # cans
        lit, dark = ((GOLD[3], GOLD[2]), (GREEN[4], GREEN[3]), (BLUE[4], BLUE[3]))[i % 3]
        fill(im, (x, 15, x, 17), lit)
        fill(im, (x + 1, 15, x + 1, 17), dark)
    hl.outline(im)
    return im


# the snacks' packs, a shelf a row: (width, ramp, tone), a gap of the window's dark between two
PACKS = (((4, RED, 2), (3, GOLD, 3), (5, RED, 2), (3, GOLD, 3), (4, RED, 2)),
         ((3, GOLD, 3), (5, RED, 2), (4, GOLD, 3), (3, RED, 2), (4, GOLD, 3)))


def shelf_snacks():
    """The display case, packs of snacks on both shelves."""
    im = hl.canvas(32, 32)
    case(im)
    for y, row in zip((9, 14), PACKS):
        x = 4
        for w, ramp, t in row:
            fill(im, (x, y + 1, x + w - 1, y + 3), ramp[t])
            fill(im, (x, y + 1, x + w - 1, y + 1), ramp[t + 1])
            fill(im, (x + w - 1, y + 2, x + w - 1, y + 3), ramp[t - 1])
            x += w + 1
    hl.outline(im)
    return im


def shelf_glass():
    """The display case behind glass doors: a slanted glare on each pane as the cooler's, tall bottles
    standing apart behind it."""
    im = hl.canvas(32, 32)
    case(im)
    for x0 in (4, 17):
        for i in range(10):                         # the glare: two thin lines, bottom left to top right
            for dx in (-3, 1):
                x, y = x0 + dx + i, 17 - i
                if x0 <= x <= x0 + 10 and y != 13:
                    dot(im, x, y, BLUE[2])
        for n, y in enumerate((9, 14)):             # the bottles: a pale cap, a lit side and a dark one
            for i, x in enumerate((x0 + 1, x0 + 5, x0 + 8)):
                lit, dark = ((GREEN[3], GREEN[2]), (GOLD[2], GOLD[1]))[(i + n) % 2]
                dot(im, x, y, P[2])
                fill(im, (x, y + 1, x, y + 3), lit)
                fill(im, (x + 1, y + 1, x + 1, y + 3), dark)
    fill(im, (15, 8, 16, 17), STEEL[3])             # the doors' stiles, a pull on each
    fill(im, (15, 8, 15, 17), STEEL[4])
    fill(im, (14, 11, 14, 14), STEEL[5])
    fill(im, (17, 11, 17, 14), STEEL[5])
    hl.outline(im)
    return im


def freezer():
    """The frozen-food case: a steel cabinet, tubs of ice under its glass, frost along the top, a vent."""
    im = hl.canvas(32, 32)
    fill(im, (1, 1, 30, 6), STEEL[4])               # the top, as the display case's
    fill(im, (1, 1, 30, 1), STEEL[5])
    fill(im, (1, 5, 30, 5), STEEL[5])
    fill(im, (1, 6, 30, 6), STEEL[3])
    fill(im, (1, 7, 30, 28), STEEL[2])              # the cabinet
    fill(im, (1, 7, 30, 7), STEEL[1])
    fill(im, (1, 8, 1, 28), STEEL[3])
    fill(im, (30, 8, 30, 28), STEEL[1])
    fill(im, (3, 9, 24, 26), STEEL[4])              # the glass's frame
    fill(im, (3, 9, 24, 9), STEEL[5])
    fill(im, (3, 26, 24, 26), STEEL[3])
    fill(im, (4, 10, 23, 25), BLUE[0])              # the well
    fill(im, (4, 10, 23, 10), SNOW[3])              # frost
    for x in (5, 9, 10, 15, 19, 20):
        dot(im, x, 11, SNOW[3])
    for y in (13, 19):                              # two rows of tubs: a lit lid, the tub under it
        for x in range(5, 23, 6):
            fill(im, (x, y, x + 4, y + 1), BLUE[4])
            fill(im, (x, y, x + 3, y), BLUE[5])
            fill(im, (x, y + 2, x + 4, y + 4), BLUE[2])
            fill(im, (x, y + 2, x, y + 4), BLUE[3])
            fill(im, (x + 4, y + 2, x + 4, y + 4), BLUE[1])
    for y in range(12, 24, 2):                      # the vent
        fill(im, (27, y, 28, y), STEEL[0])
    fill(im, (1, 29, 30, 30), STEEL[1])             # the kick
    fill(im, (1, 29, 30, 29), STEEL[2])
    hl.outline(im)
    return im


def cabinet():
    """A timber stock cupboard: its top, two panelled doors with brass pulls."""
    im = hl.canvas(32, 32)
    fill(im, (1, 1, 30, 6), W[4])                   # the top
    fill(im, (1, 1, 30, 1), W[5])
    fill(im, (1, 5, 30, 5), W[5])
    fill(im, (1, 6, 30, 6), W[3])
    fill(im, (1, 7, 30, 28), W[2])                  # the carcase, the top's shadow along it
    fill(im, (1, 7, 30, 7), W[0])
    fill(im, (1, 8, 1, 28), W[3])
    fill(im, (30, 8, 30, 28), W[1])
    for x0, x1 in ((3, 14), (17, 28)):              # the doors: a lit frame, the panel sunk in it
        fill(im, (x0, 9, x1, 27), W[3])
        fill(im, (x0, 9, x1, 9), W[4])
        fill(im, (x0, 10, x0, 27), W[4])
        hl.scanlines(im, (x0 + 2, 11, x1 - 2, 25), W[4], W[3])
        fill(im, (x0 + 2, 11, x1 - 2, 11), W[1])
        fill(im, (x0 + 2, 12, x0 + 2, 25), W[1])
    fill(im, (13, 17, 13, 19), GOLD[2])             # the pulls
    fill(im, (18, 17, 18, 19), GOLD[2])
    dot(im, 13, 17, GOLD[3])
    dot(im, 18, 17, GOLD[3])
    fill(im, (1, 29, 30, 30), W[0])                 # the plinth
    fill(im, (1, 29, 30, 29), W[1])
    hl.outline(im)
    return im


# the counter's boards: (row, the columns of its butt joints)
BOARDS = ((12, (20, 47)), (17, (9, 33, 55)))


def counter(cells=2):
    """The shop's counter, a timber table: its boarded top (rows 16..43 of the cell, where the till stands),
    an apron, a leg at each end on a brass foot. office-counter is the same table in a cell more of canvas,
    as it was: half a cell clear on its left, a cell and a half on its right."""
    im = hl.canvas(32 * cells, 32)
    ox = 8 * (cells - 2)
    fill(im, (ox + 2, 8, ox + 61, 21), W[4])        # the top: lit at the back and the left
    fill(im, (ox + 2, 8, ox + 61, 8), W[5])
    fill(im, (ox + 2, 9, ox + 2, 21), W[5])
    fill(im, (ox + 61, 9, ox + 61, 21), W[3])
    for y, joints in BOARDS:
        fill(im, (ox + 3, y, ox + 60, y), W[3])
        for x in joints:
            fill(im, (ox + x, y + 1, ox + x, y + 4), W[3])
    for x, y, n in ((7, 10, 6), (26, 15, 9), (40, 10, 5), (50, 19, 7), (13, 20, 4)):     # the polish
        fill(im, (ox + x, y, ox + x + n, y), W[5])
    fill(im, (ox + 2, 21, ox + 61, 21), W[3])
    fill(im, (ox + 3, 22, ox + 60, 25), W[2])       # the apron, the top's shadow on it
    fill(im, (ox + 3, 22, ox + 60, 22), W[0])
    fill(im, (ox + 3, 23, ox + 60, 23), W[3])
    fill(im, (ox + 3, 25, ox + 60, 25), W[1])
    for x in (3, 59):                               # the legs
        fill(im, (ox + x, 26, ox + x, 30), W[3])
        fill(im, (ox + x + 1, 26, ox + x + 1, 30), W[1])
        fill(im, (ox + x, 30, ox + x + 1, 30), GOLD[1])
    hl.outline(im)
    return im


# plant-a's leaves, back to front: (x, y) of each one's middle
LEAVES = ((16, 6), (11, 8), (21, 8), (8, 12), (24, 12), (14, 10), (19, 11), (11, 14), (21, 15), (16, 14))


def plant_a():
    """A rubber plant, broad leaves on a short trunk, in a terracotta pot."""
    im = hl.canvas(32, 32)
    fill(im, (15, 15, 16, 21), W[3])                # the trunk
    fill(im, (16, 15, 16, 21), W[1])
    for x, y in LEAVES:                             # a leaf: lit above, its rib, dark below
        fill(im, (x - 2, y - 2, x + 1, y - 2), GREEN[4])
        fill(im, (x - 3, y - 1, x + 2, y - 1), GREEN[3])
        fill(im, (x - 3, y, x + 2, y), GREEN[2])
        fill(im, (x - 2, y + 1, x + 1, y + 1), GREEN[1])
        fill(im, (x - 2, y - 1, x - 1, y - 1), GREEN[4])
        dot(im, x + 2, y, GREEN[1])
    fill(im, (10, 21, 21, 22), RED[2])              # the pot: its rim, the rim's shadow, the lit side
    fill(im, (10, 21, 21, 21), RED[3])
    fill(im, (21, 21, 21, 22), RED[1])
    fill(im, (11, 23, 20, 28), RED[1])
    fill(im, (11, 23, 20, 23), RED[0])
    fill(im, (11, 24, 12, 28), RED[2])
    fill(im, (13, 25, 13, 26), RED[3])
    fill(im, (19, 24, 20, 28), RED[0])
    fill(im, (12, 29, 19, 30), RED[0])
    dot(im, 12, 29, RED[1])
    hl.outline(im)
    return im


# cardboard, dark to light: the pack's dim golds
K = [hl.rgb(t) for t in '86624f a7843b c6a663 e3c587'.split()]


def carton(im, box, label=False):
    """A carton, seen a little from above: its lid with the tape along it, its front shaded down to the
    floor. Where it covers one drawn before it, a dark line of the board's own family round it."""
    x0, y0, x1, y1 = box
    px = im.load()
    for y in range(y0 - 1, y1 + 2):
        for x in range(x0 - 1, x1 + 2):
            if 0 <= x < im.width and 0 <= y < im.height and px[x, y][3]:
                px[x, y] = K[0]
    mid = (x0 + x1) // 2
    fill(im, (x0, y0, x1, y0 + 3), K[3])            # the lid, its fold
    fill(im, (x0, y0 + 3, x1, y0 + 3), K[2])
    hl.shade(im, (x0, y0 + 4, x1, y1), (K[2], K[1], K[1], K[0]))    # the front, the lid's shadow along its top
    fill(im, (x0, y0 + 5, x0, y1), K[3])            # its lit edge and its dark one
    fill(im, (x1, y0 + 5, x1, y1), K[0])
    fill(im, (mid, y0, mid + 1, y0 + 6), P[1])      # the tape, over the lid and down the front
    fill(im, (mid, y0, mid + 1, y0 + 2), P[2])
    if label:                                       # a shipping label, its red mark
        fill(im, (x0 + 3, y0 + 8, x0 + 7, y0 + 11), P[3])
        fill(im, (x0 + 4, y0 + 9, x0 + 6, y0 + 9), RED[1])
        fill(im, (x0 + 4, y0 + 10, x0 + 5, y0 + 10), K[0])


# the cartons of each pile, back to front: (box, has a label)
SMALL = (((6, 12, 30, 36), False), ((33, 20, 57, 40), False), ((12, 4, 26, 13), False),
         ((2, 38, 27, 62), True), ((29, 44, 61, 62), True), ((38, 34, 54, 45), False))
LARGE = (((4, 14, 30, 38), False), ((33, 8, 60, 36), False), ((63, 18, 91, 40), False), ((40, 1, 54, 9), False),
         ((2, 40, 24, 62), True), ((26, 38, 56, 62), False), ((58, 42, 93, 62), True), ((66, 32, 84, 43), False),
         ((8, 32, 20, 41), False))


def boxes(cells, pile):
    """Cartons of stock piled two rows deep: the whole footprint, `cells` x 2, is solid."""
    def draw():
        im = hl.canvas(32 * cells, 64)
        for box, label in pile:
            carton(im, box, label)
        hl.outline(im)
        return im
    return draw


def watercooler():
    """A water cooler: the blue bottle upside down on a white cabinet, a hot tap and a cold one."""
    im = hl.canvas(32, 32)
    fill(im, (11, 1, 20, 11), BLUE[3])              # the bottle
    fill(im, (11, 1, 20, 1), BLUE[4])
    fill(im, (11, 2, 12, 11), BLUE[4])
    fill(im, (19, 2, 20, 11), BLUE[2])
    fill(im, (13, 3, 13, 6), BLUE[5])
    fill(im, (11, 5, 20, 5), BLUE[2])               # its rings
    fill(im, (11, 9, 20, 9), BLUE[2])
    fill(im, (13, 12, 18, 13), BLUE[2])             # its neck
    fill(im, (9, 14, 22, 29), STEEL[5])             # the cabinet
    fill(im, (9, 14, 22, 14), P[3])
    fill(im, (9, 15, 9, 29), P[3])
    fill(im, (22, 15, 22, 29), STEEL[4])
    fill(im, (11, 16, 20, 21), STEEL[3])            # the recess: the taps, the drip tray
    fill(im, (11, 16, 20, 16), STEEL[2])
    fill(im, (13, 17, 14, 18), RED[2])
    fill(im, (17, 17, 18, 18), BLUE[3])
    fill(im, (12, 21, 19, 21), STEEL[4])
    fill(im, (11, 24, 20, 24), STEEL[4])            # the door under it
    fill(im, (9, 28, 22, 29), STEEL[3])
    fill(im, (9, 29, 22, 29), STEEL[2])
    hl.outline(im)
    return im


def wall_white():
    """The shop floors' back wall: pale plaster, a rail, a boarded dado under it, a skirting. A tile: no ink."""
    im = hl.canvas(32, 32)
    fill(im, (0, 0, 31, 15), STEEL[5])              # the plaster
    fill(im, (0, 0, 31, 0), P[3])
    fill(im, (0, 16, 31, 16), P[3])                 # the rail and its shadow
    fill(im, (0, 17, 31, 17), STEEL[4])
    fill(im, (0, 18, 31, 28), SNOW[2])              # the dado: two boards a cell
    for x in (0, 16):
        fill(im, (x, 18, x, 28), SNOW[0])
        fill(im, (x + 1, 18, x + 1, 28), SNOW[3])
    fill(im, (0, 29, 31, 31), STEEL[4])             # the skirting
    fill(im, (0, 29, 31, 29), P[3])
    fill(im, (0, 31, 31, 31), STEEL[3])
    return im


def vinyl(a, b, hi, lo):
    """A floor of vinyl tiles, four a cell, `a` and `b` by turns: lit top and left, a seam bottom and right
    (as tools/generate_discount_art.py lays Sapporo's Don Takote). A tile: no ink."""
    def draw():
        im = hl.canvas(32, 32)
        for ty in range(2):
            for tx in range(2):
                x, y = tx * 16, ty * 16
                fill(im, (x, y, x + 15, y + 15), a if (tx + ty) % 2 == 0 else b)
                fill(im, (x, y, x + 15, y), hi)
                fill(im, (x, y, x, y + 15), hi)
                fill(im, (x, y + 15, x + 15, y + 15), lo)
                fill(im, (x + 15, y, x + 15, y + 15), lo)
        return im
    return draw


# every sprite the tool draws, by its file's name
SPRITES = {
    'office-register_0_0': register, 'office-plant-b_0_0': plant_b,
    'office-poster-menu_0_0': poster_menu, 'office-poster-photo_0_0': poster_photo,
    # the rest of the kit (issue #415)
    'office-plant-a_0_0': plant_a,
    'office-shelf-drinks_0_0': shelf_drinks, 'office-shelf-snacks_0_0': shelf_snacks, 'office-shelf-glass_0_0': shelf_glass,
    'office-freezer_0_0': freezer, 'office-cabinet_0_0': cabinet,
    'office-counter2_0_0': counter, 'office-counter_0_0': lambda: counter(3),
    'office-boxes-small_0_0': boxes(2, SMALL), 'office-boxes-large_0_0': boxes(3, LARGE),
    'office-watercooler_0_0': watercooler,
    'office-wall-white_0_0': wall_white,
    'office-floor-autotile_center': vinyl(SNOW[1], SNOW[0], SNOW[2], hl.rgb('949bb2')),
    'office-warm-autotile_center': vinyl(BEIGE[2], BEIGE[1], BEIGE[3], BEIGE[0]),
}


def main(argv):
    built = []
    for key, draw in SPRITES.items():
        im = hl.double(draw())
        im.save(f'assets/sprites/{key}.png')
        built.append(im)
        print(f'{key}: {im.width}x{im.height}')
    if '--sheet' in argv:
        out = argv[argv.index('--sheet') + 1]
        hl.sheet(built, out)
        print(f'contact sheet -> {out}')


if __name__ == '__main__':
    main(sys.argv[1:])
```

## Appendix B: `gamev2/tools/tests/office-art.test.js`

```js
// Issues #301 and #415: the office kit of the shop floors and Don Takote (tools/generate_office_art.py) is on
// the game's 2x2 grid in the house look, at the keys, sizes and anchors it had.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    // every object the tool draws: [width, height, anchorX, anchorY]
    const OBJECTS = {
        'office-register_0_0': [64, 64, 0.5, 0.5], 'office-plant-b_0_0': [64, 64, 0.5, 0.5],
        'office-poster-menu_0_0': [64, 64, 0.5, 0.5], 'office-poster-photo_0_0': [64, 64, 0.5, 0.5],
        'office-plant-a_0_0': [64, 64, 0.5, 0.5], 'office-shelf-drinks_0_0': [64, 64, 0.5, 0.5],
        'office-shelf-snacks_0_0': [64, 64, 0.5, 0.5], 'office-shelf-glass_0_0': [64, 64, 0.5, 0.5],
        'office-freezer_0_0': [64, 64, 0.5, 0.5], 'office-cabinet_0_0': [64, 64, 0.5, 0.5],
        'office-watercooler_0_0': [64, 64, 0.5, 0.5],
        'office-counter2_0_0': [128, 64, 0.25, 0.5], 'office-counter_0_0': [192, 64, 0.1667, 0.5],
        'office-boxes-small_0_0': [128, 128, 0.25, 0.25], 'office-boxes-large_0_0': [192, 128, 0.1667, 0.25],
    };
    // and the tiles: a cell each, opaque from edge to edge, no ink
    const TILES = ['office-wall-white_0_0', 'office-floor-autotile_center', 'office-warm-autotile_center'];
    // not the tool's: two no room places (#301), the cooler (generate_cooler_art.py), and the dark round every interior,
    // which the pagodas' and the temple's wall pieces are drawn to meet (0c0c11: pagodas.test.js, temple.test.js)
    const LEFT = ['office-clock_0_0', 'office-poster-chart_0_0', 'office-fridge_0_0', 'office-void-autotile_center'];
    // drawn, and placed by no room today
    const SPARE = ['office-counter_0_0', 'office-watercooler_0_0'];
    const sprite = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    // the first block that is not one colour, or null: shrunk by 2 and enlarged again, the picture is the same
    const offGrid = ({ width: w, height: h, data }) => {
        const at = (x, y) => data.readUInt32BE((y * w + x) * 4);
        for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
            if (![[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => at(x + dx, y + dy) === at(x, y))) return [x, y];
        }
        return null;
    };

    test('the office kit is drawn in the house look: doubled pixels, sheet colours, a small palette, inked silhouettes, tiles without ink (#301, #415)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const tool = fs.readFileSync(path.join(GV2, 'tools', 'generate_office_art.py'), 'utf8');
        const sheets = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheets.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        const all = { ...OBJECTS, ...Object.fromEntries(TILES.map((key) => [key, [64, 64, 0.5, 0.5]])) };
        for (const [key, [width, height, anchorX, anchorY]] of Object.entries(all)) {
            const im = sprite(key), { width: w, height: h, data } = im;
            const tile = TILES.includes(key);
            assert.deepStrictEqual([w, h], [width, height], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { anchorX, anchorY, frameCount: 1 }, key);
            assert.ok(cfg.tilePalette.includes(key), key);
            assert.ok(tool.includes(`'${key}'`), `${key}: generate_office_art.py does not draw it`);
            assert.strictEqual(offGrid(im), null, `${key}: not a 2x2 block`);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: alpha ${data[i + 3]}`);
                if (data[i + 3] !== 255) continue;
                counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1);
                opaque++;
            }
            assert.deepStrictEqual([...counts.keys()].filter((col) => !sheets.has(col)), [], `${key}: colours in no GuttyKreum sheet`);
            assert.ok(Math.max(...counts.values()) <= opaque / 2, `${key}: one colour covers over half`);
            if (tile) {
                assert.strictEqual(opaque, w * h, `${key}: a tile with a hole in it`);
                assert.ok(counts.size >= 4 && !counts.has('0a1627'), `${key}: ${counts.size} colours, ink ${counts.has('0a1627')}`);
                continue;
            }
            // 8 to 16 colours for a sprite of one or two cells, up to 24 for the piles of cartons
            assert.ok(counts.size >= 8 && counts.size <= (w * h > 2 * 64 * 64 ? 24 : 16), `${key}: ${counts.size} colours`);
            const clear = (x, y) => x < 0 || y < 0 || x >= w || y >= h || data[(y * w + x) * 4 + 3] === 0;
            let top = h, bottom = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (clear(x, y)) continue;
                top = Math.min(top, y);
                bottom = Math.max(bottom, y);
                if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    assert.strictEqual(hex(data, (y * w + x) * 4), '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
                }
            }
            // the till stands on the table top of office-counter2 (rows 16..43 of its cell), not on its front or in the air
            if (key === 'office-register_0_0') assert.ok(top >= 8 && bottom >= 40 && bottom <= 45, `the till is at rows ${top}..${bottom}`);
            // that table top is where it was: under the till on either cell, bare so the till may stand on either
            if (key === 'office-counter2_0_0') assert.deepStrictEqual([top, bottom], [14, 63], 'the counter\'s rows');
        }
        // office-counter is office-counter2's table, 16px into a canvas a cell wider
        const two = sprite('office-counter2_0_0'), three = sprite('office-counter_0_0');
        for (let y = 0; y < 64; y++) for (let x = 0; x < 192; x++) {
            const from = x >= 16 && x < 144 ? two.data.readUInt32BE((y * 128 + x - 16) * 4) : 0;
            assert.strictEqual(three.data.readUInt32BE((y * 192 + x) * 4), from, `office-counter (${x},${y})`);
        }
        // nothing of the old pack comes back under an office-* name
        const files = fs.readdirSync(path.join(GV2, 'assets', 'sprites')).filter((f) => /^office-.*\.png$/.test(f)).map((f) => f.slice(0, -4));
        assert.deepStrictEqual(files.sort(), [...Object.keys(all), ...LEFT].sort());
        const check = fs.readFileSync(path.join(GV2, 'tools', 'check_generators.py'), 'utf8');
        assert.ok(check.includes("'generate_office_art'") && check.indexOf("'generate_office_art'") < check.indexOf('ART_TOOLS += [WORLDMAP]'),
            'check_generators.py runs the art tool, before the world map');
    });

    test('every office-* sprite a room places is on the 2x2 grid; the two left as they were are placed by none (#301)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const placed = new Set();
        for (const room of Object.values(cfg.rooms)) {
            for (const layer of room.layers || []) {
                for (const t of Object.values(layer.tiles || {})) placed.add(cfg.tilePalette[t]);
            }
        }
        const office = [...placed].filter((key) => /^office-/.test(key)).sort();
        for (const key of [...Object.keys(OBJECTS), ...TILES]) {
            assert.strictEqual(office.includes(key), !SPARE.includes(key), `${key}: placed ${office.includes(key)}; is it still drawn for something?`);
        }
        for (const key of office) assert.strictEqual(offGrid(sprite(key)), null, `${key} is placed and is not on the 2x2 grid`);
        // the wall clock went with the Izakaya's rebuild (#286) and no room ever hung the chart: redraw one before placing it again
        for (const key of ['office-clock_0_0', 'office-poster-chart_0_0']) assert.ok(!placed.has(key), `${key} is placed again`);
    });
};
```
