# Fukuoka department store, office block and mannequin in the house look (#351)

Part 4 of 5 of #323, for #291. Sibling tickets redraw other functions of the same file (#318, #348, #349,
#353, #354, #356, #358, #360).

## Context

`gamev2/tools/generate_fukuoka_town_art.py` draws `fukuoka-dept-store_0_0` (5x6 cells) and
`fukuoka-office_0_0` (3x6) flat-on in colours that are not in the GuttyKreum sheets (`CH*`, `BRZ*`, `WARM`,
`ffffff`), with pale lit glass, an ink outline, `polygon`/`line` calls, and 43 and 28 colours. The ticket asks
for both, and the `mannequin()` helper in the store's windows, in the house look
(`gamev2/docs/generators-and-checks.md`, "House look: GuttyKreum"): a roof seen from above, dark glass with a
slanted glare, lamps in `c6a663`, a navy outline. Keys, sizes, anchors, door and solid cells do not change.

Two facts found while designing:

- **Neither sprite is placed anywhere.** No room, `.tmj`, prefab, `config.json` entry or test names them;
  only the tool's own preview (`scenes()`, `fukuoka_art_station.png`) shows them. So the ticket's
  `play.js render <room>` has no room to render: the tool's `--scenes` picture, day and night, stands in.
  Nothing a player sees changes, and no map, config or world-map file changes.
- The tool is not in `check_generators.py` and rewrites about 110 PNGs with the same pixels on every run
  (#379, open). Commit only the two PNGs whose pixels change.

Before: `/work/media/351-before-sprites.png`. A prototype of this design (the code below, run outside the
repository): `/work/media/351-prototype-sprites.png`, `351-prototype-station-scene.png`,
`351-prototype-station-scene-night.png`.

## Approach

Replace the three function bodies with the code under "Changes", which was prototyped and measured: every
opaque pixel is a pack colour, 24 colours (store) and 22 (office), the largest colour share is 15% and 21%.

- **Roof**: the top of each sprite (y 8 to 37) is a flat roof seen from above, as on `seven_eleven()` and the
  pack's `GK_DB_B` blocks: a pale steel coping lit on its north and west edges, a field of panels with
  staggered joints, its south and east sides in shade, condensers that cast a shade. The store's three flags
  and the office's tank and aerial stand on it.
- **Walls**: the charcoal tile is kept (8x6 panels) but in the pack's steel ramp: `47485d`, lit arris
  `575f79`, joints `2a2636`, the east end `3c3a4c`. The file's `tile_wall()` and `CH*` are left alone: they
  are the station's (#353).
- **Glass**: every pane is `pane()` from `generate_sendai_art` (dark `2c2d51`, slanted `4b6396` glare, a
  shaded head). What is inside is drawn over the glass, as in the pub and the 7-Eleven: escalator lamps,
  ceiling lamps, mannequins, a desk lamp.
- **Lamps**: `c6a663` with an `f3d890` heart, one under each `lit` spot in `PIECES`. Two spots move a few
  pixels to stay on their lamp (below).
- **Mannequin**: a dress form on a stand in three tones of its coat's ramp, lit from the left. It gains an
  optional sixth parameter `lo`; `dept_store()` is its only caller.
- **Finish**: `outline(im, NAVY)`, then two rows of `2a3151` at alpha 90 on the pavement, painted only into
  clear pixels (as the yatai of #303).
- **Rectangles, points and pixel access only**, so every Pillow paints the same pixels: no `polygon`,
  `line`, `star()`, `glazing()`, `glass_door()`, `bulbs()`, `footing()`. `text()`, `ctext()` and `glyphs()`
  stay (they draw rectangles).
- **Names local to this section, prefixed `T_`/`t_`** (Tenjin), and the one new import placed with them, so
  the sibling tickets editing the same file do not conflict. No shared helper, file-level import or
  file-level colour is edited or removed. If a sibling has already landed `pane` as a file-level import, drop
  the local import line.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

1. Replace everything from `def mannequin(d, x, y, coat, hi):` to `office_block()`'s `return im` (lines 2601 to 2712
   on master; the "Ground families" banner after it stays) with:

```python
from generate_sendai_art import pane                       # noqa: E402  (dark glass, a slanted glare)

T_SHADE = rgb('2a3151', 90)
T_WALL, T_WALL_HI, T_WALL_LO, T_JOINT = rgb('47485d'), rgb('575f79'), rgb('3c3a4c'), rgb('2a2636')
T_ROOF_HI = rgb('698592')
T_STEEL, T_STEEL_LO = rgb('94a2a8'), rgb('848295')
T_CREAM, T_CREAM_HI, T_CREAM_LO = rgb('e4cecc'), rgb('fafcfd'), rgb('be9e8c')
T_LAMP, T_LAMP_HI, T_BRZ, T_BRZ_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b'), rgb('86624f')
T_RED, T_RED_HI, T_RED_LO = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31')
T_GRN, T_GRN_HI, T_GRN_LO = rgb('508582'), rgb('83af6f'), rgb('395050')
T_STAR = ['......#......', '......#......', '.....###.....', '.....###.....', '#############', '.###########.',
          '..#########..', '...#######...', '...#######...', '..####.####..', '..###...###..', '.##.......##.']


def t_wall(d, x0, y0, x1, y1):
    """Charcoal tile in the pack's steel: panels 8 x 6, a lit upper arris, the east end in shade."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u, v, far = (x - x0) % 8, (y - y0) % 6, x > x1 - 4
            if v == 5 or u == 7:
                c = T_JOINT
            elif v == 0 and not far and h3((x - x0) // 8, (y - y0) // 6, 4) < 150:
                c = T_WALL_HI
            else:
                c = T_WALL_LO if far or h3((x - x0) // 8, (y - y0) // 6, 1) < 50 else T_WALL
            d.point((x, y), fill=c)
    d.rectangle([x0, y0, x0, y1], fill=T_WALL_HI)


def t_roof(d, x0, y0, x1, y1):
    """A flat roof seen from above: slate panels inside a steel coping, lit on the north and west."""
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=T_STEEL)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=T_CREAM_HI); d.rectangle([x0 + 1, y0 + 1, x0 + 1, y1 - 1], fill=T_CREAM_HI)
    d.rectangle([x0 + 2, y1 - 1, x1 - 1, y1 - 1], fill=T_STEEL_LO); d.rectangle([x1 - 1, y0 + 2, x1 - 1, y1 - 1], fill=T_STEEL_LO)
    d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], fill=NAVY)
    a, b, c, e = x0 + 5, y0 + 5, x1 - 5, y1 - 5
    d.rectangle([a, b, c, e], fill=T_WALL_HI)
    for n, x in enumerate(range(a, c, 9)):                         # panels, their joints staggered
        d.rectangle([x, b, x, e], fill=T_WALL)
        d.rectangle([x + 1, b, min(x + 8, c), b], fill=T_ROOF_HI)
        for y in range(b + 4 + n % 3 * 5, e, 11):
            d.rectangle([x + 1, y, min(x + 8, c), y], fill=T_WALL)
    d.rectangle([a, e - 1, c, e], fill=T_JOINT); d.rectangle([c - 2, b, c, e], fill=T_JOINT)


def t_plant(d, x, y):
    """A condenser on the roof and its shade, 18 x 12."""
    d.rectangle([x, y, x + 17, y + 11], fill=NAVY)
    d.rectangle([x + 1, y + 1, x + 16, y + 10], fill=T_STEEL); d.rectangle([x + 1, y + 1, x + 16, y + 1], fill=T_CREAM_HI)
    d.rectangle([x + 3, y + 3, x + 10, y + 9], fill=T_STEEL_LO); d.rectangle([x + 5, y + 5, x + 8, y + 7], fill=T_JOINT)
    d.rectangle([x + 12, y + 4, x + 14, y + 4], fill=T_WALL); d.rectangle([x + 12, y + 7, x + 14, y + 7], fill=T_WALL)
    d.rectangle([x + 2, y + 12, x + 18, y + 13], fill=T_JOINT)


def t_sparkle(d, x, y, c):
    d.rectangle([x - 2, y, x + 2, y], fill=c); d.rectangle([x, y - 2, x, y + 2], fill=c)


def t_shadow(im, rows):
    """The shadow on the pavement: `rows` of (y, x0, x1), painted only where nothing is drawn."""
    px = im.load()
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            if not px[x, y][3]:
                px[x, y] = T_SHADE


def t_footing(d, x0, x1, y):
    d.rectangle([x0, y, x1, y + 2], fill=T_STEEL_LO); d.rectangle([x0, y, x1, y], fill=T_CREAM_HI)
    d.rectangle([x0, y + 2, x1, y + 2], fill=T_WALL_HI)
    for x in range(x0 + 15, x1, 16):
        d.rectangle([x, y + 1, x, y + 2], fill=T_WALL)


def t_doors(d, x0, y0, x1, y1, leaves):
    """Glass doors in a bronze frame under a lamp-lit header; `leaves` are (xa, xb) panes."""
    d.rectangle([x0, y0, x1, y1], fill=T_BRZ_LO); d.rectangle([x0, y0, x0, y1], fill=T_BRZ)
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 7], fill=T_LAMP); d.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 2], fill=T_LAMP_HI)
    d.rectangle([x0 + 2, y0 + 7, x1 - 2, y0 + 7], fill=T_BRZ)
    d.rectangle([x0 + 2, y0 + 8, x1 - 2, y0 + 8], fill=T_JOINT)
    for xa, xb in leaves:
        pane(d, xa, y0 + 9, xb, y1, 9)
    m = (leaves[0][1] + leaves[-1][0]) // 2
    for x in (m - 2, m + 2):
        d.rectangle([x, (y0 + y1) // 2 + 3, x, (y0 + y1) // 2 + 6], fill=T_LAMP_HI)


def mannequin(d, x, y, coat, hi, lo=None):
    """A dress form in a coat on its stand, seen through the glass: 9 x 24, lit from the left."""
    lo = lo or coat
    d.rectangle([x + 2, y, x + 4, y + 2], fill=T_CREAM)
    d.point((x + 2, y), fill=T_CREAM_HI); d.rectangle([x + 4, y + 1, x + 4, y + 2], fill=T_CREAM_LO)
    d.point((x + 3, y + 3), fill=T_CREAM_LO)
    for r in range(14):                                           # the coat, flaring to its hem
        w = r // 7
        d.rectangle([x - w, y + 4 + r, x + 6 + w, y + 4 + r], fill=coat)
        d.point((x - w, y + 4 + r), fill=hi)
        d.rectangle([x + 5 + w, y + 4 + r, x + 6 + w, y + 4 + r], fill=lo)
    d.rectangle([x, y + 4, x + 5, y + 4], fill=hi)
    d.rectangle([x - 1, y + 17, x + 7, y + 17], fill=lo)
    d.point((x + 3, y + 8), fill=lo); d.point((x + 3, y + 11), fill=lo)        # buttons
    d.rectangle([x + 3, y + 18, x + 3, y + 22], fill=T_STEEL_LO)               # the stand
    d.rectangle([x + 1, y + 23, x + 5, y + 23], fill=T_STEEL_LO)


def dept_store():
    """A Tenjin department store for the downtown blocks, in the house look: a
    flat roof seen from above with three flags on it, a windowless mass of
    charcoal tile, a dark glass atrium slot up its middle with the escalators'
    lamps inside, two long Christmas banners, a bulb-edged marquee over show
    windows."""
    im, d = canvas(5, 6)                 # 160 x 192
    # ---- the roof, seen from above: slate inside a steel coping, plant, three flags --------------
    t_roof(d, 5, 8, 154, 37)
    t_plant(d, 46, 15); t_plant(d, 96, 15)
    for x, (c, hi_, lo_) in ((30, (T_RED, T_RED_HI, T_RED_LO)), (80, (T_CREAM_HI, T_CREAM_HI, T_CREAM)), (130, (T_GRN, T_GRN_HI, T_GRN_LO))):
        d.rectangle([x, 1, x, 24], fill=T_STEEL_LO); d.rectangle([x + 1, 25, x + 4, 25], fill=T_JOINT)
        d.rectangle([x + 1, 1, x + 8, 5], fill=c); d.rectangle([x + 1, 1, x + 8, 1], fill=hi_)
        d.rectangle([x + 1, 5, x + 8, 5], fill=lo_)
    # ---- the wall: charcoal tile, a bronze string at each floor ----------------------------------
    t_wall(d, 6, 38, 153, 124)
    d.rectangle([6, 38, 153, 39], fill=T_JOINT)                   # the coping's shade
    for y in (60, 82, 104):
        d.rectangle([6, y, 153, y], fill=T_BRZ_LO); d.rectangle([6, y + 1, 153, y + 1], fill=T_JOINT)
    # ---- the atrium slot: dark glass the whole height, the escalators' lamps inside --------------
    d.rectangle([62, 42, 97, 124], fill=T_BRZ_LO); d.rectangle([62, 42, 62, 124], fill=T_BRZ)
    pane(d, 64, 44, 94, 124, 11)
    for x in (71, 79, 87):
        d.rectangle([x, 44, x, 124], fill=NAVY)
    for y in (60, 82, 104):
        d.rectangle([64, y, 94, y], fill=T_BRZ_LO); d.rectangle([64, y + 1, 94, y + 1], fill=NAVY)
    for k in range(4):                                            # the escalators, a lamp every other step
        for t in range(0, 27, 2):
            d.point((66 + t, 57 + k * 22 - t // 2), fill=T_LAMP_HI if t % 8 == 0 else T_LAMP)
    # ---- two long banners: red with a star and SALE, green with a tree and XMAS ------------------
    for x0, (body, hi_, lo_), word in ((18, (T_RED, T_RED_HI, T_RED_LO), 'SALE'), (116, (T_GRN, T_GRN_HI, T_GRN_LO), 'XMAS')):
        d.rectangle([x0 + 2, 46, x0 + 27, 116], fill=T_JOINT)     # its shade on the tile
        d.rectangle([x0 - 1, 42, x0 + 26, 43], fill=T_BRZ_LO); d.rectangle([x0 - 1, 42, x0 + 26, 42], fill=T_BRZ)
        d.rectangle([x0, 44, x0 + 25, 114], fill=body)
        d.rectangle([x0, 44, x0 + 1, 114], fill=hi_); d.rectangle([x0 + 22, 44, x0 + 25, 114], fill=lo_)
        d.rectangle([x0, 113, x0 + 25, 114], fill=lo_)
        for x in range(x0 + 2, x0 + 25, 3):
            d.point((x, 112), fill=T_LAMP); d.point((x, 45), fill=T_LAMP)
        text(d, word, x0 + 10, 64, T_CREAM_HI, 1, True)
        if word == 'SALE':
            glyphs(d, [T_STAR], x0 + 6, 47, T_LAMP); d.rectangle([x0 + 11, 51, x0 + 13, 53], fill=T_LAMP_HI)
            t_sparkle(d, x0 + 12, 104, T_LAMP)
        else:
            for k in range(3):                                    # a fir in three tiers, a star on it
                for r in range(4):
                    hw = k + r
                    d.rectangle([x0 + 12 - hw, 49 + k * 3 + r, x0 + 13 + hw, 49 + k * 3 + r], fill=T_GRN_HI)
            d.rectangle([x0 + 12, 59, x0 + 13, 60], fill=T_BRZ_LO)
            d.rectangle([x0 + 12, 47, x0 + 13, 48], fill=T_LAMP_HI)
            t_sparkle(d, x0 + 12, 104, T_CREAM_HI)
    # ---- the marquee: a cream canopy edged with bulbs, TENJIN on it ------------------------------
    d.rectangle([2, 125, 157, 136], fill=T_CREAM); d.rectangle([2, 125, 157, 125], fill=T_CREAM_HI)
    d.rectangle([2, 135, 157, 136], fill=T_CREAM_LO)
    d.rectangle([2, 137, 157, 137], fill=T_BRZ); d.rectangle([2, 138, 157, 138], fill=T_BRZ_LO)
    ctext(d, 'TENJIN', 80, 127, T_JOINT)
    t_sparkle(d, 50, 130, T_RED); t_sparkle(d, 110, 130, T_RED)
    d.rectangle([4, 139, 155, 139], fill=T_JOINT)
    for n, x in enumerate(range(4, 157, 3)):                      # the bulbs
        d.point((x, 139), fill=T_LAMP_HI if n % 2 == 0 else T_LAMP)
    # ---- the ground floor: show windows of mannequins, the doors ---------------------------------
    t_wall(d, 6, 140, 153, 185)
    d.rectangle([6, 140, 153, 141], fill=T_JOINT)                 # the marquee's shade
    coats = ((T_RED, T_RED_HI, T_RED_LO), (T_LAMP, T_LAMP_HI, T_BRZ), (T_GRN, T_GRN_HI, T_GRN_LO))
    for k, (x0, x1) in enumerate(((10, 54), (106, 150))):
        d.rectangle([x0, 144, x1, 180], fill=T_BRZ_LO)
        d.rectangle([x0, 144, x1, 144], fill=T_BRZ); d.rectangle([x0, 144, x0, 180], fill=T_BRZ)
        pane(d, x0 + 1, 145, x1 - 1, 179, 13)
        for x in range(x0 + 5, x1 - 3, 8):                        # spot lamps at the window's head
            d.rectangle([x, 147, x + 1, 147], fill=T_LAMP); d.point((x, 148), fill=T_LAMP_HI)
        d.rectangle([x0 + 1, 174, x1 - 1, 179], fill=T_WALL); d.rectangle([x0 + 1, 174, x1 - 1, 174], fill=T_WALL_HI)
        for i in range(3):
            mannequin(d, x0 + 6 + i * 13, 150, *coats[(i + k) % 3])
        d.rectangle([(x0 + x1) // 2 + 1, 145, (x0 + x1) // 2 + 1, 179], fill=T_BRZ_LO)
        d.rectangle([x0, 181, x1, 185], fill=T_WALL); d.rectangle([x0, 181, x1, 181], fill=T_WALL_HI)
    t_doors(d, 60, 142, 99, 185, ((63, 78), (81, 96)))
    for x in (57, 102):                                           # a small fir in a tub either side of the doors
        for r in range(17):
            hw = r // 4
            d.rectangle([x - hw, 164 + r, x + hw, 164 + r], fill=T_GRN)
            d.point((x - hw, 164 + r), fill=T_GRN_HI)
            if hw:
                d.point((x + hw, 164 + r), fill=T_GRN_LO)
        d.point((x - 1, 172), fill=T_LAMP_HI); d.point((x + 1, 176), fill=T_RED_HI); d.point((x, 168), fill=T_CREAM_HI)
        d.rectangle([x - 3, 181, x + 3, 185], fill=T_RED_LO); d.rectangle([x - 3, 181, x + 3, 181], fill=T_RED)
    t_footing(d, 4, 155, 186)
    outline(im, NAVY)
    t_shadow(im, [(190, 6, 158), (191, 9, 156)])
    return im


def office_block():
    """A slim downtown office in the same charcoal tile, in the house look: a
    flat roof seen from above with a tank and an aerial, rows of dark glass
    between bronze spandrels, a bank on the ground floor."""
    im, d = canvas(3, 6)                 # 96 x 192
    # ---- the roof, seen from above: a tank, a condenser, the aerial and its red lamp -------------
    t_roof(d, 5, 8, 90, 35)
    t_plant(d, 13, 15)
    d.rectangle([60, 11, 80, 27], fill=NAVY)                      # the tank: its lid, its side
    d.rectangle([61, 12, 79, 17], fill=T_STEEL); d.rectangle([61, 12, 79, 12], fill=T_CREAM_HI)
    d.rectangle([61, 18, 79, 26], fill=T_STEEL_LO); d.rectangle([61, 18, 79, 18], fill=T_WALL)
    d.rectangle([61, 22, 79, 22], fill=T_WALL_HI); d.rectangle([76, 18, 79, 26], fill=T_WALL_HI)
    d.rectangle([63, 28, 82, 29], fill=T_JOINT)
    d.rectangle([47, 3, 48, 24], fill=T_STEEL_LO); d.rectangle([44, 7, 51, 7], fill=T_STEEL_LO)
    d.rectangle([49, 25, 53, 25], fill=T_JOINT)
    d.rectangle([47, 1, 48, 2], fill=T_RED)
    # ---- the wall: three window slots the whole height, glass between bronze spandrels -----------
    t_wall(d, 6, 36, 89, 139)
    d.rectangle([6, 36, 89, 37], fill=T_JOINT)
    lit = ((0, 0), (1, 2), (2, 3))
    for i, x0 in enumerate((12, 38, 64)):
        d.rectangle([x0, 40, x0 + 19, 137], fill=T_JOINT)
        for j, y in enumerate(range(42, 137, 19)):
            for k in (0, 1):
                xa = x0 + 1 + k * 9
                pane(d, xa, y, xa + 8, y + 11, 7)
                if (i, j) in lit:                                 # a ceiling lamp, through the glass
                    d.rectangle([xa + 1, y + 2, xa + 7, y + 2], fill=T_LAMP)
                    d.rectangle([xa + 3, y + 2, xa + 5, y + 2], fill=T_LAMP_HI)
            d.rectangle([x0 + 1, y + 13, x0 + 18, y + 17], fill=T_BRZ_LO)
            d.rectangle([x0 + 1, y + 13, x0 + 18, y + 13], fill=T_BRZ)
            d.rectangle([x0 + 1, y + 17, x0 + 18, y + 17], fill=T_WALL_LO)
    # ---- the ground floor: a bank behind a cream stone surround ----------------------------------
    d.rectangle([4, 140, 91, 146], fill=T_CREAM); d.rectangle([4, 140, 91, 140], fill=T_CREAM_HI)
    d.rectangle([4, 145, 91, 146], fill=T_CREAM_LO)
    d.rectangle([6, 147, 89, 185], fill=T_CREAM)
    for n, y in enumerate(range(153, 185, 6)):                    # coursed stone
        d.rectangle([6, y, 89, y], fill=T_CREAM_LO)
        for x in range(10 + n % 2 * 8, 89, 16):
            d.rectangle([x, y - 5, x, y - 1], fill=T_CREAM_LO)
    d.rectangle([6, 147, 89, 148], fill=T_CREAM_LO)               # the band's shade
    d.rectangle([6, 149, 6, 185], fill=T_CREAM_HI); d.rectangle([86, 147, 89, 185], fill=T_CREAM_LO)
    d.rectangle([10, 150, 50, 160], fill=T_BRZ); d.rectangle([11, 151, 49, 159], fill=rgb('2c2d51'))
    d.rectangle([11, 151, 49, 151], fill=rgb('2a3151'))
    text(d, 'BANK', 19, 152, T_LAMP_HI)
    d.rectangle([10, 164, 50, 180], fill=T_BRZ_LO)
    d.rectangle([10, 164, 50, 164], fill=T_BRZ); d.rectangle([10, 164, 10, 180], fill=T_BRZ)
    pane(d, 11, 165, 49, 179, 11)
    d.rectangle([30, 165, 30, 179], fill=T_BRZ_LO)
    d.rectangle([13, 174, 27, 179], fill=T_WALL); d.rectangle([13, 174, 27, 174], fill=T_WALL_HI)   # a counter
    d.rectangle([33, 177, 47, 179], fill=T_BRZ_LO); d.rectangle([33, 177, 47, 177], fill=T_BRZ)     # a desk, its lamp
    d.rectangle([37, 169, 42, 170], fill=T_LAMP); d.rectangle([38, 171, 41, 171], fill=T_LAMP_HI)
    d.rectangle([39, 172, 40, 176], fill=T_BRZ_LO)
    t_doors(d, 58, 150, 86, 185, ((61, 71), (73, 83)))
    d.rectangle([10, 182, 50, 185], fill=T_STEEL); d.rectangle([10, 182, 50, 182], fill=T_CREAM_HI)
    d.rectangle([10, 185, 50, 185], fill=T_STEEL_LO)
    for x in (12, 42):                                            # clipped box in the stone tubs
        d.rectangle([x, 178, x + 7, 181], fill=T_GRN); d.rectangle([x + 1, 177, x + 6, 177], fill=T_GRN_HI)
        d.point((x, 178), fill=T_GRN_HI); d.point((x + 3, 179), fill=T_GRN_HI)
        d.rectangle([x + 7, 178, x + 7, 181], fill=T_GRN_LO); d.rectangle([x + 1, 181, x + 7, 181], fill=T_GRN_LO)
    t_footing(d, 4, 91, 186)
    outline(im, NAVY)
    t_shadow(im, [(190, 6, 94), (191, 9, 92)])
    return im
```

   The drawing is settled by the prototype; adjust a coordinate only if the look at step "Tests" shows a
   fault, and keep the rules above when doing so.

2. In `PIECES`, for these two keys only: `key`, size, `HS`, `door`, `solid` unchanged. Two `lit` spots move
   onto their lamps, and the descriptions say what is drawn:
   - `fukuoka-dept-store_0_0`: last spot `[1.0, 1.3, 0xffd84a, 0.6, 0.5]` -> `[0.95, 1.65, 0xffd84a, 0.6, 0.5]`
     (the SALE star, now under the roof). Description: `"A department store for the station and downtown
     blocks (in place of a stock high-rise), in the house look: a flat roof seen from above inside a steel
     coping with two condensers and three flags, a windowless mass of charcoal tile with bronze strings, a
     dark glass atrium slot up its middle with the escalators' lamps inside, two long Christmas banners (red:
     a gold star and SALE; green: a tree and XMAS), a cream marquee edged with bulbs lettered TENJIN (the
     downtown's name), and dark show windows of mannequins under spot lamps either side of bronze-framed glass
     doors (middle cell) with a small fir in a tub each side."`
   - `fukuoka-office_0_0`: fifth spot `[2.3, 3.4, WARM_C, 0.6, 0.4]` -> `[2.3, 3.2, WARM_C, 0.6, 0.4]`.
     Description: `'A slim downtown office in the same charcoal tile (a second filler front), in the house
     look: a flat roof seen from above with a condenser, a tank and an aerial with a red lamp, three window
     slots the whole height of dark glass between bronze spandrels, three floors with a ceiling lamp on, and
     a bank on the ground floor behind coursed cream stone - a BANK plate, a window with a counter and a desk
     lamp, glass doors under a lamp-lit header (east cell), clipped box in stone tubs.'`

Nothing else in the file changes (not the module docstring, `scenes()`, `tile_wall`, `CH*`, `BRZ*`).

### `gamev2/assets/sprites/fukuoka-dept-store_0_0.png`, `fukuoka-office_0_0.png`

Regenerated: 320x384 and 192x384 as before. No other PNG is committed (see "Tests", step 2).

### `gamev2/tools/tests/fukuoka-tenjin-art.test.js` (new; found by name)

Same shape as `house-look.test.js` (`module.exports = ({ test, assert, fs, path, GV2, require }) => {...}`,
`png = require('./png')`, pack colours read by walking `art-source/GuttyKreum`). One test, named
`'Fukuoka\'s department store and office block are in the house look: pack colours, at most 24 of them, a navy
silhouette, a roof seen from above, dark glass doors, gold lamps (#351)'`, which for each of
`{'fukuoka-dept-store_0_0': [320, 384], 'fukuoka-office_0_0': [192, 384]}` asserts:

- the size; every 2x2 block is one colour;
- every drawn pixel is a pack colour and not `ffffff` or `000000`; alpha is 255, or 90 and then `2a3151`,
  and there is some of that shadow;
- at most 24 distinct opaque colours, and no colour is over a quarter of the opaque pixels;
- every opaque pixel with a clear (alpha 0) 4-neighbour is `172459`;
- cell row 0 (y < 64) holds `94a2a8` (coping) and `698592` (roof panels) and no `2c2d51` (no window there);
- the door cell `[2, 5]` (x 128 to 191, y 320 to 383) holds more than 1000 px of `2c2d51`
  (prototype: 2748 and 1668);
- `c6a663` and `f3d890` are both present.

## Data and interfaces

- `mannequin(d, x, y, coat, hi, lo=None)`: one optional parameter added; the first five are as before.
- `PIECES`: two `lit` spots moved and two descriptions reworded (above). These reach only the tool's night
  preview and its `--manifest` output; no file in the repository holds them.
- No change to `config.json`, `tiled/`, `devhouse.world`, `assets/map`, `check_generators.py` or any room.

## Tests

From `gamev2/`:

1. `python3 tools/generate_fukuoka_town_art.py --scenes /tmp/351 --sheet /tmp/351/sheet.png` (outside the
   repository).
2. Put back the PNGs the run re-encoded without changing a pixel (#379); exactly the two keys must remain:

```bash
python3 - <<'EOF'
import io, subprocess
from PIL import Image
for f in subprocess.run(['git', 'diff', '--name-only', '--relative', '--', 'assets/sprites'],
                        capture_output=True, text=True).stdout.split():
    old = Image.open(io.BytesIO(subprocess.run(['git', 'show', 'HEAD:gamev2/' + f], capture_output=True).stdout))
    if old.convert('RGBA').tobytes() == Image.open(f).convert('RGBA').tobytes():
        subprocess.run(['git', 'checkout', '--', f])
    else:
        print('changed:', f)
EOF
```

3. Look at `/tmp/351/fukuoka_art_station.png` and `fukuoka_art_station_night.png` (the two fronts beside
   the station; at night every glow sits on a lamp), and at the two sprites beside approved work:
   `python3 tools/house_look.py --sheet /tmp/351/look.png --scale 2 assets/sprites/fukuoka-dept-store_0_0.png
   assets/sprites/fukuoka-office_0_0.png assets/sprites/seven-eleven_0_0.png assets/sprites/sendai-pub_0_0.png
   assets/sprites/yatai-ramen_0_0.png`. Compare with the
   prototype images named under "Context". Save what you look at to `/work/media/`.
4. The five checks: `node tools/test_game.js` (runs the new test), `python3 tools/test_blog_to_npc.py`,
   `node tools/play.js check`, `python3 tools/check_generators.py` (expect no DRIFT at all: the tool is not
   in it and no room or map uses the sprites), `python3 tools/sync_cities.py --check`.
5. Browser: there is nothing new to see in the game, so no regression assertion changes. Say so in the
   summary rather than claiming a play-through of the sprites.

Commit: generator, two PNGs, the test; message `gamev2: ... (#291)` as the ticket asks. Rooms touched: none.

## Risks and open questions

- **No room shows the sprites**, so "render the room and look" is met by the tool's scene only. They reach
  players when a town plan places them (#219's stages); the `lit` spots are first used by the game then.
- **The station next door** still has the old charcoal (`CH*`) until #353; the two will differ in tone in
  the scene picture until then. If #353 has landed first and has a pack-colour tile wall, use its colours for
  `T_WALL*`/`T_JOINT` so the three fronts match, and say so.
- **Outline colour**: navy `172459` as the ticket and #303 say; the house-look doc's text still names ink
  `0a1627`. Follow the ticket.
- **Merge conflicts** with the sibling tickets are limited to this section and its two `PIECES` entries;
  whoever lands second rebases. If a sibling's run has re-encoded these two PNGs, regenerate after the rebase.
- **24 colours** is the doc's upper bound and the store sits on it: adding a tone means merging another.
