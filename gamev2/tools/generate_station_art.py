#!/usr/bin/env python3
"""generate_station_art.py — the station interior's walls, ticket gates, signs
and the in-station 7-Eleven kiosk (issue #206): the pieces the GuttyKreum Train
Station pack does not have (tools/extract_station.py cuts the ones it has).

In the house look (#327; "House look: GuttyKreum" in docs/generators-and-checks.md):
every colour is one the GuttyKreum sheets use, under this file's own palette
(EDGE ... BAND below), outlined in the pack's navy and lit from the upper left,
with nothing lit: screens and cases are dark glass with a slanted glare
(generate_sendai_art.pane), a lamp is the pack's dim gold. Drawn by rectangles
and points at half size (32px a cell) and pixel-doubled. Nothing reads a system font: the
text is set in the game's own fonts (fonts/PressStart2P-Regular.ttf, and
fonts/PixelMplus12-Grid.ttf for Japanese at its native 12px), so a re-run is
byte-identical on any machine.

  station-wall-orange / -green   back wall behind the track, 1x2, the line's
                                 colour as its band (main line / branch line)
  station-wall-front             the front wall seen from inside, 1x2
  station-concourse              the concourse's floor tile
  station-gate, -gate-end-w/-e   a ticket gate you walk through (1x2, feet on
                                 the gate row) and the cabinet halves that end
                                 a row of them
  station-gate-shut              a gate that is shut, its lamps red, its flaps
                                 out (issue #502: a hall with no train)
  station-ticket-machines        3x2 bank of ticket machines under a fare map
  station-kiosk                  4x3 7-Eleven kiosk: its counter sells
                                 (src/utils/Interactions.js)
  station-pillar                 1x2 concourse column
  station-lamp-post              1x2 platform lamp (lit at night: DayNight
                                 puts a halo on every *lamp-post* tile)
  station-clock, -departures, -exit-sign, -platform-sign
                                 hanging signs (Tops layer); -departures-none
                                 says 運休 NO SERVICE (issue #502)
  station-door-mark              where the train's doors stop (Over Floor)
  station-lockers                2x2 coin lockers
  station-stamp-stand            1x1 the station's commemorative stamp on its desk,
                                 the ink pad beside it and a stamped slip on the front
                                 (issue #561: the stamp rally, src/Rally.js)
  station-name-<town>            3x1 name board for EVERY station in
                                 generate_stations.py's STATIONS table, with
                                 the Japanese name from STATION_JA when it has
                                 one — a new station gets its board by
                                 re-running this tool; and Asahikawa's, which
                                 is not one any more (issue #502)

Run from gamev2/:  python3 tools/generate_station_art.py [--preview out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames.
"""
import ast
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

from house_look import rgb
from generate_sendai_art import pane

C = 32      # canvas px per cell (doubled on save)

# The old palette and box(), kept with their values only for generate_konbini_art.py,
# which imports them until #340 redraws it. Nothing in this file draws with them
# (--preview's SLATE background excepted): the station uses the palette further down.
INK = (38, 43, 68)
SLATE, SLATE_DARK = (95, 107, 133), (74, 84, 110)
STEEL_LIGHT, STEEL, STEEL_DARK = (198, 203, 216), (150, 158, 178), (104, 113, 140)
CREAM, CREAM_SHADE, CREAM_DARK = (236, 229, 210), (208, 199, 180), (170, 162, 150)
WHITE, OFFWHITE = (250, 250, 246), (226, 228, 234)
VOID = (16, 18, 30)
ORANGE, ORANGE_DARK = (217, 106, 60), (168, 76, 48)
GREEN, GREEN_DARK = (112, 150, 84), (78, 112, 66)
RED, RED_DARK = (206, 62, 58), (150, 44, 52)
YELLOW, YELLOW_DARK = (240, 196, 60), (190, 146, 44)
BLUE, BLUE_DARK, CYAN = (62, 96, 168), (44, 66, 122), (126, 200, 232)
LED_AMBER, LED_GREEN = (255, 170, 40), (120, 230, 110)
LINE = {'train-orange': (ORANGE, ORANGE_DARK), 'train-green': (GREEN, GREEN_DARK)}

_FONTS = {}


def font(name, size):
    if (name, size) not in _FONTS:
        _FONTS[name, size] = ImageFont.truetype(f'fonts/{name}.ttf', size)
    return _FONTS[name, size]


def latin(size=8):
    return font('PressStart2P-Regular', size)


def kana(size=12):
    return font('PixelMplus12-Grid', size)


def new(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.fontmode = '1'        # no anti-aliasing: pixel fonts stay pixels
    return im, d


def box(d, x0, y0, x1, y1, fill, outline=INK):
    """A filled rectangle with an ink outline; corners inclusive."""
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def text_w(d, s, f):
    return int(d.textlength(s, font=f))


def text(d, x, y, s, f, fill):
    """Text with its top-left ink pixel at (x, y), whatever the font's bearings."""
    l, t, _, _ = d.textbbox((0, 0), s, font=f)
    d.text((x - l, y - t), s, font=f, fill=fill)


def text_size(d, s, f):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    return r - l, b - t


def label(d, x, y, s, f, fill, shadow=None):
    """text, over a (+1,+1) shadow when one is given (light text on a dark face)."""
    if shadow is not None:
        text(d, x + 1, y + 1, s, f, shadow)
    text(d, x, y, s, f, fill)


def centred(d, cx, y, s, f, fill, shadow=None):
    w, _ = text_size(d, s, f)
    label(d, cx - w // 2, y, s, f, fill, shadow)


# ---- the house look (#327) -----------------------------------------------------
# Every colour below is one the GuttyKreum sheets use. The kit is outlined in the
# pack's navy, lit from the upper left, and nothing in it is lit: a lamp is the
# pack's dim gold, a signal its green, a screen or a case dark glass (pane).

EDGE, NIGHT = rgb('172459'), rgb('080d16')                  # the outline; the dark behind the front wall
RAIL_INK, RAIL = rgb('0a1627'), rgb('d4c9f4')               # the pack's tube railing (extract_station.py)
TILE_HI, TILE, TILE_LO, TILE_DK = rgb('fafcfd'), rgb('dae2e4'), rgb('bcc7cc'), rgb('a4b0b5')
STONE_HI, STONE, STONE_LO, STONE_DK = rgb('fafcfd'), rgb('e4cecc'), rgb('d7b6ab'), rgb('be9e8c')
METAL_HI, METAL, METAL_LO, METAL_DK = rgb('ecfaff'), rgb('adb2c2'), rgb('848295'), rgb('646e86')   # the trains' steel
IRON_HI, IRON, IRON_LO = rgb('78768a'), rgb('5f6177'), rgb('47485d')
GOLD_HI, GOLD, GOLD_LO = rgb('f3d890'), rgb('c6a663'), rgb('a7843b')
SKY_HI, SKY, NAVY, NAVY_LO = rgb('7db9fa'), rgb('588cc6'), rgb('425faa'), rgb('314b8e')
RUST_HI, RUST, RUST_LO, RUST_DK = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')       # the 7-Eleven's
TEAL_HI, TEAL, TEAL_LO = rgb('93c297'), rgb('508582'), rgb('4a6262')
GO, GO_HI = rgb('83af6f'), rgb('93c297')                    # a signal that is on, not glowing
GLASS, GLASS_LO, GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')                               # pane()'s
PANEL, PANEL_HI = rgb('1b1e2a'), rgb('3c3a4c')
PAINT, PAINT_LO = rgb('ecfaff'), rgb('b7c3e3')
SHADE = rgb('2a3151')[:3] + (90,)
# a line's colour is its train's (extract_train.py): (lit, base, shaded)
BAND = {'train-orange': (rgb('ef9c78'), rgb('c66347'), rgb('8d3d29')),
        'train-green': (rgb('b2ad73'), rgb('718a45'), rgb('506d33'))}


def R(d, x0, y0, x1, y1, fill):
    """A filled rectangle, corners inclusive; nothing when it is empty."""
    if x1 >= x0 and y1 >= y0:
        d.rectangle([x0, y0, x1, y1], fill=fill)


def block(d, x0, y0, x1, y1, base, hi, lo, edge=EDGE):
    """A box lit from the upper left: outlined, its inner top row and left column
    hi, its inner bottom row and right column lo."""
    R(d, x0, y0, x1, y1, edge)
    R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, base)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, hi)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1 - 1, hi)
    R(d, x0 + 1, y1 - 1, x1 - 1, y1 - 1, lo)
    R(d, x1 - 1, y0 + 1, x1 - 1, y1 - 1, lo)


def disc(d, cx, cy, r, fill):
    """A round, by rows (no Pillow ellipse)."""
    for dy in range(-r, r + 1):
        w = math.isqrt(r * r + r - dy * dy)
        R(d, cx - w, cy + dy, cx + w, cy + dy, fill)


def hangers(d, xs, y1):
    """The rods a sign hangs by, lit on their west side."""
    for x in xs:
        R(d, x, 0, x, y1, IRON)
        R(d, x + 1, 0, x + 1, y1, IRON_LO)


# ---- walls and floor -----------------------------------------------------------

def wall(line):
    lit, base, shaded = BAND[line]

    def draw():
        im, d = new(C, 2 * C)
        for y, col in enumerate((EDGE, IRON_HI, IRON, IRON_LO)):        # the ceiling's edge
            R(d, 0, y, 31, y, col)
        R(d, 0, 4, 31, 27, STONE)                                       # plaster tiles, running bond
        R(d, 0, 4, 31, 4, STONE_DK)
        R(d, 0, 5, 31, 5, STONE_LO)
        R(d, 0, 16, 31, 16, STONE_LO)
        R(d, 0, 17, 31, 17, STONE_HI)
        for x in (15, 31):
            R(d, x, 6, x, 15, STONE_LO)
        for x in (7, 23):
            R(d, x, 18, x, 27, STONE_LO)
        for y, col in zip(range(28, 36), (EDGE, lit, base, base, base, base, shaded, EDGE)):   # the line's band
            R(d, 0, y, 31, y, col)
        R(d, 0, 36, 31, 55, TILE)                                       # the white-tile dado
        R(d, 0, 36, 31, 36, TILE_DK)
        R(d, 0, 37, 31, 37, TILE_LO)
        R(d, 0, 46, 31, 46, TILE_LO)
        R(d, 0, 47, 31, 47, TILE_HI)
        for x in (7, 23):
            R(d, x, 38, x, 45, TILE_LO)
        for x in (15, 31):
            R(d, x, 48, x, 55, TILE_LO)
        for y, col in zip(range(56, 64), (EDGE, IRON_HI, IRON, IRON, IRON, IRON, IRON_LO, EDGE)):   # skirting
            R(d, 0, y, 31, y, col)
        return im
    return draw


def wall_front():
    """The front wall from inside: all you see is its coping; the rest is dark."""
    im, d = new(C, 2 * C)
    R(d, 0, 0, 31, 63, NIGHT)
    R(d, 0, 0, 31, 0, EDGE)
    R(d, 0, 1, 31, 1, TILE_HI)
    R(d, 0, 2, 31, 7, TILE)
    R(d, 0, 2, 0, 7, TILE_LO)
    R(d, 0, 8, 31, 8, TILE_DK)
    R(d, 0, 9, 31, 9, EDGE)
    R(d, 0, 10, 31, 13, METAL_DK)                                       # its face, in shade
    R(d, 0, 14, 31, 14, IRON_LO)
    R(d, 0, 15, 31, 15, EDGE)
    return im


def concourse():
    """Terrazzo pavers, each lit along its top edge."""
    im, d = new(C, C)
    R(d, 0, 0, 31, 31, TILE_LO)
    for y in (1, 17):
        R(d, 0, y, 31, y, TILE)
    for a in (0, 16):
        R(d, a, 0, a, 31, TILE_DK)
        R(d, 0, a, 31, a, TILE_DK)
    rng, n = random.Random(327), 0
    while n < 9:
        x, y = rng.randrange(32), rng.randrange(32)
        if x % 16 > 1 and y % 16 > 1:
            d.point((x, y), fill=TILE if n % 3 == 0 else TILE_DK)
            n += 1
    return im


# ---- ticket gates --------------------------------------------------------------

def _cabinet(d, x0, x1, lamp=(GO, GO_HI)):
    """One gate cabinet between x0..x1 (canvas columns, may run off the tile); `lamp` its light, (base, lit)."""
    R(d, x0 + 1, 61, x1 + 1, 61, SHADE)                                 # its shadow on the floor
    block(d, x0, 26, x1, 47, METAL, METAL_HI, METAL_LO)                 # top
    R(d, x0 + 2, 30, x1 - 2, 33, EDGE)                                  # ticket slot
    R(d, x0 + 3, 31, x1 - 3, 32, GLASS)
    R(d, x0 + 2, 39, x1 - 2, 44, EDGE)                                  # IC reader
    R(d, x0 + 3, 40, x1 - 3, 43, NAVY)
    R(d, x0 + 3, 40, x1 - 3, 40, SKY_HI)
    R(d, x0 + 3, 43, x1 - 3, 43, NAVY_LO)
    block(d, x0, 47, x1, 60, METAL_LO, METAL, METAL_DK)                 # front
    R(d, x0 + 1, 57, x1 - 1, 59, METAL_DK)
    R(d, x0 + 3, 50, x1 - 3, 54, EDGE)                                  # go light
    R(d, x0 + 4, 51, x1 - 4, 53, lamp[0])
    R(d, x0 + 4, 51, x1 - 4, 51, lamp[1])


def gate():
    """A ticket gate: half a cabinet either side (two gates side by side make
    one whole cabinet between them), the open flaps, and the walk-through."""
    im, d = new(C, 2 * C)
    _cabinet(d, -7, 6)
    _cabinet(d, 25, 38)
    for x0, x1 in ((7, 10), (21, 24)):                                  # retracted flaps
        R(d, x0, 36, x1, 45, EDGE)
        R(d, x0 + 1, 37, x1 - 1, 44, SKY)
        R(d, x0 + 1, 37, x0 + 1, 44, SKY_HI)
        R(d, x0 + 1, 37, x1 - 1, 37, TILE_HI)
        R(d, x0 + 1, 44, x1 - 1, 44, NAVY)
    return im


def gate_shut():
    """A ticket gate that is shut (issue #502: a hall where no train stops): the gate's cabinets with their lamps
    red, and the two flaps drawn out across the walk-through to meet in the middle."""
    im, d = new(C, 2 * C)
    stop = (RUST, RUST_HI)
    _cabinet(d, -7, 6, stop)
    _cabinet(d, 25, 38, stop)
    for x0, x1 in ((7, 16), (15, 24)):                                  # the flaps, out and meeting
        R(d, x0, 36, x1, 45, EDGE)
        R(d, x0 + 1, 37, x1 - 1, 44, SKY)
        R(d, x0 + 1, 37, x1 - 1, 37, TILE_HI)
        R(d, x0 + 1, 44, x1 - 1, 44, NAVY)
    R(d, 15, 36, 16, 45, EDGE)                                          # where they meet
    R(d, 8, 40, 23, 41, RUST)                                           # the red band across them
    return im


def gate_end(side):
    """The cell beside a row of gates: the other half of the last cabinet, and
    the pack's tube railing (station-railing-mid's two rails, on its rows)
    running on from it."""
    def draw():
        im, d = new(C, 2 * C)
        for y in (42, 52):
            R(d, 0, y, 31, y + 5, RAIL_INK)
            R(d, 0, y + 2, 31, y + 3, RAIL)
        if side == 'w':
            _cabinet(d, 25, 38)
        else:
            _cabinet(d, -7, 6)
        return im
    return draw


# ---- furniture -----------------------------------------------------------------

def ticket_machines():
    im, d = new(3 * C, 2 * C)
    orange, green = BAND['train-orange'], BAND['train-green']
    block(d, 0, 0, 95, 30, TILE, TILE_HI, TILE_LO)                      # the fare map
    R(d, 1, 1, 94, 13, NAVY)
    R(d, 1, 1, 94, 1, SKY)
    R(d, 1, 13, 94, 13, NAVY_LO)
    label(d, 4, 2, 'きっぷ', kana(), TILE_HI, NAVY_LO)
    label(d, 46, 4, 'TICKET', latin(), TILE_HI, NAVY_LO)
    R(d, 1, 14, 94, 14, TILE_DK)
    lines = ((18, orange[1], (6, 20, 36, 52, 70, 88)), (22, green[1], (12, 28, 44)),
             (26, SKY, (30, 48, 62, 80)))
    for y, col, xs in lines:
        R(d, xs[0], y, xs[-1], y, col)
    for i in range(9):                                                  # two branches join the line above
        d.point((28 + i, 22 - (i + 1) // 2), fill=green[1])
        d.point((62 + i, 26 - i), fill=SKY)
    for y, _, xs in lines:
        for x in xs:
            R(d, x - 1, y - 1, x + 1, y + 1, EDGE)
            d.point((x, y), fill=TILE_HI)
    for i in range(3):                                                  # three machines
        x = i * 32
        block(d, x, 30, x + 31, 63, METAL, METAL_HI, METAL_LO)
        R(d, x + 1, 31, x + 30, 31, METAL)                              # the map's shade
        R(d, x + 4, 33, x + 19, 45, EDGE)                               # touch screen
        pane(d, x + 5, 34, x + 18, 44, 9)
        R(d, x + 6, 35, x + 17, 36, SKY)
        for bx in (6, 11, 16):
            R(d, x + bx, 38, x + bx + 2, 40, GOLD)
            R(d, x + bx, 38, x + bx + 2, 38, GOLD_HI)
            R(d, x + bx, 42, x + bx + 2, 43, TILE)
        R(d, x + 22, 33, x + 28, 37, EDGE)                              # coin slot
        R(d, x + 23, 34, x + 27, 36, GLASS)
        R(d, x + 23, 34, x + 27, 34, GOLD)
        block(d, x + 22, 40, x + 28, 45, METAL_LO, METAL, METAL_DK)     # note slot
        R(d, x + 24, 42, x + 26, 42, GLASS)
        R(d, x + 4, 48, x + 27, 54, EDGE)                               # ticket / change tray
        R(d, x + 5, 49, x + 26, 53, PANEL)
        R(d, x + 5, 52, x + 26, 53, IRON_LO)
        R(d, x + 2, 57, x + 29, 60, green[1])                           # the line's stripe
        R(d, x + 2, 57, x + 29, 57, green[0])
        R(d, x + 2, 60, x + 29, 60, green[2])
    return im


def stripes(d, x0, x1, y):
    """The 7-Eleven's three stripes, as on the street store."""
    for top, rows, col, low in ((y, 4, RUST_HI, RUST), (y + 5, 5, TEAL, TEAL_LO), (y + 11, 4, RUST_LO, RUST_DK)):
        R(d, x0, top, x1, top + rows - 1, col)
        R(d, x0, top + rows - 1, x1, top + rows - 1, low)


STOCK = ((RUST_LO, RUST_HI), (GOLD, GOLD_HI), (NAVY, SKY), (TEAL, TEAL_HI), (RUST_HI, TILE_HI),
         (TILE, TILE_HI), (SKY, TILE_HI))


def kiosk():
    """The in-station 7-Eleven: a striped fascia, the open booth with stocked
    shelves, and the counter you buy at. 4x3 cells, solid."""
    im, d = new(4 * C, 3 * C)
    W = 4 * C
    # roof edge + fascia
    block(d, 0, 0, W - 1, 4, METAL_LO, METAL, METAL_DK)
    block(d, 0, 4, W - 1, 27, TILE_HI, TILE_HI, TILE)
    stripes(d, 1, W - 2, 7)
    R(d, 1, 25, W - 2, 26, TILE)
    # the logo plate: the 7 with the name's band across it
    block(d, 22, 5, 42, 26, TILE_HI, TILE_HI, TILE)
    R(d, 26, 8, 38, 10, RUST_HI)
    R(d, 26, 10, 38, 10, RUST_LO)
    for x0, y0, x1, y1 in ((34, 11, 37, 14), (32, 15, 35, 18), (30, 19, 33, 23)):
        R(d, x0, y0, x1, y1, RUST_LO)
    R(d, 24, 13, 40, 17, TILE_HI)
    R(d, 24, 14, 40, 16, TEAL)
    R(d, 24, 16, 40, 16, TEAL_LO)
    block(d, 46, 8, 110, 22, TILE_HI, TILE_HI, TILE)
    centred(d, 78, 12, 'ELEVEn', latin(), TEAL_LO)
    # booth: dark inside, the fascia's shade, three shelves of stock
    R(d, 0, 27, W - 1, 66, EDGE)
    R(d, 1, 28, W - 2, 65, IRON_LO)
    R(d, 6, 28, W - 7, 30, PANEL_HI)
    for row, y in enumerate((30, 42, 54)):
        R(d, 7, y + 9, W - 8, y + 9, METAL)
        R(d, 7, y + 10, W - 8, y + 10, METAL_DK)
        R(d, 7, y + 11, W - 8, y + 11, PANEL_HI)
        x, i = 9, row * 5
        while x < W - 14:
            wdt = (3, 4, 2, 5)[(i + row) % 4]
            hgt = (7, 6, 8, 5)[(i * 3 + row) % 4]
            body, top = STOCK[i % len(STOCK)]
            R(d, x, y + 9 - hgt, x + wdt - 1, y + 8, body)
            R(d, x, y + 9 - hgt, x + wdt - 1, y + 9 - hgt, top)
            x += wdt + 1
            i += 1
    # side posts
    block(d, 0, 27, 5, 95, TILE, TILE_HI, TILE_LO)
    block(d, W - 6, 27, W - 1, 95, TILE, TILE_HI, TILE_LO)
    # counter: top, then the front with its stripes; register, hot case, papers
    block(d, 3, 66, W - 4, 74, TILE, TILE_HI, TILE_LO)
    block(d, 3, 74, W - 4, 95, TILE, TILE_HI, TILE_LO)
    stripes(d, 5, W - 6, 77)
    R(d, 5, 93, W - 6, 93, TILE_LO)
    block(d, 12, 58, 30, 70, METAL_DK, METAL_LO, IRON_LO)               # register
    R(d, 14, 54, 26, 60, EDGE)
    R(d, 15, 55, 25, 59, GLASS)
    R(d, 15, 55, 25, 55, GLASS_LO)
    for x in (17, 20, 23):
        R(d, x, 57, x + 1, 58, TEAL_HI)
    R(d, 14, 63, 28, 67, METAL)
    for x in (16, 19, 22, 25):
        R(d, x, 63, x, 67, METAL_LO)
    R(d, 14, 65, 28, 65, METAL_LO)
    block(d, 84, 52, 116, 70, METAL, TILE_HI, METAL_LO)                 # hot food case: dark glass, not lit
    R(d, 86, 54, 114, 66, EDGE)
    pane(d, 87, 55, 113, 65, 11)
    R(d, 87, 60, 113, 60, IRON_LO)
    for x in (89, 97, 105):
        for y in (57, 62):
            R(d, x, y, x + 5, y + 2, GOLD)
            R(d, x + 1, y, x + 4, y, GOLD_HI)
            R(d, x, y + 2, x + 5, y + 2, GOLD_LO)
    for i, col in enumerate((TILE_HI, TILE, TILE_HI, SKY, GOLD)):       # papers on the counter
        x = 40 + i * 8
        R(d, x, 62, x + 6, 70, EDGE)
        R(d, x + 1, 63, x + 5, 69, col)
        R(d, x + 2, 65, x + 4, 65, IRON_LO)
        R(d, x + 2, 67, x + 4, 67, TILE_LO)
    block(d, 40, 76, 88, 91, NAVY, SKY, GLASS)                          # the sign on the counter front
    centred(d, 64, 78, 'キオスク', kana(), TILE_HI, EDGE)
    return im


def pillar():
    im, d = new(C, 2 * C)
    R(d, 5, 63, 28, 63, SHADE)                                          # its shadow
    R(d, 26, 60, 28, 62, SHADE)
    R(d, 8, 7, 23, 56, EDGE)                                            # the round shaft
    x = 9
    for n, col in ((2, STONE_HI), (6, STONE), (3, STONE_LO), (3, STONE_DK)):
        R(d, x, 8, x + n - 1, 55, col)
        x += n
    R(d, 9, 8, 22, 8, STONE_DK)                                         # the capital's shade
    R(d, 8, 18, 23, 25, EDGE)                                           # the band the signs hang on
    x = 9
    for n, col in ((1, SKY_HI), (1, SKY), (8, NAVY), (4, NAVY_LO)):
        R(d, x, 19, x + n - 1, 24, col)
        x += n
    block(d, 5, 2, 26, 7, METAL, METAL_HI, METAL_LO)                    # capital
    block(d, 6, 54, 25, 62, METAL_LO, METAL, METAL_DK)                  # plinth
    return im


def lamp_post():
    """A platform lamp: a slim steel post with a twin head, its lamps the pack's
    dim gold (DayNight gives it its halo at night)."""
    im, d = new(C, 2 * C)
    R(d, 10, 63, 23, 63, SHADE)
    R(d, 14, 13, 17, 58, EDGE)                                          # post
    R(d, 15, 14, 15, 57, METAL)
    R(d, 16, 14, 16, 57, METAL_DK)
    block(d, 4, 6, 27, 13, METAL_DK, METAL_LO, IRON_LO)                 # head
    R(d, 5, 10, 26, 12, GOLD)
    R(d, 5, 10, 26, 10, GOLD_HI)
    R(d, 5, 12, 26, 12, GOLD_LO)
    R(d, 15, 10, 16, 12, METAL_DK)
    block(d, 11, 56, 20, 62, METAL_DK, METAL_LO, IRON_LO)               # base
    return im


def clock():
    im, d = new(C, C)
    hangers(d, (15,), 4)
    block(d, 6, 5, 25, 28, IRON, IRON_HI, IRON_LO)
    disc(d, 15, 16, 9, EDGE)
    disc(d, 15, 16, 8, TILE_HI)
    for dy in range(1, 9):                                              # the rim's shade, lower right
        w = math.isqrt(72 - dy * dy)
        d.point((15 + w, 16 + dy), fill=TILE_LO)
        if dy > 4:
            R(d, 15 + max(w - 2, 0), 16 + dy, 15 + w, 16 + dy, TILE_LO)
    for x, y in ((15, 9), (15, 23), (8, 16), (22, 16)):
        d.point((x, y), fill=IRON_LO)
    for i in range(1, 6):                                               # ten past ten, like every clock in a shop
        d.point((15 - i, 16 - (3 * i + 2) // 5), fill=EDGE)
    for i in range(1, 7):
        d.point((15 + (2 * i + 1) // 3, 16 - i), fill=EDGE)
    for i in range(1, 6):
        d.point((15 + i, 16 + (i + 1) // 2), fill=RUST_LO)
    d.point((15, 16), fill=EDGE)
    return im


def departures():
    """The hanging departures board over the gates: dark glass, unlit text."""
    im, d = new(4 * C, C)
    hangers(d, (10, 117), 3)
    block(d, 0, 3, 127, 31, METAL_DK, METAL, IRON_LO)
    R(d, 2, 5, 125, 29, EDGE)
    R(d, 3, 6, 124, 28, PANEL)
    for k in (40, 86):                                                  # a glare across the glass
        for t in range(23):
            d.point((k + t, 28 - t), fill=GLASS)
    text(d, 5, 7, '発車', kana(), GOLD)
    text(d, 33, 9, 'DEPARTURES', latin(), GOLD)
    R(d, 4, 18, 123, 18, PANEL_HI)
    text(d, 5, 19, '電車がまいります', kana(), GO)
    text(d, 105, 21, '>>', latin(), GO)
    return im


def departures_none():
    """The departures board of a hall where no train stops (issue #502): line one as departures(), line two
    運休 NO SERVICE, dim, and no arrows."""
    im, d = new(4 * C, C)
    hangers(d, (10, 117), 3)
    block(d, 0, 3, 127, 31, METAL_DK, METAL, IRON_LO)
    R(d, 2, 5, 125, 29, EDGE)
    R(d, 3, 6, 124, 28, PANEL)
    for k in (40, 86):                                                  # a glare across the glass
        for t in range(23):
            d.point((k + t, 28 - t), fill=GLASS)
    text(d, 5, 7, '発車', kana(), GOLD)
    text(d, 33, 9, 'DEPARTURES', latin(), GOLD)
    R(d, 4, 18, 123, 18, PANEL_HI)
    text(d, 5, 19, '運休', kana(), RUST_LO)
    text(d, 33, 21, 'NO SERVICE', latin(), RUST_LO)
    return im


def exit_sign():
    im, d = new(2 * C, C)
    hangers(d, (8, 54), 6)
    block(d, 1, 6, 62, 24, GOLD, GOLD_HI, GOLD_LO)
    text(d, 4, 9, '出口', kana(), EDGE)
    text(d, 30, 11, 'EXIT', latin(), EDGE)
    return im


def platform_sign():
    im, d = new(2 * C, C)
    hangers(d, (8, 54), 6)
    block(d, 1, 6, 62, 24, NAVY, SKY, NAVY_LO)
    disc(d, 11, 15, 7, EDGE)
    disc(d, 11, 15, 6, TILE_HI)
    text(d, 9, 12, '1', latin(), EDGE)
    label(d, 22, 9, 'のりば', kana(), TILE_HI, EDGE)
    return im


def door_mark():
    """Painted on the platform where a door of the train stops, a little worn."""
    im, d = new(C, C)
    for box_ in ((4, 2, 27, 3), (4, 2, 5, 16), (26, 2, 27, 16)):
        R(d, *box_, PAINT)
    for box_ in ((6, 3, 25, 3), (5, 4, 5, 16), (27, 4, 27, 16)):
        R(d, *box_, PAINT_LO)
    for cx in (11, 20):
        for i in range(4):
            R(d, cx - i, 7 + i, cx + i, 7 + i, PAINT)
            d.point((cx + i, 7 + i), fill=PAINT_LO)
        R(d, cx - 1, 11, cx + 1, 15, PAINT)
        R(d, cx + 1, 11, cx + 1, 15, PAINT_LO)
        R(d, cx - 1, 15, cx + 1, 15, PAINT_LO)
    return im


def lockers():
    im, d = new(2 * C, 2 * C)
    R(d, 2, 62, 63, 62, SHADE)
    R(d, 63, 16, 63, 61, SHADE)
    block(d, 1, 6, 62, 14, METAL, METAL_HI, METAL_LO)                   # top
    R(d, 1, 14, 62, 61, EDGE)
    R(d, 2, 15, 61, 60, METAL_DK)
    orange, green = BAND['train-orange'], BAND['train-green']
    for cx in range(4):
        for cy in range(3):
            x, y = 3 + cx * 15, 16 + cy * 15
            base, hi, lo = (TILE, TILE_HI, TILE_DK) if cy < 2 else (METAL, METAL_HI, METAL_LO)
            R(d, x, y, x + 13, y + 13, base)
            R(d, x, y, x + 13, y, hi)
            R(d, x, y, x, y + 13, hi)
            R(d, x, y + 13, x + 13, y + 13, lo)
            R(d, x + 13, y, x + 13, y + 13, lo)
            R(d, x + 3, y + 3, x + 6, y + 3, METAL_LO)                  # number plate
            lit, col = (green[0], green[1]) if (cx + cy) % 3 == 0 else (orange[0], orange[1])
            R(d, x + 9, y + 5, x + 12, y + 9, EDGE)                     # the lock: green when free
            R(d, x + 10, y + 6, x + 11, y + 8, col)
            d.point((x + 10, y + 6), fill=lit)
    return im


def name_board(label, ja, line):
    """A station name board: Japanese over romaji when there is a Japanese
    name, the line's colour along the bottom, an arrow each way."""
    lit, base, shaded = BAND[line]

    def draw():
        im, d = new(3 * C, C)
        R(d, 4, 31, 94, 31, SHADE)
        R(d, 94, 3, 94, 31, SHADE)
        block(d, 2, 1, 93, 30, TILE_HI, TILE_HI, TILE)
        R(d, 3, 24, 92, 28, base)
        R(d, 3, 24, 92, 24, lit)
        R(d, 3, 28, 92, 28, shaded)
        for x, s in ((6, -1), (89, 1)):                                 # the next-stop arrows
            for i in range(3):
                R(d, x - s * i, 26 - i, x - s * i, 26 + i, TILE_HI)
        name = label.upper()
        if text_size(d, name, latin())[0] > 86:                         # a long name: mixed case, narrower face
            name, f = label, kana()
        else:
            f = latin()
        if ja:
            centred(d, 48, 2, ja, kana(), EDGE)
            centred(d, 48, 15 if f is latin() else 13, name, f, EDGE)
        else:
            centred(d, 48, 8 if f is latin() else 6, name, f, EDGE)
        return im
    return draw


# ---- the stations table ----------------------------------------------------------

def stations_table():
    """(STATIONS, STATION_JA) as written in generate_stations.py, read without
    running it (it rebuilds rooms on import)."""
    tree = ast.parse(open('tools/generate_stations.py').read())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and \
                getattr(node.targets[0], 'id', None) in ('STATIONS', 'STATION_JA'):
            found[node.targets[0].id] = ast.literal_eval(node.value)
    return found['STATIONS'], found.get('STATION_JA', {})


def short_label(label):
    return label[:-len(' Station')] if label.endswith(' Station') else label


def name_key(station_key):
    """Sprite family of a station's name board: TokyoStation -> station-name-tokyo."""
    town = station_key[:-len('Station')] if station_key.endswith('Station') else station_key
    return f'station-name-{town.lower()}'


def stamp_stand():
    """The eki stamp (#561): a small desk on the concourse with the station's rubber stamp in its holder,
    the ink pad open beside it, and on the desk's red front a slip printed with the stamp's red ring."""
    im, d = new(C, C)
    R(d, 4, 29, 27, 31, SHADE)                                          # its shadow
    block(d, 3, 9, 28, 16, STONE, STONE_HI, STONE_LO)                   # the desk top
    block(d, 4, 16, 27, 28, RUST, RUST_HI, RUST_LO)                     # its front
    block(d, 10, 18, 21, 27, TILE_HI, TILE_HI, TILE)                    # a slip on it, stamped
    disc(d, 15, 22, 3, RUST)
    disc(d, 15, 22, 1, TILE_HI)
    block(d, 6, 2, 13, 11, METAL_DK, METAL_LO, IRON_LO)                 # the stamp in its holder
    R(d, 8, 0, 11, 2, IRON)
    block(d, 16, 6, 26, 11, IRON_LO, IRON, PANEL)                       # the ink pad, lid up
    R(d, 18, 8, 24, 9, RUST_DK)
    return im


def sprites():
    out = {
        'station-wall-orange': wall('train-orange'),
        'station-wall-green': wall('train-green'),
        'station-wall-front': wall_front,
        'station-concourse': concourse,
        'station-gate': gate,
        'station-gate-shut': gate_shut,
        'station-gate-end-w': gate_end('w'),
        'station-gate-end-e': gate_end('e'),
        'station-ticket-machines': ticket_machines,
        'station-kiosk': kiosk,
        'station-pillar': pillar,
        'station-lamp-post': lamp_post,
        'station-clock': clock,
        'station-departures': departures,
        'station-departures-none': departures_none,
        'station-exit-sign': exit_sign,
        'station-platform-sign': platform_sign,
        'station-door-mark': door_mark,
        'station-lockers': lockers,
        'station-stamp-stand': stamp_stand,
    }
    stations, ja = stations_table()
    for key, st in stations.items():
        out[name_key(key)] = name_board(short_label(st['label']), st.get('ja') or ja.get(key),
                                        st.get('train', 'train-orange'))
    # Asahikawa Station's hall (issue #502), where no train stops: its board is no longer a STATIONS row (#446),
    # and the concourse behind the hall's doors hangs it (generate_houses.py CONCOURSE)
    out['station-name-asahikawa'] = name_board('Asahikawa', '旭川', 'train-green')
    return out


def save_png(im, path):
    """Write im unless the file already holds these pixels, so a rerun leaves the
    committed PNGs byte for byte as they are whatever Pillow's encoder does (#404, as #390)."""
    if os.path.exists(path):
        with Image.open(path) as old:
            if old.size == im.size and old.convert('RGBA').tobytes() == im.convert('RGBA').tobytes():
                return False
    im.save(path)
    return True


def main():
    built = {}
    for name, fn in sprites().items():
        im = fn()
        built[name] = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    cfg = json.load(open('config.json'))
    for name, im in built.items():
        key = f'{name}_0_0'
        save_png(im, f'assets/sprites/{key}.png')
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        cfg.setdefault('tileNames', {})[key] = name
        print(f'{name}: {im.width // 64}x{im.height // 64} cells')
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        ims = list(built.values())
        rows, x, y, rowh, width = [], 16, 16, 0, 1600
        for im in ims:
            if x + im.width + 16 > width:
                x, y, rowh = 16, y + rowh + 16, 0
            rows.append((im, x, y))
            x += im.width + 16
            rowh = max(rowh, im.height)
        sheet = Image.new('RGBA', (width, y + rowh + 16), SLATE + (255,))
        for im, x, y in rows:
            sheet.alpha_composite(im, (x, y))
        sheet.save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
