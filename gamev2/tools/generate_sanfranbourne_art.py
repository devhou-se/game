#!/usr/bin/env python3
"""generate_sanfranbourne_art.py — draw the San Franbourne, airport and plane sprites (issue #218).

San Franbourne is the home city: Melbourne and San Francisco at once. No asset
pack has either, so everything is drawn here the way tools/generate_hokkaido.py
and tools/generate_fukuoka_art.py draw theirs: shaded pixel art in the
GuttyKreum palette, at half size (one drawn pixel = one pixel of a 32px tile)
and pixel-doubled, with a 1px ink outline. No brand marks.

The bridge, the station, the painted ladies, the lane and the two towers (#322)
are in the house look: only colours the GuttyKreum sheets use (the T_ palette),
roofs seen from above, the pack's dark glass with a slanted glare
(generate_sendai_art.pane), gold only as the pack's unlit c6a663, and integer
drawing only, so they come out the same on any Pillow.

The transport, sports, terrain and creature sprites (the cable car to the rock,
and the leaners) are in the house look (docs/generators-and-checks.md, "House
look: GuttyKreum", #328): sheet colours only, roofs seen from above, dark glass
and the palm's fronds by generate_sendai_art's `pane` and `foliage`, lamps unlit
in dim gold. The oval, the pier, the rail and the fog are flat on purpose.

The airport kit and the two flight pictures (#332) are in the house look: sheet
colours, a 172459 silhouette, dark glass, unlit gold; the wall and the carpet are
flat on purpose; plane-sky is the six hours of AirTravel.SKY as flat panels.

The city (tools/generate_sanfranbourne.py places them):
  sfb-clocks-station_0_0   12x7  Flinders Street Station from its corner: the copper
                                 dome over the arch and the clocks ("under the
                                 clocks"), red brick and yellow render, the striped
                                 clock tower (#483)
  sfb-bridge-tower_0_0     6x7   a tower of the red suspension bridge: you walk
                                 between its legs, under the portal beams
  sfb-bridge-cable-{w,e}   1x1   the deck's red rail and suspender cables
  sfb-river_{center,edge-n,edge-s}  the pond water recoloured brown (the river
                                 that flows upside down)
  sfb-rowers_0_0           4x1   a rowing four on the river
  sfb-lady-{a,b,c,d}_0_0   3x5   painted-lady terraces, each a step higher up
                                 the hill than the last
  sfb-mural-{a,b,c}_0_0    3x2   the laneway wall under them: street art
  sfb-coffee_0_0           3x2   ...and a hole-in-the-wall coffee window
  sfb-crates_0_0           1x1   milk-crate seats and a tiny table
  sfb-pyramid_0_0          4x12  the pointy pyramid tower
  sfb-spire_0_0            4x11  the arts-centre spire (see-through lattice)
  sfb-cable-car_0_0        3x2   a cable car
  sfb-tram_0_0             4x2   a green-and-yellow tram
  sfb-rail-h_0_0           1x1   the rails and cable slot they share (Over Floor)
  sfb-oval_0_0             12x7  the sports ground (flat: you walk on it)
  sfb-goalposts_0_0        2x3   four posts
  sfb-oval-lamp-post_0_0   1x5   a light tower (`lamp-post`: DayNight lights it)
  sfb-fog-{a,b}_0_0        5x2   the fog that rolls over the ground (Tops)
  sfb-terminal_0_0         9x5   the airport terminal and its control tower
  sfb-pier_0_0             4x9   the timber pier (flat: you walk on it)
  sfb-sea-lions_0_0        3x2   a raft of sea lions
  sfb-palm_0_0             3x4   a palm
  sfb-rock_0_0             5x3   the island in the bay, with its lighthouse
  sfb-lean-{a,b,c,d}_0_0   1x1   four people standing folded double at the waist
                                 (hoodie, beanie, backpack, cap and a cup)

The airports (tools/generate_airports.py, one template for both):
  airport-wall_0_0 1x2, airport-window_0_0 2x2, airport-gate_0_0 2x2 (the jet
  bridge door), airport-board_0_0 2x2 (the departures board), airport-seats_0_0
  3x1, airport-security_0_0 1x2 (the scanner arch you walk through),
  airport-xray_0_0 3x2, airport-checkin_0_0 3x2, airport-bar_0_0 5x3 (the pub:
  back shelf, counter with taps, stools), airport-trolley_0_0 1x1,
  airport-carpet_0_0 1x1 (floor)

The flight (src/AirTravel.js): plane-interior (the cabin, windows cut through)
and plane-sky (what slides past them: day, cloud, sea, sunset, dusk). Like the
train interiors they are whole pictures, not tiles: spriteMetadata only.

Deterministic and idempotent: rewrites the PNGs in assets/sprites/ and registers
them in config.json (spriteMetadata, tileNames, the two towers in
game.lookUp.sprites). Text is set in the game's own PressStart2P, so no system
font is needed. Needs Pillow.

Run from gamev2/ BEFORE generate_airports.py / generate_sanfranbourne.py:
    python3 tools/generate_sanfranbourne_art.py [--preview out.png]
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

from generate_hokkaido import rgb, canvas, outline, CLEAR, INK, NAVY
from generate_sendai_art import foliage, pane, speck, ground_shade, P_SHADE, LEAF as P_LEAF

C = 32

_font = None


def font():
    global _font
    if _font is None:
        _font = ImageFont.truetype('fonts/PressStart2P-Regular.ttf', 8)
    return _font


def label(d, cx, y, s, fill):
    """Pixel text centred on cx with its top ink row at y."""
    d.fontmode = '1'
    l, t, r, _ = d.textbbox((0, 0), s, font=font())
    d.text((cx - (r - l) // 2 - l, y - t), s, font=font(), fill=fill)


# ------------------------------------------------------------------------------ the city
# The bridge, the station, the painted ladies, the lane and the two towers (#322), in the house look:
# only colours the GuttyKreum sheets use, an ink silhouette, light from the upper left, roofs seen
# from above, the pack's dark glass (generate_sendai_art.pane) and its gold only unlit. Integer
# drawing only (rectangles and points), so the output is the same on any Pillow.
T_STEEL = [rgb(c) for c in ('fafcfd', 'dae2e4', 'a4b0b5', '848295', '575f79', '47485d', '2a2636')]
T_MUSTARD = [rgb(c) for c in ('f3d890', 'e3c587', 'c6a663', 'a7843b', '86624f')]
T_MAROON = [rgb(c) for c in ('aa4d31', '904a37', '5b283b')]
T_COPPER = [rgb(c) for c in ('b1dfdc', '93c297', '508582', '4a6262', '395050')]
T_SLATE = [rgb(c) for c in ('698592', '5b6c79', '444f5e')]
T_STONE = [rgb(c) for c in ('78768a', '5f6177', '47485d')]
T_ORANGE = [rgb(c) for c in ('db785c', 'c66347', 'aa4d31', '8a3a22')]
T_WOOD = [rgb(c) for c in ('be9e8c', 'bb8971', '86624f', '7f513b', '594b45')]
T_CREAM = [rgb(c) for c in ('e4cecc', 'be9e8c', '8e7366')]
T_GLASS, T_GLASS_LO, T_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
T_BLUE = [rgb(c) for c in ('bbe9ff', '8ec2fa', '7db9fa', '588cc6', '425faa', '314b8e')]
T_PINK = [rgb(c) for c in ('ffe2e0', 'ff9b92', 'e78d7b', 'bb6479')]
T_SKIN, T_SKIN_LO = rgb('ffe2e0'), rgb('d7b6ab')
T_RED = [rgb(c) for c in ('e78d7b', 'd16b56', 'aa4d31')]
T_PURPLE = [rgb(c) for c in ('8f72b6', '3c396d')]
T_TEAL = [rgb(c) for c in ('508582', '3f827f', '395050')]
T_SAGE = [rgb(c) for c in ('6c8e7f', '506b6b')]
T_SHADE = rgb('2a3151', 90)


def R(d, x0, y0, x1, y1, c):
    if x0 <= x1 and y0 <= y1:            # an empty span draws nothing
        d.rectangle([x0, y0, x1, y1], fill=c)


def seg(d, x0, y0, x1, y1, c, w=1):
    """A slanted line a point at a time, w px wide along x."""
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = x0 + ((x1 - x0) * i * 2 + n) // (2 * n) if x1 >= x0 else x0 - ((x0 - x1) * i * 2 + n) // (2 * n)
        y = y0 + ((y1 - y0) * i * 2 + n) // (2 * n) if y1 >= y0 else y0 - ((y0 - y1) * i * 2 + n) // (2 * n)
        d.rectangle([x, y, x + w - 1, y], fill=c)


def arc_w(rx, ry, t):
    """The half-width of an ellipse t rows from its centre line."""
    t = min(abs(t), ry)
    return math.isqrt(rx * rx * (ry * ry - t * t)) // ry


def orb(d, cx, cy, r, c):
    """A disc, row by row."""
    for t in range(-r, r + 1):
        w = min(r, math.isqrt(r * r - t * t + r))
        R(d, cx - w, cy + t, cx + w, cy + t, c)


def cast(im, boxes):
    """The ground shade, on the pixels of each box still clear (after the outline)."""
    px = im.load()
    for x0, y0, x1, y1 in boxes:
        for y in range(max(0, y0), min(im.height - 1, y1) + 1):
            for x in range(max(0, x0), min(im.width - 1, x1) + 1):
                if px[x, y][3] == 0:
                    px[x, y] = T_SHADE


def pixmap(d, x0, y0, rows, colours):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in colours:
                d.point((x0 + i, y0 + j), fill=colours[ch])


def courses(d, x0, y0, x1, y1, base, joint, hi=None, ch=6, cw=12):
    """Coursed brick or stone: a joint row at the foot of each full course, perpends every cw,
    shifted half a block on odd courses; with `hi`, a lit point right of each perpend on top."""
    R(d, x0, y0, x1, y1, base)
    for k, top in enumerate(range(y0, y1 + 1, ch)):
        foot = top + ch - 1
        if foot <= y1:
            R(d, x0, foot, x1, foot, joint)
        for x in range(x0 + cw - 1 - (cw // 2 if k % 2 else 0), x1 + 1, cw):
            R(d, x, top, x, min(foot - 1, y1), joint)
            if hi and x + 1 <= x1:
                d.point((x + 1, top), fill=hi)


def arch_pane(d, x0, y0, x1, y1, surround, step=7):
    """The pack's window with a round head."""
    pane(d, x0, y0, x1, y1, step)
    for k, n in enumerate((3, 2, 1)):
        R(d, x0, y0 + k, x0 + n - 1, y0 + k, surround)
        R(d, x1 - n + 1, y0 + k, x1, y0 + k, surround)


def render(d, x0, y0, x1, y1, ch=6):
    """Banded render: the base, a channel row every ch rows and a lit row under each (no perpends)."""
    R(d, x0, y0, x1, y1, T_MUSTARD[1])
    for y in range(y0 + ch - 1, y1, ch):
        R(d, x0, y, x1, y, T_MUSTARD[2])
        R(d, x0, y + 1, x1, y + 1, T_MUSTARD[0])


TINY = {
    'F': ('111', '100', '110', '100', '100'), 'L': ('100', '100', '100', '100', '111'),
    'I': ('111', '010', '010', '010', '111'), 'N': ('110', '101', '101', '101', '101'),
    'D': ('110', '101', '101', '101', '110'), 'E': ('111', '100', '110', '100', '111'),
    'R': ('110', '101', '110', '101', '101'), 'S': ('111', '100', '111', '001', '111'),
    'T': ('111', '010', '010', '010', '010'), ' ': ('000',) * 5,
}


def tiny(d, x, y, word, fill):
    """3x5 capitals a pixel apart, the top row at y."""
    for ch in word:
        pixmap(d, x, y, TINY[ch], {'1': fill})
        x += 4


def shade(im, x0, y0, x1, y1):
    """One tone down on every ramp: the shade a taller neighbour casts."""
    S = T_STEEL
    down = {T_SLATE[1]: T_COPPER[4]}
    for ramp in (T_MUSTARD, T_MAROON, T_COPPER, S[:5] + [S[6]]):
        down.update(zip(ramp, ramp[1:]))
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = down.get(px[x, y], px[x, y])


def clocks_station():
    """Flinders Street Station from the corner of Swanston Street (#483): the entrance with the copper dome
    in the middle, a brick bay with a small dome either side, the ranges of red brick and yellow render,
    and the striped clock tower at the east end."""
    im, d = canvas(12, 7)                # 384 x 224
    S, M, MA, CO, SL = T_STEEL, T_MUSTARD, T_MAROON, T_COPPER, T_SLATE[1]
    DARK = S[6]

    def wall(x0, y0, x1, y1, ch=6):      # banded render, lit on the west, shaded on the east
        render(d, x0, y0, x1, y1, ch)
        R(d, x0, y0, x0, y1, M[0]); R(d, x1 - 1, y0, x1, y1, M[3])

    def brick(x0, y0, x1, y1):
        courses(d, x0, y0, x1, y1, MA[0], MA[1], ch=4, cw=8)

    def plinth(x0, x1, y0=206, y1=213):
        R(d, x0, y0, x1, y1, S[2]); R(d, x0, y0, x1, y0, S[1]); R(d, x0, y1, x1, y1, S[4])
        for x in range(x0 + 7, x1, 8):
            R(d, x, y0 + 1, x, y1 - 1, S[3])

    def round_head(x0, y0, x1, c, n=(3, 2, 1)):
        for k, w in enumerate(n):
            R(d, x0, y0 + k, x0 + w - 1, y0 + k, c); R(d, x1 - w + 1, y0 + k, x1, y0 + k, c)

    def copper_dome(cx, y_base, rx, ry, ribs):
        """A half dome on the line y_base, centred between cx - 1 and cx, lit from the west, ribbed."""
        for y in range(y_base - ry, y_base + 1):
            w = arc_w(rx, ry, y_base - y)
            if w == 0:
                continue
            for x in range(cx - w, cx + w):
                r = (2 * x - 2 * cx + 1) * 50 // w
                c = CO[2] if r < -92 else CO[1] if r < -30 else CO[2] if r < 25 else CO[3] if r < 75 else CO[4]
                d.point((x, y), fill=c)
            for f in ribs:
                x = cx - 1 + (f > 0) + (w * abs(f) // 100) * (1 if f > 0 else -1)
                d.point((x, y), fill=CO[3] if f < -30 else CO[4])

    # ---- the ranges: west x 4..95, east x 288..329, a stub x 370..379 beyond the tower
    ranges = ((4, 95, (4, 26, 48, 70, 92)), (288, 329, (288, 308, 326)), (370, 379, (376,)))
    for x0, x1, piers in ranges:
        for y in range(96, 108):         # the roof seen from above, hipped at the west end
            a = x0 + (max(0, 103 - y) if x0 == 4 else 0)
            R(d, a, y, x1, y, SL)
            if y >= 99:
                for x in range(x0 + 5, x1, 6):
                    if x > a:
                        d.point((x, y), fill=CO[4])
        R(d, x0 + (7 if x0 == 4 else 0), 96, x1, 96, S[2]); R(d, x0 + (6 if x0 == 4 else 0), 97, x1, 97, S[3])
        R(d, x0, 108, x1, 113, M[1]); R(d, x0, 108, x1, 108, M[0]); R(d, x0, 112, x1, 113, M[2])
        R(d, x0, 114, x1, 114, M[0]); R(d, x0, 115, x1, 115, M[1])        # the cornice
        for x in range(x0, x1 + 1):
            d.point((x, 116), fill=M[3] if x % 2 else M[1])
        R(d, x0, 117, x1, 117, M[3]); R(d, x0, 118, x1, 118, MA[2])
        brick(x0, 119, x1, 147)
        R(d, x0, 148, x1, 148, M[0]); R(d, x0, 149, x1, 150, M[1]); R(d, x0, 151, x1, 151, M[3])
        R(d, x0, 152, x1, 152, MA[2])
        brick(x0, 153, x1, 175)
        bays = [(p + 4, q - 1) for p, q in zip(piers, piers[1:])]
        for p in piers:
            if p + 3 <= x1:
                d.point((p + 1, 106), fill=M[0]); d.point((p + 2, 106), fill=M[1])   # a ball on the parapet
                d.point((p + 1, 107), fill=M[1]); d.point((p + 2, 107), fill=M[3])
                wall(p, 119, p + 3, 175)
                wall(p, 190, p + 3, 209)
        for b0, b1 in bays:
            x = b0 + (b1 - b0 + 1 - 12) // 2
            R(d, x - 1, 121, x + 12, 144, M[0]); R(d, x + 12, 121, x + 12, 144, M[2])   # the arched top window
            round_head(x - 1, 121, x + 12, MA[0])
            arch_pane(d, x, 122, x + 11, 144, M[0])
            R(d, x - 2, 145, x + 13, 145, M[0]); R(d, x - 2, 146, x + 13, 146, M[3])
            R(d, x - 1, 153, x + 12, 153, M[0]); R(d, x - 1, 154, x + 12, 154, M[2])    # the square one
            pane(d, x, 155, x + 11, 172, 7)
            R(d, x - 1, 173, x + 12, 173, M[0]); R(d, x - 1, 174, x + 12, 174, M[3])
            pane(d, b0, 190, b1, 205, 7)                    # a shopfront under the verandah
            R(d, b0, 206, b1, 209, S[4]); R(d, b0, 206, b1, 206, S[3])
        if x0 == 370:
            R(d, 370, 190, 375, 209, MA[1])
        # the street verandah seen from above, its fascia, then the plinth
        R(d, x0, 176, x1, 186, S[2]); R(d, x0, 176, x1, 176, S[1])
        for x in range(x0 + 3, x1 + 1, 4):
            R(d, x, 177, x, 186, S[3])
        R(d, x0, 187, x1, 188, M[1]); R(d, x0, 189, x1, 189, M[2])
        plinth(x0, x1, 210, 213)

    # ---- the clock tower, x 330..369: red and yellow stripes, the dial, a belfry under a dark dome
    R(d, 349, 2, 350, 9, M[2]); d.point((349, 2), fill=M[0])
    R(d, 348, 7, 351, 9, M[2]); d.point((348, 7), fill=M[0])
    for y in range(10, 26):
        w = arc_w(12, 15, 25 - y)
        if w == 0:
            continue
        R(d, 350 - w, y, 349 + w, y, CO[4])
        R(d, 350 - w, y, 350 - w + (2 * w) // 3 - 1, y, CO[3])
        d.point((349 + w, y), fill=DARK)
    R(d, 335, 26, 364, 26, CO[3])
    wall(337, 27, 362, 50)
    R(d, 337, 27, 362, 27, M[0]); R(d, 337, 28, 362, 28, M[3])
    for x in (341, 356):                 # pilasters
        R(d, x, 29, x + 1, 50, M[0]); R(d, x + 2, 29, x + 2, 50, M[2])
    R(d, 346, 31, 353, 45, DARK); round_head(346, 31, 353, M[1])
    wall(332, 51, 367, 66)
    for y in range(51, 57):              # its small pediment
        w = 2 + (y - 51) * 2
        R(d, 350 - w, y, 349 + w, y, M[1]); d.point((350 - w, y), fill=M[0]); d.point((349 + w, y), fill=M[3])
    for x in (338, 347, 356):
        pane(d, x, 58, x + 5, 64, 5)
    R(d, 332, 65, 367, 65, M[0])
    for x in range(332, 368):
        d.point((x, 66), fill=M[1] if x % 2 else M[3])
    for x0 in (330, 362):                # the corner turrets
        wall(x0, 50, x0 + 7, 57)
        for y in range(46, 50):
            w = arc_w(4, 4, 50 - y)
            R(d, x0 + 4 - w, y, x0 + 3 + w, y, M[1]); d.point((x0 + 4 - w, y), fill=M[0])
            d.point((x0 + 3 + w, y), fill=M[3])
        R(d, x0 + 3, 44, x0 + 4, 45, M[2])
    R(d, 328, 67, 371, 67, M[0]); R(d, 328, 68, 371, 69, M[1]); R(d, 328, 70, 371, 70, M[3])
    R(d, 330, 71, 369, 71, M[4])
    wall(330, 72, 369, 104)
    R(d, 330, 72, 369, 72, M[4])
    orb(d, 349, 88, 13, M[3]); orb(d, 349, 88, 12, INK); orb(d, 349, 88, 11, S[0])
    for t in range(-11, 12):
        for s in range(-11, 12):
            if s + t > 9 and s * s + t * t <= 121 + 11:
                d.point((349 + s, 88 + t), fill=S[1])
    for dx, dy in ((0, -9), (4, -8), (8, -4), (9, 0), (8, 4), (4, 8), (0, 9), (-4, 8), (-8, 4), (-9, 0),
                   (-8, -4), (-4, -8)):
        d.point((349 + dx, 88 + dy), fill=INK)
    seg(d, 349, 88, 349, 80, INK); seg(d, 349, 88, 355, 91, INK)
    for y in range(105, 182):            # the stripes
        k = (y - 105) % 10
        c = (MA[1] if k == 5 else MA[0]) if k < 6 else (M[0] if k == 6 else M[1])
        R(d, 330, y, 369, y, c)
        if k >= 6:
            d.point((330, y), fill=M[0])
    for x in (338, 345, 352, 359):
        R(d, x, 110, x + 2, 117, DARK); d.point((x, 110), fill=MA[0]); d.point((x + 2, 110), fill=MA[0])
    R(d, 348, 150, 351, 160, DARK); round_head(348, 150, 351, MA[0], (1,))
    shade(im, 367, 105, 369, 181)
    wall(330, 182, 369, 205)
    R(d, 341, 184, 358, 205, M[1]); round_head(341, 184, 358, M[1])
    arch_pane(d, 343, 186, 356, 205, M[1])
    plinth(330, 369)
    shade(im, 370, 96, 372, 213)         # the tower's shade on the stub

    # ---- the flank bays either side of the entrance: brick between render quoins, a small dome
    for ox in (0, 156):
        cx = 114 + ox
        copper_dome(cx, 89, 15, 15, (-67, -34, 0, 34, 67))
        R(d, cx - 1, 68, cx, 73, M[2]); d.point((cx - 1, 68), fill=M[0])
        R(d, 96 + ox, 90, 131 + ox, 97, M[1]); R(d, 96 + ox, 90, 131 + ox, 90, M[0])
        for x in range(96 + ox, 132 + ox):
            R(d, x, 91, x, 95, M[1] if x % 2 else M[3])
        R(d, 96 + ox, 96, 131 + ox, 96, M[1]); R(d, 96 + ox, 97, 131 + ox, 97, M[3])
        for p in (96 + ox, 127 + ox):    # the pedestals and their balls
            R(d, p, 90, p + 4, 97, M[1]); R(d, p, 90, p, 97, M[0]); R(d, p + 4, 90, p + 4, 97, M[3])
            R(d, p + 1, 88, p + 3, 89, M[1]); d.point((p + 1, 88), fill=M[0]); d.point((p + 3, 89), fill=M[3])
        brick(100 + ox, 104, 127 + ox, 205)
        wall(96 + ox, 104, 99 + ox, 205); wall(128 + ox, 104, 131 + ox, 205)
        R(d, 96 + ox, 104, 131 + ox, 104, MA[2])
        R(d, 104 + ox, 106, 123 + ox, 142, M[1])          # the big arched window
        R(d, 104 + ox, 106, 104 + ox, 142, M[0]); R(d, 122 + ox, 106, 123 + ox, 142, M[2])
        R(d, 104 + ox, 106, 123 + ox, 106, M[0])
        round_head(104 + ox, 106, 123 + ox, MA[0])
        arch_pane(d, 107 + ox, 109, 120 + ox, 141, M[1])
        R(d, 113 + ox, 112, 114 + ox, 141, M[1]); R(d, 107 + ox, 125, 120 + ox, 125, M[1])
        R(d, 112 + ox, 105, 115 + ox, 109, M[0]); R(d, 115 + ox, 105, 115 + ox, 109, M[2])
        R(d, 102 + ox, 143, 125 + ox, 143, M[0])
        R(d, 96 + ox, 144, 131 + ox, 144, M[0]); R(d, 96 + ox, 145, 131 + ox, 147, M[1])
        R(d, 96 + ox, 148, 131 + ox, 148, M[3]); R(d, 96 + ox, 149, 131 + ox, 149, MA[2])
        R(d, 103 + ox, 151, 124 + ox, 151, M[0]); R(d, 103 + ox, 152, 124 + ox, 152, M[2])
        R(d, 104 + ox, 153, 123 + ox, 176, M[1])          # three lights between render mullions
        for x in (106, 112, 118):
            pane(d, x + ox, 153, x + 3 + ox, 176, 5)
        R(d, 103 + ox, 177, 124 + ox, 177, M[0])
        R(d, 96 + ox, 178, 131 + ox, 178, M[0]); R(d, 96 + ox, 179, 131 + ox, 181, M[1])
        R(d, 96 + ox, 182, 131 + ox, 182, M[3]); R(d, 96 + ox, 183, 131 + ox, 183, M[4])
        wall(96 + ox, 184, 131 + ox, 205)
        R(d, 105 + ox, 185, 122 + ox, 205, M[1]); round_head(105 + ox, 185, 122 + ox, M[1])
        arch_pane(d, 107 + ox, 186, 120 + ox, 205, M[1])
        plinth(96 + ox, 131 + ox)
    shade(im, 288, 108, 290, 213)        # the east bay's shade on the east range

    # ---- the entrance pavilion, x 132..251: the big dome and its ring
    R(d, 191, 0, 192, 7, M[2]); d.point((191, 0), fill=M[0])
    R(d, 188, 8, 195, 9, CO[3]); R(d, 188, 8, 195, 8, CO[2])
    R(d, 186, 10, 197, 11, CO[2]); R(d, 186, 10, 186, 11, CO[1]); R(d, 196, 10, 197, 11, CO[4])
    R(d, 187, 12, 196, 19, CO[2]); R(d, 187, 12, 187, 19, CO[1]); R(d, 195, 12, 196, 19, CO[4])
    R(d, 190, 13, 193, 17, DARK)
    R(d, 185, 20, 198, 21, CO[4]); R(d, 185, 20, 198, 20, CO[2])
    copper_dome(192, 63, 46, 42, (-97, -90, -78, -62, -43, -22, 0, 22, 43, 62, 78, 90, 97))
    for y in range(30, 45):              # a glint on the lit side
        w = arc_w(46, 42, 63 - y)
        d.point((192 - w * 55 // 100, y), fill=CO[0])
    orb(d, 192, 46, 5, CO[4]); orb(d, 192, 46, 3, T_GLASS)
    R(d, 190, 43, 194, 43, T_GLASS_LO); d.point((190, 45), fill=T_GLARE)
    R(d, 187, 40, 197, 40, CO[2])
    R(d, 142, 64, 241, 69, CO[4]); R(d, 142, 64, 241, 64, CO[2])
    for x in range(144, 241, 4):
        d.point((x, 66), fill=CO[1])
    # the drum behind the pediment, and a render cupola on each pier
    wall(142, 70, 241, 97)
    R(d, 142, 70, 241, 70, M[4])
    for x0 in (132, 234):
        wall(x0, 82, x0 + 17, 96)
        for y in range(75, 82):
            w = arc_w(8, 7, 82 - y)
            R(d, x0 + 9 - w, y, x0 + 8 + w, y, M[1])
            R(d, x0 + 9 - w, y, x0 + 6, y, M[0]); R(d, x0 + 7 + w, y, x0 + 8 + w, y, M[3])
        R(d, x0 + 8, 72, x0 + 9, 74, M[2]); d.point((x0 + 8, 72), fill=M[0])
    # the pediment and its clock
    for x in range(132, 252):
        top = 72 + (x - 192 if x >= 192 else 191 - x) * 25 // 60
        for y in range(top, 98):
            k = y - top
            if k < 3:
                c = M[0] if x <= 191 else M[1] if k < 2 else M[3]
            elif k == 3:
                c = M[3] if x % 2 else M[2]
            else:
                c = M[1]
            d.point((x, y), fill=c)
    for c in (191, 192):
        orb(d, c, 87, 8, M[2])
    for c in (191, 192):
        orb(d, c, 87, 5, S[0])
    R(d, 191, 82, 192, 82, INK); R(d, 191, 92, 192, 92, INK); d.point((186, 87), fill=INK); d.point((197, 87), fill=INK)
    R(d, 191, 84, 191, 87, INK); R(d, 192, 87, 194, 87, INK)
    # the main cornice over the bays and the pavilion
    for x0, x1, y0 in ((94, 289, 98), (130, 253, 97)):
        R(d, x0, y0, x1, y0, M[0]); R(d, x0, y0 + 1, x1, 102, M[1])
        for x in range(x0, x1 + 1):
            d.point((x, y0 + 2), fill=M[3] if x % 2 else M[1])
        R(d, x0, 103, x1, 103, M[3])
    # the wall: banded render, the loggia of five windows, the frieze
    wall(132, 104, 251, 205)
    R(d, 132, 104, 251, 104, M[4])
    for k in range(6):
        x = 150 + k * 16
        R(d, x, 105, x + 3, 119, S[4]); R(d, x, 105, x, 119, S[3])
        R(d, x, 105, x + 3, 106, S[2]); R(d, x, 118, x + 3, 119, S[2])
        if k < 5:
            R(d, x + 4, 105, x + 15, 105, M[3])
            pane(d, x + 4, 106, x + 15, 119, 7)
    R(d, 148, 120, 235, 120, M[0]); R(d, 148, 121, 235, 121, M[3])
    R(d, 133, 122, 249, 127, M[1]); R(d, 133, 124, 249, 124, M[2])
    # the arch: render voussoirs round a fanlight of upright mullions
    for y in range(128, 172):
        w = arc_w(40, 43, 171 - y)
        if w:
            R(d, 192 - w, y, 191, y, M[0]); R(d, 192, y, 191 + w, y, M[1])
    for dx, dy in ((42, 11), (38, 22), (31, 31), (22, 38), (11, 42)):
        for sx in (-1, 1):
            n = max(dx, dy)
            for i in range(n + 1):
                x = (191 if sx < 0 else 192) + sx * (dx * i // n)
                y = 171 - dy * i // n
                wo = arc_w(40, 43, 171 - y)
                if 192 - wo <= x <= 191 + wo:
                    d.point((x, y), fill=M[2])
    R(d, 189, 127, 194, 137, M[0]); R(d, 193, 127, 194, 137, M[2]); R(d, 189, 127, 194, 127, M[0])
    glass = set()
    for y in range(136, 163):
        w = arc_w(32, 35, 171 - y)
        for x in range(192 - w, 192 + w):
            c = T_GLARE if (x + y) % 7 == 0 else T_GLASS
            if (x, y - 1) not in glass:
                c = T_GLASS_LO
            if x in (191, 192) or (x > 192 and (x - 192) % 8 == 0) or (x < 191 and (191 - x) % 8 == 0) or y == 150:
                c = M[1]
            d.point((x, y), fill=c); glass.add((x, y))
    # the name and THE CLOCKS
    R(d, 160, 163, 223, 170, CO[4]); R(d, 160, 163, 223, 163, CO[2]); R(d, 160, 170, 223, 170, INK)
    tiny(d, 170, 164, 'FLINDERS ST', M[2])
    R(d, 160, 171, 223, 180, CO[4]); R(d, 160, 181, 223, 181, INK)
    for i in range(9):
        cx = 165 + i * 6 + (i // 3) * 2
        orb(d, cx, 174, 2, S[0])
        d.point((cx, 174), fill=INK)
        d.point(((cx + 1, 174), (cx, 173), (cx - 1, 174))[i % 3], fill=INK)
        R(d, cx - 1, 178, cx + 1, 180, M[2]); R(d, cx - 1, 178, cx + 1, 179, M[0])
    # the open entrance up its steps
    R(d, 163, 182, 220, 213, DARK); R(d, 163, 182, 220, 183, INK)
    for x in (177, 205):
        R(d, x, 184, x + 1, 207, T_GLASS)
    R(d, 163, 209, 220, 209, S[4]); R(d, 163, 212, 220, 212, S[4])
    R(d, 158, 182, 162, 205, M[1]); R(d, 158, 182, 158, 205, M[0])
    R(d, 221, 182, 225, 205, M[1]); R(d, 221, 182, 221, 205, M[3]); R(d, 225, 182, 225, 205, M[3])
    plinth(132, 162); plinth(221, 251)
    R(d, 4, 214, 379, 221, S[3]); R(d, 4, 214, 379, 214, S[2]); R(d, 4, 220, 379, 221, S[4])
    R(d, 154, 214, 229, 217, S[2]); R(d, 154, 214, 229, 214, S[1]); R(d, 154, 217, 229, 217, S[3])
    R(d, 150, 218, 233, 221, S[2]); R(d, 150, 218, 233, 218, S[1]); R(d, 150, 221, 233, 221, S[3])
    outline(im)
    cast(im, [(3, 223, 380, 223)])
    return im


def bridge_tower():
    im, d = canvas(6, 7)                 # 192 x 224: legs in the outer cells, the deck between
    O, S = T_ORANGE, T_STEEL
    tiers = ((6, 6), (30, 4), (84, 2), (150, 0))

    def inset_at(y):
        return [i for y0, i in tiers if y0 <= y][-1]

    for x0 in (5, 167):
        # a leg, stepping in as it rises (art deco), lit from the west
        for y0, inset in tiers:
            a, b = x0 + inset, x0 + 19 - inset
            R(d, a, y0, b, 213, O[1])
            R(d, a, y0, a, 213, O[0]); R(d, a, y0, b, y0, O[0])
            R(d, b - 2, y0 + 1, b, 213, O[2])
        R(d, x0 + 8, 34, x0 + 11, 209, O[2]); R(d, x0 + 8, 34, x0 + 8, 209, O[3])
        for y in range(40, 210, 12):
            d.point((x0 + 10, y), fill=O[0])
            j = y + 6
            if j >= 84 and j <= 209:
                i = inset_at(j)
                R(d, x0 + i + 1, j, x0 + 7, j, O[2]); R(d, x0 + 12, j, x0 + 16 - i, j, O[3])
        R(d, x0 + 6, 3, x0 + 13, 5, O[1]); R(d, x0 + 6, 3, x0 + 13, 3, O[0])
        R(d, x0 - 3, 214, x0 + 22, 221, S[2]); R(d, x0 - 3, 214, x0 + 22, 214, S[1])
        R(d, x0 - 3, 220, x0 + 22, 221, S[3])
    # the portal beams: three, the lowest well clear of a walker's head
    for y0, h in ((14, 12), (56, 10), (98, 12)):
        R(d, 17, y0, 174, y0 + h, O[1]); R(d, 17, y0, 174, y0, O[0])
        R(d, 17, y0 + h - 1, 174, y0 + h, O[2])
        for x in range(26, 160, 16):
            R(d, x, y0 + 2, x + 11, y0 + h - 3, O[2])
            R(d, x, y0 + 2, x + 11, y0 + 2, O[3]); R(d, x, y0 + 2, x, y0 + h - 3, O[3])
            R(d, x + 2, y0 + 4, x + 10, y0 + h - 4, O[1]); R(d, x + 2, y0 + h - 4, x + 10, y0 + h - 4, O[0])
        for x0 in (5, 167):
            i = inset_at(y0 + h + 1)
            R(d, x0 + i, y0 + h + 1, x0 + 19 - i, y0 + h + 1, O[3])
    # the main cables, sweeping down and away from the tower tops
    for x0, dx in ((10, -1), (181, 1)):
        for i in range(2):
            pts = [(x0 + dx * t, 6 + i * 3 + t * t * 26 // 81) for t in range(11)]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                seg(d, xa, ya, xb, yb, O[1] if i == 0 else O[2])
                seg(d, xa, ya + 1, xb, yb + 1, O[2] if i == 0 else O[3])
    outline(im)
    cast(im, [(2, 223, 27, 223), (164, 223, 189, 223)])
    return im


def bridge_cable(side):
    """One cell of the deck's edge: a red rail on the outer side, with the
    suspender cables rising from it. Flat by function: it tiles down the deck."""
    im, d = canvas(1, 1)
    O, S = T_ORANGE, T_STEEL
    x = 2 if side == 'w' else 27
    R(d, x - 1, 0, x - 1, 31, INK); R(d, x + 3, 0, x + 3, 31, INK)
    R(d, x, 0, x, 31, O[0]); R(d, x + 1, 0, x + 1, 31, O[1]); R(d, x + 2, 0, x + 2, 31, O[2])
    for y in (4, 20):
        R(d, x - 1, y - 1, x + 3, y - 1, INK); R(d, x - 1, y + 4, x + 3, y + 4, INK)
        R(d, x - 1, y, x + 3, y + 3, O[1]); R(d, x - 1, y, x + 3, y, O[0]); R(d, x - 1, y + 3, x + 3, y + 3, O[3])
        d.point((x, y + 1), fill=S[1]); d.point((x + 2, y + 2), fill=S[1])
    for k in range(4):                   # the rail's shadow on the deck, east of it
        for y in range(32):
            if x + 4 + k <= 31 and (k < 3 or y % 2 == 0):
                d.point((x + 4 + k, y), fill=T_SHADE)
    return im


def river_tiles():
    """pond-autotile_{center,edge-n,edge-s} with the water turned brown."""
    out = {}
    for role in ('center', 'edge-n', 'edge-s'):
        im = Image.open(f'assets/sprites/pond-autotile_{role}.png').convert('RGBA')
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a and b > r + 24 and b > g:          # water, not the rock rim
                    lum = (r * 3 + g * 6 + b) / 10 / 255.0
                    px[x, y] = (int(70 + 150 * lum), int(52 + 112 * lum), int(34 + 70 * lum), a)
        out[f'sfb-river_{role}'] = im
    return out


def rowers():
    im, d = canvas(4, 1)                 # 128 x 32
    S = T_STEEL
    for y, (x0, x1) in zip(range(14, 21), ((18, 110), (12, 116), (8, 120), (6, 123), (8, 120), (12, 116), (18, 110))):
        R(d, x0, y, x1, y, S[0] if y < 16 else S[1] if y < 19 else S[2])
    R(d, 20, 16, 108, 16, S[3]); R(d, 20, 17, 108, 17, S[4])
    for i, x in enumerate((30, 50, 70, 90)):
        up = i % 2
        ey = 2 if up else 28
        seg(d, x + 3, 13, x - 8, ey, T_WOOD[1]); seg(d, x + 4, 13, x - 7, ey, T_WOOD[4])
        by = 0 if up else 27
        R(d, x - 12, by, x - 8, by + 2, T_RED[1]); R(d, x - 12, by, x - 8, by, T_RED[0])
        R(d, x - 12, by + 2, x - 8, by + 2, T_RED[2])
        hi, base, lo = (T_MUSTARD[0], T_MUSTARD[2], T_MUSTARD[3]) if i % 2 == 0 else (T_BLUE[4], T_BLUE[5], NAVY)
        R(d, x, 9, x + 5, 15, base); R(d, x, 9, x, 15, hi); R(d, x, 9, x + 5, 9, hi); R(d, x + 5, 10, x + 5, 15, lo)
        R(d, x + 1, 5, x + 4, 8, T_SKIN); R(d, x + 4, 5, x + 4, 8, T_SKIN_LO); R(d, x + 1, 5, x + 4, 5, T_WOOD[4])
    d.point((1, 17), fill=S[0]); d.point((3, 16), fill=S[1])
    outline(im)
    return im


LADIES = {      # body hi, body, board line, deep shade, trim, trim lit, door, door shade
    'a': ('bbe9ff', '8ec2fa', '588cc6', '425faa', '172459', '314b8e', 'aa4d31', '8a3a22'),
    'b': ('fafcfd', 'f3d890', 'e3c587', 'c6a663', '904a37', 'aa4d31', '508582', '395050'),
    'c': ('ffe2e0', 'ff9b92', 'e78d7b', 'bb6479', '3c396d', '8f72b6', '172459', '0a1627'),
    'd': ('b1dfdc', '93c297', '6c8e7f', '508582', '395050', '506b6b', '904a37', '5b283b'),
}


def lady(kind, step):
    """A painted lady. `step` px of brick footing lift it: the row climbs the hill."""
    hi, body, board, deep, trim, trim_hi, door, door_lo = (rgb(c) for c in LADIES[kind])
    S, SL, MA = T_STEEL, T_SLATE, T_MAROON
    im, d = canvas(3, 5)                 # 96 x 160
    base = 157 - step
    courses(d, 4, base, 91, 157, MA[1], MA[2], None, 4, 8)
    if step:
        R(d, 4, base, 91, base, MA[0])
    # the wall: weatherboards, lit on the west, the eave's shadow under the cornice
    R(d, 6, 62, 89, base - 1, body)
    for y in range(72, base, 5):
        R(d, 6, y, 89, y, board)
    R(d, 6, 67, 89, 68, deep)
    R(d, 6, 69, 7, base - 1, hi); R(d, 87, 69, 89, base - 1, board); R(d, 89, 69, 89, base - 1, deep)
    # the roof seen from above: two shingled planes behind a gable
    for x in range(2, 94):
        west = x <= 47
        dx = 47 - x if west else x - 48
        yg = 20 + dx
        lit, dark = (SL[0], SL[1]) if west else (SL[1], SL[2])
        for y in range(yg - 12, yg):
            k = y - (yg - 12)
            joint = k % 4 == 3 or (x + (0 if (k // 4) % 2 else 2)) % 4 == 0
            d.point((x, y), fill=dark if joint else lit)
        d.point((x, yg - 12), fill=S[2] if west else SL[1])
        for y in range(yg, 62):
            k = y - 22
            o = 2 if (k // 4) % 2 else 0
            scale = (k % 4 == 3 and (x + o) % 4 != 1) or (k % 4 == 2 and (x + o) % 4 == 1)
            d.point((x, y), fill=board if scale else body)
        for k, c in enumerate((S[0], S[0], S[0], trim, deep)):
            if yg + k < 62:
                d.point((x, yg + k), fill=c)
    R(d, 47, 8, 47, 22, S[0]); R(d, 48, 8, 48, 22, S[2])
    R(d, 47, 3, 48, 7, T_MUSTARD[2]); d.point((47, 3), fill=T_MUSTARD[0])
    courses(d, 66, 22, 73, 37, MA[1], MA[2], None, 4, 4)            # the stack
    R(d, 66, 22, 66, 37, MA[0]); R(d, 73, 22, 73, 37, MA[2])
    R(d, 65, 20, 74, 20, S[1]); R(d, 65, 21, 74, 21, S[2]); R(d, 65, 22, 74, 22, S[3])
    # the sunburst in the gable
    for y in range(51, 61):
        w = arc_w(11, 10, 60 - y)
        R(d, 48 - w, y, 47 + w, y, S[0])
    for ox, dx, dy in ((47, -9, -2), (47, -7, -6), (47, -3, -8), (48, 3, -8), (48, 7, -6), (48, 9, -2)):
        seg(d, ox, 60, ox + dx, 60 + dy, trim_hi)
    R(d, 46, 58, 49, 60, trim)
    # the cornice
    R(d, 2, 61, 93, 62, S[0]); R(d, 2, 63, 93, 63, S[1]); R(d, 2, 64, 93, 66, trim)
    R(d, 2, 64, 93, 64, trim_hi)
    for x in range(4, 92, 6):
        R(d, x, 65, x + 1, 66, S[0])
    # the bay window, two storeys of it, under a slate cap
    R(d, 10, 72, 46, base - 6, S[0]); R(d, 45, 72, 46, base - 6, S[1])
    R(d, 9, 69, 47, 72, SL[1]); R(d, 9, 69, 47, 69, SL[0]); R(d, 9, 72, 47, 72, SL[2])
    for y0 in (76, 110):
        if y0 + 22 > base - 8:
            continue
        for x in (13, 24, 35):
            pane(d, x, y0, x + 8, y0 + 22, 7)
            R(d, x, y0 + 11, x + 8, y0 + 11, S[0])
        R(d, 10, y0 + 24, 46, min(y0 + 27, base - 6), trim); R(d, 10, y0 + 24, 46, y0 + 24, trim_hi)
    for y in range(141, base - 5, 3):
        R(d, 10, y, 46, y, S[1])
    # the window over the door
    R(d, 61, 73, 79, 93, S[0]); R(d, 79, 73, 79, 93, S[1])
    pane(d, 63, 75, 77, 91, 7)
    R(d, 70, 75, 70, 91, S[0]); R(d, 63, 83, 77, 83, S[0])
    R(d, 60, 94, 80, 94, S[1])
    # the porch: a roof seen from above on two posts, the door up its own flight of steps
    R(d, 55, 97, 85, 102, SL[1]); R(d, 55, 97, 85, 97, SL[0]); R(d, 55, 101, 85, 102, S[0])
    R(d, 55, 103, 85, 103, trim)
    for x in (57, 82):
        R(d, x, 104, x + 1, base - 10, S[0]); R(d, x + 1, 104, x + 1, base - 10, S[1])
    R(d, 62, 106, 78, base - 10, door); R(d, 77, 106, 78, base - 10, door_lo)
    pane(d, 64, 108, 75, 120, 7)
    R(d, 65, 125, 75, base - 14, door_lo); R(d, 66, 126, 74, base - 15, door)
    d.point((76, 123), fill=T_MUSTARD[2])
    for i in range(3):
        y0 = base - 9 + i * 3
        R(d, 56 - i * 2, y0, 84 + i * 2, y0 + 2, S[2]); R(d, 56 - i * 2, y0, 84 + i * 2, y0, S[1])
        R(d, 56 - i * 2, y0 + 2, 84 + i * 2, y0 + 2, S[3])
    outline(im)
    return im


def lane_wall(d, w=96):
    """Bluestone, 3x2: coursed blocks under a coping seen from above. A wall face, so flat."""
    ST, S = T_STONE, T_STEEL
    R(d, 0, 0, w - 1, 63, ST[1])
    for k, top in enumerate(range(5, 61, 8)):
        R(d, 0, top + 7, w - 1, top + 7, ST[2])
        off = 7 if k % 2 else 0
        for x in range(off - 14, w, 14):
            if x >= 0:
                R(d, x, top, x, top + 6, ST[2])
            R(d, max(x + 1, 0), top, min(x + 13, w - 1), top, ST[0])
            if x + 4 >= 0 and speck(x, top, 3) < 30:
                R(d, max(x + 4, 0), top + 3, min(x + 6, w - 1), top + 3, ST[2])
    R(d, 0, 0, w - 1, 3, S[3]); R(d, 0, 0, w - 1, 0, S[2])
    for x in range(23, w, 24):
        R(d, x, 0, x, 3, S[4])
    R(d, 0, 4, w - 1, 4, S[6])
    R(d, 0, 61, w - 1, 63, ST[2])


def inked(d, x0, y0, x1, y1, fill):
    """A piece painted or set into the wall, boxed in ink by hand (the wall fills its canvas)."""
    R(d, x0, y0, x1, y1, INK); R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)


BIRD = (
    '..........WWW.....................', '.........WWWWW....................',
    '........WWWWWWW...................', '........WWWWWWWW..................',
    '.........WWWWWWWW.................', '..........WWWWWWWW......WWWW......',
    '...........WWWWWWWW...WWWWWWW.....', 'W...........WWWWWWWWWWWWWWKWWW....',
    'WWW..........WWWWWWWWWWWWWWWWWGG..', '.WWWW......WWWWWWWWWWWWWWWWWWW....',
    '..WWWWWWWWWWWWWWWWWWWWWWWWWW......', '...WWWWWWWWWWWWWWWWWWWWWWW........',
    '....WWWWWWWWSSSSSSSWWWWW..........', '..WWWWWW......SSSSSSSSW...........',
    '.WWW............SSSSSSSS..........', 'W.................SSSSSSS.........',
    '....................SSSSS.........', '......................SSS.........',
)


def mural(kind):
    im, d = canvas(3, 2)
    lane_wall(d)
    S, P = T_STEEL, T_PINK
    if kind == 'a':                      # a face in profile, pink on teal, and a tag
        inked(d, 6, 10, 52, 56, T_TEAL[1])
        for y in range(12, 56, 8):
            R(d, 7, y, 51, y, T_TEAL[2])
        R(d, 7, 11, 51, 11, T_TEAL[0])
        for y in range(14, 51):
            w = arc_w(15, 18, y - 32)
            for x in range(30 - w, 30 + w):
                s = (x - 29) * 30 + (y - 32) * 45
                d.point((x, y), fill=P[0] if s < -560 else P[1] if s < 420 else P[2])
        for (y0, y1, x1) in ((28, 29, 45), (30, 31, 47), (32, 33, 50), (34, 35, 48), (36, 37, 45)):
            R(d, 42, y0, x1, y1, P[1])
            R(d, x1, y0, x1, y1, P[2])
        R(d, 42, 37, 45, 37, P[2])
        R(d, 34, 24, 38, 24, INK)                                   # brow, eye, mouth
        R(d, 35, 26, 37, 27, S[0]); d.point((37, 27), fill=INK)
        R(d, 37, 42, 41, 42, T_RED[2]); d.point((41, 41), fill=T_RED[2])
        for y in range(12, 22):                                     # a navy cap over the crown
            w = arc_w(15, 18, y - 32) + 1 if y >= 14 else 8 + (y - 12) * 3
            R(d, 30 - w, y, 29 + w, y, NAVY)
            R(d, 30 - w, y, 30 - w + 3, y, T_BLUE[5])
        R(d, 14, 21, 47, 22, NAVY); R(d, 14, 21, 47, 21, T_BLUE[5])
        for y, (c, lo) in zip((20, 29, 38), ((T_MUSTARD[0], T_MUSTARD[2]), (P[2], T_RED[2]), (S[0], S[1]))):
            pts = ((58, y), (66, y - 6), (72, y + 4), (80, y - 8), (88, y + 2))
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                seg(d, xa, ya + 1, xb, yb + 1, lo, 2); seg(d, xa, ya, xb, yb, c, 2)
    elif kind == 'b':                    # bubble letters and drips
        tones = ((T_MUSTARD[0], T_MUSTARD[2], T_MUSTARD[3]), (T_BLUE[2], T_BLUE[3], T_BLUE[4]),
                 (P[1], P[2], P[3]), (T_COPPER[1], T_COPPER[2], T_COPPER[4]))
        ins = (4, 2, 1, 1)
        for i, (c, lo, dk) in enumerate(tones):
            x = 6 + i * 22
            dx = x + 6 + i
            R(d, dx - 1, 46, dx + 1, 51 + i * 2, INK); R(d, dx, 46, dx, 50 + i * 2, lo)
            for y in range(13, 48):
                k = min(y - 13, 47 - y)
                n = ins[k] if k < 4 else 0
                R(d, x - 1 + n, y, x + 19 - n, y, INK)
            for y in range(14, 47):
                k = min(y - 14, 46 - y)
                n = ins[k] if k < 4 else 0
                for xx in range(x + n, x + 19 - n):
                    col = c if y < 38 else lo if y > 38 else (c if xx % 2 else lo)
                    if xx >= x + 16:
                        col = dk
                    d.point((xx, y), fill=col)
            R(d, x + 6, 22, x + 12, 34, INK); R(d, x + 7, 23, x + 11, 33, T_STONE[1])
            R(d, x + 7, 23, x + 11, 23, T_STONE[2])
            R(d, x + 4, 16, x + 9, 16, S[0]); d.point((x + 3, 18), fill=S[0])
        for x in (10, 40, 70, 84):
            d.point((x, 9), fill=S[1])
    else:                                # a stencilled bird, a paste-up, a rainbow stripe
        bands = (T_RED[1], T_MUSTARD[0], T_COPPER[1], T_BLUE[2], T_PURPLE[0])
        for x in range(96):
            y0 = 45 - x * 14 // 95
            for i, c in enumerate(bands):
                R(d, x, y0 + i * 3, x, y0 + i * 3 + 2, c)
            d.point((x, y0 + 15), fill=T_STONE[2])
        pixmap(d, 14, 14, BIRD, {'W': S[0], 'S': S[1], 'K': INK, 'G': T_MUSTARD[2]})
        inked(d, 68, 12, 88, 38, T_CREAM[0])
        R(d, 87, 13, 87, 37, T_CREAM[1]); R(d, 69, 37, 87, 37, T_CREAM[1])
        R(d, 70, 14, 86, 26, NAVY); R(d, 70, 14, 86, 14, T_BLUE[5])
        R(d, 74, 18, 80, 24, T_BLUE[4]); R(d, 74, 18, 80, 18, T_BLUE[3]); d.point((82, 17), fill=T_MUSTARD[0])
        for y, w in ((29, 14), (32, 11), (35, 13)):
            R(d, 70, y, 70 + w, y, T_CREAM[2])
        for k in range(4):               # the corner peeling off
            R(d, 88 - 3 + k, 12 + k, 88, 12 + k, T_STONE[1])
            d.point((88 - 4 + k, 12 + k), fill=INK)
        R(d, 85, 13, 86, 14, T_CREAM[1])
    outline(im)
    return im


def coffee():
    im, d = canvas(3, 2)
    lane_wall(d)
    S, W = T_STEEL, T_WOOD
    # the hatch: dark inside, not lit; a machine and cups on the counter, a shelf to lean on
    inked(d, 30, 16, 66, 44, S[6])
    R(d, 31, 34, 65, 43, S[5]); R(d, 31, 34, 65, 34, S[4])
    R(d, 34, 24, 48, 40, S[2]); R(d, 34, 24, 48, 24, S[1]); R(d, 34, 24, 34, 40, S[1])
    R(d, 48, 25, 48, 40, S[3]); R(d, 34, 40, 48, 40, S[3])
    R(d, 36, 27, 46, 29, T_GLASS); d.point((38, 32), fill=T_MAROON[0]); d.point((44, 32), fill=T_MUSTARD[2])
    R(d, 40, 33, 42, 36, S[4])
    for x in (52, 57, 62):
        R(d, x, 30, x + 2, 33, S[0]); R(d, x + 2, 30, x + 2, 33, S[1])
    R(d, 26, 44, 70, 47, W[1]); R(d, 26, 44, 70, 44, W[0]); R(d, 26, 46, 70, 46, W[2])
    R(d, 26, 47, 70, 47, W[3])
    # the awning, seen from above: striped canvas with a scalloped edge
    R(d, 22, 4, 74, 4, INK)
    for x in range(23, 74):
        dark = ((x - 23) // 6) % 2 == 0
        R(d, x, 5, x, 9, T_COPPER[2] if dark else S[0])
        R(d, x, 10, x, 13, T_COPPER[4] if dark else S[1])
        if (x - 23) % 3 != 2:
            d.point((x, 14), fill=T_COPPER[4] if dark else S[1]); d.point((x, 15), fill=INK)
        else:
            d.point((x, 14), fill=INK)
    R(d, 22, 5, 22, 14, INK); R(d, 74, 5, 74, 14, INK)
    # the chalk board and a hanging cup sign
    R(d, 5, 17, 25, 51, INK)
    R(d, 6, 18, 24, 50, W[3]); R(d, 6, 18, 24, 18, W[0]); R(d, 6, 18, 6, 50, W[0])
    R(d, 8, 20, 22, 48, T_COPPER[4])
    for i, wdt in enumerate((12, 9, 12, 8, 11)):
        R(d, 9, 23 + i * 5, min(9 + wdt, 21), 23 + i * 5, T_MUSTARD[0] if i == 0 else S[1])
    R(d, 83, 10, 83, 14, INK)
    orb(d, 83, 23, 8, INK); orb(d, 83, 23, 7, T_CREAM[0])
    for t in range(-7, 8):
        for s in range(-7, 8):
            if s + t > 3 and s * s + t * t <= 49 + 7:
                d.point((83 + s, 23 + t), fill=T_CREAM[1])
    R(d, 79, 20, 85, 27, W[2]); R(d, 79, 20, 85, 20, W[1]); R(d, 86, 22, 87, 22, W[2])
    R(d, 87, 22, 87, 25, W[2]); R(d, 86, 25, 87, 25, W[2])
    # two milk crates stacked by the hatch, in the bridge's orange
    R(d, 74, 38, 92, 57, INK)
    for y0 in (39, 48):
        R(d, 75, y0, 91, y0 + 7, T_ORANGE[1]); R(d, 75, y0, 91, y0, T_ORANGE[0])
        R(d, 75, y0 + 3, 91, y0 + 3, T_ORANGE[2]); R(d, 75, y0 + 7, 91, y0 + 7, T_ORANGE[3])
        R(d, 81, y0 + 5, 85, y0 + 5, INK); R(d, 89, y0 + 1, 91, y0 + 6, T_ORANGE[2])
    outline(im)
    return im


def crates():
    im, d = canvas(1, 1)
    for x, (hi, c, lo, dk) in ((1, T_ORANGE), (21, (T_BLUE[2], T_BLUE[4], T_BLUE[5], NAVY))):
        R(d, x, 15, x + 9, 18, dk); R(d, x, 15, x + 9, 15, hi); R(d, x, 15, x, 18, hi)
        R(d, x + 9, 15, x + 9, 18, c)
        R(d, x, 19, x + 9, 28, c); R(d, x, 19, x, 28, hi); R(d, x + 8, 19, x + 9, 28, lo)
        R(d, x, 28, x + 9, 28, lo)
        R(d, x + 2, 22, x + 3, 22, dk); R(d, x + 6, 22, x + 7, 22, dk)
        R(d, x + 1, 25, x + 7, 25, lo)
    W = T_WOOD
    R(d, 15, 12, 16, 27, W[4]); R(d, 13, 27, 18, 28, W[4])
    R(d, 12, 7, 20, 7, W[1]); R(d, 10, 8, 22, 10, W[1]); R(d, 12, 11, 20, 11, W[2])
    R(d, 12, 7, 16, 7, W[0]); R(d, 10, 8, 11, 9, W[0]); R(d, 21, 9, 22, 10, W[2])
    for cx, cy in ((12, 8), (18, 8)):
        R(d, cx, cy - 2, cx + 2, cy, T_STEEL[0]); R(d, cx + 2, cy - 2, cx + 2, cy, T_STEEL[1])
    outline(im)
    cast(im, [(0, 30, 31, 31)])
    return im


def pyramid():
    im, d = canvas(4, 12)                # 128 x 384
    S = T_STEEL
    cx = 64
    px = im.load()

    def half(y):
        return 1 + (y - 40) * 43 // 280

    R(d, cx, 4, cx, 40, S[1]); R(d, cx - 1, 22, cx - 1, 40, S[0])     # the spire
    d.point((cx, 3), fill=T_RED[1])
    for y in range(40, 322):
        w = half(y)
        floor = (y - 40) % 6
        for x in range(cx - w, cx + w + 1):
            lit = x < cx
            win = floor in (2, 3) and (x - cx) % 5 != 0 and y > 70
            if win:
                c = T_GLASS_LO if floor == 2 else T_GLARE if lit and (x + y // 6 * 2) % 11 == 0 else T_GLASS
            elif lit:
                c = S[1] if floor == 4 else S[0]
            else:
                c = S[3] if floor == 4 else S[2]
            px[x, y] = c
        px[cx - w, y] = S[0]
        px[cx + w, y] = S[4]
        px[cx, y] = S[3]
    # the two wings high on the tower (the lift shaft and the stair)
    for y in range(118, 250):
        w = half(y)
        joint = y >= 120 and (y - 120) % 12 == 11
        cap = y < 120
        for i in range(1, 6):
            west = (S[2], S[1], S[1], S[1], S[0])[i - 1]
            east = (S[2], S[3], S[3], S[3], S[4])[i - 1]
            if cap:
                west = east = S[0] if y == 118 else S[1]
            elif joint:
                west, east = S[2], S[4]
            px[cx - w - i, y] = west
            px[cx + w + i, y] = east
    # the base: leaning columns, dark glass behind, a canopy and doors
    pane(d, 14, 325, 113, 379, 13)
    for y in range(325, 380):
        o = (379 - y) * 8 // 55
        for x in range(14, 110, 16):
            R(d, x + o, y, x + o + 3, y, S[0])
            R(d, x + 13 - o, y, min(x + 15 - o, 113), y, S[2])
    R(d, 12, 318, 115, 324, S[0]); R(d, 12, 323, 115, 323, S[1]); R(d, 12, 324, 115, 324, S[2])
    R(d, 48, 350, 79, 379, S[4])
    pane(d, 50, 352, 63, 379, 7); pane(d, 65, 352, 77, 379, 7)
    d.point((62, 366), fill=T_MUSTARD[2]); d.point((66, 366), fill=T_MUSTARD[2])
    R(d, 12, 380, 115, 380, S[3]); R(d, 12, 381, 115, 381, S[4])
    outline(im)
    cast(im, [(10, 383, 117, 383)])
    return im


def spire():
    im, d = canvas(4, 11)                # 128 x 352
    S, SL, ST, M = T_STEEL, T_SLATE, T_STONE, T_MUSTARD
    cx = 64
    # the hall it stands on: a flat roof seen from above over coursed bluestone and dark glass
    R(d, 6, 268, 121, 287, SL[1]); R(d, 6, 268, 121, 268, SL[0])
    for x in range(17, 121, 12):
        R(d, x, 269, x, 285, SL[2]); R(d, x + 1, 269, x + 1, 285, SL[0])
    R(d, 6, 286, 121, 287, SL[2])
    courses(d, 10, 288, 117, 347, ST[1], ST[2], ST[0], 8, 14)
    R(d, 10, 288, 117, 289, ST[2])
    R(d, 10, 290, 10, 340, ST[0]); R(d, 115, 290, 117, 347, ST[2]); R(d, 10, 341, 117, 347, ST[2])
    for x in range(16, 101, 12):
        if 50 <= x <= 68:
            continue
        R(d, x - 1, 295, x + 8, 331, S[2]); R(d, x - 1, 295, x + 8, 295, S[1])
        pane(d, x, 296, x + 7, 330, 7)
    R(d, 49, 304, 78, 347, S[4])
    pane(d, 51, 306, 63, 347, 7); pane(d, 65, 306, 76, 347, 7)
    d.point((62, 326), fill=M[2]); d.point((66, 326), fill=M[2])
    R(d, 45, 299, 82, 303, M[2]); R(d, 45, 299, 82, 299, M[0]); R(d, 45, 303, 82, 303, M[3])
    # the mast and the lattice skirt: open work, so the sky shows through
    R(d, cx, 4, cx, 150, S[0]); R(d, cx + 1, 60, cx + 1, 150, S[2])
    d.point((cx, 3), fill=T_RED[1])

    def half(y):                         # thin, then flaring out to the roof
        u = y - 90
        return 2 + 50 * u * u * math.isqrt(u * 190) // (190 * 190 * 190)

    hoops = range(110, 281, 14)

    def hoop(y, near):
        w = half(y)
        for x in range(-w, w + 2):
            sag = 3 * math.isqrt(max(0, w * w - x * x)) // w
            if near:
                c = M[0] if x < -w // 3 else M[2] if x < w // 2 else M[3]
                d.point((cx + x, y + sag), fill=c)
            else:
                d.point((cx + x, y - sag), fill=S[3])

    for y in hoops:
        hoop(y, False)
    for y in range(90, 281):
        h = half(y)
        for i in range(-6, 7):
            x = cx + (h * abs(i) // 6) * (1 if i > 0 else -1) + (1 if i > 0 else 0)
            d.point((x, y), fill=S[0] if i <= 0 else S[1] if i < 4 else S[2])
    for y in hoops:
        hoop(y, True)
    outline(im)
    cast(im, [(9, 349, 118, 350)])
    return im


# ---- transport, sports, terrain and creatures: the house look (#328) ----
# Drawn the way tools/generate_sendai_art.py draws its trees and pub: GuttyKreum
# sheet colours only, rectangles, points and integer maths, light from the upper
# left, roofs seen from above, dark glass with a slanted glare (`pane`), lamps
# unlit in the pack's dim gold. The oval, the pier, the rail and the fog are flat
# in function and stay flat in drawing: textured, no outline.
P_NAVY = rgb('172459')
P_W, P_W1, P_S2, P_S3, P_S4, P_S5, P_S6 = (rgb(c) for c in (
    'fafcfd', 'dae2e4', 'a4b0b5', '848295', '575f79', '47485d', '2a2636'))
P_ROCK_TOP, P_COAL = rgb('bcc7cc'), rgb('191c2a')
P_CREAM, P_CREAM_LO, P_CREAM_DK = rgb('e4cecc'), rgb('be9e8c'), rgb('8e7366')
P_RED_HI, P_RED, P_RED_LO, P_RED_DK, P_BLUSH = (rgb(c) for c in ('d16b56', 'aa4d31', '904a37', '8a3a22', 'e78d7b'))
P_GOLD_HI, P_GOLD, P_GOLD_LO, P_GOLD_DK = rgb('f3d890'), rgb('c6a663'), rgb('a7843b'), rgb('86624f')
P_G_HI, P_G1, P_G, P_G_LO, P_G_DK = (rgb(c) for c in ('93c297', '83af6f', '678e57', '508582', '395050'))
P_WOOD_HI, P_WOOD, P_WOOD_LO, P_WOOD_DK, P_WOOD_DKR = (rgb(c) for c in ('be9e8c', 'bb8971', 'a68777', '86624f', '594b45'))
P_FUR_HI, P_FUR, P_FUR_LO = rgb('a68777'), rgb('7f513b'), rgb('594b45')
P_GLASS, P_GLASS_LO, P_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
P_BLUE_HI, P_BLUE = rgb('425faa'), rgb('314b8e')
P_JOINT = rgb('413f53')                  # a colour of road-plain
P_SKIN, P_SKIN_LO = rgb('ffe2e0'), rgb('d7b6ab')
P_FOG = (rgb('dae2e4', 70), rgb('dae2e4', 110), rgb('fafcfd', 150))


def disc(d, x, y, n, c):
    """An n x n round, by rows (n is 6 or 8)."""
    for row, inset in enumerate((2, 1, 0, 0, 1, 2) if n == 6 else (2, 1, 0, 0, 0, 0, 1, 2)):
        R(d, x + inset, y + row, x + n - 1 - inset, y + row, c)


def lump(im, cx, cy, rx, ry, base, hi, lo):
    """A smooth body, lit on its upper left, dark underneath."""
    px = im.load()
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            dx, dy = (x - cx) * 1000 // rx, (y - cy) * 1000 // ry
            if dx * dx + dy * dy > 1000000:
                continue
            t = dy * 55 // 100 + dx * 30 // 100
            px[x, y] = hi if t < -330 else lo if t > 300 else base


def edge_cols(im, x, swap):
    """Recolour one column by `swap` (a lit or shaded end)."""
    px = im.load()
    for y in range(im.height):
        if px[x, y] in swap:
            px[x, y] = swap[px[x, y]]


def wheels(d, xs, y):
    for x in xs:
        disc(d, x, y, 8, P_S6)
        R(d, x + 3, y + 3, x + 4, y + 4, P_S3)
        d.point((x + 2, y + 2), fill=P_S4)


def cable_car():
    im, d = canvas(3, 2)                 # 96 x 64
    # the open ends: dark under the roof, a bench, a red dash, three posts
    for x0 in (6, 66):
        R(d, x0, 20, x0 + 23, 45, P_S6)
        R(d, x0, 29, x0 + 23, 35, P_WOOD_DK); R(d, x0, 29, x0 + 23, 29, P_WOOD)
        R(d, x0, 36, x0 + 23, 39, P_WOOD); R(d, x0, 36, x0 + 23, 36, P_WOOD_HI)
        R(d, x0, 40, x0 + 23, 45, P_RED); R(d, x0, 40, x0 + 23, 40, P_RED_HI); R(d, x0, 45, x0 + 23, 45, P_RED_LO)
        for x in (x0, x0 + 11, x0 + 22):
            R(d, x, 20, x, 45, P_CREAM); R(d, x + 1, 20, x + 1, 45, P_CREAM_LO)
        R(d, x0, 20, x0 + 23, 20, INK)
    # the closed middle: red, a cream window frame, three dark panes, a gold band
    R(d, 30, 20, 65, 45, P_RED)
    R(d, 30, 20, 30, 45, P_RED_HI); R(d, 65, 20, 65, 45, P_RED_DK)
    R(d, 33, 23, 62, 37, P_CREAM); R(d, 62, 23, 62, 37, P_CREAM_LO); R(d, 33, 37, 62, 37, P_CREAM_LO)
    for x in (34, 44, 54):
        pane(d, x, 24, x + 7, 36)
    R(d, 31, 40, 64, 43, P_GOLD); R(d, 31, 40, 64, 40, P_GOLD_HI); R(d, 31, 43, 64, 43, P_GOLD_LO)
    for x in range(35, 61, 4):
        R(d, x, 41, x + 1, 42, P_GOLD_DK)
    R(d, 30, 20, 65, 20, P_RED_DK)       # the eave's shadow
    # the roof seen from above: the deck, the clerestory with its vents, the bell
    R(d, 6, 13, 89, 19, P_CREAM); R(d, 6, 13, 89, 13, P_W)
    R(d, 6, 18, 89, 18, P_CREAM_LO); R(d, 6, 19, 89, 19, P_CREAM_DK)
    R(d, 14, 7, 81, 10, P_W); R(d, 14, 11, 81, 12, P_CREAM_LO)
    for x in range(17, 79, 8):
        R(d, x, 11, x + 3, 12, P_CREAM_DK)
    disc(d, 45, 2, 6, P_GOLD)
    R(d, 46, 3, 47, 3, P_GOLD_HI); d.point((46, 4), fill=P_GOLD_HI); R(d, 47, 7, 48, 7, P_GOLD_LO)
    # the running board, the frame, the wheels
    R(d, 4, 46, 91, 51, P_RED_LO); R(d, 4, 46, 91, 46, P_RED); R(d, 4, 51, 91, 51, P_RED_DK)
    R(d, 4, 52, 91, 54, P_WOOD_DKR)
    wheels(d, (16, 70), 54)
    outline(im)
    cast(im, [(6, 61, 89, 63)])
    return im


def tram():
    im, d = canvas(4, 2)                 # 128 x 64, facing west
    # the body: cream over green, a gold band and pinstripe
    R(d, 4, 14, 123, 29, P_CREAM); R(d, 4, 14, 123, 14, P_CREAM_LO); R(d, 4, 29, 123, 29, P_CREAM_LO)
    for x in range(10, 118, 13):
        if 55 <= x <= 68:
            continue
        pane(d, x, 17, x + 9, 27)
    R(d, 4, 30, 123, 33, P_GOLD); R(d, 4, 30, 123, 30, P_GOLD_HI); R(d, 4, 33, 123, 33, P_GOLD_LO)
    R(d, 4, 34, 123, 49, P_G); R(d, 4, 34, 123, 34, P_G1); R(d, 4, 44, 123, 49, P_G_LO)
    for x in range(4, 124, 2):
        d.point((x, 43), fill=P_G_LO)
    R(d, 4, 39, 123, 39, P_GOLD)
    R(d, 4, 50, 123, 50, P_G_LO); R(d, 4, 51, 123, 52, P_G_DK); R(d, 4, 53, 123, 54, P_S6)
    # the centre doors
    R(d, 57, 15, 71, 53, P_G_LO); R(d, 71, 15, 71, 53, P_G_DK)
    pane(d, 59, 18, 63, 49); pane(d, 65, 18, 69, 49)
    # the lamps, unlit (AmbientTrams adds the halos at night)
    R(d, 6, 36, 9, 39, P_GOLD); d.point((6, 36), fill=P_GOLD_HI); d.point((7, 36), fill=P_GOLD_HI)
    R(d, 6, 39, 9, 39, P_GOLD_LO)
    R(d, 118, 36, 121, 39, P_RED); d.point((118, 36), fill=P_RED_HI); R(d, 118, 39, 121, 39, P_RED_DK)
    edge_cols(im, 4, {P_CREAM: P_W, P_CREAM_LO: P_CREAM, P_GOLD: P_GOLD_HI, P_GOLD_LO: P_GOLD,
                      P_G: P_G1, P_G1: P_G_HI, P_G_LO: P_G, P_G_DK: P_G_LO, P_S6: P_S5})
    edge_cols(im, 123, {P_CREAM: P_CREAM_LO, P_GOLD_HI: P_GOLD, P_GOLD: P_GOLD_LO,
                        P_G1: P_G, P_G: P_G_LO, P_G_LO: P_G_DK, P_G_DK: P_S6})
    # the roof seen from above, ribbed, the pole lying along it
    R(d, 8, 5, 119, 13, P_S2); R(d, 8, 5, 119, 5, P_W1)
    for x in range(18, 119, 10):
        R(d, x, 6, x, 11, P_S3)
    R(d, 8, 12, 119, 12, P_S3); R(d, 8, 13, 119, 13, P_S4)
    R(d, 60, 7, 67, 9, P_S4); R(d, 60, 7, 67, 7, P_S3)
    R(d, 68, 8, 104, 8, P_S6); R(d, 103, 7, 105, 9, P_S6)
    px = im.load()
    for x, y in ((8, 5), (119, 5), (4, 14), (123, 14), (4, 54), (123, 54)):
        px[x, y] = CLEAR
    wheels(d, (18, 34, 86, 102), 54)
    outline(im)
    cast(im, [(6, 61, 121, 63)])
    return im


def rail():
    """Two rails and the cable slot between them, across a road tile (flat, no outline)."""
    im, d = canvas(1, 1)
    for y in (5, 23):
        R(d, 0, y, 31, y, P_S2); R(d, 0, y + 1, 31, y + 1, P_S6); R(d, 0, y + 2, 31, y + 2, P_S4)
    R(d, 0, 14, 31, 14, P_S3); R(d, 0, 15, 31, 15, INK); R(d, 0, 16, 31, 16, P_S5)
    for x in (7, 23):
        R(d, x, 8, x, 13, P_JOINT); R(d, x, 17, x, 22, P_JOINT)
    return im


def oval():
    im, d = canvas(12, 7)                # 384 x 224, flat: no outline

    def inside(x, y, a, b, cx2=383):
        return (2 * x - cx2) ** 2 * b * b + (2 * y - 223) ** 2 * a * a <= a * a * b * b

    A, B = 375, 211
    lighter = {P_G1: P_G_HI, P_G: P_G1}
    darker = {P_G1: P_G, P_G: P_G_LO}
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if not inside(x, y, A, B):
                continue
            if not inside(x, y, A - 10, B - 10):
                px[x, y] = P_G                       # meets the grass tile without an edge
                continue
            if not inside(x, y, A - 15, B - 15):
                px[x, y] = P_W                       # the boundary line
                continue
            r2 = (2 * x - 383) ** 2 + (2 * y - 223) ** 2
            if (37 * 37 < r2 <= 41 * 41 or (191 <= x <= 192 and 93 <= y <= 130)
                    or (x in (168, 215) and 88 <= y <= 135) or (y in (88, 135) and 168 <= x <= 215)
                    or any((x in (x0, x1) and 96 <= y <= 127) or (y in (96, 127) and x0 <= x <= x1)
                           for x0, x1 in ((10, 33), (350, 373)))
                    or any(inside(x, y, 220, 179, c) and not inside(x, y, 216, 175, c) for c in (19, 747))):
                px[x, y] = P_W
                continue
            c = P_G1 if (x // 16) % 2 else P_G       # mown stripes, with tufts
            s = speck(x // 2, y, 7)
            px[x, y] = lighter[c] if s < 3 else darker[c] if s > 96 else c
    return im


def goalposts():
    im, d = canvas(2, 3)                 # 64 x 96: two tall posts between two short ones
    for x, top in ((8, 44), (24, 6), (38, 6), (54, 44)):
        R(d, x, top, x + 2, 92, P_W); R(d, x + 2, top, x + 2, 92, P_S2)
        base, hi, lo = (P_RED, P_RED_HI, P_RED_DK) if top < 20 else (P_BLUE, P_BLUE_HI, P_NAVY)
        R(d, x - 1, 74, x + 3, 92, base)
        R(d, x - 1, 74, x + 3, 74, hi); R(d, x - 1, 74, x - 1, 91, hi)
        R(d, x - 1, 92, x + 3, 92, lo); R(d, x + 3, 75, x + 3, 92, lo)
    outline(im)
    cast(im, [(x, 93, x + 8, 95) for x in (8, 24, 38, 54)])
    return im


def light_tower():
    im, d = canvas(1, 5)                 # 32 x 160
    R(d, 14, 30, 17, 156, P_S3); R(d, 14, 30, 14, 156, P_W1); R(d, 17, 30, 17, 156, P_S4)
    for y in range(44, 150, 14):
        R(d, 13, y, 18, y, P_S5)
    R(d, 3, 6, 28, 30, P_S4)
    R(d, 3, 6, 28, 6, P_S2); R(d, 3, 6, 3, 30, P_S2)
    R(d, 4, 30, 28, 30, P_S5); R(d, 28, 7, 28, 30, P_S5)
    for y in (9, 16, 23):                # the lamps, unlit: DayNight lights a lamp-post
        for x in (6, 12, 18, 24):
            R(d, x, y, x + 2, y + 4, P_GOLD); d.point((x, y), fill=P_GOLD_HI); R(d, x, y + 4, x + 2, y + 4, P_GOLD_LO)
    R(d, 10, 152, 21, 157, P_S5); R(d, 10, 152, 21, 152, P_S4)
    outline(im)
    cast(im, [(10, 158, 24, 159)])
    return im


def fog(kind):
    """A bank of fog: ragged lumps, flat underneath, see-through, no outline."""
    im, d = canvas(5, 2)                 # 160 x 64
    lumps = ([(18, 30, 26), (48, 22, 30), (86, 30, 34), (122, 26, 28), (144, 36, 18)] if kind == 'a' else
             [(14, 36, 16), (40, 30, 26), (76, 24, 30), (108, 32, 30), (140, 28, 22)])
    seed = 1 if kind == 'a' else 2
    px = im.load()
    for colour, grow in zip(P_FOG, (6, 0, -8)):     # each layer replaces the one under it
        for n, (cx, cy, r) in enumerate(lumps):
            rx = r + grow
            up, down = rx * 55 // 100, rx * 35 // 100
            if rx <= 2 or down < 1:
                continue
            for y in range(max(0, cy - up - 1), min(im.height, cy + down + 2)):
                for x in range(max(0, cx - rx - 1), min(im.width, cx + rx + 2)):
                    dx, dy = (x - cx) * 1000 // rx, (y - cy) * 1000 // (up if y < cy else down)
                    if dx * dx + dy * dy <= 1000 * (820 + speck(x // 2, y // 2, seed + n) * 3):
                        px[x, y] = colour
    return im


def terminal():
    im, d = canvas(9, 5)                 # 288 x 160
    px = im.load()
    # the hall: one wall of dark glass, its glare running across, mullions and a transom over it
    R(d, 40, 78, 283, 157, P_S5)
    pane(d, 44, 82, 281, 148, 31)
    for x in range(58, 280, 14):
        R(d, x, 82, x + 1, 148, P_S5)
    R(d, 44, 113, 281, 114, P_S5)
    R(d, 40, 150, 283, 157, P_S3); R(d, 40, 150, 283, 150, P_S2)
    # the roof seen from above: a white wave, banded in the light, with standing seams
    darker = {P_W: P_W1, P_W1: P_S2, P_S2: P_S3}
    for x in range(36, 288):
        t = (x - 36) % 100
        h = 24 * t * (50 - t) // 2500 if t < 50 else -(24 * (t - 50) * (100 - t) // 2500)
        c = P_W if t < 25 else P_W1 if t < 50 else P_S2 if t < 75 else P_W1
        if (x - 42) % 14 == 0:
            c = darker[c]
        R(d, x, 58 - h, x, 75, c)
        px[x, 58 - h] = P_W
    R(d, 36, 76, 287, 79, P_S2); R(d, 36, 76, 287, 76, P_W1); R(d, 36, 79, 287, 79, P_S3)
    R(d, 40, 80, 283, 81, P_GLASS_LO)    # the fascia's shadow on the glass
    # the doors, dark, and the sign over them: a plane, wheels down
    R(d, 126, 106, 193, 157, P_S5)
    for x0, x1 in ((130, 143), (145, 158), (161, 174), (176, 189)):
        pane(d, x0, 116, x1, 157)
    R(d, 122, 92, 197, 106, P_NAVY); R(d, 122, 92, 197, 92, P_BLUE); R(d, 122, 92, 122, 106, P_BLUE)
    plane_icon(d, 160, 99, P_W)
    # the control tower, at the west end
    R(d, 12, 44, 30, 157, P_CREAM); R(d, 12, 44, 13, 157, P_W)
    R(d, 27, 44, 29, 157, P_CREAM_LO); R(d, 30, 44, 30, 157, P_CREAM_DK)
    for y in range(54, 150, 16):
        R(d, 18, y, 24, y + 6, P_GLASS); R(d, 18, y, 24, y, P_GLASS_LO)
        d.point((20, y + 4), fill=P_GLARE); d.point((21, y + 3), fill=P_GLARE)
    for y in range(18, 41):              # the cab: dark glass, splaying out to the gallery
        x0, x1 = 8 - (y - 18) * 6 // 22, 34 + (y - 18) * 6 // 22
        for x in range(x0, x1 + 1):
            px[x, y] = P_GLASS_LO if y < 20 else P_GLARE if (x + y) % 13 == 0 else P_GLASS
        for k in (1, 2, 3):
            px[x0 + (x1 - x0) * k // 4, y] = P_NAVY
    R(d, 6, 12, 36, 17, P_W1); R(d, 6, 12, 36, 12, P_W); R(d, 6, 17, 36, 17, P_S2)
    R(d, 2, 40, 40, 43, P_W1); R(d, 2, 40, 40, 40, P_W); R(d, 2, 43, 40, 43, P_S2)
    R(d, 21, 0, 21, 11, P_S4); px[21, 0] = P_RED_HI
    outline(im)
    cast(im, [(12, 158, 285, 159)])
    return im


def plane_icon(d, cx, cy, fill):
    """A little airliner seen from above, nose to the right."""
    d.rectangle([cx - 9, cy - 1, cx + 8, cy + 1], fill=fill)
    d.point((cx + 9, cy), fill=fill)
    d.polygon([(cx - 2, cy - 1), (cx - 6, cy - 6), (cx - 3, cy - 6), (cx + 3, cy - 1)], fill=fill)
    d.polygon([(cx - 2, cy + 1), (cx - 6, cy + 6), (cx - 3, cy + 6), (cx + 3, cy + 1)], fill=fill)
    d.polygon([(cx - 9, cy - 1), (cx - 11, cy - 4), (cx - 9, cy - 4), (cx - 6, cy - 1)], fill=fill)
    d.polygon([(cx - 9, cy + 1), (cx - 11, cy + 4), (cx - 9, cy + 4), (cx - 6, cy + 1)], fill=fill)


def pier():
    im, d = canvas(4, 9)                 # 128 x 288, flat: no outline
    for x0 in range(2, 126, 10):         # planks laid along the pier, butt joints staggered
        R(d, x0, 0, min(x0 + 9, 125), 283, P_WOOD if (x0 // 10) % 2 == 0 else P_WOOD_LO)
        R(d, x0, 0, x0, 283, P_WOOD_DK)
        for y in range((x0 * 7) % 40, 284, 40):
            R(d, x0, y, min(x0 + 9, 125), y, P_WOOD_DK)
            d.point((x0 + 2, y + 1), fill=P_WOOD_DKR); d.point((x0 + 7, y + 1), fill=P_WOOD_DKR)
    R(d, 2, 0, 5, 283, P_WOOD_DK); R(d, 2, 0, 2, 283, P_WOOD_HI)
    R(d, 122, 0, 125, 283, P_WOOD_DKR); R(d, 2, 280, 125, 283, P_WOOD_DKR)
    for y in range(8, 284, 44):          # bollards and the rope between them
        for x in (1, 120):
            R(d, x, y, x + 6, y + 8, P_WOOD_DKR); R(d, x + 1, y, x + 5, y + 2, P_WOOD_LO)
            R(d, x + 1, y, x + 5, y, P_CREAM); R(d, x + 6, y, x + 6, y + 8, INK)
    for x in (4, 123):
        for y in range(8, 240, 4):
            d.point((x, y + 10), fill=P_CREAM)
    R(d, 2, 284, 125, 287, P_SHADE); R(d, 126, 4, 127, 287, P_SHADE)    # its shadow on the water
    return im


def sea_lions():
    im, d = canvas(3, 2)                 # 96 x 64: a raft low in the water
    for x0 in range(4, 92, 11):
        R(d, x0, 34, min(x0 + 10, 91), 51, P_WOOD if (x0 // 11) % 2 == 0 else P_WOOD_LO)
        R(d, x0, 52, min(x0 + 10, 91), 58, P_WOOD_DKR); R(d, x0, 52, x0, 58, P_S6)
    R(d, 4, 34, 91, 34, P_WOOD_HI)
    for x0, y0, flip in ((8, 30, 1), (36, 34, -1), (60, 28, 1)):         # three lying down
        if flip > 0:
            R(d, x0 - 3, y0 + 9, x0, y0 + 11, P_FUR_LO); R(d, x0 + 16, y0 + 11, x0 + 19, y0 + 12, P_FUR_LO)
        else:
            R(d, x0 + 26, y0 + 9, x0 + 29, y0 + 11, P_FUR_LO); R(d, x0 + 7, y0 + 11, x0 + 10, y0 + 12, P_FUR_LO)
        lump(im, x0 + 13, y0 + 6, 13, 6, P_FUR, P_FUR_HI, P_FUR_LO)
        hx = x0 + (22 if flip > 0 else -2)
        lump(im, hx + 4, y0, 5, 4, P_FUR, P_FUR_HI, P_FUR_LO)
        d.point((hx + (6 if flip > 0 else 2), y0 - 1), fill=INK)
        d.point((hx + (9 if flip > 0 else -1), y0 + 1), fill=INK)
    for y in range(12, 33):              # one sitting up, barking: the neck by rows
        xl = 44 + (32 - y) * 4 // 20
        R(d, xl, y, xl + 9, y, P_FUR); R(d, xl, y, xl + 1, y, P_FUR_HI); d.point((xl + 9, y), fill=P_FUR_LO)
    lump(im, 53, 9, 5, 4, P_FUR, P_FUR_HI, P_FUR_LO)
    R(d, 57, 10, 59, 12, P_FUR_HI); d.point((59, 10), fill=INK); d.point((54, 8), fill=INK)
    for x, y in ((64, 4), (67, 7), (64, 10)):
        R(d, x, y, x + 2, y, P_W)
    outline(im)
    for x in range(2, 94, 5):            # ripples round the raft
        d.point((x, 61), fill=P_W)
    cast(im, [(4, 60, 91, 60), (4, 62, 91, 62)])
    return im


# ---- the leaners: street colour on the pavements (tools/generate_sanfranbourne.py LEANERS) ----
# Each is a person in the cast's proportions (a big head, a small body, the same
# inked edge) standing folded double at the waist: legs straight, the back a hump
# over the hips, the head hanging at knee height, one arm straight down. Drawn
# facing left; `flip` mirrors. One look per letter, told apart by clothes.
LEAN_LOOKS = {
    #    top (fill, lit, shaded)            legs (near, far)      shoes        hair        extras
    'a': dict(top=(P_RED, P_RED_HI, P_RED_DK), legs=(P_BLUE, P_NAVY), shoes=P_CREAM,
              hair=P_WOOD_DKR, hood=True),                                           # red hoodie, hood up
    'b': dict(top=(P_WOOD_DK, P_WOOD, P_WOOD_DKR), legs=(P_S5, P_S6), shoes=P_S6,
              hair=P_S6, beanie=(P_RED_HI, P_RED), flip=True),                         # brown jacket, red beanie
    'c': dict(top=(P_G, P_G1, P_G_LO), legs=(P_CREAM_DK, P_WOOD_DKR), shoes=P_RED_LO,
              hair=P_GOLD, pack=(P_BLUE, P_BLUE_HI, P_GOLD_HI)),                       # green parka, backpack
    'd': dict(top=(P_S6, P_S5, P_COAL), legs=(P_S3, P_S4), shoes=P_W1,
              hair=P_FUR, cap=(P_GOLD, P_GOLD_LO), cup=True, flip=True),             # black puffer, cap, a cup
}


def leaner(kind):
    look = LEAN_LOOKS[kind]
    im, _ = canvas(1, 1)
    top, top_hi, top_lo = look['top']
    legs, legs_lo = look['legs']

    def part(draw):
        """One inked piece laid over what is there (the cast's bodies are inked piece by piece)."""
        layer, d = canvas(1, 1)
        draw(d)
        outline(layer)
        im.alpha_composite(layer)

    def far_leg(d):
        d.rectangle([22, 12, 24, 26], fill=legs_lo)
        d.rectangle([20, 26, 24, 27], fill=look['shoes'])

    def near_leg(d):
        d.polygon([(19, 10), (25, 10), (25, 13), (22, 15), (22, 26), (19, 26)], fill=legs)   # the seat, the leg
        d.rectangle([22, 15, 22, 25], fill=legs_lo)
        d.rectangle([17, 26, 22, 27], fill=look['shoes'])

    def head(d):
        # a cast-sized head hanging crown-down off the shoulders, the face turned to the knees
        d.rectangle([2, 15, 9, 25], fill=P_SKIN); d.rectangle([1, 16, 10, 24], fill=P_SKIN)
        d.rectangle([5, 20, 9, 20], fill=P_SKIN_LO)
        if look.get('hood'):
            d.rectangle([1, 16, 3, 24], fill=top); d.rectangle([2, 22, 9, 25], fill=top); d.rectangle([2, 15, 4, 15], fill=top)
            d.line([(1, 17), (1, 23)], fill=top_hi); d.line([(4, 16), (4, 21)], fill=top_lo); d.line([(4, 21), (10, 21)], fill=top_lo)
        else:
            d.rectangle([1, 16, 4, 24], fill=look['hair']); d.rectangle([2, 21, 9, 25], fill=look['hair'])
            d.rectangle([2, 15, 4, 15], fill=look['hair']); d.rectangle([5, 20, 6, 20], fill=look['hair'])
        if look.get('beanie'):
            beanie, band = look['beanie']
            d.rectangle([1, 21, 10, 24], fill=beanie); d.rectangle([2, 25, 9, 26], fill=beanie)
            d.line([(1, 21), (10, 21)], fill=band)
        if look.get('cap'):
            cap, cap_lo = look['cap']
            d.rectangle([1, 22, 10, 24], fill=cap); d.rectangle([2, 25, 9, 25], fill=cap)
            d.rectangle([10, 23, 13, 24], fill=cap); d.line([(1, 24), (13, 24)], fill=cap_lo)
        d.line([(7, 19), (8, 19)], fill=INK)                      # an eye, shut
        d.point((9, 17), fill=P_BLUSH)

    def body(d):
        # the back: from the hips, the highest point, straight down the slope to the shoulders
        d.polygon([(24, 6), (20, 6), (7, 13), (6, 17), (11, 18), (21, 12), (25, 11), (25, 8)], fill=top)
        d.line([(20, 6), (24, 6)], fill=top_hi); d.line([(19, 7), (8, 13)], fill=top_hi)
        d.line([(12, 17), (21, 12)], fill=top_lo); d.line([(21, 12), (25, 11)], fill=top_lo)
        if look.get('hood'):
            d.rectangle([6, 13, 8, 16], fill=top_lo)              # the hood's collar, bunched at the neck

    def pack(d):
        fill, hi, tag = look['pack']
        d.polygon([(21, 1), (17, 1), (9, 6), (9, 10), (12, 10), (22, 5), (23, 3)], fill=fill)
        d.line([(17, 1), (21, 1)], fill=hi); d.line([(16, 2), (10, 6)], fill=hi)
        d.rectangle([14, 5, 16, 6], fill=tag)

    def near_arm(d):
        d.rectangle([11, 15, 13, 23], fill=top)
        d.line([(11, 16), (11, 23)], fill=top_hi)
        d.rectangle([11, 24, 13, 26], fill=P_SKIN)
        if look.get('cup'):
            d.rectangle([11, 26, 14, 29], fill=P_W); d.line([(11, 27), (14, 27)], fill=P_RED_HI)

    for draw in (far_leg, near_leg, body) + ((pack,) if look.get('pack') else ()) + (head, near_arm):
        part(draw)
    cast(im, [(14, 29, 27, 30)])
    return im.transpose(Image.FLIP_LEFT_RIGHT) if look.get('flip') else im


def frond(im, x0, y0, side, reach, rise, droop, seed):
    """A palm frond: a rib that rises and droops, leaflets hanging from it, shaded down the ramp."""
    px = im.load()
    for t in range(reach + 1):
        x = x0 + side * t
        y = y0 - rise * t // reach + droop * t * t // (reach * reach)
        if not 0 <= x < im.width:
            continue
        ln = 3 + 28 * t * (reach - t) // (reach * reach) + speck(x, 0, seed) % 3 - (2 if x % 3 == 0 else 0)
        n = max(ln, 1)
        for k in range(n + 1):
            f = k * 100 // n
            c = (P_LEAF[1] if k == 0 else P_LEAF[2] if f < 40 else P_LEAF[3] if f < 70
                 else P_LEAF[4] if f < 95 else P_LEAF[5])
            if 0 <= y + k < im.height:
                px[x, y + k] = c
        if speck(x // 2, 1, seed) < 45 and y >= 1:
            px[x, y - 1] = P_LEAF[0]


def palm():
    im, d = canvas(3, 4)                 # 96 x 128, trunk in the middle cell
    ground_shade(d, 50, 120, 13)
    for y in range(40, 124):             # a leaning, ringed trunk
        t = y - 40
        x = 45 + 12 * t * (83 - t) // (83 * 83)
        R(d, x, y, x + 4, y, P_FUR_LO if t % 6 == 0 else P_FUR)
        if t % 6:
            d.point((x, y), fill=P_FUR_HI); d.point((x + 4, y), fill=P_FUR_LO)
    for side, reach, rise, droop, seed in ((-1, 30, 2, 30, 1), (1, 30, 2, 30, 2), (-1, 40, 10, 30, 3),
                                           (1, 40, 10, 30, 4), (-1, 34, 26, 22, 5), (1, 34, 26, 22, 6),
                                           (-1, 14, 30, 6, 7), (1, 12, 32, 6, 8)):
        frond(im, 47 if side < 0 else 48, 40, side, reach, rise, droop, seed)
    foliage(im, [(48, 39, 6, 4)], P_LEAF, 4)
    R(d, 44, 42, 46, 44, P_FUR_LO); R(d, 49, 42, 51, 44, P_FUR_LO)
    outline(im)
    return im


def rock():
    im, d = canvas(5, 3)                 # 160 x 96
    px = im.load()
    edge = [(6, 88), (14, 60), (40, 48), (70, 52), (104, 44), (136, 56), (154, 88)]
    for (xa, ya), (xb, yb) in zip(edge, edge[1:]):
        for x in range(xa, xb + 1):
            top = ya + (yb - ya) * (x - xa) // (xb - xa)
            for y in range(top, 89):
                depth = y - top + speck(x // 3, y // 2, 5) % 4 + (x - 80) // 30
                px[x, y] = (P_ROCK_TOP if depth < 4 else P_S2 if depth < 11 else P_S3 if depth < 21
                            else P_S4 if depth < 31 else P_S5)
    for x in range(16, 150, 9):          # clefts
        for k in range(6):
            px[x + k // 3, 70 + x % 4 + k] = P_S5
    # the cell block: a flat roof seen from above, a cream wall, dark windows
    R(d, 42, 28, 110, 35, P_S2); R(d, 42, 28, 110, 28, P_W1)
    R(d, 42, 34, 110, 34, P_S3); R(d, 42, 35, 110, 35, P_S4)
    for x in (54, 92):
        R(d, x, 30, x + 5, 32, P_S3); R(d, x, 30, x + 5, 30, P_S4)
    R(d, 44, 36, 108, 52, P_CREAM); R(d, 44, 36, 108, 36, P_CREAM_DK)
    R(d, 44, 37, 44, 52, P_W); R(d, 108, 37, 108, 52, P_CREAM_LO); R(d, 45, 52, 108, 52, P_CREAM_LO)
    for i in range(8):
        x = 49 + i * 7
        R(d, x, 40, x + 3, 47, P_GLASS); R(d, x, 40, x + 3, 40, P_GLASS_LO)
        d.point((x + 1, 45), fill=P_GLARE); d.point((x + 2, 44), fill=P_GLARE)
    foliage(im, [(26, 58, 8, 5), (89, 50, 7, 4), (140, 62, 6, 4)], P_LEAF, 2)
    # the lighthouse
    R(d, 120, 14, 127, 54, P_W); R(d, 125, 14, 126, 54, P_W1); R(d, 127, 14, 127, 54, P_S2)
    R(d, 120, 28, 127, 33, P_RED); R(d, 120, 28, 120, 33, P_RED_HI); R(d, 126, 28, 127, 33, P_RED_DK)
    R(d, 118, 13, 129, 14, P_S4)
    pane(d, 118, 8, 129, 12, 7)
    for i, y in enumerate(range(2, 8)):  # the cap, stepped, lit on its left
        R(d, 123 - i - 1, y, 124 + i + 1, y, P_RED); R(d, 123 - i - 1, y, 123, y, P_RED_HI)
    outline(im)
    for x in range(4, 158, 6):
        d.point((x, 91 + (x % 3)), fill=P_W)
    cast(im, [(6, 89, 154, 90)])
    return im


# ------------------------------------------------------------------------------ the airports (#332)
# The terminal kit and the two flight pictures, in the house look: GuttyKreum sheet
# colours only, the pack's navy 172459 for the silhouette, light from the upper
# left, dark glass with a slanted glare, lamps and lettering in the pack's unlit
# gold, a signal that is on in its green. Rectangles, points and integer maths only
# (plane_icon and label apart).
A_S2 = rgb('bcc7cc')                                         # the steel between P_W1 and P_S2
A_WALL, A_WALL_LO = P_CREAM, P_SKIN_LO                       # e4cecc, d7b6ab
A_SKY_HI, A_SKY = rgb('7db9fa'), rgb('588cc6')
A_PANEL, A_PANEL_HI = rgb('1b1e2a'), rgb('3c3a4c')           # a screen that is off; its rules
A_GO, A_GO_HI = P_G1, P_G_HI                                 # 83af6f, 93c297
A_CASE_HI, A_CASE, A_CASE_LO = rgb('93c297'), rgb('6c8e7f'), rgb('506b6b')
A_SEAT_HI, A_SEAT, A_SEAT_LO = rgb('aa4d31'), rgb('904a37'), rgb('5b283b')
A_RUG_HI, A_RUG, A_RUG_LO = rgb('556a96'), rgb('50577a'), rgb('3c3f79')
A_JET_HI, A_JET, A_JET_LO, A_FIN = rgb('8085b1'), rgb('656e92'), rgb('50577a'), rgb('83374f')
A_TIMBER = rgb('7f513b')


def lit(d, x0, y0, x1, y1, base, hi, lo):
    """A face lit from the upper left: top row and left column hi, bottom row and right column lo."""
    R(d, x0, y0, x1, y1, base)
    R(d, x0, y0, x1, y0, hi); R(d, x0, y0, x0, y1, hi)
    R(d, x0, y1, x1, y1, lo); R(d, x1, y0, x1, y1, lo)


def air_wall(d, w):
    """The terminal's back wall across a tile w wide: a cornice and the row of shadow
    under it, cream panels a cell wide and two high, a skirting."""
    R(d, 0, 0, w - 1, 63, A_WALL)
    R(d, 0, 0, w - 1, 0, P_W1); R(d, 0, 1, w - 1, 3, P_S2); R(d, 0, 4, w - 1, 4, P_S3)
    R(d, 0, 5, w - 1, 5, A_WALL_LO)
    R(d, 0, 30, w - 1, 30, A_WALL_LO); R(d, 0, 31, w - 1, 31, P_W)
    for x in range(0, w, 32):
        R(d, x, 6, x, 29, P_W); R(d, x, 32, x, 55, P_W)
        R(d, x + 31, 6, x + 31, 30, A_WALL_LO); R(d, x + 31, 32, x + 31, 55, A_WALL_LO)
    R(d, 0, 55, w - 1, 55, A_WALL_LO)
    R(d, 0, 56, w - 1, 56, P_S2); R(d, 0, 57, w - 1, 62, P_S3); R(d, 0, 63, w - 1, 63, P_S4)


def airport_wall():
    im, d = canvas(1, 2)                 # 32 x 64
    air_wall(d, 32)
    return im


def behind_glass(im, x0, y0, x1, y1, c):
    """Paint c where the glass is its plain dark: the glare and the shaded head stay in front."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[x, y] == P_GLASS:
                px[x, y] = c


def airport_window():
    im, d = canvas(2, 2)                 # 64 x 64: the apron at night through the glass
    air_wall(d, 64)
    R(d, 3, 10, 60, 52, P_S5)
    lit(d, 4, 11, 59, 51, P_S2, P_W, P_S3)
    R(d, 4, 12, 4, 51, P_W1)
    R(d, 5, 50, 58, 50, P_W1)                                            # the sill
    R(d, 4, 53, 61, 53, A_WALL_LO)                                       # ...and its shadow on the wall
    pane(d, 6, 13, 30, 49, 9); pane(d, 33, 13, 57, 49, 9)
    R(d, 31, 12, 31, 49, P_S2); R(d, 32, 12, 32, 49, P_S3)               # the mullion
    # a parked airliner's tail and rear fuselage, dim behind the glass
    for y in range(17, 34):                                              # the fin, raked back
        behind_glass(im, 6 + (y - 17) * 5 // 16, y, 13 + (y - 17), y, A_FIN)
    for x in range(24, 56, 4):                                           # its windows, first: the hull goes round them
        behind_glass(im, x, 35, x, 35, T_GLASS_LO)
    behind_glass(im, 6, 33, 57, 33, A_JET_HI)
    behind_glass(im, 6, 34, 57, 38, A_JET)
    behind_glass(im, 6, 39, 54, 40, A_JET_LO)
    behind_glass(im, 6, 44, 57, 49, A_PANEL_HI)                          # the apron
    for x in range(7, 57, 6):
        behind_glass(im, x, 46, x + 2, 46, P_GOLD_LO)                    # the taxi line
    return im


def airport_gate():
    im, d = canvas(2, 2)                 # 64 x 64: the jet bridge door
    air_wall(d, 64)
    R(d, 2, 7, 61, 22, P_NAVY)                                           # the sign
    lit(d, 3, 8, 60, 21, P_BLUE, P_BLUE_HI, P_NAVY)
    plane_icon(d, 15, 14, P_W)
    label(d, 43, 11, 'GATE', P_GOLD)
    R(d, 7, 24, 56, 63, P_NAVY)                                          # the portal
    lit(d, 8, 25, 55, 63, P_S2, P_W, P_S3)
    for i in range(7):                   # the bridge: bellows narrowing away to the aircraft door
        R(d, 11 + i * 2, 28 + i, 52 - i * 2, 63, (P_S5, P_S6)[i % 2])
    R(d, 25, 35, 38, 63, P_S6)
    R(d, 26, 36, 37, 54, P_W1); R(d, 26, 36, 37, 36, P_W); R(d, 37, 37, 37, 54, P_S2)   # the aircraft's door
    R(d, 28, 39, 35, 54, P_NAVY); R(d, 29, 40, 34, 54, P_W1)
    pane(d, 30, 42, 33, 46, 5)
    R(d, 30, 50, 31, 50, P_S3)                                           # its handle
    for y in range(55, 64):                                              # the floor, widening toward you
        k = (y - 55) * 13 // 8
        R(d, 25 - k, y, 38 + k, y, A_RUG)
        d.point((25 - k, y), fill=P_GOLD); d.point((38 + k, y), fill=P_GOLD_LO)
    R(d, 25, 55, 38, 55, A_RUG_LO)
    return im


def airport_board():
    im, d = canvas(2, 2)                 # 64 x 64: the departures board, on the wall
    air_wall(d, 64)
    R(d, 3, 9, 60, 52, P_NAVY)
    lit(d, 4, 10, 59, 51, P_S4, P_S3, P_S5)
    R(d, 6, 12, 57, 49, A_PANEL)
    for k in (20, 44):                                                   # a glare across the dark screen
        for t in range(23):
            d.point((k + t - 11, 49 - t), fill=P_GLASS)
    R(d, 6, 12, 57, 24, P_BLUE); R(d, 6, 12, 57, 12, P_BLUE_HI); R(d, 6, 24, 57, 24, P_NAVY)
    plane_icon(d, 18, 18, P_GOLD)
    for x in range(32, 56, 4):                                           # DEPARTURES, too small to read
        R(d, x, 16, x + 2, 16, P_W)
    for x in range(32, 48, 4):
        R(d, x, 20, x + 2, 20, A_SKY_HI)
    for i in range(4):
        y = 28 + i * 6
        R(d, 8, y, 13, y, P_GOLD)                                        # the time
        R(d, 17, y, 17 + (22, 16, 26, 14)[i], y, P_W1)                   # where to
        R(d, 48, y, 55, y, P_RED_HI if i == 2 else A_GO)                 # on time / delayed
        if i < 3:
            R(d, 7, y + 3, 56, y + 3, A_PANEL_HI)
    R(d, 4, 53, 61, 53, A_WALL_LO)                                       # its shadow on the wall
    return im


def airport_seats():
    im, d = canvas(3, 1)                 # 96 x 32: a bank of lounge seats, facing you
    lit(d, 2, 26, 93, 28, P_S4, P_S3, P_S5)                              # the beam
    for x in range(4, 92, 15):
        lit(d, x, 4, x + 12, 17, P_BLUE_HI, A_SKY, P_BLUE)               # the back
        R(d, x + 2, 9, x + 10, 9, P_BLUE)                                # the seam under the headrest
        R(d, x, 18, x + 12, 22, A_SKY); R(d, x, 18, x + 12, 18, A_SKY_HI)   # the cushion, lit from above
        R(d, x, 23, x + 12, 25, P_BLUE)                                  # ...and its front edge
    for x in range(2, 94, 15):                                           # the armrests
        R(d, x, 15, x + 1, 24, P_S2); R(d, x, 15, x + 1, 15, P_W1); R(d, x + 1, 16, x + 1, 24, P_S3)
    for x in (6, 87):
        R(d, x, 29, x + 1, 30, P_S5)
        R(d, x - 2, 30, x + 3, 30, P_S5)
    outline(im, NAVY)
    cast(im, [(8, 30, 86, 31)])
    return im


def airport_security():
    im, d = canvas(1, 2)                 # 32 x 64: the arch you walk through
    lit(d, 2, 8, 6, 60, A_S2, P_W, P_S3)
    lit(d, 25, 8, 29, 60, P_S2, P_W1, P_S3)
    lit(d, 2, 4, 29, 10, A_S2, P_W, P_S3)                                # the lintel
    R(d, 3, 11, 5, 11, P_S3); R(d, 26, 11, 28, 11, P_S3)                 # ...and its shadow on the posts
    R(d, 12, 6, 14, 8, A_GO); d.point((12, 6), fill=A_GO_HI)             # one lamp on, one off
    R(d, 17, 6, 19, 8, P_S5)
    for y in range(16, 58, 8):
        d.point((4, y), fill=A_SKY); d.point((27, y), fill=A_SKY)
    for x in (1, 24):                                                    # the feet
        R(d, x, 59, x + 6, 62, P_S4); R(d, x, 59, x + 6, 59, P_S3)
    outline(im, NAVY)
    return im


def luggage(d, x0, y0, x1, y1, base, hi, lo):
    """A bag: a lit face and a strap handle on top."""
    lit(d, x0, y0, x1, y1, base, hi, lo)
    m = (x0 + x1) // 2
    R(d, m - 2, y0 - 2, m + 2, y0 - 2, lo); d.point((m - 2, y0 - 1), fill=lo); d.point((m + 2, y0 - 1), fill=lo)


def airport_xray():
    im, d = canvas(3, 2)                 # 96 x 64: the belt, the scanner, a tray going in
    lit(d, 2, 34, 93, 57, P_S3, P_S2, P_S4)                              # the cabinet
    R(d, 2, 58, 93, 60, P_S5)                                            # its plinth
    for x in (29, 67):
        R(d, x, 37, x, 57, P_S4); R(d, x + 1, 37, x + 1, 57, P_S2)       # panel seams
    R(d, 4, 30, 91, 35, P_S6)                                            # the belt and its rollers
    for x in range(6, 90, 6):
        R(d, x, 31, x, 35, P_S5)
    R(d, 4, 36, 91, 36, P_S4)                                            # the shadow under its lip
    lit(d, 30, 8, 66, 40, P_W1, P_W, P_S2)                               # the tunnel
    R(d, 34, 22, 62, 36, A_PANEL)
    for i, x in enumerate(range(35, 62, 3)):                             # the lead curtain
        R(d, x, 22, x, 31 + i % 2, P_S4); R(d, x + 1, 22, x + 1, 31 + i % 2, P_S5)
    R(d, 37, 11, 59, 19, P_S5); pane(d, 38, 12, 58, 18, 7)               # its screen, off
    R(d, 62, 12, 63, 13, A_GO)
    for x in (8, 72):
        lit(d, x, 24, x + 16, 32, P_S2, P_W1, P_S3)                      # the trays
    luggage(d, 11, 20, 21, 28, P_RED, P_RED_HI, P_RED_DK)
    luggage(d, 76, 21, 84, 27, P_BLUE, P_BLUE_HI, P_NAVY)
    outline(im, NAVY)
    cast(im, [(4, 62, 91, 63)])
    return im


def airport_checkin():
    im, d = canvas(3, 2)                 # 96 x 64: two desks, the belt between them
    for x0 in (2, 60):
        lit(d, x0, 28, x0 + 33, 60, P_W1, P_W, P_S2)                     # the desk front
        R(d, x0 + 1, 28, x0 + 32, 28, P_S2)                              # the shadow of the top
        R(d, x0 + 1, 36, x0 + 32, 40, P_BLUE); R(d, x0 + 1, 36, x0 + 32, 36, P_BLUE_HI)
        plane_icon(d, x0 + 17, 49, P_S2)
        R(d, x0, 58, x0 + 33, 60, P_S3)                                  # the kick
        lit(d, x0, 22, x0 + 33, 27, A_S2, P_W, P_S3)                     # the top
        R(d, x0 + 9, 6, x0 + 24, 19, P_S5); R(d, x0 + 10, 7, x0 + 23, 7, P_S3)   # the screen, off
        pane(d, x0 + 11, 8, x0 + 22, 16, 7)
        d.point((x0 + 22, 18), fill=A_GO)
        R(d, x0 + 16, 20, x0 + 17, 21, P_S4)
    R(d, 36, 38, 59, 60, P_S5)                                           # the baggage belt
    R(d, 36, 38, 59, 38, P_S3)
    for y in range(41, 60, 4):
        R(d, 37, y, 58, y, P_S6)
    lit(d, 40, 30, 55, 44, A_CASE, A_CASE_HI, A_CASE_LO)                 # a suitcase on it
    R(d, 44, 31, 44, 43, A_CASE_LO); R(d, 51, 31, 51, 43, A_CASE_LO)
    R(d, 45, 27, 50, 27, P_S6); R(d, 45, 28, 45, 29, P_S6); R(d, 50, 28, 50, 29, P_S6)
    outline(im, NAVY)
    cast(im, [(4, 62, 91, 63)])
    return im


def airport_bar():
    im, d = canvas(5, 3)                 # 160 x 96: back shelf, the counter and its taps, stools
    # the back bar: dark timber, a mirror, bottles, the sign
    lit(d, 2, 2, 157, 43, A_TIMBER, P_WOOD_LO, P_WOOD_DKR)
    R(d, 50, 4, 109, 15, P_GOLD_LO); R(d, 50, 4, 109, 4, P_GOLD); R(d, 50, 4, 50, 15, P_GOLD)
    R(d, 51, 5, 108, 14, P_G_DK)
    label(d, 80, 6, 'PUB', P_GOLD)
    R(d, 5, 17, 154, 30, P_WOOD_DKR)
    pane(d, 6, 18, 153, 29, 11)
    for i, x in enumerate(range(9, 150, 6)):
        c = (A_GO, P_GOLD, P_W1, P_RED_HI)[i % 4]
        h = (9, 7, 10, 8, 7)[i % 5]
        R(d, x, 30 - h, x + 2, 29, c); d.point((x + 1, 29 - h), fill=c)
        R(d, x, 27, x + 2, 27, P_W)                                      # a label
    R(d, 6, 30, 153, 32, P_WOOD); R(d, 6, 30, 153, 30, P_WOOD_HI); R(d, 6, 33, 153, 33, P_WOOD_DKR)
    for i, x in enumerate(range(10, 150, 9)):                            # glasses on the lower shelf
        R(d, x, 37, x + 3, 42, P_S2 if i % 3 else P_GOLD); R(d, x, 37, x, 42, P_W1 if i % 3 else P_GOLD_HI)
    # the taps: a brass font, three handles
    lit(d, 68, 36, 91, 43, P_GOLD, P_GOLD_HI, P_GOLD_LO)
    for x, c in ((70, P_RED_HI), (78, P_W1), (86, A_GO)):
        R(d, x, 26, x + 3, 35, c); R(d, x + 3, 27, x + 3, 35, P_S5); R(d, x + 1, 36, x + 1, 39, P_S3)
    # the counter: a polished top, a panelled front, a brass foot rail
    lit(d, 1, 44, 158, 54, P_WOOD, P_WOOD_HI, P_WOOD_DK)
    R(d, 2, 53, 157, 53, P_WOOD_DK)
    R(d, 4, 47, 60, 47, P_WOOD_HI); R(d, 90, 49, 150, 49, P_WOOD_HI)
    lit(d, 2, 55, 157, 80, P_WOOD_DK, P_WOOD_DK, P_WOOD_DKR)
    R(d, 2, 55, 157, 55, P_WOOD_DKR)                                     # the shadow of the top
    for x in range(8, 150, 18):                                          # sunk panels: dark above, lit below
        lit(d, x, 58, x + 12, 74, A_TIMBER, P_WOOD_DKR, P_WOOD_LO)
    R(d, 2, 77, 157, 77, P_GOLD); R(d, 2, 78, 157, 78, P_GOLD_LO)
    for x in range(6, 156, 12):
        d.point((x, 77), fill=P_GOLD_HI)
    for x, full in ((24, True), (40, False), (116, True), (132, True)):  # pints waiting on the bar
        R(d, x, 39, x + 5, 46, P_GOLD if full else P_S2); R(d, x, 39, x, 46, P_GOLD_HI if full else P_W1)
        R(d, x, 36, x + 5, 38, P_W)
        d.point((x + 6, 40), fill=P_W1); R(d, x + 7, 41, x + 7, 43, P_W1); d.point((x + 6, 44), fill=P_W1)
    # the stools, pushed up to the rail
    for x in range(14, 150, 30):
        R(d, x + 2, 76, x + 11, 76, A_SEAT_HI); R(d, x, 77, x + 13, 77, A_SEAT_HI)
        R(d, x, 78, x + 13, 81, A_SEAT); R(d, x, 81, x + 13, 81, A_SEAT_LO); R(d, x + 2, 82, x + 11, 82, A_SEAT_LO)
        R(d, x + 6, 83, x + 6, 90, P_S3); R(d, x + 7, 83, x + 7, 90, P_S5)
        R(d, x + 2, 91, x + 11, 91, P_S3); R(d, x + 2, 92, x + 11, 92, P_S5)
    outline(im, NAVY)
    cast(im, [(4, 82, 155, 84)] + [(x + 1, 94, x + 12, 95) for x in range(14, 150, 30)])
    return im


def airport_trolley():
    im, d = canvas(1, 1)
    lit(d, 4, 22, 27, 24, P_S2, P_W1, P_S3)                              # the deck
    R(d, 26, 6, 26, 21, P_S2); R(d, 27, 6, 27, 21, P_S3)                 # the push bar
    R(d, 22, 5, 27, 6, P_S5)
    lit(d, 5, 10, 20, 21, P_BLUE, P_BLUE_HI, P_NAVY)                     # a case
    R(d, 10, 14, 15, 15, P_GOLD); R(d, 10, 15, 15, 15, P_GOLD_LO)
    luggage(d, 8, 4, 18, 9, P_RED, P_RED_HI, P_RED_DK)                   # ...and a bag on it
    for x in (5, 21):
        disc(d, x, 25, 6, P_S6); d.point((x + 2, 27), fill=P_S3)
    outline(im, NAVY)
    cast(im, [(11, 27, 20, 29), (4, 31, 27, 31)])
    return im


def airport_carpet():
    im, d = canvas(1, 1)                 # the floor: woven, flecked, flat
    R(d, 0, 0, 31, 31, A_RUG)
    for y in range(0, 32, 8):
        s = y // 8 % 2 * 4
        for x in range(0, 32, 8):
            R(d, (x + 1 + s) % 32, y + 2, (x + 1 + s) % 32 + 1, y + 2, A_RUG_HI)
            d.point(((x + 2 + s) % 32, y + 3), fill=A_RUG_LO)
            R(d, (x + 5 + s) % 32, y + 6, (x + 5 + s) % 32 + 1, y + 6, A_RUG_LO)
    return im


# ------------------------------------------------------------------------------ the flight
CABIN_W, CABIN_H = 364, 120              # the train interiors' size at 1x (drawn 1x, saved 2x)
WINDOW_BAND = (20, 46)                   # rows of the cabin wall the windows are cut through
WINDOW_STEP = 26
CABIN_CORNER = (5, 3, 2, 1, 1)           # how far each of the first rows is cut back at a corner
WINDOW_FRAME = (5, 3, 2, 1, 1)           # ...and the rows at the head and foot of a window's frame
WINDOW_HOLE = (3, 2, 1, 1)               # ...and of the hole in it


def rounded(d, x0, y0, x1, y1, insets, c):
    """A block with stepped corners, a row at a time."""
    for y in range(y0, y1 + 1):
        k = min(y - y0, y1 - y)
        n = insets[k] if k < len(insets) else 0
        R(d, x0 + n, y, x1 - n, y, c)


def plane_interior():
    """The cabin, seen from the aisle: the overhead bins, the window wall (the
    windows are holes: the sky is drawn behind this picture), a row of window
    seats under them, the aisle carpet, and the headrests of the near row."""
    im = Image.new('RGBA', (CABIN_W, CABIN_H), CLEAR)
    d = ImageDraw.Draw(im)
    px = im.load()
    W = CABIN_W
    # the ceiling and the overhead bins: a run of lockers with latches, the reading lamps under them
    R(d, 0, 0, W - 1, 14, P_W1)
    for x in range(5, W - 48, 51):
        rounded(d, x, 2, x + 47, 13, (1,), P_S3)
        rounded(d, x + 1, 3, x + 46, 12, (1,), P_W)
        R(d, x + 2, 11, x + 45, 11, P_W1); R(d, x + 2, 12, x + 45, 12, A_S2)   # the door curves under
        R(d, x + 21, 9, x + 26, 10, P_S3); R(d, x + 21, 9, x + 26, 9, P_S2)   # the latch
    R(d, 0, 14, W - 1, 14, P_S2)
    R(d, 0, 15, W - 1, 16, A_S2)
    R(d, 0, 17, W - 1, 17, P_S3)
    # the wall: windows with their shades, a little way down on some
    R(d, 0, 18, W - 1, 52, P_W1)
    y0, y1 = WINDOW_BAND
    first = (W // 2 - WINDOW_STEP // 2) % WINDOW_STEP
    for i, cx in enumerate(range(first, W - 14, WINDOW_STEP)):
        R(d, cx - 1, 15, cx + 1, 15, P_GOLD); R(d, cx - 1, 16, cx + 1, 16, P_GOLD_LO)   # a reading lamp, off
        R(d, cx + 13, 18, cx + 13, 51, A_S2)                             # the joint between wall panels
        rounded(d, cx - 8, y0 - 2, cx + 8, y1 + 2, WINDOW_FRAME, P_S2)
        rounded(d, cx - 7, y0 - 1, cx + 7, y1 + 1, WINDOW_FRAME[1:], P_W)
        shade = (0, 5, 0, 0, 9, 0, 0)[i % 7]                             # a pulled-down blind
        for yy in range(y0, y1 + 1):
            k = min(yy - y0, y1 - yy)
            n = WINDOW_HOLE[k] if k < len(WINDOW_HOLE) else 0
            if yy >= y0 + shade:
                c = CLEAR                                                # the hole: the sky shows through
            elif yy == y0 + shade - 1:
                c = P_S2                                                 # the blind's bottom rail
            else:
                c = A_S2 if (yy - y0) % 2 else P_W1                      # ...and its slats
            for xx in range(cx - 6 + n, cx + 7 - n):
                if xx != cx:             # the post's column is filled by hand below, never cut and refilled
                    px[xx, yy] = c
        # the post down the middle of each window, a pixel at a time: no library fill, so the
        # picture is the same on any Pillow
        for yy in range(y0 - 1, y1 + 2):
            px[cx, yy] = P_S2
    R(d, 0, 52, W - 1, 52, P_S2)
    R(d, 0, 53, W - 1, 58, A_S2); R(d, 0, 53, W - 1, 53, P_W1)
    R(d, 0, 59, W - 1, 59, P_S2)
    R(d, 0, 60, W - 1, 87, A_S2)
    # the aisle: carpet, the floor-path lamps
    R(d, 0, 88, W - 1, CABIN_H - 1, A_RUG)
    R(d, 0, 88, W - 1, 88, A_RUG_LO)
    for x in range(0, W, 8):
        d.point((x + 2, 93), fill=A_RUG_HI); d.point((x + 6, 99), fill=A_RUG_LO)
    for x in range(10, W, 20):
        R(d, x, 90, x + 2, 90, P_GOLD); d.point((x + 3, 90), fill=P_GOLD_LO)
    # the window seats, side on and facing the nose (right): back, headrest cover, cushion, armrest
    for x in range(8, W - 30, WINDOW_STEP):
        R(d, x + 6, 83, x + 7, 87, P_S4); R(d, x + 19, 83, x + 20, 87, P_S4)
        rounded(d, x, 44, x + 9, 81, (1,), P_NAVY)                       # the back
        R(d, x + 1, 45, x + 8, 80, P_BLUE_HI); R(d, x + 1, 52, x + 2, 80, A_SKY); R(d, x + 8, 52, x + 8, 80, P_BLUE)
        R(d, x + 1, 45, x + 8, 51, P_W); R(d, x + 1, 51, x + 8, 51, P_W1)   # its headrest cover
        R(d, x - 2, 55, x - 1, 65, P_S3); R(d, x - 2, 55, x - 2, 65, P_S2)   # the tray folded up behind it
        rounded(d, x + 4, 71, x + 23, 83, (1,), P_NAVY)                  # the cushion
        R(d, x + 5, 72, x + 22, 82, P_BLUE_HI); R(d, x + 5, 72, x + 22, 72, A_SKY); R(d, x + 5, 80, x + 22, 82, P_BLUE)
        R(d, x + 10, 66, x + 21, 68, P_S2); R(d, x + 10, 66, x + 21, 66, P_W1); R(d, x + 10, 68, x + 21, 68, P_S3)
    # the near row: only the tops of its seat backs show
    for x in range(-6, W, 30):
        rounded(d, x, 102, x + 24, 124, (2, 1), P_NAVY)
        rounded(d, x + 1, 103, x + 23, 124, (1,), P_BLUE_HI)
        R(d, x + 2, 103, x + 22, 103, A_SKY)
        R(d, x + 3, 105, x + 21, 110, P_W); R(d, x + 3, 110, x + 21, 110, P_W1)
        R(d, x + 4, 114, x + 20, 114, P_BLUE)
    # the cabin's own outline: its corners cut in steps, its rim in the pack's navy
    H = CABIN_H

    def cut(y):
        k = min(y, H - 1 - y)
        return W if k < 0 else CABIN_CORNER[k] if k < len(CABIN_CORNER) else 0
    for y in range(H):
        a, rim = cut(y), max(cut(y) + 1, cut(y - 1), cut(y + 1))
        for x in range(W):
            m = min(x, W - 1 - x)
            if m < a:
                px[x, y] = CLEAR
            elif m < rim:
                px[x, y] = P_NAVY
    return im


SKY_W, SKY_H = 640, 44
SKY_HORIZON = 31
SKY_CUTS = (0, 143, 341, 434, 517, 600, 640)     # each hour's panel: halfway between column f * 639 of one and the next
SUN_X = 448
# The six hours of the flight, as src/AirTravel.js has them (AirTravel.SKY: f, top, horizon,
# sea), each with the five bands under its top that step down to the horizon, the glint on
# its sea, and its cloud (top, underside; none at night). Every colour is a sheet colour.
SKY = (
    (0.00, '5a86de', 'acd4ff', '425faa', ('539ad7', '7db9fa', '8ec2fa', 'acd4ff', 'bbe9ff'), '588cc6', ('fafcfd', 'bbe9ff')),
    (0.45, '539ad7', 'b4e3f3', '425faa', ('7db9fa', '8ec2fa', 'acd4ff', 'bbe9ff', 'b4e3f3'), '588cc6', ('fafcfd', 'bbe9ff')),
    (0.62, '8085b1', 'f7ad8d', '595a85', ('8f72b6', 'bb6479', 'e78d7b', 'f6a583', 'f7ad8d'), '8085b1', ('ffe2e0', 'e78d7b')),
    (0.74, '5c527d', 'e77f6a', '554e62', ('595a85', '83374f', 'bb6479', 'd16b56', 'e77f6a'), '8e7366', ('e78d7b', 'bb6479')),
    (0.88, '2c2d51', '83374f', '232449', ('2e2f54', '3c396d', '3c396d', '5c527d', '5c527d'), '2e2f54', ('5c527d', '3c396d')),
    (1.00, '121832', '2e2f54', '121832', ('121832', '171831', '171831', '232449', '232449'), '171831', None),
)


def plane_sky():
    """What goes past the windows, left to right: a bright day over the sea,
    cloud tops, the sun going down, dusk and the first stars. Opaque. The game
    no longer draws it (the cabin's sky is painted from the same six hours as
    the flight goes), but it stays registered, and a test holds the two together."""
    im = Image.new('RGBA', (SKY_W, SKY_H), CLEAR)
    d = ImageDraw.Draw(im)
    px = im.load()
    cuts = SKY_CUTS
    hour = [0] * SKY_W
    for n, (f, top, hor, sea, bands, glint, cloud) in enumerate(SKY):
        x0, x1 = cuts[n], cuts[n + 1] - 1
        for x in range(x0, x1 + 1):
            hour[x] = n
        for b, c in enumerate((top,) + bands):
            R(d, x0, SKY_HORIZON * b // 6, x1, SKY_HORIZON * (b + 1) // 6 - 1, rgb(c))
        R(d, x0, SKY_HORIZON, x1, SKY_H - 1, rgb(sea))
        for y in range(SKY_HORIZON, SKY_H):
            for x in range(x0, x1 + 1):
                if (x * 7 + y * 13) % 23 == 0:
                    px[x, y] = rgb(glint)
    for x in cuts[1:-1]:                 # one hour meets the next on a dithered column, not a gradient
        for y in range(SKY_H):
            if y % 2:
                px[x, y] = px[x - 1, y]
    # the sun, low over the sea at the sunset hour, and its road on the water
    sx = SUN_X
    orb(d, sx, SKY_HORIZON - 3, 7, P_GOLD_HI)
    orb(d, sx, SKY_HORIZON - 3, 4, rgb('ffe2e0'))
    R(d, sx - 8, SKY_HORIZON, sx + 8, SKY_H - 1, rgb(SKY[3][3]))
    for y in range(SKY_HORIZON, SKY_H):
        for x in range(sx - 8 + (y - SKY_HORIZON) // 2, sx + 9 - (y - SKY_HORIZON) // 2, 2 + (y % 2)):
            px[x, y] = P_GOLD_HI
    # clouds: flat-bottomed heaps in the colours of their hour
    seed = 218
    for i in range(26):
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        cx = seed % SKY_W
        cy = 7 + (seed >> 8) % 19
        wdt = 10 + (seed >> 4) % 18
        cloud = SKY[hour[cx]][6]
        if cloud is None or cx - wdt < 0 or cx + wdt >= SKY_W:
            continue
        col, lo = rgb(cloud[0]), rgb(cloud[1])
        for j in range(-wdt + 3, wdt - 2, 5):
            orb(d, cx + j, cy - 1, 2 + ((seed >> (j % 9 + 3)) % 3), col)
        R(d, cx - wdt, cy, cx + wdt, cy + 3, col)
        R(d, cx - wdt + 1, cy + 3, cx + wdt - 1, cy + 3, lo)
        R(d, cx - wdt + 3, cy + 2, cx + wdt - 6, cy + 2, lo)
    for i in range(40):                  # the first stars, out past the dusk
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        x = 602 + seed % 37
        y = 1 + (seed >> 9) % 24
        px[x, y] = P_W
    return im


# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------ the floating bar
# Arbory Afloat, moored on the river behind the station: a pale deck walked on, a bar under a striped
# awning, cabanas with a daybed each, umbrella tables, potted trees and a string of bulbs over it all.
F_TEAL, F_TEAL_LO = rgb('508582'), rgb('395050')
F_LOOKS = {'a': (P_RED_HI, P_RED, P_BLUSH), 'b': (F_TEAL, F_TEAL_LO, P_G_HI)}    # cloth, its shade, its lit edge
AFLOAT_W = 18
AFLOAT_GANGWAYS = (3, 17)                # the deck columns the two gangways land on
FESTOON_POSTS = (36, 95, 156, 226, 381, 451, 508, 572)


def afloat_deck():
    im, d = canvas(AFLOAT_W, 3)          # 576 x 96, flat: no outline
    x1, y1 = AFLOAT_W * C - 3, 87
    for k, y in enumerate(range(0, y1 + 1, 6)):
        R(d, 2, y, x1, min(y + 5, y1), P_WOOD_HI if k % 2 == 0 else P_WOOD_LO)
        R(d, 2, y, x1, y, P_WOOD_DK)
        for x in range(2 + (k * 37) % 48, x1, 48):
            R(d, x, y, x, min(y + 5, y1), P_WOOD_DK)
            d.point((x + 1, y + 2), fill=P_WOOD_DKR)
    R(d, 2, 0, 3, y1, P_W); R(d, x1 - 1, 0, x1, y1, P_W1)
    R(d, 2, y1 + 1, x1, y1 + 2, P_W); R(d, 2, y1 + 3, x1, y1 + 3, P_W1)          # the fender
    R(d, 4, y1 + 4, x1 - 2, y1 + 5, P_S6)                                        # the floats under it
    for x in range(12, x1 - 8, 28):
        R(d, x, y1 + 4, x + 14, y1 + 5, P_S5)
    R(d, 2, y1 + 6, x1, y1 + 8, P_SHADE); R(d, x1 + 1, 4, x1 + 2, y1 + 8, P_SHADE)
    for cx in range(AFLOAT_W + 1):       # bollards along the front, a rope between them, open at the gangways
        x = min(cx * C, AFLOAT_W * C - 8) + (2 if cx == 0 else -3)
        R(d, x, y1 - 7, x + 4, y1 - 1, P_S5); R(d, x + 1, y1 - 7, x + 3, y1 - 6, P_W1); R(d, x + 4, y1 - 6, x + 4, y1 - 1, INK)
    for cx in range(AFLOAT_W):
        if cx not in AFLOAT_GANGWAYS:
            for x in range(cx * C + 5, cx * C + C - 4, 3):
                d.point((x, y1 - 3 + (1 if 8 < x - cx * C < 22 else 0)), fill=P_W)
    return im


def afloat_gangway():
    im, d = canvas(1, 1)                 # flat: a ramp from the bank
    for k, y in enumerate(range(0, 32, 5)):
        R(d, 5, y, 26, min(y + 4, 31), P_WOOD_HI if k % 2 == 0 else P_WOOD_LO); R(d, 5, y, 26, y, P_WOOD_DK)
    R(d, 3, 0, 4, 31, P_S3); R(d, 3, 0, 3, 31, P_W1); R(d, 27, 0, 28, 31, P_S5)
    for y in range(4, 30, 12):
        R(d, 2, y, 5, y + 1, P_S5); R(d, 26, y, 29, y + 1, P_S6)
    R(d, 29, 2, 30, 31, P_SHADE)
    return im


def afloat_rail():
    im, d = canvas(1, 1)                 # the bank's railing, a length of it
    for x in (0, 16):
        R(d, x, 8, x + 2, 22, P_S3); R(d, x, 8, x, 22, P_W1); R(d, x + 2, 9, x + 2, 22, P_S5)
    for y in (10, 16):
        R(d, 0, y, 31, y, P_S2); R(d, 0, y + 1, 31, y + 1, P_S5)
    outline(im, NAVY)
    cast(im, [(1, 23, 30, 24)])
    return im


def afloat_bar():
    im, d = canvas(5, 2)                 # 160 x 64: the awning from above, the back bar in its shade, the counter
    x1 = 5 * C - 1
    for k, x in enumerate(range(2, x1 - 1, 8)):
        base, lo = (P_CREAM, P_CREAM_LO) if k % 2 == 0 else (P_RED_HI, P_RED)
        R(d, x, 4, min(x + 7, x1 - 2), 30, base); R(d, x, 24, min(x + 7, x1 - 2), 30, lo)
        for j, w in enumerate((8, 6, 4)):                                        # the scalloped valance
            R(d, x + (8 - w) // 2, 31 + j, min(x + (8 - w) // 2 + w - 1, x1 - 2), 31 + j, lo)
    R(d, 2, 4, x1 - 2, 5, P_W); R(d, 2, 4, 3, 30, P_W); R(d, x1 - 3, 4, x1 - 2, 30, P_W1)
    R(d, 4, 31, x1 - 4, 49, P_GLASS_LO)
    R(d, 6, 43, x1 - 6, 43, P_WOOD_DK)
    for i, x in enumerate(range(8, x1 - 8, 5)):                                  # bottles
        if 68 < x < 92:
            continue
        c = (P_RED_HI, P_GOLD, P_W1, P_G1, P_BLUSH)[i % 5]
        h = (7, 5, 8, 6)[i % 4]
        R(d, x, 43 - h, x + 2, 42, c); d.point((x + 1, 42 - h), fill=c)
    R(d, 76, 36, 83, 43, P_SKIN); R(d, 83, 37, 83, 43, P_SKIN_LO); R(d, 76, 35, 83, 37, P_WOOD_DKR)    # whoever is serving
    R(d, 73, 44, 86, 49, P_W); R(d, 85, 44, 86, 49, P_W1); R(d, 78, 44, 81, 49, F_TEAL)
    R(d, 2, 50, x1 - 2, 53, P_WOOD_HI); R(d, 2, 50, x1 - 2, 50, P_W); R(d, 2, 53, x1 - 2, 53, P_WOOD_DK)
    R(d, 3, 54, x1 - 3, 62, P_W1)
    for x in range(3, x1 - 3, 6):
        R(d, x, 54, x, 62, P_S2)
    R(d, 3, 54, x1 - 3, 54, P_S3); R(d, 3, 60, x1 - 3, 60, P_GOLD)
    for x, c in ((18, P_RED_HI), (30, P_GOLD), (122, P_RED_HI), (136, P_W1)):    # drinks waiting on the bar
        R(d, x, 46, x + 3, 50, c); R(d, x + 1, 44, x + 2, 45, P_W)
    for x in (2, x1 - 3):
        R(d, x, 31, x + 1, 62, P_W)
    outline(im, NAVY)
    return im


def afloat_cabana(kind):
    im, d = canvas(2, 2)                 # 64 x 64: a white canopy from above, a daybed under it
    cloth, lo, hi = F_LOOKS[kind]
    R(d, 3, 8, 60, 32, P_W); R(d, 3, 26, 60, 32, P_W1)
    R(d, 6, 12, 57, 12, P_W1); R(d, 6, 20, 57, 20, P_W1)
    for x in range(3, 60, 4):
        R(d, x, 33, x + 1, 33, P_W1)
    R(d, 5, 34, 58, 44, P_GLASS_LO)
    for x in (3, 59):
        R(d, x, 33, x + 1, 61, P_W)
    R(d, 7, 44, 56, 58, cloth); R(d, 7, 44, 56, 45, hi); R(d, 7, 55, 56, 58, lo)
    R(d, 9, 40, 22, 46, P_W); R(d, 9, 46, 22, 46, P_W1)
    R(d, 41, 40, 54, 46, P_CREAM); R(d, 41, 46, 54, 46, P_CREAM_LO)
    R(d, 6, 59, 57, 61, P_WOOD_LO); R(d, 6, 61, 57, 61, P_WOOD_DK)
    outline(im, NAVY)
    return im


def afloat_table(kind):
    im, d = canvas(2, 2)                 # 64 x 64: an umbrella, a table under it and a stool on each cell
    cloth, lo, _ = F_LOOKS[kind]
    cx, cy = 32, 22
    for t in range(-12, 13):
        w = arc_w(27, 12, t)
        for x in range(cx - w, cx + w + 1):
            stripe = ((x - cx + 28) // 7) % 2 == 0
            d.point((x, cy + t), fill=(P_CREAM_LO if stripe else lo) if t > 6 else (P_CREAM if stripe else cloth))
    R(d, cx - 1, cy - 14, cx, cy - 12, P_W)
    R(d, cx - 1, cy + 13, cx, 50, P_S3); R(d, cx, cy + 13, cx, 50, P_S5)
    for t in range(-3, 4):
        w = arc_w(11, 3, t)
        R(d, cx - w, 51 + t, cx + w, 51 + t, P_WOOD_HI if t < 1 else P_WOOD_LO)
    R(d, cx - 1, 55, cx, 61, P_S5)
    for sx in (cx - 20, cx + 12):
        R(d, sx, 52, sx + 7, 54, cloth); R(d, sx, 54, sx + 7, 54, lo)
        R(d, sx + 1, 55, sx + 1, 61, P_S3); R(d, sx + 6, 55, sx + 6, 61, P_S5)
    R(d, cx - 5, 46, cx - 3, 49, P_RED_HI); R(d, cx + 3, 46, cx + 5, 49, P_GOLD)
    outline(im, NAVY)
    return im


def afloat_planter():
    im, d = canvas(1, 2)                 # 32 x 64: a small tree in a terracotta pot
    R(d, 15, 30, 16, 50, P_FUR)
    foliage(im, [(11, 31, 7, 6), (21, 29, 7, 6), (16, 21, 9, 8), (14, 35, 6, 4)], P_LEAF[1:5], seed=5)
    R(d, 9, 48, 23, 61, P_RED_HI); R(d, 8, 48, 24, 49, P_BLUSH); R(d, 21, 50, 23, 61, P_RED)
    outline(im, NAVY)
    cast(im, [(8, 62, 26, 63)])
    return im


def festoon_bulbs():
    """Where each bulb of the string hangs, in px of afloat_festoon()'s canvas."""
    out = []
    for a, b in zip(FESTOON_POSTS, FESTOON_POSTS[1:]):
        out += [(a + i, 2 + 20 * i * (b - a - i) // ((b - a) * (b - a)) + 1) for i in range(4, b - a, 8)]
    return out


def afloat_festoon():
    im, d = canvas(AFLOAT_W, 1)          # the string of bulbs, hung post to post over the back of the deck
    for a, b in zip(FESTOON_POSTS, FESTOON_POSTS[1:]):
        for i in range(b - a + 1):
            d.point((a + i, 2 + 20 * i * (b - a - i) // ((b - a) * (b - a))), fill=P_S6)
    for x, y in festoon_bulbs():
        R(d, x - 1, y, x, y + 1, P_GOLD)
    return im


SPRITES = {      # key: (builder, tileNames label)
    'sfb-clocks-station_0_0': (clocks_station, 'sfb-clocks-station'),
    'sfb-bridge-tower_0_0': (bridge_tower, 'sfb-bridge-tower'),
    'sfb-bridge-cable-w_0_0': (lambda: bridge_cable('w'), 'sfb-bridge-cable'),
    'sfb-bridge-cable-e_0_0': (lambda: bridge_cable('e'), 'sfb-bridge-cable'),
    'sfb-rowers_0_0': (rowers, 'sfb-rowers'),
    'sfb-afloat-deck_0_0': (afloat_deck, 'sfb-afloat-deck'),
    'sfb-afloat-gangway_0_0': (afloat_gangway, 'sfb-afloat-gangway'),
    'sfb-afloat-rail_0_0': (afloat_rail, 'sfb-afloat-rail'),
    'sfb-afloat-bar_0_0': (afloat_bar, 'sfb-afloat-bar'),
    'sfb-afloat-cabana-a_0_0': (lambda: afloat_cabana('a'), 'sfb-afloat-cabana'),
    'sfb-afloat-cabana-b_0_0': (lambda: afloat_cabana('b'), 'sfb-afloat-cabana'),
    'sfb-afloat-table-a_0_0': (lambda: afloat_table('a'), 'sfb-afloat-table'),
    'sfb-afloat-table-b_0_0': (lambda: afloat_table('b'), 'sfb-afloat-table'),
    'sfb-afloat-planter_0_0': (afloat_planter, 'sfb-afloat-planter'),
    'sfb-afloat-festoon_0_0': (afloat_festoon, 'sfb-afloat-festoon'),
    'sfb-lady-a_0_0': (lambda: lady('a', 0), 'sfb-lady'),
    'sfb-lady-b_0_0': (lambda: lady('b', 5), 'sfb-lady'),
    'sfb-lady-c_0_0': (lambda: lady('c', 10), 'sfb-lady'),
    'sfb-lady-d_0_0': (lambda: lady('d', 15), 'sfb-lady'),
    'sfb-mural-a_0_0': (lambda: mural('a'), 'sfb-mural'),
    'sfb-mural-b_0_0': (lambda: mural('b'), 'sfb-mural'),
    'sfb-mural-c_0_0': (lambda: mural('c'), 'sfb-mural'),
    'sfb-coffee_0_0': (coffee, 'sfb-coffee'),
    'sfb-crates_0_0': (crates, 'sfb-crates'),
    'sfb-pyramid_0_0': (pyramid, 'sfb-pyramid'),
    'sfb-spire_0_0': (spire, 'sfb-spire'),
    'sfb-cable-car_0_0': (cable_car, 'sfb-cable-car'),
    'sfb-tram_0_0': (tram, 'sfb-tram'),
    'sfb-rail-h_0_0': (rail, 'sfb-rail'),
    'sfb-oval_0_0': (oval, 'sfb-oval'),
    'sfb-goalposts_0_0': (goalposts, 'sfb-goalposts'),
    'sfb-oval-lamp-post_0_0': (light_tower, 'sfb-oval-lamp-post'),
    'sfb-fog-a_0_0': (lambda: fog('a'), 'sfb-fog'),
    'sfb-fog-b_0_0': (lambda: fog('b'), 'sfb-fog'),
    'sfb-terminal_0_0': (terminal, 'sfb-terminal'),
    'sfb-pier_0_0': (pier, 'sfb-pier'),
    'sfb-sea-lions_0_0': (sea_lions, 'sfb-sea-lions'),
    'sfb-palm_0_0': (palm, 'sfb-palm'),
    'sfb-rock_0_0': (rock, 'sfb-rock'),
    'sfb-lean-a_0_0': (lambda: leaner('a'), 'sfb-lean'),
    'sfb-lean-b_0_0': (lambda: leaner('b'), 'sfb-lean'),
    'sfb-lean-c_0_0': (lambda: leaner('c'), 'sfb-lean'),
    'sfb-lean-d_0_0': (lambda: leaner('d'), 'sfb-lean'),
    'airport-wall_0_0': (airport_wall, 'airport-wall'),
    'airport-window_0_0': (airport_window, 'airport-window'),
    'airport-gate_0_0': (airport_gate, 'airport-gate'),
    'airport-board_0_0': (airport_board, 'airport-board'),
    'airport-seats_0_0': (airport_seats, 'airport-seats'),
    'airport-security_0_0': (airport_security, 'airport-security'),
    'airport-xray_0_0': (airport_xray, 'airport-xray'),
    'airport-checkin_0_0': (airport_checkin, 'airport-checkin'),
    'airport-bar_0_0': (airport_bar, 'airport-bar'),
    'airport-trolley_0_0': (airport_trolley, 'airport-trolley'),
    'airport-carpet_0_0': (airport_carpet, 'airport-carpet'),
}

# Flat on the ground / on the water: Non-Collidables with a depth nudge under
# everything standing (see generate_hokkaido.FLAT). You walk ON these.
FLAT = {'sfb-oval_0_0': -200, 'sfb-pier_0_0': -200, 'sfb-afloat-deck_0_0': -200, 'sfb-afloat-gangway_0_0': -200}

# Lit at night (src/utils/Glows.js): spots in cells from the sprite's top left.
GLOW = {
    'sfb-afloat-bar_0_0': [{'x': x, 'y': 1.3, 'r': 1.5, 'ry': 1.0, 'a': 0.7} for x in (0.9, 2.5, 4.1)],
    'sfb-afloat-festoon_0_0': [{'x': x / C, 'y': y / C, 'r': 1.0, 'a': 0.55} for x, y in festoon_bulbs()[::2]],
}

# Tall enough to look up at: sprite family -> rows of building below the sprite
# (config game.lookUp.sprites, see "Looking up at landmarks" in hud-input-touch.md)
LOOK_UP = {'sfb-pyramid': 0, 'sfb-spire': 0}

# Whole pictures for the flight cutscene (src/AirTravel.js): centred, no tile name.
PICTURES = {'plane-interior': plane_interior, 'plane-sky': plane_sky}


SPR = 'assets/sprites'
CONFIG = 'config.json'


def save_png(im, path):
    """Write im unless the file already holds these pixels, so a rerun leaves the
    committed PNGs byte for byte as they are whatever Pillow's encoder does (#390)."""
    if os.path.exists(path):
        with Image.open(path) as old:
            if old.size == im.size and old.convert('RGBA').tobytes() == im.convert('RGBA').tobytes():
                return False
    im.save(path)
    return True


def main():
    built = {}
    for key, (fn, _) in SPRITES.items():
        im = fn()
        built[key] = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    for key, im in river_tiles().items():        # recoloured from sprites that are already 2x
        built[key] = im
    for key, im in built.items():
        save_png(im, f'{SPR}/{key}.png')
        print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')
    pictures = {}
    for key, fn in PICTURES.items():
        im = fn()
        pictures[key] = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        save_png(pictures[key], f'{SPR}/{key}.png')
        print(f'{key}: {pictures[key].width}x{pictures[key].height}px')

    cfg = json.load(open(CONFIG))
    for key, im in built.items():
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        if key in FLAT:
            cfg['spriteMetadata'][key]['depthBias'] = FLAT[key]
        if key in GLOW:
            cfg['spriteMetadata'][key]['glow'] = GLOW[key]
        cfg.setdefault('tileNames', {})[key] = SPRITES[key][1] if key in SPRITES else 'sfb-river'
    for key in pictures:
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 0.5, 'anchorY': 0.5}
    cfg['game']['lookUp']['sprites'].update(LOOK_UP)
    json.dump(cfg, open(CONFIG, 'w'), indent=2, sort_keys=True)

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        ims = list(built.values()) + list(pictures.values())
        rows, x, y, rowh, width = [], 16, 16, 0, 2000
        for im in ims:
            if x + im.width + 16 > width:
                x, y, rowh = 16, y + rowh + 16, 0
            rows.append((im, x, y))
            x += im.width + 16
            rowh = max(rowh, im.height)
        sheet = Image.new('RGBA', (width, y + rowh + 16), rgb('8fb07a'))
        for im, x, y in rows:
            sheet.alpha_composite(im, (x, y))
        sheet.save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
