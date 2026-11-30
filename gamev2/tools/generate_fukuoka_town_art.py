#!/usr/bin/env python3
"""generate_fukuoka_town_art.py — Fukuoka's own town pieces, drawn ahead of its rebuild (issue #219).

tools/generate_fukuoka_art.py gave Fukuoka its landmarks (the tower, the yatai,
the Yamakasa float, Canal City and its fountain, Dazaifu's hall, bridge and
plum). Everything between them is shared kit: the station is a townhouse,
there are three stock high-rises, a generic east block, the machiya row and a
small pagoda. These are the pieces the rebuild replaces that kit with, in the
style of generate_sapporo_art.py: shaded pixel art in the GuttyKreum palette,
drawn at 32px per cell and pixel-doubled, lit from the west, a 1px ink outline.
Mid November: mild, NO snow, the Christmas illuminations going up.

Hakata Station
  fukuoka-hakata-station_0_0      9x6  the wide charcoal-tile station front: the
                                       big clock, a roof garden, a glass canopy
  fukuoka-xmas-hut-wine_0_0       3x3  the forecourt's Christmas market: timber
  fukuoka-xmas-hut-wurst_0_0      3x3  huts under fir garlands and string lights
  fukuoka-xmas-hut-gifts_0_0      3x3  (mulled wine, sausages, ornaments)
  fukuoka-xmas-tree_0_0           3x5  the market's tall lit tree
  fukuoka-illumination-arch_0_0   3x3  a fir-garland arch of lights, walked under
  fukuoka-ramen-shop_0_0          3x4  a tonkotsu ramen shop: a red noren, a
                                       steel flue with stepped steam
  fukuoka-mentaiko-shop_0_0       3x3  a mentaiko (spiced cod roe) shop
Nakasu
  fukuoka-neon-bar_0_0            6x4  a bar building of stacked signs, to face the river
  fukuoka-pub_0_0                 4x4  the mock-Tudor pub
  fukuoka-river-rail_0_0          1x1  the riverside railing, and the same with a
  fukuoka-river-rail-lanterns_0_0 1x2  lantern post (it gets the lantern halo)
  fukuoka-nakasu-gate_0_0         4x4  the district's neon gate sign, walked under
Canal City (canal-city_0_0 is already its own and has its arch: not redrawn)
  fukuoka-canal_0_0 / -jets       1x2  a strip of the mall's canal between red copings
  fukuoka-canal-end-e/-w_0_0      1x2  and cream sett quays; with fountain jets; its ends
  fukuoka-canal-bridge_0_0        1x2  a footbridge over it (flat, walked on)
Old Hakata
  fukuoka-tochoji-hall_0_0        5x4  Tochoji's low wooden hall, the great-buddha plaque
  fukuoka-hakata-ori-shop_0_0     4x4  a Hakata-ori textile merchant's front
  fukuoka-senbei-shop_0_0         3x4  a rice-cracker shop, its griddle on the street
  fukuoka-hakata-bei*_0_0              the Hakata-bei wall, stones and broken roof
                                       tiles set in clay under rows of roof tile,
                                       in the house look (tools/house_look.py):
                                       straight, -stop-e, -stop-w (1x2); -corner-e,
                                       -corner-w, -v, -top, -end (1x3); every piece's
                                       courses carry on into its neighbour's
Momochi
  fukuoka-beach-house_0_0         4x3  a seaside cafe
  fukuoka-beach-umbrella-a/-b_0_0 2x2  a parasol with a lounger / with a towel
  fukuoka-lifeguard-chair_0_0     2x3  the lifeguard's high chair
  fukuoka-wet-sand-<shape>_0_0    1x1  the beach's wet edge and the foam line, and
  fukuoka-shallows-<shape>_0_0    1x1  ankle-deep water over sand (walkable); twelve
                                       shapes each: e, w, n, s, outer-*, inner-*
Dazaifu
  fukuoka-umegae-stall_0_0        3x3  an umegae-mochi stall with its griddle
  fukuoka-lattice-cafe_0_0        4x4  the Starbucks behind its woven timber lattice
  fukuoka-stone-lantern_0_0       1x2  the approach's stone lantern
  fukuoka-ox-statue_0_0           2x2  the shrine's bronze ox
  fukuoka-hedge*_0_0              1x1  a sasanqua hedge in leafy clumps: straight, -v, four
                                       corners, four ends
Ground (9 autotile roles each, opaque)
  fukuoka-station-plaza-autotile_*     the forecourt: pale granite, charcoal insets
  fukuoka-riverwalk-autotile_*         Nakasu's promenade: mauve herringbone brick
  fukuoka-canal-paving-autotile_*      Canal City: warm fan-laid setts
  fukuoka-beach-autotile_*             Momochi: rippled sand

This tool writes the PNGs into assets/sprites/ and NOTHING else: no config.json,
no prefabs. generate_fukuoka_art.py and its sprites are untouched.

Deterministic (no randomness, no clock): two runs give byte-identical files.
Needs Pillow. Run from gamev2/:
    python3 tools/generate_fukuoka_town_art.py [--sheet sheet.png] [--scenes dir] [--manifest out.json]
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_hokkaido import (rgb, canvas, outline, CLEAR, INK, NAVY, CREAM_DK,          # noqa: E402
                               WHITE, GLASS, GLASS_HI, WOOD_DK, STONE, STONE_LO, STONE_DK, GOLD, AMBER)
from generate_sendai_art import blob, BRONZE, BRONZE_HI, BRONZE_LO                          # noqa: E402
from generate_sapporo_art import glyphs, glazing, glass_door, lantern, star                 # noqa: E402
from generate_kanazawa_art import FONT as _FONT, KANA as _KANA, h3, curve_rows, night, roof, shade   # noqa: E402
from generate_sendai_town_art import bar, glyph, puff, grounded, family                     # noqa: E402
import house_look as hl                                                                     # noqa: E402
from generate_sendai_art import foliage, LEAF                                               # noqa: E402
from house_look import tone                                                                 # noqa: E402

SPR = 'assets/sprites'
ROLES = ('center', 'edge-n', 'edge-s', 'edge-e', 'edge-w',
         'corner-ne', 'corner-nw', 'corner-se', 'corner-sw')

# ---- Fukuoka's colours ------------------------------------------------------------
CH, CH_HI, CH_LO, CH_DK = rgb('5a5662'), rgb('7c7886'), rgb('423f4a'), rgb('2b2932')         # the station's charcoal tile
BRZ, BRZ_HI, BRZ_LO = rgb('b08a52'), rgb('dcb878'), rgb('7a5a32')                             # its bronze trim
WARM, LIT = rgb('f6dc8c'), rgb('f2c66a')
PAPER, PAPER_LO = rgb('f1e9d6'), rgb('cfc4aa')
SOOT, SOOT_LO = rgb('2b2a30'), rgb('1a191e')
FIR, FIR_HI, FIR_LO, FIR_DK = rgb('3f7350'), rgb('5f9a62'), rgb('2d5744'), rgb('1f3f38')     # fir garland, the tree
HONEY, HONEY_HI, HONEY_LO, HONEY_DK = rgb('c99560'), rgb('e6ba84'), rgb('9c6c42'), rgb('6c4830')   # the huts' timber
XRED, XRED_HI, XRED_LO = rgb('c2403a'), rgb('e46a58'), rgb('8c2a30')                          # Christmas red
VERM, VERM_HI, VERM_LO = rgb('d4503a'), rgb('ee7a5c'), rgb('9c3628')
ROE, ROE_HI, ROE_LO = rgb('ee7f76'), rgb('fbb3a6'), rgb('c4524e')                             # mentaiko pink
IBUSHI_P = (rgb('7d838c'), rgb('5c606b'), rgb('abb1ba'), rgb('41444f'))       # Hakata's silver-grey smoked tile
TOCHO_P = (rgb('756c6a'), rgb('554d4f'), rgb('a1968f'), rgb('3a3438'))        # the temple's older brown-grey tile
CEDAR, CEDAR_HI, CEDAR_LO, CEDAR_DK = rgb('c69a66'), rgb('e3bf8c'), rgb('9a7148'), rgb('6a4a32')   # unpainted cedar
DWOOD, DWOOD_HI, DWOOD_LO, DWOOD_DK = rgb('6f5144'), rgb('8f6c58'), rgb('4f3832'), rgb('342526')   # old dark timber
PLASTER, PLASTER_LO, PLASTER_SH = rgb('f4f1ea'), rgb('d3cdc2'), rgb('b4aea6')
CLAY, CLAY_HI, CLAY_LO, CLAY_DK = rgb('c8ab82'), rgb('dcc39c'), rgb('a98b64'), rgb('86694c')       # the wall's clay
INDIGO, INDIGO_HI, INDIGO_LO = rgb('2c3d6a'), rgb('4b6396'), rgb('1e2a4c')
NEON_PK, NEON_CY, NEON_YL, NEON_GR, NEON_VI = rgb('ff5fa8'), rgb('5fe6f0'), rgb('ffd84a'), rgb('7cf08a'), rgb('b98cff')
PLUM, PLUM_HI, PLUM_LO, PLUM_DK = rgb('3a2f44'), rgb('554866'), rgb('2a2233'), rgb('1c1724')       # the bar's dark tile
PUBG, PUBG_HI, PUBG_LO = rgb('2f5a48'), rgb('4a7c62'), rgb('1f3f36')                               # the pub's green
SAND, SAND_HI, SAND_LO, SAND_WET = rgb('ead7a8'), rgb('f6e8c2'), rgb('d6c08e'), rgb('c2a67a')
SEA, SEA_SH, SEA_HI = rgb('425faa'), rgb('5f97c8'), rgb('8ec2fa')             # pond-autotile's own blue, the shallows
TEAL, TEAL_HI, TEAL_LO = rgb('3f9fb0'), rgb('8fdbe0'), rgb('2f7f96')          # the canal's water, the cafe's trim
TERRA, TERRA_HI, TERRA_LO = rgb('c8674a'), rgb('e08a66'), rgb('9c4a3a')       # Canal City's red
GRAN, GRAN_HI, GRAN_LO, GRAN_DK = rgb('a9aeb2'), rgb('d2d7da'), rgb('7c8089'), rgb('545866')
SKIN = rgb('e8b99a')

FONT = dict(_FONT)
FONT.update({
    'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
    'V': ['#...#', '#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..'],
})
KANA = dict(_KANA)
KANA.update({      # ナ ハ ツ セ ベ モ, for ナカス, ハカタオリ, トンコツ, センベイ, ウメモチ
    'na': ['...#...', '...#...', '#######', '...#...', '...#...', '..#....', '.#.....'],
    'ha': ['.......', '..#.#..', '..#.#..', '.#...#.', '.#...#.', '#.....#', '#.....#'],
    'tsu': ['.......', '#.#...#', '#.#...#', '.....#.', '....#..', '...#...', '.##....'],
    'se': ['..#....', '..#....', '#######', '..#...#', '..#..#.', '..#....', '...####'],
    'be': ['....#.#', '.....#.', '..#....', '.#.#...', '#...#..', '.....#.', '......#'],
    'mo': ['.#####.', '..#....', '..#....', '#######', '..#....', '..#....', '...####'],
})
DAI = ['...#...', '...#...', '#######', '...#...', '..#.#..', '.#...#.', '#.....#']       # 大, hand-set
BUTSU = ['..#..#.', '.#...#.', '##..#..', '.#..#..', '.#.#..#', '.#.####', '.#....#']     # 仏, hand-set


def text(d, s, x, y, fill, scale=1, vertical=False):
    glyphs(d, [FONT[c] for c in s], x, y, fill, scale, 1, vertical)


def kana(d, names, x, y, fill, scale=1, vertical=False):
    glyphs(d, [KANA['vbar' if (vertical and n == 'bar') else n] for n in names], x, y, fill, scale, 1, vertical)


def text_w(s, scale=1):
    return (len(s) * 6 - 1) * scale


def kana_w(n, scale=1):
    return (n * 8 - 1) * scale


def ctext(d, s, cx, y, fill, scale=1):
    text(d, s, cx - text_w(s, scale) // 2, y, fill, scale)


def ckana(d, names, cx, y, fill, scale=1):
    kana(d, names, cx - kana_w(len(names), scale) // 2, y, fill, scale)


# ---- helpers ----------------------------------------------------------------------
def px_rect(d, x0, y0, x1, y1, fn):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d.point((x, y), fill=fn(x, y))


def planks(d, x0, y0, x1, y1, pal, w=6, seed=0, horizontal=False):
    """Boards: a lit arris, a dark joint, the odd knot."""
    base, hi, lo, dk = pal
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u = ((y - y0) if horizontal else (x - x0)) % w
            v = (x if horizontal else y)
            b = ((y - y0) if horizontal else (x - x0)) // w
            if u == w - 1:
                c = dk
            elif u == 0:
                c = hi
            elif h3(b, v // 3, 9 + seed) < 14:
                c = lo
            else:
                c = base if (b + seed) % 3 else (lo if u > w // 2 else base)
            d.point((x, y), fill=c)


def bulbs(d, pts, cols, step=1):
    """A string of fairy lights along a list of points."""
    for i, (x, y) in enumerate(pts):
        if i % step == 0:
            d.point((x, y), fill=cols[(i // step) % len(cols)])


GOLD_BULBS = (rgb('fff2b0'), rgb('ffd24a'))


def person(d, x, y, coat, hat=None, hat_trim=None):
    """A shopkeeper behind a counter: head and shoulders, 9px wide, at (x, y)."""
    d.rectangle([x + 1, y + 9, x + 9, y + 18], fill=coat)
    d.rectangle([x + 2, y + 2, x + 8, y + 9], fill=SKIN)
    d.rectangle([x + 2, y, x + 8, y + 2], fill=hat or rgb('3a2c2a'))
    if hat_trim:
        d.line([(x + 1, y + 3), (x + 9, y + 3)], fill=hat_trim)
    d.point((x + 4, y + 6), fill=INK); d.point((x + 7, y + 6), fill=INK)


def lit_window(d, x0, y0, x1, y1, frame, bars=(1, 1), glow=None):
    """A lamplit window: a frame, warm glass, glazing bars."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=glow or WARM)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=WHITE)
    nx, ny = bars
    for k in range(1, nx + 1):
        x = x0 + round((x1 - x0) * k / (nx + 1))
        d.line([(x, y0 + 1), (x, y1 - 1)], fill=frame)
    for k in range(1, ny + 1):
        y = y0 + round((y1 - y0) * k / (ny + 1))
        d.line([(x0 + 1, y), (x1 - 1, y)], fill=frame)


def noren(d, x0, y0, x1, y1, body, hi, lo, slits=3):
    """A shop curtain on its pole: panels, the hem lifting between them."""
    d.line([(x0 - 1, y0 - 1), (x1 + 1, y0 - 1)], fill=WOOD_DK)
    d.rectangle([x0, y0, x1, y1], fill=body)
    d.line([(x0, y0), (x1, y0)], fill=hi)
    w = (x1 - x0 + 1) / slits
    for k in range(slits):
        a = round(x0 + k * w)
        d.line([(a, y0 + 1), (a, y1)], fill=hi)
        if k:
            d.line([(a - 1, y0 + 3), (a - 1, y1)], fill=lo)
            d.point((a - 1, y1), fill=SOOT_LO); d.point((a, y1), fill=SOOT_LO)
    d.line([(x1, y0 + 1), (x1, y1)], fill=lo)


def footing(d, x0, x1, y, h=4, c=GRAN_LO, hi=GRAN_HI):
    d.rectangle([x0, y, x1, y + h - 1], fill=c)
    d.line([(x0, y), (x1, y)], fill=hi)


# ==============================================================================
# Hakata Station
# ==============================================================================
def tile_wall(d, x0, y0, x1, y1):
    """The station's skin: charcoal ceramic panels, 8 x 6, a lit upper arris."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u, v = (x - x0) % 8, (y - y0) % 6
            if v == 5 or u == 7:
                c = CH_LO
            elif v == 0:
                c = CH_HI if h3(x // 8, y // 6, 4) < 150 else CH
            else:
                c = CH if h3(x // 8, y // 6, 1) > 40 else rgb('64606e')
            d.point((x, y), fill=c)


from generate_sendai_art import pane, NEEDLE, LEAF                  # noqa: E402  (dark glass and its glare; fir; a tree)

# The station front and the Christmas market (#353): the pack's colours only, the station's charcoal tile apart.
X_SHADE = rgb('2a3151', 90)                                       # a shadow on the paving
X_GOLD_DK, X_GOLD_LO, X_LAMP, X_LAMP_HI = (tone('gold', i) for i in range(4))      # 86624f a7843b c6a663 f3d890
X_WHITE, X_PAPER, X_PAPER_LO = rgb('fafcfd'), rgb('e4cecc'), rgb('be9e8c')
X_STEEL = [tone('steel', i) for i in range(6)]                    # 2a2636 47485d 575f79 848295 a4b0b5 dae2e4
X_REDS = [tone('red', i) for i in range(4)]                       # 8a3a22 aa4d31 d16b56 e78d7b
X_GREENS = [tone('green', i) for i in range(5)]                   # 2e4040 395050 506b6b 6c8e7f 93c297
X_BLUES = [tone('blue', i) for i in range(6)]                     # 172459 314b8e 425faa 5a86de 7db9fa bbe9ff
X_TIMBER, X_TIMBER_HI, X_TIMBER_LO, X_TIMBER_DK = rgb('bb8971'), rgb('d7af9e'), rgb('aa775f'), rgb('7f513b')
X_BARK, X_BARK_LO = rgb('7f513b'), rgb('594b45')
X_SKIN, X_HAIR, X_PINK = rgb('d7b6ab'), rgb('1b1e2a'), rgb('ff9b92')
X_BULBS = (X_LAMP_HI, X_REDS[2], X_LAMP_HI, X_LAMP)                 # a string of lights

X_STAR = {'big': ['......o......', '......o......', '.....oHo.....', '.....HHo.....', 'oooooHHooooo.', '.oHHHHHHooL..',
                  '..oHHHooooL..', '...oHoooLL...', '...oooooLL...', '..oooLLoooL..', '..ooL...LoL..', '.oL.......LL.',
                  '.L.........L.'],
          'mid': ['....o....', '....o....', '...oHo...', 'oooHHoooL', '.oHHooLL.', '..oooLL..', '..ooLoL..', '.oL...LL.',
                  '.L.....L.'],
          'small': ['...o...', '...H...', 'ooHHooL', '.oHoLL.', '..ooL..', '.oL.LL.', '.L...L.']}


def x_star(im, cx, cy, size):
    """A hand-set gold star, its centre at (cx, cy): lit on the upper left."""
    pic = hl.pixmap(X_STAR[size], {'o': X_LAMP, 'H': X_LAMP_HI, 'L': X_GOLD_LO})
    hl.stamp(im, pic, cx - pic.width // 2, cy - pic.height // 2)


def x_shadow(px, x0, x1, y0, insets):
    """The piece's shadow on the paving, a row per inset, only where nothing is drawn."""
    for y, inset in enumerate(insets, y0):
        for x in range(x0 + inset, x1 - inset + 1):
            if not px[x, y][3]:
                px[x, y] = X_SHADE


def x_slant(d, x0, y0, x1, y1, w, c):
    """A slanted stroke, a point at a time."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for n in range(steps + 1):
        x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
        d.rectangle([x, y, x + w - 1, y], fill=c)


def x_bauble(d, x, y, ramp):
    """A 5px glass ball: (lit, base, shade)."""
    d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=ramp[1]); d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=ramp[1])
    d.rectangle([x + 1, y + 1, x + 2, y + 1], fill=ramp[2]); d.rectangle([x, y + 2, x + 1, y + 2], fill=ramp[2])
    d.point((x - 1, y - 1), fill=ramp[0])


X_BALLS = ((X_REDS[3], X_REDS[2], X_REDS[1]), (X_BLUES[4], X_BLUES[3], X_BLUES[2]), (X_LAMP_HI, X_LAMP, X_GOLD_LO),
           (X_WHITE, X_PAPER, X_PAPER_LO), (X_WHITE, X_PINK, X_REDS[3]))


def x_bow(d, x, y):
    """A red bow, 11 x 7, its knot at (x, y)."""
    d.rectangle([x - 5, y - 2, x - 2, y + 2], fill=X_REDS[2]); d.rectangle([x - 5, y - 2, x - 2, y - 2], fill=X_REDS[3])
    d.rectangle([x + 2, y - 2, x + 5, y + 2], fill=X_REDS[1]); d.rectangle([x + 2, y + 2, x + 5, y + 2], fill=X_REDS[0])
    d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=X_REDS[2])
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=X_REDS[3]); d.point((x + 1, y + 1), fill=X_REDS[1])
    d.rectangle([x - 2, y + 2, x - 2, y + 4], fill=X_REDS[1]); d.rectangle([x + 2, y + 2, x + 2, y + 4], fill=X_REDS[0])


def x_garland(d, x0, x1, y, depth=3, seed=0):
    """A swag of fir along an eave: ragged, lit along its top, lights in it, a red bow where it is tied."""
    for x in range(x0, x1 + 1):
        t = (x - x0) % 16
        sag = round(depth * math.sin(math.pi * t / 16))
        for k in range(3):
            c = X_GREENS[4] if k == 0 and h3(x, k, seed) < 110 else (X_GREENS[1] if k == 2 else X_GREENS[3 if k == 0 else 2])
            d.point((x, y + sag + k), fill=c)
        if h3(x, 3, seed) < 60:
            d.point((x, y + sag + 3), fill=X_GREENS[1])
        if (x - x0) % 4 == 1:
            d.point((x, y + sag + 1), fill=X_BULBS[((x - x0) // 4) % 4])
    for x in range(x0, x1 + 1, 16):
        d.rectangle([x - 1, y, x + 1, y + 2], fill=X_REDS[2]); d.point((x - 1, y), fill=X_REDS[3])
        d.point((x + 1, y + 2), fill=X_REDS[1])


def x_keeper(d, x, y, coat, hat, trim=None):
    """A keeper behind the counter: head and shoulders, 9px wide, at (x, y). coat and hat are (base, shade)."""
    d.rectangle([x + 1, y + 9, x + 9, y + 18], fill=coat[0]); d.rectangle([x + 8, y + 9, x + 9, y + 18], fill=coat[1])
    d.rectangle([x + 2, y + 2, x + 8, y + 9], fill=X_SKIN)
    d.rectangle([x + 2, y, x + 8, y + 2], fill=hat[0]); d.rectangle([x + 7, y, x + 8, y + 2], fill=hat[1])
    if trim:
        d.rectangle([x + 1, y + 3, x + 9, y + 3], fill=trim)
    d.point((x + 4, y + 6), fill=X_HAIR); d.point((x + 7, y + 6), fill=X_HAIR)


def louvre_skin(d, x0, y0, x1, y1):
    """The fins in the charcoal tile's own tones; the string at each floor and the lamplight between the fins
    in the pack's dim gold."""
    for y in range(y0, y1 + 1):
        v = (y - y0) % 18
        for x in range(x0, x1 + 1):
            u = (x - x0) % 4
            bay, flo = (x - x0) // 24, (y - y0) // 18
            if v == 17:
                c = CH_DK
            elif v == 0:
                c = X_GOLD_DK if (x - x0) % 24 < 23 else CH_DK
            elif u == 0:
                c = CH_HI if v < 9 else CH
            elif u == 1:
                c = CH if v < 9 else CH_LO
            else:
                lit = h3(bay, flo, 21) < 50
                c = (X_GOLD_LO if u == 2 else X_GOLD_DK) if lit and 2 < v < 16 else CH_DK
            d.point((x, y), fill=c)


CLOCK_MARKS = ((0, -18), (9, -16), (16, -9), (18, 0), (16, 9), (9, 16), (0, 18), (-9, 16), (-16, 9), (-18, 0),
               (-16, -9), (-9, -16))


def clock(d, px, cx, cy, r):
    """The big clock, a pixel at a time: a dim gold ring lit on the upper left, a white face shaded on the lower right."""
    for y in range(cy - r - 6, cy + r + 7):
        for x in range(cx - r - 6, cx + r + 7):
            dx, dy = x - cx, y - cy
            q = dx * dx + dy * dy
            if q > (r + 6) * (r + 6):
                continue
            if q > (r + 3) * (r + 3) + 3:
                c = CH_DK                                         # the recess it sits in
            elif q > (r + 2) * (r + 2):
                c = X_GOLD_DK
            elif q > r * r:
                c = X_LAMP_HI if dx + dy < -24 else (X_LAMP if dx + dy < 0 else X_GOLD_LO)
            elif q > (r - 1) * (r - 1) and dx + dy < 0:
                c = X_PAPER_LO                                    # the ring's shadow on the face
            elif dx + dy > 12 or (dx + dy == 12 and (x + y) % 2) or (dx + dy == 11 and x % 2):
                c = X_PAPER
            else:
                c = X_WHITE
            px[x, y] = c
    for k, (dx, dy) in enumerate(CLOCK_MARKS):
        if k % 3 == 0:
            d.rectangle([cx + dx - 1, cy + dy - 1, cx + dx, cy + dy], fill=X_STEEL[0])
        else:
            d.point((cx + dx, cy + dy), fill=X_STEEL[2])
    x_slant(d, cx - 10, cy - 7, cx, cy, 2, X_STEEL[0])           # ten past ten
    x_slant(d, cx, cy, cx + 11, cy - 11, 1, X_STEEL[0])
    x_slant(d, cx, cy, cx + 1, cy + 12, 1, X_REDS[1])
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=X_GOLD_DK); d.point((cx, cy), fill=X_LAMP)


ST_GINKGO = [rgb(c) for c in ('f3d890', 'c6a663', 'a7843b', '83af6f', '508582', '3c396d')]        # a tree turned gold
ST_MAPLE = [rgb(c) for c in ('e78d7b', 'd16b56', 'aa4d31', '8a3a22', '508582', '3c396d')]         # turned red
ST_BACK = ((12, 6), (40, 7), (66, 6), (90, 7), (116, 6), (168, 6), (192, 7), (262, 6), (280, 5))  # (x, radius)
ST_FRONT = ((25, 9, LEAF), (54, 8, ST_GINKGO), (79, 9, LEAF), (104, 8, ST_MAPLE), (180, 9, LEAF), (204, 8, ST_GINKGO),
            (272, 8, ST_MAPLE))
ST_COLUMNS = (2, 48, 94, 190, 236, 282)
ST_GOODS = (X_REDS[2], X_BLUES[3], X_GREENS[3], X_LAMP, X_REDS[3], X_PAPER)


def hakata_station():
    im, d = canvas(9, 6)                 # 288 x 192
    px = im.load()
    # ---- the roof garden: clipped trees in ragged clumps, a pergola, the rooftop shrine and its torii ----
    for i, (x, r) in enumerate(ST_BACK):
        d.rectangle([x - 1, 23, x, 27], fill=X_BARK)
        foliage(im, [(x, 24 - r, r, r)], LEAF, 20 + i)
    for i, (x, r, ramp) in enumerate(ST_FRONT):
        d.rectangle([x - 1, 26, x, 30], fill=X_BARK)
        foliage(im, [(x + 3, 26 - r, r - 2, r - 2), (x - 2, 27 - r, r, r - 1)], ramp, i)
    for x in (130, 143, 156):                                     # a pergola over the middle, wisteria gone gold
        d.rectangle([x, 14, x + 1, 30], fill=X_PAPER); d.rectangle([x + 1, 14, x + 1, 30], fill=X_PAPER_LO)
    d.rectangle([126, 12, 161, 14], fill=X_PAPER); d.rectangle([126, 12, 161, 12], fill=X_WHITE)
    d.rectangle([126, 14, 161, 14], fill=X_PAPER_LO)
    for x in range(127, 161, 2):
        d.point((x, 15 + h3(x, 1, 5) % 3), fill=X_LAMP if x % 4 else X_GREENS[3])
        d.point((x, 11), fill=X_GREENS[3] if x % 6 else X_LAMP)
    # the shrine: a small cypress hall under a copper roof seen from above, the vermilion torii before it
    d.rectangle([243, 17, 255, 30], fill=X_PAPER_LO); d.rectangle([243, 17, 243, 30], fill=X_PAPER)
    d.rectangle([254, 17, 255, 30], fill=X_GOLD_DK); d.rectangle([247, 21, 251, 30], fill=X_STEEL[0])
    for y in range(7, 18):
        half = 4 + (y - 7)
        for x in range(249 - half, 249 + half + 1):
            c = X_GREENS[3] if x < 249 else X_GREENS[2]
            if (y - 7) % 3 == 2:
                c = X_GREENS[2] if x < 249 else X_GREENS[1]
            if y == 17:
                c = X_GREENS[1]
            px[x, y] = c
        px[249 - half, y] = X_GREENS[4]
    d.rectangle([246, 5, 252, 6], fill=X_GREENS[1]); d.rectangle([246, 5, 252, 5], fill=X_GREENS[4])
    d.point((249, 4), fill=X_LAMP)
    tx = 226
    d.rectangle([tx - 12, 6, tx + 12, 8], fill=X_STEEL[0]); d.rectangle([tx - 12, 6, tx + 12, 6], fill=X_STEEL[2])
    d.rectangle([tx - 11, 9, tx + 11, 11], fill=X_REDS[1]); d.rectangle([tx - 11, 9, tx + 11, 9], fill=X_REDS[2])
    d.rectangle([tx - 9, 16, tx + 9, 17], fill=X_REDS[1]); d.rectangle([tx - 1, 12, tx + 1, 15], fill=X_STEEL[0])
    for x0 in (tx - 8, tx + 6):
        d.rectangle([x0, 12, x0 + 2, 30], fill=X_REDS[1]); d.rectangle([x0, 12, x0, 30], fill=X_REDS[2])
        d.rectangle([x0 + 2, 12, x0 + 2, 30], fill=X_REDS[0])
    # the parapet, a low hedge behind its rail
    d.rectangle([4, 26, 283, 28], fill=X_GREENS[2])
    for x in range(4, 284):
        if h3(x, 2, 7) < 90:
            d.point((x, 26), fill=X_GREENS[3])
        if h3(x, 5, 7) < 60:
            d.point((x, 28), fill=X_GREENS[1])
    d.rectangle([2, 29, 285, 35], fill=X_STEEL[4]); d.rectangle([2, 29, 285, 29], fill=X_STEEL[5])
    d.rectangle([2, 33, 285, 34], fill=X_STEEL[3]); d.rectangle([2, 35, 285, 35], fill=X_STEEL[2])
    for x in range(2, 286):
        if x % 2:
            px[x, 32] = X_STEEL[3]
    for x in range(4, 285, 6):
        d.rectangle([x, 24, x, 28], fill=X_STEEL[3])
    d.rectangle([4, 24, 283, 24], fill=X_STEEL[4])
    # ---- the front: a plain attic band of charcoal tile, the louvred skin under it -------------
    tile_wall(d, 4, 36, 283, 57)
    louvre_skin(d, 4, 58, 283, 113)
    d.rectangle([4, 36, 4, 113], fill=CH_HI); d.rectangle([281, 36, 283, 113], fill=CH_LO)
    d.rectangle([4, 57, 283, 57], fill=CH_DK)
    text(d, 'HAKATA', 23, 41, CH_DK, 2); text(d, 'HAKATA', 22, 40, X_LAMP_HI, 2)
    kana(d, ['ha', 'ka', 'ta'], 207, 41, CH_DK, 2); kana(d, ['ha', 'ka', 'ta'], 206, 40, X_LAMP_HI, 2)
    clock(d, px, 144, 69, 21)
    # ---- the glass canopy: a real roof, a cell deep, seen from above and in front ----------------
    for y in range(114, 141):
        e = 7 * (y - 114) // 26
        xa, xb = 8 - e, 279 + e
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                c = X_WHITE
            elif y in (114, 123, 132):
                c = X_STEEL[5]
            else:
                c = X_BLUES[2] if y < 118 else (X_BLUES[3] if y < 127 else X_BLUES[4])
                if y in (118, 127) and (x + y) % 2:
                    c = X_BLUES[2] if y == 118 else X_BLUES[3]
                if (x + 2 * (140 - y)) % 46 < 7 and y > 115:
                    c = X_BLUES[5] if y >= 127 else X_BLUES[4]    # the sky's glare, slanting up to the right
            px[x, y] = c
    for i in range(-11, 12):                                      # the glazing bars fan out toward the eave
        for y in range(114, 141):
            off = (abs(i) * (135 * 26 + 7 * (y - 114)) + 156) // 312
            px[144 + (off if i > 0 else -off), y] = X_WHITE
    d.rectangle([0, 141, 287, 143], fill=X_WHITE); d.rectangle([0, 143, 287, 143], fill=X_STEEL[5])
    d.rectangle([0, 144, 287, 144], fill=X_STEEL[4]); d.rectangle([0, 145, 287, 145], fill=X_STEEL[1])
    # ---- under the canopy, in its shade: shops, three pairs of doors ---------------------------
    d.rectangle([4, 146, 283, 185], fill=CH_DK)
    d.rectangle([4, 146, 283, 149], fill=X_STEEL[0])
    for k, (x0, x1) in enumerate(((10, 44), (56, 90), (198, 232), (244, 278))):
        d.rectangle([x0 - 1, 153, x1 + 1, 180], fill=X_STEEL[1])
        pane(d, x0, 154, x1, 179)
        d.rectangle([x0, 156, x1, 157], fill=X_LAMP); d.rectangle([x0 + 2, 156, x1 - 2, 156], fill=X_LAMP_HI)   # its lamp
        for j, y in enumerate((167, 177)):                        # two shelves of goods behind the glass
            d.rectangle([x0, y, x1, y], fill=X_STEEL[2])
            for i, x in enumerate(range(x0 + 2, x1 - 3, 5)):
                hgt = 3 + h3(i, j, k) % 3
                d.rectangle([x, y - hgt, x + 2, y - 1], fill=ST_GOODS[(i * 3 + j * 2 + k) % 6])
        d.rectangle([x0, 180, x1, 185], fill=CH); d.rectangle([x0, 180, x1, 180], fill=CH_HI)
    d.rectangle([100, 150, 187, 156], fill=X_LAMP); d.rectangle([100, 150, 187, 150], fill=X_LAMP_HI)   # the door header
    d.rectangle([100, 155, 187, 155], fill=X_GOLD_LO); d.rectangle([100, 156, 187, 156], fill=X_GOLD_DK)
    for k in range(7):                                            # a departures strip
        d.rectangle([108 + k * 11, 152, 113 + k * 11, 153], fill=rgb('2c2d51'))
    for x0 in (101, 130, 159):                                    # a pair of sliding doors: dark glass, a steel frame
        d.rectangle([x0, 158, x0 + 27, 185], fill=X_STEEL[1])
        pane(d, x0 + 1, 159, x0 + 12, 185, 14); pane(d, x0 + 15, 159, x0 + 26, 185, 14)
        d.rectangle([x0 + 13, 159, x0 + 13, 185], fill=X_STEEL[2])
        d.point((x0 + 11, 172), fill=X_STEEL[5]); d.point((x0 + 16, 172), fill=X_STEEL[5])
    for x in ST_COLUMNS:                                          # the columns at the canopy's edge
        d.rectangle([x, 146, x + 3, 185], fill=X_WHITE); d.rectangle([x + 2, 146, x + 3, 185], fill=X_STEEL[4])
        d.rectangle([x + 3, 148, x + 3, 185], fill=X_STEEL[3])
        d.rectangle([x - 2, 146, x + 5, 146], fill=X_WHITE); d.rectangle([x - 1, 147, x + 4, 147], fill=X_STEEL[4])
    # the illumination curtain: strings of lights hanging from the canopy's edge, in swags
    for x in range(8, 282, 2):
        if any(abs(x - c - 1) < 4 for c in ST_COLUMNS):
            continue
        ln = 5 + round(4 * (1 + math.cos((x - 25) * math.pi / 23)))
        if 98 < x < 190:
            ln = 4 + (x // 2) % 2                                 # kept short over the doors
        for k in range(ln):
            if (k + x // 2) % 2 == 0 or k == ln - 1:
                px[x, 146 + k] = (X_WHITE, X_LAMP, X_LAMP_HI)[(x // 2 + k) % 3]
    d.rectangle([0, 186, 287, 189], fill=X_STEEL[3]); d.rectangle([0, 186, 287, 186], fill=X_STEEL[5])
    d.rectangle([0, 189, 287, 189], fill=X_STEEL[2])
    for x in range(98, 190, 4):                                   # a tactile strip to the doors
        d.point((x, 188), fill=X_LAMP)
    outline(im, NAVY)
    x_shadow(px, 2, 287, 191, (0,))
    return im


# ==============================================================================
# The Christmas market
# ==============================================================================
HUT_ROOF = {'wine': X_REDS, 'wurst': X_GREENS[:4], 'gifts': X_BLUES[:4]}
HUT_LABEL = {'wine': 'WINE', 'wurst': 'WURST', 'gifts': 'XMAS'}


def hut(kind):
    """A Christmas-market hut: a timber cabin, its gable to the street. The roof is seen from above and in
    front: two shingled slopes off a ridge, the west one lit."""
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    roof = HUT_ROOF[kind]                # dark .. light
    # ---- the roof: rows 4 to 40, an inverted V 18 deep; the gable wall under its verge ------------
    for x in range(2, 94):
        drop = abs(2 * x - 95) * 18 // 91
        west = x < 48
        for y in range(4 + drop, 22 + drop):
            v, u = y - 4 - drop, (47 - x if west else x - 48)
            course, across = u // 6, u % 6
            if x in (46, 47):
                c = roof[3]                                       # the ridge cap
            elif x in (48, 49):
                c = roof[2]
            elif across == 5:
                c = roof[1] if west else roof[0]                  # a course's lap
            elif (v + course * 3) % 7 == 6:
                c = roof[1] if west else roof[0]                  # the butts of its shingles, staggered
            elif across == 0 and west:
                c = roof[3]
            else:
                c = roof[2] if west else roof[1]
            if v >= 16:
                c = roof[0] if not west or v == 17 else roof[1]   # the verge board, in shade
            px[x, y] = c
        for y in range(22 + drop, 44):                            # the gable wall: boards, the verge's shadow on them
            k = (x - 2) % 6
            c = X_TIMBER_DK if k == 5 else (X_TIMBER_HI if k == 0 else (X_TIMBER if x < 64 else X_TIMBER_LO))
            if y < 24 + drop:
                c = X_TIMBER_DK if k == 5 else X_TIMBER_LO
            if 8 <= x <= 87:
                px[x, y] = c
    for n in range(2, 44, 3):                                     # the string of lights under the verge
        for x in (47 - n, 48 + n):
            px[x, 23 + abs(2 * x - 95) * 18 // 91] = X_BULBS[(n // 3) % 4]
    # ---- the body: boards, the east end turned away -------------------------------------------
    for y in range(44, 90):
        for x in range(8, 88):
            k = (x - 2) % 6
            c = X_TIMBER_DK if k == 5 else (X_TIMBER_HI if k == 0 else X_TIMBER)
            if k not in (0, 5) and h3(x // 6, y // 3, 10) < 14:
                c = X_TIMBER_LO
            if x >= 82:
                c = X_TIMBER_LO if k != 5 else X_TIMBER_DK
            px[x, y] = c
    for x0 in (8, 84):
        d.rectangle([x0, 44, x0 + 3, 90], fill=X_TIMBER_LO); d.rectangle([x0, 44, x0, 90], fill=X_TIMBER)
        d.rectangle([x0 + 3, 44, x0 + 3, 90], fill=X_TIMBER_DK)
    # the gable's board, the star on the peak
    label = HUT_LABEL[kind]
    w = text_w(label) + 8
    d.rectangle([48 - w // 2, 30, 48 + w // 2, 42], fill=roof[0])
    d.rectangle([49 - w // 2, 31, 47 + w // 2, 41], fill=X_PAPER)
    d.rectangle([49 - w // 2, 31, 47 + w // 2, 31], fill=X_WHITE); d.rectangle([49 - w // 2, 41, 47 + w // 2, 41], fill=X_PAPER_LO)
    ctext(d, label, 48, 33, roof[0])
    x_star(im, 48, 20, 'mid')
    # ---- the serving window: dark glass with its glare behind the keeper and the goods, a lamp row ----
    d.rectangle([13, 49, 82, 73], fill=X_TIMBER_DK)
    pane(d, 14, 50, 81, 72, 13)
    d.rectangle([14, 50, 81, 51], fill=X_LAMP); d.rectangle([16, 50, 79, 50], fill=X_LAMP_HI)
    d.rectangle([14, 52, 81, 52], fill=X_GOLD_LO)
    if kind == 'wine':
        x_keeper(d, 54, 54, (X_REDS[2], X_REDS[1]), (X_REDS[2], X_REDS[1]), X_WHITE)
        d.rectangle([20, 58, 34, 72], fill=X_LAMP); d.rectangle([22, 55, 32, 57], fill=X_GOLD_LO)    # the brass urn
        d.rectangle([20, 58, 21, 72], fill=X_LAMP_HI); d.rectangle([32, 58, 34, 72], fill=X_GOLD_LO)
        d.rectangle([35, 64, 37, 65], fill=X_GOLD_LO)
        d.rectangle([25, 62, 29, 66], fill=X_LAMP_HI); d.rectangle([28, 65, 29, 66], fill=X_LAMP)
        for k, x in enumerate((40, 46, 68, 74)):                  # mugs
            c = (X_REDS[2], X_REDS[1]) if k % 2 == 0 else (X_WHITE, X_PAPER)
            d.rectangle([x, 66, x + 3, 71], fill=c[0]); d.rectangle([x + 3, 67, x + 3, 71], fill=c[1])
            d.point((x + 4, 68), fill=c[1]); d.rectangle([x, 66, x + 3, 66], fill=X_REDS[0])
        for x in (16, 78):                                        # bottles on the back shelf
            d.rectangle([x, 56, x + 2, 64], fill=X_GREENS[2]); d.point((x + 1, 55), fill=X_GREENS[2])
            d.rectangle([x, 56, x, 64], fill=X_GREENS[3]); d.rectangle([x, 60, x + 2, 61], fill=X_PAPER)
    elif kind == 'wurst':
        x_keeper(d, 22, 54, (X_WHITE, X_PAPER), (X_WHITE, X_PAPER))
        d.rectangle([38, 66, 78, 72], fill=X_HAIR)                # the grill
        for x in range(39, 78, 2):
            d.point((x, 71), fill=X_LAMP if (x // 2) % 3 else X_REDS[2])
        d.rectangle([38, 66, 78, 66], fill=rgb('4b6396'))
        for x in (41, 49, 57, 65, 72):                            # sausages on it
            d.rectangle([x, 64, x + 5, 65], fill=X_REDS[1]); d.point((x + 1, 64), fill=X_REDS[3])
        for x in range(40, 80, 7):                                # strings of them hung above
            d.rectangle([x, 53, x, 59], fill=X_REDS[0]); d.rectangle([x + 1, 53, x + 1, 59], fill=X_REDS[2])
            d.point((x, 60), fill=X_REDS[0])
    else:
        x_keeper(d, 62, 54, (X_GREENS[2], X_GREENS[1]), (X_BLUES[3], X_BLUES[2]), X_WHITE)
        for i, x in enumerate(range(17, 58, 6)):                  # baubles on strings
            ln = 4 + (i * 3) % 6
            d.rectangle([x + 1, 53, x + 1, 53 + ln], fill=X_PAPER_LO)
            x_bauble(d, x + 1, 55 + ln, X_BALLS[i % 3])
        for i, x in enumerate((18, 28, 38, 48)):                  # nutcrackers on the counter
            c = (X_REDS[2], X_BLUES[3], X_LAMP, X_GREENS[3])[i]
            d.rectangle([x, 66, x + 3, 71], fill=c); d.rectangle([x + 1, 63, x + 2, 65], fill=X_SKIN)
            d.rectangle([x, 62, x + 3, 62], fill=X_HAIR)
        x_star(im, 76, 60, 'small'); x_star(im, 76, 68, 'small')
    d.rectangle([10, 73, 85, 77], fill=X_TIMBER_HI); d.rectangle([10, 73, 85, 73], fill=X_PAPER)   # the counter shelf
    d.rectangle([10, 77, 85, 77], fill=X_TIMBER_LO); d.rectangle([85, 73, 85, 77], fill=X_TIMBER_LO)
    d.rectangle([10, 78, 85, 78], fill=X_TIMBER_DK)
    x_garland(d, 13, 82, 45, 3, seed={'wine': 1, 'wurst': 2, 'gifts': 3}[kind])
    # the apron: a wreath, a price card either side
    for y in range(80, 90):
        for x in range(40, 56):
            q = (2 * x - 95) ** 2 * 25 + (2 * y - 169) ** 2 * 64  # an oval ring, 16 x 10
            if 1500 < q <= 6400 + 1200:
                px[x, y] = X_GREENS[4] if x + y < 128 and h3(x, y, 3) < 150 else (X_GREENS[1] if x + y > 136 else X_GREENS[2])
    for x, y in ((42, 82), (53, 84), (47, 88)):
        d.point((x, y), fill=X_REDS[2])
    d.rectangle([46, 79, 49, 80], fill=X_REDS[2])
    for x0 in (16, 64):
        d.rectangle([x0, 81, x0 + 14, 88], fill=X_PAPER); d.rectangle([x0, 81, x0, 88], fill=X_WHITE)
        d.rectangle([x0 + 14, 81, x0 + 14, 88], fill=X_PAPER_LO)
        d.rectangle([x0 + 2, 83, x0 + 11, 83], fill=X_TIMBER_DK); d.rectangle([x0 + 2, 86, x0 + 8, 86], fill=X_REDS[1])
    d.rectangle([6, 90, 89, 93], fill=X_TIMBER_DK); d.rectangle([6, 90, 89, 90], fill=X_TIMBER_LO)
    outline(im, NAVY)
    x_shadow(px, 6, 93, 95, (0,))
    return im


TREE_TIERS = ((100, 138, 22, 46), (78, 116, 18, 41), (56, 92, 14, 35), (34, 68, 10, 28), (14, 44, 6, 20))   # bottom first


def tree_clumps():
    """Boughs in rows, the lowest first: each tier a hem of clumps and shorter rows above it, drawing in."""
    out = []
    for ti, (y0, y1, w0, w1) in enumerate(TREE_TIERS):
        for row, y in enumerate(range(y1 - 5, y0 + 3, -8)):
            half = w0 + (w1 - w0) * (y - y0) // (y1 - y0)
            n = max(1, (2 * half - 6) // 11 + 1)
            for k in range(n):
                cx = 48 if n == 1 else 48 - half + 6 + (2 * half - 12) * k // (n - 1)
                out.append((cx + (row + k) % 2 - (ti % 2), y + (1 if k in (0, n - 1) and n > 1 else 0), 8, 5))
    out.append((48, 17, 5, 5))
    return out


def xmas_tree():
    im, d = canvas(3, 5)                 # 96 x 160
    px = im.load()
    # the trunk and the planter
    d.rectangle([44, 130, 51, 142], fill=X_BARK); d.rectangle([50, 130, 51, 142], fill=X_BARK_LO)
    d.rectangle([30, 140, 65, 154], fill=X_REDS[1]); d.rectangle([30, 140, 65, 142], fill=X_REDS[2])
    d.rectangle([30, 140, 30, 154], fill=X_REDS[2]); d.rectangle([64, 143, 65, 154], fill=X_REDS[0])
    d.rectangle([30, 154, 65, 154], fill=X_REDS[0])
    d.rectangle([46, 140, 49, 154], fill=X_LAMP); d.rectangle([46, 140, 46, 154], fill=X_LAMP_HI)
    d.rectangle([30, 147, 65, 147], fill=X_LAMP); d.rectangle([49, 140, 49, 154], fill=X_GOLD_LO)
    # five tiers of boughs in ragged clumps, the upper over the lower
    foliage(im, tree_clumps(), NEEDLE, 5)
    # garlands of gold beads, baubles, lights
    for ya, yb, half in ((36, 42, 16), (60, 68, 26), (84, 92, 33), (108, 116, 40), (126, 134, 44)):
        for x in range(48 - half, 48 + half + 1, 2):
            t = (x - (48 - half)) / (2 * half)
            y = round(ya + (yb - ya) * t + 3 * math.sin(math.pi * t))
            if px[x, y][3]:
                px[x, y] = X_LAMP_HI if (x // 2) % 2 else X_LAMP
    for i, (x, y) in enumerate(((44, 28), (55, 40), (38, 52), (60, 58), (48, 72), (30, 80), (66, 82), (40, 98),
                                (58, 102), (24, 106), (74, 110), (34, 122), (52, 126), (68, 128), (16, 130), (80, 132))):
        x_bauble(d, x, y, X_BALLS[i % 5])
    for i in range(46):                                           # fairy lights all through, dim gold
        x = 14 + h3(i, 3, 21) % 68
        y = 22 + h3(i, 9, 22) % 112
        if px[x, y] in NEEDLE:
            px[x, y] = X_LAMP_HI
    # gifts round the planter
    for x, y, w, h, c, lo, rib in ((16, 146, 12, 9, X_BLUES[3], X_BLUES[2], X_WHITE), (68, 144, 13, 11, NEEDLE[1], NEEDLE[2], X_REDS[2]),
                                   (8, 150, 8, 5, X_LAMP, X_GOLD_LO, X_REDS[1]), (80, 150, 9, 5, X_PINK, X_REDS[3], X_WHITE)):
        d.rectangle([x, y, x + w, y + h], fill=c)
        d.rectangle([x + w // 2, y, x + w // 2, y + h], fill=rib); d.rectangle([x, y + h // 2, x + w, y + h // 2], fill=rib)
        d.rectangle([x + w, y, x + w, y + h], fill=lo); d.rectangle([x, y + h, x + w, y + h], fill=lo)
    x_star(im, 48, 9, 'big')
    outline(im, NAVY)
    x_shadow(px, 4, 92, 153, (14, 8, 4, 2, 4, 8, 14))
    return im


def arch_clumps():
    out = []
    for y in range(84, 49, -6):                                   # the legs, from the tubs up
        out += [(9, y, 6, 5), (86, y, 6, 5)]
    for k in range(1, 9):                                         # the bow, from both springings to the crown
        a = math.pi * k / 17
        dx, dy = round(38.5 * math.cos(a)), round(38.5 * math.sin(a))
        out += [(48 - dx, 50 - dy, 6, 6), (48 + dx, 50 - dy, 6, 6)]
    return out


def illumination_arch():
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    cx, cy, ro, ri = 48, 50, 43, 34
    foliage(im, arch_clumps(), NEEDLE, 13)

    def on_fir(x, y):
        return 0 <= x < 96 and 0 <= y < 96 and px[x, y] in NEEDLE

    # a string of lights wound round it
    for i in range(0, 200):
        a = math.pi * i / 199
        rr = ri + 2 + (i % 12) * 0.6
        x, y = round(cx - rr * math.cos(a)), round(cy - rr * math.sin(a))
        if i % 3 == 0 and on_fir(x, y):
            px[x, y] = X_LAMP_HI if i % 6 else X_LAMP
    for y in range(52, 90):
        k = (y - 52) % 10
        for x0 in (cx - ro, cx + ri):
            x = x0 + 1 + round(k * 0.7)
            if y % 2 == 0 and on_fir(x, y):
                px[x, y] = X_LAMP_HI if y % 4 else X_LAMP
    for i in range(40):
        a = math.pi * (i + 0.5) / 40
        rr = ri + 1 + h3(i, 1, 4) % (ro - ri - 1)
        x, y = round(cx - rr * math.cos(a)), round(cy - rr * math.sin(a))
        if on_fir(x, y):
            px[x, y] = (X_REDS[2], X_BLUES[4], X_WHITE)[i % 3]
    for bx, by in ((17, 26), (79, 26)):                           # bows
        x_bow(d, bx, by)
    # hanging stars inside the arch
    for x, ln, size, r in ((30, 10, 'small', 3), (48, 14, 'mid', 4), (66, 10, 'small', 3)):
        top = cy - round(math.sqrt(max(0, ri * ri - (x - cx) ** 2))) + 2
        d.rectangle([x, top, x, top + ln], fill=X_GOLD_LO)
        x_star(im, x, top + ln + r, size)
    # tubs at the feet
    for x0 in (3, 80):
        d.rectangle([x0, 86, x0 + 12, 93], fill=X_REDS[1]); d.rectangle([x0, 86, x0 + 12, 86], fill=X_REDS[3])
        d.rectangle([x0, 86, x0, 93], fill=X_REDS[2]); d.rectangle([x0 + 11, 87, x0 + 12, 93], fill=X_REDS[0])
        d.rectangle([x0, 89, x0 + 12, 89], fill=X_LAMP)
    x_star(im, 48, 7, 'big')
    outline(im, NAVY)
    for x0 in (3, 80):
        x_shadow(px, x0 - 1, x0 + 14, 95, (0,))
    return im


# ---- the house look (#354): the food and night shops in the sheets' colours, rectangles and pixels only ----
from generate_sendai_art import pane, roof_tile                         # noqa: E402
FN_WHITE, FN_CREAM, FN_CREAM_LO = rgb('fafcfd'), rgb('e4cecc'), rgb('be9e8c')
FN_RED_HI, FN_RED, FN_RED_LO, FN_RED_DK = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22'), rgb('5b283b')
FN_RUST_HI, FN_RUST = rgb('ce6a42'), rgb('904a37')
FN_STEEL_TOP, FN_STEEL_HI, FN_STEEL, FN_STEEL_LO, FN_STEEL_DK = (rgb(c) for c in 'dae2e4 a4b0b5 848295 575f79 47485d'.split())
FN_CHAR_HI, FN_CHAR, FN_CHAR_LO = rgb('47485d'), rgb('2a2636'), rgb('191c2a')        # black boards, a sign's dark face
FN_GLASS, FN_GLARE = rgb('2c2d51'), rgb('4b6396')                                # pane()'s glass and its glare
FN_LAMP, FN_LAMP_HI = rgb('c6a663'), rgb('f3d890')                                   # the pack's dim gold: lamps only
FN_WOOD, FN_WOOD_LO = rgb('86624f'), rgb('5a3827')
FN_INK = hl.INK
# a neon tube is (tube, halo): a ramp's light tone inside its own dark one, never gold
FN_PINK, FN_BLUE, FN_GREEN, FN_ORANGE = ((rgb(a), rgb(b)) for a, b in (
    ('ff9b92', '83374f'), ('7db9fa', '314b8e'), ('93c297', '395050'), ('f6a583', '904a37')))
FN_PINK_MID, FN_ROE = rgb('bb6479'), rgb('e78d7b')
FN_TILE_RED = [FN_RED_DK, FN_RED_DK, FN_RED, FN_RED_LO, FN_RUST]                      # roof_tile's order, in dark red


def fn_tiles(d, x0, y0, x1, y1, base=None, hi=None, joint=None, w=8, h=4):
    """Glazed wall tile in courses: a lit top row to each, a joint under it, every other course shifted."""
    base, hi, joint = base or FN_CREAM, hi or FN_WHITE, joint or FN_CREAM_LO
    for y in range(y0, y1 + 1):
        r = (y - y0) % h
        for x in range(x0, x1 + 1):
            c = joint if r == h - 1 or (x - x0 + (w // 2 if (y - y0) // h % 2 else 0)) % w == w - 1 else (
                hi if r == 0 else base)
            d.point((x, y), fill=c)


def fn_boards(d, x0, y0, x1, y1, w=6):
    """Black upright boards: a lit edge and a dark joint to each, the grain a few darker pixels."""
    for x in range(x0, x1 + 1):
        k = (x - x0) % w
        for y in range(y0, y1 + 1):
            c = FN_CHAR_LO if k == w - 1 else (FN_CHAR_HI if k == 0 else FN_CHAR)
            if k not in (0, w - 1) and h3(x // w, y // 3, 6) % 9 == 0:
                c = FN_CHAR_LO
            d.point((x, y), fill=c)


def fn_sheet_roof(d, x0, y0, x1, y1, base, hi, lo, dk):
    """A ribbed tin roof seen from above: a steel ridge cap, a rib every 6, two dark rows at the eave."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    for x in range(x0, x1 + 1, 6):
        d.rectangle([x, y0 + 3, x, y1], fill=lo)
        d.rectangle([x + 1, y0 + 3, min(x + 1, x1), y1 - 3], fill=hi)
    d.rectangle([x0, y0, x1, y0 + 2], fill=FN_STEEL_HI); d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_TOP)
    d.rectangle([x0, y0 + 2, x1, y0 + 2], fill=FN_STEEL_LO)
    d.rectangle([x0, y1 - 2, x1, y1 - 1], fill=lo); d.rectangle([x0, y1, x1, y1], fill=dk)


def fn_deck(d, x0, y0, x1, y1):
    """A flat roof seen from above: a steel coping lit at the top and left, a grey deck in panels."""
    d.rectangle([x0, y0, x1, y1], fill=FN_STEEL)
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if (x - x0) % 12 == 7 or (y - y0 + (x - x0) // 12 * 4) % 9 == 5:
                d.point((x, y), fill=FN_STEEL_LO)
    d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_TOP); d.rectangle([x0, y0 + 1, x1, y0 + 1], fill=FN_STEEL_HI)
    d.rectangle([x0, y0, x0, y1], fill=FN_STEEL_TOP); d.rectangle([x0 + 1, y0 + 1, x0 + 1, y1], fill=FN_STEEL_HI)
    d.rectangle([x1 - 1, y0 + 1, x1, y1], fill=FN_STEEL_LO)
    d.rectangle([x0, y1 - 1, x1, y1 - 1], fill=FN_STEEL_HI); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_LO)


def fn_housing(d, x0, y0, x1, y1, shadow):
    """A sign board's steel housing: the lip lightest, the bottom and right darkest, the corner
    pixels left out, and the lip's one row of shadow on the face."""
    d.rectangle([x0, y0, x1, y1], fill=FN_STEEL)
    d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_TOP); d.rectangle([x0, y0, x0, y1], fill=FN_STEEL_HI)
    d.rectangle([x1, y0, x1, y1], fill=FN_STEEL_LO); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_LO)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=shadow)


def fn_noren(d, x0, y0, x1, y1, cloth, hi, lo, n=3, rod=None):
    """A split curtain on a rod: n panels, each lit down its left edge and dark down its right, the
    hems a pixel uneven."""
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y0 - 1], fill=rod or FN_WOOD_LO)
    w = (x1 - x0 + 1) // n
    for k in range(n):
        a = x0 + k * w
        b = x1 if k == n - 1 else a + w - 2
        y = y1 - (k % 2)
        d.rectangle([a, y0, b, y], fill=cloth)
        d.rectangle([a, y0, a, y], fill=hi); d.rectangle([b, y0, b, y], fill=lo)


def fn_lantern(d, x, y, w, h, body, hi, lo):
    """A paper lantern: a ribbed drum between two dark caps, the lamp inside showing dim gold."""
    d.rectangle([x + 1, y, x + w - 2, y], fill=FN_CHAR); d.rectangle([x + 1, y + h - 1, x + w - 2, y + h - 1], fill=FN_CHAR)
    d.rectangle([x, y + 1, x + w - 1, y + h - 2], fill=body)
    d.rectangle([x, y + 1, x, y + h - 2], fill=hi); d.rectangle([x + w - 1, y + 1, x + w - 1, y + h - 2], fill=lo)
    d.rectangle([x + 2, y + 3, x + w - 3, y + h - 4], fill=FN_LAMP)
    d.point((x + 2, y + 3), fill=FN_LAMP_HI)
    for ry in range(y + 3, y + h - 2, 3):
        d.rectangle([x + 1, ry, x + w - 2, ry], fill=lo)


def fn_step(d, x0, y0, x1, y1):
    """The stone step under a front."""
    d.rectangle([x0, y0, x1, y1], fill=FN_STEEL)
    d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_HI); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_LO)
    for x in range(x0 + 11, x1, 16):
        d.rectangle([x, y0 + 1, x, y1], fill=FN_STEEL_LO)


def fn_steam(d, x, y):
    """Steam off a flue or a pot: opaque, stepped, lit from above."""
    for x0, y0, x1, y1 in ((x, y + 5, x + 5, y + 8), (x + 3, y + 2, x + 9, y + 6), (x + 8, y, x + 14, y + 3),
                           (x + 13, y + 2, x + 17, y + 4)):
        d.rectangle([x0, y0, x1, y1], fill=FN_STEEL_TOP); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_HI)


def bowl(d, x, y, soup=None):
    """A bowl of ramen, 9 x 6: a white bowl lit on the left, the broth, a slice of pork."""
    soup = soup or FN_LAMP
    d.rectangle([x, y, x + 8, y + 1], fill=FN_WHITE); d.rectangle([x + 1, y, x + 7, y], fill=soup)
    d.rectangle([x + 4, y, x + 5, y], fill=FN_RED_HI)
    d.rectangle([x + 1, y + 2, x + 7, y + 3], fill=FN_WHITE); d.rectangle([x + 6, y + 1, x + 8, y + 1], fill=FN_CREAM)
    d.rectangle([x + 6, y + 2, x + 7, y + 3], fill=FN_CREAM)
    d.rectangle([x + 2, y + 4, x + 6, y + 4], fill=FN_CREAM); d.rectangle([x + 3, y + 5, x + 5, y + 5], fill=FN_CREAM_LO)


def ramen_shop():
    """A tonkotsu ramen shop, 3x4: a flat roof seen from above and a steel flue with its steam,
    cream tile upstairs under a big red board, a kawara pent roof, and below it a dark glass
    counter window, a red lantern and the door under a red noren."""
    im, d = canvas(3, 4)                 # 96 x 128
    fn_deck(d, 2, 18, 93, 37)                                     # the roof, seen from above
    d.rectangle([12, 23, 27, 31], fill=FN_STEEL_HI)               # a vent box on it, and its shadow
    d.rectangle([12, 23, 27, 23], fill=FN_STEEL_TOP); d.rectangle([12, 31, 27, 31], fill=FN_STEEL_LO)
    for x in range(15, 26, 3):
        d.rectangle([x, 25, x, 29], fill=FN_STEEL_LO)
    d.rectangle([28, 25, 29, 32], fill=FN_STEEL_LO); d.rectangle([14, 32, 29, 32], fill=FN_STEEL_LO)
    # ---- upstairs: cream tile, the board, a row of bowls and a window --------------
    fn_tiles(d, 4, 38, 91, 77)
    d.rectangle([4, 38, 91, 38], fill=FN_CREAM_LO)                # the coping's shadow
    d.rectangle([92, 38, 93, 77], fill=FN_CREAM_LO); d.rectangle([2, 38, 3, 77], fill=FN_WHITE)
    fn_housing(d, 6, 41, 77, 60, FN_RED_LO)
    hl.scanlines(im, (7, 43, 76, 59), FN_RED, FN_RED_HI)
    d.rectangle([7, 59, 76, 59], fill=FN_RED_LO)
    hl.text(im, 19, 46, 'ラーメン', FN_WHITE, shadow=FN_RED_LO)
    d.rectangle([6, 61, 77, 61], fill=FN_CREAM_LO)                # the board's shadow on the tile
    d.rectangle([8, 65, 44, 74], fill=FN_CHAR); d.rectangle([8, 65, 44, 65], fill=FN_STEEL_LO)   # the menu board
    d.rectangle([8, 74, 44, 74], fill=FN_INK)
    for x in (11, 22, 33):
        bowl(d, x, 67)
    d.rectangle([50, 64, 75, 75], fill=FN_STEEL_LO); d.rectangle([50, 64, 75, 64], fill=FN_STEEL_HI)
    pane(d, 52, 66, 62, 73); pane(d, 64, 66, 73, 73)
    # ---- the flue up the east side, and its steam -----------------------------------
    d.rectangle([81, 12, 88, 80], fill=FN_STEEL)
    d.rectangle([81, 12, 81, 80], fill=FN_STEEL_HI); d.rectangle([87, 12, 88, 80], fill=FN_STEEL_LO)
    for y in (24, 42, 60):
        d.rectangle([81, y, 88, y], fill=FN_STEEL_LO)
    d.rectangle([79, 10, 90, 13], fill=FN_STEEL); d.rectangle([79, 10, 90, 10], fill=FN_STEEL_TOP)
    d.rectangle([79, 13, 90, 13], fill=FN_STEEL_LO)
    d.rectangle([89, 19, 90, 37], fill=FN_STEEL_LO)               # its shadow across the roof
    fn_steam(d, 76, 1)
    # ---- the pent roof: two courses of kawara ------------------------------------------
    for y in range(78, 88):
        for x in range(1, 95):
            d.point((x, y), fill=roof_tile(x, y - 78))
    d.rectangle([1, 88, 94, 88], fill=FN_INK)
    # ---- the ground floor ----------------------------------------------------------------
    d.rectangle([4, 89, 91, 121], fill=FN_WOOD_LO)
    d.rectangle([4, 89, 91, 90], fill=FN_CHAR)                    # the eave's shadow
    for x in (4, 46, 61, 89):                                     # posts
        d.rectangle([x, 91, x + 2, 121], fill=FN_WOOD); d.rectangle([x, 91, x, 121], fill=FN_CREAM_LO)
    d.rectangle([8, 93, 44, 95], fill=FN_LAMP); d.rectangle([8, 95, 44, 95], fill=FN_WOOD)   # the counter's lamp rail
    for x in (14, 26, 38):
        d.point((x, 93), fill=FN_LAMP_HI)
    pane(d, 8, 96, 25, 111); pane(d, 27, 96, 44, 111)             # the counter window
    d.rectangle([26, 96, 26, 111], fill=FN_WOOD)
    d.rectangle([7, 112, 45, 113], fill=FN_CREAM_LO); d.rectangle([7, 113, 45, 113], fill=FN_WOOD)   # the sill
    for x in range(8, 45):                                        # planks under it
        d.rectangle([x, 114, x, 121], fill=FN_WOOD if (x - 8) % 6 else FN_WOOD_LO)
    d.rectangle([8, 114, 44, 114], fill=FN_WOOD_LO)
    for x in (12, 23, 34):                                        # bowls on the sill
        bowl(d, x, 106)
    fn_lantern(d, 50, 93, 9, 14, FN_RED, FN_RED_HI, FN_RED_LO)   # the lantern by the door
    d.rectangle([54, 91, 54, 92], fill=FN_CHAR)
    d.rectangle([50, 109, 58, 119], fill=FN_CREAM); d.rectangle([50, 109, 58, 109], fill=FN_WHITE)   # the menu
    for y in (112, 114, 116):
        d.rectangle([52, y, 56, y], fill=FN_CREAM_LO)
    # the door (cell 2): glass leaves under the noren
    d.rectangle([65, 92, 88, 121], fill=FN_WOOD)
    pane(d, 66, 100, 76, 120); pane(d, 78, 100, 87, 120)
    d.rectangle([66, 112, 87, 112], fill=FN_WOOD)
    fn_noren(d, 65, 92, 88, 104, FN_RED, FN_RED_HI, FN_RED_LO, n=4)
    fn_step(d, 2, 122, 93, 125)
    outline(im, NAVY)
    return im


def roe(d, x, y):
    """A box of mentaiko, 11 x 6: two sacs of roe side by side in a pale wooden box."""
    d.rectangle([x, y, x + 10, y + 5], fill=FN_CREAM); d.rectangle([x, y, x + 10, y], fill=FN_WHITE)
    d.rectangle([x, y + 5, x + 10, y + 5], fill=FN_CREAM_LO); d.rectangle([x + 10, y, x + 10, y + 5], fill=FN_CREAM_LO)
    for a in (x + 1, x + 6):
        d.rectangle([a, y + 1, a + 3, y + 4], fill=FN_RED_HI)
        d.rectangle([a, y + 1, a + 2, y + 1], fill=FN_ROE); d.rectangle([a + 3, y + 2, a + 3, y + 4], fill=FN_RED)


def mentaiko_shop():
    """A mentaiko shop, 3x3: a low dark red tile roof seen from above, white plaster, the name
    on a white board in red kana, a red and white awning over a dark glass window with boxes of
    roe on its sill, and a glass door under a red tab."""
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    for y in range(5, 22):                                        # the roof, seen from above
        for x in range(1, 95):
            d.point((x, y), fill=roof_tile(x, y - 5, FN_TILE_RED))
    d.rectangle([1, 2, 94, 4], fill=FN_RED); d.rectangle([1, 2, 94, 2], fill=FN_RED_HI)     # the ridge cap
    d.rectangle([1, 4, 94, 4], fill=FN_RED_DK)
    d.rectangle([1, 22, 94, 22], fill=FN_RED_DK)
    # ---- the wall: white plaster, shaded under the eave and down the far side -------
    d.rectangle([4, 23, 91, 89], fill=FN_WHITE)
    d.rectangle([4, 23, 91, 24], fill=FN_STEEL_HI)                # the eave's shadow
    for y in range(25, 90):
        d.rectangle([86, y, 91, y], fill=FN_STEEL_TOP)
        if y % 2:
            d.point((85, y), fill=FN_STEEL_TOP)
    for y in range(27, 90, 9):                                    # the trowel's courses, faint
        d.rectangle([4, y, 84, y], fill=FN_STEEL_TOP)
    # ---- the board: red kana on white, in a red frame ----------------------------------
    d.rectangle([8, 27, 87, 44], fill=FN_RED); d.rectangle([8, 27, 87, 27], fill=FN_RED_HI)
    d.rectangle([8, 27, 8, 44], fill=FN_RED_HI); d.rectangle([87, 27, 87, 44], fill=FN_RED_LO)
    d.rectangle([8, 44, 87, 44], fill=FN_RED_LO)
    hl.scanlines(im, (10, 29, 85, 42), FN_WHITE, FN_CREAM)
    d.rectangle([10, 29, 85, 29], fill=FN_CREAM_LO)               # the frame's shadow on the face
    hl.text(im, 20, 31, 'メンタイコ', FN_RED)
    d.rectangle([8, 45, 87, 45], fill=FN_STEEL_HI)
    # ---- the window (cells 0-1): dark glass, boxes of roe on the sill -----------------
    d.rectangle([7, 58, 58, 84], fill=FN_WOOD)
    d.rectangle([7, 58, 7, 84], fill=FN_CREAM_LO); d.rectangle([58, 58, 58, 84], fill=FN_WOOD_LO)
    pane(d, 9, 60, 32, 76); pane(d, 34, 60, 56, 76)
    for x in (10, 22, 34, 46):
        roe(d, x, 71)
    d.rectangle([6, 77, 59, 78], fill=FN_CREAM_LO); d.rectangle([6, 78, 59, 78], fill=FN_WOOD)       # the sill
    for x in range(9, 57):                                        # red and white tiles under it
        for y in range(79, 85):
            d.point((x, y), fill=FN_STEEL_TOP if y == 84 else ((FN_RED_HI, FN_WHITE)[((x - 9) // 4 + (y - 79) // 3) % 2]))
    # ---- the awning over it, seen from above --------------------------------------------
    _canopy_rows(px, 47, 54, 4, 61, 5, 7, ((FN_RED_HI, FN_RED, FN_RED_LO), (FN_WHITE, FN_CREAM, FN_CREAM_LO)))
    for x in range(8, 58):                                        # its shade on the glass
        for y in (57, 58, 59):
            if px[x, y] == FN_WHITE:
                px[x, y] = FN_STEEL_HI
    # ---- the door (cell 2): glass leaves, a red tab over them ---------------------------
    d.rectangle([64, 50, 88, 89], fill=FN_WOOD)
    d.rectangle([64, 50, 64, 89], fill=FN_CREAM_LO); d.rectangle([88, 50, 88, 89], fill=FN_WOOD_LO)
    d.rectangle([66, 52, 86, 60], fill=FN_RED); d.rectangle([66, 52, 86, 52], fill=FN_RED_HI)
    d.rectangle([66, 60, 86, 60], fill=FN_RED_LO)
    roe(d, 71, 54)
    pane(d, 66, 63, 75, 88); pane(d, 77, 63, 86, 88)
    d.rectangle([74, 74, 74, 79], fill=FN_LAMP); d.rectangle([78, 74, 78, 79], fill=FN_LAMP)       # the pulls
    fn_step(d, 2, 90, 93, 93)
    outline(im, NAVY)
    return im


# ==============================================================================
# Nakasu
# ==============================================================================
def neon(d, fn, col, dark):
    """Draw a neon tube twice: its dim halo a pixel out, then the lit tube."""
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        fn(dx, dy, dark)
    fn(0, 0, col)


def dim(c, f=0.45):
    return (round(c[0] * f), round(c[1] * f), round(c[2] * f), 255)


def cocktail(d, x, y, col):
    """A cocktail glass as one tube, 13 x 16 from its rim's left end: the bowl, the stem, the foot."""
    d.rectangle([x, y, x + 12, y], fill=col)
    for k in range(1, 7):
        d.point((x + k, y + k), fill=col); d.point((x + 12 - k, y + k), fill=col)
    d.rectangle([x + 6, y + 6, x + 6, y + 14], fill=col)
    d.rectangle([x + 3, y + 15, x + 9, y + 15], fill=col)


def fn_mug(d, x, y, col):
    """A beer mug as one tube, 15 x 17: the glass, its handle, three ribs."""
    d.rectangle([x, y + 3, x, y + 16], fill=col); d.rectangle([x + 10, y + 3, x + 10, y + 16], fill=col)
    d.rectangle([x, y + 16, x + 10, y + 16], fill=col)
    d.rectangle([x + 11, y + 6, x + 14, y + 6], fill=col); d.rectangle([x + 11, y + 13, x + 14, y + 13], fill=col)
    d.rectangle([x + 14, y + 6, x + 14, y + 13], fill=col)
    for rx in (x + 3, x + 5, x + 7):
        d.rectangle([rx, y + 7, rx, y + 13], fill=col)


def fn_foam(d, x, y, col):
    """The mug's head of foam, a second tube over its rim."""
    d.rectangle([x - 1, y + 2, x + 11, y + 3], fill=col)
    d.rectangle([x + 1, y + 1, x + 4, y + 1], fill=col); d.rectangle([x + 6, y, x + 9, y + 1], fill=col)


def fn_ring(d, cx, cy, r, col):
    """A ring a pixel thick, by the integer circle test."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            q = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if r * r - r < q <= r * r + r:
                d.point((x, y), fill=col)


def sign_box(im, d, x0, y0, x1, y1, tube, mark):
    """A bar's light box over its door, unlit by day: a steel housing, a face in the tube's own
    dark tone, one kana on it in the tube's light one."""
    fn_housing(d, x0, y0, x1, y1, FN_CHAR_LO)
    d.rectangle([x0 + 1, y0 + 2, x1 - 1, y1 - 1], fill=tube[1])
    d.rectangle([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=FN_CHAR_LO)
    hl.text(im, x0 + (x1 - x0 - 10) // 2, y0 + 3, mark, tube[0], shadow=FN_CHAR_LO)


def billboard(im, d, x0, y0, x1, y1, legs):
    """A neon board on the roof: a steel housing, a dark face in scanlines, two legs down to
    the roof and their shadow on it."""
    for x in (x0 + 4, x1 - 5):
        d.rectangle([x, y1 + 1, x + 1, legs], fill=FN_STEEL_HI); d.point((x + 1, legs), fill=FN_STEEL_LO)
        d.rectangle([x + 2, y1 + 1, x + 2, legs], fill=FN_STEEL_LO)
        d.rectangle([x + 1, legs + 1, x + 4, legs + 1], fill=FN_STEEL_LO)
    fn_housing(d, x0, y0, x1, y1, FN_INK)
    hl.scanlines(im, (x0 + 1, y0 + 2, x1 - 1, y1 - 1), FN_CHAR_LO, FN_CHAR)


def neon_bar():
    """A block of six bars under four neon boards, 6x4: on the flat roof, seen from above, a
    cocktail glass over BAR, SAKE and a flask over a painted yakitori board, a dartboard over
    DARTS and a mug over BEER; a light box to each bar on the dark tile upstairs; and at the
    street a lattice window, a padded door in a pink neon frame, an izakaya's door under an
    indigo noren, a window of bottles, a stair under a blue arrow and a snack bar's door with a
    round window. Every tube is a pack colour inside its own dark tone; nothing is gold but
    the lamps."""
    im, d = canvas(6, 4)                 # 192 x 128
    px = im.load()
    fn_deck(d, 2, 50, 189, 68)                                    # the roof, seen from above
    # ---- the boards --------------------------------------------------------------------
    billboard(im, d, 5, 16, 38, 59, 63)                           # BAR, under a cocktail glass
    neon(d, lambda dx, dy, c: cocktail(d, 15 + dx, 21 + dy, c), *FN_PINK)
    d.point((26, 19), fill=FN_GREEN[0]); d.rectangle([24, 20, 25, 20], fill=FN_GREEN[0])   # an olive on a stick
    d.point((23, 21), fill=FN_GREEN[0])
    neon(d, lambda dx, dy, c: hl.text(im, 13 + dx, 45 + dy, 'BAR', c), *FN_BLUE)
    billboard(im, d, 42, 5, 99, 40, 63)                           # SAKE and a flask
    neon(d, lambda dx, dy, c: hl.text(im, 47 + dx, 11 + dy, 'ＳＡＫＥ', c), *FN_ORANGE)
    neon(d, lambda dx, dy, c: d.rectangle([47 + dx, 27 + dy, 80 + dx, 27 + dy], fill=c), *FN_PINK)
    neon(d, lambda dx, dy, c: (d.rectangle([87 + dx, 24 + dy, 89 + dx, 27 + dy], outline=c),
                               d.rectangle([85 + dx, 28 + dy, 91 + dx, 35 + dy], outline=c)), *FN_BLUE)
    fn_housing(d, 42, 43, 99, 59, FN_PINK[1])                     # the painted board under it: yakitori
    hl.scanlines(im, (43, 45, 98, 58), FN_RED, FN_RUST)
    hl.text(im, 49, 46, 'ヤキトリ', FN_STEEL_TOP, shadow=FN_PINK[1])
    billboard(im, d, 102, 19, 135, 59, 63)                        # DARTS, under a board and a dart
    neon(d, lambda dx, dy, c: fn_ring(d, 118 + dx, 32 + dy, 9, c), *FN_GREEN)
    fn_ring(d, 118, 32, 5, FN_PINK[1]); fn_ring(d, 118, 32, 4, FN_PINK[0])
    d.rectangle([117, 31, 119, 33], fill=FN_ORANGE[0]); d.point((118, 32), fill=FN_STEEL_TOP)
    for k in range(6):                                            # the dart, in from the upper right
        d.point((120 + k, 30 - k), fill=FN_STEEL_TOP)
    d.rectangle([125, 23, 127, 24], fill=FN_ORANGE[0])
    neon(d, lambda dx, dy, c: hl.text(im, 104 + dx, 46 + dy, 'DARTS', c), *FN_GREEN)
    billboard(im, d, 138, 3, 187, 59, 63)                         # BEER, under a mug
    neon(d, lambda dx, dy, c: fn_mug(d, 155 + dx, 12 + dy, c), *FN_ORANGE)
    neon(d, lambda dx, dy, c: fn_foam(d, 155 + dx, 11 + dy, c), FN_STEEL_TOP, FN_STEEL_LO)
    for x, y in ((145, 12), (178, 16), (147, 30), (180, 33)):     # stars
        d.rectangle([x - 1, y, x + 1, y], fill=FN_PINK[0]); d.rectangle([x, y - 1, x, y + 1], fill=FN_PINK[0])
    neon(d, lambda dx, dy, c: hl.text(im, 141 + dx, 42 + dy, 'ＢＥＥＲ', c), *FN_BLUE)
    # ---- upstairs: dark tile, a light box to each bar -------------------------------
    fn_tiles(d, 4, 69, 187, 88, FN_STEEL_DK, FN_STEEL_LO, FN_GLASS)
    d.rectangle([4, 69, 187, 69], fill=FN_CHAR)                   # the coping's shadow
    boxes = ((8, 26, FN_PINK, 'コ'), (30, 50, FN_ORANGE, 'マ'), (58, 72, FN_BLUE, 'ノ'), (76, 98, FN_GREEN, 'ミ'),
             (104, 120, FN_ORANGE, 'リ'), (124, 146, FN_GREEN, 'ク'), (152, 166, FN_PINK, 'タ'), (170, 184, FN_BLUE, 'オ'))
    for x0, x1, tube, mark in boxes:
        sign_box(im, d, x0, 72, x1, 86, tube, mark)
        d.rectangle([x0 + 1, 87, x1, 87], fill=FN_GLASS)          # its shadow on the tile
    d.rectangle([2, 89, 189, 91], fill=FN_STEEL_LO)               # the string course
    d.rectangle([2, 89, 189, 89], fill=FN_STEEL_HI); d.rectangle([2, 91, 189, 91], fill=FN_CHAR)
    # ---- the street: six bars, one to a cell -----------------------------------------
    d.rectangle([4, 92, 187, 121], fill=FN_CHAR)
    for x in (31, 63, 95, 127, 159):                              # the party walls
        d.rectangle([x, 92, x + 1, 121], fill=FN_STEEL_DK); d.rectangle([x, 92, x, 121], fill=FN_STEEL_LO)
    d.rectangle([2, 92, 3, 121], fill=FN_STEEL_LO); d.rectangle([188, 92, 189, 121], fill=FN_STEEL_DK)
    # cell 0: black boards, a lattice window
    fn_boards(d, 4, 92, 30, 121)
    d.rectangle([7, 95, 28, 116], fill=FN_RUST); d.rectangle([7, 95, 28, 95], fill=FN_ORANGE[0])
    pane(d, 9, 97, 26, 114)
    for x in range(11, 26, 3):
        d.rectangle([x, 97, x, 114], fill=FN_RUST)
    d.rectangle([9, 105, 26, 105], fill=FN_RUST)
    d.rectangle([6, 117, 29, 117], fill=FN_STEEL_LO)
    # cell 1: the padded door in its pink neon frame
    d.rectangle([33, 92, 62, 121], fill=FN_CHAR_LO)
    neon(d, lambda dx, dy, c: (d.rectangle([37 + dx, 95 + dy, 58 + dx, 95 + dy], fill=c),
                               d.rectangle([37 + dx, 95 + dy, 37 + dx, 120 + dy], fill=c),
                               d.rectangle([58 + dx, 95 + dy, 58 + dx, 120 + dy], fill=c)), *FN_PINK)
    d.rectangle([36, 121, 59, 121], fill=FN_CHAR_LO)
    d.rectangle([40, 98, 55, 121], fill=FN_PINK_MID)
    for y in range(98, 122):                                      # quilted, a stud at each crossing
        for x in range(40, 56):
            if (x - 40 + y - 98) % 8 == 0 or (x - 40 - y + 98) % 8 == 0:
                px[x, y] = FN_PINK[1]
            if (x - 40) % 8 == 4 and (y - 98) % 8 == 4:
                px[x, y] = FN_LAMP
    d.rectangle([40, 98, 40, 121], fill=FN_PINK[0]); d.rectangle([55, 98, 55, 121], fill=FN_PINK[1])
    d.rectangle([52, 109, 53, 113], fill=FN_LAMP); d.point((52, 109), fill=FN_LAMP_HI)
    # cell 2: the izakaya's door under an indigo noren, a lantern beside it
    fn_boards(d, 65, 92, 94, 121)
    d.rectangle([68, 94, 91, 121], fill=FN_RUST)
    pane(d, 70, 106, 79, 120); pane(d, 81, 106, 89, 120)
    for x in (72, 75, 78, 83, 86):
        d.rectangle([x, 106, x, 120], fill=FN_RUST)
    fn_noren(d, 68, 94, 91, 107, FN_BLUE[1], FN_GLARE, NAVY, n=2, rod=FN_STEEL_LO)
    hl.text(im, 74, 95, '酒', FN_STEEL_TOP, shadow=NAVY)
    # cell 3: a window of bottles
    d.rectangle([99, 94, 124, 117], fill=FN_STEEL_LO); d.rectangle([99, 94, 124, 94], fill=FN_STEEL_HI)
    d.rectangle([124, 94, 124, 117], fill=FN_STEEL_DK)
    pane(d, 101, 96, 122, 115)
    for row, y in enumerate((100, 109)):
        for k, x in enumerate(range(103, 121, 3)):
            c = (FN_GREEN[0], FN_PINK[0], FN_ORANGE[0], FN_BLUE[0], FN_LAMP)[(k + row * 2) % 5]
            d.rectangle([x, y + 2, x + 1, y + 5], fill=c); d.point((x, y), fill=c); d.point((x, y + 1), fill=c)
        d.rectangle([101, y + 6, 122, y + 6], fill=FN_STEEL_LO)
    # cell 4: a stair down under a blue arrow
    d.rectangle([131, 93, 154, 121], fill=FN_CHAR_LO)
    neon(d, lambda dx, dy, c: (d.rectangle([135 + dx, 97 + dy, 149 + dx, 97 + dy], fill=c),
                               d.point((148 + dx, 96 + dy), fill=c), d.point((147 + dx, 95 + dy), fill=c),
                               d.point((148 + dx, 98 + dy), fill=c), d.point((147 + dx, 99 + dy), fill=c)), *FN_BLUE)
    for i in range(5):
        y = 118 - i * 4
        d.rectangle([133 + i * 2, y, 152 - i, y + 3], fill=FN_CHAR)
        d.rectangle([133 + i * 2, y, 152 - i, y], fill=FN_STEEL_LO if i else FN_STEEL_HI)
    # cell 5: the snack bar: a green door with a round window, a board on the pavement
    d.rectangle([164, 95, 181, 121], fill=FN_GREEN[1])
    d.rectangle([164, 95, 164, 121], fill=FN_GREEN[0]); d.rectangle([181, 95, 181, 121], fill=FN_CHAR_LO)
    neon(d, lambda dx, dy, c: fn_ring(d, 172 + dx, 105 + dy, 5, c), FN_STEEL_HI, FN_CHAR_LO)
    for y, a, b in ((101, 171, 173), (102, 169, 175), (103, 168, 176), (104, 168, 176), (105, 168, 176),
                    (106, 168, 176), (107, 168, 176), (108, 169, 175), (109, 171, 173)):
        d.rectangle([a, y, b, y], fill=FN_GLASS)
    d.point((170, 106), fill=FN_GLARE); d.point((171, 105), fill=FN_GLARE); d.point((172, 104), fill=FN_GLARE)
    d.rectangle([178, 110, 179, 114], fill=FN_LAMP)
    for x in (30, 94, 126):                                       # lanterns on the party walls
        d.rectangle([x + 1, 92, x + 1, 93], fill=FN_CHAR_LO)
        fn_lantern(d, x - 2, 94, 7, 11, FN_RED, FN_ORANGE[0], FN_RUST)
    d.rectangle([155, 108, 160, 120], fill=FN_STEEL_TOP); d.rectangle([160, 108, 160, 120], fill=FN_STEEL_HI)   # the board
    for y in (111, 113, 115):
        d.rectangle([156, y, 158, y], fill=FN_STEEL_LO)
    d.rectangle([155, 121, 160, 121], fill=FN_CHAR_LO)
    fn_step(d, 2, 122, 189, 125)
    d.rectangle([39, 123, 57, 125], fill=FN_PINK_MID); d.rectangle([39, 125, 57, 125], fill=FN_PINK[1])   # the mat
    outline(im, NAVY)
    return im


def motsunabe_shop():
    """A motsunabe house, 4x4: a low rust-red tin roof seen from above, black boards, the name
    on a white board, an iron pot on a shelf with its steam, a row of small lanterns, a tin
    pent roof, and below it a dark glass window, the door under a white noren and a great red
    lantern."""
    im, d = canvas(4, 4)                 # 128 x 128
    fn_sheet_roof(d, 1, 14, 126, 35, FN_RED, FN_RUST_HI, FN_RUST, FN_RED_LO)
    for x, y in ((9, 21), (10, 22), (33, 28), (57, 19), (58, 19), (76, 26), (77, 27), (101, 22), (115, 30)):
        d.point((x, y), fill=FN_RED_LO)                           # rust
    d.rectangle([1, 36, 126, 36], fill=FN_INK)
    # ---- upstairs: black boards, the name board, the pot, the lantern rail ------------
    fn_boards(d, 4, 37, 123, 76)
    d.rectangle([4, 37, 123, 38], fill=FN_CHAR_LO)                # the eave's shadow
    fn_housing(d, 10, 41, 87, 60, FN_CREAM_LO)
    hl.scanlines(im, (11, 43, 86, 59), FN_WHITE, FN_CREAM)
    d.rectangle([11, 59, 86, 59], fill=FN_CREAM_LO)
    hl.text(im, 25, 46, 'モツナベ', FN_CHAR)
    d.rectangle([10, 61, 87, 61], fill=FN_CHAR_LO)
    d.rectangle([93, 58, 119, 60], fill=FN_WOOD); d.rectangle([93, 58, 119, 58], fill=FN_CREAM_LO)   # the shelf
    d.rectangle([93, 61, 119, 61], fill=FN_CHAR_LO)
    for y, x0, x1 in ((49, 96, 116), (50, 96, 116), (51, 97, 115), (52, 97, 115), (53, 98, 114), (54, 98, 114),
                      (55, 99, 113), (56, 101, 111), (57, 103, 109)):  # the pot
        d.rectangle([x0, y, x1, y], fill=FN_STEEL_DK)
        d.point((x0, y), fill=FN_STEEL_LO); d.point((x1, y), fill=FN_CHAR)
    d.rectangle([94, 47, 118, 48], fill=FN_STEEL_LO); d.rectangle([94, 47, 118, 47], fill=FN_STEEL_HI)   # its rim
    d.rectangle([97, 48, 115, 48], fill=FN_RED_HI)                # the broth
    for x in (99, 104, 110):
        d.rectangle([x, 48, x + 1, 48], fill=FN_LAMP)             # leeks in it
    d.rectangle([92, 49, 93, 50], fill=FN_STEEL_LO); d.rectangle([119, 49, 120, 50], fill=FN_STEEL_LO)   # the lugs
    fn_steam(d, 98, 36)
    for i, x in enumerate(range(12, 84, 12)):                     # six small lanterns on a rail
        red = i % 2 == 0
        fn_lantern(d, x, 65, 8, 10, FN_RED if red else FN_CREAM, FN_RED_HI if red else FN_WHITE,
                   FN_RED_LO if red else FN_CREAM_LO)
    d.rectangle([10, 64, 85, 64], fill=FN_WOOD)
    # ---- the pent roof: tin again --------------------------------------------------------
    d.rectangle([1, 77, 126, 86], fill=FN_RED)
    for x in range(1, 127, 6):
        d.rectangle([x, 78, x, 86], fill=FN_RUST); d.rectangle([x + 1, 78, x + 1, 84], fill=FN_RUST_HI)
    d.rectangle([1, 77, 126, 77], fill=FN_RUST_HI)
    d.rectangle([1, 85, 126, 85], fill=FN_RUST); d.rectangle([1, 86, 126, 86], fill=FN_RED_LO)
    d.rectangle([1, 87, 126, 87], fill=FN_INK)
    # ---- the ground floor ----------------------------------------------------------------
    fn_boards(d, 4, 88, 123, 121)
    d.rectangle([4, 88, 123, 89], fill=FN_CHAR_LO)
    d.rectangle([10, 92, 56, 115], fill=FN_WOOD)                  # the window (cells 0-1)
    d.rectangle([10, 92, 10, 115], fill=FN_CREAM_LO); d.rectangle([56, 92, 56, 115], fill=FN_WOOD_LO)
    pane(d, 12, 94, 32, 113); pane(d, 34, 94, 54, 113)
    d.rectangle([12, 104, 54, 104], fill=FN_WOOD)
    d.rectangle([9, 116, 57, 117], fill=FN_CREAM_LO); d.rectangle([9, 117, 57, 117], fill=FN_WOOD)
    d.rectangle([66, 91, 93, 121], fill=FN_WOOD)                  # the door (cell 2)
    d.rectangle([66, 91, 66, 121], fill=FN_CREAM_LO); d.rectangle([93, 91, 93, 121], fill=FN_WOOD_LO)
    pane(d, 68, 104, 79, 120); pane(d, 81, 104, 91, 120)
    fn_noren(d, 67, 92, 92, 106, FN_WHITE, FN_WHITE, FN_CREAM_LO, n=2)
    d.rectangle([67, 105, 92, 106], fill=FN_CREAM)
    hl.text(im, 68, 94, 'モツ', FN_CHAR)
    for y in range(93, 119):                                      # the great red lantern (cell 3)
        k = min(y - 93, 118 - y)
        inset = (3, 2, 1, 1)[k] if k < 4 else 0
        d.rectangle([99 + inset, y, 117 - inset, y], fill=FN_RED)
        d.rectangle([99 + inset, y, 100 + inset, y], fill=FN_RED_HI)
        d.rectangle([116 - inset, y, 117 - inset, y], fill=FN_RED_LO)
        if (y - 93) % 4 == 3 and k >= 2:
            d.rectangle([101 + inset, y, 115 - inset, y], fill=FN_RED_LO)
    d.rectangle([103, 91, 113, 92], fill=FN_CHAR); d.rectangle([103, 119, 113, 120], fill=FN_CHAR)
    d.rectangle([103, 91, 113, 91], fill=FN_LAMP); d.rectangle([103, 120, 113, 120], fill=FN_LAMP)
    hl.text(im, 103, 95, 'ナベ', FN_WHITE, shadow=FN_RED_LO, vertical=True)
    fn_step(d, 2, 122, 125, 125)
    outline(im, NAVY)
    return im


from generate_sendai_art import pane  # noqa: E402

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


def _n_slant(d, x0, y0, x1, y1, w, c):
    """A slanted timber w px wide, stepped as one-row rectangles (no d.line)."""
    steps = max(abs(x1 - x0), abs(y1 - y0))
    for n in range(steps + 1):
        x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
        d.rectangle([x, y, x + w - 1, y], fill=c)


def _n_shadow(px, x0, x1, y0, insets):
    """The pack's shadow on the ground, one row per inset, only where nothing is drawn."""
    for y, inset in enumerate(insets, y0):
        for x in range(x0 + inset, x1 - inset + 1):
            if px[x, y][3] == 0:
                px[x, y] = N_SHADE


def leaded(d, x0, y0, x1, y1, nx, ny, bar=None):
    """A pub window: dark glass in an iron frame, leaded into nx by ny lights;
    bar=(colour, row0, row1) is a bar counter seen through its bottom."""
    d.rectangle([x0, y0, x1, y1], fill=N_IRON_LO)
    pane(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    if bar:
        d.rectangle([x0 + 1, bar[1], x1 - 1, bar[2]], fill=bar[0])
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i // nx
        d.rectangle([x, y0 + 1, x, y1 - 1], fill=N_IRON_LO)
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j // ny
        d.rectangle([x0 + 1, y, x1 - 1, y], fill=N_IRON_LO)


def pub():
    """The fake British pub: a slate roof seen from above with a brick stack,
    a black-and-white half-timbered gable and upper storey over a bottle-green
    front in gold letters, leaded windows of dark glass. Not Sendai's red-fascia pub."""
    im, d = canvas(4, 4)                 # 128 x 128
    # ---- the roof, seen from above: a ridge cap, coursed slates, the eaves -------------------
    darker = {N_SLATE_HI: N_SLATE, N_SLATE: N_SLATE_LO, N_SLATE_LO: N_SLATE_DK,
              N_STEEL_HI: N_STEEL, N_STEEL: N_STEEL_LO, N_STEEL_LO: N_IRON}
    for y in range(1, 39):
        for x in range(2, 126):
            if y <= 3:
                c = (N_STEEL_HI, N_STEEL, N_STEEL_LO)[y - 1]
            elif y <= 34:
                k, j = (y - 4) % 4, (x + ((y - 4) // 4) * 3) % 6
                c = N_SLATE_LO if k == 3 or j == 0 else (N_SLATE_HI if k == 0 and j == 1 else N_SLATE)
            else:
                c = N_SLATE_LO if y <= 36 else N_SLATE_DK
            d.point((x, y), fill=darker.get(c, c) if x >= 120 else c)
    d.rectangle([62, 2, 65, 8], fill=N_STEEL)                     # the cross ridge to the gable
    d.rectangle([62, 2, 62, 8], fill=N_STEEL_HI); d.rectangle([65, 2, 65, 8], fill=N_STEEL_LO)
    # the brick stack and its shadow on the slates
    d.rectangle([101, 9, 114, 23], fill=N_SLATE_LO)
    d.rectangle([98, 6, 111, 20], fill=N_BRICK)
    for y in range(9, 21, 3):
        d.rectangle([98, y, 111, y], fill=N_BRICK_LO)
        for x in range(100 + (y // 3 % 2) * 3, 111, 6):
            d.rectangle([x, y - 2, x, y - 1], fill=N_BRICK_LO)
    d.rectangle([98, 6, 98, 20], fill=N_BRICK_HI)
    d.rectangle([97, 4, 112, 6], fill=N_STEEL)
    d.rectangle([97, 4, 112, 4], fill=N_STEEL_HI); d.rectangle([97, 6, 112, 6], fill=N_STEEL_LO)
    d.rectangle([100, 1, 102, 3], fill=N_IRON_LO); d.rectangle([106, 1, 108, 3], fill=N_IRON_LO)
    # ---- the gable, standing in front of the roof: plaster, black timbers, a little window ---
    for y in range(5, 40):
        half = max(y - 6, 0) * 26 // 34
        if y >= 8:
            d.rectangle([64 - half, y, 64 + half, y], fill=N_PLASTER)
        d.rectangle([64 - half, y, 64 - half + 3, y], fill=N_IRON)
        d.point((64 - half, y), fill=N_STEEL_LO)
        d.rectangle([64 + half - 3, y, 64 + half, y], fill=N_IRON_LO)
    d.rectangle([63, 8, 64, 39], fill=N_IRON_LO)                  # king post
    for y in (28, 29, 30):                                        # the collar, its shade under it
        half = (y - 6) * 26 // 34
        d.rectangle([64 - half + 4, y, 64 + half - 4, y], fill=N_PLASTER_LO if y == 30 else N_IRON_LO)
    _n_slant(d, 62, 30, 52, 39, 2, N_IRON_LO); _n_slant(d, 65, 30, 75, 39, 2, N_IRON_LO)
    leaded(d, 58, 14, 69, 25, 2, 2)
    # ---- the upper storey: half-timber --------------------------------------------------------
    d.rectangle([6, 40, 121, 73], fill=N_PLASTER)
    d.rectangle([110, 40, 121, 73], fill=N_PLASTER_LO)
    d.rectangle([6, 43, 121, 43], fill=N_PLASTER_LO)
    for x in (6, 30, 54, 73, 97, 119):
        d.rectangle([x, 40, x + 2, 73], fill=N_IRON_LO); d.rectangle([x, 43, x, 69], fill=N_IRON)
        if x + 3 <= 121:
            d.rectangle([x + 3, 43, x + 3, 69], fill=N_PLASTER_LO)
    d.rectangle([6, 40, 121, 42], fill=N_IRON_LO); d.rectangle([6, 70, 121, 73], fill=N_IRON_LO)
    d.rectangle([6, 40, 121, 40], fill=N_IRON); d.rectangle([6, 70, 121, 70], fill=N_IRON)
    for x0, y0, x1, y1 in ((9, 69, 28, 43), (100, 69, 119, 43), (33, 43, 52, 69), (76, 43, 95, 69)):
        _n_slant(d, x0, y0, x1, y1, 2, N_IRON_LO)
    for x0 in (34, 79):                                           # windows with flower boxes
        leaded(d, x0, 46, x0 + 15, 62, 3, 3)
        d.rectangle([x0 - 1, 63, x0 + 16, 64], fill=N_GREEN_LO); d.rectangle([x0 - 1, 65, x0 + 16, 66], fill=N_GREEN_DK)
        for x in range(x0, x0 + 16, 3):
            d.point((x, 63), fill=(N_BRICK_HI, N_GOLD_HI)[(x - x0) // 3 % 2]); d.point((x + 1, 63), fill=N_LEAF)
    # the hanging sign on its bracket: an oak
    d.rectangle([58, 46, 70, 46], fill=N_IRON_LO); d.rectangle([64, 46, 64, 48], fill=N_IRON_LO)
    d.rectangle([57, 49, 71, 67], fill=N_GOLD)
    d.rectangle([71, 49, 71, 67], fill=N_GOLD_LO); d.rectangle([57, 67, 71, 67], fill=N_GOLD_LO)
    d.rectangle([58, 50, 70, 66], fill=N_GREEN_LO)
    d.rectangle([63, 60, 64, 64], fill=N_WOOD)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 17:
                d.point((64 + dx, 56 + dy), fill=N_LEAF if dx + dy < -1 else N_GREEN_HI)
    # ---- the fascia: bottle green, gold letters ------------------------------------------------
    d.rectangle([4, 74, 123, 88], fill=N_GREEN_LO)
    d.rectangle([4, 74, 123, 74], fill=N_GREEN_HI); d.rectangle([4, 75, 123, 75], fill=N_GREEN)
    d.rectangle([4, 87, 123, 88], fill=N_GREEN_DK); d.rectangle([118, 74, 123, 88], fill=N_GREEN_DK)
    d.rectangle([8, 77, 117, 77], fill=N_GOLD_LO); d.rectangle([8, 85, 117, 85], fill=N_GOLD_LO)
    ctext(d, 'THE OLD OAK', 64, 78, N_GOLD_HI)
    # ---- the front: pilasters, two leaded bar windows, stall risers -----------------------------
    d.rectangle([6, 89, 121, 122], fill=N_GREEN_LO); d.rectangle([6, 89, 121, 90], fill=N_GREEN_DK)
    for x0, x1 in ((13, 32), (37, 56), (99, 114)):              # recessed riser panels
        d.rectangle([x0, 114, x1, 120], fill=N_GREEN)
        d.rectangle([x0, 114, x1, 114], fill=N_GREEN_DK); d.rectangle([x0, 114, x0, 120], fill=N_GREEN_DK)
        d.rectangle([x0 + 1, 115, x1, 119], fill=N_GREEN_LO)
    for x in (6, 60, 92, 118):
        for i, c in enumerate((N_GREEN_HI, N_GREEN, N_GREEN, N_GREEN_DK)):
            d.rectangle([x + i, 89, x + i, 122], fill=c)
        d.rectangle([x, 89, x + 3, 91], fill=N_GOLD); d.rectangle([x, 91, x + 3, 91], fill=N_GOLD_LO)
    leaded(d, 11, 93, 58, 111, 6, 2, bar=(N_WOOD, 108, 110))
    d.rectangle([34, 93, 35, 111], fill=N_IRON_LO)
    leaded(d, 97, 93, 116, 111, 3, 2, bar=(N_WOOD, 108, 110))
    # the door (cell 2): oxblood, brass, a fanlight
    d.rectangle([65, 91, 90, 122], fill=N_GREEN_DK)
    leaded(d, 66, 91, 89, 98, 4, 1)
    d.rectangle([67, 99, 88, 122], fill=N_OX); d.rectangle([88, 99, 88, 122], fill=N_OX_LO)
    for x0, y0 in ((70, 102), (79, 102), (70, 113), (79, 113)):
        d.rectangle([x0, y0, x0 + 6, y0 + (8 if y0 == 102 else 6)], outline=N_OX_LO)
    d.rectangle([86, 110, 87, 111], fill=N_GOLD_HI); d.rectangle([70, 121, 85, 122], fill=N_GOLD)
    for x in (62, 93):                                            # brass lamps
        d.rectangle([x - 2, 91, x + 2, 92], fill=N_IRON_LO)
        d.rectangle([x - 1, 93, x + 1, 97], fill=N_GOLD); d.rectangle([x, 94, x, 96], fill=N_GOLD_HI)
        d.point((x, 98), fill=N_IRON_LO)
    # the step
    d.rectangle([4, 123, 123, 125], fill=N_STEEL_HI); d.rectangle([4, 125, 123, 125], fill=N_STEEL)
    for x in range(4 + 15, 124, 16):
        d.rectangle([x, 123, x, 125], fill=N_STEEL)
    # the ALE board on the step
    d.rectangle([44, 108, 56, 123], fill=N_WOOD); d.rectangle([45, 109, 55, 122], fill=N_SLATE_DK)
    text(d, 'ALE', 46, 111, N_PLASTER_LO)
    d.rectangle([46, 119, 54, 119], fill=N_GOLD)
    outline(im, NAVY)
    _n_shadow(im.load(), 3, 124, 126, (0, 2))
    return im


def rail_run(d, y, x0=0, x1=31):
    """The riverside railing standing on y+19: a round top rail, steel
    balusters, a granite kerb. Its west post is at x0 (a run's posts fall on
    cell edges); rails and kerb run the full width so cells join."""
    d.rectangle([x0, y + 15, x1, y + 19], fill=N_STEEL_HI)
    d.rectangle([x0, y + 15, x1, y + 15], fill=N_STONE_HI); d.rectangle([x0, y + 19, x1, y + 19], fill=N_STEEL)
    for x in range(x0 + 15, x1 + 1, 16):
        d.rectangle([x, y + 16, x, y + 18], fill=N_STEEL)
    for x in range(x0 + 8, x1, 8):
        d.rectangle([x, y + 3, x, y + 14], fill=N_STEEL_LO); d.rectangle([x + 1, y + 3, x + 1, y + 14], fill=N_IRON)
    d.rectangle([x0, y + 11, x1, y + 11], fill=N_IRON)
    for i, c in enumerate((N_STEEL, N_STEEL_LO, N_IRON)):
        d.rectangle([x0, y + i, x1, y + i], fill=c)
    d.rectangle([x0, y - 1, x0, y + 14], fill=N_STEEL); d.rectangle([x0 + 1, y - 1, x0 + 1, y + 14], fill=N_STEEL_LO)
    d.rectangle([x0, y - 2, x0 + 1, y - 2], fill=N_STEEL_HI)


def river_rail(lanterns=False):
    im, d = canvas(1, 2 if lanterns else 1)
    oy = 32 if lanterns else 0
    rail_run(d, oy + 11)
    if lanterns:
        for x, c in ((15, N_STEEL), (16, N_STEEL_LO), (17, N_IRON)):     # the standard
            d.rectangle([x, 10, x, oy + 25], fill=c)
        d.rectangle([14, oy + 22, 18, oy + 26], fill=N_IRON); d.rectangle([14, oy + 22, 18, oy + 22], fill=N_STEEL)
        for i, c in enumerate((N_STEEL, N_STEEL_LO, N_IRON)):             # the cross arm
            d.rectangle([3, 11 + i, 29, 11 + i], fill=c)
        d.rectangle([14, 7, 18, 9], fill=N_STEEL)
        d.rectangle([14, 7, 18, 7], fill=N_STEEL_HI); d.rectangle([18, 8, 18, 9], fill=N_IRON)
        d.rectangle([16, 5, 16, 6], fill=N_GOLD)
        for k in range(6):
            d.point((9 + k, 14 + k), fill=N_IRON); d.point((23 - k, 14 + k), fill=N_IRON)
        # two paper lanterns lit dim gold: red, and cream with a red mark
        for x, body, hi, lo, mark in ((3, N_BRICK_HI, rgb('e78d7b'), N_BRICK, N_PLASTER),
                                      (20, N_PLASTER_LO, N_PLASTER, N_PLASTER_DK, N_BRICK_HI)):
            d.rectangle([x + 4, 14, x + 4, 15], fill=N_IRON_LO)
            d.rectangle([x + 2, 16, x + 6, 17], fill=N_IRON_LO)
            d.rectangle([x, 18, x + 8, 31], fill=body)
            for yy in (20, 30):
                d.rectangle([x + 1, yy, x + 7, yy], fill=lo)
            d.rectangle([x + 1, 21, x + 7, 28], fill=N_GOLD); d.rectangle([x + 3, 23, x + 5, 25], fill=N_GOLD_HI)
            d.rectangle([x + 4, 26, x + 4, 27], fill=mark)
            d.rectangle([x, 18, x, 31], fill=hi); d.rectangle([x + 8, 18, x + 8, 31], fill=lo)
            for cx, cy in ((x, 18), (x + 8, 18), (x, 31), (x + 8, 31)):
                d.point((cx, cy), fill=CLEAR)
            d.rectangle([x + 2, 32, x + 6, 33], fill=N_IRON_LO)
            d.rectangle([x + 4, 34, x + 4, 36], fill=N_GOLD)
    outline(im, NAVY)
    return im


def nakasu_gate():
    """The district's gate sign: steel posts wound with pink and blue lights, a
    marquee arc of gold bulbs, NAKASU in kana as pink tube on a dark board. Not
    Sapporo's red ramen gate."""
    im, d = canvas(4, 4)                 # 128 x 128
    for x0 in (7, 113):
        d.rectangle([x0, 30, x0 + 7, 122], fill=N_STEEL_LO)
        d.rectangle([x0, 30, x0 + 1, 122], fill=N_STEEL); d.rectangle([x0 + 5, 30, x0 + 7, 122], fill=N_IRON)
        d.rectangle([x0 - 3, 118, x0 + 10, 125], fill=N_IRON)
        d.rectangle([x0 - 3, 118, x0 + 10, 118], fill=N_STEEL); d.rectangle([x0 + 8, 119, x0 + 10, 125], fill=N_IRON_LO)
        for y in range(62, 118):                                  # a spiral of lights
            d.point((x0 + (y - 62) % 8, y), fill=(N_PINK, N_CYAN)[((y - 62) // 8) % 2])

    def band(x, y):
        dx, dy = x - 64, y - 62
        return dx * dx * 3025 + dy * dy * 3600 <= 3600 * 3025 and dx * dx * 2401 + dy * dy * 2916 > 2916 * 2401
    for y in range(6, 31):                                        # the marquee arc
        for x in range(128):
            if band(x, y):
                d.point((x, y), fill=N_STEEL if not band(x, y - 1) else (N_IRON if not band(x, y + 1) else N_STEEL_LO))
    for i, x in enumerate(range(16, 113, 8)):                     # its bulbs
        top = next(y for y in range(6, 63) if band(x, y))
        if top + 3 < 30:
            d.rectangle([x, top + 2, x + 1, top + 3], fill=(N_GOLD, N_GOLD_HI)[i % 2])

    def board(x0, y0, x1, y1):
        d.rectangle([x0, y0, x1, y1], fill=N_IRON)
        d.rectangle([x0, y0, x1, y0], fill=N_STEEL_HI); d.rectangle([x0, y0 + 1, x0, y1 - 1], fill=N_STEEL)
        for y in range(y0 + 1, y1):
            d.rectangle([x0 + 1, y, x1 - 1, y], fill=(N_NIGHT, N_NIGHT_HI)[y % 2])
    board(10, 30, 117, 62)
    d.rectangle([12, 32, 115, 60], outline=N_CYAN_LO)
    d.rectangle([12, 32, 115, 32], fill=N_CYAN); d.rectangle([12, 60, 115, 60], fill=N_CYAN)
    neon(d, lambda dx, dy, c: kana(d, ['na', 'ka', 'su'], 30 + dx, 36 + dy, c, 3), N_PINK, N_PINK_DK)
    # a crescent moon and stars in the head of the arc
    for y in range(9, 28):
        for x in range(54, 75):
            if (x - 64) ** 2 + (y - 18) ** 2 <= 68 and (x - 69) ** 2 + (y - 16) ** 2 > 62:
                d.point((x, y), fill=N_GOLD_HI if (x - 64) + (y - 18) < 2 else N_GOLD)
    for x, y, c in ((79, 17, N_CYAN), (46, 21, N_PINK), (89, 25, N_GOLD_HI)):
        d.rectangle([x - 2, y, x + 2, y], fill=c); d.rectangle([x, y - 2, x, y + 2], fill=c)
    # the under-board: NAKASU in blue, hanging on chains
    d.rectangle([34, 63, 34, 66], fill=N_IRON); d.rectangle([93, 63, 93, 66], fill=N_IRON)
    board(30, 67, 97, 78)
    neon(d, lambda dx, dy, c: ctext(d, 'NAKASU', 64 + dx, 69 + dy, c), N_CYAN, N_CYAN_LO)
    outline(im, NAVY)
    px = im.load()
    _n_shadow(px, 3, 18, 126, (0, 2)); _n_shadow(px, 109, 124, 126, (0, 2))
    return im


# ==============================================================================
# Canal City
# ==============================================================================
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


def fan_tex(x, y):
    """Warm setts laid in fans (period 16 x 8): arcs of ochre, cream joints."""
    row = y // 8
    cx = (x + (8 if row % 2 else 0)) % 16 - 8
    cy = y % 8
    r = math.hypot(cx, cy + 1.0)
    band = int(r / 2.3)
    if abs(r - band * 2.3) < 0.55 or (cy == 0 and abs(cx) >= 7):
        return rgb('b08c68')
    k = h3(x // 2, y // 2, 4)
    tones = (rgb('dcb486'), rgb('d2a878'), rgb('e2c092'), rgb('cc9e74'))
    c = tones[(band + row) % 4]
    return rgb('c0946e') if k < 16 else c


def fan_kerb(m, along):
    if m == 3:
        return rgb('a8744e')
    if m == 0:
        return rgb('fff6e0') if along % 16 != 15 else rgb('d8c49c')
    return (TERRA if m == 1 else rgb('f1e2c4')) if along % 16 != 15 else rgb('d8c49c')


def herring_tex(x, y):
    """Mauve brick in herringbone (period 16): bricks 8 x 4 and 4 x 8."""
    u, v = x % 16, y % 16
    # the classic 2:1 herringbone on a 4px module
    a, b = u // 4, v // 4
    horiz = (a + b) % 4 in (0, 1)
    if horiz:
        start = (a + b) % 4 == 0
        edge = (v % 4 == 3) or (start and u % 4 == 0) or ((not start) and u % 4 == 3)
        idx = (a - (0 if start else 1) + b * 3) % 5
    else:
        start = (a + b) % 4 == 2
        edge = (u % 4 == 3) or (start and v % 4 == 0) or ((not start) and v % 4 == 3)
        idx = (a * 3 + b - (0 if start else 1) + 2) % 5
    if edge:
        return rgb('6f5e72')
    tones = (rgb('a48a9a'), rgb('97808f'), rgb('ad94a2'), rgb('9c8494'), rgb('8f788a'))
    c = tones[idx]
    return rgb('b7a0ac') if h3(x, y, 8) < 6 else c


def herring_kerb(m, along):
    if m == 3:
        return rgb('6f5e72')
    if along % 16 == 15:
        return rgb('8a8e98')
    return rgb('dde0e5') if m == 0 else rgb('b9bdc4')


# ==============================================================================
# Old Hakata
# ==============================================================================
def timber_posts(d, xs, y0, y1, pal=None, w=3):
    base, hi, lo, dk = pal or (DWOOD, DWOOD_HI, DWOOD_LO, DWOOD_DK)
    for x in xs:
        bar(d, x, y0, x + w, y1, base, hi, dk)


# ---- the Old Hakata houses, in the house look (#360) -------------------------------------
# The pack's colours only (art-source/GuttyKreum), rectangles and points only: kawara in
# courses on a roof seen from above, dark glass with a slanted glare, lamps and lit paper
# in the pack's dim gold, a navy silhouette and its shadow on the ground. The names are
# this group's own (OH_), so the other Fukuoka groups' redraws do not meet them.
from generate_sendai_art import roof_tile, pane, ROOF_LIT   # noqa: E402

OH_SHADE = rgb('2a3151', 90)
OH_EAVE, OH_RIDGE, OH_RIDGE_HI = rgb('191c2a'), rgb('434857'), rgb('53596d')
OH_TIMBER = (rgb('71412a'), rgb('aa775f'), rgb('5a3827'), rgb('3f210f'))      # base, hi, lo, dk
OH_CEDAR = (rgb('a68777'), rgb('be9e8c'), rgb('8e7366'), rgb('7c5d56'))
OH_PLASTER, OH_PLASTER_HI, OH_PLASTER_LO = rgb('e4cecc'), rgb('fafcfd'), rgb('be9e8c')
OH_GLASS, OH_GLASS_LO, OH_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
OH_LAMP, OH_LAMP_HI, OH_LAMP_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b')
OH_RED, OH_RED_HI, OH_RED_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
OH_BLUE, OH_BLUE_HI = rgb('314b8e'), rgb('425faa')
OH_STONE, OH_STONE_HI, OH_STONE_LO = rgb('848295'), rgb('a4b0b5'), rgb('53596d')
OH_BRONZE, OH_BRONZE_LO = rgb('395050'), rgb('2e4040')


def oh_roof(im, y0, y1, top, bottom, tones=None):
    """A slope of the pack's kawara seen from above, from `top` (x0, x1) at y0
    out to `bottom` at y1: a ridge course, the lit west hip, the east one in
    shade, a dark eave."""
    px, n = im.load(), y1 - y0
    for y in range(y0, y1 + 1):
        k = y - y0
        x0 = top[0] + (bottom[0] - top[0]) * k // n
        x1 = top[1] + (bottom[1] - top[1]) * k // n
        for x in range(x0, x1 + 1):
            if k < 3:
                c = OH_RIDGE_HI if k == 0 else OH_RIDGE
            elif k >= n - 1 or x > x1 - 2:
                c = OH_EAVE
            elif x < x0 + 2:
                c = OH_RIDGE_HI
            else:
                c = roof_tile(x, k, tones)
            px[x, y] = c


def oh_oval(d, cx, cy, rx, ry, c):
    """A filled oval, a row at a time, in whole numbers."""
    for dy in range(-ry, ry + 1):
        w = 0
        while (w + 1) * (w + 1) * ry * ry + dy * dy * rx * rx <= rx * rx * ry * ry + rx * ry:
            w += 1
        d.rectangle([cx - w, cy + dy, cx + w, cy + dy], fill=c)


def oh_frame(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y0], fill=c); d.rectangle([x0, y1, x1, y1], fill=c)
    d.rectangle([x0, y0, x0, y1], fill=c); d.rectangle([x1, y0, x1, y1], fill=c)


def oh_planks(d, x0, y0, x1, y1, pal, step=4):
    """Upright boards: a lit top edge, a joint every `step`, the foot in shade."""
    base, hi, lo, dk = pal
    d.rectangle([x0, y0, x1, y1], fill=base)
    for x in range(x0 + step - 1, x1 + 1, step):
        d.rectangle([x, y0, x, y1], fill=lo)
    d.rectangle([x0, y0, x1, y0], fill=hi)
    d.rectangle([x0, y1 - 1, x1, y1], fill=dk)


def oh_ground(im, x0, y0, x1, y1):
    """The house's shadow on the pavement, in the pixels still clear."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not px[x, y][3]:
                px[x, y] = OH_SHADE


def oh_noren(d, x0, y0, x1, y1, cloth, hi, lo, slits):
    """A split curtain: lit along the rod, its hem and the slits in shade."""
    d.rectangle([x0, y0, x1, y1], fill=cloth)
    d.rectangle([x0, y0, x1, y0], fill=hi)
    d.rectangle([x0, y1, x1, y1], fill=lo)
    for x in slits:
        d.rectangle([x, (y0 + y1) // 2 + 2, x, y1], fill=OH_GLASS)


def kato_mado(d, cx, y0, y1, w=13, lit=False):
    """A bell-shaped temple window in a vermilion rim: dark glass behind its
    lattice, or the hall's lamp in dim gold when `lit`."""
    half_w, rise = w // 2, max(1, (y1 - y0) * 2 // 5)
    for y in range(y0, y1 + 1):
        k = y - y0
        half = half_w if k >= rise else half_w - (half_w - 1) * (rise - k) * (rise - k) // (rise * rise)
        for x in range(cx - half, cx + half + 1):
            if x == cx - half or y == y0:
                c = OH_RED
            elif x == cx + half or y == y1:
                c = OH_RED_LO
            elif (x - cx) % 3 == 0:
                c = OH_TIMBER[2] if lit else OH_TIMBER[3]
            elif lit:
                c = OH_LAMP_LO if y >= y1 - 3 else (OH_LAMP_HI if abs(x - cx) < 3 and k < (y1 - y0) * 2 // 3 else OH_LAMP)
            else:
                c = OH_GLASS_LO if k < 4 else (OH_GLARE if (x - cx + y1 - y) % 9 == 4 else OH_GLASS)
            d.point((x, y), fill=c)
    d.point((cx, y0 - 1), fill=OH_RED)


def tochoji_hall():
    """Tochoji's low wooden hall: a broad roof of old tile seen from above, a
    plaster gable in its face, dark timber and white plaster under it, the
    great-buddha plaque over open doors."""
    im, d = canvas(5, 4)                 # 160 x 128
    wood, wood_hi, wood_lo, wood_dk = OH_TIMBER
    # ---- the roof --------------------------------------------------------------------
    oh_roof(im, 10, 54, (30, 129), (3, 156))
    d.rectangle([26, 5, 133, 9], fill=OH_RIDGE); d.rectangle([26, 5, 133, 5], fill=OH_RIDGE_HI)   # the ridge bar
    d.rectangle([26, 9, 133, 9], fill=OH_EAVE)
    for x in range(30, 132, 5):
        d.point((x, 7), fill=OH_RIDGE_HI)
    for x0 in (20, 134):                                          # its end tiles
        d.rectangle([x0, 2, x0 + 5, 10], fill=OH_RIDGE); d.rectangle([x0, 2, x0, 10], fill=OH_RIDGE_HI)
        d.rectangle([x0 + 5, 3, x0 + 5, 10], fill=OH_EAVE)
    # the gable in the roof's face: plaster, its struts and tie beam, a gilt boss
    for y in range(18, 39):
        half = y - 16
        d.rectangle([80 - half, y, 80 + half, y], fill=OH_PLASTER if y > 22 else OH_RIDGE)
        d.rectangle([80 - half, y, 80 - half + 1, y], fill=OH_RIDGE_HI)
        d.rectangle([80 + half - 1, y, 80 + half, y], fill=OH_EAVE)
    d.rectangle([71, 23, 89, 23], fill=OH_PLASTER_LO)
    d.rectangle([58, 39, 102, 40], fill=OH_EAVE)
    for x in (70, 80, 90):
        d.rectangle([x, 26 + abs(80 - x), x + 1, 38], fill=wood)
    d.rectangle([66, 33, 94, 33], fill=wood); d.rectangle([66, 34, 94, 34], fill=wood_lo)
    oh_oval(d, 80, 28, 3, 3, OH_LAMP_LO); oh_oval(d, 80, 28, 2, 2, OH_LAMP); d.point((79, 27), fill=OH_LAMP_HI)
    # ---- the bracket band under the eave ---------------------------------------------------
    d.rectangle([8, 55, 151, 60], fill=wood_dk)
    for x in range(10, 151, 6):
        d.rectangle([x, 57, x + 2, 59], fill=OH_PLASTER_LO); d.point((x, 57), fill=OH_PLASTER)
    d.rectangle([8, 61, 151, 63], fill=wood); d.rectangle([8, 61, 151, 61], fill=wood_hi)
    d.rectangle([8, 63, 151, 63], fill=wood_lo)
    # ---- the wall: bays of plaster between dark posts, a boarded dado ------------------------
    d.rectangle([10, 64, 149, 97], fill=OH_PLASTER)
    d.rectangle([10, 64, 149, 65], fill=OH_PLASTER_LO)            # the beam's shade
    for x in (12, 34, 106, 130):                                  # and each post's
        d.rectangle([x, 66, x, 97], fill=OH_PLASTER_LO)
    for x in (29, 53, 125, 147):
        d.rectangle([x, 66, x, 97], fill=OH_PLASTER_HI)
    oh_planks(d, 10, 98, 149, 108, OH_TIMBER)
    timber_posts(d, (8, 30, 54, 102, 126, 148), 64, 110, OH_TIMBER)
    kato_mado(d, 20, 72, 92); kato_mado(d, 42, 72, 92, lit=True)
    kato_mado(d, 116, 72, 92, lit=True); kato_mado(d, 138, 72, 92)
    # ---- the open centre bay: the gilded buddha in the hall's lamplight ----------------------
    d.rectangle([58, 64, 101, 110], fill=OH_GLASS)
    d.rectangle([58, 64, 101, 66], fill=OH_EAVE)
    oh_oval(d, 80, 81, 13, 13, OH_LAMP_LO); oh_oval(d, 80, 81, 12, 12, wood_lo)   # the halo
    oh_oval(d, 80, 81, 8, 8, wood)
    d.rectangle([78, 71, 82, 73], fill=OH_LAMP_LO); d.point((79, 71), fill=OH_LAMP)   # the topknot
    oh_oval(d, 80, 79, 4, 5, OH_LAMP)                             # the head: its hair, ears, eyes and mouth
    d.rectangle([77, 74, 83, 75], fill=OH_LAMP_LO); d.rectangle([77, 76, 78, 78], fill=OH_LAMP_HI)
    d.rectangle([75, 78, 75, 82], fill=OH_LAMP_LO); d.rectangle([85, 78, 85, 82], fill=OH_LAMP_LO)
    d.point((78, 80), fill=OH_LAMP_LO); d.point((82, 80), fill=OH_LAMP_LO); d.rectangle([79, 82, 81, 82], fill=OH_LAMP_LO)
    d.rectangle([78, 85, 82, 85], fill=OH_LAMP_LO)                # the neck's shade
    for y in range(86, 98):                                       # the shoulders
        half = 9 + (y - 86) // 4
        d.rectangle([80 - half, y, 80 + half, y], fill=OH_LAMP)
        d.rectangle([80 - half, y, 80 - half + 2, y], fill=OH_LAMP_HI)
        d.rectangle([80 + half - 1, y, 80 + half, y], fill=OH_LAMP_LO)
        d.point((80 + (y - 86) // 2, y), fill=OH_LAMP_LO)         # the robe's fold
    oh_oval(d, 81, 99, 16, 5, OH_LAMP_LO); oh_oval(d, 80, 98, 16, 5, OH_LAMP)     # the folded knees
    d.rectangle([68, 94, 78, 94], fill=OH_LAMP_HI)
    d.rectangle([76, 93, 84, 96], fill=OH_LAMP_HI); d.rectangle([76, 97, 84, 97], fill=OH_LAMP_LO)   # hands in the lap
    d.rectangle([62, 104, 98, 108], fill=OH_RED_LO); d.rectangle([62, 104, 98, 104], fill=OH_RED)    # the lotus dais
    for x in range(64, 98, 5):
        d.point((x, 106), fill=OH_LAMP)
    for x0 in (58, 97):                                           # the doors folded back
        d.rectangle([x0, 67, x0 + 4, 110], fill=wood); d.rectangle([x0, 67, x0, 110], fill=wood_hi)
        d.rectangle([x0 + 4, 67, x0 + 4, 110], fill=wood_dk)
        for y in range(71, 108, 8):
            d.point((x0 + 2, y), fill=OH_LAMP)
    # ---- the plaque: gold on a dark board, DAI-BUTSU -----------------------------------------
    d.rectangle([62, 44, 97, 62], fill=OH_EAVE)
    oh_frame(d, 62, 44, 97, 62, OH_LAMP); oh_frame(d, 64, 46, 95, 60, OH_LAMP_LO)
    glyph(d, DAI, 66, 47, OH_LAMP_HI, 2); glyph(d, BUTSU, 81, 47, OH_LAMP_HI, 2)
    d.rectangle([62, 61, 97, 62], fill=OH_LAMP_LO)
    for x in (36, 120):                                           # bronze lanterns under the eave
        d.rectangle([x + 2, 61, x + 2, 63], fill=OH_EAVE)
        d.rectangle([x - 1, 64, x + 5, 64], fill=OH_BRONZE_LO)
        d.rectangle([x, 65, x + 4, 72], fill=OH_BRONZE); d.rectangle([x, 65, x, 72], fill=OH_RIDGE_HI)
        d.rectangle([x + 1, 67, x + 3, 70], fill=OH_LAMP); d.point((x + 2, 68), fill=OH_LAMP_HI)
        d.point((x + 2, 73), fill=OH_BRONZE_LO)
    # ---- the stone base and the steps, an incense urn ----------------------------------------
    d.rectangle([4, 110, 155, 122], fill=OH_STONE); d.rectangle([4, 110, 155, 110], fill=OH_STONE_HI)
    for x in range(4, 156, 19):
        d.rectangle([x, 111, x, 118], fill=OH_STONE_LO)
    for x in range(4, 156):
        if x % 2:
            d.point((x, 118), fill=OH_STONE_LO)
    d.rectangle([4, 119, 155, 122], fill=OH_STONE_LO)
    for k in range(4):
        y = 110 + k * 3
        d.rectangle([56 - k * 2, y, 103 + k * 2, y + 2], fill=OH_STONE_HI if k % 2 == 0 else OH_STONE)
        d.rectangle([56 - k * 2, y + 2, 103 + k * 2, y + 2], fill=OH_STONE_LO)
    d.rectangle([20, 104, 32, 108], fill=OH_BRONZE_LO); d.rectangle([18, 100, 34, 104], fill=OH_BRONZE)
    d.rectangle([18, 100, 34, 100], fill=OH_RIDGE_HI); d.rectangle([33, 101, 34, 104], fill=OH_BRONZE_LO)
    d.rectangle([22, 108, 23, 112], fill=OH_BRONZE_LO); d.rectangle([29, 108, 30, 112], fill=OH_BRONZE_LO)
    d.rectangle([20, 99, 32, 99], fill=OH_STONE_HI)
    for n, (x, y) in enumerate(((26, 97), (26, 96), (27, 95), (27, 94), (26, 93))):                   # its smoke
        d.point((x, y), fill=OH_STONE_HI if n % 2 else OH_PLASTER_HI)
    outline(im, NAVY)
    oh_ground(im, 7, 124, 159, 126); oh_ground(im, 157, 112, 159, 123)
    return im


def mushiko(d, x0, y0, x1, y1):
    """A mushiko-mado: slits cut in an upstairs plaster wall, dark behind."""
    d.rectangle([x0, y0, x1, y1], fill=OH_PLASTER_LO)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=OH_PLASTER)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=OH_PLASTER_HI)
    for x in range(x0 + 3, x1 - 1, 4):
        d.rectangle([x, y0 + 2, x + 1, y1 - 2], fill=OH_GLASS)
        d.rectangle([x, y0 + 2, x + 1, y0 + 2], fill=OH_EAVE)


def kenjo(d, x0, y0, x1, y1, ground, mark, fine):
    """Hakata-ori's kenjo pattern: bands of small motifs between stripes."""
    d.rectangle([x0, y0, x1, y1], fill=ground)
    for x in range(x0, x1 + 1):
        u = (x - x0) % 8
        if u in (0, 7):
            d.rectangle([x, y0, x, y1], fill=fine)
        elif u == 3 or u == 4:
            for y in range(y0, y1 + 1):
                if (y - y0) % 4 in ((0, 1) if u == 3 else (2, 3)):
                    d.point((x, y), fill=mark)


def cedar_lattice(d, x0, y0, x1, y1, lit=False, pal=OH_CEDAR):
    """Fine bars (cedar, or `pal`) over dark glass, or over paper in the lamp's dim gold."""
    base, hi, lo, dk = pal
    d.rectangle([x0, y0, x1, y1], fill=OH_LAMP if lit else OH_GLASS)
    if lit:
        d.rectangle([x0, y1 - (y1 - y0) // 3, x1, y1], fill=OH_LAMP_LO)
    else:
        d.rectangle([x0, y0, x1, y0 + 2], fill=OH_GLASS_LO)
    for x in range(x0, x1 + 1, 2):
        d.rectangle([x, y0, x, y1], fill=base if (x // 2) % 4 else hi)
    d.rectangle([x0, y0, x1, y0], fill=lo); d.rectangle([x0, (y0 + y1) // 2, x1, (y0 + y1) // 2], fill=lo)
    d.rectangle([x0, y1, x1, y1], fill=dk)


def ori_shop():
    """A Hakata-ori merchant's front: silver-grey tile seen from above, white
    plaster with mushiko slits upstairs, unpainted cedar lattice below, bolts
    of obi cloth behind the show window's dark glass."""
    im, d = canvas(4, 4)                 # 128 x 128
    cedar, cedar_hi, cedar_lo, cedar_dk = OH_CEDAR
    oh_roof(im, 4, 36, (7, 120), (2, 125), ROOF_LIT)
    d.rectangle([6, 37, 121, 61], fill=OH_PLASTER)
    d.rectangle([6, 37, 121, 38], fill=OH_PLASTER_LO)             # the eave's shade
    d.rectangle([6, 39, 6, 61], fill=OH_PLASTER_HI); d.rectangle([118, 39, 121, 61], fill=OH_PLASTER_LO)
    mushiko(d, 12, 44, 44, 58); mushiko(d, 84, 44, 116, 58)
    # the shop board: cedar, the name in indigo kana
    d.rectangle([48, 42, 80, 60], fill=cedar_hi)
    d.rectangle([49, 43, 79, 43], fill=OH_PLASTER); d.rectangle([49, 59, 79, 59], fill=cedar)
    oh_frame(d, 48, 42, 80, 60, cedar_dk)
    kana(d, ['ha', 'ka', 'ta'], 53, 44, OH_BLUE); kana(d, ['o', 'ri'], 57, 52, OH_RED_LO)
    oh_roof(im, 62, 76, (5, 122), (1, 126), ROOF_LIT)             # the pent roof
    # ---- the ground floor ------------------------------------------------------------------
    d.rectangle([6, 77, 121, 122], fill=cedar_dk)
    d.rectangle([6, 77, 121, 78], fill=OH_TIMBER[2])              # the pent's shade
    timber_posts(d, (6, 60, 92, 118), 79, 122, OH_CEDAR)
    # the show window (cells 0-1): bolts of obi in kenjo stripes behind the glass, one unrolled
    d.rectangle([11, 80, 58, 112], fill=NAVY)
    pane(d, 12, 81, 57, 111, 13)
    d.rectangle([31, 83, 38, 83], fill=OH_EAVE); d.rectangle([32, 84, 37, 86], fill=OH_LAMP)   # the window's lamp
    d.rectangle([33, 85, 36, 85], fill=OH_LAMP_HI)
    obis = ((OH_BLUE, OH_PLASTER_HI, OH_BLUE_HI), (OH_RED_LO, OH_LAMP_HI, OH_RED), (OH_PLASTER, OH_RED, OH_PLASTER_LO),
            (OH_BRONZE, OH_PLASTER, OH_RIDGE), (OH_LAMP, cedar_dk, OH_LAMP_HI), (NAVY, OH_LAMP_HI, OH_BLUE))
    for i, (g, m, f) in enumerate(obis):
        x = 14 + i * 7
        kenjo(d, x, 89 + (i % 2) * 2, x + 5, 106, g, m, f)
        d.rectangle([x, 106, x + 5, 108], fill=cedar_lo)
    kenjo(d, 12, 104, 57, 110, OH_PLASTER, OH_BLUE, OH_RED)
    d.rectangle([12, 111, 57, 111], fill=OH_GLASS_LO)
    oh_planks(d, 10, 113, 59, 122, OH_CEDAR, 3)
    # the door (cell 2): a long indigo noren with the kenjo band
    d.rectangle([64, 79, 91, 122], fill=OH_GLASS)
    cedar_lattice(d, 65, 98, 77, 121, True); cedar_lattice(d, 79, 98, 90, 121, True)
    oh_noren(d, 64, 80, 91, 100, OH_BLUE, OH_BLUE_HI, NAVY, (71, 78, 85))
    d.rectangle([65, 94, 90, 94], fill=OH_BLUE_HI)
    for x in range(65, 91, 2):
        d.point((x, 96), fill=OH_PLASTER_HI)
    oh_oval(d, 78, 87, 4, 4, OH_PLASTER_HI); oh_oval(d, 78, 87, 3, 3, OH_BLUE)    # the house's crest
    d.rectangle([76, 87, 80, 87], fill=OH_PLASTER_HI); d.rectangle([78, 85, 78, 89], fill=OH_PLASTER_HI)
    # cell 3: cedar lattice, a paper lantern hung before it, a tub of thread spools
    cedar_lattice(d, 97, 80, 116, 108)
    d.rectangle([109, 79, 109, 93], fill=OH_EAVE)
    d.rectangle([105, 94, 113, 107], fill=OH_EAVE)
    d.rectangle([106, 96, 112, 105], fill=OH_LAMP); d.rectangle([106, 96, 106, 105], fill=OH_LAMP_HI)
    d.rectangle([108, 98, 110, 103], fill=OH_LAMP_HI); d.rectangle([112, 96, 112, 105], fill=OH_LAMP_LO)
    d.rectangle([96, 109, 117, 122], fill=cedar); d.rectangle([96, 109, 117, 109], fill=cedar_hi)
    d.rectangle([96, 121, 117, 122], fill=cedar_lo)
    for i, x in enumerate((98, 104, 110)):
        d.rectangle([x, 112, x + 4, 119], fill=(OH_RED, OH_BLUE_HI, OH_LAMP)[i])
        d.rectangle([x, 112, x + 4, 112], fill=OH_PLASTER_HI); d.rectangle([x, 119, x + 4, 119], fill=cedar_dk)
    d.rectangle([4, 122, 123, 123], fill=OH_STONE_LO); d.rectangle([4, 122, 123, 122], fill=OH_STONE)
    outline(im, NAVY)
    oh_ground(im, 4, 125, 127, 127)
    return im


def cracker(d, x, y, r=3, nori=True):
    """A rice cracker: glazed gold, lit from the upper left, a strip of nori."""
    oh_oval(d, x, y, r, r, OH_LAMP_LO)
    oh_oval(d, x, y, r - 1, r - 1, OH_LAMP)
    d.point((x - 1, y - r + 1), fill=OH_LAMP_HI); d.point((x - r + 1, y - 1), fill=OH_LAMP_HI)
    if nori:
        d.rectangle([x - r + 1, y, x + r - 1, y], fill=OH_BRONZE_LO)


def senbei_shop():
    """A rice-cracker shop: silver-grey tile seen from above, dark slatted
    timber upstairs with a great cracker for a sign, the toasting griddle open
    to the street."""
    im, d = canvas(3, 4)                 # 96 x 128
    wood, wood_hi, wood_lo, wood_dk = OH_TIMBER
    oh_roof(im, 4, 35, (6, 89), (2, 93), ROOF_LIT)
    for x in range(5, 91):
        d.rectangle([x, 36, x, 63], fill=(wood, wood_lo, wood_dk)[(x - 5) % 3])
    d.rectangle([5, 36, 90, 37], fill=wood_dk)                    # the eave's shade
    d.rectangle([5, 38, 5, 63], fill=wood_hi)
    # the sign: a cracker a yard across, glazed, with its strip of nori
    oh_oval(d, 47, 51, 14, 14, OH_LAMP_LO); oh_oval(d, 46, 50, 13, 13, OH_LAMP)
    d.rectangle([40, 39, 46, 39], fill=OH_LAMP_HI); d.rectangle([36, 41, 39, 41], fill=OH_LAMP_HI)
    d.rectangle([34, 44, 34, 46], fill=OH_LAMP_HI)
    for i in range(16):
        x, y = 38 + h3(i, 2, 5) % 19, 42 + h3(i, 7, 6) % 19
        d.point((x, y), fill=OH_LAMP_LO if i % 2 else OH_LAMP_HI)
    d.rectangle([33, 47, 61, 55], fill=OH_BRONZE_LO); d.rectangle([33, 47, 61, 47], fill=OH_BRONZE)
    kana(d, ['se', 'n'], 37, 48, OH_PLASTER_HI)
    # upright boards either side: se-n / be-i
    for x0, names in ((11, ['se', 'n']), (70, ['be', 'i'])):
        d.rectangle([x0, 40, x0 + 12, 62], fill=OH_PLASTER)
        oh_frame(d, x0, 40, x0 + 12, 62, wood_dk)
        d.rectangle([x0 + 1, 41, x0 + 1, 61], fill=OH_PLASTER_HI); d.rectangle([x0 + 11, 41, x0 + 11, 61], fill=OH_PLASTER_LO)
        kana(d, names, x0 + 3, 43, OH_RED_LO, 1, True)
    oh_roof(im, 64, 77, (4, 91), (1, 94), ROOF_LIT)               # the pent roof
    # ---- the open front (cells 0-1): the griddle, jars, the keeper ---------------------------
    d.rectangle([5, 78, 90, 122], fill=wood_dk)
    timber_posts(d, (5, 58, 87), 78, 122, OH_TIMBER)
    d.rectangle([9, 80, 57, 104], fill=OH_GLASS); d.rectangle([9, 80, 57, 81], fill=OH_EAVE)
    d.rectangle([30, 80, 36, 80], fill=OH_EAVE); d.rectangle([31, 81, 35, 83], fill=OH_LAMP)       # the shop's lamp
    d.rectangle([32, 82, 34, 82], fill=OH_LAMP_HI)
    d.rectangle([14, 85, 19, 90], fill=OH_PLASTER); d.rectangle([14, 84, 19, 85], fill=OH_EAVE)    # the keeper
    d.rectangle([14, 85, 14, 86], fill=OH_EAVE); d.rectangle([19, 86, 19, 90], fill=OH_PLASTER_LO)
    d.point((15, 87), fill=OH_EAVE); d.point((18, 87), fill=OH_EAVE)
    d.rectangle([12, 91, 21, 103], fill=OH_BLUE)
    d.rectangle([15, 91, 18, 97], fill=OH_PLASTER_HI); d.rectangle([21, 92, 21, 103], fill=NAVY)
    for i, x in enumerate((28, 38, 48)):                          # glass jars of crackers on the back shelf
        d.rectangle([x, 86, x + 7, 96], fill=OH_STONE); d.rectangle([x + 1, 87, x + 6, 95], fill=OH_EAVE)
        d.rectangle([x, 86, x, 96], fill=OH_STONE_HI)
        d.rectangle([x + 1, 85, x + 6, 86], fill=(OH_RED, OH_BRONZE, OH_BLUE)[i])
        cracker(d, x + 3, 90, 2, False); cracker(d, x + 4, 94, 2, i % 2 == 0)
    d.rectangle([26, 97, 57, 97], fill=wood)
    # the charcoal griddle on the counter
    d.rectangle([9, 104, 57, 108], fill=wood); d.rectangle([9, 104, 57, 104], fill=wood_hi)
    d.rectangle([22, 99, 54, 104], fill=OH_EAVE); d.rectangle([22, 99, 54, 99], fill=OH_STONE_LO)
    for x in range(23, 54, 2):
        d.point((x, 103), fill=OH_RED_HI if (x // 2) % 3 else OH_LAMP_HI)
    for x in (26, 34, 42, 50):
        cracker(d, x, 99, 3)
    oh_planks(d, 9, 109, 57, 122, OH_TIMBER)
    d.rectangle([9, 109, 57, 109], fill=wood_dk)                  # the counter's shade
    d.rectangle([14, 111, 34, 120], fill=OH_PLASTER)              # a paper price list
    d.rectangle([14, 111, 14, 120], fill=OH_PLASTER_HI); d.rectangle([34, 111, 34, 120], fill=OH_PLASTER_LO)
    for y in (113, 116, 118):
        d.rectangle([16, y, 31, y], fill=wood_lo)
    # the door (cell 2): a red noren over lamplit lattice doors
    d.rectangle([63, 80, 86, 122], fill=OH_GLASS)
    cedar_lattice(d, 64, 97, 74, 121, True, OH_TIMBER); cedar_lattice(d, 76, 97, 85, 121, True, OH_TIMBER)
    oh_noren(d, 63, 81, 86, 97, OH_RED, OH_RED_HI, OH_RED_LO, (71, 79))
    cracker(d, 75, 87, 3)
    d.rectangle([3, 122, 92, 123], fill=OH_STONE_LO); d.rectangle([3, 122, 92, 122], fill=OH_STONE)
    for n, (x, y) in enumerate(((30, 96), (30, 95), (31, 94), (31, 93), (44, 95), (44, 94), (45, 93), (45, 92))):   # the griddle's steam
        d.point((x, y), fill=OH_STONE_HI if n % 2 else OH_PLASTER_HI)
    outline(im, NAVY)
    oh_ground(im, 3, 125, 95, 127)
    return im


# ---- the Hakata-bei wall ---------------------------------------------------------------
# In the house look (tools/house_look.py, issue #278): every colour from the pack's ramps, as (base, hi, lo,
# line) - the clay in its gold, the broken roof tile set in the clay and the little roof over it in its steel,
# the stones in its cream and steel - lit from the upper left, edged in its ink.
BEI_CLAY = hl.material('gold', 2)                 # c6a663, its lit grit, the shade under a course, the cap's shadow
BEI_TILE = hl.material('steel', 2)                # a broken roof tile set edge-on: 575f79, lit on top
BEI_CAP = hl.material('steel', 3)                 # the little roof: 848295, its lit tiles, its channels
BEI_CAP_LIT, BEI_CAP_DEEP = hl.tone('steel', 5), hl.tone('steel', 0)
BEI_STONES = (hl.material('cream', 1), hl.material('steel', 4))
# the face's courses, row by row from the cap's shadow: 'T' a course of tile slivers (2 rows), 'S' of stones
# (4 rows), '-' the clay's shade under a course, '.' clay. 32 rows, the face of every piece that runs
# east-west, so a run's courses carry across every join
BEI_ROWS = '--TT-.SSSS-.TT-.TT-.SSSS-.TT-...'
# one 32px period of each course across the face: [(x, length), ...], in the order the courses come down
BEI_COURSES = (
    ((0, 9), (11, 7), (20, 10)),
    ((1, 5), (8, 6), (16, 4), (22, 7)),
    ((3, 8), (13, 9), (24, 7)),
    ((0, 6), (8, 10), (20, 5), (27, 4)),
    ((0, 4), (6, 7), (15, 5), (22, 4), (28, 3)),
    ((2, 10), (14, 7), (23, 8)),
)


def bei_face(d, x0, x1, y0, y1, seed=0):
    """Hakata-bei: fire-salvaged stones and broken roof tiles set in courses
    in ochre clay. The courses are counted from y0 and repeat every 32px in x,
    so every piece whose face starts on the same row joins; `seed` slides
    them along (for a face that meets no other)."""
    clay, grit, shade, _ = BEI_CLAY
    course = -1
    for r, y in enumerate(range(y0, y1 + 1)):
        kind = BEI_ROWS[r % len(BEI_ROWS)]
        if kind in 'TS' and (r == 0 or BEI_ROWS[(r - 1) % len(BEI_ROWS)] != kind):
            course += 1
            top = r
        segs = BEI_COURSES[course % len(BEI_COURSES)] if course >= 0 else ()
        for x in range(x0, x1 + 1):
            c = shade if kind == '-' else (grit if h3(x % 32, r, 12) < 9 else clay)
            for i, (sx, ln) in enumerate(segs if kind in 'TS' else ()):
                u = (x - sx - course * 5 - seed * 11) % 32
                if u >= ln:
                    continue
                if kind == 'T':                                   # a sliver of tile: lit on top, its broken end dark
                    base, hi, lo, _ = BEI_TILE
                    c = lo if u == ln - 1 else (hi if r == top else base)
                else:                                             # a lump of stone, its corners rounded off
                    base, hi, lo, _ = BEI_STONES[(i + course) % 2]
                    yy = r - top
                    if u in (0, ln - 1) and yy in (0, 3):
                        break
                    c = hi if (yy == 0 or u == 0) else (lo if (yy == 3 or u == ln - 1) else base)
                break
            d.point((x, y), fill=c)


def bei_cap_h(d, x0, x1, y):
    """The wall's little tiled roof, seen from the front and a little above,
    8px deep from y: the ridge, two rows of round tiles, staggered, each lit on
    its left and lapped over the row below, then the eave's round tile ends."""
    base, hi, lo, line = BEI_CAP
    for x in range(x0, x1 + 1):
        d.point((x, y), fill=hi); d.point((x, y + 1), fill=lo)    # the ridge
        for row, yy in ((0, y + 2), (1, y + 4)):                  # the rows of tiles
            k = (x + row * 2) % 4
            d.point((x, yy), fill=line if k == 3 else (hi if k == 0 else base))
            d.point((x, yy + 1), fill=line if k == 3 else lo)     # the lap: shade where a row overhangs the next
        k = x % 4
        d.point((x, y + 6), fill=(BEI_CAP_LIT, hi, base, line)[k])    # round eave-tile ends
        d.point((x, y + 7), fill=BEI_CAP_DEEP)                    # under the eave


def bei_footing(d, x0, x1, y):
    """A footing of field stones, 8px deep from y: lit along the top, the
    lowest rows in shade (one dithered row between), a joint every 11px."""
    base, hi, lo, line = BEI_STONES[1]
    for x in range(x0, x1 + 1):
        u = (x + 3) % 11
        for yy in range(8):
            c = hi if yy == 0 else (base if yy < 4 else lo)
            if yy == 4 and (x + y) % 2:
                c = lo
            if yy == 7:
                c = line
            elif yy and u == 0:
                c = line
            elif yy == 1 and u == 1:
                c = hi
            d.point((x, y + yy), fill=c)


def hakata_bei(kind):
    """One piece of the Hakata-bei wall. `h` (1x2) runs east-west, `stop-e` /
    `stop-w` end such a run at a gateway. The rest are 1x3 as Sendai's fence
    pieces are, because a wall running north-south is seen end-on: `v` is a
    length of its tiled cap from above, `top` its north end, `end` its south
    end with the wall's end face under it, `corner-e` / `corner-w` end an
    east-west run where the wall turns north. Every piece is drawn on the same
    rows (and the north-south ones repeat every 4px, 8px for the face down
    their west side), so a piece's courses carry on into its neighbour's."""
    clay, grit, shade, clay_dk = BEI_CLAY
    base, hi, lo, line = BEI_CAP
    tall = kind in ('v', 'top', 'end', 'corner-e', 'corner-w')
    im, d = canvas(1, 3 if tall else 2)
    oy = 32 if tall else 0

    def face(x0, x1):
        bei_face(d, x0, x1, oy + 24, oy + 55)
        d.line([(x0, oy + 24), (x1, oy + 24)], fill=clay_dk)      # the cap's shadow
        bei_footing(d, x0, x1, oy + 56)

    # a north-south run seen from the south and a little west: a sliver of its west face (clay,
    # tile slivers, stones), then the cap from above - its west slope, the ridge, its east slope
    STRIP = ((9, hi), (10, hi), (11, hi), (12, base), (13, BEI_CAP_LIT), (14, hi), (15, lo),
             (16, base), (17, base), (18, lo), (19, lo), (20, line), (21, BEI_CAP_DEEP))

    def sliver(y0, y1):
        """The west face, foreshortened to 3px: a course of tile, then one of stones, every 8px."""
        for y in range(y0, y1 + 1):
            v = y % 8
            stone = BEI_STONES[y // 8 % 2]
            for x in (6, 7, 8):
                c = grit if x == 6 else clay                      # the lit arris
                if v in (0, 1) and x != 6:
                    c = BEI_TILE[1] if v == 0 else BEI_TILE[0]    # a course of tile slivers
                elif v == 2:
                    c = shade
                elif v in (4, 5, 6) and x != 6:
                    c = stone[1] if v == 4 else (stone[2] if v == 6 or x == 8 else stone[0])
                elif v == 7 and x != 6:
                    c = shade
                d.point((x, y), fill=c)

    def cap_v(y0, y1, face_from=None):
        for y in range(y0, y1 + 1):
            for x, c in STRIP:
                if y % 4 == 3 and x in (10, 11, 12, 16, 17, 18):  # the tile laps: a row's shadow on the next
                    c = lo if x < 13 else line
                if y % 4 == 0 and x in (9, 19):                   # the round tile ends at the eaves
                    c = BEI_CAP_LIT if x == 9 else base
                d.point((x, y), fill=c)
        sliver(y0 if face_from is None else face_from, y1)

    def end_tile(y):
        """The ridge's end tile where a run stops: a round boss."""
        d.rectangle([12, y, 16, y + 2], fill=lo); d.line([(12, y), (16, y)], fill=hi)
        d.point((14, y + 1), fill=BEI_CAP_LIT)

    if kind == 'h':
        bei_cap_h(d, 0, 31, oy + 16); face(0, 31)
    elif kind in ('stop-e', 'stop-w'):                            # an east-west run's free end (a gateway)
        east = kind == 'stop-e'
        bei_cap_h(d, 0 if east else 5, 26 if east else 31, oy + 16)
        fx0, fx1 = (0, 23) if east else (8, 31)
        face(fx0, fx1)
        if east:                                                  # the end in shade, a clay arris
            d.line([(fx1, oy + 25), (fx1, oy + 55)], fill=clay_dk)
            d.line([(fx1 - 1, oy + 25), (fx1 - 1, oy + 55)], fill=shade)
        else:                                                     # the end in the light
            d.line([(fx0, oy + 25), (fx0, oy + 55)], fill=grit)
    elif kind == 'v':
        cap_v(17, 48)
    elif kind == 'top':                                           # the north end of a run: closed, an end tile
        cap_v(19, 48, face_from=21)
        d.rectangle([9, 19, 21, 20], fill=lo); d.line([(9, 19), (21, 19)], fill=hi)
        end_tile(19)
    elif kind == 'end':
        cap_v(17, 47)
        bei_cap_h(d, 6, 21, 48)
        bei_face(d, 9, 19, 56, 87, 2)
        sliver(56, 87)                                            # the west face comes down beside the end
        d.line([(6, 56), (19, 56)], fill=clay_dk)
        d.line([(9, 57), (9, 87)], fill=grit); d.line([(19, 56), (19, 87)], fill=clay_dk)
        bei_footing(d, 5, 20, 88)
    else:
        # a corner: the east-west run's cap and the north-south run's cap are ONE roof, the same
        # 13px wide and flush at the outside edge, mitred where they meet
        east = kind == 'corner-e'
        cap_v(17, 47)
        fx0, fx1 = (0, 19) if east else (9, 31)
        face(fx0, fx1)
        bei_cap_h(d, 0 if east else 9, 21 if east else 31, oy + 16)
        if not east:                                              # the west face turns the corner: its sliver runs down
            sliver(oy + 16, oy + 55)
            bei_footing(d, 5, 8, oy + 56)
        edge = fx1 if east else fx0                               # the wall's corner: a clay arris
        d.line([(edge, oy + 25), (edge, oy + 55)], fill=clay_dk if east else grit)
        for k in range(8):                                        # the mitre across the roof
            x = (21 - 13 + k * 13 // 8 + 1) if east else (21 - k * 13 // 8)
            d.point((x, oy + 16 + k), fill=BEI_CAP_DEEP)
            d.point((x + (1 if east else -1), oy + 16 + k), fill=hi)
    outline(im, hl.INK)
    if tall:                                                      # no ink across a run: pieces stack seamlessly
        px = im.load()
        for x in range(32):
            if kind != 'top':
                px[x, 16] = CLEAR
            if kind in ('v', 'top'):
                px[x, 49] = CLEAR
    return im

# ==============================================================================
# Momochi
# ==============================================================================
from generate_sendai_art import pane                                    # noqa: E402
B_SHADE = rgb('2a3151', 90)                                             # a shadow on the sand
B_WHITE, B_WHITE_LO, B_GREY, B_GREY_LO = rgb('fafcfd'), rgb('d1e2eb'), rgb('a4b0b5'), rgb('848295')
B_TEAL_HI, B_TEAL, B_TEAL_LO, B_TEAL_DK, B_TEAL_INK = (rgb(c) for c in ('6c8e7f', '508582', '4a6262', '395050', '2e4040'))
B_RED_HI, B_RED, B_RED_LO = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31')
B_GOLD_HI, B_GOLD, B_GOLD_LO = rgb('f3da98'), rgb('c6a663'), rgb('a7843b')
B_BLUE_HI, B_BLUE, B_BLUE_LO = rgb('7db9fa'), rgb('588cc6'), rgb('425faa')
B_AQUA = rgb('b1dfdc')
B_WOOD_HI, B_WOOD, B_WOOD_LO = rgb('bb8971'), rgb('86624f'), rgb('594b45')
B_STEEL, B_STEEL_HI = rgb('94a2a8'), rgb('d1e2eb')
B_LAMP, B_LAMP_HI = rgb('c6a663'), rgb('f3d890')
B_SKIN, B_SKIN_LO = rgb('d7b6ab'), rgb('c69f96')
B_RUST, B_HAIR, B_DOT, B_SLATE = rgb('904a37'), rgb('1b1e2a'), rgb('0a1627'), rgb('2a3151')
B_REDS, B_WHITES = (B_RED_HI, B_RED, B_RED_LO), (B_WHITE, B_WHITE_LO, B_GREY)
B_BLUES, B_GOLDS = (B_BLUE_HI, B_BLUE, B_BLUE_LO), (B_GOLD_HI, B_GOLD, B_GOLD_LO)


def _slant(d, x0, y0, x1, y1, w, c, lo):
    """A slanted member, a point at a time: `w` wide, its right-hand column `lo`."""
    steps = max(abs(x1 - x0), abs(y1 - y0))
    for n in range(steps + 1):
        x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
        d.rectangle([x, y, x + w - 1, y], fill=c)
        d.point((x + w - 1, y), fill=lo)


def _ground_shadow(px, x0, x1, y0, insets):
    """The piece's shadow on the sand, a row per inset, only where nothing is drawn."""
    for y, inset in enumerate(insets, y0):
        for x in range(x0 + inset, x1 - inset + 1):
            if not px[x, y][3]:
                px[x, y] = B_SHADE


def _canopy_rows(px, top, eave, x0, x1, spread, stripes, ramps):
    """A striped canvas seen from above, as the yatai's: sloping from the back
    (`top`) down to the eaves, its stripes drawing in toward the back, lit at
    the left, shaded at the right, then a scalloped valance one tone darker."""
    for y in range(top, eave + 1):
        e = spread * (y - top) // (eave - top)
        a, b = x0 + spread - e, x1 - spread + e
        for x in range(a, b + 1):
            k = min(stripes - 1, (x - a) * stripes // (b - a + 1))
            edge = (x - a) * stripes * 8 // (b - a + 1) - k * 8     # 0..7 across its stripe
            tones = ramps[k % 2]
            c = tones[1]
            if x - a < (b - a) // 5 or edge == 0:
                c = tones[0]
            if x - a > (b - a) * 4 // 5 or edge == 7:
                c = tones[2]
            px[x, y] = c
    for x in range(x0, x1 + 1):                                   # the valance at the eaves, in shade
        k = min(stripes - 1, (x - x0) * stripes // (x1 - x0 + 1))
        tones = ramps[k % 2]
        px[x, eave + 1] = tones[2]
        if (x - x0) % 6 in (1, 2, 3, 4):
            px[x, eave + 2] = tones[2]


def surfboard(d, x, y0, y1, ramp, stripe):
    """A board leaning on the wall, nose up: lit on the left, a stripe down it."""
    n = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        w = (2, 4, 6, 6, 6, 4)[(y - y0) * 6 // n]
        a = x - w // 2
        d.rectangle([a, y, a + w - 1, y], fill=ramp[1])
        d.point((a, y), fill=ramp[0]); d.point((a + w - 1, y), fill=ramp[2])
        if w > 2:
            d.rectangle([x - 1, y, x, y], fill=stripe)


def beach_house():
    """A seaside cafe: a teal sheet roof seen from above, a BEACH CAFE fascia,
    white boards and teal posts, a gold and white awning over a serving hatch,
    a glass door under a string of bulbs, a timber deck."""
    im, d = canvas(4, 3)                 # 128 x 96
    px = im.load()
    # ---- the roof, seen from above: ribbed teal sheet, a steel ridge cap ------
    d.rectangle([1, 1, 126, 26], fill=B_TEAL)
    for x in range(1, 127, 6):
        d.rectangle([x, 4, x, 26], fill=B_TEAL_LO)
        d.rectangle([x + 1, 4, x + 1, 23], fill=B_TEAL_HI)
    d.rectangle([1, 1, 126, 3], fill=B_STEEL); d.rectangle([1, 1, 126, 1], fill=B_STEEL_HI)
    d.rectangle([1, 24, 126, 25], fill=B_TEAL_DK); d.rectangle([1, 26, 126, 26], fill=B_TEAL_INK)
    for x0, y0 in ((14, 9), (15, 10), (37, 17), (58, 7), (59, 7), (83, 14), (84, 15), (104, 20), (111, 8)):
        d.point((x0, y0), fill=B_RUST)                            # rust flecks
    darker = {B_STEEL_HI: B_STEEL, B_TEAL_HI: B_TEAL, B_TEAL: B_TEAL_LO, B_TEAL_LO: B_TEAL_DK, B_RUST: B_TEAL_DK}
    for y in range(1, 27):
        for x in range(121, 127):                                 # the far end, turned from the light
            px[x, y] = darker.get(px[x, y], px[x, y])
    # ---- the fascia: a white board, the name and a sun ------------------------
    d.rectangle([1, 27, 126, 38], fill=B_WHITE); d.rectangle([1, 38, 126, 38], fill=B_WHITE_LO)
    d.rectangle([1, 27, 126, 27], fill=B_WHITE_LO)
    text(d, 'BEACH', 29, 30, B_TEAL); text(d, 'CAFE', 64, 30, B_RED_LO)
    d.rectangle([93, 30, 97, 36], fill=B_GOLD_HI); d.rectangle([92, 31, 98, 35], fill=B_GOLD_HI)
    d.rectangle([97, 33, 98, 35], fill=B_GOLD); d.rectangle([95, 35, 97, 36], fill=B_GOLD)
    # ---- the wall: white weatherboard, teal posts -----------------------------
    for y in range(39, 87):
        c = B_GREY if y < 41 else (B_WHITE_LO if (y - 39) % 4 == 3 else B_WHITE)
        d.rectangle([6, y, 120, y], fill=c)
    for x in (6, 62, 92, 118):
        d.rectangle([x, 39, x, 86], fill=B_TEAL_HI); d.rectangle([x + 1, 39, x + 1, 86], fill=B_TEAL)
        d.rectangle([x + 2, 39, x + 2, 86], fill=B_TEAL_DK)
    # ---- the serving hatch (cells 0-1): lamplight, the keeper, shaved ice -----
    d.rectangle([10, 50, 58, 70], fill=B_TEAL_DK)
    d.rectangle([11, 51, 57, 69], fill=B_WOOD_LO); d.rectangle([11, 52, 57, 54], fill=B_LAMP)
    d.rectangle([11, 55, 57, 55], fill=B_GOLD_LO)
    d.rectangle([17, 56, 21, 59], fill=B_SKIN); d.rectangle([21, 57, 21, 59], fill=B_SKIN_LO)   # the keeper
    d.rectangle([16, 54, 22, 56], fill=B_HAIR); d.rectangle([16, 57, 16, 58], fill=B_HAIR)
    d.rectangle([15, 60, 23, 69], fill=B_RED); d.rectangle([23, 60, 23, 69], fill=B_RED_LO)
    d.rectangle([17, 61, 21, 69], fill=B_WHITE); d.rectangle([21, 61, 21, 69], fill=B_WHITE_LO)   # the apron's bib
    d.rectangle([24, 64, 27, 65], fill=B_SKIN); d.rectangle([24, 65, 27, 65], fill=B_SKIN_LO)    # an arm out
    for x, top in ((32, B_RED), (40, B_BLUE), (48, B_GOLD_HI)):  # cups of shaved ice in three syrups
        d.rectangle([x + 1, 57, x + 5, 57], fill=B_WHITE)
        d.rectangle([x, 58, x + 6, 61], fill=top); d.point((x + 1, 58), fill=B_WHITE)
        d.rectangle([x, 62, x + 6, 62], fill=B_WHITE_LO)
        d.rectangle([x + 1, 63, x + 5, 69], fill=B_WHITE); d.rectangle([x + 5, 63, x + 5, 69], fill=B_WHITE_LO)
    d.rectangle([8, 70, 60, 72], fill=B_WOOD_HI); d.rectangle([8, 73, 60, 73], fill=B_WOOD)
    # under the counter: a chalk menu and a life ring
    d.rectangle([14, 75, 34, 85], fill=B_WOOD); d.rectangle([15, 76, 33, 84], fill=B_SLATE)
    for y, w in ((78, 14), (80, 10), (82, 12)):
        d.rectangle([17, y, 17 + w, y], fill=B_WHITE_LO)
    for y in range(75, 86):
        for x in range(42, 53):
            dx, dy = x - 47, y - 80
            if 6 <= dx * dx + dy * dy <= 30:
                lit = dx + dy < 0
                ring = B_RED if dx * dy >= 0 else B_WHITE
                if not lit:
                    ring = B_RED_LO if ring == B_RED else B_WHITE_LO
                if ring in (B_WHITE, B_WHITE_LO) and dx * dx + dy * dy >= 25:
                    ring = B_GREY                                 # the white quarters' rim
                px[x, y] = ring
    # ---- the awning over the hatch, seen from above ---------------------------
    _canopy_rows(px, 40, 47, 4, 60, 6, 7, (B_GOLDS, B_WHITES))
    for y in (50, 51):                                            # its shade on the wall and the hatch
        for x in range(5, 60):
            c = px[x, y]
            px[x, y] = {B_WHITE: B_GREY, B_WHITE_LO: B_GREY, B_LAMP: B_GOLD_LO, B_TEAL_HI: B_TEAL_LO,
                        B_TEAL: B_TEAL_LO}.get(c, c)
    # ---- the door (cell 2): dark glass in a teal frame, bulbs over it ---------
    d.rectangle([67, 44, 90, 86], fill=B_TEAL)
    d.rectangle([67, 44, 67, 86], fill=B_TEAL_HI); d.rectangle([90, 44, 90, 86], fill=B_TEAL_DK)
    pane(d, 69, 46, 78, 86); pane(d, 80, 46, 88, 86)
    d.rectangle([77, 64, 77, 68], fill=B_GOLD); d.rectangle([80, 64, 80, 68], fill=B_GOLD)
    for i, x in enumerate(range(65, 92)):
        y = 41 + (x - 64) * (93 - x) // 105
        d.point((x, y), fill=B_GREY_LO)
        if i % 3 == 1:
            d.rectangle([x, y + 1, x, y + 2], fill=B_LAMP if i % 6 == 1 else B_LAMP_HI)
    # ---- cell 3: a window, two surfboards leaning by it -----------------------
    d.rectangle([97, 44, 114, 60], fill=B_TEAL); d.rectangle([97, 44, 97, 60], fill=B_TEAL_HI)
    pane(d, 99, 46, 112, 58)
    d.rectangle([96, 59, 115, 60], fill=B_WHITE_LO); d.rectangle([96, 60, 115, 60], fill=B_GREY)
    surfboard(d, 100, 52, 86, B_REDS, B_WHITE)
    surfboard(d, 109, 48, 86, B_BLUES, B_GOLD_HI)
    # ---- the deck -------------------------------------------------------------
    d.rectangle([2, 87, 125, 92], fill=B_WOOD_HI)
    for x in range(2, 126):
        if x % 8 == 7:
            d.rectangle([x, 88, x, 91], fill=B_WOOD)
    d.rectangle([2, 87, 125, 87], fill=B_WOOD); d.rectangle([2, 92, 125, 92], fill=B_WOOD_LO)
    outline(im, NAVY)
    _ground_shadow(px, 2, 125, 93, (1, 3, 6))
    return im


GORE_TURN = (7, 6, 4, 5, 0, 1, 3, 2)     # umbrella()'s gore number -> its place going round the hub


def umbrella(variant):
    """A beach parasol seen from above, as the pack's own: `a` red and white
    over a lounger, `b` blue and yellow over a towel and a ball."""
    im, d = canvas(2, 2)                 # 64 x 64
    px = im.load()
    ramps = (B_REDS, B_WHITES) if variant == 'a' else (B_BLUES, B_GOLDS)
    # ---- what lies under it ---------------------------------------------------
    if variant == 'a':
        d.rectangle([37, 53, 37, 56], fill=B_GREY); d.rectangle([57, 53, 57, 56], fill=B_GREY)   # the lounger
        d.rectangle([36, 48, 58, 51], fill=B_WHITE); d.rectangle([36, 52, 58, 52], fill=B_WHITE_LO)
        d.rectangle([52, 42, 58, 47], fill=B_WHITE_LO); d.rectangle([52, 42, 58, 42], fill=B_WHITE)
        d.rectangle([38, 48, 49, 51], fill=B_AQUA)
        for x in (41, 45):
            d.rectangle([x, 48, x, 51], fill=B_TEAL)
        d.rectangle([38, 52, 49, 52], fill=B_TEAL)
    else:
        d.rectangle([36, 48, 58, 55], fill=B_RED_HI)              # a towel
        for x in range(39, 58, 5):
            d.rectangle([x, 48, x + 1, 55], fill=B_RED)
        d.rectangle([36, 55, 58, 55], fill=B_RED_LO)
        for y in range(40, 49):                                   # a beach ball
            for x in range(46, 55):
                dx, dy = x - 50, y - 44
                if dx * dx + dy * dy <= 18:
                    c = B_RED if dy < 0 and dx < 1 else (B_BLUE if dx > 1 else B_WHITE)
                    if dx + dy > 3:
                        c = {B_RED: B_RED_LO, B_BLUE: B_BLUE_LO, B_WHITE: B_WHITE_LO}[c]
                    px[x, y] = c
        px[48, 42] = B_WHITE
    # ---- the pole -------------------------------------------------------------
    d.rectangle([31, 30, 31, 57], fill=rgb('e4cecc')); d.rectangle([32, 30, 32, 57], fill=rgb('bb8971'))
    # ---- the canopy: an oval of eight gores about the hub ---------------------
    hx, hy = 31, 16

    def inside(x, y):
        return (x - 32) ** 2 * 225 + (y - 20) ** 2 * 529 <= 529 * 225

    def gore(x, y):
        u, v = (x - hx) * 15, (y - hy) * 23                       # the oval made round
        return (u >= 0) * 4 + (v >= 0) * 2 + (abs(u) >= abs(v))

    bottom = {x: max(y for y in range(64) if inside(x, y)) for x in range(9, 56) if inside(x, 20)}
    for y in range(4, 37):
        for x in range(8, 57):
            if not inside(x, y):
                continue
            g = gore(x, y)
            ramp = ramps[GORE_TURN[g] % 2]                        # neighbouring gores alternate
            dx, dy = x - hx, y - hy
            rim = y > 24 and bottom[x] - y < 2
            t = 0 if dx + dy < -8 else (2 if dx + dy > 14 or rim else 1)
            if (inside(x + 1, y) and gore(x + 1, y) != g) or (inside(x, y + 1) and gore(x, y + 1) != g):
                t = min(2, t + 1)                                 # the seam
            if rim and (x - 9) % 6 in (0, 5) and (bottom[x] == y or (x - 9) % 6 == 0 and bottom[x] - y == 1):
                continue                                          # between the scallops
            px[x, y] = ramp[t]
    d.rectangle([hx, hy, hx + 1, hy + 1], fill=B_WHITE)
    d.point((hx - 1, hy), fill=B_DOT); d.point((hx + 2, hy), fill=B_DOT)
    outline(im, NAVY)
    _ground_shadow(px, 5, 59, 56, (12, 6, 3, 1, 3, 6, 12))
    return im


def lifeguard_chair():
    """The lifeguard's high chair: white timber legs splayed, a ladder, a slatted
    seat with red arms under a striped canopy seen from above, a flag, a float."""
    im, d = canvas(2, 3)                 # 64 x 96
    px = im.load()
    # ---- the legs: the far pair and the braces in shade, then the near pair ---
    _slant(d, 26, 45, 22, 90, 2, B_GREY, B_GREY_LO)
    _slant(d, 36, 45, 42, 90, 2, B_GREY, B_GREY_LO)
    for y in (68, 84):
        xl, xr = 22 - 10 * (y - 44) // 46, 40 + 10 * (y - 44) // 46
        d.rectangle([xl + 2, y, xr, y + 1], fill=B_WHITE_LO); d.rectangle([xl + 2, y + 1, xr, y + 1], fill=B_GREY)
    _slant(d, 20, 70, 46, 83, 1, B_GREY, B_GREY)
    _slant(d, 45, 70, 19, 83, 1, B_GREY, B_GREY)
    _slant(d, 22, 44, 12, 90, 3, B_WHITE, B_WHITE_LO)
    _slant(d, 40, 44, 50, 90, 3, B_WHITE_LO, B_GREY)
    for y in range(50, 90, 7):                                    # the ladder's rungs, up the west side
        xl, xr = 22 - 10 * (y - 44) // 46, 26 - 4 * (y - 44) // 46
        d.rectangle([xl + 2, y, xr + 1, y], fill=B_WHITE); d.rectangle([xl + 2, y + 1, xr + 1, y + 1], fill=B_GREY_LO)
    # ---- the seat, its slatted back, red arms ---------------------------------
    d.rectangle([20, 24, 44, 39], fill=B_GREY)
    for x in range(20, 45, 5):
        d.rectangle([x, 24, x + 3, 39], fill=B_WHITE); d.rectangle([x + 3, 24, x + 3, 39], fill=B_WHITE_LO)
    d.rectangle([18, 40, 46, 44], fill=B_WHITE); d.rectangle([18, 43, 46, 44], fill=B_WHITE_LO)
    d.rectangle([20, 45, 44, 45], fill=B_GREY_LO)
    d.rectangle([17, 30, 19, 42], fill=B_RED); d.rectangle([17, 30, 17, 42], fill=B_RED_HI)
    d.rectangle([17, 39, 19, 42], fill=B_RED_LO)
    d.rectangle([45, 30, 47, 42], fill=B_RED_LO)
    # ---- the canopy seen from above, on two posts -----------------------------
    d.rectangle([22, 22, 22, 24], fill=B_GREY); d.rectangle([42, 22, 42, 24], fill=B_GREY_LO)
    d.rectangle([45, 0, 45, 7], fill=B_GREY)                      # the flag's mast
    _canopy_rows(px, 6, 19, 12, 52, 6, 4, (B_REDS, B_GOLDS))
    d.rectangle([46, 0, 57, 5], fill=B_RED); d.rectangle([46, 3, 57, 5], fill=B_GOLD_HI)
    d.rectangle([57, 0, 57, 5], fill=B_RED_LO)
    # ---- a rescue float on the east leg ---------------------------------------
    d.rectangle([49, 44, 52, 64], fill=B_RED); d.rectangle([48, 46, 53, 62], fill=B_RED)
    d.rectangle([48, 46, 48, 62], fill=B_RED_HI); d.rectangle([53, 46, 53, 62], fill=B_RED_LO)
    d.rectangle([48, 53, 53, 55], fill=B_WHITE); d.rectangle([53, 53, 53, 55], fill=B_WHITE_LO)
    outline(im, NAVY)
    _ground_shadow(px, 6, 58, 88, (14, 8, 4, 1, 1, 4, 8, 14))
    return im


def sand_tex(x, y):
    """Dry sand: wind ripples, a few shells and pebbles (period 32)."""
    r = (y + round(2.2 * math.sin(x * math.pi / 16) + 1.2 * math.sin(x * math.pi / 8 + 1))) % 8
    k = h3(x, y, 23)
    if (x, y) in ((7, 5), (8, 5), (22, 19), (23, 19), (23, 20)):
        return rgb('fbf4e4')                                      # shells
    if (x, y) in ((8, 6), (24, 20), (15, 27)):
        return rgb('c9a888')
    if r == 0:
        return SAND_HI if k > 40 else SAND
    if r == 1:
        return SAND_LO if k > 90 else SAND
    return rgb('e4cf9e') if k < 14 else (SAND_HI if k > 244 else SAND)


def sand_kerb(m, along):
    """A low promenade lip of pale concrete, sand blown over it."""
    if m == 0:
        return rgb('d9d4c8') if along % 16 != 15 else rgb('b4aea0')
    if m == 1:
        return rgb('bdb6a6') if h3(along, 1, 5) > 60 else SAND
    return SAND_LO if h3(along, 2, 6) > 120 else SAND


def _wave(t, amp=2.2):
    """The waterline's wobble along the shore: period 32 and zero at a cell's
    edges and its middle, so every piece meets every other."""
    return amp * math.sin(t * math.pi / 16) + amp * 0.45 * math.sin(t * math.pi / 8)


SHORE_SHAPES = ('e', 'w', 'n', 's', 'outer-ne', 'outer-nw', 'outer-se', 'outer-sw',
                'inner-ne', 'inner-nw', 'inner-se', 'inner-sw')
DEEPS = (SEA, rgb('4e75b6'), rgb('588cc6'), rgb('539ad7'), rgb('7db9fa'), rgb('8ec2fa'), rgb('bbe9ff'))


def surf(kind, shape):
    """The beach meeting the sea, one cell. Every pixel is coloured by its
    distance d from the waterline (d > 0 up the beach, d < 0 out to sea), so
    nothing is rotated and the sand's grain and the light stay the same in
    every piece: `wet` holds d 0..32 (the swash, the foam line, a narrow band
    of wet sand, dry sand), `shallows` d -32..0 (ankle-deep water deepening to
    the sea's own blue).
    shape: e / w / n / s is the side the LAND is on; outer-XX is a point of
    land toward XX (sea on the two opposite sides); inner-XX is a cove's
    corner, land on all sides but the diagonal opposite XX.
    The water and the foam are the pack's blues and whites; the sand is the
    sand set's (the pack has no beach colour)."""
    tail = shape.split('-')[-1]
    off = 32 if kind == 'shallows' else 0
    im = Image.new('RGBA', (32, 32), CLEAR)
    px = im.load()
    for y in range(32):
        for x in range(32):
            d1 = d2 = None
            if 'e' in tail or 'w' in tail:
                d1 = (x if 'e' in tail else 31 - x) - off - _wave(y)
            if 'n' in tail or 's' in tail:
                d2 = (y if 's' in tail else 31 - y) - off - _wave(x)
            if d2 is None:
                dist = d1
            elif d1 is None:
                dist = d2
            elif shape.startswith('outer'):                       # land is where BOTH are positive
                dist = min(d1, d2) if (d1 >= 0 or d2 >= 0) else -math.hypot(d1, d2)
                if 0 <= d1 < 9 and 0 <= d2 < 9:
                    dist = 9 - math.hypot(9 - d1, 9 - d2)         # the point of the beach, rounded off
            else:                                                 # a cove: sea is where BOTH are negative
                dist = max(d1, d2) if (d1 < 0 or d2 < 0) else math.hypot(d1, d2)
            k = h3(x, y, 31)
            if dist >= 0:
                if dist < 3.0:
                    c = rgb('bbe9ff') if (x + y) % 5 else rgb('d1e2eb')        # the swash, glassy over sand
                elif dist < 5.2:
                    c = rgb('fafcfd') if k > 50 else rgb('e1e9ec')        # the foam line
                elif dist < 6.2:
                    c = rgb('bcae94')                             # its wet shadow
                elif dist < 12.5:
                    c = rgb('d3c5a4') if k > 34 else rgb('c8b996')            # wet sand: darker and cooler
                    if k > 236:
                        c = rgb('e6dcc2')                         # a sheen
                elif dist < 14.5:
                    c = rgb('d3c5a4') if (x + y) % 2 else sand_tex(x, y)
                else:
                    c = sand_tex(x, y)
            else:
                t = max(0.0, 1 + dist / 32)                       # 0 deep .. 1 by the foam
                i = min(6, int(t * 7))
                c = DEEPS[i]
                if i < 6 and (x + y) % 2 and k < 40 + 60 * (t * 7 - i):
                    c = DEEPS[i + 1]
                w = int(-dist + 0.5) % 8
                if w == 0 and (x + y * 3) % 11 < 6 and t > 0.25:
                    c = rgb('e1e9ec') if t > 0.6 else SEA_HI      # the lines of small waves, along the shore
                elif t > 0.55 and w == 4 and (x * 3 + y) % 13 < 4:
                    c = rgb('c9b48a')                             # sand showing through
            px[x, y] = c
    return im


# ==============================================================================
# Dazaifu
# ==============================================================================
def plum_crest(d, cx, cy, c, r=2):
    """Five round petals: the shrine's plum."""
    for k in range(5):
        a = math.radians(-90 + k * 72)
        x, y = round(cx + (r + 1) * math.cos(a)), round(cy + (r + 1) * math.sin(a))
        d.ellipse([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=c)
    d.point((cx, cy), fill=rgb('ffd84a'))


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


def g_dither(d, x0, x1, y, c):
    """One row joining two tones: every other pixel in `c`."""
    for x in range(x0, x1 + 1):
        if (x + y) % 2:
            d.point((x, y), fill=c)


def umegae_stall():
    """An umegae-mochi stall on the approach: the iron griddle on the street."""
    im, d = canvas(3, 3)                 # 96 x 96
    W = G_WOOD
    # the roof seen from above: a ridge, kawara down to the eave
    d.rectangle([3, 3, 92, 5], fill=G_RIDGE); d.rectangle([3, 3, 92, 3], fill=G_RIDGE_HI)
    for x in range(9, 91, 12):
        d.rectangle([x, 3, x + 1, 5], fill=G_DARK)
    px = im.load()
    for y in range(6, 27):
        for x in range(3, 93):
            px[x, y] = roof_tile(x, y - 6)
    d.rectangle([3, 6, 3, 26], fill=NAVY); d.rectangle([92, 6, 92, 26], fill=NAVY)
    d.rectangle([3, 27, 92, 28], fill=G_DARK)                     # the eave's underside
    d.rectangle([5, 29, 90, 90], fill=W[5])
    # the fascia: a pale board, u-me mo-chi, two crests
    d.rectangle([7, 30, 88, 43], fill=W[0]); d.rectangle([7, 30, 88, 30], fill=G_PAPER_LO)
    d.rectangle([7, 42, 88, 43], fill=W[1]); g_dither(d, 7, 88, 41, W[1])
    kana(d, ['u', 'me'], 22, 33, G_RED_LO); kana(d, ['mo', 'chi'], 46, 33, W[6])
    g_crest(d, 14, 36, G_RED); g_crest(d, 80, 36, G_RED)
    for x0 in (5, 87):                                            # the posts
        d.rectangle([x0, 44, x0 + 3, 90], fill=W[4])
        d.rectangle([x0, 44, x0, 90], fill=W[2]); d.rectangle([x0 + 3, 44, x0 + 3, 90], fill=W[6])
    # the open front: lamplit back boards, a white noren of red crests
    d.rectangle([9, 44, 86, 71], fill=G_DARK)
    d.rectangle([9, 55, 86, 71], fill=W[6])
    for x in range(9, 87, 9):
        d.rectangle([x, 55, x, 71], fill=G_DARK)
    d.rectangle([9, 44, 86, 44], fill=W[6])
    for k in range(6):
        x0 = 9 + 13 * k
        d.rectangle([x0, 45, x0 + 11, 53], fill=G_PAPER)
        d.rectangle([x0, 45, x0 + 11, 45], fill=G_PAPER_LO); d.rectangle([x0 + 11, 45, x0 + 11, 53], fill=G_PAPER_LO)
        d.rectangle([x0, 53, x0 + 11, 53], fill=G_PAPER_LO)
        g_crest(d, x0 + 6, 49, G_RED_HI, G_RED_LO)
    d.rectangle([46, 55, 49, 58], fill=G_LAMP); d.point((47, 56), fill=G_LAMP_HI)   # the bulb
    # the keeper in a white kerchief
    d.rectangle([15, 55, 23, 57], fill=G_PAPER); d.rectangle([15, 58, 23, 58], fill=G_RED_HI)
    d.rectangle([16, 59, 22, 64], fill=G_SKIN); d.point((18, 61), fill=W[6]); d.point((21, 61), fill=W[6])
    d.rectangle([14, 65, 24, 71], fill=G_PAPER); d.rectangle([22, 65, 24, 71], fill=G_PAPER_LO)
    for k in range(3):                                            # bamboo steamers
        y = 56 + 5 * k
        d.rectangle([66, y, 82, y + 4], fill=W[1]); d.rectangle([66, y, 82, y], fill=W[0])
        d.rectangle([66, y + 4, 82, y + 4], fill=W[3]); d.rectangle([81, y, 82, y + 4], fill=W[3])
    # the counter in the bulb's light, the iron griddle of round cakes stamped with the plum
    d.rectangle([7, 72, 88, 76], fill=G_LAMP); d.rectangle([7, 72, 88, 72], fill=G_LAMP_HI)
    d.rectangle([7, 76, 88, 76], fill=W[3])
    d.rectangle([27, 64, 63, 73], fill=G_RIDGE); d.rectangle([27, 64, 63, 64], fill=G_RIDGE_HI)
    d.rectangle([27, 72, 63, 73], fill=G_DARK)
    for i, x in enumerate((32, 40, 48, 56)):
        top, low = (W[0], W[1]) if i == 2 else (G_PAPER, G_PAPER_LO)
        d.rectangle([x - 2, 65, x + 2, 69], fill=top); d.rectangle([x - 3, 66, x + 3, 68], fill=top)
        d.rectangle([x - 2, 69, x + 2, 69], fill=low); d.point((x - 3, 68), fill=low); d.point((x + 3, 68), fill=low)
        d.point((x, 66), fill=W[2]); d.point((x - 1, 67), fill=W[2]); d.point((x + 1, 67), fill=W[2])
    for i, x in enumerate(range(30, 61, 3)):                      # the coals under it
        d.point((x, 71), fill=G_LAMP if i % 2 else G_RED_HI)
    # the counter front: upright boards, a red banner, the menu, a tray of cakes for sale
    for x in range(7, 89):
        i = (x - 7) % 5
        d.rectangle([x, 77, x, 90], fill=W[5] if i == 0 else W[2] if i == 1 else W[4])
    d.rectangle([7, 86, 88, 90], fill=W[5]); g_dither(d, 7, 88, 85, W[5])
    d.rectangle([7, 77, 88, 77], fill=W[6])
    d.rectangle([12, 78, 24, 89], fill=G_RED)
    d.rectangle([12, 78, 24, 78], fill=G_RED_HI); d.rectangle([12, 78, 12, 89], fill=G_RED_HI)
    d.rectangle([12, 89, 24, 89], fill=G_RED_LO); d.rectangle([24, 79, 24, 89], fill=G_RED_LO)
    g_crest(d, 18, 83, G_PAPER)
    d.rectangle([34, 79, 60, 87], fill=G_PAPER_LO); d.rectangle([34, 79, 60, 79], fill=G_PAPER)
    d.rectangle([34, 87, 60, 87], fill=W[0]); d.rectangle([60, 79, 60, 87], fill=W[0])
    for y in (81, 84):
        d.rectangle([36, y, 56, y], fill=W[3])
    d.rectangle([68, 79, 84, 86], fill=W[1])
    for x in (70, 75, 80):
        d.rectangle([x, 81, x + 3, 84], fill=G_PAPER)
    d.rectangle([3, 91, 92, 94], fill=G_STONE_LO); d.rectangle([3, 91, 92, 91], fill=G_STONE)
    for x in range(18, 92, 16):
        d.rectangle([x, 92, x, 94], fill=G_RIDGE)
    for x, y in ((36, 61), (38, 58), (37, 55), (44, 60), (45, 57), (43, 53), (50, 62), (51, 59), (52, 56),
                 (58, 61), (57, 58), (72, 54), (73, 51), (74, 53)):
        d.point((x, y), fill=G_PAPER)                             # steam
    outline(im, NAVY)
    g_shadow(im, [(95, 5, 93)] + [(y, 94, 95) for y in range(30, 95)])
    return im


DZ_P = (rgb('8a6258'), rgb('684640'), rgb('b48a7a'), rgb('452c2c'))            # Dazaifu's lane: red-brown tile


def lattice_cafe():
    """The Starbucks on the approach (#529): three layers of woven cedar sticks
    stepping in like a tunnel to glass doors. Its own roof (standing-seam
    bronze, not kawara); its only sign a plain hanging board with its name."""
    im, d = canvas(4, 4)                 # 128 x 128
    px = im.load()
    W = G_WOOD
    # ---- a shallow standing-seam roof of weathered bronze, seen from above ----------------
    d.rectangle([1, 8, 126, 39], fill=NAVY)
    d.rectangle([2, 9, 125, 38], fill=G_SHEET)
    for x in range(4, 125, 7):
        d.rectangle([x, 12, x, 38], fill=G_SHEET_RIB)
        d.rectangle([x + 1, 12, x + 1, 35], fill=G_SHEET_HI)
    d.rectangle([2, 9, 125, 11], fill=G_SHEET_HI); d.rectangle([2, 9, 125, 9], fill=G_SHEET_CAP)
    d.rectangle([2, 36, 125, 38], fill=G_SHEET_RIB); g_dither(d, 2, 125, 35, G_SHEET_RIB)   # the eave turned down
    d.rectangle([6, 40, 121, 122], fill=W[6])

    # ---- the lattice: three layers, each an opening smaller than the last -------------------
    def layer(box, hole, pal, period, w, phase=0):
        """Diagonal sticks `w` px stout both ways over `box`, left open over `hole`."""
        hi, mid, lo, sh = pal
        x0, y0, x1, y1 = box
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if hole[0] <= x <= hole[2] and y >= hole[1]:
                    continue
                a, b = (x + y + phase) % period, (x - y + phase) % period
                over = ((x + y + phase) // period + (x - y + phase) // period) % 2
                if a < w and not (b < w and over):
                    c = hi if a == 0 else mid                     # these rise to the east and catch the light
                elif b < w:
                    c = mid if b == 0 else lo
                elif a == w or b == w:
                    c = sh                                        # each stick's shadow on what is behind
                else:
                    continue                                      # a gap: the layer behind shows
                px[x, y] = c

    def step(hole, pal):
        """An opening's rim: the cut stick ends, lit to the west and above;
        and the shadow the layer casts on the one behind, two steps down the wood."""
        hi, mid, lo, sh = pal
        x0, y0, x1, _ = hole
        for y in range(y0, 122):
            for x in range(x0, x1 + 1):
                if (y < y0 + 3 or x < x0 + 3) and px[x, y] in W:
                    px[x, y] = W[min(7, W.index(px[x, y]) + 2)]
        for y in range(y0 - 1, 122):
            d.point((x0 - 1, y), fill=hi if y % 3 else mid); d.point((x1 + 1, y), fill=lo if y % 3 else sh)
        for x in range(x0 - 1, x1 + 2):
            d.point((x, y0 - 1), fill=hi if x % 3 else mid)

    back, mid_, front = (W[3], W[4], W[5], W[7]), (W[2], W[3], W[5], W[7]), (W[0], W[1], W[3], W[5])
    doors, h2, h1 = (50, 72, 77, 122), (38, 60, 89, 122), (24, 48, 103, 122)
    layer(h2, doors, back, 5, 1, 2)                               # the innermost, round the doors
    step(h2, mid_)
    layer(h1, h2, mid_, 8, 2, 3)
    step(h1, front)
    layer((8, 41, 119, 122), h1, front, 12, 3)                    # the street face, the stoutest sticks
    d.rectangle([6, 40, 121, 41], fill=W[6])                      # the eave's shadow
    # ---- the glass doors at the end of the tunnel, two pendant lamps seen through them ---------
    d.rectangle([50, 72, 77, 122], fill=W[5])
    d.rectangle([50, 72, 77, 72], fill=W[3]); d.rectangle([50, 72, 50, 122], fill=W[3])
    pane(d, 52, 75, 62, 120); pane(d, 65, 75, 75, 120)
    d.rectangle([52, 100, 75, 100], fill=W[5])
    for x in (57, 70):                                            # pendant lamps
        d.rectangle([x, 77, x, 84], fill=rgb('2a3151'))
        d.rectangle([x - 2, 85, x + 2, 88], fill=G_LAMP); d.rectangle([x - 1, 86, x, 87], fill=G_LAMP_HI)
    for x in (61, 66):                                            # brass pulls
        d.rectangle([x, 93, x, 99], fill=G_LAMP); d.point((x, 93), fill=G_LAMP_HI)
    # ---- the only sign: a plain board hung from the eave ------------------------------------------
    d.rectangle([14, 40, 14, 42], fill=G_DARK); d.rectangle([64, 40, 64, 42], fill=G_DARK)
    d.rectangle([10, 43, 68, 56], fill=W[6])
    d.rectangle([11, 44, 67, 55], fill=G_PAPER_LO); d.rectangle([11, 44, 67, 44], fill=G_PAPER)
    d.rectangle([11, 54, 67, 55], fill=W[0]); g_dither(d, 11, 67, 53, W[0])
    text(d, 'STARBUCKS', 13, 46, W[6])
    d.rectangle([4, 123, 122, 126], fill=G_STONE_LO); d.rectangle([4, 123, 122, 123], fill=G_STONE)
    for x in range(19, 122, 16):
        d.rectangle([x, 124, x, 126], fill=G_IRON)
    d.rectangle([50, 123, 77, 126], fill=G_STONE); d.rectangle([50, 123, 77, 123], fill=G_STONE_HI)   # the doorstep
    outline(im, NAVY)
    g_shadow(im, [(127, 6, 124)] + [(y, 123, 124) for y in range(42, 127)])
    return im


def stone_lantern():
    """A tall kasuga lantern for the approach: mossed granite, a lit fire box."""
    im, d = canvas(1, 2)                 # 32 x 64
    g, hi, lo, dk = G_STONE, G_STONE_HI, G_STONE_LO, G_STONE_DK

    def block(x0, y0, x1, y1):
        """A dressed stone, lit from the upper left."""
        d.rectangle([x0, y0, x1, y1], fill=g)
        d.rectangle([x0, y0, x1, y0], fill=hi); d.rectangle([x0, y0, x0, y1], fill=hi)
        d.rectangle([x1 - 2, y0 + 1, x1, y1], fill=lo); d.rectangle([x1, y0, x1, y1], fill=dk)
        d.rectangle([x0, y1, x1, y1], fill=dk)

    d.rectangle([15, 3, 16, 3], fill=hi)                          # the jewel
    d.rectangle([14, 4, 17, 6], fill=g); d.rectangle([17, 4, 17, 6], fill=lo)
    d.rectangle([15, 7, 16, 7], fill=lo)
    d.rectangle([14, 8, 18, 10], fill=lo); d.rectangle([14, 8, 14, 10], fill=g); d.rectangle([18, 8, 18, 10], fill=dk)
    for y in range(11, 19):                                       # the hexagonal roof, its upturned corners
        half = 3 + (y - 11) * 9 // 7
        eave = y >= 17
        d.rectangle([16 - half, y, 16, y], fill=lo if eave else g)
        d.rectangle([17, y, 16 + half, y], fill=dk if eave else lo)
        d.rectangle([16 - half, y, 17 - half, y], fill=hi)
    d.point((3, 16), fill=hi); d.point((4, 17), fill=hi); d.point((29, 16), fill=lo); d.point((28, 17), fill=dk)
    for x, c in ((9, lo), (13, lo), (19, dk), (23, dk)):
        d.rectangle([x, 13 + abs(16 - x) // 3, x, 17], fill=c)
    block(10, 19, 22, 30)                                         # the fire box
    d.rectangle([13, 21, 19, 28], fill=G_LAMP); d.rectangle([14, 22, 15, 24], fill=G_LAMP_HI)
    d.rectangle([16, 21, 16, 28], fill=dk); d.rectangle([13, 25, 19, 25], fill=dk)
    d.rectangle([13, 21, 19, 21], fill=G_IRON)
    block(8, 31, 24, 33)
    d.rectangle([11, 34, 21, 36], fill=lo); d.rectangle([11, 34, 21, 34], fill=dk); d.rectangle([20, 34, 21, 36], fill=dk)
    block(13, 37, 19, 52)                                         # the shaft, a band
    d.rectangle([12, 43, 20, 45], fill=g); d.rectangle([12, 43, 20, 43], fill=hi); d.rectangle([12, 45, 20, 45], fill=dk)
    block(9, 53, 23, 56)
    block(6, 57, 26, 61)
    for x, y in ((7, 16), (9, 15), (11, 14), (21, 32), (22, 31), (8, 58), (10, 57), (12, 58), (20, 54), (14, 48), (13, 50), (5, 17)):
        d.point((x, y), fill=G_MOSS)                              # moss
    for x, y in ((10, 16), (9, 57), (13, 49)):
        d.point((x, y), fill=G_MOSS_LO)
    outline(im, NAVY)
    g_shadow(im, [(62, 27, 29), (63, 7, 28)])
    return im


def ox_statue():
    """The shrine's bronze ox, lying on a granite block, its head rubbed bright."""
    im, d = canvas(2, 2)                 # 64 x 64
    px = im.load()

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

    # the plinth, as the pack's statue slabs: its top seen from above, a lit lip, a shaded face
    d.rectangle([2, 42, 61, 46], fill=G_STONE); d.rectangle([2, 42, 61, 42], fill=G_STONE_HI)
    d.rectangle([2, 46, 61, 46], fill=G_PAPER)
    d.rectangle([4, 47, 59, 60], fill=G_STONE_LO); d.rectangle([4, 47, 59, 47], fill=G_STONE_DK)
    d.rectangle([4, 57, 59, 60], fill=G_STONE_DK); g_dither(d, 4, 59, 56, G_STONE_DK)
    d.rectangle([52, 47, 59, 60], fill=G_STONE_DK); d.rectangle([57, 47, 59, 60], fill=G_IRON)
    d.rectangle([22, 49, 42, 56], fill=G_IRON)
    d.rectangle([23, 50, 41, 55], fill=rgb('2c2d51')); d.rectangle([23, 50, 41, 50], fill=rgb('2a3151'))
    g_crest(d, 32, 53, G_LAMP)
    # the body: a long mound, the rump to the east
    B = G_BRONZE
    mound(38, 32, 22, 12, B)
    mound(51, 32, 9, 10, B, lit=(-0.7, -0.6))                     # the haunch
    d.rectangle([59, 30, 60, 37], fill=B[2]); d.rectangle([60, 38, 62, 41], fill=B[3])   # the tail
    d.rectangle([20, 38, 34, 43], fill=B[2]); d.rectangle([20, 38, 34, 38], fill=B[1])   # folded legs
    d.rectangle([44, 39, 56, 43], fill=B[2])
    d.rectangle([18, 40, 24, 43], fill=B[3]); d.rectangle([42, 41, 47, 43], fill=B[3])
    for x in range(17, 58, 2):
        if px[x, 43][3]:
            d.point((x, 43), fill=B[3])
    # behind the head: the far horn and an ear
    for x0, y0, x1, y1 in ((19, 12, 22, 15), (21, 9, 24, 12), (23, 6, 25, 9)):
        d.rectangle([x0, y0, x1, y1], fill=B[1]); d.rectangle([x0, y0, x0, y1], fill=B[0])
    d.rectangle([21, 17, 28, 20], fill=B[1]); d.rectangle([21, 17, 28, 17], fill=B[0]); d.rectangle([21, 20, 28, 20], fill=B[2])
    # the head, turned to the west and rubbed bright by hands
    R = G_RUB
    H = (R[0], R[1], R[1], R[2])
    mound(14, 24, 10, 10, H, dither=False)
    mound(8, 31, 6, 5, H, lit=(-0.4, -0.8), dither=False)         # the muzzle
    for x0, y0, x1, y1 in ((8, 12, 12, 15), (6, 9, 9, 12), (5, 6, 7, 9)):   # the near horn
        d.rectangle([x0, y0, x1, y1], fill=R[0]); d.rectangle([x1, y0, x1, y1], fill=R[1])
    d.rectangle([11, 22, 13, 24], fill=R[3]); d.point((11, 22), fill=G_PAPER)   # the eye
    d.point((4, 30), fill=R[3]); d.rectangle([3, 34, 9, 34], fill=R[3])
    d.rectangle([17, 30, 22, 33], fill=R[2])                      # under the jaw
    for k in range(8):                                            # a red-and-white rope round the neck
        x, y = 21 + k // 2, 28 + 2 * k
        c, lo = (G_PAPER, G_PAPER_LO) if k % 2 == 0 else (G_RED, G_RED_LO)
        d.rectangle([x, y, x + 1, y + 1], fill=c); d.point((x + 1, y + 1), fill=lo)
    outline(im, NAVY)
    g_shadow(im, [(61, 60, 62), (62, 6, 62), (63, 9, 60)] + [(y, 61, 62) for y in range(48, 61)])
    return im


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


# ==============================================================================
# The second pass: what the kit still lacked
# ==============================================================================
# Kushida's hall and the autumn plum are in the house look (#350): every colour a tone of
# house_look.RAMPS or of the pack's trees, a navy outline, light from the upper left.
COPPER = [tone('green', i) for i in range(5)]          # verdigris copper, 2e4040 .. 93c297
HINOKI, HINOKI_HI, HINOKI_LO, HINOKI_DK = tone('cream', 1), tone('cream', 2), tone('cream', 0), rgb('7c5d56')   # bare cypress
STRAW, STRAW_HI, STRAW_LO = tone('gold', 2), tone('gold', 3), tone('gold', 1)
H_LAMP, H_LAMP_HI, H_LAMP_LO, H_LAMP_DK = tone('gold', 2), tone('gold', 3), tone('gold', 1), tone('gold', 0)
H_PANE, H_PANE_LO, H_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')         # the pack's dark glass
H_RED, H_RED_HI, H_RED_LO = tone('red', 1), tone('red', 2), tone('red', 0)
H_STONE, H_STONE_HI, H_STONE_LO, H_STONE_DK = tone('steel', 4), tone('steel', 5), tone('steel', 3), tone('steel', 2)
H_WHITE, H_PAPER, H_DARK = tone('cream', 3), tone('cream', 2), tone('night', 3)
H_SHADE = rgb('2a3151', 90)
KANA['shi'] = ['.......', '#......', '.#....#', '#....#.', '.#..#..', '...#...', '.##....']


def kushida_hall():
    """Kushida shrine's own hall: bare cypress under a verdigris copper hip roof
    seen from above, tiled in courses, a cusped gable (karahafu) over the steps,
    the great straw rope, two big paper lanterns lit dim gold, latticed windows
    of dark glass. Not the stock vermilion shrine, not Tochoji's tile."""
    im, d = canvas(5, 4)                 # 160 x 128
    px = im.load()
    # ---- the roof from above: a ridge at the back, the front slope between two
    # hips, the hip ends either side (the west one lit, the east in shade) ------
    top, eave = 6, 49
    for y in range(top, eave + 1):
        hip = (y - top) * 37 / (eave - top)                       # the hips run out to the eave's corners
        side = min(37, (y - top) * 37 / 14)                       # the hip ends' outer edges, steeper
        hl, hr, ol, orr = round(41 - hip), round(118 + hip), round(41 - side), round(118 + side)
        course = (y - top) % 4
        for x in range(ol, orr + 1):
            if x < hl - 1 or x > hr + 1:                          # a hip end: tiles running down it
                west = x < hl
                c = (COPPER[4] if course == 1 else COPPER[3]) if west else (COPPER[2] if course == 1 else COPPER[1])
                if course == 0:
                    c = COPPER[2] if west else COPPER[0]
            elif x in (hl - 1, hl, hl + 1, hr - 1, hr, hr + 1):  # the hip ridges, capped
                c = COPPER[4] if x <= hl else (COPPER[0] if x == hr + 1 else COPPER[2])
            else:                                                 # the front slope: courses, staggered seams
                c = COPPER[3] if course in (1, 2) else COPPER[2]
                if course == 0:
                    c = COPPER[1] if (x + (y - top) // 4 * 3) % 6 else COPPER[0]
                elif course == 1 and x < hl + 10:
                    c = COPPER[4]                                 # the west of each course catches the light
                elif x > hr - 8 and course != 1:
                    c = COPPER[1]                                 # the east end turns away
            px[x, y] = c
    for y in (eave + 1, eave + 2):                                # the eave's lip, lit along its top
        d.line([(4, y), (155, y)], fill=COPPER[4] if y == eave + 1 else COPPER[1])
    d.line([(4, eave + 3), (155, eave + 3)], fill=COPPER[0])
    d.rectangle([40, top - 3, 119, top], fill=COPPER[1])          # the ridge, its top lit
    d.line([(40, top - 3), (119, top - 3)], fill=COPPER[4]); d.line([(40, top - 2), (119, top - 2)], fill=COPPER[3])
    for x0 in (34, 120):                                          # gilt ridge ends in place of the tile caps
        d.rectangle([x0, top - 5, x0 + 5, top + 1], fill=H_LAMP)
        d.line([(x0, top - 5), (x0, top + 1)], fill=H_LAMP_HI); d.line([(x0 + 5, top - 4), (x0 + 5, top + 1)], fill=H_LAMP_DK)
    # the eave's shadow on the rafter ends
    d.rectangle([8, 53, 151, 58], fill=HINOKI_DK)
    for x in range(10, 151, 5):
        d.rectangle([x, 55, x + 2, 57], fill=HINOKI); d.point((x, 55), fill=HINOKI_HI); d.point((x + 2, 57), fill=HINOKI_LO)
    d.rectangle([8, 59, 151, 61], fill=HINOKI); d.line([(8, 59), (151, 59)], fill=HINOKI_HI)
    # ---- the wall: cypress boards, latticed windows of dark glass, vermilion only on the rail ----
    for y in range(62, 109):
        for x in range(10, 150):
            k = (x - 10) % 7
            c = HINOKI_HI if k == 0 else (HINOKI_LO if k == 6 else HINOKI)
            if x >= 124:
                c = HINOKI_LO if k else HINOKI_DK                 # the east bay in the roof's shade
            px[x, y] = c
    for y in range(62, 65):                                       # the eave's shadow along the top of the wall
        for x in range(10, 150):
            if y < 64 or (x + y) % 2:
                px[x, y] = HINOKI_DK
    for x0, x1 in ((14, 46), (112, 144)):
        d.rectangle([x0, 66, x1, 94], fill=HINOKI_DK)
        for y in range(67, 94):
            for x in range(x0 + 1, x1):
                u = (x - x0) + (y - 66)                           # the glare slants up to the right
                c = H_PANE_LO if y < 69 else H_PANE
                if u % 24 in (9, 10, 11) or u % 24 == 14:
                    c = H_GLARE
                px[x, y] = c
        for x in range(x0 + 8, x1, 8):                            # the lattice: mullions and a transom
            d.line([(x, 67), (x, 93)], fill=HINOKI_LO)
        d.line([(x0 + 1, 80), (x1 - 1, 80)], fill=HINOKI_LO); d.line([(x0 + 1, 81), (x1 - 1, 81)], fill=HINOKI_DK)
        d.line([(x0, 95), (x1, 95)], fill=HINOKI_HI)              # the sill, lit
    timber_posts(d, (8, 48, 108, 148), 62, 110, (HINOKI, HINOKI_HI, HINOKI_LO, HINOKI_DK))
    d.rectangle([10, 98, 149, 100], fill=H_RED); d.line([(10, 98), (149, 98)], fill=H_RED_HI)    # the veranda rail
    d.line([(10, 101), (149, 101)], fill=H_RED_LO)
    for x in range(12, 149, 6):
        d.line([(x, 102), (x, 108)], fill=H_RED_LO)
    # the open centre: the dark hall, a mirror on its stand in lamplight, the bell rope, the offering box
    d.rectangle([52, 62, 107, 110], fill=H_DARK)
    for y in range(64, 110):
        for x in range(54, 106):
            q = math.hypot((x - 80) / 26, (y - 84) / 28)
            if q < 1:
                px[x, y] = (H_LAMP_HI, H_LAMP, H_LAMP_LO, H_LAMP_DK)[min(3, int(q * 4))]
    d.ellipse([74, 74, 86, 86], fill=H_WHITE); d.ellipse([74, 74, 86, 86], outline=H_LAMP_DK)
    d.arc([76, 76, 84, 84], 180, 300, fill=H_STONE_HI); d.rectangle([77, 87, 83, 90], fill=H_LAMP_DK)
    d.rectangle([70, 91, 90, 93], fill=H_RED_LO)
    for y in range(64, 96):                                       # the bell rope: red and white twist
        d.point((66, y), fill=H_RED if (y // 2) % 2 else H_WHITE); d.point((67, y), fill=H_WHITE if (y // 2) % 2 else H_RED)
    d.ellipse([63, 60, 70, 66], fill=H_LAMP); d.point((65, 62), fill=H_LAMP_HI)
    bar(d, 66, 99, 94, 109, HINOKI_LO, HINOKI, HINOKI_DK)         # the offering box, slatted
    for x in range(69, 93, 4):
        d.line([(x, 99), (x, 102)], fill=H_DARK)
    d.line([(66, 103), (94, 103)], fill=HINOKI_HI)
    # ---- the cusped gable over the steps: a copper bow with upturned ends, tiled ---------------
    def bow(x):
        t = (x - 80) / 34
        return 44 - 14 * math.cos(t * math.pi / 2) ** 0.8 + 5 * max(0.0, abs(t) - 0.6) ** 1.0 * -2.0
    for x in range(46, 115):
        y = round(bow(x))
        for k in range(6):
            c = COPPER[4] if k == 0 else (COPPER[3] if k < 3 else (COPPER[2] if k < 5 else COPPER[0]))
            if x > 96 and 0 < k < 3:
                c = COPPER[2]
            if (x - 46) % 4 == 0 and 0 < k < 5:
                c = COPPER[1]                                     # the joints of its tiles
            px[x, y + k] = c
        for yy in range(y + 6, 58):                               # the gable's face: white plaster, its foot shaded
            px[x, yy] = (H_WHITE if x < 96 else H_PAPER) if yy < 55 else H_PAPER
    for x in (46, 114):
        d.rectangle([x - 1, round(bow(x)) - 2, x + 1, round(bow(x)) + 1], fill=H_LAMP)
        d.point((x - 1, round(bow(x)) - 2), fill=H_LAMP_HI)
    # in the gable: a dark plaque, ku-shi-da in gold, a gilt boss over it
    d.rectangle([65, 40, 95, 52], fill=H_DARK); d.rectangle([65, 40, 95, 52], outline=H_LAMP)
    d.line([(66, 51), (94, 51)], fill=H_PANE_LO)
    kana(d, ['ku', 'shi', 'da'], 69, 43, H_LAMP_HI)
    d.ellipse([77, 33, 83, 38], fill=H_LAMP); d.point((79, 34), fill=H_LAMP_HI)
    d.rectangle([48, 56, 111, 58], fill=HINOKI_DK); d.line([(48, 56), (111, 56)], fill=HINOKI_HI)
    timber_posts(d, (50, 106), 58, 110, (HINOKI, HINOKI_HI, HINOKI_LO, HINOKI_DK))
    # the great straw rope between the porch posts, its paper streamers and tassels
    for x in range(53, 107):
        t = (x - 53) / 53
        y = 61 + round(5 * math.sin(t * math.pi))
        th = 2 + round(1.6 * math.sin(t * math.pi))
        for k in range(th + 1):
            px[x, y + k] = STRAW_HI if k == 0 else (STRAW_LO if k == th or (x + k) % 4 == 0 else STRAW)
    for x in (64, 80, 96):
        y = 61 + round(5 * math.sin((x - 53) / 53 * math.pi)) + 4
        d.line([(x - 4, y), (x - 4, y + 5)], fill=STRAW_LO); d.line([(x - 3, y), (x - 3, y + 4)], fill=STRAW)
        for k in range(4):                                        # a shide: a zigzag of white paper
            d.rectangle([x + (k % 2) * 2, y + k * 2, x + 2 + (k % 2) * 2, y + k * 2 + 1], fill=H_WHITE)
    # two big paper lanterns on the porch posts, lit: dim gold paper, the glow at their hearts
    for x in (39, 111):
        d.line([(x + 5, 60), (x + 5, 64)], fill=H_DARK)
        d.rectangle([x + 2, 64, x + 8, 65], fill=H_DARK)
        d.ellipse([x, 65, x + 10, 85], fill=H_LAMP)
        d.ellipse([x + 1, 67, x + 7, 83], fill=H_LAMP_HI)
        d.ellipse([x + 7, 68, x + 10, 82], fill=H_LAMP_LO)
        for y in range(69, 84, 3):
            d.line([(x + 1, y), (x + 9, y)], fill=H_LAMP_LO)
        plum_crest(d, x + 5, 75, H_RED, 2)
        d.rectangle([x + 2, 85, x + 8, 86], fill=H_DARK)
    # ---- the stone base and steps -----------------------------------------------------------
    d.rectangle([4, 110, 155, 122], fill=H_STONE); d.line([(4, 110), (155, 110)], fill=H_STONE_HI)
    d.rectangle([4, 119, 155, 122], fill=H_STONE_LO); d.line([(4, 122), (155, 122)], fill=H_STONE_DK)
    for x in range(4, 156, 19):
        d.line([(x, 111), (x, 118)], fill=H_STONE_LO)
    for k in range(4):
        y = 110 + k * 4
        d.rectangle([54 - k * 2, y, 105 + k * 2, y + 3], fill=H_STONE_HI if k % 2 == 0 else H_STONE)
        d.line([(54 - k * 2, y + 3), (105 + k * 2, y + 3)], fill=H_STONE_LO)
    outline(im, NAVY)
    for y, inset in zip(range(124, 128), (0, 1, 3, 6)):           # its shadow on the ground
        for x in range(3 + inset, 157 - inset):
            if px[x, y][3] == 0:
                px[x, y] = H_SHADE
    return im


# the autumn plum's leaves, shaded the way the pack's trees are: lit in autumn colours,
# turning through pale green and teal to blue and purple in the shade
PLUM_GOLD = [rgb(c) for c in ('f3d890', 'f3d890', 'c6a663', 'c6a663', 'a7843b', '93c297', '508582', '425faa', '3c396d')]
PLUM_RUSSET = [rgb(c) for c in ('f6a583', 'ce6a42', 'ce6a42', 'aa4d31', 'aa4d31', '6c8e7f', '508582', '314b8e', '3c396d')]


def plum_autumn():
    """The flying plum in mid November: a gnarled trunk, bare twigs and the
    last yellow and russet leaves in ragged clumps, inside its low shrine fence
    with a name board."""
    im, d = canvas(3, 3)                 # 96 x 96
    bark, bark_hi, bark_lo = rgb('7f513b'), rgb('a68777'), rgb('594b45')   # the pack's bark

    def limb(pts, w):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            steps = max(abs(xb - xa), abs(yb - ya))
            for n in range(steps + 1):
                x, y = xa + (xb - xa) * n // steps, ya + (yb - ya) * n // steps
                d.rectangle([x - w // 2, y, x - w // 2 + w - 1, y], fill=bark)
                d.point((x - w // 2, y), fill=bark_hi)
                if w > 2:
                    d.point((x - w // 2 + w - 1, y), fill=bark_lo)

    # the fence's back rail first, so the trunk stands inside it
    d.line([(16, 70), (80, 70)], fill=H_RED_LO)
    for x in (16, 32, 48, 64, 80):
        d.rectangle([x - 1, 64, x, 72], fill=H_RED_LO)
    # the trunk: thick, leaning west, forking low; lit on the west, dark on the east
    for y in range(50, 87):
        t = (y - 50) / 36
        x0, x1 = round(47 - 7 * math.sin(t * math.pi * 0.8)), round(53 + 4 * t * t)
        for x in range(x0, x1 + 1):
            px_c = bark_hi if x < x0 + 2 else (bark_lo if x > x1 - 3 else bark)
            d.point((x, y), fill=px_c)
    for x, y in ((47, 62), (50, 74), (45, 80), (51, 56)):
        d.point((x, y), fill=bark_lo); d.point((x + 1, y + 1), fill=bark_lo)
    d.rectangle([47, 66, 50, 69], fill=bark_lo); d.point((48, 67), fill=H_DARK)      # a knot hole
    limbs = (
        ([(45, 54), (36, 44), (24, 38), (12, 36)], 4), ([(36, 44), (30, 30), (22, 20)], 3),
        ([(48, 52), (46, 36), (40, 22), (42, 10)], 4), ([(46, 36), (54, 24), (56, 12)], 3),
        ([(52, 52), (62, 42), (74, 36), (86, 36)], 4), ([(62, 42), (68, 28), (78, 18)], 3),
        ([(24, 38), (14, 28)], 2), ([(30, 30), (36, 18)], 2), ([(22, 20), (12, 16)], 2), ([(22, 20), (24, 9)], 2),
        ([(40, 22), (32, 10)], 2), ([(54, 24), (64, 14)], 2), ([(56, 12), (52, 4)], 2), ([(42, 10), (46, 3)], 2),
        ([(74, 36), (82, 26)], 2), ([(68, 28), (62, 18)], 2), ([(78, 18), (88, 14)], 2), ([(78, 18), (76, 8)], 2),
        ([(12, 36), (6, 42)], 2), ([(86, 36), (91, 44)], 2), ([(12, 36), (5, 30)], 2), ([(86, 36), (92, 30)], 2),
    )
    for pts, w in limbs:
        limb(pts, w)
    # the last leaves: ragged clumps along the outer twigs, yellow and russet by turns, with
    # gaps between them where the bare twigs show
    foliage(im, [(13, 32, 8, 6), (37, 19, 7, 6), (62, 16, 8, 6), (86, 33, 7, 6), (71, 26, 6, 5)], PLUM_RUSSET, 11)
    foliage(im, [(22, 19, 9, 7), (48, 8, 9, 6), (80, 15, 9, 7), (8, 40, 5, 4), (91, 41, 5, 4)], PLUM_GOLD, 3)
    # a straw rope with paper streamers round the trunk
    d.rectangle([40, 60, 54, 62], fill=STRAW); d.line([(40, 60), (54, 60)], fill=STRAW_HI); d.line([(40, 62), (54, 62)], fill=STRAW_LO)
    for x in (43, 48, 52):
        d.rectangle([x, 63, x + 1, 66], fill=H_WHITE)
    # the fence's front and sides: low vermilion posts and two rails, on a stone kerb
    d.rectangle([10, 86, 86, 90], fill=H_STONE); d.line([(10, 86), (86, 86)], fill=H_STONE_HI)
    d.line([(10, 90), (86, 90)], fill=H_STONE_DK)
    for x in range(10, 87, 13):
        d.line([(x, 87), (x, 89)], fill=H_STONE_LO)
    for y in (76, 81):
        d.rectangle([12, y, 84, y + 1], fill=H_RED); d.line([(12, y), (84, y)], fill=H_RED_HI)
    for x in (12, 26, 40, 56, 70, 83):
        bar(d, x, 72, x + 2, 86, H_RED, H_RED_HI, H_RED_LO); d.rectangle([x - 1, 70, x + 3, 71], fill=H_DARK)
    d.line([(13, 73), (16, 70)], fill=H_RED_LO); d.line([(84, 73), (80, 70)], fill=H_RED_LO)
    # the name board
    bar(d, 62, 73, 80, 84, H_PAPER, H_WHITE, tone('cream', 1)); d.rectangle([62, 73, 80, 84], outline=bark_lo)
    kana(d, ['u', 'me'], 64, 75, H_DARK)
    outline(im, NAVY)
    return grounded(im, ellipses=[(8, 84, 88, 95)], a=50,
                    leaves=(6, 90, 88, 95, (PLUM_GOLD[1][:3], PLUM_RUSSET[1][:3], PLUM_RUSSET[2][:3]), 22, 5))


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


# ==============================================================================
# Ground families (opaque, 9 autotile roles)
# ==============================================================================
# The forecourt in the pack's pale stone (house_look's steel ramp and its warm sand fleck): granite
# slabs lit from the upper left, each shaded as a painted face, round charcoal insets.
GRANITE_HI, GRANITE, GRANITE_LO = rgb('dae2e4'), rgb('bcc7cc'), rgb('adb2c2')
GRANITE_JOINT, GRANITE_DK, GRANITE_FLECK = rgb('a4b0b5'), rgb('949bb2'), rgb('b3aaa0')
INSET_HI, INSET, INSET_LO = rgb('848295'), rgb('575f79'), rgb('47485d')


def _plaza_joint(u, v):
    """The pinwheel's joints, period 16: four slabs turned round a 4x4 inset at (0..3, 0..3)."""
    u, v = u % 16, v % 16
    return (u == 4 and v < 12 or v == 4 and u >= 4 or u == 15 and v >= 4 or v == 15 and u < 12
            or u == 11 and v >= 12 or v == 11 and u < 4)


def plaza_tex(x, y):
    """Pale granite squares turned round small charcoal insets (a pinwheel, period 16, so cells
    join; set off by half a period so the kerb never cuts an inset). Each slab is bevelled, lit on
    its top row and left column and shaded on its bottom row and right column, and speckled
    with a darker grain and a warm fleck so no face is flat."""
    x, y = x + 8, y + 8
    u, v = x % 16, y % 16
    if u < 4 and v < 4:                                           # the charcoal inset, bevelled
        if u == 3 or v == 3:
            return INSET_LO
        return INSET_HI if (u == 0 or v == 0) else INSET

    def gap(a, b):
        return _plaza_joint(a, b) or (a % 16 < 4 and b % 16 < 4)
    if _plaza_joint(x, y):
        return GRANITE_JOINT
    if gap(x + 1, y) or gap(x, y + 1):
        return GRANITE_LO
    if gap(x - 1, y) or gap(x, y - 1):
        return GRANITE_HI
    k = h3(x, y, 3)
    return GRANITE_FLECK if k < 8 else (GRANITE_LO if k < 40 else (GRANITE_HI if k > 246 else GRANITE))


def plaza_kerb(m, along):
    """A pale kerb: a lit lip, a face with a joint every 8, then one dithered row of its
    shadow onto the paving."""
    if m == 0:
        return GRANITE_HI
    if m == 1:
        return GRANITE_JOINT if along % 8 == 7 else GRANITE
    return INSET_HI if along % 2 else GRANITE_DK


def ground(fam):
    tex, kerb, kw = GROUNDS[fam]
    return lambda role: family(role, tex, kerb, kw)


GROUNDS = {'fukuoka-station-plaza-autotile': (plaza_tex, plaza_kerb, 3),
           'fukuoka-riverwalk-autotile': (herring_tex, herring_kerb, 4),
           'fukuoka-canal-paving-autotile': (fan_tex, fan_kerb, 4),
           'fukuoka-beach-autotile': (sand_tex, sand_kerb, 3)}


# ==============================================================================
def rows(w, r0, r1):
    return [[c, r] for r in range(r0, r1 + 1) for c in range(w)]


HS, NK, CC, OH, MO, DZ = 'Hakata Station', 'Nakasu', 'Canal City', 'Old Hakata', 'Momochi', 'Dazaifu'
WARM_C, GOLD_C, STAR_C, RED_C, PINK_C, CYAN_C, COAL_C = 0xf6dc8c, 0xffd24a, 0xfff0c0, 0xd16b56, 0xff5fa8, 0x5fe6f0, 0xf0903a

# key, builder, size in cells, district, what the map needs to know, description
#   door: the cell(s) an interior can open ([col,row] from the top-left cell)
#   solid: the cells it stands on; walk: cells you walk THROUGH or UNDER (gates, the arch)
#   lit: its lit parts, [col, row, colour (a number, 0xRRGGBB)(, radius in cells(, strength))]
#        from the top-left (fractions allowed): the glow spots src/utils/Glows.js would draw at night
#   layer: 'standing' = Y-sorted art on a Collidables-type layer, 'ground' = a floor or water
#          tile, 'flat' = lies on the ground and is walked ON (Non-Collidables + a negative depthBias)
PIECES = [
    ('fukuoka-hakata-station_0_0', hakata_station, (9, 6), HS, dict(
        door=[[3, 5], [4, 5], [5, 5]], solid=rows(9, 3, 5),
        lit=[[4.5, 2.15, STAR_C, 1.3, 0.8], [1.7, 1.5, 0xffe8b0, 1.2, 0.45], [7.3, 1.5, 0xffe8b0, 1.0, 0.45],
             [4.5, 5.2, GOLD_C, 1.7, 0.6], [0.85, 5.2, WARM_C, 1.0, 0.75], [2.3, 5.2, WARM_C, 1.0, 0.75],
             [6.7, 5.2, WARM_C, 1.0, 0.75], [8.15, 5.2, WARM_C, 1.0, 0.75],
             [0.8, 4.7, GOLD_C, 0.8, 0.5], [2.2, 4.7, GOLD_C, 0.8, 0.5], [3.6, 4.7, GOLD_C, 0.8, 0.5],
             [5.4, 4.7, GOLD_C, 0.8, 0.5], [6.8, 4.7, GOLD_C, 0.8, 0.5], [8.2, 4.7, GOLD_C, 0.8, 0.5],
             [0.6, 2.2, WARM_C, 0.7, 0.4], [2.4, 2.2, WARM_C, 0.7, 0.4], [6.7, 2.5, WARM_C, 0.8, 0.4],
             [3.4, 3.2, WARM_C, 0.7, 0.4], [5.3, 3.2, WARM_C, 0.7, 0.4], [7.1, 0.5, 0xd4503a, 0.7, 0.3]]),
     "Hakata Station's front: ONE long flat front of charcoal, no tower and no office windows. A plain attic "
     'band of charcoal ceramic tile carries the name in dim gold letters set on the tile itself (HAKATA to the '
     'west, ha-ka-ta in kana to the east); below it the skin is a continuous screen of dark vertical fins '
     'banded in dim gold at each floor, lamplight showing between the fins here and there, and the big '
     'gold-ringed clock is set straight onto it. Above the parapet the roof garden: big clipped trees, '
     'some turned for November, a white pergola, and the rooftop shrine - a copper-roofed cypress hall behind '
     'a vermilion torii on the east side. Below, a deep glass canopy on white columns projects about a cell, '
     'seen from above and in front, with the illumination curtain (swags of hanging lights) along its edge; '
     'in its shade, shop windows of dark glass under a lamp and three pairs of glass doors under a dim gold '
     'header - the three middle cells.'),
    ('fukuoka-dept-store_0_0', dept_store, (5, 6), HS, dict(
        door=[[2, 5]], solid=rows(5, 3, 5),
        lit=[[2.5, 2.2, WARM_C, 1.4, 0.5], [2.5, 4.1, GOLD_C, 2.2, 0.4], [1.0, 5.1, WARM_C, 1.1, 0.8],
             [4.0, 5.1, WARM_C, 1.1, 0.8], [2.5, 4.75, GOLD_C, 0.8, 0.7], [0.95, 1.65, 0xffd84a, 0.6, 0.5]]),
     "A department store for the station and downtown blocks (in place of a stock high-rise), in the house "
     'look: a flat roof seen from above inside a steel coping with two condensers and three flags, a '
     'windowless mass of charcoal tile with bronze strings, a dark glass atrium slot up its middle with the '
     'escalators\' lamps inside, two long Christmas banners (red: a gold star and SALE; green: a tree and '
     'XMAS), a cream marquee edged with bulbs lettered TENJIN (the downtown\'s name), and dark show windows of '
     'mannequins under spot lamps either side of bronze-framed glass doors (middle cell) with a small fir in a '
     'tub each side.'),
    ('fukuoka-office_0_0', office_block, (3, 6), HS, dict(
        door=[[2, 5]], solid=rows(3, 3, 5),
        lit=[[0.9, 5.3, WARM_C, 0.9, 0.6], [2.2, 4.85, GOLD_C, 0.6, 0.6], [0.7, 1.4, WARM_C, 0.6, 0.4],
             [1.5, 2.7, WARM_C, 0.6, 0.4], [2.3, 3.2, WARM_C, 0.6, 0.4], [1.5, 0.05, 0xd16b56, 0.3, 0.5]]),
     'A slim downtown office in the same charcoal tile (a second filler front), in the house look: a flat '
     'roof seen from above with a condenser, a tank and an aerial with a red lamp, three window slots the '
     'whole height of dark glass between bronze spandrels, three floors with a ceiling lamp on, and a bank on '
     'the ground floor behind coursed cream stone - a BANK plate, a window with a counter and a desk lamp, '
     'glass doors under a lamp-lit header (east cell), clipped box in stone tubs.'),
    ('fukuoka-xmas-hut-wine_0_0', lambda: hut('wine'), (3, 3), HS, dict(
        solid=rows(3, 1, 2), lit=[[1.5, 1.95, WARM_C, 1.2, 0.6], [1.5, 0.6, 0xff6a5a, 0.9, 0.25]]),
     'A Christmas-market hut selling mulled wine: a honey-timber cabin with its gable to the street under a '
     'red shingled roof seen from above, fairy lights under the slopes, a gold star, a WINE board, a fir garland with red bows over '
     'the serving window of dark glass under a lamp row (a keeper in a red hat, a brass urn, red and white mugs), a wreath on the apron. '
     'A stall: you buy at the counter, there is no door.'),
    ('fukuoka-xmas-hut-wurst_0_0', lambda: hut('wurst'), (3, 3), HS, dict(
        solid=rows(3, 1, 2), lit=[[1.5, 1.95, WARM_C, 1.2, 0.6], [1.85, 2.2, COAL_C, 0.7, 0.5]]),
     'The sausage hut: the same cabin under a fir-green roof, WURST on its board, a cook in whites, a '
     'charcoal grill of sausages and strings of them hung above.'),
    ('fukuoka-xmas-hut-gifts_0_0', lambda: hut('gifts'), (3, 3), HS, dict(
        solid=rows(3, 1, 2), lit=[[1.5, 1.95, WARM_C, 1.2, 0.6], [1.5, 0.6, 0x6fb4ff, 0.9, 0.25]]),
     'The ornament hut: a blue roof, XMAS on its board, glass baubles on strings, nutcrackers and stars on '
     'the counter.'),
    ('fukuoka-xmas-tree_0_0', xmas_tree, (3, 5), HS, dict(
        solid=rows(3, 4, 4),
        lit=[[1.5, 0.3, STAR_C, 1.1, 0.9], [1.5, 1.6, GOLD_C, 1.2, 0.7], [1.5, 2.7, GOLD_C, 1.5, 0.7],
             [1.5, 3.7, GOLD_C, 1.7, 0.7]]),
     "The market's tall Christmas tree, the forecourt's centrepiece: five tiers of fir with gold bead "
     'garlands, coloured baubles and dim gold fairy lights, a big gold star, a red planter and parcels at its '
     'foot. Three cells wide; its bottom row (the planter and the parcels either side) is solid, so you walk '
     'behind its boughs.'),
    ('fukuoka-illumination-arch_0_0', illumination_arch, (3, 3), HS, dict(
        solid=[[0, 2], [2, 2]], walk=[[1, 2]],
        lit=[[1.5, 0.25, STAR_C, 0.9, 0.8], [0.45, 1.3, GOLD_C, 0.9, 0.4], [2.55, 1.3, GOLD_C, 0.9, 0.4],
             [1.5, 0.75, GOLD_C, 1.2, 0.4], [0.3, 2.3, GOLD_C, 0.7, 0.4], [2.7, 2.3, GOLD_C, 0.7, 0.4]]),
     'An illumination arch: a round arch of fir garland wound with a string of dim gold lights and coloured bulbs, red '
     'bows, gold stars hanging inside it and one on top, red tubs at its feet. Walk under it through the '
     'middle cell; stand two or three in a row as the way into the market.'),
    ('fukuoka-ramen-shop_0_0', ramen_shop, (3, 4), HS, dict(
        door=[[2, 3]], solid=rows(3, 2, 3),
        lit=[[0.8, 3.2, WARM_C, 0.9], [2.4, 3.45, WARM_C, 0.7, 0.5], [1.7, 3.1, GOLD_C, 0.5, 0.6],
             [1.3, 1.6, RED_C, 1.2, 0.3]]),
     'A tonkotsu ramen shop: a flat steel roof seen from above with a vent box, a steel flue up the east '
     'side with stepped steam; cream tile upstairs with a big red board lettered ra-a-me-n in white kana, a '
     'black menu board of three bowls and a small dark window; a dark tile pent; below, a gold lamp rail '
     'over the dark glass counter window with bowls on its sill, a red lantern, a menu, and glass doors '
     'under a red noren (east cell).'),
    ('fukuoka-mentaiko-shop_0_0', mentaiko_shop, (3, 3), HS, dict(
        door=[[2, 2]], solid=rows(3, 1, 2),
        lit=[[1.0, 2.1, WARM_C, 1.1, 0.8], [2.4, 2.35, 0xd8f4ff, 0.6, 0.4], [1.5, 1.1, 0xffe8e0, 1.1, 0.3]]),
     'A mentaiko (spiced cod roe) shop: white plaster under a low roof of dark red tile seen from above, a '
     'white board in a red frame lettered me-n-ta-i-ko in red kana, a red and white awning, a dark glass '
     'window with four boxes of roe on its sill over red and white tiles, glass doors under a red tab '
     '(east cell).'),
    ('fukuoka-neon-bar_0_0', neon_bar, (6, 4), NK, dict(
        door=[[1, 3]], solid=rows(6, 2, 3),
        lit=[[0.7, 0.9, PINK_C, 0.8, 0.7], [0.7, 1.55, CYAN_C, 0.6, 0.6], [2.2, 0.65, COAL_C, 1.1, 0.7],
             [2.2, 1.6, RED_C, 0.9, 0.35], [3.7, 1.2, 0x7cf08a, 0.9, 0.7], [5.1, 0.65, COAL_C, 0.8, 0.6],
             [5.1, 1.45, CYAN_C, 1.1, 0.7], [1.5, 3.35, PINK_C, 0.8, 0.7], [4.45, 3.05, CYAN_C, 0.5, 0.6],
             [3.5, 3.3, 0xb98cff, 0.6, 0.5], [5.4, 3.3, 0x7cf08a, 0.4, 0.5],
             [0.97, 3.1, WARM_C, 0.4], [2.97, 3.1, WARM_C, 0.4], [3.97, 3.1, WARM_C, 0.4],
             [1.0, 2.47, PINK_C, 0.9, 0.3], [3.0, 2.47, 0x7cf08a, 0.9, 0.3], [5.2, 2.47, CYAN_C, 0.9, 0.3]]),
     "Nakasu's riverside block, to face the water: wider than tall. A flat roof carries four neon boards "
     'on steel housings, dark scanlined faces with pink, blue, green and orange tubes - a cocktail glass '
     'over BAR, SAKE with a flask over a painted ya-ki-to-ri board, a dartboard over DARTS, and a foaming '
     'mug over BEER. Upstairs is dark tile with each bar\'s small sign box; at street level six bars, one '
     'to a cell: a lattice window in black boards, a padded door in a pink neon frame (THE door, second '
     'cell), an izakaya\'s lattice doors under an indigo noren, a window of bottles, a stair under a blue '
     'arrow, a snack bar\'s green door with a round window; red paper lanterns between.'),
    ('fukuoka-motsunabe-shop_0_0', motsunabe_shop, (4, 4), NK, dict(
        door=[[2, 3]], solid=rows(4, 2, 3),
        lit=[[1.05, 3.25, WARM_C, 1.1, 0.75], [2.5, 3.45, WARM_C, 0.7, 0.75], [3.4, 3.3, RED_C, 0.8, 0.8],
             [1.5, 2.15, GOLD_C, 1.2, 0.3]]),
     "A motsunabe (offal hot-pot) house, Nakasu's second front: black boards under a low rust-red ribbed "
     'tin roof seen from above, a white board lettered mo-tsu-na-be, an iron pot of red broth on a shelf '
     'under steam, a row of small red and cream lanterns, a tin pent; below, a dark glass window, glass '
     'doors under a white noren lettered mo-tsu (third cell) and a great red lantern lettered na-be.'),
    ('fukuoka-pub_0_0', pub, (4, 4), NK, dict(
        door=[[2, 3]], solid=rows(4, 2, 3),
        lit=[[1.05, 3.2, WARM_C, 1.1, 0.8], [3.3, 3.2, WARM_C, 0.8, 0.8], [2.4, 2.95, WARM_C, 0.6, 0.75],
             [1.3, 1.7, WARM_C, 0.7, 0.65], [2.7, 1.7, WARM_C, 0.7, 0.65], [2.0, 0.6, WARM_C, 0.5, 0.6]]),
     'The fake British pub from the posts: a slate roof seen from above with a brick stack, a black-and-white '
     'half-timbered gable standing in front of it and a half-timbered upper storey over a bottle-green front, '
     'THE OLD OAK in gold on the fascia (an invented name), leaded windows of dark glass with flower boxes, a '
     'hanging sign with an oak, an oxblood door with brass under a fanlight (third cell), brass lamps and an '
     "ALE chalk board. Not Sendai's red-fascia pub."),
    ('fukuoka-river-rail_0_0', river_rail, (1, 1), NK, dict(solid=[[0, 0]]),
     'The riverside railing: steel balusters under a round top rail on a granite kerb, a post at each '
     "cell's west edge. Tiles east-west along the bank; solid."),
    ('fukuoka-river-rail-lanterns_0_0', lambda: river_rail(True), (1, 2), NK, dict(solid=[[0, 1]]),
     'The same railing with a lantern post: a steel standard with a cross arm and two paper lanterns lit dim '
     'gold through the middle (red, and cream paper with a red mark). Its key holds `-lanterns`, so DayNight '
     'gives it the lamp halo. Every third or fourth cell of a run.'),
    ('fukuoka-nakasu-gate_0_0', nakasu_gate, (4, 4), NK, dict(
        solid=[[0, 3], [3, 3]], walk=[[1, 3], [2, 3]],
        lit=[[2.0, 1.45, PINK_C, 1.7, 0.8], [2.0, 2.3, CYAN_C, 1.0, 0.5], [2.0, 0.55, GOLD_C, 0.8, 0.6],
             [0.35, 2.8, PINK_C, 0.6, 0.4], [3.65, 2.8, CYAN_C, 0.6, 0.4]]),
     "Nakasu's gate sign: two steel posts wound with pink and blue lights carrying a marquee arc of gold bulbs "
     'with a neon crescent moon and stars in its head, a dark board lettered na-ka-su in big pink tube kana '
     'between blue lines, and NAKASU in blue on a hanging under-board. Walk through the two middle cells.'),
    ('fukuoka-canal_0_0', canal, (1, 2), CC, dict(solid=rows(1, 0, 1), layer='ground'),
     "A strip of Canal City's canal, tiling east-west: a quay of cream setts, a red coping, the red brick "
     "wall down to the water and its shadow, teal water (not the river's blue), the near coping and quay. Opaque; "
     'both cells are water (solid). Lay it across the plaza in front of the mall.'),
    ('fukuoka-canal-jets_0_0', lambda: canal('jets'), (1, 2), CC, dict(solid=rows(1, 0, 1), layer='ground'),
     'The same strip with three fountain jets standing in the water: the fountain show. A few in a row.'),
    ('fukuoka-canal-end-e_0_0', lambda: canal('end-e'), (1, 2), CC, dict(solid=rows(1, 0, 1), layer='ground'),
     "The canal's east end: the quay turns round the basin in a curve."),
    ('fukuoka-canal-end-w_0_0', lambda: canal('end-w'), (1, 2), CC, dict(solid=rows(1, 0, 1), layer='ground'),
     "The canal's west end."),
    ('fukuoka-canal-bridge_0_0', lambda: canal('bridge'), (1, 2), CC, dict(walk=rows(1, 0, 1), layer='flat'),
     'A footbridge across the canal, in place of one canal cell: a timber deck sitting on the two '
     'quays between terracotta rails with cream posts; the copings run on unbroken either side, water shows '
     'past both rails and its shadow lies on the water to the east. Flat: walked ON, north-south (both '
     'cells walkable).'),
    ('fukuoka-tochoji-hall_0_0', tochoji_hall, (5, 4), OH, dict(
        door=[[2, 3]], solid=rows(5, 2, 3),
        lit=[[2.5, 2.7, GOLD_C, 1.5, 0.8], [1.3, 2.55, WARM_C, 0.6, 0.4], [3.65, 2.55, WARM_C, 0.6, 0.4],
             [1.2, 2.15, WARM_C, 0.4, 0.5], [3.8, 2.15, WARM_C, 0.4, 0.5], [2.5, 1.65, GOLD_C, 0.8, 0.3]]),
     "Tochoji's own hall, in place of the small pagoda: a low wooden hall under a broad roof of dark tile "
     'seen from above with a plaster gable and gilt boss in its face, dark unpainted timber and white plaster '
     'with bell-shaped windows in vermilion rims (dark glass in the outer pair, the hall\'s lamp in the inner), '
     'bronze lanterns under the eave, and over the open centre bay a dark plaque lettered dai-butsu (great '
     'buddha) in gold; through the doors the gilded seated buddha in dim gold lamplight on a lotus dais. Stone '
     'steps, an incense urn with smoke. The door is the middle cell.'),
    ('fukuoka-kushida-hall_0_0', kushida_hall, (5, 4), OH, dict(
        door=[[2, 3]], solid=rows(5, 2, 3),
        lit=[[2.5, 2.65, GOLD_C, 1.4, 0.7], [1.4, 2.35, 0xfff0d8, 0.7, 0.7], [3.6, 2.35, 0xfff0d8, 0.7, 0.7],
             [2.5, 1.45, GOLD_C, 0.7, 0.4]]),
     "Kushida shrine's own hall, in place of the stock vermilion shrine: bare cypress boards and latticed "
     'windows of dark glass with a slanted glare under a verdigris copper hip roof seen from above, tiled '
     'in courses, with gilt ridge ends; a cusped copper gable (karahafu) over the steps with a dark plaque '
     'lettered ku-shi-da in gold, the great straw rope with paper streamers between the porch posts, two '
     'big paper lanterns lit dim gold with red plum crests, and in the open centre a mirror on its stand '
     'in lamplight, a red-and-white bell rope and the slatted offering box. Vermilion only on the veranda '
     'rail. Stone base and steps; the door is the middle cell.'),
    ('fukuoka-hakata-ori-shop_0_0', ori_shop, (4, 4), OH, dict(
        door=[[2, 3]], solid=rows(4, 2, 3),
        lit=[[1.05, 3.0, WARM_C, 1.1, 0.8], [2.4, 3.4, WARM_C, 0.7, 0.75], [3.4, 3.2, WARM_C, 0.6, 0.5]]),
     'A Hakata-ori (silk textile) merchant\'s front, in place of the machiya: silver-grey smoked tile seen '
     'from above, white plaster upstairs with slit windows and a cedar board lettered ha-ka-ta o-ri, a tiled '
     'pent, and below unpainted cedar - a show window of dark glass with a lamp over obi bolts in the striped '
     'kenjo pattern, lamplit lattice doors under a long indigo noren with the kenjo band (third cell), a '
     'lattice bay with a paper lantern hung before it and spools of thread.'),
    ('fukuoka-senbei-shop_0_0', senbei_shop, (3, 4), OH, dict(
        door=[[2, 3]], solid=rows(3, 2, 3),
        lit=[[1.0, 2.9, WARM_C, 1.0], [1.2, 3.2, COAL_C, 0.7, 0.5], [2.35, 3.35, WARM_C, 0.6]]),
     'A rice-cracker shop: silver-grey tile seen from above, dark slatted timber upstairs carrying a great '
     'glazed cracker with a nori strip lettered se-n and paper boards reading se-n / be-i, a tiled pent, and '
     'an open front where the keeper toasts crackers on a charcoal griddle under a lamp, before jars of them; '
     'lamplit lattice doors under a red noren (east cell).'),
    ('fukuoka-hakata-bei_0_0', lambda: hakata_bei('h'), (1, 2), OH, dict(solid=[[0, 1]]),
     'The Hakata-bei wall, straight (runs east-west): fire-salvaged stones and broken roof tiles set in '
     'courses in ochre clay - dark tile slivers and pale lumps in stripes, the same courses on every piece so '
     'a run joins - under a little roof of grey tile in two staggered rows with round eave ends, on a footing of '
     "field stones; in the pack's gold, steel and cream, lit from the upper left. Tiles left-right. Unlike "
     "Kanazawa's plaster and straw-mat walls and Sendai's black board fence."),
    ('fukuoka-hakata-bei-stop-e_0_0', lambda: hakata_bei('stop-e'), (1, 2), OH, dict(solid=[[0, 1]]),
     'The free east end of an east-west run (one side of a gateway): the wall stops at a clay arris.'),
    ('fukuoka-hakata-bei-stop-w_0_0', lambda: hakata_bei('stop-w'), (1, 2), OH, dict(solid=[[0, 1]]),
     'The free west end of an east-west run (the other side of a gateway).'),
    ('fukuoka-hakata-bei-corner-e_0_0', lambda: hakata_bei('corner-e'), (1, 3), OH, dict(solid=[[0, 2]]),
     'The east end of an east-west run where the wall turns north: the face stops at a corner and the tiled '
     'cap turns up the map (stack fukuoka-hakata-bei-v in the cells above).'),
    ('fukuoka-hakata-bei-corner-w_0_0', lambda: hakata_bei('corner-w'), (1, 3), OH, dict(solid=[[0, 2]]),
     'The west end of an east-west run where the wall turns north.'),
    ('fukuoka-hakata-bei-v_0_0', lambda: hakata_bei('v'), (1, 3), OH, dict(solid=[[0, 2]]),
     'A length of wall running north-south, seen from the south and a little west: its tiled cap from above '
     'and, down its west side, a 3px sliver of the clay face with its courses of tile and stone; drawn a cell '
     'and a half up the map from the cell it stands on (the bottom one).'),
    ('fukuoka-hakata-bei-top_0_0', lambda: hakata_bei('top'), (1, 3), OH, dict(solid=[[0, 2]]),
     'The NORTH end of a north-south run (the topmost piece, in place of the last -v): the cap closed '
     'across with an ink line and a round end tile.'),
    ('fukuoka-hakata-bei-end_0_0', lambda: hakata_bei('end'), (1, 3), OH, dict(solid=[[0, 2]]),
     'The south end of a north-south run: the cap, and under it the wall\'s end face on its footing.'),
    ('fukuoka-beach-house_0_0', beach_house, (4, 3), MO, dict(
        door=[[2, 2]], solid=rows(4, 1, 2),
        lit=[[1.05, 1.8, WARM_C, 1.1, 0.7], [2.45, 1.32, GOLD_C, 0.8, 0.7], [2.45, 2.05, WARM_C, 0.7, 0.5],
             [3.3, 1.62, WARM_C, 0.6, 0.6]]),
     'A seaside cafe for Momochi beach: its ribbed teal sheet roof seen from above with a steel ridge cap '
     'and a few rust flecks, a white fascia lettered BEACH CAFE with a sun, white weatherboard with teal '
     'posts, a gold and white awning seen from above over a lamplit serving hatch (cups of shaved ice in '
     'three syrups, a keeper), a chalk menu and a life ring, a dark glass door under a string of bulbs '
     '(third cell), a dark glass window with two surfboards leaning by it, a timber deck.'),
    ('fukuoka-beach-umbrella-a_0_0', lambda: umbrella('a'), (2, 2), MO, dict(solid=rows(2, 1, 1)),
     'A red and white beach parasol seen from above, as the pack\'s own (eight gores round a white hub, a '
     'scalloped rim), over a white lounger with an aqua towel. Stands on sand.'),
    ('fukuoka-beach-umbrella-b_0_0', lambda: umbrella('b'), (2, 2), MO, dict(solid=rows(2, 1, 1)),
     'A blue and yellow parasol seen from above, as the red one, over a red striped towel and a beach ball.'),
    ('fukuoka-lifeguard-chair_0_0', lifeguard_chair, (2, 3), MO, dict(solid=rows(2, 2, 2)),
     "The lifeguard's high chair: a white splayed timber frame with a ladder, a slatted seat with red arms "
     'under a small red and gold striped canopy seen from above, a red-and-yellow flag, a red rescue float.'),
    # (the 24 shore pieces are appended below, from SHORE_SHAPES)
    ('fukuoka-umegae-stall_0_0', umegae_stall, (3, 3), DZ, dict(
        solid=rows(3, 1, 2), lit=[[1.5, 1.9, WARM_C, 1.2, 0.6], [1.4, 2.2, COAL_C, 0.6, 0.5]]),
     "An umegae-mochi stall for Dazaifu's approach lane: a kawara roof seen from above over a cedar board "
     'lettered u-me mo-chi between plum crests, a white noren of red crests, the keeper in a white kerchief, bamboo '
     'steamers, and on the counter the iron griddle of round rice cakes stamped with the plum, steam '
     'rising. A stall: no door.'),
    ('fukuoka-plum-autumn_0_0', plum_autumn, (3, 3), DZ, dict(solid=rows(3, 2, 2)),
     "Dazaifu's plum as it is in mid November (in place of plum-tree_0_0, which is in blossom): a gnarled "
     'trunk leaning west with a straw rope and paper streamers round it, bare spreading twigs carrying the '
     'last yellow and russet leaves, fallen leaves under it, inside a low vermilion shrine fence on a stone '
     'kerb with a white name board lettered u-me. The fence row is solid; you walk behind the crown.'),
    ('fukuoka-lattice-cafe_0_0', lattice_cafe, (4, 4), DZ, dict(
        door=[[1, 3], [2, 3]], solid=rows(4, 2, 3),
        lit=[[2.0, 3.0, WARM_C, 1.4, 0.8], [2.0, 2.2, WARM_C, 1.6, 0.25]]),
     'The Starbucks on the approach behind its famous woven facade (#529): under a shallow standing-seam roof '
     'of weathered bronze (not the lane\'s tile) its whole face is three layers of diagonal cedar sticks, '
     'each layer finer, darker and set further back than the last, stepping in like a tunnel to a pair of '
     'dark glass doors, two pendant lamps seen through them. Its only sign is a plain cedar board hung from '
     'the eave, lettered STARBUCKS in the sprite\'s own colours: no roundel, nothing traced. The glass doors span the two middle cells.'),
    ('fukuoka-stone-lantern_0_0', stone_lantern, (1, 2), DZ, dict(
        solid=[[0, 1]], lit=[[0.5, 0.78, WARM_C, 0.7, 0.6]]),
     'A tall kasuga-style stone lantern for the approach: mossed granite, a jewel, a six-sided roof with '
     'upturned corners, a lit fire box, a banded shaft. In pairs down the lane.'),
    ('fukuoka-ox-statue_0_0', ox_statue, (2, 2), DZ, dict(solid=rows(2, 1, 1)),
     "The shrine's bronze ox (goshingyu) lying on a granite block with a plum crest: dark bronze, its head, "
     'muzzle and horn rubbed bright by visitors, a red and white rope at its neck. Faces west.'),
    ('fukuoka-hedge_0_0', lambda: hedge('ew'), (1, 1), DZ, dict(solid=[[0, 0]]),
     'A clipped sasanqua hedge, running east-west: leafy clumps, pale green on top turning teal, blue and '
     'purple down its shaded south face, a few pink and white flowers (it blooms in November). One cell; tiles left-right. Hedge '
     "Dazaifu's court with it so the way in is through the torii."),
    ('fukuoka-hedge-v_0_0', lambda: hedge('ns'), (1, 1), DZ, dict(solid=[[0, 0]]), 'The hedge running north-south.'),
    ('fukuoka-hedge-corner-nw_0_0', lambda: hedge('es'), (1, 1), DZ, dict(solid=[[0, 0]]),
     "The hedge's north-west corner (it joins east and south)."),
    ('fukuoka-hedge-corner-ne_0_0', lambda: hedge('ws'), (1, 1), DZ, dict(solid=[[0, 0]]),
     "Its north-east corner (joins west and south)."),
    ('fukuoka-hedge-corner-sw_0_0', lambda: hedge('en'), (1, 1), DZ, dict(solid=[[0, 0]]),
     "Its south-west corner (joins east and north)."),
    ('fukuoka-hedge-corner-se_0_0', lambda: hedge('wn'), (1, 1), DZ, dict(solid=[[0, 0]]),
     "Its south-east corner (joins west and north)."),
    ('fukuoka-hedge-end-e_0_0', lambda: hedge('w'), (1, 1), DZ, dict(solid=[[0, 0]]),
     'The east end of an east-west hedge (a gap for a gate).'),
    ('fukuoka-hedge-end-w_0_0', lambda: hedge('e'), (1, 1), DZ, dict(solid=[[0, 0]]), 'The west end of an east-west hedge.'),
    ('fukuoka-hedge-end-n_0_0', lambda: hedge('s'), (1, 1), DZ, dict(solid=[[0, 0]]), 'The north end of a north-south hedge.'),
    ('fukuoka-hedge-end-s_0_0', lambda: hedge('n'), (1, 1), DZ, dict(solid=[[0, 0]]), 'The south end of a north-south hedge.'),
]
FAMILIES = [
    ('fukuoka-station-plaza-autotile', HS,
     "The station forecourt's paving: pale granite squares laid as a pinwheel round small charcoal insets "
     "(the station's own tile), each slab lit from the upper left, a pale kerb with a dithered shadow edge."),
    ('fukuoka-riverwalk-autotile', NK,
     "Nakasu's river promenade, in place of the grey brick: dusky mauve brick laid in herringbone, a pale "
     'granite kerb. Under the yatai and along the bank.'),
    ('fukuoka-canal-paving-autotile', CC,
     "Canal City's plaza: warm ochre setts laid in fans, a cream and terracotta border (the mall's own "
     'colours). In place of the brown brick that renders grey.'),
    ('fukuoka-beach-autotile', MO,
     "Momochi's beach: pale sand in wind ripples with the odd shell, a low concrete promenade lip with "
     'sand blown over it where the beach ends (so include the wet-sand cells in the region you autotile, '
     'then lay the wet-sand tiles over them). In place of sand-autotile, which is dirt recoloured with a '
     'grass fringe.'),
]
def _shore_desc(kind, shape):
    side = {'e': 'east', 'w': 'west', 'n': 'north', 's': 'south'}
    diag = {'ne': 'north-east', 'nw': 'north-west', 'se': 'south-east', 'sw': 'south-west'}
    opp = {'ne': 'sw', 'nw': 'se', 'se': 'nw', 'sw': 'ne'}
    what = ('The wet edge of the beach: the glassy swash, the foam line, a narrow band of darker, cooler wet '
            'sand, then dry sand. Opaque, walkable.' if kind == 'wet' else
            "Ankle-deep water over sand: the pack's pale blue by the foam, deepening to pond-autotile's own blue, lines of "
            'small waves along the shore. Opaque, WALKABLE (you can paddle); its seaward side meets '
            'pond-autotile_center.')
    tail = shape.split('-')[-1]
    if shape in side:
        where = f'LAND TO THE {side[shape].upper()} (a straight waterline).'
    elif shape.startswith('outer'):
        where = (f'A point of the beach: land only toward the {diag[tail]}, sea on the two opposite sides'
                 + (' (the wet band turns the corner).' if kind == 'wet' else
                    ' (this is the diagonal cell off the point: the waves bend round it).'))
    else:
        where = (f"A cove's corner: land on every side but the {diag[opp[tail]]}"
                 + (' (the diagonal cell, sea only at its corner).' if kind == 'wet' else
                    ' (the water runs into the corner of the beach).'))
    return f'{where} {what}'


for _kind, _name in (('wet', 'fukuoka-wet-sand'), ('shallows', 'fukuoka-shallows')):
    for _shape in SHORE_SHAPES:
        PIECES.append((f'{_name}-{_shape}_0_0', (lambda k=_kind, sh=_shape: surf(k, sh)), (1, 1), MO,
                       dict(walk=[[0, 0]], layer='ground'), _shore_desc(_kind, _shape)))
SPRITES = {key: fn for key, fn, *_ in PIECES}
META = {key: m for key, _fn, _size, _district, m, _desc in PIECES}
for _fam, *_ in FAMILIES:
    for _r in ROLES:
        SPRITES[f'{_fam}_{_r}'] = (lambda r=_r, fam=_fam: ground(fam)(r))


def build():
    built = {}
    for key, fn in SPRITES.items():
        im = fn()
        built[key] = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    return built


def halo(key):
    """DayNight's own rule for a lamp halo."""
    return 'lamp-post' in key or '-lanterns' in key


def glow_spots(m):
    """A piece's lit parts as the spots src/utils/Glows.js reads; `color` is a
    number, as it is in config.json (0xRRGGBB)."""
    out = []
    for x, y, c, *rest in m.get('lit', []):
        out.append({'x': x, 'y': y, 'r': rest[0] if rest else 0.9, 'color': int(c),
                    'a': rest[1] if len(rest) > 1 else 0.5})
    return out


NOTES = [
    "Files are in gamev2/assets/sprites/<key>.png. A cell is 64x64px in the file (art is drawn at 32px per cell "
    "and pixel-doubled, as generate_sapporo_art.py does); 'size' is in cells.",
    'Nothing is registered: config.json, tilePalette, spriteMetadata, tileNames, prefabs, generators, '
    'check_generators.py and docs are untouched, and the tool does not write config.json. To register a '
    'multi-cell sprite follow generate_sapporo_art.register: spriteMetadata {frameCount:1, anchorX: 32/widthPx, '
    "anchorY: 32/heightPx} (centre of the top-left cell; that is 'anchor'); 1x1 tiles use 0.5/0.5. The map "
    'change should also add the tool to check_generators.py.',
    "'doors' (every door cell; 'door' is the first), 'solid' and 'walk_through' are [col,row] from the sprite's "
    "top-left cell. 'solid' is the suggested footprint (rows above it are roof or sky the player walks behind). "
    "'walk_through' lists cells of the sprite's own rows that stay walkable: under the Nakasu gate and the "
    "illumination arch, and the cells of a 'flat' or walkable 'ground' piece (the canal bridge, wet sand, shallows).",
    "Night: 'night_halo' is true for the one key that matches DayNight's /lamp-post|-lanterns/ rule "
    "(fukuoka-river-rail-lanterns). 'glow' is each other sprite's lit parts as glow spots in the shape "
    "src/utils/Glows.js reads ({x, y, r, color, a}: centre in cells from the sprite's top-left, radius in cells; "
    "'color' is a NUMBER, 0xRRGGBB): copy the list into the sprite's spriteMetadata `glow` when it is registered. "
    'All of it was checked only in the Pillow night previews (previews.night), NOT in the running game; the '
    'shop-window spots came out faint there and may want a higher `a`.',
    'Season: mid November (the posts are 8-12 Nov 2025): no snow anywhere; the Christmas market and '
    'illuminations are going up at the station; the roof garden has a few turned trees; the hedge is sasanqua, '
    'which flowers in November. plum-tree_0_0 (in blossom) and the sakura are wrong for the month and are NOT '
    'redrawn here: a bare or autumn plum is still wanted.',
    'Names on signs (docs/generators-and-checks.md, #529): the lattice cafe copies the Starbucks on '
    'Dazaifu\'s approach and its board reads STARBUCKS. The rest are generic words or made-up names that copy '
    'no one place: HAKATA, NAKASU / na-ka-su (place names), ra-a-me-n, to-n-ko-tsu, '
    'me-n-ta-i-ko, ha-ka-ta o-ri, se-n-be-i, u-me mo-chi in kana, dai-butsu (great buddha) in two hand-set kanji, '
    'WINE, WURST, XMAS, BAR, CLUB, PUB, DARTS, SAKE, ALE, CAFE, BEACH CAFE, and THE OLD OAK (an invented pub '
    'name). No key carries a brand (the Starbucks is fukuoka-lattice-cafe).',
    'New keys only, all prefixed fukuoka-; generate_fukuoka_art.py and its sprites are untouched. NOT redrawn '
    'because they are already their own: the tower, the three yatai and yatai-lanterns, the Yamakasa float, the '
    'fountain, the Dazaifu hall and bridge, and canal-city_0_0 - it is a curved terracotta mall with a wide '
    'arched entrance already; for the atrium interior its door cells are [3,5] and [4,5] (the arch, read off '
    "the 8x6 sprite in a preview, not measured to the pixel). Kushida's hall is still the stock shrine-red: "
    'not in this brief, still wanted.',
    'Replaces: the townhouse station (fukuoka-hakata-station), the machiya (the ori and senbei fronts), the '
    'small pagoda (fukuoka-tochoji-hall), grey brick under the yatai (fukuoka-riverwalk-autotile), brown brick '
    'at Canal City (fukuoka-canal-paving-autotile), light concrete at the station (fukuoka-station-plaza-'
    'autotile), sand-autotile and the three beach-shore tiles (fukuoka-beach-autotile + wet-sand + shallows).',
    'Hakata-bei wall: an east-west run is fukuoka-hakata-bei tiles (1x2, foot cell solid), ended at a gateway '
    'by -stop-e / -stop-w. The pieces of a north-south run are 1x3 with the BOTTOM cell solid, because a wall '
    'seen end-on shows only its tiled cap, drawn a cell and a half up the map from where it stands: where an '
    "east-west run turns north use -corner-e / -corner-w on the run's own row and stack -v in the rows above; "
    'a run going south from an east-west wall is -v from the next row down, ended with -end. The topmost -v of '
    'a run has no ink line across its top (the pieces are cut to stack without a seam).',
    'Beach: the wet-sand and shallows pieces come in twelve shapes each: e, w, n, s (the side the land is on), '
    'outer-ne/-nw/-se/-sw (a point of the beach, for a spit) and inner-ne/-nw/-se/-sw (a cove\'s corner), so '
    'the waterline can turn either way. Seaward order is '
    'fukuoka-beach-autotile, fukuoka-wet-sand-*, fukuoka-shallows-*, then pond-autotile_center. Autotile the '
    'beach over the wet-sand cells too, then overwrite them, or the beach draws its promenade lip at the waterline.',
    'Canal: every canal piece is 1x2 and opaque, laid in one east-west row: -end-w, runs of fukuoka-canal and '
    '-jets, -end-e; fukuoka-canal-bridge replaces one canal cell and is walked north-south. The water is teal '
    'on purpose and does not join pond-autotile.',
    'Hedge: ten 1x1 pieces that join on cell edges (straight, -v, four corners named for the corner of the '
    'enclosure they make, four ends). A gap in a run is -end-e ... -end-w.',
    'Stalls (the three market huts, the umegae-mochi stall) have no door cell: they are counters.',
]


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
        assert all(0 <= c < w and 0 <= r < h for c, r in solid + m.get('walk', [])), key
        sprites.append({
            'key': key, 'file': f'gamev2/{SPR}/{key}.png', 'size': [w, h], 'px': list(im.size),
            'anchor': [round(32 / im.width, 6), round(32 / im.height, 6)],
            'door': doors[0] if doors else None, 'doors': doors,
            'solid': solid, 'walk_through': m.get('walk', []),
            'night_halo': halo(key),
            'glow': glow_spots(m),
            'layer': m.get('layer', 'standing'),
            'district': district, 'description': desc,
        })
    doc = {
        'tool': 'gamev2/tools/generate_fukuoka_town_art.py',
        'run': 'cd gamev2 && python3 tools/generate_fukuoka_town_art.py [--sheet out.png] [--scenes dir] [--manifest out.json]'
               '   (a python3 with Pillow; imports generate_hokkaido, generate_sendai_art, generate_sapporo_art, '
               'generate_kanazawa_art, generate_sendai_town_art from tools/)',
        'notes': NOTES,
        'sprites': sprites,
        'tile_families': [
            {'family': fam, 'roles': list(ROLES), 'files': f'gamev2/{SPR}/{fam}_<role>.png', 'size': [1, 1],
             'px': [64, 64], 'layer': 'ground', 'district': district, 'description': desc}
            for fam, district, desc in FAMILIES],
        'previews': {
            'sheet': '.agent-queue/shots/fukuoka_art_sheet.png',
            'scenes': [f'.agent-queue/shots/fukuoka_art_{n}.png' for n in SCENES],
            'night': [f'.agent-queue/shots/fukuoka_art_{n}_night.png' for n in SCENES],
        },
    }
    with open(out, 'w') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print('manifest ->', out, f'({len(sprites)} sprites, {len(FAMILIES)} families)')


def shore_pieces(land, sea):
    """Which shore piece goes on which cell: {(x, y): key}. `land` is the set
    of beach cells, `sea` the set of water cells. A beach cell that touches
    water (by a side or a corner) becomes wet sand; a water cell that touches
    wet sand becomes shallows. One sea side -> the edge named for the side the
    land is on; two -> outer-XX; only a corner -> inner-XX (and the reverse
    for the water cells)."""
    out = {}
    wet = {c for c in land if any((c[0] + dx, c[1] + dy) in sea for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
    for (x, y) in wet:
        ew = ('e' if (x - 1, y) in sea else '') or ('w' if (x + 1, y) in sea else '')
        ns = ('s' if (x, y - 1) in sea else '') or ('n' if (x, y + 1) in sea else '')
        if ew and ns:
            shape = f'outer-{ns}{ew}'
        elif ew or ns:
            shape = ew or ns
        else:
            shape = 'inner-' + next(n for n, (dx, dy) in (('ne', (-1, 1)), ('nw', (1, 1)), ('se', (-1, -1)), ('sw', (1, -1)))
                                    if (x + dx, y + dy) in sea)
        out[(x, y)] = f'fukuoka-wet-sand-{shape}_0_0'
    for (x, y) in sea:
        if not any((x + dx, y + dy) in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            continue
        ew = ('e' if (x + 1, y) in wet else '') or ('w' if (x - 1, y) in wet else '')
        ns = ('s' if (x, y + 1) in wet else '') or ('n' if (x, y - 1) in wet else '')
        if ew and ns:
            shape = f'inner-{ns}{ew}'
        elif ew or ns:
            shape = ew or ns
        else:
            shape = 'outer-' + next(n for n, (dx, dy) in (('ne', (1, -1)), ('nw', (-1, -1)), ('se', (1, 1)), ('sw', (-1, 1)))
                                    if (x + dx, y + dy) in wet)
        out[(x, y)] = f'fukuoka-shallows-{shape}_0_0'
    return out


# ---- previews (not part of the game) --------------------------------------------
SCENES = ('station', 'nakasu', 'canalcity', 'oldhakata', 'momochi', 'dazaifu')
GRID = ('corner-nw', 'edge-n', 'corner-ne', 'edge-w', 'center', 'edge-e', 'corner-sw', 'edge-s', 'corner-se')


def spr(name):
    return Image.open(f'{SPR}/{name}.png').convert('RGBA')


class Scene:
    def __init__(self, built, w, h, ground_='grass-autotile_center'):
        self.b, self.w, self.h = built, w, h
        self.im = Image.new('RGBA', (w * 64, h * 64), CLEAR)
        if ground_:
            g = self.get(ground_)
            for y in range(h):
                for x in range(w):
                    self.im.alpha_composite(g, (x * 64, y * 64))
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

    def fill(self, name, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.im.alpha_composite(self.get(name), (x * 64, y * 64))

    def flat(self, name, x, y):
        """A flat piece with its top-left cell at (x, y), under everything standing."""
        self.im.alpha_composite(self.get(name), (x * 64, y * 64))

    def shore(self, land, sea):
        """Lay the shore between `land` (beach cells) and `sea` (water cells):
        shore_pieces() is the rule a map generator would use."""
        for (x, y), name in sorted(shore_pieces(land, sea).items()):
            self.flat(name, x, y)

    def road(self, y, x0, x1):
        for x in range(x0, x1 + 1):
            self.flat('road-edge-top_0_0', x, y)
            self.flat('road-div-horizontal_0_0', x, y + 1)
            self.flat('road-edge-bottom_0_0', x, y + 2)

    def put(self, name, x, base):
        """Stand a sprite with its left edge on cell x and its feet on row `base`."""
        self.things.append((base, x, name))

    def render(self):
        halos = []
        for base, x, name in sorted(self.things):
            im = self.get(name)
            top = (base + 1) * 64 - im.height
            self.im.alpha_composite(im, (x * 64, top))
            for spot in glow_spots(META.get(name, {})):
                halos.append((x * 64 + spot['x'] * 64, top + spot['y'] * 64, spot['r'] * 64, spot['color'], spot['a']))
            if halo(name):                                        # DayNight's own lamp halo, on the top cell
                halos.append((x * 64 + 32, top + 32 - 64 * 0.15, 64 * 1.6, 0xffb366, 1.0))
        self.things = []
        return halos

    def save(self, out):
        halos = self.render()
        self.im.save(out)
        print('scene ->', out, self.im.size)
        night(self.im, halos).save(out[:-4] + '_night.png')


def sheet(built, out):
    """Everything on one sheet at the file's size, doubled: the single pieces
    in rows, then each ground family as a 3x3 patch, then the families that
    only make sense assembled."""
    skip = ('hakata-bei', 'hedge', 'canal', 'wet-sand', 'shallows', 'river-rail')
    keys = [k for k, *_ in PIECES if not any(s in k for s in skip)]
    lines, line, w = [], [], 0
    for k in keys:
        if w + built[k].width + 24 > 1720 and line:
            lines.append(line); line, w = [], 0
        line.append(k); w += built[k].width + 24
    lines.append(line)
    H = sum(max(built[k].height for k in r) + 40 for r in lines) + 64 * 4 + 64 * 10 + 80
    im = Image.new('RGBA', (1760, H), rgb('e9eef6'))
    y = 20
    for r in lines:
        h = max(built[k].height for k in r)
        x = 20
        for k in r:
            im.alpha_composite(built[k], (x, y + h - built[k].height))
            x += built[k].width + 24
        y += h + 40
    x = 20
    for fam, *_ in FAMILIES:                                      # each family as a 3x3 patch
        for i, r in enumerate(GRID):
            im.alpha_composite(built[f'{fam}_{r}'], (x + (i % 3) * 64, y + (i // 3) * 64))
        x += 3 * 64 + 24
    y += 64 * 4
    assembled(built, im, y)
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(out)
    print('sheet ->', out, im.size)


def assembled(built, im, y):
    B, H = 'fukuoka-hakata-bei', 'fukuoka-hedge'
    # the wall: a court's south side with both corners and a gateway, runs going north; a free run and its end
    s = Scene(built, 9, 7, None)
    s.put(f'{B}-corner-w_0_0', 0, 6); s.put(f'{B}-corner-e_0_0', 6, 6)
    for x_, n in ((1, ''), (2, '-stop-e'), (4, '-stop-w'), (5, '')):
        s.put(f'{B}{n}_0_0', x_, 6)
    for b in (5, 4, 3):
        n = '-top' if b == 3 else '-v'
        s.put(f'{B}{n}_0_0', 0, b); s.put(f'{B}{n}_0_0', 6, b)
    s.put(f'{B}-top_0_0', 8, 4); s.put(f'{B}-v_0_0', 8, 5); s.put(f'{B}-end_0_0', 8, 6)
    s.render()
    im.alpha_composite(s.im, (20, y))
    # the hedge: a ring with a gap, a free north-south length
    x0 = 20 + 9 * 64 + 40
    s = Scene(built, 8, 5, None)
    s.put(f'{H}-corner-nw_0_0', 0, 0); s.put(f'{H}-corner-ne_0_0', 5, 0)
    s.put(f'{H}-corner-sw_0_0', 0, 3); s.put(f'{H}-corner-se_0_0', 5, 3)
    for x_ in range(1, 5):
        s.put(f'{H}_0_0', x_, 0)
    s.put(f'{H}-end-e_0_0', 1, 3); s.put(f'{H}-end-w_0_0', 4, 3)
    for b in (1, 2):
        s.put(f'{H}-v_0_0', 0, b); s.put(f'{H}-v_0_0', 5, b)
    s.put(f'{H}-end-n_0_0', 7, 0); s.put(f'{H}-v_0_0', 7, 1); s.put(f'{H}-v_0_0', 7, 2); s.put(f'{H}-end-s_0_0', 7, 3)
    s.render()
    im.alpha_composite(s.im, (x0, y))
    # the railing
    for i in range(6):
        k = 'fukuoka-river-rail-lanterns_0_0' if i in (1, 4) else 'fukuoka-river-rail_0_0'
        im.alpha_composite(built[k], (x0 + i * 64, y + 6 * 64 - built[k].height))
    # the canal
    x1 = x0 + 8 * 64 + 40
    for i, k in enumerate(('-end-w', '', '-jets', '-bridge', '-jets', '-end-e')):
        im.alpha_composite(built[f'fukuoka-canal{k}_0_0'], (x1 + i * 64, y))
    # the shore: a coast with a spit of sand and a cove, so every kind of piece shows
    s = Scene(built, 8, 7, 'pond-autotile_center')
    land = ({(x_, y_) for x_ in range(5, 8) for y_ in range(7)} | {(x_, y_) for x_ in (2, 3, 4) for y_ in (0, 1)}
            | {(x_, y_) for x_ in (3, 4) for y_ in (4, 5, 6)})
    sea = {(x_, y_) for x_ in range(8) for y_ in range(7)} - land
    for c in land:
        s.fill('fukuoka-beach-autotile_center', c[0], c[1], c[0], c[1])
    s.shore(land, sea)
    im.alpha_composite(s.im, (x1, y + 3 * 64))


def scenes(built, outdir):
    os.makedirs(outdir, exist_ok=True)
    me = 'james_front_frame_0'
    # Hakata Station: the station on its forecourt paving, the Christmas market before it - the tree,
    # an arch each side as the way in, three huts - and the ramen and mentaiko shops beside it
    s = Scene(built, 27, 15)
    s.floor('fukuoka-station-plaza-autotile', (0, 6, 26, 11))
    s.road(12, 0, 26)
    s.put('fukuoka-dept-store_0_0', 17, 5); s.put('fukuoka-office_0_0', 23, 5)
    s.put('fukuoka-hakata-station_0_0', 7, 5)
    s.put('fukuoka-ramen-shop_0_0', 0, 5); s.put('fukuoka-mentaiko-shop_0_0', 3, 5)
    s.put('fukuoka-xmas-tree_0_0', 10, 9)
    s.put('fukuoka-illumination-arch_0_0', 6, 9); s.put('fukuoka-illumination-arch_0_0', 14, 9)
    s.put('fukuoka-xmas-hut-wine_0_0', 2, 10); s.put('fukuoka-xmas-hut-wurst_0_0', 17, 9)
    s.put('fukuoka-xmas-hut-gifts_0_0', 21, 11)
    s.put('blue-lamp-post_0_0', 0, 11); s.put('blue-lamp-post_0_0', 26, 8)
    for x, y in ((11, 6), (9, 10), (13, 10), (7, 9), (15, 9), (3, 11), (18, 10), (2, 6), (4, 6), (16, 11), (11, 14), (19, 6), (25, 6), (22, 12)):
        s.put(me, x, y)
    s.save(f'{outdir}/fukuoka_art_station.png')
    # Nakasu: the yatai that are already there on the herringbone promenade, the railing with its
    # lantern posts along the river, the gate sign at the street's mouth, the bar building and the pub
    s = Scene(built, 24, 14)
    s.floor('fukuoka-riverwalk-autotile', (0, 5, 23, 9))
    s.fill('pond-autotile_center', 0, 11, 23, 13)
    s.fill('pond-autotile_edge-n', 0, 11, 23, 11)
    s.put('fukuoka-neon-bar_0_0', 0, 5); s.put('fukuoka-pub_0_0', 6, 5)
    s.put('fukuoka-nakasu-gate_0_0', 10, 6)
    s.put('fukuoka-motsunabe-shop_0_0', 20, 5)
    for x in (1, 5, 14, 18):
        s.put('yatai-ramen_0_0', x, 8)
    s.put('yatai-ramen_0_0', 14, 5); s.put('yatai-ramen_0_0', 17, 5)
    for x in range(24):
        s.put('fukuoka-river-rail-lanterns_0_0' if x % 4 == 1 else 'fukuoka-river-rail_0_0', x, 10)
    for x, y in ((10, 7), (11, 9), (3, 9), (7, 9), (16, 9), (20, 9), (5, 6), (22, 6), (13, 6), (9, 9)):
        s.put(me, x, y)
    s.save(f'{outdir}/fukuoka_art_nakasu.png')
    # Canal City: the mall that is already there on the fan paving, a strip of canal with jets and a
    # footbridge across its plaza, the fountain
    s = Scene(built, 20, 13)
    s.floor('fukuoka-canal-paving-autotile', (1, 6, 18, 11))
    s.put('canal-city_0_0', 2, 6)
    s.flat('fukuoka-canal-end-w_0_0', 2, 8)
    for x, k in ((3, ''), (4, '-jets'), (5, '-jets'), (6, '-bridge'), (7, '-jets'), (8, '-jets'), (9, ''), (10, '-bridge'),
                 (11, ''), (12, '-jets'), (13, '')):
        s.flat(f'fukuoka-canal{k}_0_0', x, 8)
    s.flat('fukuoka-canal-end-e_0_0', 14, 8)
    s.put('canal-fountain_0_0', 14, 7)
    s.put('blue-lamp-post_0_0', 1, 11); s.put('blue-lamp-post_0_0', 17, 7)
    for x, y in ((5, 7), (6, 9), (10, 8), (8, 10), (13, 10), (16, 9), (3, 10), (12, 7)):
        s.put(me, x, y)
    s.save(f'{outdir}/fukuoka_art_canalcity.png')
    # Old Hakata: Tochoji's hall in a court walled with Hakata-bei (a gateway in its south side, the
    # wall turning north at both corners), the two merchant fronts and the Yamakasa float on the lane
    B = 'fukuoka-hakata-bei'
    s = Scene(built, 29, 14)
    s.floor('gravel-autotile', (2, 4, 9, 7), (22, 4, 28, 8))
    s.floor('brown-brick-autotile', (0, 9, 28, 10), (5, 8, 6, 8))
    s.put('fukuoka-kushida-hall_0_0', 23, 7)
    s.put('fukuoka-stone-lantern_0_0', 22, 8); s.put('fukuoka-stone-lantern_0_0', 28, 8)
    s.put('fukuoka-tochoji-hall_0_0', 3, 5)
    s.put(f'{B}-corner-w_0_0', 1, 8); s.put(f'{B}-corner-e_0_0', 10, 8)
    for x in (2, 3, 8, 9):
        s.put(f'{B}_0_0', x, 8)
    s.put(f'{B}-stop-e_0_0', 4, 8); s.put(f'{B}-stop-w_0_0', 7, 8)
    for y in range(2, 8):
        n = '-top' if y == 2 else '-v'
        s.put(f'{B}{n}_0_0', 1, y); s.put(f'{B}{n}_0_0', 10, y)
    s.put('fukuoka-stone-lantern_0_0', 2, 7); s.put('fukuoka-stone-lantern_0_0', 9, 7)
    s.put('fukuoka-hakata-ori-shop_0_0', 12, 8); s.put('fukuoka-senbei-shop_0_0', 16, 8)
    s.put('hakata-yamakasa_0_0', 20, 8)
    for x in range(0, 29):
        if x not in (10, 11, 12):
            s.put(f'{B}_0_0', x, 12)
    s.put(f'{B}-stop-e_0_0', 9, 12); s.put(f'{B}-stop-w_0_0', 13, 12)
    for x, y in ((5, 7), (6, 9), (4, 6), (13, 9), (17, 9), (19, 10), (9, 10), (11, 11), (1, 10), (25, 8), (24, 10)):
        s.put(me, x, y)
    s.save(f'{outdir}/fukuoka_art_oldhakata.png')
    # Momochi: the tower that is already there at the head of a real beach - sand, the wet edge, the
    # shallows, the sea - with the cafe, parasols and the lifeguard's chair
    s = Scene(built, 20, 16)
    sea = ({(x, y) for x in range(4) for y in range(16)} | {(x, y) for x in range(4, 13) for y in (6, 7, 8)}
           | {(x, y) for x in (4, 5) for y in (11, 12)})         # the bay, the river's mouth, a cove
    land = {(x, y) for x in range(4, 13) for y in range(14)} - sea
    s.floor('light-concrete-autotile', (13, 0, 19, 15), (4, 14, 12, 15))
    s.floor('fukuoka-beach-autotile', (4, 0, 12, 5))
    s.floor('fukuoka-beach-autotile', (4, 9, 12, 13))
    for x, y in sorted(sea):
        s.fill('pond-autotile_center', x, y, x, y)
    s.shore(land, sea)
    s.put('fukuoka-tower_0_0', 14, 13)
    s.put('fukuoka-beach-house_0_0', 8, 3)
    s.put('fukuoka-lifeguard-chair_0_0', 5, 4)
    s.put('fukuoka-beach-umbrella-a_0_0', 9, 5); s.put('fukuoka-beach-umbrella-b_0_0', 10, 11)
    s.put('fukuoka-beach-umbrella-a_0_0', 7, 12); s.put('fukuoka-beach-umbrella-b_0_0', 8, 10)
    s.put('blue-lamp-post_0_0', 13, 5); s.put('blue-lamp-post_0_0', 13, 12)
    for x, y in ((11, 4), (3, 2), (4, 3), (7, 5), (6, 10), (12, 12), (5, 13), (3, 10), (15, 14), (4, 12), (8, 7)):
        s.put(me, x, y)
    s.save(f'{outdir}/fukuoka_art_momochi.png')
    # Dazaifu: the approach lane between the umegae-mochi stall and the lattice cafe, stone lanterns
    # down it, then the hedge with its one gap at the torii, the ox, and the hall, bridge and plum
    # trees that are already there
    H = 'fukuoka-hedge'
    s = Scene(built, 20, 18)
    s.floor('gravel-autotile', (1, 3, 18, 9))
    s.floor('flat-grey-brick-autotile', (8, 10, 11, 17))
    s.put('dazaifu-hall_0_0', 7, 5)
    s.put('fukuoka-plum-autumn_0_0', 2, 5); s.put('fukuoka-plum-autumn_0_0', 15, 5); s.put('fukuoka-plum-autumn_0_0', 15, 8)
    s.put('fukuoka-ox-statue_0_0', 3, 8)
    s.put('fukuoka-stone-lantern_0_0', 6, 8); s.put('fukuoka-stone-lantern_0_0', 13, 8)
    s.put(f'{H}-corner-nw_0_0', 0, 2); s.put(f'{H}-corner-ne_0_0', 19, 2)
    s.put(f'{H}-corner-sw_0_0', 0, 10); s.put(f'{H}-corner-se_0_0', 19, 10)
    for x in range(1, 19):
        s.put(f'{H}_0_0', x, 2)
        if x < 7 or x > 12:
            s.put(f'{H}_0_0', x, 10)
    s.put(f'{H}-end-e_0_0', 7, 10); s.put(f'{H}-end-w_0_0', 12, 10)
    for y in range(3, 10):
        s.put(f'{H}-v_0_0', 0, y); s.put(f'{H}-v_0_0', 19, y)
    s.put('torii-red-top_0_0', 7, 9); s.put('torii-red-feet_0_0', 8, 11)
    s.put('fukuoka-umegae-stall_0_0', 4, 14); s.put('fukuoka-lattice-cafe_0_0', 13, 15)
    s.put('fukuoka-stone-lantern_0_0', 7, 13); s.put('fukuoka-stone-lantern_0_0', 12, 13)
    s.put('fukuoka-stone-lantern_0_0', 7, 16); s.put('fukuoka-stone-lantern_0_0', 12, 16)
    s.put(f'{H}-end-n_0_0', 2, 14); s.put(f'{H}-v_0_0', 2, 15); s.put(f'{H}-end-s_0_0', 2, 16)
    for x, y in ((9, 12), (10, 15), (5, 15), (15, 16), (9, 7), (5, 8), (11, 9), (14, 9), (9, 17)):
        s.put(me, x, y)
    s.save(f'{outdir}/fukuoka_art_dazaifu.png')


def main():
    built = build()
    for key, im in built.items():
        im.save(f'{SPR}/{key}.png')
        if 'autotile' not in key:
            print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')
    print(', '.join(f[0] for f in FAMILIES) + f': {len(ROLES)} roles each')
    for flag, fn in (('--sheet', sheet), ('--scenes', scenes), ('--manifest', manifest)):
        if flag in sys.argv:
            fn(built, sys.argv[sys.argv.index(flag) + 1])


if __name__ == '__main__':
    main()
