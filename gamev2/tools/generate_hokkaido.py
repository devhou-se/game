#!/usr/bin/env python3
"""generate_hokkaido.py — draw the Hokkaido sprites (issue #43).

No asset pack has Sapporo or Asahikawa art, so the landmarks are drawn here,
in the house look (#355; "House look: GuttyKreum" in docs/generators-and-checks.md:
sheet colours only, an ink silhouette, dark glass, lit from the left) and at the
pack's scale: everything is drawn at half size (one drawn pixel = one pixel of a 32px RPG Maker tile) and
pixel-doubled, exactly like the 2x building crops. They are NOT white line-art
placeholders like Tokyo Tower / Tsutenkaku.

  sapporo-clock-tower_0_0   5x8   the Sapporo Clock Tower (Tokeidai): white
                                   clapboard hall, red roofs, the clock tower
                                   rising out of the front, snow on the roofs
  sapporo-tv-tower_0_0      6x13  the Sapporo TV Tower: red lattice (see-through
                                   between the members), green observation deck,
                                   the big digital clock, low base building
  asahikawa-bridge_0_0      2x5   a timber deck with green steel rails — the
                                   bridge over Asahikawa's frozen river (flat:
                                   Non-Collidables + depthBias, you walk ON it)
  ramen-banner_0_0          1x2   a red nobori reading ラーメン (PixelMplus12,
                                   from fonts/ as house_look.text reads it)
  route12-sign_0_0          1x2   the marker of National Route 12 on its post: the
                                   blue shield every Japanese national road carries,
                                   white-rimmed, the number in white, snow on its top
  road-path-snow_<c>_<r>    1x1   where Minami-Odori becomes Route 12's path: twelve
                                   tiles, four columns by the road's three rows. The
                                   path lies underneath at the road's width and the
                                   asphalt runs out over it as a worn tongue
  road-plain_0_0            1x1   bare asphalt for street crossings, derived from
                                   road-div-horizontal by removing the lane line
  dirt-snow-autotile_*      1x1   the dirt-outside path family with its green grass
                                   fringe turned to snow (the snow field's own
                                   pixels, from snow-autotile_center), for paths trodden
                                   through a snowed-in town (9 autotile roles)
  gravel-snow-autotile_*    1x1   the gravel family (the rail-corridor ballast)
                                   with the same fringe-to-snow recolour

(The LimeZu Modern_Exteriors clock tower in Tileset_53_MV was considered for
the Clock Tower and rejected: it is 16px art, so at this game's cell size its
pixels are twice the size of the GuttyKreum buildings beside it, it is more
saturated, and it is a red-brick European tower — nothing like the Tokeidai.)

Deterministic and idempotent: writes the PNGs in assets/sprites/ whose pixels
changed (and says which were redrawn) and registers them in config.json
spriteMetadata + tileNames. Needs Pillow.

Run from gamev2/ AFTER make_snow_tiles.py (and again whenever the snow field
changes: the fringe takes its pixels) and BEFORE make_prefabs.py / generate_sapporo.py / generate_asahikawa.py:
    python3 tools/generate_hokkaido.py [--preview out.png]
"""
import json
import math
import os
import sys

import house_look as hl
from PIL import Image, ImageChops, ImageDraw, ImageFilter

C = 32                                   # one cell, in drawn (half-size) pixels
CLEAR = (0, 0, 0, 0)


def rgb(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# the GuttyKreum palette (sampled from the house / torii / high-rise sprites); these names and the helpers
# below stay as they are for the tools that import them (the redrawn sprites draw with the house look's tones)
INK = rgb('0a1627')
NAVY = rgb('172459')
RED, RED_HI, RED_LO, RED_DK = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31'), rgb('904a37')
CREAM, CREAM_LO, CREAM_DK = rgb('e4cecc'), rgb('be9e8c'), rgb('8e7366')
WHITE, SNOW, SNOW_LO = rgb('ffffff'), rgb('f2f5fb'), rgb('c9d6ea')
GLASS, GLASS_HI, GLASS_DK = rgb('4b6396'), rgb('7db9fa'), rgb('2c2d51')
WOOD, WOOD_LO, WOOD_DK = rgb('bb8971'), rgb('86624f'), rgb('594b45')
STONE, STONE_LO, STONE_DK = rgb('bcc7cc'), rgb('848295'), rgb('47485d')
GREEN, GREEN_LO, GREEN_HI = rgb('506b6b'), rgb('395050'), rgb('89af78')
GOLD = rgb('c6a663')
AMBER = rgb('f9c22e')


def canvas(cw, ch):
    im = Image.new('RGBA', (cw * C, ch * C), CLEAR)
    return im, ImageDraw.Draw(im)


def outline(im, ink=INK):
    """Ink a 1px outline round everything drawn so far (4-neighbour), the way
    every GuttyKreum object is edged."""
    a = im.getchannel('A').point(lambda v: 255 if v else 0)
    grown = a.filter(ImageFilter.MaxFilter(3))
    cross = Image.new('L', a.size, 0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cross = ImageChops.lighter(cross, ImageChops.offset(a, dx, dy))
    edge = ImageChops.subtract(ImageChops.multiply(cross, grown), a)
    im.paste(ink, (0, 0), edge)


def snow_cap(d, x0, x1, y, depth=3, seed=0):
    """A lumpy strip of lying snow with its lower edge in shadow."""
    for x in range(x0, x1 + 1):
        h = depth + ((x * 7 + seed * 13) % 5 in (0, 1)) - ((x * 3 + seed) % 7 == 0)
        d.line([(x, y), (x, y + h - 1)], fill=SNOW)
        d.point((x, y + h), fill=SNOW_LO)


def tiles(d, poly_rows, light, dark, step=4):
    """Roof tiling: (y, x0, x1) scanlines, alternating courses with a running
    bond of darker joints."""
    for y, x0, x1 in poly_rows:
        course = (y // step) % 2
        for x in range(x0, x1 + 1):
            joint = (y % step == step - 1) or ((x + course * 3) % 6 == 0)
            d.point((x, y), fill=dark if joint else light)


def window(d, x0, y0, x1, y1, frame=GREEN_LO):
    """A sash window: frame, glass with a highlight, a cross of glazing bars."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=GLASS)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=GLASS_HI)
    d.point((x0 + 2, y0 + 2), fill=GLASS_HI)
    d.line([((x0 + x1) // 2, y0 + 1), ((x0 + x1) // 2, y1 - 1)], fill=frame)
    d.line([(x0 + 1, (y0 + y1) // 2), (x1 - 1, (y0 + y1) // 2)], fill=frame)
    d.line([(x0, y1 + 1), (x1, y1 + 1)], fill=CREAM_LO)        # the sill's shadow


# ---- the house look (docs/generators-and-checks.md): tones the four drawn sprites add ------
# (every one a colour of the sheets; the constants above stay as they are for the tools that import them)
SNOW_LIT, SNOW_BODY, SNOW_EDGE = rgb('fafcfd'), rgb('e1e9ec'), rgb('bfd2db')
RED_INK = rgb('8a3a22')                  # the red ramp's darkest: lines inside red
GLASS_SH = rgb('2a3151')                 # a pane's shaded head
GREEN_LIT, GREEN_DK = rgb('6c8e7f'), rgb('2e4040')
STEEL_HI, STEEL = rgb('dae2e4'), rgb('a4b0b5')
PLANK = rgb('a68777')
LAMP = rgb('f3d890')                     # dim gold: a lit figure by day
NIGHT = rgb('191c2a')


def lying_snow(d, x0, x1, y, depth=3, seed=0):
    """snow_cap's lumps in the sheets' tones: lit, its lowest row in the body tone, the under-edge blue."""
    for x in range(x0, x1 + 1):
        h = depth + ((x * 7 + seed * 13) % 5 in (0, 1)) - ((x * 3 + seed) % 7 == 0)
        d.rectangle([x, y, x, y + h - 1], fill=SNOW_LIT)
        if h > 2:
            d.point((x, y + h - 1), fill=SNOW_BODY)
        d.point((x, y + h), fill=SNOW_EDGE)


def seg(put, x0, y0, x1, y1):
    """put(x, y) along the segment, by integer steps (Bresenham): no ImageDraw.line."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        put(x0, y0)
        if (x0, y0) == (x1, y1):
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def disc(d, x0, y0, n, fill):
    """A filled circle in the n x n box at (x0, y0), n even, row by row."""
    for j in range(n):
        t = 2 * j + 1 - n
        half = (math.isqrt(n * n - t * t) + 1) // 2
        d.rectangle([x0 + n // 2 - half, y0 + j, x0 + n // 2 + half - 1, y0 + j], fill=fill)


def pane(d, x0, y0, x1, y1, step=9):
    """The pack's window: dark glass, a slanted glare, a shaded head (generate_sendai_art.pane)."""
    d.rectangle([x0, y0, x1, y1], fill=GLASS_DK)
    for k in range(-(y1 - y0), x1 - x0, step):
        for t in range(y1 - y0 + 1):
            x, y = x0 + k + t, y1 - t
            if x0 <= x <= x1:
                d.point((x, y), fill=GLASS)
    d.rectangle([x0, y0, x1, y0], fill=GLASS_SH)


def sash(d, x0, y0, x1, y1):
    """A sash window in a green frame: the frame lit on its top and left, a pane, a cross of
    glazing bars, a white sill and its shadow on the boards."""
    d.rectangle([x0, y0, x1, y1], fill=GREEN_LO)
    d.rectangle([x0, y0, x1, y0], fill=GREEN); d.rectangle([x0, y0, x0, y1], fill=GREEN)
    pane(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle([mx, y0 + 1, mx, y1 - 1], fill=GREEN_LO)
    d.rectangle([x0 + 1, my, x1 - 1, my], fill=GREEN_LO)
    d.rectangle([x0 - 1, y1 + 1, x1 + 1, y1 + 1], fill=SNOW_LIT)
    d.rectangle([x0 - 1, y1 + 2, x1 + 1, y1 + 2], fill=CREAM_LO)


def boards(d, x0, y0, x1, y1):
    """Clapboard: cream boards, the shadow under each lap every third row, a lit corner board on
    the left, the right-hand end turned from the light."""
    d.rectangle([x0, y0, x1, y1], fill=CREAM)
    for y in range(y0 + 2, y1 + 1, 3):
        d.rectangle([x0, y, x1, y], fill=CREAM_LO)
    d.rectangle([x0, y0, x0 + 1, y1], fill=SNOW_LIT)
    d.rectangle([x1 - 5, y0, x1 - 1, y1], fill=CREAM_LO)
    for y in range(y0 + 2, y1 + 1, 3):
        d.rectangle([x1 - 5, y, x1 - 1, y], fill=CREAM_DK)
    d.rectangle([x1, y0, x1, y1], fill=CREAM_DK)


def sheet_roof(d, rows, ribs, lit=None):
    """A red standing-seam roof over (y, x0, x1) scanlines: `ribs` seams fanned across each row,
    a highlight beside each; right of `lit(y)` the face is turned from the light."""
    for y, x0, x1 in rows:
        w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            k = (x - x0) * ribs // w
            first = x == x0 or (x - 1 - x0) * ribs // w != k
            second = not first and (x - 2 - x0) * ribs // w != k
            if lit is not None and x > lit(y):
                c = RED_INK if first else RED_LO
            else:
                c = RED_LO if first else RED_HI if second else RED
            d.point((x, y), fill=c)


STAR = ['........#........', '........#........', '.......###.......', '.......###.......',
        '......#####......', '#################', '.###############.', '..#############..',
        '...###########...', '....#########....', '....#########....', '...###########...',
        '...#####.#####...', '..####.....####..', '..###.......###..', '.##...........##.',
        '.#.............#.']
TICKS = ((0, -12), (6, -10), (10, -6), (12, 0), (10, 6), (6, 10),
         (0, 12), (-6, 10), (-10, 6), (-12, 0), (-10, -6), (-6, -10))


# ------------------------------------------------------------------------------
def clock_tower():
    im, d = canvas(5, 8)                 # 160 x 256
    cx = 80

    # ---- the hall: two clapboard storeys on a stone plinth --------------------
    boards(d, 6, 152, 153, 247)
    d.rectangle([6, 155, 153, 156], fill=CREAM_LO)              # the eaves' shadow on the boards
    d.rectangle([6, 198, 153, 200], fill=CREAM_DK)              # the storey band
    d.rectangle([6, 197, 153, 197], fill=SNOW_LIT)
    d.rectangle([4, 246, 155, 253], fill=STONE_LO)
    d.rectangle([4, 246, 155, 246], fill=STONE)
    d.rectangle([4, 253, 155, 253], fill=STONE_DK)
    for x in range(10, 154, 12):
        d.rectangle([x, 248, x, 253], fill=STONE_DK)
    for wx in (14, 38, 108, 132):                               # upper + lower windows
        sash(d, wx, 162, wx + 13, 186)
        sash(d, wx, 208, wx + 13, 234)
    # the porch: double doors under a small red pent roof
    d.rectangle([62, 206, 97, 245], fill=CREAM_LO)
    d.rectangle([62, 206, 62, 245], fill=CREAM); d.rectangle([97, 206, 97, 245], fill=CREAM_DK)
    d.rectangle([66, 214, 93, 245], fill=WOOD_DK)
    d.rectangle([67, 215, 79, 245], fill=WOOD_LO); d.rectangle([81, 215, 92, 245], fill=WOOD_LO)
    d.rectangle([67, 215, 67, 245], fill=PLANK); d.rectangle([81, 215, 81, 245], fill=PLANK)
    pane(d, 69, 218, 77, 228, 6); pane(d, 83, 218, 90, 228, 6)
    d.rectangle([69, 232, 77, 241], fill=WOOD_DK); d.rectangle([83, 232, 90, 241], fill=WOOD_DK)
    d.rectangle([70, 233, 77, 241], fill=WOOD_LO); d.rectangle([84, 233, 90, 241], fill=WOOD_LO)
    d.point((78, 232), fill=GOLD); d.point((82, 232), fill=GOLD)
    sheet_roof(d, [(y, 58 - (y - 202), 101 + (y - 202)) for y in range(202, 210)], 8)
    d.rectangle([52, 210, 107, 210], fill=RED_INK)
    d.rectangle([62, 211, 97, 211], fill=CREAM_DK)              # its shadow on the porch
    lying_snow(d, 58, 101, 201, 2, seed=3)

    # ---- the main roof: red sheet, hipped, eaves wider than the walls ---------
    rows = [(y, 22 - 22 * (y - 112) // 40, 137 + 22 * (y - 112) // 40) for y in range(112, 153)]
    sheet_roof(d, rows, 20)
    for y, x0, x1 in rows:                                      # lit left hip, shaded right hip
        d.rectangle([x0, y, x0 + 1, y], fill=RED_HI)
        d.rectangle([x1 - 1, y, x1, y], fill=RED_INK)
    d.rectangle([0, 152, 159, 152], fill=RED_LO)                # the eaves' edge and underside
    d.rectangle([0, 153, 159, 154], fill=RED_INK)
    lying_snow(d, 22, 137, 110, 4, seed=1)                      # snow along the ridge...
    for x0, x1 in ((2, 30), (44, 58), (100, 118), (130, 157)):  # ...and drifts on the eaves
        lying_snow(d, x0, x1, 147, 3, seed=x0)

    # ---- the clock tower, rising out of the front of the roof -----------------
    boards(d, 50, 58, 109, 138)
    d.rectangle([50, 62, 109, 63], fill=CREAM_LO)               # the roof's shadow
    d.rectangle([50, 104, 109, 106], fill=CREAM_DK)             # belt under the clock
    d.rectangle([50, 103, 109, 103], fill=SNOW_LIT)
    # the gable at its foot, with the red five-pointed star of the Kaitakushi
    for y in range(126, 153):
        w = (y - 126)
        d.rectangle([cx - 14 - w, y, cx + 13 + w, y], fill=CREAM if (y % 3) else CREAM_LO)
    for y in range(124, 153):                                   # its red bargeboards
        w = (y - 124)
        d.rectangle([cx - 16 - w, y, cx - 13 - w, y], fill=RED_HI if y % 4 else RED)
        d.rectangle([cx + 12 + w, y, cx + 15 + w, y], fill=RED_LO if y % 4 else RED_INK)
    star = hl.pixmap(STAR, {'#': RED})
    hl.stamp(im, star, cx - 8, 133, RED_INK)
    hl.stamp(im, star, cx - 9, 132)
    sash(d, 72, 110, 87, 121)                                   # the belfry window
    # the clock: a white dial in a dark ring, twelve ticks, hands at ten past ten
    disc(d, cx - 19, 62, 38, INK)
    disc(d, cx - 17, 64, 34, WOOD_DK)
    disc(d, cx - 15, 66, 30, SNOW_EDGE)
    disc(d, cx - 15, 66, 28, SNOW_LIT)
    for i, (tx, ty) in enumerate(TICKS):
        d.point((cx - (tx <= 0) + tx, 80 + (ty > 0) + ty), fill=INK if i % 3 == 0 else STONE_LO)
    put = lambda x, y: d.point((x, y), fill=INK)
    seg(put, cx, 80, cx - 7, 75)                                # hour hand
    seg(put, cx, 80, cx + 5, 70)                                # minute hand
    d.point((cx, 80), fill=RED)
    # the tower's pyramid roof and its finial
    rows = [(y, cx - 2 - 38 * (y - 22) // 37, cx + 1 + 38 * (y - 22) // 37) for y in range(22, 60)]
    sheet_roof(d, rows, 8, lit=lambda y: cx + (y - 22) // 3)
    for y, x0, x1 in rows:
        d.point((x0, y), fill=RED_HI); d.point((x1, y), fill=RED_INK)
    d.rectangle([40, 59, 119, 59], fill=RED_LO)
    d.rectangle([40, 60, 119, 61], fill=RED_INK)
    lying_snow(d, cx - 12, cx + 4, 24, 5, seed=5)               # snow on the windward face
    for x0, x1 in ((42, 62), (92, 117)):
        lying_snow(d, x0, x1, 54, 3, seed=x0)
    d.rectangle([cx - 1, 8, cx, 22], fill=STONE_LO)             # finial
    d.rectangle([cx - 1, 8, cx - 1, 22], fill=STONE)
    d.rectangle([cx - 3, 12, cx + 2, 14], fill=GOLD)
    d.rectangle([cx - 3, 12, cx + 1, 12], fill=LAMP)
    d.point((cx - 1, 6), fill=LAMP); d.point((cx, 6), fill=GOLD)

    outline(im)
    return im


# ------------------------------------------------------------------------------
# the tower's half-width at the top of each tier of steel: a slim shaft that flares
# out towards the feet, the Eiffel profile of the real tower (integers: no pow())
SHAFT = ((60, 9), (82, 12), (104, 15), (127, 19), (150, 22))
LEGS = ((180, 25), (204, 26), (232, 30), (264, 37), (300, 47), (336, 60), (372, 75))


def tv_tower():
    im, d = canvas(6, 13)                # 192 x 416
    cx = 96

    lat = Image.new('L', im.size, 0)     # the steelwork, as a mask
    mk = lat.load()

    def bar(x0, y0, x1, y1, w):
        """A member w pixels thick."""
        def put(x, y):
            for j in range(w):
                for i in range(w):
                    if 0 <= x + i < im.width and 0 <= y + j < im.height:
                        mk[x + i, y + j] = 255
        seg(put, x0 - w // 2, y0 - w // 2, x1 - w // 2, y1 - w // 2)

    def tier(top, foot, bays):
        """One tier of lattice: two legs, a girder at the top, crossed braces."""
        (y0, w0), (y1, w1) = top, foot
        bar(cx - w0, y0, cx - w1, y1, 4); bar(cx + w0, y0, cx + w1, y1, 4)
        bar(cx - w0, y0, cx + w0, y0, 3)
        for b in range(bays):
            a0, a1 = cx - w0 + 2 * w0 * b // bays, cx - w0 + 2 * w0 * (b + 1) // bays
            b0, b1 = cx - w1 + 2 * w1 * b // bays, cx - w1 + 2 * w1 * (b + 1) // bays
            bar(a0, y0, b1, y1, 2); bar(a1, y0, b0, y1, 2)

    for top, foot in zip(SHAFT, SHAFT[1:]):
        tier(top, foot, 1)
    for top, foot in zip(LEGS, LEGS[1:]):
        tier(top, foot, 2)
    bar(cx - LEGS[-1][1], 372, cx + LEGS[-1][1], 372, 3)

    # paint the steel: red, lit from the left, with the right-hand side in shade
    steel = Image.new('RGBA', im.size, CLEAR)
    px = steel.load()
    for y in range(im.height):
        for x in range(im.width):
            if not mk[x, y]:
                continue
            lit = x > 0 and not mk[x - 1, y]
            dark = x < im.width - 1 and not mk[x + 1, y]
            px[x, y] = RED_HI if lit else (RED_INK if dark else (RED if x < cx + 4 else RED_LO))
    outline(steel)
    im.alpha_composite(steel)

    # ---- the mast: red and white bands ----------------------------------------
    for y in range(6, 60):
        red = ((y - 6) // 9) % 2 == 0
        d.rectangle([cx - 2, y, cx + 1, y], fill=RED if red else SNOW_BODY)
        d.point((cx - 2, y), fill=RED_HI if red else SNOW_LIT)
        d.point((cx + 1, y), fill=RED_LO if red else SNOW_EDGE)
    d.rectangle([cx - 5, 54, cx + 4, 60], fill=STONE_LO)
    d.rectangle([cx - 5, 54, cx + 4, 54], fill=STONE)
    d.rectangle([cx + 3, 55, cx + 4, 60], fill=STONE_DK)

    # ---- the observation deck: a green box with a band of windows -------------
    d.rectangle([cx - 30, 150, cx + 29, 181], fill=GREEN)
    d.rectangle([cx - 30, 150, cx + 29, 153], fill=GREEN_LIT)
    d.rectangle([cx - 30, 150, cx - 30, 175], fill=GREEN_LIT)
    d.rectangle([cx - 30, 176, cx + 29, 181], fill=GREEN_LO)
    d.rectangle([cx + 25, 154, cx + 29, 181], fill=GREEN_LO)
    d.rectangle([cx + 29, 150, cx + 29, 181], fill=GREEN_DK)
    d.rectangle([cx - 30, 181, cx + 29, 181], fill=GREEN_DK)
    d.rectangle([cx - 27, 157, cx + 26, 170], fill=GREEN_DK)
    for x in range(cx - 26, cx + 26, 7):
        pane(d, x, 158, x + 4, 169, 7)
    d.rectangle([cx - 33, 172, cx + 32, 174], fill=STONE)       # the gallery rail
    d.rectangle([cx - 33, 172, cx + 32, 172], fill=STEEL_HI)
    d.rectangle([cx - 33, 174, cx + 32, 174], fill=STONE_LO)
    d.rectangle([cx - 30, 175, cx + 29, 175], fill=GREEN_DK)    # its shadow
    lying_snow(d, cx - 30, cx + 29, 147, 3, seed=2)

    # ---- the digital clock, hung on the lattice below the deck ----------------
    d.rectangle([cx - 27, 196, cx + 26, 222], fill=INK)
    for y in range(198, 221):
        d.rectangle([cx - 25, y, cx + 24, y], fill=NIGHT if y % 2 == 0 else GLASS_DK)
    d.rectangle([cx - 25, 198, cx + 24, 198], fill=STONE_DK)    # the housing's lit lip
    seg7 = {'1': 'bc', '0': 'abcdef', '5': 'afgcd', '4': 'fgbc'}

    def digit(ch, x, y, w=8, h=16):
        m = h // 2
        boxes = {'a': [x + 1, y, x + w - 2, y + 1], 'g': [x + 1, y + m, x + w - 2, y + m + 1],
                 'd': [x + 1, y + h, x + w - 2, y + h + 1],
                 'f': [x, y + 1, x + 1, y + m], 'e': [x, y + m + 1, x + 1, y + h],
                 'b': [x + w - 2, y + 1, x + w - 1, y + m], 'c': [x + w - 2, y + m + 1, x + w - 1, y + h]}
        for s in seg7[ch]:
            d.rectangle(boxes[s], fill=LAMP)

    for ch, x in zip('1504', (cx - 22, cx - 11, cx + 3, cx + 14)):
        digit(ch, x, 201)
    d.rectangle([cx - 1, 205, cx, 206], fill=LAMP); d.rectangle([cx - 1, 212, cx, 213], fill=LAMP)

    # ---- the base building the legs stand in ----------------------------------
    d.rectangle([14, 360, 177, 411], fill=STONE)
    for y in range(366, 404, 6):                                # courses of facing panels
        d.rectangle([14, y, 177, y], fill=STEEL)
    d.rectangle([14, 360, 177, 363], fill=STEEL_HI)             # the parapet, lit
    d.rectangle([14, 364, 177, 364], fill=STONE_LO)             # ... and its shadow
    d.rectangle([14, 404, 177, 411], fill=STONE_LO)
    d.rectangle([14, 411, 177, 411], fill=STONE_DK)
    d.rectangle([14, 360, 14, 403], fill=STEEL_HI)
    d.rectangle([172, 365, 177, 403], fill=STEEL)
    d.rectangle([177, 360, 177, 411], fill=STONE_LO)
    for x in (22, 40, 58, 122, 140, 158):                       # three windows each side of the entrance
        d.rectangle([x, 372, x + 11, 388], fill=STONE_DK)
        pane(d, x + 1, 373, x + 10, 387)
        d.rectangle([x + 5, 373, x + 5, 387], fill=STONE_DK)
        d.rectangle([x, 389, x + 11, 389], fill=STEEL_HI)       # the sill
    d.rectangle([80, 370, 111, 411], fill=STONE_DK)             # the entrance
    pane(d, 82, 376, 95, 411, 11); pane(d, 97, 376, 109, 411, 11)
    d.rectangle([76, 366, 115, 371], fill=RED)                  # its red canopy
    d.rectangle([76, 366, 115, 366], fill=RED_HI)
    d.rectangle([76, 371, 115, 371], fill=RED_INK)
    d.rectangle([80, 372, 111, 373], fill=GLASS_SH)             # ... and its shadow on the doors
    lying_snow(d, 14, 177, 357, 4, seed=4)

    outline(im)
    return im


# ------------------------------------------------------------------------------
def bridge():
    im, d = canvas(2, 5)                 # 64 x 160
    for y in range(2, 158):                                      # boards across the walk
        d.rectangle([4, y, 59, y], fill=WOOD_LO if y % 6 == 1 else WOOD if y % 6 in (2, 3) else PLANK)
    for y in range(8, 158, 12):                                  # a few nail heads / knots
        d.point((14 + (y * 5) % 9, y), fill=WOOD_DK); d.point((44 + (y * 3) % 7, y + 3), fill=WOOD_DK)
    for x0 in (2, 56):                                           # green steel rails
        d.rectangle([x0, 4, x0 + 5, 155], fill=GREEN)
        d.rectangle([x0 + 1, 4, x0 + 1, 155], fill=GREEN_LIT)
        d.rectangle([x0 + 4, 4, x0 + 5, 155], fill=GREEN_LO)
        for y in range(4, 156, 19):                              # posts, capped with snow
            d.rectangle([x0 - 1, y, x0 + 6, y + 5], fill=GREEN_LO)
            d.rectangle([x0 - 1, y + 5, x0 + 6, y + 5], fill=GREEN_DK)
            d.rectangle([x0 - 1, y, x0 + 6, y + 2], fill=SNOW_LIT)
            d.rectangle([x0 - 1, y + 2, x0 + 6, y + 2], fill=SNOW_BODY)
            d.rectangle([x0 - 1, y + 3, x0 + 6, y + 3], fill=SNOW_EDGE)
    d.rectangle([8, 6, 9, 153], fill=WOOD_LO)                    # the left rail's shadow on the boards
    for y0 in (0, 154):                                          # stone abutments at each bank
        d.rectangle([1, y0, 62, y0 + 5], fill=STONE_LO)
        d.rectangle([1, y0, 62, y0], fill=STONE)
        d.rectangle([1, y0 + 5, 62, y0 + 5], fill=STONE_DK)
        for x in range(7, 62, 11):
            d.rectangle([x, y0 + 1, x, y0 + 4], fill=STONE_DK)
    outline(im)
    return im


# ------------------------------------------------------------------------------
GLYPHS = {       # ラ ー メ ン, top to bottom (ー stands upright in vertical text)
    'ra': ['.#######.', '.........', '#########', '........#', '........#',
           '.......#.', '......#..', '....##...', '..##.....'],
    'bar': ['....#....'] * 7,
    'me': ['......#..', '......#..', '.#...#...', '..##.#...', '....##...',
           '....#.#..', '...#...#.', '..#......', '.#.......'],
    'n': ['.#.......', '..#.....#', '...#....#', '.......#.', '.......#.',
          '......#..', '.....#...', '...##....', '.##......'],
}


def ramen_banner():
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([5, 2, 6, 61], fill=WOOD_LO)                     # the pole
    d.rectangle([5, 2, 5, 61], fill=PLANK)
    d.rectangle([3, 60, 8, 62], fill=STONE_DK); d.rectangle([3, 60, 8, 60], fill=STONE_LO)
    d.rectangle([5, 4, 26, 5], fill=WOOD_LO)                     # the cross arm
    d.rectangle([5, 4, 26, 4], fill=PLANK)
    d.rectangle([9, 6, 26, 59], fill=RED)
    d.rectangle([9, 6, 26, 6], fill=RED_LO)                      # the arm's shadow on the cloth
    d.rectangle([9, 7, 9, 59], fill=RED_HI)
    d.rectangle([25, 7, 26, 59], fill=RED_LO)
    d.rectangle([9, 58, 26, 59], fill=RED_LO)
    for x in range(10, 25):                                      # one dithered row above the hem
        if x % 2:
            d.point((x, 57), fill=RED_LO)
    hl.text(im, 12, 9, 'ラーメン', SNOW_LIT, shadow=RED_INK, vertical=True, pitch=12)
    lying_snow(d, 5, 26, 2, 2, seed=6)
    outline(im)
    return im


# ------------------------------------------------------------------------------
SHIELD = (11, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 11, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2)   # half-widths, top row down


def route_sign():
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([15, 26, 16, 61], fill=STEEL)                    # the post
    d.rectangle([15, 26, 15, 61], fill=STEEL_HI)
    d.rectangle([13, 60, 18, 62], fill=STONE_DK); d.rectangle([13, 60, 18, 60], fill=STONE_LO)
    top = 6
    for i, hw in enumerate(SHIELD):                              # the white rim
        d.rectangle([16 - hw, top + i, 15 + hw, top + i], fill=SNOW_LIT)
    for i, hw in enumerate(SHIELD[2:-2]):                        # the blue field, lit from the left
        y, x0, x1 = top + 2 + i, 16 - hw + 2, 15 + hw - 2
        d.rectangle([x0, y, x1, y], fill=GLASS)
        d.point((x1, y), fill=GLASS_SH); d.point((x1 - 1, y), fill=GLASS_SH)
        d.point((x0, y), fill=GLASS_HI)
    d.rectangle([8, top + 2, 23, top + 2], fill=GLASS_SH)        # the rim's shadow on the field
    hl.text(im, 11, top + 5, '12', SNOW_LIT, shadow=NAVY)
    for i, hw in enumerate(SHIELD):                              # the rim's shaded right side
        if i > 1:
            d.point((15 + hw, top + i), fill=SNOW_EDGE)
    lying_snow(d, 6, 25, top - 2, 2, seed=12)
    outline(im)
    return im


# ------------------------------------------------------------------------------
def road_plain():
    """road-div-horizontal with its lane line painted out: each pixel of the
    line takes the asphalt pixel the same distance above the line's band."""
    src = Image.open('assets/sprites/road-div-horizontal_0_0.png').convert('RGBA')
    top = Image.open('assets/sprites/road-edge-bottom_0_0.png').convert('RGBA')
    px = src.load()
    lum = lambda p: (p[0] * 3 + p[1] * 6 + p[2]) / 10
    base = sorted(lum(px[x, y]) for x in range(64) for y in range(64))[2048]
    out = src.copy(); op = out.load(); tp = top.load()
    for y in range(64):
        for x in range(64):
            if lum(px[x, y]) > base + 24:                        # the pale lane paint
                op[x, y] = tp[x, (y + 20) % 40]
    return out


SPRITES = {      # key: (builder, pixel-double?, tileNames label)
    'sapporo-clock-tower_0_0': (clock_tower, True, 'sapporo-clock-tower'),
    'sapporo-tv-tower_0_0': (tv_tower, True, 'sapporo-tv-tower'),
    'asahikawa-bridge_0_0': (bridge, True, 'asahikawa-bridge'),
    'ramen-banner_0_0': (ramen_banner, True, 'ramen-banner'),
    'route12-sign_0_0': (route_sign, True, 'route12-sign'),
    'road-plain_0_0': (road_plain, False, 'road-plain'),
}


# Sprites that lie flat on the ground but must cover the Water layer: they go on
# Non-Collidables (Y-sorted) with a depth nudge that drops them under everything
# standing, so the player walks ON them (RoomManager reads depthBias).
FLAT = {'asahikawa-bridge_0_0': -200}


# dirt-outside-autotile's and gravel-autotile's grass fringe -> snow bank: the grass
# takes the snow field's own pixel at the same place, so the bank meets the field
# with no seam; its two edge tones become sheet colours (the dirt, the gravel
# pebbles, the shadow and the ink line are kept)
SNOW_FIELD = (131, 175, 111)      # the fringe's grass: becomes the snow field's own pixels
SNOW_FRINGE = {(80, 133, 130): rgb('bfd2db')[:3], (66, 95, 170): rgb('adb2c2')[:3]}
DIRT_ROLES = ('center', 'edge-n', 'edge-s', 'edge-e', 'edge-w',
              'corner-ne', 'corner-nw', 'corner-se', 'corner-sw')


SNOW_FAMILIES = {'dirt-outside-autotile': 'dirt-snow-autotile',     # source family -> snow family
                 'gravel-autotile': 'gravel-snow-autotile'}


def save(im, key):
    """Write assets/sprites/<key>.png unless it holds these pixels already. True if it changed."""
    path = f'assets/sprites/{key}.png'
    if os.path.exists(path):
        old = Image.open(path).convert('RGBA')
        if old.size == im.size and old.tobytes() == im.tobytes():
            return False
    im.save(path)
    return True


def snow_fringe(cfg, src_fam, dst_fam):
    field = Image.open('assets/sprites/snow-autotile_center.png').convert('RGBA').load()
    redrawn = 0
    for role in DIRT_ROLES:
        src, dst = f'{src_fam}_{role}', f'{dst_fam}_{role}'
        im = Image.open(f'assets/sprites/{src}.png').convert('RGBA')
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if (r, g, b) == SNOW_FIELD:
                    px[x, y] = field[x, y][:3] + (a,)
                elif (r, g, b) in SNOW_FRINGE:
                    px[x, y] = SNOW_FRINGE[(r, g, b)] + (a,)
        redrawn += save(im, dst)
        cfg['spriteMetadata'][dst] = dict(cfg['spriteMetadata'][src])
        cfg.setdefault('tileNames', {})[dst] = dst_fam
    print(f'{dst_fam}: {len(DIRT_ROLES)} roles, {redrawn} redrawn')


JOIN_ROAD = ('road-edge-top_0_0', 'road-div-horizontal_0_0', 'road-edge-bottom_0_0')
JOIN_PATH = ('edge-n', 'center', 'edge-s')            # the path, three rows wide, underneath
JOIN_COLS = 4                                         # the cells the asphalt takes to run out


def _noise(x, y, seed):
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 0xffff


def _depth(gx, gy):
    """How far inside the asphalt (gx, gy) of the join is, in px (negative: that far out on the
    path). The road is the top layer and it runs out as a tongue: full width at the west, its
    two sides worn in toward the lane line."""
    width, mid = JOIN_COLS * 64, 96
    side = 0 if gy < mid else 1
    reach = 104 * (1 - (gx / (width - 66)) ** 1.25)       # the tip is a cell short of the end: room for the dust to thin out
    k, f = gx // 24, (gx % 24) / 24                    # a slow wobble, eased between its knots
    reach += ((_noise(k, side, 5) * (1 - f) + _noise(k + 1, side, 5) * f) - 0.5) * 18
    return reach - abs(gy + 0.5 - mid)


BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))   # ordered dither, 16 levels


def _dust(d):
    """(what lies under, how much of it is the worn tone, 0..1) at depth d: the asphalt takes on
    dust over its last 13px, is all dust at its very edge, and the dust thins out over 40px of path."""
    if d > 3:
        return 'road', max(0.0, min(1.0, (16 - d) / 13))
    return 'path', max(0.0, min(1.0, (d + 40) / 43)) ** 1.6


def road_to_path(cfg):
    """road-path-snow_<c>_<r>: the cells where Minami-Odori becomes Route 12's path, JOIN_COLS
    columns by the road's three rows. The PATH is the bottom layer, its three ordinary rows
    (snowy rim top and bottom), already as wide as the road; the ROAD is the top layer and
    simply runs out over it: a tongue of asphalt whose sides wear in toward the lane line
    (_depth). Its edge is not a line: the asphalt is dusted with more and more of the path's
    own rim brown, the worn tone, in an ordered dither (_dust), and the dust then thins out
    over the path, well past the tongue's tip. No colour is new: each pixel is the road tile's, the path tile's, or
    that brown."""
    redrawn = 0
    centre = Image.open('assets/sprites/dirt-snow-autotile_center.png').convert('RGBA')
    edge = Image.open('assets/sprites/dirt-snow-autotile_edge-n.png').convert('RGBA')
    lum = lambda c: c[0] * 3 + c[1] * 6 + c[2]
    body = max(centre.getcolors(4096), key=lambda nc: nc[0])[1]
    inner = set(c for _, c in centre.getcolors(4096))
    worn = max((nc for nc in edge.getcolors(4096) if nc[1][3] and nc[1] not in inner and nc[1][0] > nc[1][2]
                and lum(nc[1]) < lum(body)), key=lambda nc: nc[0])[1]
    for r, (road, role) in enumerate(zip(JOIN_ROAD, JOIN_PATH)):
        rp = Image.open(f'assets/sprites/{road}.png').convert('RGBA').load()
        pp = Image.open(f'assets/sprites/dirt-snow-autotile_{role}.png').convert('RGBA').load()
        for c in range(JOIN_COLS):
            im = Image.new('RGBA', (64, 64))
            px = im.load()
            for y in range(64):
                for x in range(64):
                    gx, gy = c * 64 + x, r * 64 + y
                    d = _depth(gx // 2 * 2, gy // 2 * 2)
                    under, much = _dust(d)
                    here = pp[x, y] if under == 'path' else rp[x, y]
                    rim = under == 'path' and pp[x, y] != body and pp[x, y] not in inner   # the path's snowy rim is never dusted
                    px[x, y] = worn if BAYER[gy // 2 % 4][gx // 2 % 4] < much * 16 and not rim else here
            key = f'road-path-snow_{c}_{r}'
            redrawn += save(im, key)
            cfg['spriteMetadata'][key] = dict(cfg['spriteMetadata'][road])
            cfg.setdefault('tileNames', {})[key] = 'road-path-snow'
    print(f'road-path-snow: {JOIN_COLS * 3} tiles, {redrawn} redrawn')


def main():
    built = {}
    for key, (fn, double, _) in SPRITES.items():
        im = fn()
        if double:
            im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        changed = save(im, key)
        built[key] = im
        print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)'
              + (', redrawn' if changed else ''))

    # register so the game loads them: multi-cell sprites anchor on the centre
    # of their top-left cell (unrounded — a rounded anchor drifts off the grid)
    cfg = json.load(open('config.json'))
    for key, (_, _, label) in SPRITES.items():
        im = built[key]
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        if key in FLAT:
            cfg['spriteMetadata'][key]['depthBias'] = FLAT[key]
        cfg.setdefault('tileNames', {})[key] = label
    for src_fam, dst_fam in SNOW_FAMILIES.items():
        snow_fringe(cfg, src_fam, dst_fam)
    road_to_path(cfg)
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        sheet = Image.new('RGBA', (sum(i.width + 16 for i in built.values()) + 16,
                                   max(i.height for i in built.values()) + 32), rgb('e9eef6'))
        x = 16
        for im in built.values():
            sheet.alpha_composite(im, (x, sheet.height - 16 - im.height)); x += im.width + 16
        sheet.save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
