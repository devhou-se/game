#!/usr/bin/env python3
"""generate_office_art.py — the office kit of the shop floors, drawn on the
game's 2x2 grid in the house look (issues #301 and #415).

  office-register_0_0       the till on a counter (Tops, over an office-counter2 cell)
  office-plant-b_0_0        a snake plant in a blue glazed pot (unplaced since #430)
  office-poster-menu_0_0    the wall calendar: bumped, it opens Time Travel
  office-poster-photo_0_0   a framed night landscape
  office-plant-a_0_0        a rubber plant in a terracotta pot
  office-shelf-drinks_0_0   a display case of bottles and cans   } bumped, a shelf
  office-shelf-snacks_0_0   the case, packs of snacks            } opens its list
  office-shelf-glass_0_0    the case behind glass doors          } (src/utils/Interactions.js)
  office-freezer_0_0        the frozen-food case (unplaced since #430)
  office-cabinet_0_0        a timber stock cupboard (unplaced since #430)
  office-counter2_0_0       the counter, two cells: a bare timber table, the till on either cell
  office-counter_0_0        the same table in a canvas a cell wider (placed by nothing)
  office-boxes-small_0_0    cartons of stock, 2x2 cells (unplaced since #430)
  office-boxes-large_0_0    cartons of stock, 3x2 cells (unplaced since #430)
  office-watercooler_0_0    a water cooler (the office floors', generate_houses.py OFFICE, #551)
  office-wall-white_0_0     the shop floors' back wall: a tile
  office-floor-autotile_center   cool vinyl: a tile (unplaced since #430)
  office-warm-autotile_center    the shop floors' floor, warm vinyl: a tile

They were slices of the old office pack: Material colours, no ink, four of them
pasted a pixel off the grid; nothing drew them. The keys, sizes and anchors
stay, so no map or config.json changes: tools/generate_houses.py (the shop
floors) places them as before; the Don Quijote stores have their own floor (#430)
and place none but the void. Not drawn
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
import sys

import house_look as hl

# all timber, dark to light: GuttyKreum sheet colours, generate_izakaya_art's (tools/tests/office-art.test.js holds it)
W = [hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split()]
P = hl.RAMPS['cream']               # paper, the snow on the peaks, the moon
RED, GOLD, GREEN, BLUE, STEEL, NIGHT = (hl.RAMPS[r] for r in ('red', 'gold', 'green', 'blue', 'steel', 'night'))
fill = hl.fill


def dot(im, x, y, c):
    im.putpixel((x, y), c)


def register():
    """A till: the customer's display on its neck, the keys, the drawer under them."""
    im = hl.canvas(32, 32)
    fill(im, (10, 6, 19, 12), STEEL[3])             # the display's housing
    fill(im, (10, 6, 19, 6), STEEL[5])
    fill(im, (10, 7, 10, 12), STEEL[4])
    fill(im, (19, 7, 19, 12), STEEL[2])
    fill(im, (11, 8, 18, 11), NIGHT[3])             # its glass, the sum on it
    dot(im, 11, 8, NIGHT[4])
    dot(im, 12, 9, NIGHT[4])
    for x in (13, 15, 17):
        fill(im, (x, 9, x, 10), BLUE[5])
    fill(im, (21, 10, 23, 12), P[3])                # the receipt, out of the top
    fill(im, (23, 10, 23, 12), P[2])
    dot(im, 21, 11, STEEL[3])
    dot(im, 22, 11, STEEL[3])
    fill(im, (8, 13, 24, 17), STEEL[4])             # the deck the keys are on
    fill(im, (8, 13, 24, 13), STEEL[5])
    fill(im, (8, 14, 8, 17), STEEL[5])
    fill(im, (24, 14, 24, 17), STEEL[3])
    for y in (14, 16):
        for x in (10, 12, 14, 16):
            dot(im, x, y, STEEL[1])
    fill(im, (19, 14, 22, 14), RED[2])
    fill(im, (19, 16, 22, 16), GOLD[2])
    fill(im, (8, 18, 24, 21), STEEL[2])             # the drawer: the deck's shadow on it, a pull
    fill(im, (8, 18, 24, 18), STEEL[1])
    fill(im, (8, 19, 8, 21), STEEL[3])
    fill(im, (8, 21, 24, 21), STEEL[1])
    fill(im, (14, 20, 18, 20), STEEL[4])
    hl.outline(im)
    return im


# the snake plant's blades, bottom row 20: (x of the lit column, top row, lean), each two columns wide;
# a leaning blade's upper five rows stand one column out
BLADES = ((15, 3, 0), (12, 7, 0), (18, 5, 0), (10, 12, -1), (21, 10, 1))


def plant_b():
    """A snake plant, its blades upright, in a blue glazed pot."""
    im = hl.canvas(32, 32)
    for n, (x0, top, lean) in enumerate(BLADES):
        for y in range(top, 21):
            x = x0 + (lean if y < top + 5 else 0)
            band = (y + n) % 4 == 0                 # the dark bands across a blade
            if y > top:
                dot(im, x, y, GREEN[4] if y < top + 3 else GREEN[2] if band else GREEN[3])
            dot(im, x + 1, y, GREEN[1] if band else GREEN[2])
    fill(im, (11, 21, 21, 22), BLUE[3])             # the pot: its rim, the rim's shadow, the glaze's shine
    fill(im, (11, 21, 21, 21), BLUE[4])
    fill(im, (21, 21, 21, 22), BLUE[2])
    fill(im, (12, 23, 20, 28), BLUE[2])
    fill(im, (12, 23, 20, 23), BLUE[0])
    fill(im, (12, 24, 13, 28), BLUE[3])
    fill(im, (14, 25, 14, 26), BLUE[5])
    fill(im, (19, 24, 20, 28), BLUE[1])
    fill(im, (13, 29, 19, 30), BLUE[1])
    dot(im, 13, 29, BLUE[2])
    hl.outline(im)
    return im


def poster_menu():
    """The wall calendar: a red Fuji over the month's days, Sunday's column red and Saturday's blue."""
    im = hl.canvas(32, 32)
    fill(im, (9, 6, 22, 25), P[3])                  # the sheet
    fill(im, (22, 7, 22, 25), P[2])
    fill(im, (9, 25, 22, 25), P[2])
    fill(im, (9, 6, 22, 6), STEEL[3])               # the binding, two rings
    dot(im, 12, 6, STEEL[5])
    dot(im, 19, 6, STEEL[5])
    fill(im, (10, 8, 21, 15), BLUE[4])              # the picture: sky, the mountain, its snow
    fill(im, (10, 8, 21, 9), BLUE[3])
    for i, y in enumerate(range(10, 16)):
        fill(im, (15 - i, y, 16 + i, y), RED[2])
        dot(im, 16 + i, y, RED[1])
    fill(im, (15, 10, 16, 10), P[3])
    fill(im, (14, 11, 17, 11), P[3])
    dot(im, 15, 12, P[3])
    dot(im, 17, 12, P[2])
    fill(im, (10, 15, 21, 15), GREEN[2])
    fill(im, (10, 17, 14, 17), RED[1])              # the month, then three weeks of days
    for y in (19, 21, 23):
        for i, x in enumerate(range(10, 22, 2)):
            dot(im, x, y, RED[2] if i == 0 else BLUE[3] if i == 5 else STEEL[2])
    hl.outline(im)
    return im


# the framed picture, 16x10: a moon and stars over a snow peak, dark hills in front
NIGHT_VIEW = (
    'AAAAAAAAAAjAAAAA',
    'AjAAAAAAAAAAwwAA',
    'AAAAAAwAAAAAwrAj',
    'AAAjAwwrAAAAAAAA',
    'BABAwwwrrABABABA',
    'BBBmwmmnrnBBBjBB',
    'BBmmmmmnnnnBBBBB',
    'BmmmmmmnnnnnnBBB',
    'gghhgggghhhggghg',
    'gggggggggggggggg',
)


def poster_photo():
    """A framed picture: a moon and stars over a snow peak."""
    im = hl.canvas(32, 32)
    fill(im, (6, 9, 25, 22), W[2])                  # the frame
    fill(im, (6, 9, 25, 9), W[4])
    fill(im, (6, 10, 6, 22), W[4])
    fill(im, (7, 22, 25, 22), W[1])
    fill(im, (25, 10, 25, 22), W[1])
    fill(im, (7, 10, 24, 21), W[0])                 # its inner edge, in the timber's darkest
    hl.stamp(im, hl.pixmap(NIGHT_VIEW, {
        'A': BLUE[0], 'B': BLUE[1], 'j': GOLD[3], 'w': P[3], 'r': P[2],
        'm': BLUE[3], 'n': BLUE[2], 'g': GREEN[1], 'h': GREEN[2]}), 8, 11)
    hl.outline(im)
    return im


# ---- the rest of the kit (issue #415): the shop floors' and Don Quijote's furniture, wall and floors ----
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
    (as tools/generate_discount_art.py lays the Don Quijote floor). A tile: no ink."""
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
