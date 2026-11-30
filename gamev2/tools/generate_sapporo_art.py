#!/usr/bin/env python3
"""generate_sapporo_art.py — draw Sapporo's own buildings and street pieces (issue #219).

Sapporo had two sprites of its own (the Clock Tower and the TV Tower, from
tools/generate_hokkaido.py) and borrowed Osaka's high-rises and the generic
townhouses for everything else. These are the pieces its five districts are
rebuilt from, drawn the way generate_hokkaido.py / generate_fukuoka_art.py draw
theirs: shaded pixel art in the GuttyKreum palette, at half size (one drawn
pixel = one pixel of a 32px tile) and pixel-doubled, lit from the left, with a
1px ink outline, and all of it under snow. Not line-art placeholders. A sign
that copies a famous real one carries its real name (docs/generators-and-checks.md,
Names on signs): the Nikka king at Susukino crossing (#485) and the ramen alley's
gate, ラーメン横丁 (#529). Every other sign is a generic word.

Station front
  sapporo-station-front_0_0   10x7  Sapporo Station: a four-storey glazed hall
                                    with the star clock, stone wings, a long
                                    canopy with snow on it, a stub of the
                                    station tower behind the east wing
  sapporo-akarenga_0_0         7x6  the Former Hokkaido Government Office: red
                                    brick, slate roof, green copper dome, the
                                    red pioneer star in its gable
  sapporo-office-brick_0_0     4x7  filler: a red-brick office block
  sapporo-office-glass_0_0     5x6  filler: a brick-framed glass block with a
                                    rooftop board (KITA, the red star)
  sapporo-konbini_0_0          4x3  a konbini front in this style (drawn when the
                                    town's 7-Eleven tile was bare line art)
  The station front, the Akarenga, the konbini and the streetcar are in the
  house look: the pack's colours (the S_* ramps), every window dark glass
  with a slanted glare and never lit yellow, drawn with rectangles and
  integer tests, ending in s_finish (the snow shaded by form(), the ink).
Tanukikoji (the covered arcade)
  tanukikoji-gate_0_0          4x4  the arcade's arch: a tanuki medallion over
                                    a red board, bulbs under the arch; you walk
                                    through the two middle cells
  tanukikoji-rib_0_0           4x3  a rib of the roof: the arch without the
                                    board, glass between its chords, banners
  tanukikoji-shop-souvenir_0_0 3x4  three north-row shopfront modules under one
  tanukikoji-shop-crab_0_0     3x4  length of the arcade's glass roof each;
  tanukikoji-shop-drug_0_0     3x4  they tile side by side
  tanukikoji-south-row-a/-b    3x3  the south row seen from behind under the
                                    same roof; its top row overhangs the street
  tanukikoji-end-sign_0_0      1x4  the roof's east / west end: a post and the
                                    upright タヌキ sign
Susukino
  susukino-neon-corner_0_0     5x7  the crossing's neon building: a flat roof
                                    seen from above, the Nikka board (the king on
                                    gold stained glass over NIKKA) between a
                                    ススキノ and a やきとり upright, two sign
                                    boards, dark windows with neon tubes,
                                    カラオケ / すし / スナック uprights
  susukino-ramen-gate_0_0      3x3  the ramen alley's gate: kawara, a gold
                                    board, a row of red paper lanterns; walk
                                    through
  susukino-ramen-stall-a/-b    3x3  a ramen counter of the alley: kawara, a
                                    kana board, a split noren (red / navy) over
                                    an open counter under a dim gold lamp, three
                                    stools; no door
  susukino-karaoke_0_0         4x5  a karaoke / bar front: a flat roof, dark
                                    rooms each with its neon tube and a singer
  susukino-neon-lanterns_0_0   1x2  a pole of small neon signs, and
  ramen-alley-lanterns_0_0     1x2  a post of paper lanterns. Their keys hold
                                    `-lanterns`, so src/DayNight.js gives each
                                    a halo at night like every other lantern
                                    (the game has no lit-window layer: a halo on
                                    a lamp/lantern cell is the only emissive)
Odori Park
  snow-sculpture-castle_0_0    5x4  the big one: a castle keep carved in snow
  snow-sculpture-tanuki_0_0    2x3  a snow tanuki in a straw hat
  snow-sculpture-bear_0_0      3x2  a snow bear, side on, a salmon in its jaws
  snowfest-stall-corn_0_0      3x3  festival tents, striped ridge tents seen
  snowfest-stall-drinks_0_0    3x3  from above: grilled corn, hot drinks
  odori-fountain_0_0           3x3  the fountain frozen over, lights in the ice
  odori-lamp-post_0_0          1x2  the park's lamp: a dim gold globe on a green
                                    iron post (`lamp-post`: a halo at night)
  odori-bench_0_0              2x1  a green iron park bench under snow
  These, the ramen alley's lantern post and Susukino's six night pieces end
  in odori_finish: the pack's colours, snow shaded in the pack's blues
  (form), the pack's ink. Susukino's are drawn in the pack's colours
  directly: windows of dark glass, neon and lit boards in their own colour,
  lamps in dim gold, lettering in PixelMplus12 (tools/house_look.py).
Streetcar
  tram-rail-h / -v / -cross    1x1  track: an opaque ground tile in place of the
                                    road tile - setts, grey rails, dark grooves
  tram-pole_0_0                2x3  an overhead-wire pole with its bracket arm
  sapporo-streetcar_0_0        5x3  a green and cream streetcar, side on, its
                                    feet on the bottom edge like train-green
Kerbs
  snowbank-h / -v / -pile      1x1  what the plough leaves along a kerb
Ground
  arcade-brick-autotile_*      1x1  basket-weave red brick with a stone kerb (9
                                    autotile roles) - the arcade's floor
  snow-path-autotile_*         1x1  a path trodden through the snow (9 roles):
                                    the snow tile a shade lower, boot prints
  susukino-asphalt-autotile_*  1x1  dark wet asphalt with neon lying in it (9
                                    roles) - Susukino's ground

This tool writes the PNGs into assets/sprites/ and registers every one in
config.json (spriteMetadata, tileNames), as generate_fukuoka_art.py does; the
palette grows when a generator first places a sprite (roomgen.pidx). The
prefabs of the pieces that are placed are in tools/make_prefabs.py, the two
office blocks' doors in roomgen.TOWER_DOORS, and the town itself is built by
tools/generate_sapporo.py - stage by stage, so most of this is not placed yet.

Deterministic (no randomness, no clock): two runs give byte-identical files.
Needs Pillow. Run from gamev2/:
    python3 tools/generate_sapporo_art.py [--sheet sheet.png] [--scenes dir] [--manifest out.json]
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

from generate_hokkaido import (rgb, canvas, outline, snow_cap, tiles, CLEAR, INK, NAVY,
                               RED, RED_HI, RED_LO, RED_DK, CREAM, CREAM_LO, CREAM_DK,
                               WHITE, SNOW, SNOW_LO, GLASS, GLASS_HI, GLASS_DK,
                               WOOD, WOOD_LO, WOOD_DK, STONE, STONE_LO, STONE_DK,
                               GREEN, GREEN_LO, GREEN_HI, GOLD, AMBER)

SPR = 'assets/sprites'

WOOD_HI = rgb('d2a58c')
BRICK, BRICK_HI, BRICK_LO, BRICK_DK = rgb('b8614a'), rgb('cf7c63'), rgb('9a4c39'), rgb('74382e')
SNOW_SH, SNOW_DK = rgb('a9bbd6'), rgb('8497b8')        # snow in shade / in deep shade
DARK = rgb('2a2330')
NIGHT = rgb('1b2040')
PURPLE, PURPLE_LO, PURPLE_HI = rgb('6b4a8c'), rgb('4a3266'), rgb('8d6bb0')
PINK, PINK_HI = rgb('f0669e'), rgb('fbb4d0')
CYAN, CYAN_LO = rgb('66dcea'), rgb('2f93b0')
LIME = rgb('8fe08a')
FOX, FOX_LO = rgb('e8873a'), rgb('b85e24')
TRAM, TRAM_HI, TRAM_LO = rgb('3d6a52'), rgb('5d8f70'), rgb('294a3b')
WARM = rgb('f6dc8c')                                    # lamplight behind glass

# ---- lettering ----------------------------------------------------------------
FONT = {
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'B': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
    'C': ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'],
    'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
    'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
    'G': ['.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.###.'],
    'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'I': ['.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'],
    'J': ['..###', '...#.', '...#.', '...#.', '...#.', '#..#.', '.##..'],
    'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
    'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
    'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
    'N': ['#...#', '##..#', '#.#.#', '#.#.#', '#..##', '#...#', '#...#'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
    'S': ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
    ' ': ['.....'] * 7,
}
KANA = {       # 7x7 katakana, hand-set
    'ka': ['..#....', '#######', '..#...#', '..#...#', '.#....#', '.#....#', '#...##.'],
    'ni': ['.......', '.#####.', '.......', '.......', '.......', '#######', '.......'],
    'ta': ['..#....', '..#####', '.#....#', '#.##.#.', '....#..', '...#...', '.##....'],
    'nu': ['#######', '......#', '.#...#.', '..#.#..', '...#...', '..#.#..', '##...#.'],
    'ki': ['...#...', '.######', '...#...', '#######', '....#..', '....#..', '....#..'],
    'su': ['#######', '......#', '.....#.', '....#..', '...#.#.', '..#...#', '##....#'],
    'no': ['......#', '......#', '.....#.', '....#..', '...#...', '..#....', '##.....'],
    'ra': ['.#####.', '.......', '#######', '......#', '.....#.', '....#..', '.###...'],
    'o':  ['....#..', '#######', '....#..', '...##..', '..#.#..', '.#..#..', '#..##..'],
    'ke': ['.#.....', '.#.....', '.######', '#...#..', '....#..', '...#...', '.##....'],
    'ku': ['..#....', '..#####', '.#....#', '#....#.', '....#..', '...#...', '.##....'],
    'ri': ['#....#.', '#....#.', '#....#.', '#....#.', '.....#.', '....#..', '..##...'],
    'me': ['.....#.', '.#...#.', '..##.#.', '....#..', '...#.#.', '..#...#', '##.....'],
    'n':  ['#......', '.#....#', '......#', '.....#.', '....#..', '..##...', '##.....'],
    'bi': ['#...#.#', '#....#.', '#..##..', '###....', '#......', '#......', '.#####.'],
    'ko': ['#######', '......#', '......#', '......#', '......#', '......#', '#######'],
    'bar': ['.......', '.......', '.......', '#######', '.......', '.......', '.......'],
    'mi': ['.###...', '....##.', '.......', '.###...', '....##.', '###....', '...####'],
    'so': ['#.....#', '.#....#', '.#....#', '.....#.', '....#..', '...#...', '.##....'],
    'shi': ['.#.....', '..#...#', '#.....#', '.#...#.', '....#..', '...#...', '###....'],
    'vbar': ['...#...'] * 7,                      # the long-vowel bar in vertical text
}


def glyphs(d, rows_list, x, y, fill, scale=1, gap=1, vertical=False):
    for rows in rows_list:
        for gy, row in enumerate(rows):
            for gx, ch in enumerate(row):
                if ch == '#':
                    d.rectangle([x + gx * scale, y + gy * scale,
                                 x + gx * scale + scale - 1, y + gy * scale + scale - 1], fill=fill)
        if vertical:
            y += (len(rows) + gap) * scale
        else:
            x += (len(rows[0]) + gap) * scale


def text(d, s, x, y, fill, scale=1, vertical=False):
    glyphs(d, [FONT[c] for c in s], x, y, fill, scale, 1, vertical)


def kana(d, names, x, y, fill, scale=1, vertical=False):
    glyphs(d, [KANA['vbar' if (vertical and n == 'bar') else n] for n in names], x, y, fill, scale, 1, vertical)


def text_w(s, scale=1):
    return (len(s) * 6 - 1) * scale


def kana_w(n, scale=1):
    return (n * 8 - 1) * scale


# ---- surfaces -------------------------------------------------------------------
def brick(d, x0, y0, x1, y1, shade=False):
    """Running-bond brickwork: 3px courses, a dark bed joint, staggered perpends,
    the odd brick a tone lighter or darker."""
    base, lo = (BRICK_LO, BRICK_DK) if shade else (BRICK, BRICK_LO)
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        for x in range(x0, x1 + 1):
            if (y - y0) % 3 == 2:
                c = lo
            elif (x + course * 4) % 8 == 0:
                c = lo
            else:
                k = ((x + course * 4) // 8 * 7 + course * 13) % 11
                c = BRICK_HI if (k == 0 and not shade) else (lo if k == 5 else base)
            d.point((x, y), fill=c)


def glazing(d, x0, y0, x1, y1, cw=6, ch=7, lit=(), frame=GLASS_DK):
    """A curtain wall: panes on a grid, the sky sliding across them, a few
    panes with the lights on."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    for j, py in enumerate(range(y0 + 1, y1, ch)):
        for i, px in enumerate(range(x0 + 1, x1, cw)):
            ex, ey = min(px + cw - 2, x1 - 1), min(py + ch - 2, y1 - 1)
            if ex < px or ey < py:
                continue
            if (i, j) in lit:
                d.rectangle([px, py, ex, ey], fill=WARM)
                d.line([(px, ey), (ex, ey)], fill=AMBER)
                continue
            streak = ((px - x0) + (py - y0)) // 14 % 3 == 0
            d.rectangle([px, py, ex, ey], fill=rgb('6583bd') if streak else GLASS)
            d.line([(px, py), (ex, py)], fill=GLASS_HI)
            if streak:
                d.point((px, py + 1), fill=GLASS_HI)


def pane(d, x0, y0, x1, y1, frame=WHITE, lit=False):
    """A plain framed window."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=WARM if lit else GLASS)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=WHITE if lit else GLASS_HI)
    d.line([((x0 + x1) // 2, y0 + 1), ((x0 + x1) // 2, y1 - 1)], fill=frame)


def drift(d, x0, x1, y, h=4, seed=0):
    """Snow shovelled against the foot of a wall: a low mound standing on y."""
    n = x1 - x0
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, n)
        top = y - int(round(h * math.sin(math.pi * t) + ((x * 5 + seed) % 4 == 0)))
        d.line([(x, top), (x, y)], fill=SNOW)
        d.point((x, y), fill=SNOW_LO)
        if x > x0 + n * 0.7:
            d.line([(x, min(top + 1, y)), (x, y)], fill=SNOW_LO)


def lantern(d, x, y, w=8, h=11, body=RED, hi=RED_HI, lo=RED_DK):
    d.rectangle([x + 1, y, x + w - 2, y + 1], fill=INK)
    d.rectangle([x, y + 2, x + w - 1, y + h - 3], fill=body)
    d.line([(x, y + 2), (x, y + h - 3)], fill=hi)
    d.line([(x + w - 1, y + 2), (x + w - 1, y + h - 3)], fill=lo)
    for ry in range(y + 4, y + h - 3, 2):
        d.line([(x + 1, ry), (x + w - 2, ry)], fill=lo)
    d.rectangle([x + 2, y + 3, x + 3, y + h - 5], fill=hi)
    d.rectangle([x + 1, y + h - 2, x + w - 2, y + h - 1], fill=INK)


def star(d, cx, cy, r, fill, edge=None):
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((round(cx + rr * math.cos(a)), round(cy + rr * math.sin(a))))
    d.polygon(pts, fill=fill, outline=edge or fill)


def glass_door(d, x0, y0, x1, y1, frame=STONE_DK):
    """A pair of sliding glass doors."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    m = (x0 + x1) // 2
    d.rectangle([x0 + 1, y0 + 1, m - 1, y1], fill=GLASS)
    d.rectangle([m + 1, y0 + 1, x1 - 1, y1], fill=GLASS)
    d.line([(x0 + 1, y0 + 1), (m - 1, y0 + 1)], fill=GLASS_HI)
    d.line([(m + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=GLASS_HI)
    d.line([(x0 + 2, y0 + 3), (x0 + 2, y1 - 3)], fill=GLASS_HI)
    d.point((m - 2, (y0 + y1) // 2), fill=WHITE); d.point((m + 2, (y0 + y1) // 2), fill=WHITE)


# ==============================================================================
# Station front: the two office blocks (the station itself is further down)
# ==============================================================================
def office_brick():
    im, d = canvas(4, 7)                 # 128 x 224
    # ---- the brick body, a shaded east edge --------------------------------------
    brick(d, 6, 34, 121, 180)
    brick(d, 114, 34, 121, 180, shade=True)
    for y in range(56, 180, 22):                                  # stone string courses
        d.rectangle([6, y, 121, y + 1], fill=CREAM)
        d.line([(6, y + 2), (121, y + 2)], fill=BRICK_DK)
    for k in range(6):                                            # six floors of sash windows
        y = 39 + k * 22
        for i, x in enumerate((13, 30, 47, 98)):
            pane(d, x, y, x + 11, y + 13, lit=(k * 3 + i * 5) % 7 == 0)
            d.line([(x - 1, y + 14), (x + 12, y + 14)], fill=CREAM)          # the sill
            d.line([(x, y - 1), (x + 11, y - 1)], fill=BRICK_DK)             # the lintel's shadow
    # ---- the glazed stair tower up the front -------------------------------------
    d.rectangle([64, 30, 93, 180], fill=STONE)
    d.line([(64, 30), (64, 180)], fill=WHITE); d.line([(93, 30), (93, 180)], fill=STONE_LO)
    glazing(d, 67, 34, 90, 178, cw=8, ch=11, lit={(1, 3), (0, 8), (2, 10)})
    # ---- the copper cornice and what stands on the roof --------------------------
    d.rectangle([3, 28, 124, 34], fill=GREEN)
    d.line([(3, 28), (124, 28)], fill=GREEN_HI)
    d.rectangle([3, 33, 124, 34], fill=GREEN_LO)
    for x in range(8, 122, 6):
        d.point((x, 31), fill=GREEN_LO)
    d.rectangle([16, 12, 46, 27], fill=STONE_LO)                  # the lift house
    d.line([(16, 12), (16, 27)], fill=STONE); d.rectangle([40, 13, 46, 27], fill=STONE_DK)
    d.rectangle([22, 18, 27, 23], fill=GLASS_DK)
    d.rectangle([100, 6, 101, 27], fill=STONE_DK)                 # an aerial
    d.line([(96, 10), (105, 10)], fill=STONE_DK); d.line([(98, 14), (103, 14)], fill=STONE_DK)
    snow_cap(d, 16, 46, 9, 3, seed=2)
    snow_cap(d, 3, 124, 24, 4, seed=5)
    # ---- the ground floor: stone, arched windows, the door under a red awning ---
    d.rectangle([6, 181, 121, 214], fill=CREAM)
    d.line([(6, 181), (121, 181)], fill=WHITE)
    d.rectangle([114, 182, 121, 214], fill=CREAM_LO)
    for y in (192, 203):
        d.line([(6, y), (121, y)], fill=CREAM_LO)
    for x in (13, 36, 100):
        d.rectangle([x, 190, x + 13, 212], fill=CREAM_DK)
        d.pieslice([x, 184, x + 13, 197], 180, 360, fill=CREAM_DK)
        d.rectangle([x + 1, 191, x + 12, 211], fill=WARM if x == 36 else GLASS)
        d.pieslice([x + 1, 185, x + 12, 197], 180, 360, fill=WARM if x == 36 else GLASS)
        d.line([(x + 6, 186), (x + 6, 211)], fill=CREAM_DK)
        d.line([(x + 1, 199), (x + 12, 199)], fill=CREAM_DK)
    d.rectangle([66, 190, 91, 214], fill=WOOD_DK)                 # double doors (cell 2,6)
    d.rectangle([67, 191, 78, 214], fill=WOOD_LO); d.rectangle([80, 191, 90, 214], fill=WOOD_LO)
    d.rectangle([69, 194, 76, 205], fill=GLASS); d.rectangle([82, 194, 88, 205], fill=GLASS)
    d.line([(69, 194), (76, 194)], fill=GLASS_HI); d.line([(82, 194), (88, 194)], fill=GLASS_HI)
    d.point((77, 208), fill=GOLD); d.point((81, 208), fill=GOLD)
    for y in range(183, 190):                                     # the awning
        w = y - 183
        d.line([(64 - w, y), (93 + w, y)], fill=RED if y % 2 else RED_LO)
    d.line([(57, 190), (100, 190)], fill=RED_DK)
    snow_cap(d, 63, 94, 181, 2, seed=9)
    d.rectangle([4, 214, 123, 219], fill=STONE_LO)
    d.line([(4, 214), (123, 214)], fill=STONE)
    drift(d, 3, 24, 219, 5, seed=2); drift(d, 104, 124, 219, 4, seed=6)
    outline(im)
    return im


def office_glass():
    im, d = canvas(5, 6)                 # 160 x 192
    # ---- brick piers at each end, brick spandrels between the floors ------------
    brick(d, 6, 46, 153, 154)
    brick(d, 140, 46, 153, 154, shade=True)
    for k in range(5):
        y = 52 + k * 21
        glazing(d, 22, y, 137, y + 12, cw=10, ch=12,
                lit={((k * 5 + 3) % 11, 0), ((k * 3 + 7) % 11, 0)} if k % 2 else {((k * 7 + 1) % 11, 0)})
        d.line([(22, y + 13), (137, y + 13)], fill=CREAM)         # a stone sill under each band
    for x in (10, 144):                                           # slit windows in the piers
        for k in range(5):
            d.rectangle([x, 54 + k * 21, x + 5, 62 + k * 21], fill=GLASS_DK)
            d.line([(x + 1, 55 + k * 21), (x + 4, 55 + k * 21)], fill=GLASS)
    # ---- the stone parapet, stepped up in the middle, and the rooftop board -----
    d.rectangle([4, 40, 155, 46], fill=CREAM)
    d.line([(4, 40), (155, 40)], fill=WHITE); d.line([(4, 46), (155, 46)], fill=CREAM_DK)
    d.rectangle([148, 41, 155, 46], fill=CREAM_LO)
    for x in (48, 78, 110):                                       # the board's steel legs
        d.rectangle([x, 30, x + 1, 39], fill=STONE_DK)
        d.line([(x - 4, 39), (x + 5, 31)], fill=STONE_DK)
    d.rectangle([36, 8, 123, 31], fill=NAVY)
    d.rectangle([38, 10, 121, 29], fill=rgb('24377a'))
    d.line([(38, 10), (121, 10)], fill=rgb('3a5fb0'))
    text(d, 'KITA', 80 - text_w('KITA', 2) // 2 - 9, 13, WHITE, scale=2)
    d.ellipse([100, 11, 118, 29], fill=WHITE)                     # the pioneers' red star
    star(d, 109, 20, 7, RED, RED_LO)
    snow_cap(d, 36, 123, 5, 3, seed=4)
    snow_cap(d, 4, 35, 36, 4, seed=1); snow_cap(d, 124, 155, 36, 4, seed=8)
    # ---- the lobby floor: glass between brick piers, a steel canopy -------------
    d.rectangle([6, 155, 153, 186], fill=GLASS_DK)
    brick(d, 6, 158, 21, 186); brick(d, 138, 158, 153, 186, shade=True)
    d.rectangle([24, 162, 61, 186], fill=WARM); d.line([(24, 162), (61, 162)], fill=WHITE)
    d.rectangle([98, 162, 135, 186], fill=GLASS); d.line([(98, 162), (135, 162)], fill=GLASS_HI)
    for x in (36, 49, 110, 123):
        d.line([(x, 162), (x, 186)], fill=GLASS_DK)
    d.rectangle([28, 174, 34, 186], fill=GREEN); d.point((30, 173), fill=GREEN_HI)       # a lobby palm
    d.rectangle([42, 178, 58, 186], fill=CREAM_LO)                # the reception desk
    glass_door(d, 66, 160, 79, 186); glass_door(d, 80, 160, 93, 186)        # the doors (cell 2,5)
    d.rectangle([58, 153, 101, 157], fill=STONE)                  # the canopy
    d.line([(58, 157), (101, 157)], fill=STONE_DK)
    snow_cap(d, 58, 101, 150, 3, seed=3)
    d.rectangle([4, 186, 155, 191], fill=STONE_LO)
    d.line([(4, 186), (155, 186)], fill=STONE)
    drift(d, 3, 22, 191, 4, seed=3); drift(d, 132, 156, 191, 5, seed=5)
    outline(im)
    return im


# The house look for the arcade (#364): the pack's colours
T_STEEL = [rgb(c) for c in ('fafcfd', 'd1e2eb', 'bcc7cc', '94a2a8', '848295', '47485d', '2a2636')]   # light to dark
T_RED = [rgb(c) for c in ('e78d7b', 'd16b56', 'aa4d31', '8a3a22')]
T_NAVY = [rgb(c) for c in ('425faa', '314b8e', '172459')]
T_GLASS = [rgb(c) for c in ('444679', '2c2d51', '2a3151')]      # dark glass: at the crown, the body, by the eaves
T_GLARE, T_DEEP = rgb('4b6396'), rgb('191c2a')                   # the slanted glare; a shadow lying on glass
T_BRICK = [rgb(c) for c in ('d16b56', 'c66347', 'aa4d31', '904a37', '8a3a22')]   # lead edge, three bricks, joint


def glass(x, y, band=1):
    """Dark glass at (x, y): a glare line on every ninth diagonal."""
    return T_GLARE if (x + y) % 9 == 0 else T_GLASS[band]


def bulb(d, x, y):
    """A 2x2 bulb in the pack's dim gold (Glows lights the gate's at night)."""
    d.rectangle([x, y, x + 1, y + 1], fill=O_GOLD[1])
    d.point((x, y), fill=O_GOLD[0]); d.point((x + 1, y + 1), fill=O_GOLD[2])


def post(d, x, y0, y1, w, foot, bands=()):
    """A steel post lit from the left, red bands round it, a dark foot (x0, y0, x1, y1)."""
    for i in range(w):
        k = 0 if i == 0 else 1 if i == 1 else 4 if i == w - 1 else 3 if i >= w - 3 else 2
        d.line([(x + i, y0), (x + i, y1)], fill=T_STEEL[k])
        for b in bands:
            d.line([(x + i, b), (x + i, b + 1)], fill=T_RED[0 if i == 0 else 2 if i >= w - 3 else 1])
    fx0, fy0, fx1, fy1 = foot
    d.rectangle([fx0, fy0, fx1, fy1], fill=T_STEEL[5])
    d.rectangle([fx1 - 2, fy0, fx1, fy1], fill=T_STEEL[6]); d.line([(fx0, fy1), (fx1, fy1)], fill=T_STEEL[6])
    d.line([(fx0, fy0), (fx1, fy0)], fill=T_STEEL[4])


# ==============================================================================
# Tanukikoji
# ==============================================================================
def tanuki_face(d, cx, cy, r=13, snow=False):
    """A tanuki's face: brown, dark eye patches, a cream muzzle, round ears."""
    c, lo, dk = (SNOW, SNOW_LO, SNOW_DK) if snow else (WOOD, WOOD_LO, WOOD_DK)
    muzzle = WHITE if snow else CREAM
    for ex in (cx - r + 2, cx + r - 6):                           # ears
        d.ellipse([ex - 1, cy - r - 3, ex + 6, cy - r + 5], fill=lo)
        d.ellipse([ex + 1, cy - r - 1, ex + 4, cy - r + 3], fill=dk if not snow else SNOW_SH)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -70, 70, fill=lo)             # the shaded cheek
    d.ellipse([cx - r + 2, cy - 5, cx - 1, cy + 4], fill=dk)                    # eye patches
    d.ellipse([cx + 1, cy - 5, cx + r - 2, cy + 4], fill=dk)
    d.ellipse([cx - 6, cy + 1, cx + 6, cy + r - 2], fill=muzzle)
    d.rectangle([cx - 6, cy - 3, cx - 4, cy - 1], fill=WHITE)                   # eyes
    d.rectangle([cx + 4, cy - 3, cx + 6, cy - 1], fill=WHITE)
    d.point((cx - 5, cy - 2), fill=INK); d.point((cx + 5, cy - 2), fill=INK)
    d.rectangle([cx - 1, cy + 2, cx + 1, cy + 3], fill=INK if not snow else SNOW_DK)   # nose
    d.line([(cx - 3, cy + 7), (cx, cy + 5)], fill=dk); d.line([(cx, cy + 5), (cx + 3, cy + 7)], fill=dk)


def tanuki_gate():
    im, d = canvas(4, 4)                 # 128 x 128
    cx = 64
    curve = lambda x: int(round(24 + 22 * ((x - 63.5) / 61) ** 2))
    for x in (5, 113):                   # two steel posts, banded red
        post(d, x, 44, 122, 10, (x - 2, 118, x + 11, 125), bands=(58, 62, 100))
    for x in range(3, 125):              # red board following the curve, cream edged, lit from above
        top = curve(x)
        d.line([(x, top + 2), (x, top + 21)], fill=T_RED[2] if x >= 122 else T_RED[1])
        d.line([(x, top + 17), (x, top + 21)], fill=T_RED[2])
        if (x + top) % 2:
            d.point((x, top + 16), fill=T_RED[2])
        d.point((x, top + 2), fill=T_RED[0]); d.point((x, top + 21), fill=T_RED[3])
        d.point((x, top), fill=T_STEEL[0]); d.point((x, top + 1), fill=CREAM)
        d.point((x, top + 22), fill=CREAM); d.point((x, top + 23), fill=CREAM_LO)
        if 5 <= x <= 14 or 113 <= x <= 122:                       # its shadow on the posts
            d.line([(x, top + 24), (x, top + 25)], fill=T_STEEL[4])
    for x in range(3, 125, 7):           # bulbs under the arch
        bulb(d, x, curve(x) + 25)
    for word, x0 in (('TANUKI', 9), ('KOJI', 87)):   # lettering along the curve, a shadow under it
        for i, ch in enumerate(word):
            gx = x0 + i * 6
            y = curve(gx + 2) + 8
            text(d, ch, gx + 1, y + 1, T_RED[3]); text(d, ch, gx, y, T_STEEL[0])
    # ---- the tanuki medallion on the crown, snow on it and along the arch --------
    d.ellipse([cx - 20, 1, cx + 19, 40], fill=INK)                # inked off the board
    d.ellipse([cx - 19, 2, cx + 18, 39], fill=GOLD)
    d.ellipse([cx - 18, 3, cx + 17, 38], fill=CREAM)
    d.ellipse([cx - 17, 4, cx + 16, 37], outline=RED)
    px = im.load()
    for y in range(1, 41):               # the rim and the disc lit from the upper left
        for x in range(cx - 20, cx + 20):
            c, dx, dy = px[x, y], x - cx, y - 20
            if c == GOLD and abs(dx + dy) > 8:
                px[x, y] = O_GOLD[0] if dx + dy < 0 else O_GOLD[2]
            elif c == RED and dx + dy > 8:
                px[x, y] = T_RED[2]
            elif c == CREAM and dx + dy > 14 and dx * dx + dy * dy > 169:
                px[x, y] = CREAM_LO
    tanuki_face(d, cx, 22, 12)
    for x in range(3, 125):              # snow along the arch
        if abs(x - 63.5) < 21:
            continue
        top = curve(x)
        h = 2 + ((x * 7) % 5 in (0, 1))
        d.line([(x, top - h), (x, top - 1)], fill=SNOW)
        d.point((x, top), fill=SNOW_LO)
    for x in range(cx - 13, cx + 13):    # snow on the medallion
        tt = (x - cx) / 19
        top = int(round(20.5 - 18.5 * math.sqrt(max(0, 1 - tt * tt)))) - 1
        h = 2 + (x % 4 == 0)
        d.line([(x, top), (x, top + h)], fill=SNOW)
        d.point((x, top + h + 1), fill=SNOW_LO)
    form(im, O_SNOW, O_SNOW_OLD)
    outline(im)
    return im


def arcade_roof(d, posts=True, w=96):
    """One module's length of the arcade: the glass vault seen from the street
    side, dark glass lit at the crown, white steel ribs, snow lying on the crown,
    the eaves beam, a post at each end (so neighbours meet post to post)."""
    ribs = list(range(0, w, 12)) + [w - 1]
    for y in range(6, 34):
        band = 0 if y < 15 else 1 if y < 26 else 2
        for x in range(w):                                        # one dithered row where a band ends
            d.point((x, y), fill=glass(x, y, band - 1 if y in (15, 26) and (x + y) % 2 else band))
    for x in ribs:                                                # ribs, their shadow on the glass to the right
        d.line([(x, 6), (x, 25)], fill=T_STEEL[0]); d.line([(x, 26), (x, 33)], fill=T_STEEL[2])
        if x < w - 1:
            d.line([(x + 1, 8), (x + 1, 33)], fill=T_DEEP)
    for x in range(w):
        if x not in ribs:                                         # a purlin and its shadow
            d.point((x, 20), fill=T_STEEL[2])
            d.point((x, 21), fill=T_DEEP if x - 1 in ribs else T_GLASS[2])
        # snow on the crown, sliding off in places, shaded underneath, its shadow on the glass
        h = 5 + ((x * 5) % 7 in (0, 3)) + (4 if (x // 12) % 3 == 1 and x % 12 not in (0, 11) else 0)
        d.line([(x, 3), (x, 2 + h)], fill=O_SNOW[1]); d.point((x, 3), fill=O_SNOW[0])
        d.point((x, 3 + h), fill=O_SNOW[2]); d.point((x, 4 + h), fill=O_SNOW[3])
        d.point((x, 5 + h), fill=T_STEEL[3] if x in ribs else T_DEEP)
    d.line([(0, 34), (w - 1, 34)], fill=T_STEEL[0])               # the eaves beam, a red stripe
    d.rectangle([0, 35, w - 1, 36], fill=T_STEEL[2])
    d.line([(0, 37), (w - 1, 37)], fill=T_RED[1]); d.line([(0, 38), (w - 1, 38)], fill=T_RED[2])
    d.line([(0, 39), (w - 1, 39)], fill=T_STEEL[5])
    d.rectangle([0, 40, w - 1, 41], fill=T_STEEL[6])              # the shadow under the roof, dithered out
    d.rectangle([0, 42, w - 1, 43], fill=T_STEEL[5])
    for x in range(0, w, 2):
        d.point((x, 42), fill=T_STEEL[6])
    if not posts:
        return
    for x in (0, 92):                                             # the posts
        d.rectangle([x, 40, x + 3, 123], fill=STONE)
        d.line([(x + 3, 40), (x + 3, 123)], fill=STONE_LO)
    d.rectangle([0, 124, 95, 127], fill=STONE_LO)                 # the shop's step
    d.line([(0, 124), (95, 124)], fill=STONE)


# The shop modules and the south row (#365) in the arcade's tones above (T_STEEL, T_RED, T_NAVY, T_GLASS,
# T_GLARE, T_DEEP), and these of their own: the pack's colours, light to dark
T_WOOD = [rgb(c) for c in ('be9e8c', 'bb8971', '86624f', '594b45')]
T_CREAM = [rgb(c) for c in ('fafcfd', 'e4cecc', 'be9e8c', 'a68777', '8e7366')]
T_SHELF = rgb('8689a6')                                 # a shelf seen through dark glass
T_PINK, T_GREEN, T_CYAN = rgb('ff9b92'), rgb('6c8e7f'), rgb('76cae3')
T_GOODS = [T_STEEL[0], T_NAVY[0], T_RED[1], T_GREEN, T_PINK, rgb('c6a663')]
T_BEAR = ('..o...oooo..',                               # a carved bear, side on (o lit, # in shade)
          '.oooo.ooooo.',
          'o###########',
          '############',
          '.###########',
          '...########.',
          '...##...##..',
          '...##...##..')
T_KUMA = ('......oo......oooooo..',                     # the wooden bear by the door, a salmon in its jaws
          '.....o##o..oooo####oo.',
          '....oo##oooo########o.',
          '...o#################o',
          '..o#k################x',
          '.o###################x',
          'ss####.##############x',
          'tsst.x###############x',
          '.ttt..x#############xx',
          '.......###xxxxxx####x.',
          '.......###xxxxxx####x.',
          '.......###xxxxxx###xx.',
          '......####xxxxxx###xx.')


def t_mat(ramp, i):
    """house_look's (base, hi, lo, line) from a light-to-dark ramp."""
    t = lambda k: ramp[max(0, min(len(ramp) - 1, k))]
    return t(i), t(i - 1), t(i + 1), t(i + 2)


def t_box(d, x0, y0, x1, y1, base, hi, lo):
    """A small lit box: its top row `hi`, its right column and bottom row `lo`."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    d.line([(x0, y0), (x1, y0)], fill=hi)
    d.line([(x1, y0 + 1), (x1, y1)], fill=lo); d.line([(x0, y1), (x1, y1)], fill=lo)


def t_snow(d, x0, x1, y, depth=3, seed=0):
    """snow_cap's lumps in the pack's blues: lit on top, the lower edge in shadow."""
    for x in range(x0, x1 + 1):
        h = depth + ((x * 7 + seed * 13) % 5 in (0, 1)) - ((x * 3 + seed) % 7 == 0)
        d.line([(x, y), (x, y + h - 1)], fill=O_SNOW[1]); d.point((x, y), fill=O_SNOW[0])
        d.point((x, y + h), fill=O_SNOW[3])


def t_window(d, x0, y0, x1, y1, lit, frame, shelves=(), goods=T_GOODS, w=4, pitch=6, h=6):
    """A window: a frame lit on its top and left, dark glass with a slanted glare, and shelves of goods
    seen through it (`w` wide, one every `pitch`, `h` tall; every other one a pixel shorter if h < 6)."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.line([(x0, y0), (x1, y0)], fill=lit); d.line([(x0, y0), (x0, y1)], fill=lit)
    dark_pane(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    for sy in shelves:
        d.line([(x0 + 1, sy), (x1 - 1, sy)], fill=T_SHELF)
        for k, bx in enumerate(range(x0 + 3, x1 - w, pitch)):
            d.rectangle([bx, sy - h + (k % 2 if h < 6 else 0), bx + w - 1, sy - 1], fill=goods[(k * 5 + sy) % len(goods)])


def shop_frame(d):
    """A shop module's two posts and its step, over arcade_roof's: steel lit from the left, the eaves'
    shadow on the posts' heads, the step's lip lit and its riser in shade."""
    for x in (0, 92):
        for i, k in enumerate((0, 2, 2, 4)):
            d.line([(x + i, 40), (x + i, 123)], fill=T_STEEL[k])
            d.line([(x + i, 40), (x + i, 43)], fill=T_STEEL[5]); d.line([(x + i, 44), (x + i, 45)], fill=T_STEEL[4])
    d.line([(0, 124), (95, 124)], fill=T_STEEL[1])
    d.rectangle([0, 125, 95, 126], fill=T_STEEL[3])
    d.line([(0, 127), (95, 127)], fill=T_STEEL[5])

def shop_souvenir():
    im, d = canvas(3, 4)                 # 96 x 128
    arcade_roof(d)
    shop_frame(d)
    hl.shade(im, (4, 44, 91, 60), t_mat(T_WOOD, 1))               # a timber sign board
    for x in range(10, 90, 14):
        d.line([(x, 45), (x, 58)], fill=T_WOOD[2])
    d.rectangle([4, 59, 91, 60], fill=T_WOOD[3])
    d.rectangle([22, 47, 73, 57], fill=T_WOOD[3])                 # its cream plate
    d.rectangle([23, 48, 72, 56], fill=T_CREAM[1]); d.line([(23, 48), (72, 48)], fill=T_CREAM[0])
    text(d, 'OMIYAGE', 48 - text_w('OMIYAGE') // 2, 49, T_RED[3])
    bear = hl.pixmap(T_BEAR, {'o': T_WOOD[2], '#': T_WOOD[3]})    # a carved bear either side, facing the plate
    hl.stamp(im, bear, 77, 49); hl.stamp(im, bear.transpose(Image.FLIP_LEFT_RIGHT), 7, 49)
    hl.shade(im, (4, 61, 91, 123), t_mat(T_CREAM, 1))             # the plastered front, the board's shadow on it
    d.line([(4, 61), (91, 61)], fill=T_WOOD[2]); d.line([(4, 62), (91, 62)], fill=T_CREAM[2])
    for x0, x1 in ((7, 34), (61, 88)):                            # two windows of gift boxes, a ribbon round each
        t_window(d, x0, 68, x1, 108, T_WOOD[2], T_WOOD[3], shelves=(81, 94, 107))
        for sy in (81, 94, 107):
            for bx in range(x0 + 3, x1 - 4, 6):
                d.line([(bx, sy - 4), (bx + 3, sy - 4)], fill=T_STEEL[3])
        hl.shade(im, (x0, 109, x1, 123), t_mat(T_WOOD, 1))        # the timber dado under them
        for x in range(x0, x1, 5):
            d.line([(x, 110), (x, 123)], fill=T_WOOD[2])
        d.line([(x0, 123), (x1, 123)], fill=T_WOOD[3])
    d.rectangle([37, 65, 58, 123], fill=T_WOOD[3])                # the open doorway (cell 1,3): dark inside,
    d.rectangle([38, 66, 57, 123], fill=T_DEEP)                   # a counter with two boxes on it
    t_box(d, 41, 100, 54, 112, T_WOOD[2], T_WOOD[1], T_WOOD[3])
    d.rectangle([43, 95, 46, 99], fill=T_RED[1]); d.rectangle([49, 96, 52, 99], fill=T_STEEL[0])
    for x in range(38, 58, 5):                                    # a navy noren
        d.rectangle([x, 66, x + 3, 80], fill=T_NAVY[1])
        d.line([(x, 66), (x, 80)], fill=T_NAVY[0])
        d.point((x + 1, 73), fill=T_STEEL[0]); d.point((x + 2, 73), fill=T_STEEL[0])
    layer, p = canvas(3, 4)              # what stands on the step, each edged in ink as the pack's objects are
    t_box(p, 10, 112, 22, 123, T_STEEL[0], T_STEEL[0], T_STEEL[2])      # boxes stacked by the window
    p.rectangle([10, 112, 21, 114], fill=T_NAVY[0])
    t_box(p, 14, 105, 24, 111, T_PINK, T_STEEL[0], T_RED[1])
    t_box(p, 66, 112, 84, 123, T_WOOD[3], T_WOOD[2], T_DEEP)            # the wooden bear by the door, on its block
    hl.stamp(layer, hl.pixmap(T_KUMA, {'o': T_WOOD[1], '#': T_WOOD[2], 'x': T_WOOD[3], 'k': INK,
                                       's': T_STEEL[1], 't': T_STEEL[3]}), 62, 99)
    outline(layer)
    im.alpha_composite(layer)
    outline(im)
    return im

def crab(d, cx, cy, s=1.0, legs=True, shell=True):
    """A crab. Its `legs` are thin lines in the reds' dark tone, to lie on a board or on ice; its `shell`
    (the body, the raised claws, the eye stalks) is flat RED / RED_DK / RED_HI, for form() to light."""
    w, h = int(13 * s), int(8 * s)
    for k in range(4 if legs else 0):
        dy = int((k - 1.5) * 3 * s)
        d.line([(cx - w + 2, cy + dy), (cx - w - int(8 * s), cy + dy + int(4 * s) + k)], fill=T_RED[2], width=max(1, int(s)))
        d.line([(cx + w - 2, cy + dy), (cx + w + int(8 * s), cy + dy + int(4 * s) + k)], fill=T_RED[2], width=max(1, int(s)))
    if not shell:
        return
    for sx in (-1, 1):                                            # claws, raised
        d.line([(cx + sx * (w - 3), cy - h + 2), (cx + sx * (w + int(5 * s)), cy - h - int(5 * s))], fill=RED, width=max(2, int(2 * s)))
        ex, ey = cx + sx * (w + int(5 * s)), cy - h - int(6 * s)
        d.ellipse([ex - int(4 * s), ey - int(4 * s), ex + int(4 * s), ey + int(3 * s)], fill=RED)
        d.line([(ex, ey - int(2 * s)), (ex + sx * int(3 * s), ey - int(4 * s))], fill=RED_DK)
    d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=RED)
    d.arc([cx - w + 2, cy - h + 1, cx + w - 2, cy + h - 3], 190, 350, fill=RED_HI)
    d.arc([cx - w, cy - h, cx + w, cy + h], 10, 170, fill=RED_DK)
    for sx in (-3, 3):
        d.line([(cx + sx, cy - h), (cx + sx, cy - h - 2)], fill=RED_DK)
        d.point((cx + sx, cy - h - 3), fill=INK)


def shop_crab():
    im, d = canvas(3, 4)
    arcade_roof(d)
    shop_frame(d)
    hl.shade(im, (4, 44, 91, 60), t_mat(T_STEEL, 0))              # white board, red kana
    d.line([(4, 44), (91, 44)], fill=T_RED[0]); d.line([(4, 45), (91, 45)], fill=T_RED[1])
    d.line([(4, 59), (91, 59)], fill=T_RED[1]); d.line([(4, 60), (91, 60)], fill=T_RED[2])
    kana(d, ('ka', 'ni'), 5, 48, T_RED[3])                        # clear of the big crab's legs
    kana(d, ('ka', 'ni'), 76, 48, T_RED[3])
    d.rectangle([4, 61, 91, 123], fill=T_NAVY[1])                 # a blue tiled front, each tile lit on top
    for y in range(64, 124, 6):
        d.line([(4, y), (91, y)], fill=T_NAVY[2]); d.line([(4, y + 1), (91, y + 1)], fill=T_NAVY[0])
    for x in range(8, 92, 8):
        d.line([(x, 61), (x, 123)], fill=T_NAVY[2])
    d.line([(4, 61), (91, 61)], fill=T_NAVY[2])                   # the board's shadow
    d.rectangle([36, 64, 59, 123], fill=T_WOOD[3])                # the entrance (cell 1,3): a pair of
    for x0 in (38, 49):                                           # timber sliding doors, paper panes,
        d.rectangle([x0, 66, x0 + 9, 123], fill=T_WOOD[1])        # under a short noren
        d.line([(x0, 66), (x0, 123)], fill=T_WOOD[0]); d.line([(x0 + 9, 66), (x0 + 9, 123)], fill=T_WOOD[2])
        d.rectangle([x0 + 2, 82, x0 + 7, 108], fill=T_CREAM[1])
        d.line([(x0 + 2, 82), (x0 + 7, 82)], fill=T_CREAM[2])     # the rail's shadow on the paper
        for y in (90, 99):
            d.line([(x0 + 2, y), (x0 + 7, y)], fill=T_WOOD[2])
        d.line([(x0 + 4, 82), (x0 + 4, 108)], fill=T_WOOD[2])
        t_box(d, x0 + 1, 112, x0 + 8, 121, T_WOOD[2], T_WOOD[3], T_WOOD[1])   # a sunk panel
    d.line([(48, 66), (48, 123)], fill=T_WOOD[3])
    d.point((46, 104), fill=INK); d.point((50, 104), fill=INK)    # the finger pulls
    for x in range(37, 59, 6):                                    # the noren: white, a red crab mark
        d.rectangle([x, 66, x + 4, 79], fill=T_STEEL[0])
        d.line([(x + 4, 66), (x + 4, 79)], fill=T_STEEL[1]); d.line([(x, 79), (x + 4, 79)], fill=T_STEEL[2])
        d.rectangle([x + 1, 71, x + 3, 73], fill=T_RED[1]); d.point((x + 1, 70), fill=T_RED[1]); d.point((x + 3, 70), fill=T_RED[1])
    d.rectangle([36, 64, 59, 65], fill=T_WOOD[3])
    for x0, x1 in ((6, 35), (60, 89)):                            # a dark window over each sloping tray of ice
        t_window(d, x0, 70, x1, 92, T_WOOD[2], T_WOOD[3])
        d.line([(x0 + 1, 78), (x1 - 1, 78)], fill=T_STEEL[3])     # price cards hung on a line
        for k, px in enumerate(range(x0 + 3, x1 - 6, 9)):
            t_box(d, px, 79, px + 5, 85, *((O_GOLD[1], T_CREAM[1], T_WOOD[2]) if k % 2 else (T_STEEL[0], T_STEEL[0], T_STEEL[2])))
            d.line([(px + 1, 82), (px + 4, 82)], fill=T_RED[1])
        for y in range(93, 113):
            w = (y - 93) // 7
            d.line([(x0 - w, y), (x1 + w, y)], fill=T_STEEL[1] if y % 3 else T_STEEL[0])
        d.line([(x0 - 2, 112), (x1 + 2, 112)], fill=T_STEEL[2])
        hl.shade(im, (x0 - 2, 113, x1 + 2, 123), t_mat(T_STEEL, 3))   # the tray's steel front
        d.line([(x0 - 2, 113), (x1 + 2, 113)], fill=T_STEEL[1])
    layer, p = canvas(3, 4)              # the crabs and the fish on a layer of their own: lit shells, edged in ink
    for x0 in (6, 60):                                            # two crabs and a fish on each tray
        for cx, cy in ((x0 + 9, 100), (x0 + 22, 105)):
            crab(d, cx, cy, 0.45, shell=False); crab(p, cx, cy, 0.45, legs=False)
        p.rectangle([x0 + 16, 95, x0 + 23, 97], fill=T_STEEL[3]); p.line([(x0 + 16, 95), (x0 + 23, 95)], fill=T_STEEL[2])
        p.rectangle([x0 + 24, 94, x0 + 25, 98], fill=T_STEEL[3]); p.point((x0 + 17, 96), fill=INK)
    crab(d, 48, 44, 1.25, shell=False); crab(p, 48, 44, 1.25, legs=False)   # the big crab over the door
    form(layer, T_RED, {RED_HI: 0, RED: 1, RED_DK: 2})
    outline(layer)
    im.alpha_composite(layer)
    outline(im)
    return im

def shop_drug():
    im, d = canvas(3, 4)
    arcade_roof(d)
    shop_frame(d)
    hl.shade(im, (4, 44, 91, 56), t_mat(O_GOLD, 1))               # a gold board, a red band under it
    d.rectangle([4, 57, 91, 59], fill=T_RED[1]); d.line([(4, 60), (91, 60)], fill=T_RED[2])
    kana(d, ('ku', 'su', 'ri'), 48 - kana_w(3) // 2, 47, T_RED[3])
    for x in (12, 78):                                            # a green cross each side
        d.rectangle([x, 49, x + 6, 51], fill=rgb('506b6b')); d.rectangle([x + 2, 47, x + 4, 53], fill=rgb('506b6b'))
        d.line([(x + 2, 47), (x + 4, 47)], fill=T_GREEN); d.line([(x, 49), (x + 1, 49)], fill=T_GREEN)
        d.line([(x + 5, 49), (x + 6, 49)], fill=T_GREEN)
    hl.shade(im, (4, 61, 91, 123), t_mat(T_STEEL, 0))             # a white front, a red stripe along its head
    d.line([(4, 61), (91, 61)], fill=T_RED[3]); d.rectangle([4, 62, 91, 63], fill=T_RED[1])
    d.line([(4, 64), (91, 64)], fill=T_RED[2])
    goods = [T_PINK, T_CYAN, O_GOLD[1], T_GREEN, T_NAVY[0], T_RED[1]]
    for x0, x1 in ((7, 35), (60, 88)):                            # shelves of bottles and boxes, sale posters on the glass
        t_window(d, x0, 67, x1, 110, T_NAVY[0], T_NAVY[2], shelves=(80, 91, 102), goods=goods, w=3, pitch=4, h=5)
        t_box(d, x0 + 2, 70, x0 + 13, 77, T_PINK, T_STEEL[0], T_RED[1])
        d.line([(x0 + 4, 73), (x0 + 10, 73)], fill=T_STEEL[0])
        t_box(d, x1 - 12, 100, x1 - 2, 108, O_GOLD[1], O_GOLD[0], O_GOLD[2])
        d.line([(x1 - 10, 103), (x1 - 4, 103)], fill=T_RED[1]); d.line([(x1 - 10, 105), (x1 - 6, 105)], fill=T_RED[1])
    d.rectangle([37, 67, 58, 123], fill=T_NAVY[2])                # automatic doors (cell 1,3) under a red transom
    d.rectangle([38, 68, 57, 71], fill=T_RED[1]); d.line([(38, 71), (57, 71)], fill=T_RED[2])
    for x0, x1 in ((38, 46), (49, 57)):
        d.rectangle([x0, 72, x1, 123], fill=T_STEEL[3])
        d.rectangle([x0 + 1, 73, x1 - 1, 120], fill=T_NAVY[0])
        d.rectangle([x0 + 1, 73, x1 - 1, 74], fill=T_GLASS[1])
        for t in range(30):                                       # a streak of daylight up each leaf
            x, y = x0 + 2 + t // 3, 118 - t
            if x <= x1 - 2:
                d.point((x, y), fill=T_GLARE)
        d.rectangle([x0 + 1, 121, x1 - 1, 123], fill=T_STEEL[5])
    d.rectangle([47, 72, 48, 123], fill=INK)
    d.rectangle([45, 94, 46, 99], fill=T_STEEL[1]); d.rectangle([49, 94, 50, 99], fill=T_STEEL[1])   # the pulls
    layer, p = canvas(3, 4)              # wire baskets of tissue boxes outside, edged in ink
    for x0 in (8, 66):
        p.rectangle([x0, 112, x0 + 20, 123], fill=T_STEEL[2])
        for x in range(x0, x0 + 21, 4):
            p.line([(x, 113), (x, 123)], fill=T_STEEL[4])
        p.line([(x0, 112), (x0 + 20, 112)], fill=T_STEEL[0]); p.line([(x0, 117), (x0 + 20, 117)], fill=T_STEEL[4])
        p.line([(x0, 123), (x0 + 20, 123)], fill=T_STEEL[5])
        for k, c in enumerate((T_CYAN, T_PINK, T_GREEN, O_GOLD[1])):
            p.rectangle([x0 + 1 + k * 5, 107, x0 + 4 + k * 5, 111], fill=c)
            p.line([(x0 + 1 + k * 5, 107), (x0 + 4 + k * 5, 107)], fill=T_STEEL[0])
    outline(layer)
    im.alpha_composite(layer)
    outline(im)
    return im


# ==============================================================================
# Susukino
# ==============================================================================
import house_look as hl                                   # noqa: E402
from generate_sendai_art import (repaint, P_INK, roof_tile, ROOF_LIT,   # noqa: E402  (draws nothing on import)
                                 pane as dark_pane)

# The house look for Susukino's night pieces: the pack's colours, drawn directly
K_INK = P_INK                                             # 080d16
K_NIGHT = rgb('191c2a')                                   # a board's unlit ground, in scanlines with K_INK
K_PINK, K_PINK_HI, K_PINK_LO, K_PINK_DK = rgb('d78bc1'), rgb('ffe2e0'), rgb('bb6479'), rgb('83374f')
K_CYAN, K_CYAN_HI, K_CYAN_LO, K_CYAN_DK = rgb('76cae3'), rgb('bbe9ff'), rgb('425faa'), rgb('314b8e')
K_GOLD, K_GOLD_HI, K_GOLD_LO, K_GOLD_DK = rgb('c6a663'), rgb('f3d890'), rgb('a7843b'), rgb('7f513b')
K_LEAF, K_LEAF_HI, K_LEAF_LO, K_LEAF_DK = rgb('6c8e7f'), rgb('93c297'), rgb('506b6b'), rgb('2e4040')
K_ORANGE, K_SKIN_LO, K_ORANGE_SH = rgb('ce6a42'), rgb('f6a583'), rgb('aa4d31')   # NIKKA, the king's face in shade
K_WALL, K_WALL_HI, K_WALL_LO, K_WALL_DK = rgb('47485d'), rgb('575f79'), rgb('2a2636'), rgb('191c2a')
K_CLAD, K_CLAD_HI, K_CLAD_LO, K_CLAD_DK = rgb('5c527d'), rgb('8f72b6'), rgb('444679'), rgb('3c396d')
K_SLATE, K_SLATE_HI, K_SLATE_JOINT, K_SLATE_LO = rgb('5b6c79'), rgb('698592'), rgb('444f5e'), rgb('434857')
K_STEEL, K_STEEL_HI, K_STEEL_LO, K_STEEL_DK = rgb('a4b0b5'), rgb('dae2e4'), rgb('575f79'), rgb('47485d')
K_WOOD, K_WOOD_HI, K_WOOD_LO, K_WOOD_DK = rgb('bb8971'), rgb('be9e8c'), rgb('86624f'), rgb('594b45')
K_CREAM, K_CREAM_LO, K_PAPER = rgb('e4cecc'), rgb('be9e8c'), rgb('fafcfd')
K_DARK = K_NIGHT                                          # a street floor or a counter's inside, unlit
K_BROWN, K_TEXT = rgb('5a3827'), rgb('8a3a22')            # a back wall; lettering on gold or cream
K_RIDGE, K_ROCK, K_ROCK_HI, K_ROCK_LO = rgb('53596d'), rgb('848295'), rgb('bcc7cc'), rgb('47485d')
K_GLASS_HI = K_ROCK                                       # a shelf seen through glass
K_SNOW_LIT, K_SNOW_SH = rgb('d1e2eb'), rgb('b7c3e3')      # white things in daylight / in shade

STAR = hl.pixmap(['...#...',
                  '..###..',
                  '#######',
                  '.#####.',
                  '..###..',
                  '.##.##.',
                  '.#...#.'], {'#': K_PAPER})
MIC = hl.pixmap(['.ommmo......',
                 'ohhOOOm.....',
                 'ohOmOmm.....',
                 'mOmOmOm.....',
                 'mOOmOmm.....',
                 '.mmOmm......',
                 '..mmm.......',
                 '....cc......',
                 '.....cc.....',
                 '......cc....',
                 '.......cc...',
                 '........cc..',
                 '.........cc.'], {'O': K_ROCK, 'h': K_ROCK_HI, 'm': K_STEEL_LO, 'o': K_STEEL_LO, 'c': K_CYAN})


def rect(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=c)


def flat_roof(d, x0, y0, x1, y1):
    """A flat roof seen from above: a steel coping lit along the top and left, slate inside it with joints."""
    rect(d, x0, y0, x1, y1, K_STEEL)
    rect(d, x0, y0, x1, y0, K_STEEL_HI); rect(d, x0, y0, x0, y1, K_STEEL_HI)
    rect(d, x1, y0, x1, y1, K_STEEL_LO); rect(d, x0, y1 - 1, x1, y1, K_STEEL_LO)
    rect(d, x0 + 2, y0 + 2, x1 - 2, y1 - 3, NAVY)
    sx0, sy0, sx1, sy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 4
    rect(d, sx0, sy0, sx1, sy1, K_SLATE)
    rect(d, sx0, sy0, sx1, sy0, K_SLATE_LO); rect(d, sx1 - 1, sy0, sx1, sy1, K_SLATE_LO)
    for x in range(sx0 + 8, sx1 - 1, 9):
        rect(d, x, sy0 + 1, x, sy1, K_SLATE_JOINT)
        rect(d, x + 1, sy0 + 1, min(x + 7, sx1 - 2), sy0 + 1, K_SLATE_HI)


def roof_box(d, x0, y0, x1, y1):
    """A plant box on a flat roof: louvred steel, its shade on the slate under it."""
    rect(d, x0, y0, x1, y1, NAVY)
    rect(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, K_STEEL)
    rect(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, K_STEEL_HI)
    rect(d, x1 - 1, y0 + 1, x1 - 1, y1 - 1, K_STEEL_LO)
    for y in range(y0 + 3, y1 - 2, 2):
        rect(d, x0 + 3, y, x1 - 3, y, K_STEEL_DK)
    rect(d, x0 + 2, y1 + 1, x1 + 1, y1 + 1, K_SLATE_LO)


def board(im, d, x0, y0, x1, y1, a=K_NIGHT, b=K_INK, tube=None):
    """A sign board as the ad pool's: ink, a steel housing, a face in scanlines, the lip's shadow under
    its top, a neon tube round the face."""
    rect(d, x0, y0, x1, y1, K_INK)
    rect(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, K_STEEL_HI)
    rect(d, x0 + 1, y0 + 2, x0 + 1, y1 - 1, K_STEEL)
    rect(d, x1 - 1, y0 + 2, x1 - 1, y1 - 1, K_STEEL_LO)
    rect(d, x0 + 1, y1 - 1, x1 - 1, y1 - 1, K_STEEL_DK)
    hl.scanlines(im, (x0 + 2, y0 + 2, x1 - 2, y1 - 2), a, b)
    rect(d, x0 + 2, y0 + 2, x1 - 2, y0 + 2, b)
    if tube:
        d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=tube)


def gold_face(im, d, x0, y0, x1, y1):
    """A painted board's face: gold, the lip's shadow along the top, a darker foot."""
    rect(d, x0, y0, x1, y1, K_GOLD_HI)
    rect(d, x0, y0, x1, y0, K_GOLD); rect(d, x0, y1 - 1, x1, y1, K_GOLD)


def spaced(im, x, y, s, colour, shadow, pitch):
    """A name board's lettering: one PixelMplus12 glyph a cell on a wide pitch, stamped twice for a 2px
    stroke, the shadow under it."""
    for i, ch in enumerate(s):
        w, _ = hl.text_size(ch)
        gx, gy = x + i * pitch + (12 - w) // 2, y + (5 if ch == 'ー' else 0)
        if shadow:
            hl.text(im, gx + 2, gy + 1, ch, shadow)
        hl.text(im, gx + 1, gy, ch, colour)
        hl.text(im, gx, gy, ch, colour)


def bowl(d, x, y, band=RED, w=11):
    """A ramen bowl side on, w x 8: white, a coloured band, the broth just showing."""
    rect(d, x, y, x + w - 1, y + 2, K_PAPER)
    rect(d, x + 1, y + 3, x + w - 2, y + 4, K_PAPER)
    rect(d, x + 2, y + 5, x + w - 3, y + 6, K_CREAM)
    rect(d, x + 3, y + 7, x + w - 4, y + 7, K_CREAM_LO)
    rect(d, x, y + 2, x + w - 1, y + 2, band)
    rect(d, x + 1, y, x + w - 2, y, K_GOLD_HI)


def kawara(d, rows, tones):
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            d.point((x, y), fill=roof_tile(x, y, tones))


# The Nikka king, half-length on the panel's glass (#485): a red soft hat with a blue band and a white
# plume, the beard, the ruff, a small glass raised to his nose, ears of barley up past his shoulder
NIKKA_KING = hl.pixmap(['...........................................................',
                        '.........................k.................................',
                        '...............kkkkkkkkkkRkkkkkkkkkk.......................',
                        '......k.....kkkRRRRrRRRRRRRRRRRRRRRRkkk....................',
                        '....kkwk.kkkRrrrrrrrrrrrrrRRRRRRRRRRRRRkkk.................',
                        '...kWkwkkRRrrrrrrrrrrrrrrrrrRRRRRRRRRRRRqRkk...............',
                        '...kWkkwRrrrrrrrrrrrrrrrrrrrrrRRRRRRRRRqRqRqk..............',
                        '..kWkWRwRrrrrrrrrrrrrrrrrrrrrrRRRRRRRRRRqRqRqk.............',
                        '..kWkWRRwrrrrrrrrrrrrrrrrrrrrrrRRRRRRRRqRqRqRqk............',
                        '.kWkWRWRwrrrrrrrrrrrrrrrrrrrrrRRRRRRRRRRqRqRqRqk...........',
                        '.kWkWRWRRwrrrrrrrrrrrrrrrrrrrrRRRRRRRRRqRqRqRqRk...........',
                        '..kWRWRWRwRrrrrrrrrrrrrrrrrrRRRRRRRRRRRRqRqRqRqRk..........',
                        '...kWWRWRRwRRrrrrrrrrrrrrrRRRRRRRRRRRRRqRqRqRqRk...........',
                        '...kWRWRWRwRRRRRRRRrRRRRRRRRRRRRRRRRRRRRqRqRqRqk...........',
                        '...kWRWRWRRwRRRRRRRRRRRRRRRRRRRRRRRRRRRqRqRqRqk............',
                        '....kWqWqWqwqRqRqRqRqRqRqRqRqRqRqRqRqRqRqRqRqkk...k........',
                        '....knnWnWnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnk.kzk..k....',
                        '....kBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBbbbbbbbbbbbk.kzzkkzk...',
                        '....kBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBbbbbbbbbbbbzkkzzkkzk...',
                        '....kbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbzkkzzkkzk...',
                        '.....kkkkkkkkkkkkkkkkkFFFFFFFFFkkkkkkkkkkkkkkkkzkkzzkkzk...',
                        '...................kFFFFFFFFFFFFfkkqqqqqk.....kzkkzzkzkzk..',
                        '..................kFFFFFFFFFFFFFffkqqqqqk....kzzkzkzzzkzzk.',
                        '.................kFFFFFFFFFFFFFFfffqeeeek.....kzzzkkzzkkzk.',
                        '.................keeeeeeFFFeeeeeeffqeeeek.....kkzzzYyzkkzkk',
                        '................kFFFFFFFFFFFFFFFfffqeeeek....kzYyzzYyzkkzkz',
                        '................kFFkFkkFFFFFkFkkfffqeeeek...kzYyzzYyzkkzzkz',
                        '.............kkkkFFFFFFFffFFFFFFfffqeeeek...kzYyzzYyzk.kzzz',
                        '............kWWWWWWFFFFFffFFFFFFfffqeeeek..kzYyzzYyzk..kkzz',
                        '............kWggWWWFFFFFffFFFFFFfffqeeeek..kzYyzzYyzk.kzYyz',
                        '............kWggWWWFFFFFffFFFFFFfffqeeeek.kzYyzzYyzk.kzYyzk',
                        '............kWggWWWFFFFffffFFFFFfffqeeeek.kzYyzzYyzk.kzYyzk',
                        '............kWggWWWFFFFFFFFFFFFFfffqeeeekkzYyzzYyzk.kzYyzk.',
                        '........kkkkkWgggggooooooooooooooofqeeeekkzYyzzYyzk.kzYyzk.',
                        '.......kFFFFFFFFFFqoooooooooooooooeqeeeekzYyzzYyzk.kzYyzk..',
                        '.......kFFFFFFFFffqoqqqqqqqqqqqqooqqqeqkkzYyzzYyzk.kzYyzk..',
                        '.......kFfffffffffqoooFFFFFFFFFoqqeqeqekzYyzzYyzk.kzYyzk...',
                        '.......kFFFFFFFFffooqoqoqoFoqqooqeqeqeqkzYyzzYyzkkkzYyzk...',
                        '.......kFfffffffffoqqoooqoqoqoooqqeqqqezYyzzYyzkkzzYyzk....',
                        '.......kFFFFFFFFffoooooqooooooqooeqeqqqzYyzkzkk.kzzYyzk....',
                        '.......kFfffffffffooqoooqooqqoooqqqqqqeqyzkkzk.kzzYyzk.....',
                        '....kkkkFFFFFFFFffooqoooqoooqooqqeqeqeqkzk.kzk.kzzYyzk.....',
                        '...kWWWWWWWWWWqooooooqooooooqooooqeqeqekzkkzk.kzzYyzk......',
                        'kkkkWWWWWWWWWWooqoqoqoooqqooqoooqeqeqeqkzkkzk.kzkkkk.......',
                        'BBBBWWWWWWWWWWoqqoooqoqoqoooqqooqqeqqqekzkkzkkzk...........',
                        'BBBBwwwwwwwwwwoooooqooooooqooooooqqeqeqzWWzWWWzkkkkk.......',
                        'BBBBBBBBBBBBBbWoqoooqooqqoooqoqoqqeqqqWzWWzWWWzWWWWWkkk.k..',
                        'BBBBBBBBBBBBbWWoqoooqoooqooqqoooqeqeqeWzwWzWwzWWwWWWwWWkwk.',
                        'BBBBBBBBBBBBbWWWoqooooooqooooooqoqeqeWWzWWzWWzWWWWWWWWWWWk.',
                        'BBBBBBBBBBBBbWWWWoooqqooqoooqoooqeqqWWzWWzWWzWWWWWWWWWWWWWk',
                        'BBBBBBBBBBBbWWWWWoqoqoooqqooqoooqqeqWWzWWzWWzWWWWWWWWWWWWbb',
                        'BBBBBBBBBBBbWWWWWWooooqooooooqoooeqWWWzWWzWzWWWWWWWWWWWbbbb',
                        'BBBBBBBBBBBbWWWWWWWWqoooqoqoqoooqWWWWWzWzWWzWWWWWWWWbbbbbbb',
                        'BBBBBBBBBBbBBwWWwWWwWWoqeoqoqoqwWWwWWwzWzWzwWWwBBwBbwbbwbbb',
                        'BBBBBBBBBBbBBWBBWBBWBBWBeWqBWBBWBBWBBzBBzBzWBBWBBWBBWBBWBBB',
                        'BBBBBBBBBBbBBBBkBBBRqqqRqeqqqRqRqqqRqzBzBBzBBBBBBBBbbbbbbbb',
                        'BBBBBBBBBbBBBBBkBBqqRqqqqeqqqqqqRqqqqzRzBzBBBBBBBBBBbbbbbbb',
                        'BBBBBBBBBbBBBBBkBRqRqqqRqRqqqRqRqqqRqzqzBzBWWwBBBBBBbbbbbbb',
                        'BBBBBBBBBbBBBBBkBqqqRqRqqqRqRqqqRqkkkkkkkkkWWwBBBBBBbbbbbbb',
                        'BBBBBBBBbBBBBBBkqRqRqqqRqRqqqRqRqfFFFFFFFFFWWwBBBBBBbbbbbbb',
                        'BBBBBBBBbBBBBBBkqqqqRqqqqqRqqqqqfkFFFFFFFFFWWwBBBBBBbbbbbbb',
                        'BBBBBBBBbBBBBBkqqRqRqqqRqRqqqRqRffffffffffFWWwBBBBBBbbbbbbb',
                        'BBBBBBBbBBBBBBkqRqqqRqRqqqRqRqqqfkFFFFFFFFFWWwBBBBBBbbbbbbb',
                        'BBBBBBBbBBBBBBkqqRqRqqqRqRqqqRqRffffffffffFWWwBBBBBBbbbbbbb',
                        'BBBBBBBbBBBBBBkqqqqqRqqqqqRqqqqqRkFFFFFFFFFWWwBBBBBBbbbbbbb',
                        'BBBBBBbBBBBBBBkqqRqRqqqRqRqqqRqRqqffffffffqWWwBBBBBBbbbbbbb',
                        'BBBBBBbBBBBBBqkqRqqqRqRqqqRqRqqqRqRqqqRqRqqWWwBBBBBBbbbbbbb',
                        'BBBBBBbBBBBBBkqqqRqRqqqRqRqqqRqRqqqRqRqqqRqWWwBBBBBBbbbbbbb',
                        'BBBBBbBBBBBBBkRqqqqqRqqqqqRqqqqqRqqqqqRqqqqqBBBBBBBBbbbbbbb',
                        'BBBBBbBBBBBBBkqqqRqRqqqRqRqqqRqRqqqRqRqqqRqRBBBBBBBBbbbbbbb',
                        'BBBBBbBBBBBBBkRqRqqqRqRqqqRqRqqqRqRqqqRqRqqqBBBBBBBBbbbbbbb',
                        'BBBBbBBBBBBBBkqqqRqRqqqRqRqqqRqRqqqRqRqqqRqRBBBBBBBBbbbbbbb',
                        'BBBBbBBBBBBBBkRqqqqqRqqqqqRqqqqqRqqqqqRqqqqqBBBBBBBBbbbbbbb'],
                       {'k': K_INK, 'R': RED, 'r': RED_HI, 'q': RED_LO, 'e': RED_DK, 'o': K_ORANGE,
                        'B': K_CYAN_LO, 'b': K_CYAN_DK, 'n': NAVY, 'W': K_PAPER, 'w': K_SNOW_SH,
                        'F': K_PINK_HI, 'f': K_SKIN_LO, 'g': K_CYAN_HI,
                        'Y': K_GOLD_HI, 'y': K_GOLD, 'z': K_GOLD_LO})
NIKKA_K = hl.pixmap(['####..####',
                     '.##....##.',
                     '.##...##..',
                     '.##..##...',
                     '.##.##....',
                     '.#####....',
                     '.##.###...',
                     '.##..###..',
                     '.##...###.',
                     '.##....##.',
                     '####..####'], {'#': K_ORANGE})
NIKKA = (hl.pixmap(['####..####',
                    '.###...##.',
                    '.####..##.',
                    '.##.#..##.',
                    '.##.##.##.',
                    '.##..#.##.',
                    '.##..####.',
                    '.##...###.',
                    '.##...###.',
                    '.##....##.',
                    '####...##.'], {'#': K_ORANGE}),
         hl.pixmap(['######'] + ['.####.'] * 9 + ['######'], {'#': K_ORANGE}),
         NIKKA_K, NIKKA_K,
         hl.pixmap(['...###....',
                    '...###....',
                    '..##.##...',
                    '..##.##...',
                    '..##..##..',
                    '.##...##..',
                    '.#######..',
                    '.##....##.',
                    '##.....##.',
                    '##.....##.',
                    '###...####'], {'#': K_ORANGE}))


def nikka_board(im, d):
    """The crossing's big board, the famous one (#485): the Nikka king on stained glass over NIKKA in
    orange-red, the district's name on a pink upright to its left and やきとり on one to its right.
    The one real name on Sapporo's signs; drawn by hand here, nothing traced."""
    # the left upright: ススキノ in pink neon
    board(im, d, 15, 27, 35, 124, K_PINK_LO, K_PINK_DK)
    rect(d, 17, 29, 17, 122, K_PINK)
    w, h = hl.text_size('ススキノ', vertical=True, pitch=20)
    for dx in (1, 0):
        hl.text(im, 19 + (15 - w) // 2 + dx, 29 + (94 - h) // 2, 'ススキノ', K_PINK_HI, K_PINK_DK, vertical=True, pitch=20)
    # the panel: the king on gold glass, 7px panes in a lead grid, a brighter pane by turns
    board(im, d, 38, 27, 100, 103)
    for y in range(29, 102):
        for x in range(40, 99):
            col, row = (x - 37) // 8, (y - 25) // 8
            lead = (x - 37) % 8 == 0 or (y - 25) % 8 == 0
            d.point((x, y), fill=K_GOLD_LO if lead else K_GOLD_HI if (col + 2 * row) % 5 == 0 else K_GOLD)
    hl.stamp(im, NIKKA_KING, 40, 29)
    # the band: NIKKA in orange-red slab capitals, a shadow down and right
    board(im, d, 38, 106, 100, 124)
    xs, x = [], 43
    for letter in NIKKA:
        xs.append(x); x += letter.width + 2
    for letter, x in zip(NIKKA, xs):
        hl.stamp(im, letter, x + 1, 111, K_ORANGE_SH)
    for letter, x in zip(NIKKA, xs):
        hl.stamp(im, letter, x, 110)
    # the right upright: やきとり in gold
    board(im, d, 103, 27, 123, 124, tube=K_GOLD)
    w, h = hl.text_size('やきとり', vertical=True, pitch=20)
    for dx in (1, 0):
        hl.text(im, 107 + (15 - w) // 2 + dx, 29 + (94 - h) // 2, 'やきとり', K_GOLD_HI, K_GOLD_LO, vertical=True, pitch=20)


def neon_corner():
    im, d = canvas(5, 7)                 # 160 x 224
    # ---- the flat roof, seen from above, and its plant -----------------------------
    flat_roof(d, 10, 3, 153, 23)
    roof_box(d, 20, 7, 44, 15); roof_box(d, 98, 8, 116, 15)
    snow_cap(d, 10, 56, 2, 2, seed=6); snow_cap(d, 118, 153, 2, 2, seed=2)
    snow_cap(d, 20, 44, 6, 2, seed=1)
    # ---- the block: a dark front in courses, a narrower side wall in shade --------
    for y in range(24, 220):
        rect(d, 12, y, 125, y, K_WALL if (y - 24) % 4 == 0 else K_WALL_LO)
        rect(d, 126, y, 151, y, K_INK if (y - 24) % 4 == 0 and y < 176 else K_WALL_DK)
    rect(d, 12, 24, 151, 25, K_WALL_DK)
    rect(d, 12, 24, 12, 219, K_WALL_HI)
    # ---- the Nikka board, three floors tall, an upright sign each side --------------
    nikka_board(im, d)
    # ---- the boards below it --------------------------------------------------------
    board(im, d, 15, 127, 66, 142)                               # a painted ramen board
    gold_face(im, d, 17, 129, 64, 140)
    spaced(im, 17, 130, 'ラーメン', K_TEXT, None, 12)
    board(im, d, 69, 127, 123, 142, K_CYAN_DK, NAVY)             # BAR in cyan
    hl.text(im, 74, 131, 'BAR', K_CYAN, NAVY)
    hl.stamp(im, STAR, 105, 131, NAVY); hl.stamp(im, STAR, 104, 130)
    rect(d, 15, 144, 123, 146, K_WALL_DK); rect(d, 15, 144, 123, 144, K_STEEL_LO)
    # ---- two floors of dark windows, a neon tube where a room is lit -----------------
    for k, y in enumerate((148, 160)):
        for i, x in enumerate(range(18, 118, 15)):
            rect(d, x, y, x + 11, y + 9, K_INK)
            dark_pane(d, x + 1, y + 1, x + 10, y + 8, step=7)
            c = (None, K_PINK, None, K_CYAN, None, K_GOLD, K_PINK)[(i + 3 * k) % 7]
            if c:
                rect(d, x + 1, y + 3, x + 10, y + 3, c)
            rect(d, x + 5, y + 1, x + 5, y + 8, K_INK)
            rect(d, x, y + 10, x + 11, y + 10, K_STEEL_LO)
    # ---- the side wall's upright signs: カラオケ, すし, スナック -----------------------
    for word, y0, y1, c, hi, lo, dk in (('カラオケ', 26, 78, K_PINK, K_PINK_HI, K_PINK_LO, K_PINK_DK),
                                         ('すし', 82, 117, K_LEAF, K_PAPER, K_LEAF_LO, K_LEAF_DK),
                                         ('スナック', 121, 173, K_CYAN, K_CYAN_HI, K_CYAN_LO, K_CYAN_DK)):
        board(im, d, 130, y0, 147, y1, lo, dk)
        rect(d, 132, y0 + 2, 132, y1 - 2, c)
        w, h = hl.text_size(word, vertical=True)
        hl.text(im, 133 + (13 - w) // 2, y0 + 1 + (y1 - y0 - h) // 2, word, hi, dk, vertical=True)
    # ---- the street floor: a glass corner shop, the door in the middle -----------
    rect(d, 12, 176, 151, 180, RED)                               # a red fascia right round
    rect(d, 12, 176, 151, 176, RED_HI); rect(d, 12, 180, 151, 180, RED_LO)
    rect(d, 126, 177, 151, 180, RED_DK)
    snow_cap(d, 12, 151, 173, 2, seed=11)
    rect(d, 12, 181, 151, 214, K_DARK)
    rect(d, 12, 181, 151, 182, K_INK)                             # the fascia's shade
    goods = (RED, K_LEAF, K_PINK, K_CYAN_LO, K_GOLD, K_PAPER)
    for x0, x1 in ((16, 60), (100, 123)):
        dark_pane(d, x0, 184, x1, 212, step=11)
        rect(d, x0, 199, x1, 199, K_GLASS_HI)
        for j, (g0, g1) in enumerate(((195, 198), (204, 206))):
            for n, x in enumerate(range(x0 + 1, x1 - 1, 3)):
                rect(d, x, g0, x + 1, g1, goods[(n + j * 2) % len(goods)])
        rect(d, x0, 207, x1, 212, K_STEEL_LO); rect(d, x0, 207, x1, 207, K_STEEL)
        for x in range(x0 + 11, x1, 11):
            rect(d, x, 184, x, 212, K_INK)
    dark_pane(d, 129, 184, 148, 212, step=13)                     # the side window, in shade
    rect(d, 138, 184, 138, 212, K_INK)
    rect(d, 64, 182, 95, 183, K_GOLD); rect(d, 66, 182, 93, 182, K_GOLD_HI)   # the lamp over the doors
    for x0, x1 in ((66, 79), (80, 93)):                           # door (cell 2,6)
        rect(d, x0, 184, x1, 214, K_INK)
        m = (x0 + x1) // 2
        for l0, l1 in ((x0 + 1, m - 1), (m + 1, x1 - 1)):
            rect(d, l0, 185, l1, 213, K_CYAN_LO)
            rect(d, l0, 185, l0, 213, K_CYAN)
            rect(d, l0, 185, l1, 186, K_CYAN_DK); rect(d, l0, 207, l1, 213, K_CYAN_DK)
        d.point((m - 2, 199), fill=K_PAPER); d.point((m + 2, 199), fill=K_PAPER)
    rect(d, 10, 214, 153, 219, K_ROCK)
    rect(d, 10, 214, 153, 214, K_ROCK_HI); rect(d, 10, 218, 153, 219, K_ROCK_LO)
    drift(d, 8, 26, 219, 4, seed=3); drift(d, 134, 155, 219, 5, seed=8)
    return odori_finish(im)


def ramen_gate():
    im, d = canvas(3, 3)                 # 96 x 96
    for x in (7, 81):                                             # red posts on stone feet
        rect(d, x, 30, x + 7, 90, RED)
        rect(d, x, 30, x + 1, 90, RED_HI); rect(d, x + 5, 30, x + 7, 90, RED_LO)
        rect(d, x, 36, x + 7, 37, RED_DK)
        rect(d, x - 2, 87, x + 9, 93, K_ROCK_LO); rect(d, x - 2, 87, x + 9, 87, K_ROCK)
    # the little roof over the board: the pack's kawara under snow
    rect(d, 4, 4, 91, 4, K_RIDGE)
    kawara(d, [(y, 4 - (y - 5), 91 + (y - 5)) for y in range(5, 13)], ROOF_LIT)
    rect(d, 0, 13, 95, 13, K_INK)
    snow_cap(d, 4, 91, 1, 2, seed=5)
    snow_cap(d, 0, 12, 9, 2, seed=1); snow_cap(d, 84, 95, 9, 2, seed=3)
    # the board: red, a painted gold face, ラーメン横丁 (the alley's real gate, #529)
    rect(d, 3, 14, 92, 33, RED)
    rect(d, 3, 14, 92, 14, RED_HI); rect(d, 3, 32, 92, 33, RED_LO); rect(d, 91, 15, 92, 33, RED_LO)
    gold_face(im, d, 5, 16, 90, 31)
    spaced(im, 6, 18, 'ラーメン横丁', K_TEXT, None, 14)
    rect(d, 3, 34, 92, 35, K_WOOD_DK)                             # the rail the lanterns hang from
    for i, x in enumerate(range(16, 76, 13)):
        d.line([(x + 4, 36), (x + 4, 37)], fill=INK)
        if i % 2:
            lantern(d, x, 38, 9, 13, body=WHITE, hi=WHITE, lo=CREAM_LO)
            d.rectangle([x + 3, 43, x + 5, 46], fill=RED)
        else:
            lantern(d, x, 38, 9, 13)
    drift(d, 0, 18, 95, 4, seed=2); drift(d, 77, 95, 95, 4, seed=9)
    return odori_finish(im)


def ramen_stall(variant='a'):
    """A ramen counter of the alley behind the gate: a small tiled roof under
    snow, a board in kana (a: miso on red, b: shio on navy), a split noren over
    an open counter - the pot steaming, bowls set out, the lamp on - and three
    stools in the snow. No door: you eat at the counter, as at a yatai."""
    cloth, cloth_hi, cloth_lo, word, ink_ = ((RED, RED_HI, RED_LO, 'ミソ', K_TEXT) if variant == 'a'
                                             else (K_CYAN_DK, K_CYAN_LO, NAVY, 'シオ', NAVY))
    im, d = canvas(3, 3)                 # 96 x 96
    # the timber front: two posts, the inside, the lamp on the back wall
    rect(d, 4, 30, 91, 91, K_DARK)
    hl.scanlines(im, (6, 44, 89, 61), K_BROWN, K_WOOD_DK)
    rect(d, 20, 46, 76, 47, K_GOLD_HI); rect(d, 20, 48, 76, 49, K_GOLD)
    for x in (4, 86):
        rect(d, x, 28, x + 5, 91, K_WOOD)
        rect(d, x, 28, x, 91, K_WOOD_HI); rect(d, x + 4, 28, x + 5, 91, K_WOOD_LO)
    # the roof: the pack's kawara under snow, deeper at the eaves
    rect(d, 5, 5, 90, 5, K_RIDGE)
    kawara(d, [(y, 5 - (y - 6), 90 + (y - 6)) for y in range(6, 15)], ROOF_LIT)
    rect(d, 0, 15, 95, 15, K_INK)
    snow_cap(d, 5, 90, 2, 2, seed=7 if variant == 'a' else 2)
    snow_cap(d, 0, 14, 11, 2, seed=1); snow_cap(d, 80, 95, 11, 2, seed=4)
    # the board over the counter: planks, a cream plate with the word
    rect(d, 4, 16, 91, 29, K_WOOD_LO); rect(d, 4, 16, 91, 17, K_WOOD_DK)
    for x in range(4, 92, 9):
        rect(d, x, 16, x, 29, K_WOOD_DK)
    rect(d, 23, 17, 72, 29, K_INK)
    rect(d, 24, 18, 71, 28, K_CREAM)
    rect(d, 24, 18, 71, 18, K_PAPER); rect(d, 24, 28, 71, 28, K_CREAM_LO)
    spaced(im, 34, 18, word, ink_, None, 16)
    lantern(d, 9, 17, 9, 12)                                      # a paper lantern at each end of it
    lantern(d, 78, 17, 9, 12, body=WHITE, hi=WHITE, lo=CREAM_LO)
    d.rectangle([81, 21, 83, 24], fill=RED)
    # the noren: five cloths on a rod, a bowl on the middle one
    rect(d, 8, 30, 87, 30, K_WOOD_HI)
    for i, x in enumerate(range(11, 86, 15)):
        drop = 13 if i % 2 else 11
        rect(d, x, 31, x + 13, 31 + drop, cloth)
        rect(d, x, 31, x, 31 + drop, cloth_hi)
        rect(d, x, 31, x + 13, 32, cloth_lo); rect(d, x + 13, 31, x + 13, 31 + drop, cloth_lo)
        rect(d, x, 31 + drop, x + 13, 31 + drop, cloth_lo)
        if i == 2:
            rect(d, x + 2, 34, x + 11, 35, K_PAPER)
            rect(d, x + 3, 36, x + 10, 36, K_PAPER); rect(d, x + 4, 37, x + 9, 37, K_PAPER)
        else:
            rect(d, x + 6, 34, x + 6, 39, K_PAPER)
    # behind the counter: the stock pot, steam, bowls set out
    rect(d, 14, 52, 30, 61, K_ROCK)
    rect(d, 14, 52, 16, 61, K_ROCK_HI); rect(d, 28, 52, 30, 61, K_ROCK_LO)
    rect(d, 12, 50, 32, 52, K_ROCK_LO); rect(d, 12, 50, 32, 50, K_ROCK)
    for sx, sy in ((18, 47), (23, 45), (27, 48)):
        d.point((sx, sy), fill=WHITE); d.point((sx + 1, sy - 2), fill=SNOW_LO)
    for k, x in enumerate(range(40, 80, 10)):
        bowl(d, x, 54, cloth if k % 2 else RED, w=9)
    # the counter, lit by the lamp, and its boarded front
    rect(d, 6, 62, 89, 66, K_GOLD)
    rect(d, 6, 62, 89, 62, K_GOLD_HI); rect(d, 6, 65, 89, 66, K_GOLD_LO)
    rect(d, 10, 67, 85, 90, K_WOOD)
    rect(d, 10, 67, 85, 69, K_WOOD_DK)
    for x in range(10, 86, 9):
        rect(d, x, 70, x, 83, K_WOOD_LO); rect(d, x + 1, 70, x + 1, 83, K_WOOD_HI)
    rect(d, 10, 84, 85, 90, K_WOOD_LO)
    for x in range(10, 86, 9):
        rect(d, x, 84, x, 90, K_WOOD_DK)
    # three stools
    for x in (17, 42, 67):
        rect(d, x, 76, x + 11, 79, cloth)
        rect(d, x, 76, x + 11, 76, cloth_hi); rect(d, x, 79, x + 11, 79, cloth_lo)
        rect(d, x, 80, x + 11, 80, K_INK)
        rect(d, x + 2, 81, x + 3, 91, K_ROCK_LO); rect(d, x + 8, 81, x + 9, 91, K_ROCK_LO)
        rect(d, x + 2, 86, x + 9, 86, K_ROCK_LO)
    rect(d, 4, 92, 91, 95, K_ROCK); rect(d, 4, 92, 91, 92, K_ROCK_HI)
    drift(d, 0, 16, 95, 4, seed=3 if variant == 'a' else 8); drift(d, 78, 95, 95, 4, seed=6)
    return odori_finish(im)


def neon_lanterns():
    im, d = canvas(1, 2)                 # 32 x 64
    rect(d, 15, 6, 16, 60, K_STEEL_LO); rect(d, 15, 6, 15, 60, K_STEEL)
    rect(d, 12, 59, 19, 61, K_STEEL_DK); rect(d, 12, 59, 19, 59, K_STEEL_LO)
    boards = ((4, 8, K_PINK, K_PINK_HI, K_PINK_LO, K_PINK_DK), (16, 21, K_CYAN, K_CYAN_HI, K_CYAN_LO, K_CYAN_DK),
              (4, 34, K_GOLD, K_GOLD_HI, K_GOLD_LO, K_GOLD_DK))
    for x, y, c, hi, lo, dk in boards:
        rect(d, x, y, x + 11, y + 11, K_INK)
        rect(d, x + 1, y + 1, x + 10, y + 10, dk)
        d.rectangle([x + 1, y + 1, x + 10, y + 10], outline=c)
        rect(d, x + 1, y + 1, x + 10, y + 1, hi)
        rect(d, x + 1, y + 10, x + 10, y + 10, lo); rect(d, x + 10, y + 1, x + 10, y + 10, lo)
        rect(d, x + 4, y + 3, x + 7, y + 8, c)
        rect(d, x + 4, y + 3, x + 4, y + 8, hi); rect(d, x + 7, y + 3, x + 7, y + 8, lo)
    snow_cap(d, 4, 15, 5, 2, seed=1)
    snow_cap(d, 13, 18, 3, 2, seed=3)
    drift(d, 8, 23, 62, 2, seed=1)
    return odori_finish(im)


def karaoke():
    im, d = canvas(4, 5)                 # 128 x 160
    # ---- the flat roof, seen from above ---------------------------------------------
    flat_roof(d, 4, 3, 123, 25)
    roof_box(d, 14, 8, 34, 16); roof_box(d, 84, 9, 100, 16)
    snow_cap(d, 4, 50, 2, 2, seed=4); snow_cap(d, 92, 123, 2, 2, seed=9)
    snow_cap(d, 84, 100, 8, 2, seed=3)
    # ---- ribbed purple cladding, the right end in shade -----------------------------
    rect(d, 6, 26, 121, 155, K_CLAD)
    rect(d, 112, 26, 121, 155, K_CLAD_LO)
    for y in range(30, 109, 6):
        rect(d, 7, y, 111, y, K_CLAD_LO); rect(d, 7, y + 1, 111, y + 1, K_CLAD_HI)
        rect(d, 112, y, 121, y, K_CLAD_DK)
    rect(d, 6, 26, 121, 27, K_CLAD_DK)
    rect(d, 6, 28, 6, 155, K_CLAD_HI)
    # ---- the sign: カラオケ in pink neon, a microphone, notes ------------------------
    board(im, d, 10, 29, 105, 51, tube=K_PINK_LO)
    spaced(im, 17, 34, 'カラオケ', K_PINK_HI, K_PINK_DK, 16)
    hl.stamp(im, MIC, 82, 33)
    for nx, ny in ((97, 34), (99, 42)):                                           # notes
        rect(d, nx, ny + 4, nx + 2, ny + 5, K_GOLD_HI); rect(d, nx + 2, ny, nx + 2, ny + 4, K_GOLD_HI)
        d.point((nx + 3, ny + 1), fill=K_GOLD_HI)
    # ---- two floors of karaoke rooms: dark glass, each room's neon, a singer ---------
    tubes = (K_PINK, K_CYAN, K_GOLD, K_LEAF_HI, K_PINK, K_GOLD, K_CYAN, K_PINK)
    for k, y in enumerate((57, 81)):
        for i, x in enumerate(range(11, 100, 24)):
            rect(d, x, y, x + 19, y + 17, K_INK)
            dark_pane(d, x + 1, y + 1, x + 18, y + 16, step=10)
            rect(d, x + 1, y + 3, x + 18, y + 3, tubes[(i + 5 * k) % 8])
            hx = x + 3 + (i * 5 + k * 3) % 5                                     # someone singing
            rect(d, hx, y + 6, hx + 3, y + 8, K_NIGHT)
            rect(d, hx, y + 9, hx + 3, y + 16, K_NIGHT)
            for t in range(3):
                d.point((hx + 4 + t, y + 10 - t), fill=K_NIGHT)
            d.point((hx + 6, y + 7), fill=K_ROCK)
            rect(d, x + 10, y + 1, x + 10, y + 16, K_INK)
            rect(d, x, y + 18, x + 19, y + 18, K_STEEL_LO); rect(d, x, y + 19, x + 19, y + 19, K_CLAD_DK)
    board(im, d, 108, 54, 120, 104)                               # the upright BAR sign on the corner
    gold_face(im, d, 110, 56, 118, 102)
    for j, ch in enumerate('BAR'):
        hl.text(im, 113, 60 + j * 11, ch, K_TEXT); hl.text(im, 112, 60 + j * 11, ch, K_TEXT)
    hl.stamp(im, STAR, 111, 93, K_TEXT)
    # ---- the street floor: an awning seen from above, the bar's door, menus ------
    rect(d, 6, 117, 121, 155, K_DARK)
    for y in range(104, 114):
        w = (y - 104) // 2
        for x in range(6 - w, 122 + w):
            s = ((x - 64) * 20 // (20 + y - 104)) // 6 % 2
            c = (K_PINK if s else K_PAPER) if y < 108 else (K_PINK_LO if s else K_SNOW_LIT)
            d.point((x, y), fill=K_PINK_HI if y == 104 else c)
    rect(d, 6, 116, 121, 118, K_INK)                              # the awning's shade
    for x in range(2, 126):
        v = (x - 64) * 20 // 29
        c = K_PINK_DK if v // 6 % 2 else K_SNOW_SH
        off = v % 6
        d.point((x, 114), fill=c)
        if 1 <= off <= 4:
            d.point((x, 115), fill=c)
        if 2 <= off <= 3:
            d.point((x, 116), fill=c)
    snow_cap(d, 6, 121, 103, 2, seed=7)
    rect(d, 38, 122, 57, 155, K_WOOD_DK)                          # the bar's door (cell 1,4)
    rect(d, 40, 124, 55, 155, K_WOOD_LO)
    rect(d, 40, 124, 40, 155, K_WOOD); rect(d, 54, 124, 55, 155, K_WOOD_DK)
    rect(d, 44, 129, 51, 135, K_WOOD_DK); dark_pane(d, 45, 130, 50, 134, step=5)
    rect(d, 42, 139, 50, 151, K_WOOD_DK); rect(d, 43, 140, 49, 150, K_WOOD_LO); rect(d, 43, 140, 49, 140, K_WOOD)
    rect(d, 52, 140, 53, 142, K_GOLD); d.point((52, 140), fill=K_GOLD_HI)
    rect(d, 10, 122, 32, 150, K_INK)                              # a window of bottles
    dark_pane(d, 11, 123, 31, 149, step=9)
    bottles = (K_LEAF, RED, K_GOLD, K_CYAN, K_CLAD_HI)
    for sy in (133, 144):
        rect(d, 11, sy, 31, sy, K_GLASS_HI)
        for k, bx in enumerate(range(12, 31, 4)):
            rect(d, bx, sy - 6, bx + 1, sy - 1, bottles[(k + sy) % 5])
            rect(d, bx, sy - 6, bx + 1, sy - 6, K_STEEL)
    rect(d, 64, 122, 116, 150, K_BROWN)                           # the menu boards under a lamp
    rect(d, 64, 122, 116, 122, K_INK)
    rect(d, 66, 123, 114, 123, K_GOLD_HI); rect(d, 66, 124, 114, 124, K_GOLD)
    for k, x in enumerate(range(67, 112, 17)):
        face, lo = (K_GOLD_HI, K_GOLD) if k == 1 else (K_PAPER, K_SNOW_LIT)
        rect(d, x, 126, x + 13, 146, face)
        rect(d, x + 13, 126, x + 13, 146, lo); rect(d, x, 145, x + 13, 146, lo)
        for y in range(129, 144, 4):
            rect(d, x + 2, y, x + 10 - (y % 3), y, RED_DK if y == 129 else K_ROCK)
    lantern(d, 59, 120, 7, 10)
    rect(d, 4, 151, 123, 155, K_ROCK)
    rect(d, 4, 151, 123, 151, K_ROCK_HI); rect(d, 4, 154, 123, 155, K_ROCK_LO)
    rect(d, 38, 151, 57, 155, K_WOOD_DK)
    drift(d, 3, 20, 159, 5, seed=4); drift(d, 100, 124, 159, 5, seed=1)
    return odori_finish(im)

# The house look for Odori's pieces: the pack's colours, light to dark
O_SNOW = [rgb(c) for c in ('fafcfd', 'ecfaff', 'd1e2eb', 'b7c3e3', '99a1ca', '8085b1')]
O_SNOW_OLD = {SNOW: 1, SNOW_LO: 3, SNOW_SH: 4, SNOW_DK: 5}      # d1e2eb is only reached by a lit rim
O_STONE = [rgb(c) for c in ('d1e2eb', 'bcc7cc', '94a2a8', '848295', '47485d')]
O_STONE_OLD = {STONE: 1, STONE_LO: 3, STONE_DK: 4}
ICE, ICE_HI, ICE_LO = rgb('bfe3f6'), rgb('e6f6fd'), rgb('8fc3e6')
O_ICE = [rgb(c) for c in ('ecfaff', 'bbe9ff', '8ec2fa', '588cc6')]
O_ICE_OLD = {ICE_HI: 0, ICE: 1, ICE_LO: 2}
O_IRON_HI, O_IRON, O_IRON_LO = rgb('6c8e7f'), rgb('4a6262'), rgb('2e4040')
O_GOLD = [rgb(c) for c in ('f3d890', 'c6a663', 'a7843b', '7f513b')]
O_BLUE = [rgb(c) for c in ('588cc6', '425faa', '314b8e', '172459')]
O_SWAP = {rgb(a): rgb(b) for a, b in (
    ('ffffff', 'fafcfd'), ('0a1627', '080d16'),
    ('f9c22e', 'c6a663'), ('f6dc8c', 'c6a663'), ('fde38a', 'f3d890'), ('c98f1c', 'a7843b'),
    ('3a5fb0', '425faa'), ('2a2330', '1b1e2a'), ('5a3b34', '5a3827'), ('d2a58c', 'be9e8c'), ('89af78', '83af6f'),
    ('f0669e', 'd78bc1'), ('f3cfe6', 'ffe2e0'), ('66dcea', '76cae3'), ('c8f2f6', 'ecfaff'), ('f8efcf', 'f3d890'))}


def form(im, ramp, old):
    """A flat fill becomes a lit form: the `old` colours go onto `ramp`, one step lighter on the rim that
    faces the light (up, left), one darker on the rim turned from it. Call before the outline."""
    px = im.load(); W, H = im.size
    idx = {(x, y): old[px[x, y]] for y in range(H) for x in range(W) if px[x, y] in old}
    bare = lambda x, y: not (0 <= x < W and 0 <= y < H) or px[x, y][3] == 0
    for (x, y), i in idx.items():
        if bare(x - 1, y) or bare(x, y - 1): i = max(0, i - 1)
        elif bare(x + 1, y) or bare(x, y + 1): i = min(len(ramp) - 1, i + 1)
        px[x, y] = ramp[i]


def odori_finish(im, snow=O_SNOW_OLD):
    """Odori's pieces in the house look: snow shaded onto the pack's blues, every other colour the pack's,
    the pack's near-black ink."""
    form(im, O_SNOW, snow); repaint(im, O_SWAP); outline(im, P_INK)
    return im


# ==============================================================================
# Odori Park
# ==============================================================================
def snow_block(d, x0, y0, x1, y1, joints=True):
    """A block of packed snow: lit top edge, a shaded right end, saw marks."""
    d.rectangle([x0, y0, x1, y1], fill=SNOW)
    d.line([(x0, y0), (x1, y0)], fill=WHITE)
    w = max(2, (x1 - x0) // 9)
    d.rectangle([x1 - w, y0 + 1, x1, y1], fill=SNOW_SH)
    d.line([(x0, y1), (x1, y1)], fill=SNOW_SH)
    if joints:
        for y in range(y0 + 7, y1, 8):
            d.line([(x0 + 1, y), (x1 - 1, y)], fill=SNOW_LO)
            for x in range(x0 + 6 + (y // 8 % 2) * 8, x1 - 2, 16):
                d.line([(x, y - 7), (x, y)], fill=SNOW_LO)


def snow_roof(d, cx, y, half, h, flare=6):
    """A carved castle roof: a hipped slab whose eaves flare out, dark under."""
    for i in range(h):
        t = i / max(1, h - 1)
        w = int(half - flare + flare * t * t + (half - flare) * 0.0)
        ww = int((half - flare) * (0.55 + 0.45 * t)) + int(flare * t * t)
        d.line([(cx - ww, y + i), (cx + ww, y + i)], fill=WHITE if i < 2 else SNOW)
        d.line([(cx + ww // 2, y + i), (cx + ww, y + i)], fill=SNOW_LO)
        if i % 3 == 2:
            d.line([(cx - ww + 1, y + i), (cx + ww // 2 - 1, y + i)], fill=SNOW_LO)
    d.line([(cx - half, y + h), (cx + half, y + h)], fill=SNOW_DK)
    d.line([(cx - half + 3, y + h + 1), (cx + half - 3, y + h + 1)], fill=SNOW_SH)
    d.point((cx - half, y + h - 1), fill=WHITE); d.point((cx - half - 1, y + h - 2), fill=WHITE)   # upturned tips
    d.point((cx + half, y + h - 1), fill=SNOW_LO); d.point((cx + half + 1, y + h - 2), fill=SNOW_LO)


def snow_castle():
    im, d = canvas(5, 4)                 # 160 x 128
    cx = 80
    # ---- the plinth: a stepped block of packed snow, carved as a stone base -----
    snow_block(d, 4, 100, 155, 123)
    snow_block(d, 16, 88, 143, 100)
    # ---- the keep: three storeys, each under its own roof ------------------------
    tiers = ((48, 68, 88), (36, 48, 64), (24, 30, 44))            # (half width, wall top, wall bottom)
    for half, top, bot in tiers:
        d.rectangle([cx - half, top, cx + half, bot], fill=SNOW)
        d.rectangle([cx + half * 2 // 3, top, cx + half, bot], fill=SNOW_SH)
        d.line([(cx - half, top), (cx - half, bot)], fill=WHITE)
        for x in range(cx - half + 6, cx + half - 6, 12):         # carved windows
            d.rectangle([x, top + 5, x + 4, min(bot - 3, top + 12)], fill=SNOW_DK)
            d.line([(x, top + 5), (x + 4, top + 5)], fill=SNOW_DK)
    snow_roof(d, cx, 58, 58, 9, 8)
    snow_roof(d, cx, 39, 45, 8, 7)
    # the top gable, with its two shachi
    for y in range(8, 30):
        w = int((y - 8) * 34 / 21)
        d.line([(cx - w, y), (cx + w, y)], fill=SNOW)
        d.line([(cx + w // 3, y), (cx + w, y)], fill=SNOW_LO)
        d.point((cx - w, y), fill=WHITE)
        if y % 4 == 3 and w > 4:
            d.line([(cx - w + 2, y), (cx + w // 3 - 1, y)], fill=SNOW_LO)
    d.line([(cx - 36, 30), (cx + 36, 30)], fill=SNOW_DK)
    d.polygon([(cx - 4, 22), (cx, 14), (cx + 4, 22)], fill=SNOW_SH)             # the gable's vent
    for sx in (-1, 1):
        d.rectangle([cx + sx * 3 - 1, 3, cx + sx * 3 + 1, 8], fill=WHITE if sx < 0 else SNOW_LO)
        d.point((cx + sx * 5, 3), fill=WHITE if sx < 0 else SNOW_LO)
    # ---- a turret at each end of the base -----------------------------------------
    for tx in (22, 138):
        d.rectangle([tx - 10, 74, tx + 10, 88], fill=SNOW)
        d.rectangle([tx + 4, 74, tx + 10, 88], fill=SNOW_SH)
        d.rectangle([tx - 3, 78, tx, 84], fill=SNOW_SH)
        snow_roof(d, tx, 64, 14, 8, 4)
    # the gate in the base, and steps cut up to it
    d.rectangle([cx - 9, 74, cx + 9, 88], fill=SNOW_SH)
    d.pieslice([cx - 9, 66, cx + 9, 82], 180, 360, fill=SNOW_SH)
    d.rectangle([cx - 6, 77, cx + 6, 88], fill=SNOW_DK)
    d.pieslice([cx - 6, 70, cx + 6, 84], 180, 360, fill=SNOW_DK)
    for i, y in enumerate(range(89, 123, 5)):
        d.rectangle([cx - 10 - i, y, cx + 10 + i, y + 4], fill=WHITE if i % 2 == 0 else SNOW)
        d.line([(cx - 10 - i, y + 4), (cx + 10 + i, y + 4)], fill=SNOW_SH)
    # ---- the festival's board, and rope posts in front ----------------------------
    d.rectangle([118, 104, 146, 119], fill=WOOD)
    d.rectangle([119, 105, 145, 118], fill=CREAM)
    d.line([(122, 108), (142, 108)], fill=RED); d.line([(122, 112), (140, 112)], fill=WOOD_DK)
    d.line([(122, 115), (136, 115)], fill=WOOD_DK)
    d.rectangle([131, 119, 132, 125], fill=WOOD_LO)
    for x in (8, 34, 60):
        d.rectangle([x, 114, x + 1, 125], fill=RED)
        d.point((x, 113), fill=WHITE); d.point((x + 1, 113), fill=WHITE)
    for a, b in ((9, 34), (35, 60)):
        for x in range(a, b):
            d.point((x, 117 + int(2 * math.sin(math.pi * (x - a) / (b - a)))), fill=AMBER)
    return odori_finish(im, {**O_SNOW_OLD, WHITE: 0})        # the carved highlights stay the lightest


def snow_tanuki():
    im, d = canvas(2, 3)                 # 64 x 96
    cx = 32
    snow_block(d, 6, 78, 57, 92, joints=False)
    d.line([(8, 85), (50, 85)], fill=SNOW_LO)
    # the tail, behind
    d.ellipse([44, 56, 60, 78], fill=SNOW_LO); d.ellipse([46, 58, 56, 70], fill=SNOW_SH)
    # the body: a big round belly
    d.ellipse([cx - 20, 40, cx + 20, 80], fill=SNOW)
    d.pieslice([cx - 20, 40, cx + 20, 80], -75, 75, fill=SNOW_LO)
    d.ellipse([cx - 12, 48, cx + 10, 74], fill=WHITE)
    d.arc([cx - 12, 48, cx + 10, 74], 20, 160, fill=SNOW_LO)
    d.point((cx - 1, 62), fill=SNOW_DK); d.point((cx, 62), fill=SNOW_DK)        # the navel
    for sx in (-1, 1):                                                           # feet
        d.ellipse([cx + sx * 12 - 6, 73, cx + sx * 12 + 6, 81], fill=SNOW if sx < 0 else SNOW_LO)
        d.line([(cx + sx * 12 - 5, 81), (cx + sx * 12 + 5, 81)], fill=SNOW_SH)
    d.ellipse([cx - 25, 50, cx - 15, 66], fill=SNOW)                             # an arm with a flask
    d.rectangle([cx - 27, 60, cx - 20, 72], fill=WHITE); d.rectangle([cx - 25, 56, cx - 22, 60], fill=WHITE)
    d.line([(cx - 20, 61), (cx - 20, 72)], fill=SNOW_LO); d.line([(cx - 27, 72), (cx - 20, 72)], fill=SNOW_SH)
    d.ellipse([cx + 15, 50, cx + 25, 66], fill=SNOW_LO)
    # the head and the straw hat pushed back on it
    tanuki_face(d, cx, 32, 13, snow=True)
    for y in range(6, 20):
        w = int(3 + (y - 6) * 24 / 13)
        d.line([(cx - w, y), (cx + w, y)], fill=WHITE if y < 9 else SNOW)
        d.line([(cx + w // 3, y), (cx + w, y)], fill=SNOW_LO)
        if y % 3 == 0:
            d.line([(cx - w + 1, y), (cx + w // 3, y)], fill=SNOW_LO)
    d.line([(cx - 27, 20), (cx + 27, 20)], fill=SNOW_DK)
    d.line([(cx - 22, 21), (cx + 22, 21)], fill=SNOW_SH)
    return odori_finish(im, {**O_SNOW_OLD, WHITE: 0})        # the carved highlights stay the lightest


STALLS = {     # kind: (the stripe's four tones, light to dark; cloth)
    'corn': (O_GOLD, RED),
    'drinks': (O_BLUE, O_BLUE[1]),
}


def stall(kind):
    stripe, cloth = STALLS[kind]
    im, d = canvas(3, 3)                 # 96 x 96
    # ---- the lit inside, in the roof's shade --------------------------------------
    d.rectangle([10, 36, 85, 66], fill=DARK)
    d.rectangle([10, 46, 85, 66], fill=rgb('5a3b34'))
    d.rectangle([10, 36, 85, 38], fill=P_INK)
    d.rectangle([46, 36, 49, 39], fill=WARM)                      # the bulb
    # ---- a ridge tent seen from above: back slope, ridge, front slope, eave, valance,
    #      each a tone darker, the stripes running front to back ----------------------
    for y in range(6, 36):
        t = 0 if y <= 13 else 1 if y <= 27 else 2 if y <= 31 else 3
        for x in range(3, 93):
            if y == 35 and x % 7 not in (2, 3, 4):                # the valance's scallops
                continue
            tt = min(3, t + 1) if x > 83 + (y - 6) // 6 else t    # the end turned from the light
            c = stripe[tt] if (x + 4) // 7 % 2 else O_SNOW[tt]
            if y == 13 and x <= 82:
                c = O_SNOW[0]                                     # the ridge
            d.point((x, y), fill=c)
    px = im.load()
    for x0, x1, y, depth in ((30, 66, 9, 4), (3, 21, 4, 3), (70, 92, 4, 3)):   # snow on the ridge, the corners
        snow_cap(d, x0, x1, y, depth, seed=x0)
        for x in range(x0, x1 + 1):
            yy = y
            while px[x, yy + 1] in (SNOW, SNOW_LO):
                yy += 1
            d.point((x, yy + 1), fill=SNOW_SH)
    for x in (8, 86):                                             # poles
        d.rectangle([x, 36, x + 1, 90], fill=STONE)
        d.line([(x + 1, 36), (x + 1, 90)], fill=STONE_LO)
    # ---- the hanging board ---------------------------------------------------------
    d.rectangle([28, 37, 67, 49], fill=WHITE if kind == 'corn' else AMBER)
    d.rectangle([28, 37, 67, 49], outline=cloth if kind == 'corn' else NAVY)
    if kind == 'corn':
        kana(d, ('ko', 'bar', 'n'), 48 - kana_w(3) // 2, 40, RED_DK)
    else:
        text(d, 'HOT', 34, 40, NAVY)
        d.rectangle([54, 42, 60, 47], fill=WHITE); d.rectangle([54, 42, 60, 47], outline=NAVY)   # a cup
        d.point((62, 44), fill=NAVY); d.point((56, 39), fill=NAVY); d.point((58, 40), fill=NAVY)
    # ---- the counter and what is on it ---------------------------------------------
    d.rectangle([6, 62, 89, 66], fill=WOOD_HI)
    d.line([(6, 66), (89, 66)], fill=WOOD_LO)
    if kind == 'corn':
        d.rectangle([16, 54, 58, 61], fill=STONE_DK)              # the charcoal grill
        d.line([(16, 54), (58, 54)], fill=STONE_LO)
        for x in range(18, 57, 3):
            d.point((x, 60), fill=RED_HI if (x // 3) % 2 else AMBER)
        for x in range(19, 55, 9):                                # cobs, turning
            d.rectangle([x, 51, x + 6, 54], fill=AMBER)
            d.line([(x, 51), (x + 6, 51)], fill=rgb('fde38a'))
            d.point((x + 2, 53), fill=rgb('c98f1c')); d.point((x + 5, 52), fill=rgb('c98f1c'))
            d.line([(x + 7, 52), (x + 8, 52)], fill=GREEN_HI)
        for sx, sy in ((24, 47), (33, 45), (42, 48), (50, 46)):   # smoke
            d.point((sx, sy), fill=WHITE); d.point((sx + 1, sy - 2), fill=SNOW_LO)
        d.rectangle([66, 52, 80, 61], fill=CREAM)                 # a tub of butter
        d.rectangle([66, 52, 80, 54], fill=AMBER)
    else:
        d.rectangle([14, 44, 34, 61], fill=STONE)                 # the urn
        d.rectangle([14, 44, 18, 61], fill=WHITE); d.rectangle([29, 45, 34, 61], fill=STONE_LO)
        d.rectangle([12, 42, 36, 45], fill=STONE_DK)
        d.rectangle([22, 54, 26, 57], fill=RED)
        for sx, sy in ((19, 39), (24, 37), (29, 40), (25, 34)):   # steam
            d.point((sx, sy), fill=WHITE)
        for k, x in enumerate(range(42, 82, 8)):                  # paper cups in a row
            d.rectangle([x, 55, x + 4, 61], fill=WHITE)
            d.line([(x, 57), (x + 4, 57)], fill=(RED, rgb('3a5fb0'))[k % 2])
            d.point((x + 2, 52), fill=WHITE)
    # ---- the counter's cloth, striped, to the ground -------------------------------
    d.rectangle([8, 67, 87, 90], fill=WHITE)
    for x in range(8, 88):
        if (x // 5) % 2:
            d.line([(x, 67), (x, 90)], fill=cloth)
    d.line([(8, 67), (87, 67)], fill=WOOD_DK)
    d.rectangle([8, 88, 87, 90], fill=STONE_LO)
    d.rectangle([70, 67, 87, 90], fill=CREAM_DK if kind == 'corn' else NAVY)   # the shaded end
    for x in range(70, 88):
        if (x // 5) % 2 == 0:
            d.line([(x, 68), (x, 87)], fill=SNOW_LO)
    drift(d, 2, 22, 93, 5, seed=3 if kind == 'corn' else 6); drift(d, 72, 94, 93, 4, seed=5)
    return odori_finish(im)


# ==============================================================================
# Streetcar
# ==============================================================================
def streetcar():
    im, d = canvas(5, 3)                 # 160 x 96
    ST, CR, BR, CU = S_STONE, S_CREAM, S_BRICK, S_COPPER
    # ---- the pantograph ------------------------------------------------------------
    d.rectangle([66, 12, 94, 13], fill=ST[5]); d.rectangle([66, 12, 94, 12], fill=ST[4])
    for t in range(19):
        d.point((70 + t, 14 + t), fill=ST[6]); d.point((90 - t, 14 + t), fill=ST[5])
    d.rectangle([68, 33, 92, 35], fill=ST[4]); d.rectangle([68, 33, 92, 33], fill=ST[3])
    # ---- the body: cream over green, rounded ends ----------------------------------
    inset = dict(zip(range(36, 43), (5, 3, 2, 1, 1, 0, 0)))
    inset.update(zip(range(81, 87), (0, 0, 1, 1, 2, 3)))
    for y in range(36, 87):
        if y <= 63:
            c = CR[2] if y >= 62 else CR[1]
        else:
            c = {64: CU[1], 65: CU[2], 66: S_WHITE, 67: S_WHITE, 68: CU[5]}.get(
                y, CU[2] if y <= 75 else (CU[3] if y <= 79 else CU[5]))
        i = inset.get(y, 0)
        d.rectangle([3 + i, y, 156 - i, y], fill=c)
    for y in range(43, 81):                                       # the far end, turned from the light
        d.rectangle([150, y, 156, y], fill=CR[2] if y <= 63 else (ST[1] if y in (66, 67) else CU[5]))
    d.rectangle([3, 43, 3, 63], fill=S_WHITE)                     # the lit end
    # the roof
    for k, y in enumerate(range(34, 43)):
        i = (4, 2, 1, 1, 0, 0, 0, 0, 0)[k]
        d.rectangle([5 + i, y, 154 - i, y], fill=ST[4] if y >= 41 else ST[3])
    d.rectangle([9, 34, 150, 34], fill=ST[1]); d.rectangle([5, 42, 154, 42], fill=ST[5])
    for x in range(14, 150, 8):
        d.rectangle([x, 36, x, 40], fill=ST[4])
    box(d, 30, 30, 60, 34, (ST[2], ST[4], ST[5])); box(d, 100, 30, 130, 34, (ST[2], ST[4], ST[5]))   # roof boxes
    snow_cap(d, 30, 60, 27, 3, seed=1); snow_cap(d, 100, 130, 27, 3, seed=5)
    snow_cap(d, 8, 28, 31, 3, seed=2); snow_cap(d, 132, 151, 31, 3, seed=6)
    # ---- windows and the two folding doors ------------------------------------------
    for x in (30, 48, 66, 84, 102, 120):
        d.rectangle([x, 46, x + 14, 61], fill=NAVY)
        dark_pane(d, x + 1, 47, x + 13, 60, step=8)
        d.rectangle([x + 1, 52, x + 13, 52], fill=NAVY)
        d.rectangle([x, 62, x + 14, 62], fill=CR[3])
    for x in (14, 138):
        d.rectangle([x, 45, x + 11, 82], fill=CU[5])
        dark_pane(d, x + 1, 47, x + 5, 66, step=7); dark_pane(d, x + 7, 47, x + 10, 66, step=7)
        d.rectangle([x + 1, 69, x + 10, 81], fill=CU[3]); d.rectangle([x + 1, 69, x + 10, 69], fill=CU[2])
        d.rectangle([x + 6, 69, x + 6, 81], fill=CU[5]); d.rectangle([x + 1, 81, x + 10, 81], fill=CU[5])
    dark_pane(d, 5, 47, 10, 61, step=7)                           # the cab windows
    d.rectangle([150, 47, 154, 61], fill=S_GLASS_LO)
    d.rectangle([58, 43, 101, 45], fill=rgb('191c2a'))            # the destination blind
    for x in range(66, 94, 3):
        d.point((x, 44), fill=S_GOLD[1])
    d.rectangle([4, 72, 6, 75], fill=S_GOLD[1]); d.point((4, 72), fill=S_GOLD[0])            # lamps
    d.rectangle([4, 75, 6, 75], fill=S_GOLD[2])
    d.rectangle([154, 72, 155, 75], fill=BR[1]); d.rectangle([154, 75, 155, 75], fill=BR[3])
    disc(d, 160, 152, 14, S_WHITE)                                # the pioneers' red star on the side
    disc(d, 160, 152, 14, ST[1], test=lambda u, v: u + v >= 12)
    s_star(d, 160, 152, 5, BR[1], BR[3])
    # ---- skirts, bogies, the fender -------------------------------------------------
    d.rectangle([10, 86, 149, 89], fill=S_DARK)
    for x in (22, 40, 112, 130):
        disc(d, 2 * x + 10, 178, 10, ST[6])
        disc(d, 2 * x + 10, 178, 10, S_DARK, test=lambda u, v: u + v >= 6)
        disc(d, 2 * x + 10, 178, 4, ST[4])
    d.rectangle([20, 88, 52, 89], fill=ST[6]); d.rectangle([110, 88, 142, 89], fill=ST[6])
    d.rectangle([1, 84, 8, 86], fill=ST[4]); d.rectangle([1, 84, 8, 84], fill=ST[2])
    d.rectangle([151, 84, 158, 86], fill=ST[6])
    return s_finish(im)


# ==============================================================================
# Ground
# ==============================================================================
ROLES = ('center', 'edge-n', 'edge-s', 'edge-e', 'edge-w',
         'corner-ne', 'corner-nw', 'corner-se', 'corner-sw')


def arcade_brick(role):
    """Basket-weave brick paving; a stone kerb on the sides the role names."""
    im = Image.new('RGBA', (32, 32), CLEAR)
    px = im.load()
    tones = (T_BRICK[1], T_BRICK[1], T_BRICK[2], T_BRICK[3], T_BRICK[2])
    for y in range(32):
        for x in range(32):
            bx, by = x // 8, y // 8
            horiz = (bx + by) % 2 == 0
            if horiz:
                half = (y % 8) // 4
                joint = (y % 4 == 3) or (x % 8 == 7)
            else:
                half = (x % 8) // 4
                joint = (x % 4 == 3) or (y % 8 == 7)
            if joint:
                c = T_BRICK[4]
            else:
                c = tones[(bx * 3 + by * 5 + half * 2) % 5]
                lead = (y % 4 == 0) if horiz else (x % 4 == 0)
                if lead and (bx + by * 2 + half) % 3 == 0:
                    c = T_BRICK[0]
            px[x, y] = c
    d = ImageDraw.Draw(im)
    side = {'n': 'n' in role.split('-')[-1] and role != 'center', 's': False, 'e': False, 'w': False}
    tail = role.split('-')[-1] if role != 'center' else ''
    for s in 'nsew':
        side[s] = s in tail
    kerb = {'n': [0, 0, 31, 2], 's': [0, 29, 31, 31], 'w': [0, 0, 2, 31], 'e': [29, 0, 31, 31]}
    for s in 'nsew':
        if not side[s]:
            continue
        x0, y0, x1, y1 = kerb[s]
        d.rectangle([x0, y0, x1, y1], fill=STONE)
        if s in 'ns':
            for x in range(0, 32, 8):
                d.line([(x + (4 if s == 's' else 0), y0), (x + (4 if s == 's' else 0), y1)], fill=STONE_LO)
            d.line([(0, y0 if s == 'n' else y1), (31, y0 if s == 'n' else y1)], fill=STONE_DK)
            d.line([(0, y1 if s == 'n' else y0), (31, y1 if s == 'n' else y0)], fill=T_STEEL[0] if s == 'n' else STONE_LO)
        else:
            for y in range(0, 32, 8):
                d.line([(x0, y + (4 if s == 'e' else 0)), (x1, y + (4 if s == 'e' else 0))], fill=STONE_LO)
            d.line([(x0 if s == 'w' else x1, 0), (x0 if s == 'w' else x1, 31)], fill=STONE_DK)
            d.line([(x1 if s == 'w' else x0, 0), (x1 if s == 'w' else x0, 31)], fill=T_STEEL[0] if s == 'w' else STONE_LO)
    return im


# The house look for the station front, the Akarenga, the konbini and the streetcar: the pack's colours, light to dark
S_WHITE = rgb('fafcfd')
S_STONE = [rgb(c) for c in ('fafcfd', 'd1e2eb', 'bcc7cc', '94a2a8', '848295', '575f79', '47485d')]
S_CREAM = [rgb(c) for c in ('fafcfd', 'e4cecc', 'be9e8c', '8e7366')]
S_BRICK = [rgb(c) for c in ('e78d7b', 'd16b56', 'c66347', 'aa4d31', '904a37', '8a3a22')]
S_SLATE = [rgb(c) for c in ('698592', '5b6c79', '444f5e', '434857', '2e4040')]
S_COPPER = [rgb(c) for c in ('93c297', '6c8e7f', '508582', '506b6b', '4a6262', '395050', '2e4040')]
S_BLUE = [rgb(c) for c in ('7db9fa', '588cc6', '425faa', '314b8e', '172459')]
S_GOLD = [rgb(c) for c in ('f3d890', 'c6a663', 'a7843b')]
S_WOOD = [rgb(c) for c in ('bb8971', '86624f', '594b45')]
S_ORANGE = [rgb(c) for c in ('f6a583', 'ce6a42', 'aa4d31')]
S_GLASS, S_GLASS_LO, S_GLARE, S_BAR, S_SHELF = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396'), rgb('444679'), rgb('8689a6')
S_DARK = rgb('2a2636')
S_GOODS = [rgb(c) for c in ('e78d7b', '588cc6', 'fafcfd', '508582', 'aa4d31', 'c6a663')]
# used once, literally: 'dae2e4' (fascia in shade), 'a4b0b5' (the konbini's riser and step), '191c2a' (the tram's blind)


def box(d, x0, y0, x1, y1, tones):
    """A face lit from the upper left: tones (hi, base, lo) - base, its top row and left column hi,
    its bottom row and right column lo."""
    hi, base, lo = tones
    d.rectangle([x0, y0, x1, y1], fill=base)
    d.rectangle([x0, y0, x1, y0], fill=hi); d.rectangle([x0, y0, x0, y1], fill=hi)
    d.rectangle([x0, y1, x1, y1], fill=lo); d.rectangle([x1, y0, x1, y1], fill=lo)


def s_brick(d, x0, y0, x1, y1, shade=False):
    """brick()'s running bond in the pack's reds; `shade` for a face turned from the light."""
    base, hi, lo, dk = ((S_BRICK[3], S_BRICK[3], S_BRICK[5], S_BRICK[4]) if shade
                        else (S_BRICK[2], S_BRICK[1], S_BRICK[3], S_BRICK[3]))
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        for x in range(x0, x1 + 1):
            if (y - y0) % 3 == 2 or (x + course * 4) % 8 == 0:
                c = lo
            else:
                k = ((x + course * 4) // 8 * 7 + course * 13) % 11
                c = hi if k == 0 else (dk if k == 5 else base)
            d.point((x, y), fill=c)


def curtain(d, x0, y0, x1, y1, cw, ch, step=24):
    """A wall of dark glass: one slanted glare across all of it, three pixels wide every `step`,
    then the bars of its grid."""
    d.rectangle([x0, y0, x1, y1], fill=S_GLASS)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            k = (x - x0 + y1 - y) % step            # runs up to the right
            if k < 3:
                d.point((x, y), fill=S_GLARE)
            elif k == 6:
                d.point((x, y), fill=S_BAR)
    for y in range(y0, y1 + 1, ch):
        d.rectangle([x0, y, x1, y], fill=S_BAR)
        if y + 1 <= y1:
            d.rectangle([x0, y + 1, x1, y + 1], fill=S_GLASS_LO)
    for x in range(x0, x1 + 1, cw):
        d.rectangle([x, y0, x, y1], fill=S_BAR)
    d.rectangle([x1, y0, x1, y1], fill=S_BAR); d.rectangle([x0, y1, x1, y1], fill=S_BAR)


def disc(d, cx2, cy2, r2, colour, test=None):
    """A filled circle by integer test, in doubled coordinates: centre (cx2/2, cy2/2), radius r2/2;
    `test(u, v)` keeps a part of it (a shaded crescent)."""
    for y in range((cy2 - r2) // 2 - 1, (cy2 + r2) // 2 + 2):
        for x in range((cx2 - r2) // 2 - 1, (cx2 + r2) // 2 + 2):
            u, v = 2 * x + 1 - cx2, 2 * y + 1 - cy2
            if u * u + v * v <= r2 * r2 and (test is None or test(u, v)):
                d.point((x, y), fill=colour)


def s_star(d, cx2, cy2, r, fill, lo, edge=None):
    """A five-pointed star by integer test (no polygon), centre (cx2/2, cy2/2): the half turned from
    the light in `lo`, its rim in `edge` if one is given."""
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = 2 * r if k % 2 == 0 else 2 * r * 0.42
        pts.append((round(cx2 + rr * math.cos(a)), round(cy2 + rr * math.sin(a))))
    inside = set()
    for y in range((cy2 - 2 * r) // 2 - 1, (cy2 + 2 * r) // 2 + 2):
        for x in range((cx2 - 2 * r) // 2 - 1, (cx2 + 2 * r) // 2 + 2):
            px, py, n = 2 * x + 1, 2 * y + 1, 0
            for i in range(10):
                (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 10]
                if (ay > py) != (by > py) and ((px - ax) * (by - ay) < (py - ay) * (bx - ax)) == (by > ay):
                    n += 1
            if n % 2:
                inside.add((x, y))
    for x, y in sorted(inside):
        c = lo if 2 * x + 1 - cx2 + 2 * y + 1 - cy2 > 0 else fill
        if edge and any(q not in inside for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            c = edge
        d.point((x, y), fill=c)


def s_door(d, x0, y0, x1, y1):
    """One sliding leaf: a steel frame, blue glass with a streak of light, a dark head, a kick rail."""
    d.rectangle([x0, y0, x1, y1], fill=S_STONE[3])
    d.rectangle([x0, y0, x0, y1], fill=S_STONE[1])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 3], fill=S_BLUE[2])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 2], fill=S_GLASS)
    for t in range(y1 - 5 - (y0 + 3) + 1):
        x, y = x0 + 2 + t // 3, y1 - 5 - t
        if x <= x1 - 3:
            d.point((x, y), fill=S_BLUE[1]); d.point((x + 1, y), fill=S_BLUE[0])
    d.rectangle([x0 + 1, y1 - 2, x1 - 1, y1], fill=S_STONE[5])


def shop_window(d, x0, y0, x1, y1, shelves, step=11, seed=0):
    """Dark glass in a navy frame, goods on shelves showing through, the glare over them."""
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=NAVY)
    d.rectangle([x0, y0, x1, y1], fill=S_GLASS)
    for row, sy in enumerate(shelves):
        d.rectangle([x0 + 1, sy, x1 - 1, sy], fill=S_SHELF)
        for n, x in enumerate(range(x0 + 2, x1 - 1, 3)):
            d.rectangle([x, sy - 4 + (n + row + seed) % 2, x + 1, sy - 1],
                        fill=S_GOODS[(n * 3 + row * 5 + seed) % len(S_GOODS)])
    for k in range(-(y1 - y0), x1 - x0 + 1, step):
        for t in range(y1 - y0 + 1):
            x, y = x0 + k + t, y1 - t
            if x0 <= x <= x1:
                d.point((x, y), fill=S_GLARE)
                if x + 1 <= x1:
                    d.point((x + 1, y), fill=S_GLASS_LO)
    d.rectangle([x0, y0, x1, y0 + 1], fill=S_GLASS_LO)


def slate(d, rows, shade=False):
    """tiles() in the pack's slate; `shade` for a slope turned from the light."""
    a, b = (S_SLATE[3], S_SLATE[4]) if shade else (S_SLATE[1], S_SLATE[2])
    tiles(d, rows, a, b, step=3)


def s_finish(im):
    """The snow shaded onto the pack's blues, then the ink silhouette."""
    form(im, O_SNOW, O_SNOW_OLD); outline(im)
    return im


# ==============================================================================
# Station front (second pass): the station itself, the red-brick Akarenga, a konbini
# ==============================================================================
def station_front():
    im, d = canvas(10, 7)                # 320 x 224
    cx = 160
    ST = S_STONE
    # ---- the tower behind the east wing (a stub of it: the rest is off the top) --
    d.rectangle([222, 16, 291, 110], fill=ST[2])
    d.rectangle([222, 16, 222, 110], fill=ST[0])
    d.rectangle([284, 17, 291, 110], fill=ST[4])
    curtain(d, 227, 22, 281, 108, cw=6, ch=10, step=20)
    for x in (238, 250, 262, 274):                                # stone fins up the glass
        d.rectangle([x, 22, x, 108], fill=ST[2]); d.rectangle([x + 1, 22, x + 1, 108], fill=ST[4])
    d.rectangle([220, 12, 293, 17], fill=ST[1])                   # its crown
    d.rectangle([220, 12, 293, 12], fill=ST[0]); d.rectangle([220, 17, 293, 17], fill=ST[4])
    d.rectangle([286, 13, 293, 16], fill=ST[3])
    d.rectangle([256, 2, 257, 11], fill=ST[6])                    # a mast
    d.rectangle([256, 1, 257, 1], fill=S_BRICK[1])
    snow_cap(d, 220, 293, 8, 4, seed=5)
    # ---- the two stone wings ------------------------------------------------------
    d.rectangle([6, 100, 313, 218], fill=ST[2])
    courses = range(104, 170, 11)
    for y in courses:                                             # the cladding's courses
        d.rectangle([6, y, 313, y], fill=ST[3])
    for x in range(6, 314, 20):
        d.rectangle([x, 100, x, 170], fill=ST[3])
    d.rectangle([4, 96, 315, 100], fill=ST[1])                    # the parapet
    d.rectangle([4, 96, 315, 96], fill=ST[0]); d.rectangle([4, 100, 315, 100], fill=ST[4])
    d.rectangle([308, 97, 315, 99], fill=ST[3])
    d.rectangle([306, 101, 313, 218], fill=ST[4])                 # the shaded east end
    for y in courses:
        d.rectangle([306, y, 313, y], fill=ST[5])
    d.rectangle([6, 101, 305, 101], fill=ST[3])                   # the parapet's shadow
    for x0, x1 in ((14, 103), (216, 301)):                        # three ribbons of windows a side
        for y0 in (106, 128, 150):
            d.rectangle([x0 - 1, y0 - 1, x1 + 1, y0 + 14], fill=ST[6])
            dark_pane(d, x0, y0, x1, y0 + 13, step=12)
            for x in range(x0 + 8, x1, 9):
                d.rectangle([x, y0, x, y0 + 13], fill=ST[4])
            d.rectangle([x0 - 1, y0 + 15, x1 + 1, y0 + 15], fill=ST[1])
            d.rectangle([x0 - 1, y0 + 16, x1 + 1, y0 + 16], fill=ST[4])
    # ---- the glazed hall, four storeys of glass, with the star clock --------------
    d.rectangle([110, 44, 209, 218], fill=ST[2])
    d.rectangle([110, 44, 114, 218], fill=ST[1])                  # lit pier
    d.rectangle([110, 44, 110, 218], fill=ST[0])
    d.rectangle([205, 49, 209, 218], fill=ST[4])                  # shaded pier
    d.rectangle([110, 44, 209, 48], fill=ST[1])
    d.rectangle([110, 44, 209, 44], fill=ST[0]); d.rectangle([115, 48, 204, 48], fill=ST[4])
    curtain(d, 115, 49, 204, 170, cw=9, ch=10, step=28)
    disc(d, 2 * cx, 161, 56, INK)                                 # the clock: a navy ring,
    disc(d, 2 * cx, 161, 52, NAVY)                                # a white dial, the blue
    disc(d, 2 * cx, 161, 52, S_BLUE[3], test=lambda u, v: u + v < -24)       # star at its centre
    disc(d, 2 * cx, 161, 44, ST[1])
    disc(d, 2 * cx, 161, 42, S_WHITE)
    disc(d, 2 * cx, 161, 42, ST[1], test=lambda u, v: u + v > 34)
    s_star(d, 2 * cx, 161, 15, S_BLUE[1], S_BLUE[2], edge=S_BLUE[3])
    for h, (hx, hy) in enumerate(((160, 62), (169, 64), (176, 71), (178, 80), (176, 90), (169, 97),
                                  (160, 100), (150, 97), (143, 90), (140, 80), (143, 71), (150, 64))):
        e = h % 3 == 0
        d.rectangle([hx, hy, hx + e, hy + e], fill=NAVY)
    for t in range(10):                                           # ten past ten
        d.rectangle([cx - t, 80 - t * 7 // 9, cx - t + 1, 80 - t * 7 // 9], fill=INK)
    for t in range(17):
        d.point((cx + t * 6 // 16, 80 - t), fill=INK)
    d.rectangle([cx - 1, 79, cx, 80], fill=S_GOLD[1])
    d.rectangle([116, 116, 203, 137], fill=INK)                   # the name board
    d.rectangle([117, 117, 202, 136], fill=NAVY)
    d.rectangle([117, 117, 202, 117], fill=S_BLUE[3]); d.rectangle([117, 117, 117, 136], fill=S_BLUE[3])
    x = cx - 71 // 2
    for i, ch in enumerate('SAPPORO'):
        hl.text(im, x + i * 11 + (5 - hl.text_size(ch)[0]) // 2, 122, ch, S_WHITE, shadow=INK)
    d.rectangle([124, 133, 195, 133], fill=S_GOLD[1])
    # ---- the long canopy, snow lying on it ----------------------------------------
    d.rectangle([0, 172, 319, 178], fill=ST[3])
    d.rectangle([0, 172, 319, 172], fill=ST[1]); d.rectangle([0, 177, 319, 178], fill=ST[5])
    snow_cap(d, 0, 319, 168, 4, seed=7)
    # ---- the ground floor behind it: shop windows, four doors in the middle ------
    d.rectangle([6, 179, 313, 218], fill=ST[4])
    d.rectangle([6, 179, 313, 182], fill=ST[6])                   # the canopy's shadow
    d.rectangle([6, 183, 313, 183], fill=ST[5])
    for i, x in enumerate(range(16, 296, 22)):
        if 120 <= x + 9 <= 200:
            continue
        shop_window(d, x, 186, x + 17, 205, shelves=(197, 204) if i % 3 != 1 else (), step=9, seed=i)
        d.rectangle([x + 8, 186, x + 8, 205], fill=NAVY)
        d.rectangle([x - 1, 207, x + 18, 213], fill=ST[3])
        d.rectangle([x - 1, 207, x + 18, 207], fill=ST[1]); d.rectangle([x - 1, 213, x + 18, 213], fill=ST[5])
    d.rectangle([129, 183, 191, 218], fill=NAVY)                  # the doors (cells 4,6 and 5,6)
    d.rectangle([130, 184, 190, 187], fill=ST[5])
    for x in (131, 146, 161, 176):
        s_door(d, x, 188, x + 6, 218); s_door(d, x + 7, 188, x + 13, 218)
        d.rectangle([x + 5, 201, x + 5, 205], fill=ST[0]); d.rectangle([x + 8, 201, x + 8, 205], fill=ST[0])
    for x in (10, 54, 98, 124, 193, 219, 263, 307):               # the canopy's columns
        d.rectangle([x, 179, x, 218], fill=ST[1])
        d.rectangle([x + 1, 179, x + 1, 218], fill=ST[2])
        d.rectangle([x + 2, 179, x + 2, 218], fill=ST[5])
    d.rectangle([4, 218, 315, 222], fill=ST[3])
    d.rectangle([4, 218, 315, 218], fill=ST[1]); d.rectangle([4, 222, 315, 222], fill=ST[5])
    # ---- snow on the roofs ----------------------------------------------------------
    snow_cap(d, 4, 109, 92, 4, seed=1); snow_cap(d, 210, 315, 92, 4, seed=2)
    snow_cap(d, 110, 209, 40, 4, seed=3)
    drift(d, 3, 30, 222, 5, seed=1); drift(d, 288, 317, 222, 5, seed=4)
    return s_finish(im)


SLATE, SLATE_LO = rgb('5f6a80'), rgb('434b60')


def arched(d, x, y0, y1, w=9):
    """A tall round-headed window in a white stone surround: dark glass, a glare, white sash bars."""
    def inset(r, w_):
        dy = w_ - 1 - 2 * r
        return (w_ - math.isqrt(w_ * w_ - dy * dy)) // 2 if dy > 0 else 0
    for r in range(y1 - y0 + 3):                    # the surround, one pixel outside the glass
        y, i = y0 - 1 + r, inset(r, w + 2)
        d.rectangle([x - 1 + i, y, x + w - i, y], fill=S_CREAM[1])
        d.point((x - 1 + i, y), fill=S_CREAM[0]); d.point((x + w - i, y), fill=S_CREAM[2])
    for r in range(y1 - y0 + 1):
        y, i = y0 + r, inset(r, w)
        for gx in range(x + i, x + w - i):
            k = (gx - x + y1 - y) % 9
            d.point((gx, y), fill=S_GLARE if k == 4 else (S_GLASS_LO if r < 2 or k == 5 else S_GLASS))
    d.rectangle([x + w // 2, y0 + 1, x + w // 2, y1], fill=S_CREAM[1])
    d.rectangle([x, y0 + w // 2 + 4, x + w - 1, y0 + w // 2 + 4], fill=S_CREAM[1])
    d.rectangle([x - 1, y1 + 1, x + w, y1 + 1], fill=S_CREAM[0])       # the sill
    d.rectangle([x - 1, y1 + 2, x + w, y1 + 2], fill=S_BRICK[5])       # and its shadow


def pioneer_star(d, cx, cy, r=5):
    """Hokkaido's red pioneer star on a white roundel (as on the Clock Tower's gable)."""
    disc(d, 2 * cx + 1, 2 * cy + 1, 2 * r + 5, S_WHITE)
    disc(d, 2 * cx + 1, 2 * cy + 1, 2 * r + 5, S_STONE[1], test=lambda u, v: u + v >= 2 * r + 4)
    s_star(d, 2 * cx + 1, 2 * cy + 1, r, S_BRICK[1], S_BRICK[3])


def arch_rows(d, x0, y0, w, fill):
    """The round head of an opening w wide, its top row at y0: one row per call to `fill(x, y)`
    for every pixel in it."""
    for r in range(w // 2):
        dy = w - 1 - 2 * r
        i = (w - math.isqrt(w * w - dy * dy)) // 2
        for x in range(x0 + i, x0 + w - i):
            fill(x, y0 + r)


def akarenga():
    """The Former Hokkaido Government Office: red brick, a slate roof, the
    green copper dome on its octagonal drum, red stars."""
    im, d = canvas(7, 6)                 # 224 x 192
    cx = 112
    ST, CR, BR, CU = S_STONE, S_CREAM, S_BRICK, S_COPPER
    # ---- the dome on its drum, behind the centre gable ---------------------------
    s_brick(d, 96, 46, 127, 74)
    s_brick(d, 118, 46, 127, 74, shade=True)
    d.rectangle([96, 46, 96, 74], fill=BR[1]); d.rectangle([96, 47, 127, 47], fill=BR[5])
    for x in (100, 108, 116):
        d.rectangle([x, 54, x + 4, 66], fill=CR[1]); d.rectangle([x + 4, 54, x + 4, 66], fill=CR[2])
        d.rectangle([x + 1, 55, x + 3, 65], fill=S_GLASS); d.rectangle([x + 1, 55, x + 3, 56], fill=S_GLASS_LO)
        for p in ((x + 1, 62), (x + 2, 61), (x + 3, 60)):
            d.point(p, fill=S_GLARE)
    d.rectangle([93, 43, 130, 46], fill=CR[1]); d.rectangle([93, 43, 130, 43], fill=CR[0])
    d.rectangle([93, 46, 130, 46], fill=CR[2]); d.rectangle([124, 44, 130, 45], fill=CR[2])
    half = lambda y: math.isqrt(1225 * (900 - (43 - y) ** 2)) // 60          # the dome's half width on row y
    for y in range(13, 43):                                       # copper gores, ribs between them
        hw = half(y)
        if not hw:
            continue
        xa, prev = cx - hw, None
        for x in range(xa, cx + hw):
            gi = (x - xa) * 5 // (2 * hw)
            if prev is not None and gi != prev:
                c = CU[0] if gi <= 2 else CU[6]
            else:
                c = CU[min(6, 2 + gi)] if y >= 40 else CU[1 + gi]
            d.point((x, y), fill=c)
            prev = gi
    d.rectangle([107, 8, 116, 15], fill=CR[1]); d.rectangle([107, 8, 107, 15], fill=CR[0])   # the lantern
    d.rectangle([113, 8, 116, 15], fill=CR[2])
    d.rectangle([109, 10, 110, 14], fill=S_GLASS)
    d.rectangle([105, 6, 118, 8], fill=CU[3])
    d.rectangle([105, 6, 118, 6], fill=CU[1]); d.rectangle([105, 8, 118, 8], fill=CU[5])
    d.rectangle([111, 0, 112, 5], fill=ST[6])
    for x in range(99, 125):                                      # snow lying on the dome's crown
        top = next(y for y in range(13, 43) if cx - half(y) <= x < cx + half(y))
        if x not in range(105, 119):
            d.rectangle([x, top, x, top + 2 + (x % 3 == 0)], fill=SNOW)
    snow_cap(d, 105, 118, 4, 2, seed=2)
    # ---- the slate roof, two ventilator turrets, snow ------------------------------
    rows = [(y, 8 + (97 - y) // 2, 215 - (97 - y) // 2) for y in range(78, 98)]
    slate(d, rows)
    for y, a, b in rows:                                          # lit at the west end, shaded at the east
        d.rectangle([a, y, a + 1, y], fill=S_SLATE[0])
        d.rectangle([b - 9, y, b, y], fill=S_SLATE[4] if y % 3 == 2 else S_SLATE[3])
    snow_cap(d, 42, 82, 93, 2, seed=6); snow_cap(d, 142, 182, 93, 2, seed=8)    # snow caught at the eaves
    for x in (52, 160):
        s_brick(d, x, 64, x + 11, 80); s_brick(d, x + 8, 64, x + 11, 80, shade=True)
        d.rectangle([x, 64, x, 80], fill=BR[1])
        d.rectangle([x + 3, 68, x + 6, 76], fill=S_GLASS); d.rectangle([x + 3, 68, x + 6, 69], fill=S_GLASS_LO)
        d.rectangle([x + 3, 72, x + 6, 72], fill=S_BAR)
        d.rectangle([x - 2, 61, x + 13, 64], fill=CU[3])
        d.rectangle([x - 2, 61, x + 13, 61], fill=CU[1]); d.rectangle([x - 2, 64, x + 13, 64], fill=CU[5])
        d.rectangle([x + 10, 62, x + 13, 63], fill=CU[4])
        snow_cap(d, x - 2, x + 13, 58, 2, seed=x)
    snow_cap(d, 18, 205, 74, 4, seed=3)
    # ---- the brick front: two storeys of arched windows over a stone basement -----
    s_brick(d, 8, 98, 215, 183)
    s_brick(d, 208, 98, 215, 183, shade=True)
    d.rectangle([8, 100, 207, 100], fill=BR[4])                   # the cornice's shadow
    d.rectangle([6, 96, 217, 99], fill=CR[1])
    d.rectangle([6, 96, 217, 96], fill=CR[0]); d.rectangle([6, 99, 217, 99], fill=CR[2])
    d.rectangle([8, 137, 215, 138], fill=CR[1]); d.rectangle([8, 137, 215, 137], fill=CR[0])     # string course
    d.rectangle([208, 137, 215, 138], fill=CR[2]); d.rectangle([8, 139, 215, 139], fill=BR[5])
    d.rectangle([8, 172, 215, 183], fill=ST[2])
    d.rectangle([8, 172, 215, 172], fill=ST[0])
    for x in range(14, 214, 12):
        d.rectangle([x, 173, x, 183], fill=ST[3])
    d.rectangle([8, 178, 215, 178], fill=ST[3])
    d.rectangle([8, 183, 215, 183], fill=ST[4]); d.rectangle([208, 173, 215, 183], fill=ST[4])
    for x in (13, 27, 46, 60, 74, 141, 155, 169, 188, 202):
        arched(d, x, 106, 128)
        arched(d, x, 145, 166)
    for x0, x1 in ((8, 40), (183, 215), (86, 137)):               # stone quoins: end pavilions, centre bay
        for y in range(101, 172, 6):
            d.rectangle([x0, y, x0 + 2, y + 2], fill=CR[1]); d.rectangle([x0, y + 2, x0 + 2, y + 2], fill=CR[2])
            hi, lo = (CR[2], CR[3]) if x1 == 215 else (CR[1], CR[2])
            d.rectangle([x1 - 2, y, x1, y + 2], fill=hi); d.rectangle([x1 - 2, y + 2, x1, y + 2], fill=lo)
    # ---- end pavilions under their own steep roofs ----------------------------------
    for px0 in (8, 183):
        pc = px0 + 16
        rows = [(y, pc - (y - 60) * 18 // 37, pc + (y - 60) * 18 // 37) for y in range(60, 98)]
        slate(d, rows)
        slate(d, [(y, pc + 1, b) for y, a, b in rows if b > pc], shade=True)
        for y, a, b in rows:
            d.rectangle([a, y, a + 1, y], fill=SNOW)              # snow on the lit slope
            if y < 72:
                d.rectangle([a, y, pc, y], fill=SNOW)
        d.rectangle([pc, 52, pc + 1, 60], fill=ST[6])
        d.rectangle([px0 - 2, 96, px0 + 34, 99], fill=CR[1])
        d.rectangle([px0 - 2, 96, px0 + 34, 96], fill=CR[0]); d.rectangle([px0 - 2, 99, px0 + 34, 99], fill=CR[2])
    # ---- the centre bay: a brick gable with the star, the porch and its steps -----
    for y in range(64, 97):
        w = (y - 64) * 27 // 32
        course = (y - 64) // 3
        for x in range(cx - w, cx + w):
            joint = (y - 64) % 3 == 2 or (x + course * 4) % 8 == 0
            if x >= cx + w // 2:
                c = BR[5] if joint else BR[3]
            else:
                c = BR[3] if joint else BR[2]
            d.point((x, y), fill=c)
        d.rectangle([cx - w - 2, y, cx - w, y], fill=CR[1]); d.point((cx - w - 2, y), fill=CR[0])
        d.rectangle([cx + w - 1, y, cx + w + 1, y], fill=CR[2])
    for x in range(cx - 27, cx + 28):                             # snow on the gable's rakes
        y = 64 + abs(x - cx) * 32 // 27
        if abs(x - cx) > 2:
            d.rectangle([x, y - 3, x, y - 1], fill=SNOW)
    d.rectangle([cx - 3, 58, cx + 2, 66], fill=CR[1]); d.rectangle([cx + 1, 58, cx + 2, 66], fill=CR[2])
    snow_cap(d, cx - 3, cx + 2, 55, 2, seed=1)
    pioneer_star(d, cx, 83, 6)
    d.rectangle([86, 96, 137, 99], fill=CR[1])
    d.rectangle([86, 96, 137, 96], fill=CR[0]); d.rectangle([86, 99, 137, 99], fill=CR[2])
    arched(d, 92, 106, 128); arched(d, 123, 106, 128)
    arched(d, 107, 104, 128, w=11)
    d.rectangle([94, 142, 129, 183], fill=CR[1])                  # the stone porch
    d.rectangle([94, 142, 94, 183], fill=CR[0]); d.rectangle([124, 143, 129, 183], fill=CR[2])
    d.rectangle([91, 139, 132, 142], fill=CR[1])
    d.rectangle([91, 139, 132, 139], fill=CR[0]); d.rectangle([91, 142, 132, 142], fill=CR[2])
    d.rectangle([95, 143, 123, 143], fill=CR[2])
    snow_cap(d, 91, 132, 136, 2, seed=4)
    d.rectangle([100, 157, 123, 183], fill=S_WOOD[2])             # the doors (cell 3,5)
    arch_rows(d, 100, 145, 24, lambda x, y: d.point((x, y), fill=S_WOOD[2]))

    def fan(x, y):
        k = (x - 102 + 156 - y) % 9
        d.point((x, y), fill=S_GLARE if k == 4 else (S_GLASS_LO if y < 149 or k == 5 else S_GLASS))
    arch_rows(d, 102, 147, 20, fan)                               # the fanlight
    d.rectangle([111, 147, 112, 156], fill=S_WOOD[2])
    d.rectangle([105, 150, 105, 156], fill=S_WOOD[2]); d.rectangle([118, 150, 118, 156], fill=S_WOOD[2])
    for x0 in (102, 113):
        d.rectangle([x0, 158, x0 + 8, 183], fill=S_WOOD[1])
        d.rectangle([x0, 158, x0 + 8, 158], fill=S_WOOD[0]); d.rectangle([x0, 158, x0, 183], fill=S_WOOD[0])
        d.rectangle([x0 + 2, 161, x0 + 6, 170], fill=S_GLASS); d.rectangle([x0 + 2, 161, x0 + 6, 161], fill=S_GLASS_LO)
        for p in ((x0 + 3, 168), (x0 + 4, 167), (x0 + 5, 166)):
            d.point(p, fill=S_GLARE)
        d.rectangle([x0 + 2, 174, x0 + 6, 180], fill=S_WOOD[2]); d.rectangle([x0 + 3, 175, x0 + 6, 180], fill=S_WOOD[1])
    d.point((110, 172), fill=S_GOLD[1]); d.point((113, 172), fill=S_GOLD[1])
    for i, y in enumerate((184, 186, 188)):                       # steps
        d.rectangle([92 - i * 2, y, 131 + i * 2, y + 1], fill=ST[1] if i == 0 else ST[2])
        d.rectangle([92 - i * 2, y + 1, 131 + i * 2, y + 1], fill=ST[4])
    for x0, x1 in ((6, 87), (136, 217)):                          # the plinths
        d.rectangle([x0, 184, x1, 189], fill=ST[4])
        d.rectangle([x0, 184, x1, 184], fill=ST[2]); d.rectangle([x0, 189, x1, 189], fill=ST[5])
    drift(d, 4, 30, 190, 5, seed=2); drift(d, 60, 84, 190, 3, seed=5)
    drift(d, 140, 166, 190, 3, seed=7); drift(d, 192, 219, 190, 5, seed=3)
    return s_finish(im)


ORANGE = rgb('f08a3c')


def konbini():
    """A corner-shop front in the house style (drawn when the town's 7-Eleven
    tile was bare line art): the flat roof seen from above, a white fascia with
    an orange and a teal stripe, dark glass with the shelves showing through,
    automatic doors."""
    im, d = canvas(4, 3)                 # 128 x 96
    ST, CR, BR, CU, OR = S_STONE, S_CREAM, S_BRICK, S_COPPER, S_ORANGE
    # ---- the flat roof, seen from above, and the plant on it ----------------------
    d.rectangle([2, 7, 125, 23], fill=ST[3])
    d.rectangle([2, 7, 125, 7], fill=ST[1]); d.rectangle([2, 7, 2, 23], fill=ST[1])
    d.rectangle([5, 10, 122, 20], fill=NAVY)
    d.rectangle([6, 11, 121, 19], fill=S_SLATE[1])
    for n, x in enumerate(range(6, 121, 9)):                      # the membrane's sheets
        d.rectangle([x, 11, x, 19], fill=S_SLATE[2])
        d.rectangle([x + 1, 11, min(x + 8, 121), 11], fill=S_SLATE[0])
        y = 13 + n % 3 * 2
        d.rectangle([x + 1, y, min(x + 8, 121), y], fill=S_SLATE[2])
    d.rectangle([6, 19, 121, 19], fill=S_SLATE[3]); d.rectangle([119, 11, 121, 19], fill=S_SLATE[3])
    d.rectangle([2, 22, 125, 22], fill=ST[4]); d.rectangle([2, 23, 125, 23], fill=ST[5])     # the coping
    d.rectangle([86, 9, 108, 19], fill=INK)                       # the condenser
    d.rectangle([87, 10, 107, 18], fill=ST[3]); d.rectangle([87, 10, 107, 10], fill=ST[1])
    d.rectangle([89, 12, 99, 17], fill=ST[5]); d.rectangle([91, 13, 97, 16], fill=S_DARK)
    d.rectangle([102, 12, 104, 13], fill=S_GLASS); d.rectangle([102, 15, 104, 16], fill=S_GLASS)
    d.rectangle([88, 20, 109, 20], fill=S_SLATE[4])
    snow_cap(d, 86, 108, 6, 3, seed=2)
    snow_cap(d, 2, 80, 4, 4, seed=9); snow_cap(d, 112, 125, 4, 4, seed=4)
    # ---- the fascia ------------------------------------------------------------------
    d.rectangle([4, 24, 123, 91], fill=S_WHITE)
    d.rectangle([4, 24, 123, 24], fill=NAVY)
    d.rectangle([4, 43, 123, 44], fill=rgb('dae2e4'))
    d.rectangle([4, 26, 123, 28], fill=OR[1]); d.rectangle([4, 28, 123, 28], fill=OR[2])
    d.rectangle([4, 40, 123, 42], fill=CU[2]); d.rectangle([4, 42, 123, 42], fill=CU[4])
    d.rectangle([116, 25, 123, 44], fill=ST[1])                   # the end turned from the light
    d.rectangle([116, 26, 123, 28], fill=OR[2]); d.rectangle([116, 40, 123, 42], fill=CU[4])
    w, _ = hl.text_size('コンビニ')
    hl.text(im, 68 - w // 2, 29, 'コンビニ', NAVY)
    d.rectangle([11, 29, 22, 39], fill=NAVY)                      # a plain mark: a snow crystal
    d.rectangle([12, 30, 21, 38], fill=OR[1])
    d.rectangle([12, 30, 21, 30], fill=OR[0]); d.rectangle([12, 38, 21, 38], fill=OR[2])
    d.rectangle([16, 31, 16, 37], fill=S_WHITE); d.rectangle([13, 34, 20, 34], fill=S_WHITE)
    for p in ((14, 32), (19, 32), (14, 36), (19, 36)):
        d.point(p, fill=S_WHITE)
    # ---- the glass front ---------------------------------------------------------------
    d.rectangle([4, 45, 123, 90], fill=CR[1])
    d.rectangle([4, 45, 123, 45], fill=NAVY); d.rectangle([4, 46, 123, 47], fill=CR[2])
    for x0, x1 in ((7, 30), (65, 120)):
        shop_window(d, x0, 48, x1, 84, shelves=(60, 71, 82), step=11, seed=x0)
        for x in range(x0 + 18, x1, 19):
            d.rectangle([x, 48, x, 84], fill=NAVY)
        d.rectangle([x0 - 1, 86, x1 + 1, 90], fill=rgb('a4b0b5'))
        d.rectangle([x0 - 1, 86, x1 + 1, 86], fill=ST[1]); d.rectangle([x0 - 1, 89, x1 + 1, 90], fill=ST[5])
    d.rectangle([68, 50, 80, 60], fill=S_WHITE); d.rectangle([68, 50, 80, 52], fill=BR[1])    # posters on the glass
    d.rectangle([70, 55, 78, 55], fill=ST[4]); d.rectangle([70, 57, 76, 57], fill=ST[4])
    d.rectangle([104, 50, 117, 62], fill=CU[2]); d.rectangle([107, 53, 114, 59], fill=S_WHITE)
    d.rectangle([104, 62, 117, 62], fill=CU[4])
    d.rectangle([4, 45, 5, 90], fill=S_WHITE); d.rectangle([122, 45, 123, 90], fill=ST[1])   # end piers
    d.rectangle([33, 45, 62, 90], fill=NAVY)                      # the doors (cell 1,2)
    d.rectangle([34, 46, 61, 48], fill=OR[1]); d.rectangle([34, 48, 61, 48], fill=OR[2])
    s_door(d, 34, 49, 47, 90); s_door(d, 48, 49, 61, 90)
    d.rectangle([47, 49, 48, 90], fill=INK)
    d.rectangle([45, 66, 46, 71], fill=ST[1]); d.rectangle([49, 66, 50, 71], fill=ST[1])
    d.rectangle([2, 91, 125, 94], fill=rgb('a4b0b5'))             # the step
    d.rectangle([2, 91, 125, 91], fill=ST[1]); d.rectangle([2, 93, 125, 94], fill=ST[5])
    d.rectangle([34, 91, 61, 94], fill=ST[6]); d.rectangle([34, 91, 61, 91], fill=ST[5])     # the door mat
    # a nobori by the door
    d.rectangle([24, 52, 24, 92], fill=ST[2]); d.rectangle([25, 52, 25, 92], fill=ST[5])
    d.rectangle([12, 53, 23, 79], fill=NAVY)
    d.rectangle([13, 54, 23, 78], fill=BR[1]); d.rectangle([13, 54, 13, 78], fill=BR[0])
    d.rectangle([22, 54, 23, 78], fill=BR[3])
    for y in (59, 65, 71):
        d.rectangle([16, y, 20, y + 3], fill=S_WHITE)
    drift(d, 2, 22, 95, 4, seed=3); drift(d, 100, 126, 95, 5, seed=6)
    return s_finish(im)


# ==============================================================================
# Tanukikoji (second pass): what makes the street a covered arcade
# ==============================================================================
def tanuki_rib():
    """One rib of the arcade's roof: the gate's arch without its board - white
    steel, dark glass between the chords, bulbs, three hanging banners. Under the
    roof, so no snow. Walk through the two middle cells."""
    im, d = canvas(4, 3)                 # 128 x 96
    for x in (5, 113):
        post(d, x, 34, 90, 10, (x - 2, 86, x + 11, 93), bands=(48, 52))
    top = lambda x: int(round(6 + 28 * ((x - 63.5) / 59) ** 2))
    for x in range(5, 123):
        y = top(x)
        for i in range(4, 11):                                    # glass between the chords
            d.point((x, y + i), fill=T_DEEP if x % 8 == 1 else glass(x, y + i, 1 if i < 8 else 2))
        for i, k in ((0, 0), (1, 1), (2, 3), (11, 1), (12, 2), (13, 4)):   # the chords, the lower one in shade
            d.point((x, y + i), fill=T_STEEL[k])
        d.point((x, y + 3), fill=T_DEEP)                          # the upper chord's shadow
        if x % 8 == 0:
            d.line([(x, y + 3), (x, y + 10)], fill=T_STEEL[0])    # struts
        if 5 <= x <= 14 or 113 <= x <= 122:
            d.point((x, y + 14), fill=T_STEEL[4])
    for x in range(10, 123, 7):                                   # bulbs under the arch
        bulb(d, x, top(x) + 15)
    for bx, ramp in ((30, T_RED), (58, T_NAVY), (86, T_RED)):     # banners: lit left, shaded right and low
        y = top(bx + 5) + 14
        d.line([(bx + 5, y), (bx + 5, y + 3)], fill=T_STEEL[5])
        d.rectangle([bx, y + 4, bx + 10, y + 26], fill=ramp[1])
        d.rectangle([bx, y + 22, bx + 10, y + 26], fill=ramp[2])
        for i in range(1, 8):
            if (bx + i + y + 21) % 2:
                d.point((bx + i, y + 21), fill=ramp[2])
        d.line([(bx, y + 6), (bx, y + 26)], fill=ramp[0]); d.rectangle([bx + 8, y + 6, bx + 10, y + 26], fill=ramp[2])
        d.line([(bx, y + 4), (bx + 10, y + 4)], fill=WOOD_LO); d.line([(bx, y + 5), (bx + 10, y + 5)], fill=WOOD_DK)
        d.rectangle([bx + 3, y + 11, bx + 7, y + 13], fill=T_STEEL[0])   # a paw print
        d.line([(bx + 4, y + 10), (bx + 6, y + 10)], fill=T_STEEL[0])
        d.line([(bx + 4, y + 14), (bx + 6, y + 14)], fill=T_STEEL[0])
        for px_, py_ in ((2, 8), (5, 7), (8, 8)):
            d.point((bx + px_, y + py_), fill=T_STEEL[0])
        for yy in (17, 19):
            d.line([(bx + 3, y + yy), (bx + 7, y + yy)], fill=T_STEEL[0])
    outline(im)
    return im


def arcade_south(variant='a'):
    """The arcade's other side: the south row of shops seen from behind - the
    same glass roof over them (it tiles with itself and overhangs the street
    row north of it), then their back wall in three bays: a service door and
    beer crates, a dark kitchen window over two AC units, a roller shutter by
    a steaming vent. Variant b has the bays in another order on grey render."""
    im, d = canvas(3, 3)                 # 96 x 96
    arcade_roof(d, posts=False)
    wall = T_CREAM[1:] if variant == 'a' else T_STEEL[1:5]        # boards (a) or render (b), darker toward the ground
    hl.shade(im, (0, 44, 95, 91), t_mat(wall, 1))
    for y in range(49, 91, 5):
        d.line([(0, y), (95, y)], fill=wall[3] if y > 75 else wall[2])
    d.rectangle([0, 44, 95, 45], fill=wall[3]); d.line([(0, 46), (95, 46)], fill=wall[2])   # the eaves' shadow
    for x in (31, 63):                                            # downpipes between the three backs
        d.line([(x, 44), (x, 91)], fill=T_STEEL[4]); d.line([(x + 1, 44), (x + 1, 91)], fill=T_STEEL[5])
        d.point((x, 60), fill=T_STEEL[2]); d.point((x, 78), fill=T_STEEL[2])
    layer, p = canvas(3, 3)              # what stands against the wall, edged in ink as the pack's objects are

    def door(o):
        d.rectangle([o + 6, 56, o + 20, 91], fill=T_STEEL[5])
        hl.shade(im, (o + 7, 57, o + 19, 91), t_mat(T_STEEL, 3))
        d.line([(o + 7, 57), (o + 7, 91)], fill=T_STEEL[1]); d.line([(o + 19, 57), (o + 19, 91)], fill=T_STEEL[4])
        d.rectangle([o + 9, 60, o + 17, 69], fill=T_STEEL[5]); dark_pane(d, o + 10, 61, o + 16, 68, step=5)
        d.point((o + 17, 76), fill=INK)
        d.line([(o + 4, 53), (o + 22, 53)], fill=T_RED[0]); d.line([(o + 4, 54), (o + 22, 54)], fill=T_RED[1])
        d.line([(o + 4, 55), (o + 22, 55)], fill=T_RED[2]); t_snow(d, o + 4, o + 22, 51, 2, seed=1)
        d.line([(o + 6, 56), (o + 20, 56)], fill=T_STEEL[6])      # the awning's shadow
        for i, cy_ in enumerate((82, 73, 64)):                    # beer crates
            base, hi, lo = (T_RED[1], T_RED[0], T_RED[2]) if i == 1 else (O_GOLD[1], O_GOLD[0], O_GOLD[2])
            t_box(p, o + 23, cy_, o + 29, cy_ + 8, base, hi, lo)
            p.line([(o + 23, cy_ + 3), (o + 29, cy_ + 3)], fill=lo); p.line([(o + 23, cy_ + 8), (o + 29, cy_ + 8)], fill=INK)

    def window(o):
        lit, frame = (T_WOOD[2], T_WOOD[3]) if variant == 'a' else (T_STEEL[4], T_STEEL[5])
        t_window(d, o + 5, 52, o + 26, 66, lit, frame)
        for x in range(o + 9, o + 25, 4):
            d.line([(x, 53), (x, 65)], fill=frame)
        d.line([(o + 4, 67), (o + 27, 67)], fill=O_SNOW[0]); d.line([(o + 5, 68), (o + 26, 68)], fill=O_SNOW[3])
        for x in (o + 4, o + 17):                                 # AC units, snow on them
            t_box(p, x, 76, x + 10, 86, T_STEEL[2 if variant == 'a' else 1], T_STEEL[0], T_STEEL[4])
            p.rectangle([x + 2, 79, x + 8, 84], fill=T_STEEL[5])
            for y in (80, 82, 84):
                p.line([(x + 2, y), (x + 8, y)], fill=T_STEEL[4])
            p.line([(x + 1, 87), (x + 2, 87)], fill=T_STEEL[5]); p.line([(x + 8, 87), (x + 9, 87)], fill=T_STEEL[5])
            p.line([(x, 75), (x + 10, 75)], fill=O_SNOW[0])

    def shutter(o):
        for y in range(58, 92):                                   # a roller shutter: each slat lit on top
            d.line([(o + 4, y), (o + 22, y)], fill=T_STEEL[(2, 3, 4)[y % 3]])
            d.point((o + 22, y), fill=T_STEEL[5])
        d.rectangle([o + 3, 55, o + 23, 57], fill=T_STEEL[5]); d.line([(o + 3, 55), (o + 23, 55)], fill=T_STEEL[4])
        t_snow(d, o + 3, o + 23, 53, 2, seed=5)
        d.rectangle([o + 25, 48, o + 27, 62], fill=T_STEEL[3]); d.rectangle([o + 22, 47, o + 27, 49], fill=T_STEEL[3])
        d.line([(o + 22, 47), (o + 27, 47)], fill=T_STEEL[1]); d.line([(o + 25, 50), (o + 25, 62)], fill=T_STEEL[1])
        d.line([(o + 27, 48), (o + 27, 62)], fill=T_STEEL[4])
        for sx, sy in ((20, 44), (18, 41), (21, 38), (17, 36)):   # the vent's steam
            d.rectangle([o + sx, sy, o + sx + 1, sy + 1], fill=T_STEEL[0])
        for x in (o + 25, o + 28):                                # gas bottles
            p.rectangle([x, 78, x + 2, 91], fill=T_STEEL[3]); p.point((x + 1, 77), fill=T_RED[1])
            p.line([(x, 78), (x, 91)], fill=T_STEEL[1]); p.line([(x + 2, 78), (x + 2, 91)], fill=T_STEEL[4])

    bays = (door, window, shutter) if variant == 'a' else (shutter, door, window)
    for i, bay in enumerate(bays):
        bay(i * 32 + (1 if i else 0))
    outline(layer)
    im.alpha_composite(layer)
    d.line([(0, 94), (95, 94)], fill=T_STEEL[4]); d.line([(0, 95), (95, 95)], fill=T_STEEL[5])
    for x in range(0, 96):                                        # snow blown against the wall
        h = 2 + ((x * 5) % 7 in (0, 2, 3)) + (2 if 26 < (x + (0 if variant == 'a' else 30)) % 48 < 40 else 0)
        d.line([(x, 92 - h), (x, 92)], fill=O_SNOW[1]); d.point((x, 92 - h), fill=O_SNOW[0])
        d.point((x, 93), fill=O_SNOW[3])
    outline(im)
    return im


def arcade_end():
    """Where the arcade's roof stops at an east or west end: one more bay of
    the glass, a post, and the upright sign (タヌキ) the E-W entrances carry."""
    im, d = canvas(1, 4)                 # 32 x 128
    arcade_roof(d, posts=False, w=32)
    post(d, 13, 44, 123, 6, (10, 118, 21, 125))
    d.rectangle([5, 46, 26, 104], fill=CREAM)                     # the sign: a cream frame lit from the upper left
    d.line([(5, 46), (26, 46)], fill=T_STEEL[0]); d.line([(5, 46), (5, 104)], fill=T_STEEL[0])
    d.line([(26, 46), (26, 104)], fill=CREAM_LO); d.line([(5, 104), (26, 104)], fill=CREAM_LO)
    d.rectangle([7, 48, 24, 102], fill=T_RED[1])                  # its red face, shaded low and on the right
    d.rectangle([7, 85, 24, 102], fill=T_RED[2]); d.rectangle([23, 48, 24, 102], fill=T_RED[2])
    for x in range(8, 23):
        if (x + 84) % 2:
            d.point((x, 84), fill=T_RED[2])
    d.line([(7, 48), (24, 48)], fill=T_RED[0]); d.line([(7, 48), (7, 102)], fill=T_RED[0])
    d.line([(7, 102), (24, 102)], fill=T_RED[3])
    d.rectangle([13, 105, 18, 106], fill=T_STEEL[4])              # the sign's shadow on the post
    kana(d, ('ta', 'nu', 'ki'), 10, 52, T_RED[3], scale=2, vertical=True)
    kana(d, ('ta', 'nu', 'ki'), 9, 51, T_STEEL[0], scale=2, vertical=True)
    for y in (44, 105):                                           # bulbs above and below
        for x in (8, 15, 22):
            bulb(d, x, y)
    outline(im)
    return im


# ==============================================================================
# Odori Park (second pass)
# ==============================================================================
def snow_bear():
    """A brown bear carved in snow, side on, head low, a salmon hanging from
    its jaws, on a block. Legs stand apart so the gaps cut its outline."""
    im, d = canvas(3, 2)                 # 96 x 64
    snow_block(d, 6, 51, 91, 61, joints=False)
    d.line([(8, 56), (82, 56)], fill=SNOW_LO)
    for x in (44, 76):                                            # the far legs, in shade
        d.rectangle([x, 34, x + 8, 50], fill=SNOW_SH)
        d.line([(x + 6, 34), (x + 6, 50)], fill=SNOW_DK)
    d.ellipse([30, 15, 90, 44], fill=SNOW)                        # barrel and rump
    d.ellipse([30, 7, 60, 38], fill=SNOW)                         # the shoulder hump
    d.chord([30, 15, 90, 44], 15, 165, fill=SNOW_SH)              # the belly, in shade
    d.arc([32, 8, 58, 36], 190, 330, fill=WHITE)
    d.arc([52, 16, 88, 42], 220, 330, fill=WHITE)
    d.ellipse([85, 22, 92, 30], fill=SNOW_LO)                     # the stub of a tail
    for x in (33, 65):                                            # the near legs
        d.rectangle([x, 32, x + 10, 50], fill=SNOW)
        d.rectangle([x + 8, 34, x + 10, 50], fill=SNOW_LO)
        d.rectangle([x - 3, 46, x + 10, 50], fill=SNOW)
        d.line([(x - 3, 50), (x + 10, 50)], fill=SNOW_SH)
        for cxp in (x - 2, x + 1, x + 4):
            d.point((cxp, 49), fill=SNOW_DK)
    d.ellipse([12, 12, 40, 38], fill=SNOW)                        # the head, low, facing left
    d.polygon([(3, 24), (14, 19), (18, 34), (5, 33)], fill=SNOW)  # the muzzle
    d.line([(3, 24), (14, 19)], fill=WHITE)
    d.chord([12, 12, 40, 38], 30, 150, fill=SNOW_LO)
    d.rectangle([3, 24, 5, 26], fill=SNOW_DK)                     # nose
    d.rectangle([17, 21, 18, 22], fill=SNOW_DK)                   # eye
    d.line([(15, 19), (20, 18)], fill=SNOW_SH)                    # brow
    d.ellipse([27, 6, 36, 15], fill=SNOW); d.ellipse([30, 9, 33, 13], fill=SNOW_SH)   # ears
    d.ellipse([17, 7, 24, 14], fill=SNOW_LO)
    # the salmon, crosswise in its jaws: its head past the nose, its tail under the neck
    d.polygon([(1, 33), (4, 30), (17, 30), (23, 33), (17, 37), (4, 37)], fill=SNOW_SH)
    d.polygon([(22, 33), (28, 28), (26, 33), (28, 39)], fill=SNOW_SH)
    d.line([(4, 30), (16, 30)], fill=SNOW_LO)
    d.line([(4, 37), (17, 37)], fill=SNOW_DK)
    d.line([(8, 31), (8, 36)], fill=SNOW_DK)                      # the gill
    d.point((4, 32), fill=SNOW_DK)
    for x in (12, 15, 18):
        d.point((x, 33), fill=SNOW_DK); d.point((x + 1, 35), fill=SNOW_DK)
    for k in range(6):                                            # fur, cut with a few strokes
        d.line([(42 + k * 7, 20 + (k % 2) * 4), (44 + k * 7, 25 + (k % 2) * 4)], fill=SNOW_LO)
    for k in range(3):
        d.line([(34 + k * 6, 14 + k), (36 + k * 6, 18 + k)], fill=SNOW_LO)
    return odori_finish(im, {**O_SNOW_OLD, WHITE: 0})        # the carved highlights stay the lightest


def odori_fountain():
    """Odori's fountain shut down for the winter: the round basin frozen over,
    snow on its rim and bowls, icicles, festival lights set in the ice."""
    im, d = canvas(3, 3)                 # 96 x 96
    cx = 48
    d.ellipse([3, 62, 92, 93], fill=STONE_LO)                     # the basin's wall
    d.rectangle([3, 70, 92, 78], fill=STONE_LO)
    for x in range(9, 90, 10):
        d.line([(x, 80), (x, 91)], fill=STONE_DK)
    d.chord([3, 62, 92, 93], 330, 60, fill=STONE_DK)
    d.ellipse([3, 54, 92, 85], fill=SNOW)                         # snow on its rim
    d.arc([3, 54, 92, 85], 20, 160, fill=SNOW_LO)
    d.ellipse([10, 58, 85, 81], fill=ICE)                         # the ice
    d.arc([10, 58, 85, 81], 180, 360, fill=ICE_LO)
    d.chord([10, 58, 85, 81], 200, 340, fill=ICE_LO)
    d.ellipse([12, 61, 83, 81], fill=ICE)
    for x0, y0, x1 in ((18, 72, 30), (56, 76, 72), (24, 77, 34), (62, 68, 70)):   # light on it
        d.line([(x0, y0), (x1, y0 - 2)], fill=ICE_HI)
    for i, (lx, ly) in enumerate(((17, 69), (27, 76), (40, 79), (56, 79), (69, 76), (79, 69))):   # lights
        c, glow = ((PINK, rgb('f3cfe6')), (CYAN, rgb('c8f2f6')), (WARM, rgb('f8efcf')))[i % 3]
        d.ellipse([lx - 3, ly - 2, lx + 3, ly + 2], fill=glow)
        d.rectangle([lx - 1, ly - 1, lx, ly], fill=c)
    # the stem and its two bowls
    d.rectangle([44, 24, 51, 72], fill=STONE)
    d.line([(44, 24), (44, 72)], fill=WHITE); d.rectangle([50, 24, 51, 72], fill=STONE_LO)
    d.ellipse([40, 68, 55, 76], fill=SNOW); d.arc([40, 68, 55, 76], 20, 160, fill=SNOW_LO)
    for (x0, x1, y, seed) in ((24, 71, 44, 1), (35, 60, 26, 2)):
        d.chord([x0, y - 8, x1, y + 8], 0, 180, fill=STONE)       # the bowl's underside
        d.chord([x0 + (x1 - x0) // 2, y - 8, x1, y + 8], 0, 90, fill=STONE_LO)
        d.ellipse([x0, y - 5, x1, y + 3], fill=SNOW)              # snow heaped in it
        d.ellipse([x0 + 6, y - 9, x1 - 6, y], fill=SNOW)
        d.arc([x0 + 6, y - 9, x1 - 6, y], 190, 300, fill=WHITE)
        d.line([(x0 + 2, y + 1), (x1 - 2, y + 1)], fill=SNOW_LO)
        for x in range(x0 + 2, x1 - 1, 3):                        # icicles off its lip
            n = 3 + (x * 7 + seed * 3) % 6
            d.line([(x, y + 2), (x, y + 2 + n)], fill=ICE_HI)
            d.line([(x + 1, y + 2), (x + 1, y + n)], fill=ICE_LO)
    d.ellipse([44, 8, 51, 15], fill=STONE); d.point((46, 10), fill=WHITE)       # the finial
    d.rectangle([46, 15, 49, 18], fill=STONE_LO)
    snow_cap(d, 44, 51, 6, 2, seed=3)
    form(im, O_STONE, O_STONE_OLD); form(im, O_ICE, O_ICE_OLD)
    return odori_finish(im)


def odori_lamp():
    """Odori Park's lamp: a dim gold globe on a green iron post (`lamp-post`:
    DayNight gives its head a halo at night)."""
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([15, 22, 16, 59], fill=O_IRON_LO); d.line([(15, 22), (15, 59)], fill=O_IRON)   # the post
    for y in (30, 44):                                                                       # its two collars
        d.rectangle([14, y, 17, y + 1], fill=O_IRON); d.line([(14, y), (16, y)], fill=O_IRON_HI)
        d.point((17, y + 1), fill=O_IRON_LO)
    for x0, y0, x1, y1 in ((13, 56, 18, 58), (11, 59, 20, 61), (12, 20, 19, 22), (14, 2, 17, 4)):  # foot, cup, cap
        d.rectangle([x0, y0, x1, y1], fill=O_IRON)
        d.line([(x0, y0), (x1 - 1, y0)], fill=O_IRON_HI); d.line([(x0, y0), (x0, y1)], fill=O_IRON_HI)
        d.line([(x1, y0), (x1, y1)], fill=O_IRON_LO)
    for r, hw in enumerate((4, 6, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 7, 7, 6, 4)):                 # the globe
        v = r - 8
        for x in range(16 - hw, 16 + hw):
            u = x - 16
            if (u + 3) ** 2 + (v + 3) ** 2 <= 10:
                c = O_GOLD[0]
            elif u + v >= 7 or (u * u + v * v >= 44 and u + v > 0):
                c = O_GOLD[2]
            else:
                c = O_GOLD[1]
            d.point((x, 5 + r), fill=c)
    d.point((12, 9), fill=O_SNOW[0])                                                         # a glint
    snow_cap(d, 10, 21, 3, 2, seed=5)
    drift(d, 8, 23, 62, 2, seed=3)
    return odori_finish(im)


def odori_bench():
    """A park bench in Odori's green iron, snow lying on its seat and back."""
    im, d = canvas(2, 1)                 # 64 x 32
    frame = rgb('1b1e2a')
    for x in (8, 53):                                             # iron end frames
        d.rectangle([x, 9, x + 2, 28], fill=frame)
        d.rectangle([x - 2, 27, x + 4, 29], fill=frame)
        d.line([(x, 9), (x, 26)], fill=STONE_DK)
    for y0, y1, x0, x1 in ((9, 11, 6, 57), (13, 15, 6, 57), (19, 22, 5, 58)):   # the back's two slats, the seat
        d.rectangle([x0, y0, x1, y1], fill=O_IRON)
        d.rectangle([x1 - 3, y0, x1, y1], fill=O_IRON_LO)
        d.line([(x0, y0), (x1 - 4, y0)], fill=O_IRON_HI)
        d.line([(x0, y1), (x1, y1)], fill=O_IRON_LO)
    d.rectangle([5, 23, 58, 24], fill=frame)
    snow_cap(d, 6, 57, 6, 2, seed=2)                              # snow along the top of the back
    snow_cap(d, 5, 58, 16, 3, seed=6)                             # and lying on the seat
    drift(d, 3, 14, 30, 2, seed=1); drift(d, 48, 61, 30, 2, seed=4)
    for x in range(11, 53):                                       # the seat's shade on the snow
        d.point((x, 25), fill=O_SNOW[3])
        if x % 2:
            d.point((x, 26), fill=O_SNOW[3])
    return odori_finish(im)


def lantern_post():
    """A post of paper lanterns for the ramen alley (`-lanterns`: it glows)."""
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([15, 6, 16, 60], fill=WOOD_LO); d.line([(15, 6), (15, 60)], fill=WOOD)
    d.rectangle([12, 59, 19, 61], fill=STONE_DK)
    for y in (9, 31):
        d.rectangle([3, y, 28, y + 1], fill=WOOD_DK)
    lantern(d, 3, 12, 9, 14); lantern(d, 20, 12, 9, 14, body=WHITE, hi=WHITE, lo=CREAM_LO)
    lantern(d, 3, 34, 9, 14, body=WHITE, hi=WHITE, lo=CREAM_LO); lantern(d, 20, 34, 9, 14)
    for x, y in ((23, 18), (6, 40)):
        d.rectangle([x, y, x + 2, y + 3], fill=RED)
    snow_cap(d, 3, 28, 6, 2, seed=4)
    drift(d, 8, 23, 62, 2, seed=2)
    return odori_finish(im)


# ==============================================================================
# Streetcar track, snowbanks
# ==============================================================================
ASPHALT, ASPHALT_DK = (83, 89, 109, 255), (65, 63, 83, 255)      # road-plain's two tones
SETT, SETT_HI, SETT_J = rgb('71768c'), rgb('7f859b'), rgb('5a5f76')
RAIL_HI, RAIL, RAIL_GROOVE = rgb('aab2bf'), rgb('868c9f'), rgb('2c2d44')


def tram_rail(kind):
    """Streetcar track: a full ground tile that stands in for the road tile -
    a bed of setts across the carriageway, two grey steel rails with a dark
    flange groove each, a strip of asphalt either side. h runs east-west, v
    north-south, cross is where two lines (or a line and a side street) meet."""
    im = Image.new('RGBA', (32, 32), ASPHALT)
    px = im.load()
    h, v = kind in ('h', 'cross'), kind in ('v', 'cross')
    for y in range(32):
        for x in range(32):
            if not ((h and 3 <= y <= 28) or (v and 3 <= x <= 28)):
                continue
            course = y // 4
            if y % 4 == 3 or (x + (course % 2) * 2) % 4 == 3:
                px[x, y] = SETT_J
            else:
                px[x, y] = SETT_HI if ((x // 4) * 5 + course * 3) % 7 == 0 else SETT
    for a in range(32):                                           # the bed's kerb line against the asphalt
        if h and not (v and 3 <= a <= 28):
            px[a, 2] = ASPHALT_DK; px[a, 29] = ASPHALT_DK
        if v and not (h and 3 <= a <= 28):
            px[2, a] = ASPHALT_DK; px[29, a] = ASPHALT_DK
    for r in (9, 20):                                             # rail heads
        for a in range(32):
            if h:
                px[a, r] = RAIL_HI; px[a, r + 1] = RAIL
            if v:
                px[r, a] = RAIL_HI; px[r + 1, a] = RAIL
    for r in (9, 20):                                             # the grooves, cut through at a crossing
        for a in range(32):
            if h:
                px[a, r + 2] = RAIL_GROOVE
            if v:
                px[r + 2, a] = RAIL_GROOVE
    return im


def wet_asphalt(role):
    """Susukino's ground: dark wet asphalt, the district's neon lying in it as
    short smears of pink, cyan and amber, a little slush; a darker kerb line on
    the sides the role names. Not a road tile: people stand on it."""
    base, lo, hi = (58, 61, 86, 255), (48, 49, 71, 255), (70, 75, 101, 255)
    im = Image.new('RGBA', (32, 32), base)
    px = im.load()
    for y in range(32):
        for x in range(32):
            n = (x * 37 + y * 101 + (x * y) % 13 * 7) % 53
            if n in (0, 7):
                px[x, y] = lo
            elif n == 19:
                px[x, y] = hi
    mix = lambda c, t: tuple(int(base[i] + (c[i] - base[i]) * t) for i in range(3)) + (255,)
    for x0, y, w, c in ((3, 6, 7, PINK), (19, 11, 9, CYAN), (8, 17, 6, AMBER), (22, 23, 6, PINK), (2, 27, 8, CYAN)):
        for x in range(x0, x0 + w):                               # a reflection: brightest in its middle
            t = 0.42 if x0 + 1 < x < x0 + w - 2 else 0.2
            px[x, y] = mix(c, t)
        for x in range(x0 + 2, x0 + w - 2, 2):
            px[x, y + 1] = mix(c, 0.16)
    for x, y in ((14, 3), (28, 15), (5, 22), (17, 29)):           # slush
        px[x, y] = SNOW_SH; px[x + 1, y] = SNOW_DK
    tail = role.split('-')[-1] if role != 'center' else ''
    for a in range(32):
        if 'n' in tail:
            px[a, 0] = lo; px[a, 1] = ASPHALT_DK
        if 's' in tail:
            px[a, 31] = lo; px[a, 30] = ASPHALT_DK
        if 'w' in tail:
            px[0, a] = lo; px[1, a] = ASPHALT_DK
        if 'e' in tail:
            px[31, a] = lo; px[30, a] = ASPHALT_DK
    return im


def tram_pole():
    """An overhead-wire pole: a green steel mast, a tubular bracket arm on a
    tie rod, the contact wire hung from two insulators. No snow lies on it."""
    im, d = canvas(2, 3)                 # 64 x 96
    d.rectangle([7, 6, 11, 90], fill=TRAM)
    d.line([(7, 6), (7, 90)], fill=TRAM_HI); d.rectangle([10, 6, 11, 90], fill=TRAM_LO)
    d.rectangle([6, 3, 12, 6], fill=TRAM_LO); d.rectangle([8, 1, 10, 3], fill=TRAM_HI)       # the cap
    d.rectangle([4, 86, 14, 93], fill=STONE_DK); d.line([(4, 86), (14, 86)], fill=STONE_LO)
    for y in (40, 44):                                            # a band and a number plate
        d.line([(7, y), (11, y)], fill=TRAM_LO)
    d.rectangle([6, 54, 12, 60], fill=CREAM); d.line([(8, 56), (10, 56)], fill=INK); d.line([(8, 58), (10, 58)], fill=INK)
    d.rectangle([12, 22, 58, 24], fill=TRAM)                      # the bracket arm
    d.line([(12, 22), (58, 22)], fill=TRAM_HI); d.line([(12, 24), (58, 24)], fill=TRAM_LO)
    d.rectangle([58, 21, 60, 25], fill=TRAM_LO)
    d.line([(11, 8), (56, 21)], fill=STONE_DK)                    # the tie rod
    d.line([(12, 34), (26, 25)], fill=TRAM_LO); d.line([(12, 35), (27, 25)], fill=TRAM_LO)    # the strut
    for x in (34, 52):                                            # insulators and droppers
        d.rectangle([x, 25, x + 2, 28], fill=CREAM); d.line([(x, 27), (x + 2, 27)], fill=CREAM_LO)
        d.line([(x + 1, 29), (x + 1, 32)], fill=INK)
    d.line([(24, 33), (63, 33)], fill=INK)                        # the contact wire
    d.line([(24, 34), (63, 34)], fill=STONE_DK)
    drift(d, 0, 19, 95, 3, seed=7)
    outline(im)
    return im


def _wob(t, period=32):
    return int(round(1.5 * math.sin(2 * math.pi * t / period) + math.sin(2 * math.pi * 3 * t / period + 1)))


def _bank_colour(depth, total, x, y):
    """A ploughed bank: bright on its crest, blue in its foot, road grit in it."""
    if depth < 2:
        return WHITE
    if depth >= total - 3:
        return SNOW_SH
    if depth >= total * 0.55:
        return rgb('9aa3b8') if (x * 7 + y * 11) % 17 == 0 else SNOW_LO
    return SNOW_LO if (x * 5 + y * 3) % 19 == 0 else SNOW


def snowbank(kind):
    """What the plough leaves along a kerb. h tiles east-west, v north-south
    (drawn three tiles long and the middle cut out, so the ends join); pile is
    one heap on its own. Transparent: they stand on the pavement cell."""
    if kind == 'h':
        big = Image.new('RGBA', (96, 32), CLEAR); px = big.load()
        for x in range(96):
            top = 11 + _wob(x % 32) + (2 if (x % 32) in range(18, 26) else 0)
            for y in range(top, 30):
                px[x, y] = _bank_colour(y - top, 30 - top, x % 32, y)
        outline(big)
        return big.crop((32, 0, 64, 32))
    if kind == 'v':
        big = Image.new('RGBA', (32, 96), CLEAR); px = big.load()
        for y in range(96):
            x0, x1 = 7 + _wob(y % 32), 24 - _wob((y + 11) % 32)
            for x in range(x0, x1 + 1):
                t = x - x0
                c = WHITE if t < 3 else (SNOW_SH if x1 - x < 3 else
                                         (SNOW_LO if x1 - x < 7 or (x * 5 + (y % 32) * 3) % 19 == 0 else SNOW))
                if x1 - x in (4, 5) and (x * 7 + (y % 32) * 11) % 17 == 0:
                    c = rgb('9aa3b8')
                px[x, y] = c
        outline(big)
        return big.crop((0, 32, 32, 64))
    im = Image.new('RGBA', (32, 32), CLEAR); px = im.load()
    for x in range(3, 29):
        t = (x - 3) / 25
        top = 29 - int(round(17 * math.sin(math.pi * t) ** 0.6)) + (x % 5 == 0)
        for y in range(top, 30):
            px[x, y] = _bank_colour(y - top, 30 - top, x, y)
            if x > 20 and px[x, y] == SNOW:
                px[x, y] = SNOW_LO
    outline(im)
    return im


PRINTS = ((12, 18, 0), (22, 26, 0), (34, 16, 0), (44, 25, 0),     # boot prints (x, y, heading): two walkers
          (50, 40, 1), (40, 46, 1), (28, 40, 1), (18, 47, 1))


def snow_path(role):
    """A path trodden through the snow: the snow field's own texture a shade
    lower (so it is still snow, not ice), a soft shadow under its north and
    west banks, a lit lip on the south and east ones, boot prints. Opaque,
    drawn at the snow tile's own resolution; the wavy edge has the tile's
    period, so neighbours join."""
    im = Image.open(f'{SPR}/snow-autotile_center.png').convert('RGBA')
    px = im.load()
    tail = '' if role == 'center' else role.split('-')[-1]

    def inside(x, y):
        dn = y - (9 + _wob(x, 64)) if 'n' in tail else 99
        ds = (54 - _wob(x + 20, 64)) - y if 's' in tail else 99
        dw = x - (9 + _wob(y + 40, 64)) if 'w' in tail else 99
        de = (54 - _wob(y + 9, 64)) - x if 'e' in tail else 99
        a, b = min(dn, ds), min(dw, de)
        if a < 12 and b < 12:                                     # a rounded corner
            dist = 12 - math.hypot(12 - a, 12 - b)
        else:
            dist = min(a, b)
        shade = (dn if dn < ds else 99, dw if dw < de else 99)    # distance from a shadowing bank
        return dist, min(shade), (ds if ds <= dn else 99, de if de <= dw else 99)

    for y in range(64):
        for x in range(64):
            dist, shade, lit = inside(x, y)
            r, g, b, _ = px[x, y]
            if dist < -2:
                continue
            if dist < 0:                                          # the lip of the bank
                if min(lit) < 0 and min(lit) >= -2:
                    px[x, y] = (247, 250, 255, 255)
                continue
            drop = (15, 13, 8)
            if shade < 3 and dist < 3:                            # the bank's shadow on the path
                drop = (27, 24, 15) if (dist < 2 or (x + y) % 2) else (19, 17, 11)
            elif dist < 2:
                drop = (8, 7, 4)
            px[x, y] = (r - drop[0], g - drop[1], b - drop[2], 255)
    for fx, fy, heading in PRINTS:
        w, h = (5, 3) if heading == 0 else (3, 5)
        if inside(fx, fy)[0] < 5 or inside(fx + w, fy + h)[0] < 5:
            continue
        for yy in range(h):
            for xx in range(w):
                if (xx in (0, w - 1)) and (yy in (0, h - 1)):
                    continue
                px[fx + xx, fy + yy] = (201, 212, 232, 255)
        for xx in range(1, w - 1):                                # its lit lower lip
            px[fx + xx, fy + h] = (236, 243, 251, 255)
    return im


# ==============================================================================
def rows(w, r0, r1):
    return [[c, r] for r in range(r0, r1 + 1) for c in range(w)]


# key, builder, size in cells, district, what the map needs to know, description
#   door: the cell(s) an interior can open ([col,row] from the top-left cell)
#   solid: the cells it stands on; walk: cells you walk THROUGH under it (gates)
#   glow: DayNight gives the key a night halo (it matches /lamp-post|-lanterns/)
#   layer: 'standing' = Y-sorted art on a Collidables-type layer, 'ground' = a floor
#          tile, 'overlay' = flat on the ground over the floor (e.g. Over Floor)
PIECES = [
    ('sapporo-station-front_0_0', station_front, (10, 7), 'Station front', dict(
        door=[[4, 6], [5, 6]], solid=rows(10, 4, 6)),
     'Sapporo Station: a four-storey glazed hall with the big star clock and a SAPPORO board, three-storey '
     'stone wings, a long snow-covered canopy over shop windows (dark glass, goods behind it), a stub of the '
     'station tower behind the '
     'east wing. Four doors under the clock (two cells).'),
    ('sapporo-akarenga_0_0', akarenga, (7, 6), 'Station front', dict(
        door=[[3, 5]], solid=rows(7, 3, 5)),
     'The Former Hokkaido Government Office (Akarenga): red brick, arched windows in white stone, slate roof '
     'under snow, end pavilions, a centre gable with the red pioneer star, the green copper dome on its drum. '
     'The anchor that tells Station front from the Clock Tower block.'),
    ('sapporo-office-brick_0_0', office_brick, (4, 7), 'Station front / Clock Tower block (filler)', dict(
        door=[[2, 6]], solid=rows(4, 4, 6)),
     'Filler, not an identity piece: red-brick office block with stone string courses, sash windows, a glazed '
     'stair tower, copper cornice, arched stone ground floor, door under a red awning. Keep it away from the '
     'station (it is as tall).'),
    ('sapporo-office-glass_0_0', office_glass, (5, 6), 'Station front / Clock Tower block (filler)', dict(
        door=[[2, 5]], solid=rows(5, 3, 5)),
     'Filler: brick-framed glass block, five ribbon-window floors, rooftop KITA board with the red pioneer '
     'star on a white roundel, glass lobby with sliding doors.'),
    ('sapporo-konbini_0_0', konbini, (4, 3), 'any (drawn for the Clock Tower block)', dict(
        door=[[1, 2]], solid=rows(4, 1, 2)),
     'A konbini front in the house style, to stand where the seven-eleven_0_0 tile cannot: white '
     'fascia with an orange and a teal stripe and konbini in kana (a plain mark), dark glass '
     'front with shelves showing through, automatic doors, a nobori. Note it is 4x3; seven-eleven_0_0 is 3x4.'),
    ('tanukikoji-gate_0_0', tanuki_gate, (4, 4), 'Tanukikoji', dict(
        solid=[[0, 3], [3, 3]], walk=[[1, 3], [2, 3]]),
     "The arcade's main arch, facing south: tanuki medallion on a red curved board reading TANUKI KOJI, "
     'bulbs under the arch, snow on top (none at its feet: it stands on the brick). Set it in the south row.'),
    ('tanukikoji-rib_0_0', tanuki_rib, (4, 3), 'Tanukikoji', dict(
        solid=[[0, 2], [3, 2]], walk=[[1, 2], [2, 2]]),
     "A rib of the arcade roof: the gate's arch without the board - white steel, glass between the chords, "
     'bulbs, three hanging banners; no snow (it is under the roof). Repeatable: across a side entrance in '
     'either row, or one after another along a north-south stretch.'),
    ('tanukikoji-shop-souvenir_0_0', shop_souvenir, (3, 4), 'Tanukikoji', dict(
        door=[[1, 3]], solid=rows(3, 1, 3)),
     'North-row shop module: OMIYAGE timber board, dark windows of gift boxes, navy noren, carved bear by the '
     'door. The three modules tile left-right under one continuous glass arcade roof (posts meet at the seams).'),
    ('tanukikoji-shop-crab_0_0', shop_crab, (3, 4), 'Tanukikoji', dict(
        door=[[1, 3]], solid=rows(3, 1, 3)),
     'North-row shop module: seafood shop, big red crab over the door, kani kana board, blue tiled front, '
     'trays of ice; the entrance is a pair of timber sliding doors with paper panes under a white noren.'),
    ('tanukikoji-shop-drug_0_0', shop_drug, (3, 4), 'Tanukikoji', dict(
        door=[[1, 3]], solid=rows(3, 1, 3)),
     'North-row shop module: drugstore-style front, gold kusuri board with green crosses, shelves seen '
     'through dark glass, sale posters, wire baskets of tissue boxes.'),
    ('tanukikoji-south-row-a_0_0', arcade_south, (3, 3), 'Tanukikoji', dict(
        solid=rows(3, 1, 2)),
     "The arcade's facing side: the south row of shops seen from behind (service door, crates, kitchen "
     'window, AC units, shutter, steaming vent) under the same glass roof. Tiles left-right with itself and '
     "with -b; its top row is roof only and is meant to overhang the street's southern row (you walk behind "
     'it and Occlusion fades it), so the street is roofed from both sides. No door.'),
    ('tanukikoji-south-row-b_0_0', lambda: arcade_south('b'), (3, 3), 'Tanukikoji', dict(
        solid=rows(3, 1, 2)),
     'The same, bays in another order on grey render, so a run of the south row does not repeat.'),
    ('tanukikoji-end-sign_0_0', arcade_end, (1, 4), 'Tanukikoji', dict(
        solid=[[0, 3]]),
     'The east / west end of the north row: one more bay of the roof, a post and the upright red sign '
     '(tanuki in kana) that marks an east-west entrance. Tiles against a shop module on either side.'),
    ('susukino-neon-corner_0_0', neon_corner, (5, 7), 'Susukino', dict(
        door=[[2, 6]], solid=rows(5, 4, 6)),
     "The crossing's neon building: a flat roof seen from above, the Nikka board (#485: the king - red hat, "
     'beard, ruff, a glass raised, barley - on gold stained glass over NIKKA in orange-red, hand-set pixmaps), '
     'a Susukino kana upright in pink neon left of it and a yakitori one in gold right of it, ramen / BAR boards, upright karaoke / sushi / snack kana signs on the side wall, '
     'two rows of dark windows with neon tubes, a dark-glass corner shop under a dim gold door lamp.'),
    ('susukino-ramen-gate_0_0', ramen_gate, (3, 3), 'Susukino', dict(
        solid=[[0, 2], [2, 2]], walk=[[1, 2]]),
     'Ramen alley gate: red posts, small kawara roof with snow, a gold board reading ラーメン横丁 (the '
     'real alley gate\'s name, #529), a row of '
     'red and white paper lanterns. The alley is one cell wide. It does not glow by itself: stand a '
     'ramen-alley-lanterns post beside it.'),
    ('susukino-ramen-stall-a_0_0', lambda: ramen_stall('a'), (3, 3), 'Susukino', dict(
        solid=rows(3, 0, 2)),
     'A ramen counter for the alley behind the gate (added with stage 4): kawara under snow, a miso kana '
     'board, a red split noren over an open counter with the pot steaming and bowls set out under a dim gold '
     'lamp, three stools. '
     'No door: a bump on it sells over the counter, as a yatai. Solid all over.'),
    ('susukino-ramen-stall-b_0_0', lambda: ramen_stall('b'), (3, 3), 'Susukino', dict(
        solid=rows(3, 0, 2)),
     'The same counter with a navy noren and a shio kana board, so two side by side differ.'),
    ('susukino-karaoke_0_0', karaoke, (4, 5), 'Susukino', dict(
        door=[[1, 4]], solid=rows(4, 2, 4)),
     'Karaoke / bar front: a flat roof seen from above, ribbed purple cladding, pink neon karaoke kana sign '
     'with microphone, two floors of dark rooms each with its own neon tube and a singer, upright BAR sign, '
     'pink striped awning seen from above, wooden bar door, menus under a dim gold lamp.'),
    ('susukino-neon-lanterns_0_0', neon_lanterns, (1, 2), 'Susukino', dict(
        solid=[[0, 1]], glow=True),
     'A pole of three small neon signs (pink, cyan, gold). Stand these in front of the neon corner and the '
     'karaoke front: they are what lights the district at night.'),
    ('ramen-alley-lanterns_0_0', lantern_post, (1, 2), 'Susukino', dict(
        solid=[[0, 1]], glow=True),
     'A timber post hung with four red and white paper lanterns, for the ramen alley and its gate.'),
    ('snow-sculpture-castle_0_0', snow_castle, (5, 4), 'Odori Park', dict(
        solid=rows(5, 2, 3)),
     'The big snow sculpture: a three-storey castle keep with turrets carved in snow on a stepped block, '
     'steps to a gate, festival board, rope posts.'),
    ('snow-sculpture-tanuki_0_0', snow_tanuki, (2, 3), 'Odori Park', dict(
        solid=rows(2, 2, 2)),
     'Small snow sculpture: a tanuki in a straw hat with a sake flask, on a block.'),
    ('snow-sculpture-bear_0_0', snow_bear, (3, 2), 'Odori Park', dict(
        solid=rows(3, 1, 1)),
     'Small snow sculpture (now 3x2): a brown bear side on, head low, legs apart, a salmon hanging from its '
     'jaws, on a block.'),
    ('snowfest-stall-corn_0_0', lambda: stall('corn'), (3, 3), 'Odori Park', dict(
        solid=rows(3, 1, 2)),
     'Snow-festival tent stall: a gold striped ridge tent seen from above with snow on it, corn kana board, charcoal grill of '
     'cobs, red striped counter cloth. Counter faces south (bump from the row below, as a yatai).'),
    ('snowfest-stall-drinks_0_0', lambda: stall('drinks'), (3, 3), 'Odori Park', dict(
        solid=rows(3, 1, 2)),
     'Snow-festival tent stall: blue striped ridge tent seen from above, HOT board with a cup, steaming urn and paper cups.'),
    ('odori-fountain_0_0', odori_fountain, (3, 3), 'Odori Park', dict(
        solid=rows(3, 1, 2)),
     "Odori's fountain in winter (replaces odori-arch): the round basin frozen over, snow on the rim and on "
     'its two bowls, icicles, pink / cyan / warm festival lights set in the ice.'),
    ('odori-lamp-post_0_0', odori_lamp, (1, 2), 'Odori Park', dict(
        solid=[[0, 1]], glow=True),
     "Odori Park's lamp: a dim gold globe on a green iron post, snow on its cap. Its key holds `lamp-post`, "
     'so its head has a halo at night. Only the foot collides.'),
    ('odori-bench_0_0', odori_bench, (2, 1), 'Odori Park', dict(
        solid=rows(2, 0, 0)),
     "A park bench in Odori's green iron, snow lying on the seat and along the back. Faces south."),
    ('tram-rail-h_0_0', lambda: tram_rail('h'), (1, 1), 'Susukino', dict(layer='ground'),
     'Streetcar track running east-west: an OPAQUE ground tile that replaces the road tile (not an overlay '
     'any more) - sett bed, two grey steel rails each with a dark groove, asphalt strip top and bottom. Not '
     'named train-track*, so AmbientTrains ignores it.'),
    ('tram-rail-v_0_0', lambda: tram_rail('v'), (1, 1), 'Susukino', dict(layer='ground'),
     'Streetcar track running north-south (opaque ground tile).'),
    ('tram-rail-cross_0_0', lambda: tram_rail('cross'), (1, 1), 'Susukino', dict(layer='ground'),
     'Streetcar track crossing (opaque ground tile): both pairs of rails, grooves cut through.'),
    ('tram-pole_0_0', tram_pole, (2, 3), 'Susukino', dict(
        solid=[[0, 2]]),
     'Overhead-wire pole: green steel mast in the left column, tubular bracket arm on a tie rod, two '
     'insulators and a length of contact wire over the right column. No snow on the arm.'),
    ('sapporo-streetcar_0_0', streetcar, (5, 3), 'Susukino', dict(
        solid=rows(5, 1, 2)),
     'A green and cream Sapporo streetcar, side on, pantograph up, snow on the roof, the red pioneer star on '
     "a white roundel; the top row is only the pantograph. Feet on the bottom edge like train-green.png, so "
     "AmbientTrains' placement maths fits it, BUT no existing mover will pick it (trains come from station "
     'liveries and only run on train-track* rows): park it at a stop (solid), or it needs a small mover change.'),
    ('snowbank-h_0_0', lambda: snowbank('h'), (1, 1), 'any (kerbs)', dict(solid=[[0, 0]], layer='overlay'),
     'A ploughed snowbank along a kerb, tiling east-west (transparent; stands on the pavement cell beside '
     'the road). Leave gaps at crossings and doors.'),
    ('snowbank-v_0_0', lambda: snowbank('v'), (1, 1), 'any (kerbs)', dict(solid=[[0, 0]], layer='overlay'),
     'The same bank tiling north-south.'),
    ('snowbank-pile_0_0', lambda: snowbank('pile'), (1, 1), 'any (kerbs)', dict(solid=[[0, 0]], layer='overlay'),
     'One shovelled heap on its own: ends a run of bank, or sits at a corner.'),
]
FAMILIES = [
    ('arcade-brick-autotile', arcade_brick, True, 'Tanukikoji',
     "Basket-weave red brick with a stone kerb: the arcade's floor. Keep it to Tanukikoji."),
    ('snow-path-autotile', snow_path, False, 'Odori Park',
     "A path trodden through the snow: the snow tile's own texture a shade lower, a soft shadow under the "
     'north and west banks, a lit lip on the south and east ones, boot prints. Opaque (snow outside the edge).'),
    ('susukino-asphalt-autotile', wet_asphalt, True, 'Susukino',
     "Dark wet asphalt with the district's neon lying in it (pink, cyan, amber smears) and a little slush: "
     "Susukino's ground, added with stage 4. Not a road tile - people stand on it. Keep it to Susukino."),
]
SPRITES = {key: (fn, True) for key, fn, *_ in PIECES}      # key: (builder, pixel-double?)
for _fam, _fn, _double, *_ in FAMILIES:
    for _r in ROLES:
        SPRITES[f'{_fam}_{_r}'] = ((lambda r=_r, fn=_fn: fn(r)), _double)


def build():
    built = {}
    for key, (fn, double) in SPRITES.items():
        im = fn()
        if double:
            im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        built[key] = im
    return built


def manifest(built, out):
    """What the rebuild needs to place these, as JSON (nothing here is registered
    in config.json)."""
    sprites = []
    for key, _fn, (w, h), district, m, desc in PIECES:
        im = built[key]
        assert im.size == (w * 64, h * 64), key
        doors = m.get('door') or []
        solid = m.get('solid', [])
        assert all(dc in solid for dc in doors), key
        sprites.append({
            'key': key, 'file': f'gamev2/{SPR}/{key}.png', 'size': [w, h], 'px': list(im.size),
            'anchor': [round(32 / im.width, 6), round(32 / im.height, 6)],
            'door': doors[0] if doors else None, 'doors': doors,
            'solid': solid, 'walk_through': m.get('walk', []),
            'night_halo': bool(m.get('glow')), 'layer': m.get('layer', 'standing'),
            'district': district, 'description': desc,
        })
    doc = {
        'tool': 'gamev2/tools/generate_sapporo_art.py',
        'run': 'cd gamev2 && python3 tools/generate_sapporo_art.py [--sheet out.png] [--scenes dir] [--manifest out.json]'
               '   (any python3 that has Pillow)',
        'notes': [
            "Files are in gamev2/assets/sprites/<key>.png. A cell is 64x64px in the file (art is drawn at 32px per "
            "cell and pixel-doubled, as generate_hokkaido.py / generate_fukuoka_art.py do); 'size' is in cells.",
            'Nothing is registered: config.json, tilePalette, spriteMetadata, prefabs, generators, '
            'check_generators.py and docs are untouched. To register a multi-cell sprite follow '
            'generate_hokkaido.py: spriteMetadata {frameCount:1, anchorX: 32/widthPx, anchorY: 32/heightPx} '
            "(centre of the top-left cell; that is 'anchor'); 1x1 tiles use 0.5/0.5.",
            "'door' / 'doors', 'solid' and 'walk_through' are [col,row] from the sprite's top-left cell. 'solid' is "
            'the suggested footprint (rows above it are roof or sky the player walks behind). A gate lists the '
            "cells you walk through under it in 'walk_through'; only its post cells are solid.",
            "Night: the game has no lit-window or emissive layer. DayNight.buildGlows puts one additive halo on "
            "each CELL whose tile key matches /lamp-post|-lanterns/ (how Fukuoka's yatai-lanterns glow), at the "
            "tile's own cell, so renaming a 5x7 building would light only its top-left corner. 'night_halo': true "
            'marks the keys that match: susukino-neon-lanterns_0_0 and ramen-alley-lanterns_0_0 (both 1x2 posts). '
            'Plan one in front of the neon corner, the karaoke front and the ramen gate; nothing else here glows.',
            'Names on signs (docs/generators-and-checks.md): a sign that copies a famous real one reads its real '
            'name: NIKKA and its king on the neon corner (#485), drawn by hand, and ラーメン横丁 on the ramen '
            'alley\'s gate (#529). The rest are generic words (OMIYAGE, KITA, BAR, kana for '
            'crab / medicine / ramen / karaoke / sushi / snack / Susukino / yakitori / corn / konbini / tanuki). The '
            "star on the station clock is a plain blue five-pointed star (the station's star clock); the KITA "
            "board, the streetcar and the Akarenga carry the red pioneer star, as the Clock Tower's gable does.",
            'A covered Tanukikoji: north row = tanukikoji-shop-* (+ end-sign at the ends), three rows of '
            'arcade-brick street, south row = tanukikoji-south-row-a / -b with its top row over the southern street '
            'row, tanukikoji-gate set in the south row (from Susukino), tanukikoji-rib across a side entrance.',
            'Removed since the first pass: odori-arch_0_0 (replaced by odori-fountain_0_0). tram-rail-* changed '
            'from transparent overlays to opaque ground tiles. snow-sculpture-bear_0_0 changed from 2x2 to 3x2. '
            'sapporo-station-front_0_0 changed from 7x5 to 10x7.',
        ],
        'sprites': sprites,
        'tile_families': [
            {'family': fam, 'roles': list(ROLES), 'files': f'gamev2/{SPR}/{fam}_<role>.png', 'size': [1, 1],
             'px': [64, 64], 'layer': 'ground', 'district': district, 'description': desc}
            for fam, _fn, _double, district, desc in FAMILIES],
        'previews': {
            'sheet': '.agent-queue/shots/sapporo_art_sheet.png',
            'scenes': [f'.agent-queue/shots/sapporo_art_{n}.png'
                       for n in ('station', 'clocktower', 'odori', 'tanukikoji', 'susukino')],
        },
    }
    with open(out, 'w') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print('manifest ->', out, f'({len(sprites)} sprites, {len(FAMILIES)} families)')


# ---- previews (not part of the game) --------------------------------------------
def spr(name):
    return Image.open(f'{SPR}/{name}.png').convert('RGBA')


GRID = ('corner-nw', 'edge-n', 'corner-ne', 'edge-w', 'center', 'edge-e', 'corner-sw', 'edge-s', 'corner-se')


def sheet(built, out):
    """Everything on one snow-coloured sheet, at 4x the drawn size (2x the file)."""
    keys = [k for k, _fn, size, *_ in PIECES if size != (1, 1)]
    lines, line, w = [], [], 0
    for k in keys:
        if w + built[k].width + 24 > 1500 and line:
            lines.append(line); line, w = [], 0
        line.append(k); w += built[k].width + 24
    lines.append(line)
    H = sum(max(built[k].height for k in r) + 40 for r in lines) + 64 * 3 + 60
    im = Image.new('RGBA', (1540, H), rgb('e9eef6'))
    y = 20
    for r in lines:
        h = max(built[k].height for k in r)
        x = 20
        for k in r:
            im.alpha_composite(built[k], (x, y + h - built[k].height))
            x += built[k].width + 24
        y += h + 40
    x = 20
    for fam, *_ in FAMILIES:                                      # each family as a 3x3 patch, on snow
        for i, r in enumerate(GRID):
            im.alpha_composite(built[f'{fam}_{r}'], (x + (i % 3) * 64, y + (i // 3) * 64))
        x += 3 * 64 + 24
    road = spr('road-plain_0_0')                                  # the track where two lines cross, in a road
    plan = ('.v.', 'hch', '.v.')
    for j, row in enumerate(plan):
        for i, ch in enumerate(row):
            name = {'h': 'tram-rail-h_0_0', 'v': 'tram-rail-v_0_0', 'c': 'tram-rail-cross_0_0'}.get(ch)
            im.alpha_composite(built[name] if name else road, (x + i * 64, y + j * 64))
    x += 3 * 64 + 24
    snow = spr('snow-autotile_center')                            # the snowbanks, on snow by a road
    for j in range(3):
        for i in range(4):
            im.alpha_composite(road if (i == 3 or j == 2) else snow, (x + i * 64, y + j * 64))
    for i in range(2):
        im.alpha_composite(built['snowbank-h_0_0'], (x + i * 64, y + 64))
    im.alpha_composite(built['snowbank-pile_0_0'], (x + 2 * 64, y + 64))
    for j in range(1):
        im.alpha_composite(built['snowbank-v_0_0'], (x + 2 * 64, y + j * 64))
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(out)
    print('sheet ->', out, im.size)


class Scene:
    def __init__(self, built, w, h):
        self.b, self.w, self.h = built, w, h
        self.im = Image.new('RGBA', (w * 64, h * 64), CLEAR)
        snow = spr('snow-autotile_center')
        for y in range(h):
            for x in range(w):
                self.im.alpha_composite(snow, (x * 64, y * 64))
        self.things = []

    def get(self, name):
        return self.b[name] if name in self.b else spr(name)

    def floor(self, fam, *rects):
        """An autotile family over the union of (x0, y0, x1, y1) rectangles; a
        cell's role comes from which neighbours are missing."""
        cells = {(x, y) for x0, y0, x1, y1 in rects for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
        for x, y in sorted(cells):
            ns = 'n' if (x, y - 1) not in cells else ('s' if (x, y + 1) not in cells else '')
            ew = 'w' if (x - 1, y) not in cells else ('e' if (x + 1, y) not in cells else '')
            role = 'center' if not (ns or ew) else (f'corner-{ns}{ew}' if ns and ew else f'edge-{ns or ew}')
            self.im.alpha_composite(self.get(f'{fam}_{role}'), (x * 64, y * 64))

    def tile(self, name, x, y):
        self.im.alpha_composite(self.get(name), (x * 64, y * 64))

    def road(self, y, x0, x1, tram=False):
        for x in range(x0, x1 + 1):
            self.tile('road-edge-top_0_0', x, y)
            self.tile('tram-rail-h_0_0' if tram else 'road-div-horizontal_0_0', x, y + 1)
            self.tile('road-edge-bottom_0_0', x, y + 2)

    def put(self, name, x, base):
        """Stand a sprite with its left edge on cell x and its feet on row `base`."""
        self.things.append((base, x, name))

    def save(self, out):
        for base, x, name in sorted(self.things):
            im = self.get(name)
            self.im.alpha_composite(im, (x * 64, (base + 1) * 64 - im.height))
        self.im.save(out)
        print('scene ->', out, self.im.size)


def scenes(built, outdir):
    os.makedirs(outdir, exist_ok=True)
    me = 'james_front_frame_0'
    # Station front: the station across the plaza, the Akarenga to one side, a filler block to the other
    s = Scene(built, 27, 13)
    s.floor('grey-brick-autotile', (5, 8, 18, 9))
    s.road(10, 0, 26)
    s.put('sapporo-office-glass_0_0', 0, 8); s.put('sapporo-station-front_0_0', 6, 7)
    s.put('sapporo-akarenga_0_0', 19, 8)
    for x in (0, 1, 2, 3, 6, 7, 8, 9, 14, 15, 16, 17, 20, 21, 25, 26):
        s.put('snowbank-h_0_0', x, 9)
    s.put('snowbank-pile_0_0', 4, 9); s.put('snowbank-pile_0_0', 22, 9)
    s.put('blue-lamp-post_0_0', 5, 9); s.put('blue-lamp-post_0_0', 18, 9)
    s.put(me, 10, 8); s.put(me, 12, 9); s.put(me, 5, 9); s.put(me, 23, 9); s.put(me, 17, 12)
    s.save(f'{outdir}/sapporo_art_station.png')
    # Clock Tower block: the Clock Tower between a filler block and the konbini, banks along the kerb
    s = Scene(built, 22, 12)
    s.floor('grey-brick-autotile', (0, 8, 21, 8))
    s.road(9, 0, 21)
    s.put('sapporo-office-brick_0_0', 1, 7); s.put('sapporo-clock-tower_0_0', 7, 7)
    s.put('sapporo-konbini_0_0', 15, 7)
    for x in (0, 1, 2, 5, 6, 7, 12, 13, 14, 19, 20, 21):
        s.put('snowbank-h_0_0', x, 8)
    s.put('snowbank-pile_0_0', 3, 8); s.put('snowbank-pile_0_0', 18, 8)
    s.put('blue-lamp-post_0_0', 6, 7); s.put('blue-lamp-post_0_0', 13, 7)
    s.put(me, 9, 8); s.put(me, 4, 8); s.put(me, 16, 8); s.put(me, 11, 11)
    s.save(f'{outdir}/sapporo_art_clocktower.png')
    # Odori Park: sculptures, stalls and the frozen fountain on a trodden path, the TV Tower at the east end
    s = Scene(built, 24, 14)
    s.floor('snow-path-autotile', (0, 10, 18, 11), (9, 5, 10, 9))
    s.floor('grey-brick-autotile', (18, 9, 23, 13))
    s.put('sapporo-tv-tower_0_0', 18, 12)
    s.put('snow-sculpture-castle_0_0', 2, 8); s.put('snow-sculpture-tanuki_0_0', 12, 8)
    s.put('snow-sculpture-bear_0_0', 14, 9)
    s.put('odori-fountain_0_0', 6, 9)
    s.put('snowfest-stall-corn_0_0', 1, 13); s.put('snowfest-stall-drinks_0_0', 5, 13)
    for x in (0, 11, 17):
        s.put('odori-lamp-post_0_0', x, 9)
    for x in (9, 13):
        s.put('odori-bench_0_0', x, 12)
    s.put(me, 9, 7); s.put(me, 4, 10); s.put(me, 13, 10); s.put(me, 16, 10); s.put(me, 3, 13)
    s.save(f'{outdir}/sapporo_art_odori.png')
    # Tanukikoji: shops along the north side, the south row's roof over the street, the gate and a rib
    s = Scene(built, 20, 11)
    s.floor('arcade-brick-autotile', (0, 5, 19, 7), (7, 8, 8, 9), (11, 2, 12, 4))
    s.put('tanukikoji-end-sign_0_0', 0, 4)
    for i, shop in enumerate(('souvenir', 'crab', 'drug')):
        s.put(f'tanukikoji-shop-{shop}_0_0', 1 + i * 3, 4)
    s.put('tanukikoji-rib_0_0', 10, 4)
    s.put('tanukikoji-shop-crab_0_0', 14, 4); s.put('tanukikoji-shop-souvenir_0_0', 17, 4)
    for i, x in enumerate((0, 3, 10, 13, 16)):
        s.put(f'tanukikoji-south-row-{"ab"[i % 2]}_0_0', x, 9)
    s.put('tanukikoji-gate_0_0', 6, 9)
    s.put(me, 5, 5); s.put(me, 8, 6); s.put(me, 15, 6); s.put(me, 12, 4); s.put(me, 8, 10)
    s.save(f'{outdir}/sapporo_art_tanukikoji.png')
    # Susukino: the neon corner on the crossing, the streetcar on its track, ramen alley and karaoke
    s = Scene(built, 22, 13)
    s.road(9, 0, 21, tram=True)
    s.put('susukino-karaoke_0_0', 0, 8); s.put('susukino-ramen-gate_0_0', 4, 8)
    s.put('ramen-alley-lanterns_0_0', 7, 8)
    s.put('susukino-neon-corner_0_0', 8, 8); s.put('susukino-neon-lanterns_0_0', 13, 8)
    s.put('sapporo-konbini_0_0', 14, 8)
    s.put('tram-pole_0_0', 19, 8); s.put('tram-pole_0_0', 1, 12)
    s.put('sapporo-streetcar_0_0', 9, 10)
    for x in (4, 5, 6, 7, 12, 13, 14, 15):
        s.put('snowbank-h_0_0', x, 12)
    s.put('snowbank-pile_0_0', 8, 12); s.put('snowbank-pile_0_0', 11, 12)
    s.put(me, 5, 8); s.put(me, 10, 8); s.put(me, 9, 12); s.put(me, 18, 12)
    s.save(f'{outdir}/sapporo_art_susukino.png')


def register(built, path='config.json'):
    """spriteMetadata and tileNames for every sprite (the anchor is the centre of
    the top-left cell; a ground tile's is its own centre). Rewrites config.json
    only if something changed, so a re-run is a no-op."""
    cfg = json.load(open(path))
    before = json.dumps(cfg, sort_keys=True)
    for key, im in built.items():
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        cfg.setdefault('tileNames', {})[key] = key.rsplit('_', 1)[0] if 'autotile' in key else key[:-len('_0_0')]
    if json.dumps(cfg, sort_keys=True) != before:
        json.dump(cfg, open(path, 'w'), indent=2, sort_keys=True)


def save_png(im, path):
    """Write im unless the file already holds these pixels, so a rerun leaves the
    committed PNGs byte for byte as they are whatever Pillow's encoder does."""
    if os.path.exists(path):
        with Image.open(path) as old:
            if old.size == im.size and old.convert('RGBA').tobytes() == im.convert('RGBA').tobytes():
                return False
    im.save(path)
    return True


def main():
    built = build()
    for key, im in built.items():
        save_png(im, f'{SPR}/{key}.png')
        if 'autotile' not in key:
            print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')
    print(', '.join(f[0] for f in FAMILIES) + f': {len(ROLES)} roles each')
    register(built)
    for flag, fn in (('--sheet', sheet), ('--scenes', scenes), ('--manifest', manifest)):
        if flag in sys.argv:
            fn(built, sys.argv[sys.argv.index(flag) + 1])


if __name__ == '__main__':
    main()
