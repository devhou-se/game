#!/usr/bin/env python3
"""generate_mos_art.py — MOS Burger in Osaka (issue #377): the front on the
street and the mos-in-* kit tools/generate_mos.py furnishes the room with.

Drawn in the house look (docs/generators-and-checks.md, "House look:
GuttyKreum"; the helpers are tools/house_look.py): every colour one of the
GuttyKreum sheets', light from the upper left, the standing pieces closed with
the pack's ink, drawn at half size (32px a cell) and doubled. Rectangles,
single pixels and the game's 1-bit PixelMplus12 only, so a re-run paints the
same pixels on any Pillow. The sign, the windows and the menu boards are drawn
unlit: at night their glow is the engine's (GLOW).

  mos-front                     3x4, the restaurant on the street: a parapet with the roof sign
                                (walked behind), the green fascia with the red M and MOS BURGER,
                                a red and cream awning, cream tile, a dark window each side and
                                the glass door in a red frame in the middle of the bottom row
  mos-in-floor-a / -b           the floor: pale tile, two tones, laid as a chequer
  mos-in-side-w / -e            the tops of the side walls (on the void)
  mos-in-wall-front             the top of the front wall
  mos-in-threshold-w / -e       the doorway: the sill, the pavement beyond, a door post
  mos-in-wall                   the back wall, 1x2: cream tile over a green band
  mos-in-wall-menu              4x2, the same with three menu boards over the counter
  mos-in-counter                4x2: the staff's aisle with the fryer and the grill; the counter
                                in front, a till and a tray on it
  mos-in-crew                   one of the staff in a red cap, one cell, their foot on its last row:
                                a staff NPC who stands in the aisle (tools/generate_mos.py, issue #540)
  mos-in-table                  2x1, a white table with a tray and a cup
  mos-in-chair-w / -e           a red chair, its back on the west / east side: it faces the table
  mos-in-plant                  1x2, a potted plant

What a bump on each opens is in src/utils/Interactions.js (the counter and the
tables are Shop.VENUES.mos); the chairs are seats (src/utils/Seats.js). No
rubbish bin in it.

Run from gamev2/:  python3 tools/generate_mos_art.py [--sheet out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames;
generate_osaka.py places the front and generate_mos.py the kit, each appending
the palette keys it places.
"""
import sys

from PIL import Image

import art_register
import house_look as hl

RED, GOLD, GREEN, STEEL, CREAM, NIGHT, BLUE = (hl.RAMPS[r] for r in ('red', 'gold', 'green', 'steel', 'cream', 'night', 'blue'))
WOOD = hl.RAMPS['orange']
INK, INK_DEEP = hl.INK, hl.INK_DEEP
fill = hl.fill


def dot(im, x, y, c):
    im.putpixel((x, y), c)


def mirror(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def glass(im, box):
    """Dark glass with a slanted glare, as the pack's windows."""
    x0, y0, x1, y1 = box
    fill(im, box, NIGHT[3])
    fill(im, (x0, y0, x1, y0), NIGHT[2])
    for i in range(min(x1 - x0, y1 - y0) - 2):
        for g in (2, 4):
            x, y = x0 + g + i, y1 - 2 - i
            if x0 < x < x1 and y0 < y < y1:
                dot(im, x, y, BLUE[2] if g == 2 else NIGHT[4])


def m_tile(im, x, y, size=12):
    """The red M on its own square: the chain's mark, as a pixel sign."""
    fill(im, (x, y, x + size - 1, y + size - 1), RED[1])
    fill(im, (x, y, x + size - 1, y), RED[2])
    fill(im, (x, y + size - 1, x + size - 1, y + size - 1), RED[0])
    hl.text(im, x + (size - 6) // 2, y + (size - 8) // 2, 'M', CREAM[3])


def burger(im, x, y):
    """A burger 8 wide and 6 high, its top-left at (x, y)."""
    fill(im, (x + 1, y, x + 6, y), GOLD[2])
    fill(im, (x, y + 1, x + 7, y + 1), GOLD[2])
    dot(im, x + 2, y + 1, CREAM[3]); dot(im, x + 5, y, CREAM[3])
    fill(im, (x, y + 2, x + 7, y + 2), GREEN[3])
    fill(im, (x, y + 3, x + 7, y + 3), WOOD[0])
    fill(im, (x, y + 4, x + 7, y + 4), RED[1])
    fill(im, (x + 1, y + 5, x + 6, y + 5), GOLD[1])


def tray(im, x, y, w=20):
    """A red tray with a burger and a cup on it: its top-left at (x, y), 8 high."""
    fill(im, (x, y + 2, x + w - 1, y + 7), RED[1])
    fill(im, (x, y + 2, x + w - 1, y + 2), RED[2])
    fill(im, (x, y + 7, x + w - 1, y + 7), RED[0])
    fill(im, (x + 2, y + 3, x + w - 3, y + 6), CREAM[3])       # the paper on it
    burger(im, x + 2, y)
    cup(im, x + w - 7, y - 3)


def cup(im, x, y):
    """A paper cup and its straw, 5 wide and 9 high."""
    fill(im, (x + 3, y, x + 3, y + 2), RED[1])
    fill(im, (x, y + 2, x + 4, y + 2), STEEL[5])
    fill(im, (x, y + 3, x + 4, y + 8), CREAM[3])
    fill(im, (x + 4, y + 3, x + 4, y + 8), CREAM[2])
    fill(im, (x, y + 5, x + 4, y + 6), GREEN[2])


# ---- the front on the street -------------------------------------------------------------
def front():
    im = hl.canvas(96, 128)
    # the roof row (walked behind): the parapet and the sign box on it
    fill(im, (2, 22, 93, 31), STEEL[3])
    fill(im, (2, 22, 93, 22), STEEL[4])
    fill(im, (2, 29, 93, 31), STEEL[2])
    fill(im, (30, 4, 65, 21), GREEN[1])
    fill(im, (30, 4, 65, 4), GREEN[2])
    fill(im, (30, 21, 65, 21), GREEN[0])
    m_tile(im, 33, 7)
    hl.text(im, 48, 9, 'MOS', CREAM[3])
    fill(im, (36, 22, 37, 23), STEEL[1]); fill(im, (58, 22, 59, 23), STEEL[1])     # its legs
    # the fascia: green, the M and the name
    fill(im, (0, 32, 95, 49), GREEN[1])
    fill(im, (0, 32, 95, 32), GREEN[3])
    fill(im, (0, 33, 95, 33), GREEN[2])
    fill(im, (0, 49, 95, 49), GREEN[0])
    m_tile(im, 6, 35)
    w, _ = hl.text_size('MOS BURGER')
    hl.text(im, 20 + (72 - w) // 2, 37, 'MOS BURGER', CREAM[3])
    # the awning: red and cream stripes, its scalloped edge
    for i, x in enumerate(range(0, 96, 8)):
        c = RED[1] if i % 2 == 0 else CREAM[3]
        fill(im, (x, 50, x + 7, 56), c)
        fill(im, (x + 1, 57, x + 6, 57), c)
    fill(im, (0, 50, 95, 50), RED[0])
    fill(im, (0, 58, 95, 59), CREAM[0])                         # its shadow on the wall
    # the wall: cream tile in courses
    fill(im, (0, 60, 95, 127), CREAM[2])
    for y in range(63, 128, 6):
        fill(im, (0, y, 95, y), CREAM[1])
        for x in range((y // 6) % 2 * 6, 96, 12):
            dot(im, x, y - 1, CREAM[1]); dot(im, x, y - 2, CREAM[1]); dot(im, x, y - 3, CREAM[1])
    fill(im, (0, 120, 95, 127), GREEN[1])                      # the plinth
    fill(im, (0, 120, 95, 120), GREEN[3])
    # a window each side: a green frame round dark glass, a sill
    for x0 in (6, 66):
        fill(im, (x0, 68, x0 + 23, 113), GREEN[0])
        glass(im, (x0 + 2, 70, x0 + 21, 111))
        fill(im, (x0 + 11, 70, x0 + 12, 111), GREEN[0])
        fill(im, (x0 - 1, 114, x0 + 24, 116), CREAM[3])
        fill(im, (x0 - 1, 116, x0 + 24, 116), CREAM[1])
    # the door: in the middle of the bottom row, glass in a red frame, a bar to push
    fill(im, (34, 92, 61, 127), RED[0])
    fill(im, (35, 93, 60, 127), RED[1])
    fill(im, (35, 93, 60, 93), RED[2])
    glass(im, (38, 96, 57, 127))
    fill(im, (47, 96, 48, 127), RED[0])
    fill(im, (41, 110, 45, 111), STEEL[4]); fill(im, (50, 110, 54, 111), STEEL[4])
    m_tile(im, 42, 82, 12)                                     # the mark over the door
    hl.outline(im)
    return im


# ---- the frame and the ground (not outlined) ---------------------------------------------
def floor(shift):
    def draw():
        im = hl.canvas(32, 32)
        light, dark = (CREAM[3], CREAM[2]) if shift == 0 else (CREAM[2], CREAM[3])
        for ty in range(2):
            for tx in range(2):
                fill(im, (16 * tx, 16 * ty, 16 * tx + 15, 16 * ty + 15), light if (tx + ty) % 2 == 0 else dark)
        fill(im, (0, 15, 31, 15), CREAM[1]); fill(im, (15, 0, 15, 31), CREAM[1])
        fill(im, (0, 31, 31, 31), CREAM[1]); fill(im, (31, 0, 31, 31), CREAM[1])
        dot(im, 2 + 16 * shift, 2, CREAM[3] if shift else STEEL[5])
        return im
    return draw


def side_w():
    im = hl.canvas(32, 32)
    fill(im, (0, 0, 15, 31), INK_DEEP)
    fill(im, (16, 0, 16, 31), INK)
    fill(im, (17, 0, 28, 31), GREEN[1])
    fill(im, (17, 0, 17, 31), GREEN[3])
    fill(im, (18, 0, 18, 31), GREEN[2])
    fill(im, (28, 0, 28, 31), GREEN[0])
    fill(im, (29, 0, 29, 31), INK)
    fill(im, (30, 0, 31, 31), CREAM[1])         # the wall's shade on the floor
    return im


def side_e():
    im = mirror(side_w())
    fill(im, (0, 0, 1, 31), CREAM[2])           # that face is lit
    return im


def wall_front():
    im = hl.canvas(32, 32)
    fill(im, (0, 0, 31, 31), INK_DEEP)
    fill(im, (0, 0, 31, 0), INK)
    fill(im, (0, 1, 31, 11), GREEN[1])
    fill(im, (0, 1, 31, 1), GREEN[3])
    fill(im, (0, 2, 31, 2), GREEN[2])
    fill(im, (0, 11, 31, 11), GREEN[0])
    fill(im, (0, 12, 31, 12), INK)
    return im


def threshold_w():
    im = hl.canvas(32, 32)
    fill(im, (0, 0, 31, 12), STEEL[4])          # the sill
    fill(im, (0, 0, 31, 0), STEEL[5])
    fill(im, (0, 11, 31, 12), STEEL[3])
    fill(im, (0, 13, 31, 13), INK)
    fill(im, (0, 14, 31, 31), STEEL[1])         # the pavement outside
    fill(im, (0, 14, 31, 17), STEEL[2])
    for x in range(0, 32, 2):
        dot(im, x, 18, STEEL[2])
    fill(im, (0, 26, 31, 31), STEEL[0])
    fill(im, (0, 0, 4, 31), RED[1])             # the door post
    fill(im, (0, 0, 0, 31), RED[2])
    fill(im, (4, 0, 4, 31), RED[0])
    fill(im, (5, 0, 5, 31), INK)
    return im


def threshold_e():
    return mirror(threshold_w())


# ---- the back wall, two cells tall -------------------------------------------------------
BAND = 40


def bay(im, x0, w):
    x1 = x0 + w - 1
    fill(im, (x0, 0, x1, 0), INK)
    fill(im, (x0, 1, x1, BAND - 1), CREAM[2])   # cream tile
    fill(im, (x0, 1, x1, 3), CREAM[1])          # in the ceiling's shadow
    for y in range(9, BAND, 8):
        fill(im, (x0, y, x1, y), CREAM[1])
    for x in range(x0 + 7, x1 + 1, 8):
        fill(im, (x, 4, x, BAND - 1), CREAM[1])
    fill(im, (x0, BAND, x1, BAND + 2), RED[1])  # a red rail, then the green band
    fill(im, (x0, BAND, x1, BAND), RED[2])
    fill(im, (x0, BAND + 3, x1, 61), GREEN[1])
    fill(im, (x0, BAND + 3, x1, BAND + 3), GREEN[0])
    fill(im, (x0, 62, x1, 62), GREEN[0])
    fill(im, (x0, 63, x1, 63), INK)


def wall():
    im = hl.canvas(32, 64)
    bay(im, 0, 32)
    return im


def board(im, x, y, title, picture):
    """A menu board: a dark panel, its title in cream, a picture under it."""
    fill(im, (x, y, x + 35, y + 29), INK)
    fill(im, (x + 1, y + 1, x + 34, y + 28), GREEN[0])
    fill(im, (x + 1, y + 1, x + 34, y + 9), GREEN[1])
    w, _ = hl.text_size(title)
    hl.text(im, x + 1 + (34 - w) // 2, y + 1, title, CREAM[3])
    picture(im, x + 4, y + 13)
    fill(im, (x + 22, y + 21, x + 31, y + 25), GOLD[3])       # the price tag
    fill(im, (x + 22, y + 25, x + 31, y + 25), GOLD[1])


def pic_burger(im, x, y):
    burger(im, x, y + 4)
    burger(im, x + 9, y + 4)


def pic_set(im, x, y):
    burger(im, x, y + 4)
    cup(im, x + 10, y)


def pic_rice(im, x, y):
    fill(im, (x + 1, y + 4, x + 6, y + 4), CREAM[3]); fill(im, (x, y + 5, x + 7, y + 5), CREAM[3])
    fill(im, (x, y + 6, x + 7, y + 6), WOOD[0])
    fill(im, (x, y + 7, x + 7, y + 7), GREEN[3])
    fill(im, (x, y + 8, x + 7, y + 8), CREAM[2]); fill(im, (x + 1, y + 9, x + 6, y + 9), CREAM[1])
    cup(im, x + 10, y)


def wall_menu():
    im = hl.canvas(128, 64)
    bay(im, 0, 128)
    for x, title, picture in ((5, 'MOS', pic_burger), (46, 'SET', pic_set), (87, 'RICE', pic_rice)):
        board(im, x, 6, title, picture)
    return im


# ---- the furniture ----------------------------------------------------------------------
def counter():
    im = hl.canvas(128, 64)
    # the aisle behind it: tile, the fryer and the grill against the wall, one of the staff
    fill(im, (0, 0, 127, 33), STEEL[2])
    for x in range(0, 128, 16):
        fill(im, (x, 0, x, 33), STEEL[1])
    fill(im, (4, 2, 35, 22), STEEL[4])          # the grill
    fill(im, (4, 2, 35, 2), STEEL[5])
    fill(im, (6, 5, 33, 12), STEEL[1])
    for x in range(8, 33, 4):
        fill(im, (x, 5, x, 12), STEEL[0])
    fill(im, (4, 22, 35, 22), STEEL[3])
    fill(im, (90, 2, 121, 22), STEEL[4])        # the fryer
    fill(im, (90, 2, 121, 2), STEEL[5])
    fill(im, (93, 5, 104, 12), GOLD[1]); fill(im, (107, 5, 118, 12), GOLD[1])
    fill(im, (93, 5, 104, 5), GOLD[2]); fill(im, (107, 5, 118, 5), GOLD[2])
    # (the member of staff who works it is a staff NPC of their own, crew(): issue #540)
    # the counter: a cream top, a green front with the M
    fill(im, (0, 34, 127, 34), INK)
    fill(im, (0, 35, 127, 42), CREAM[3])
    fill(im, (0, 42, 127, 42), CREAM[1])
    fill(im, (0, 43, 127, 43), INK)
    fill(im, (0, 44, 127, 62), GREEN[1])
    fill(im, (0, 44, 127, 44), GREEN[3])
    for x in range(31, 128, 32):
        fill(im, (x, 45, x, 62), GREEN[0])
    fill(im, (0, 63, 127, 63), INK)
    m_tile(im, 58, 47)
    # on the top: the till and a tray
    fill(im, (12, 26, 27, 37), STEEL[1])
    fill(im, (14, 28, 25, 32), NIGHT[3])
    fill(im, (15, 29, 20, 29), GREEN[4])
    fill(im, (10, 37, 29, 40), STEEL[3])
    tray(im, 90, 33)
    hl.outline(im)
    return im


def crew():
    """One of the staff: a red cap, a face, a green apron, as they were drawn into the
    counter's aisle, on a cell of their own with their foot on its last row (issue #540)."""
    im = hl.canvas(32, 32)
    sx, sy = 9, -2
    fill(im, (sx, sy + 4, sx + 11, sy + 7), RED[1])
    fill(im, (sx, sy + 4, sx + 11, sy + 4), RED[2])
    fill(im, (sx + 8, sy + 7, sx + 14, sy + 8), RED[0])
    fill(im, (sx + 1, sy + 8, sx + 10, sy + 15), CREAM[2])
    dot(im, sx + 4, sy + 11, INK); dot(im, sx + 8, sy + 11, INK)
    fill(im, (sx - 2, sy + 16, sx + 13, sy + 33), CREAM[3])
    fill(im, (sx + 1, sy + 18, sx + 10, sy + 33), GREEN[2])
    fill(im, (sx + 1, sy + 18, sx + 10, sy + 18), GREEN[3])
    hl.outline(im)
    return im


def table():
    im = hl.canvas(64, 32)
    fill(im, (2, 5, 61, 18), CREAM[3])          # the top
    fill(im, (2, 18, 61, 18), CREAM[1])
    fill(im, (2, 19, 61, 20), STEEL[3])         # its edge
    for x in (6, 54):                           # the legs
        fill(im, (x, 21, x + 3, 28), STEEL[2])
        fill(im, (x, 21, x, 28), STEEL[4])
    tray(im, 8, 9)
    cup(im, 46, 6)
    hl.outline(im)
    return im


def chair_w():
    """The chair west of a table: its back on the west side, the seat facing east."""
    im = hl.canvas(32, 32)
    fill(im, (6, 4, 11, 26), RED[1])            # the back
    fill(im, (6, 4, 11, 4), RED[2])
    fill(im, (6, 4, 6, 26), RED[2])
    fill(im, (11, 5, 11, 26), RED[0])
    fill(im, (12, 16, 26, 22), RED[1])          # the seat
    fill(im, (12, 16, 26, 16), RED[3])
    fill(im, (12, 22, 26, 22), RED[0])
    for x in (8, 24):                           # the legs
        fill(im, (x, 23, x + 1, 29), STEEL[2])
    hl.outline(im)
    return im


def chair_e():
    return mirror(chair_w())


def plant():
    im = hl.canvas(32, 64)
    for x, y, w, h in ((8, 10, 16, 14), (4, 18, 12, 12), (16, 16, 12, 14), (10, 26, 14, 12), (12, 4, 8, 10)):
        fill(im, (x, y, x + w - 1, y + h - 1), GREEN[2])
        fill(im, (x, y, x + w - 1, y), GREEN[4])
        fill(im, (x, y + 1, x, y + h - 1), GREEN[3])
        fill(im, (x + w - 1, y + 2, x + w - 1, y + h - 1), GREEN[1])
    fill(im, (15, 38, 16, 44), WOOD[0])         # the stem
    fill(im, (9, 44, 22, 58), RED[1])           # the pot
    fill(im, (9, 44, 22, 45), RED[2])
    fill(im, (21, 46, 22, 58), RED[0])
    fill(im, (8, 58, 23, 59), RED[0])
    hl.outline(im)
    return im


SPRITES = {
    'mos-front': front,
    'mos-in-floor-a': floor(0), 'mos-in-floor-b': floor(1),
    'mos-in-side-w': side_w, 'mos-in-side-e': side_e, 'mos-in-wall-front': wall_front,
    'mos-in-threshold-w': threshold_w, 'mos-in-threshold-e': threshold_e,
    'mos-in-wall': wall, 'mos-in-wall-menu': wall_menu,
    'mos-in-counter': counter, 'mos-in-crew': crew, 'mos-in-table': table,
    'mos-in-chair-w': chair_w, 'mos-in-chair-e': chair_e, 'mos-in-plant': plant,
}

# the night glow, in cells from the sprite's top-left (Glows.js): the roof sign, the windows, the door, the boards
WARM = 0xffd890
GLOW = {
    'mos-front_0_0': [{'x': 1.5, 'y': 0.4, 'r': 0.8, 'color': WARM, 'a': 0.45},
                      {'x': 0.55, 'y': 2.85, 'r': 0.6, 'color': WARM, 'a': 0.4},
                      {'x': 2.45, 'y': 2.85, 'r': 0.6, 'color': WARM, 'a': 0.4},
                      {'x': 1.5, 'y': 3.5, 'r': 0.5, 'color': WARM, 'a': 0.35}],
    'mos-in-wall-menu_0_0': [{'x': 2.0, 'y': 0.7, 'r': 2.0, 'ry': 0.6, 'color': 0xfff2c8, 'a': 0.35}],
}


def main(argv):
    built = {}
    for key, draw in SPRITES.items():
        key = f'{key}_0_0'
        im = hl.double(draw())
        im.save(f'assets/sprites/{key}.png')
        built[key] = im
        print(f'{key}: {im.width // 64}x{im.height // 64} cells')
    art_register.register(built, GLOW)
    if '--sheet' in argv:
        out = argv[argv.index('--sheet') + 1]
        hl.sheet(list(built.values()), out)
        print(f'contact sheet -> {out}')


if __name__ == '__main__':
    main(sys.argv[1:])
