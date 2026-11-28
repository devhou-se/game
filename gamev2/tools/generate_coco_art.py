#!/usr/bin/env python3
"""generate_coco_art.py — CoCo Ichibanya in Osaka (issue #376): the front on the
street and the coco-in-* kit tools/generate_coco.py furnishes its room with.

Drawn in the house look (docs/generators-and-checks.md, "House look:
GuttyKreum"; the helpers are tools/house_look.py): every colour one of the
GuttyKreum sheets', light from the upper left, the standing pieces closed with
the pack's ink, drawn at half size (32px a cell) and doubled. Rectangles,
single pixels and the game's 1-bit PixelMplus12 only, and fixed seeds, so a
re-run paints the same pixels on any Pillow.

  coco-ichibanya             3x4, the front, laid out as the 7-Eleven's
                             (tools/generate_seven_eleven_art.py): a flat roof
                             seen from above, the yellow fascia with CoCo壱番屋
                             on it, a dark-glass shopfront either side of the
                             doors on the middle bottom cell, a step. The
                             `coco-ichibanya` prefab (tools/make_prefabs.py)
                             leaves that cell open
  coco-in-floor-a / -b       the floor: cream tiles, two tones laid as a chequer
  coco-in-wall               the back wall, 1x2: yellow plaster over a timber dado
  coco-in-wall-menu          2x2, the same with the menu board: photos and prices
  coco-in-wall-pass          4x2, the same with the kitchen pass: a dark hatch,
                             its shelf, the pots of curry behind
  coco-in-counter            2x1, the counter top seen from the stools' side: a
                             spoon stand and a water jug on it
  coco-in-table              2x1, a table for four

The frame (side walls, front wall, thresholds) is the Izakaya's timber
(tools/generate_izakaya_art.py); the stools are izakaya-stool_0_0. What a bump
on the counter opens is in src/utils/Interactions.js. No rubbish bin in it.

Run from gamev2/:  python3 tools/generate_coco_art.py [--sheet out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames;
make_prefabs.py and generate_coco.py append their palette keys when they place them.
"""
import random
import sys

import art_register
import house_look as hl

# every colour a GuttyKreum sheet's (tools/tests/coco.test.js holds it)
W = [hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split()]      # timber, dark to light
RED, GOLD, CREAM, STEEL, NIGHT, BLUE, GREEN = (hl.RAMPS[r] for r in ('red', 'gold', 'cream', 'steel', 'night', 'blue', 'green'))
ORANGE = hl.RAMPS['orange']
INK, INK_DEEP = hl.INK, hl.INK_DEEP
EDGE = BLUE[0]
GLASS, GLASS_DARK, GLARE = hl.rgb('2c2d51'), hl.rgb('2a3151'), hl.rgb('4b6396')       # the pack's dark window
LAMP, LAMP_LIT = hl.rgb('c6a663'), hl.rgb('e3c587')                                  # gold only as the dim lamp
fill = hl.fill


def dot(im, x, y, c):
    im.putpixel((x, y), c)


def glare(im, x0, y0, x1, y1, step=11):
    """Slanted streaks across a pane, a point at a time (the 7-Eleven's)."""
    for k in range(-60, 60, step):
        for t in range(y1 - y0 + 1):
            x, y = x0 + k + t, y1 - t
            if x0 <= x <= x1:
                dot(im, x, y, GLARE)
                if x + 1 <= x1:
                    dot(im, x + 1, y, GLASS_DARK)


# ---- the front on the street, 3x4 -------------------------------------------------------
FW, FH = 96, 128                     # half size
EAVE = 44                            # rows 0..EAVE-1: the roof seen from above
FASCIA = EAVE + 4                    # the sign band: FASCIA..FASCIA+21
SHOP = FASCIA + 26                   # the shopfront's first row
FOOT = FH - 6                        # the step's first row
DOOR = (34, 61)                      # the doors' columns, inside the middle cell
WINDOWS = ((5, DOOR[0] - 6), (DOOR[1] + 6, FW - 6))


def roof(im):
    fill(im, (0, 0, FW - 1, EAVE - 1), EDGE)
    fill(im, (1, 1, FW - 2, EAVE - 2), CREAM[2])                   # the parapet's coping
    fill(im, (1, 1, FW - 2, 1), CREAM[3])
    fill(im, (1, 1, 1, EAVE - 2), CREAM[3])
    fill(im, (FW - 2, 2, FW - 2, EAVE - 2), CREAM[1])
    fill(im, (4, 4, FW - 5, EAVE - 5), EDGE)
    x0, y0, x1, y1 = 5, 5, FW - 6, EAVE - 6
    fill(im, (x0, y0, x1, y1), STEEL[2])                            # the membrane, in sheets
    for n, x in enumerate(range(x0, x1, 12)):
        fill(im, (x, y0, x, y1), STEEL[1])
        fill(im, (x + 1, y0, min(x + 11, x1), y0), STEEL[3])
        for y in range(y0 + 5 + n % 2 * 8, y1, 16):
            fill(im, (x + 1, y, min(x + 11, x1), y), STEEL[1])
    fill(im, (x0, y1 - 1, x1, y1), STEEL[0])
    fill(im, (x1 - 1, y0, x1, y1), STEEL[0])
    # a condenser and the kitchen's extract hood
    x = 12
    fill(im, (x, 10, x + 21, 26), INK)
    fill(im, (x + 1, 11, x + 20, 25), STEEL[4])
    fill(im, (x + 1, 11, x + 20, 11), STEEL[5])
    fill(im, (x + 3, 14, x + 12, 23), STEEL[2])
    fill(im, (x + 5, 16, x + 10, 21), STEEL[1])
    for y in (14, 17, 20):
        fill(im, (x + 15, y, x + 18, y), STEEL[2])
    fill(im, (x + 2, 27, x + 21, 28), STEEL[0])
    x = 62
    fill(im, (x, 12, x + 15, 27), INK)
    fill(im, (x + 1, 13, x + 14, 26), STEEL[3])
    fill(im, (x + 1, 13, x + 14, 13), STEEL[5])
    fill(im, (x + 4, 16, x + 11, 23), STEEL[1])
    fill(im, (x + 5, 17, x + 10, 22), INK_DEEP)
    fill(im, (x + 2, 28, x + 15, 29), STEEL[0])


def fascia(im):
    fill(im, (0, EAVE, FW - 1, EAVE), CREAM[3])
    fill(im, (0, EAVE + 1, FW - 1, EAVE + 2), CREAM[1])
    fill(im, (0, EAVE + 3, FW - 1, EAVE + 3), EDGE)
    y = FASCIA
    fill(im, (0, y, FW - 1, y + 21), GOLD[3])                        # the yellow board
    fill(im, (0, y, FW - 1, y), GOLD[4])
    fill(im, (0, y + 18, FW - 1, y + 19), GOLD[2])
    fill(im, (0, y + 20, FW - 1, y + 21), ORANGE[2])                 # its orange foot
    fill(im, (0, y + 21, FW - 1, y + 21), ORANGE[1])
    fill(im, (0, y, 0, y + 21), EDGE)
    fill(im, (FW - 1, y, FW - 1, y + 21), EDGE)
    w, h = hl.text_size('CoCo壱番屋')
    tx, ty = (FW - w) // 2, y + 2 + (16 - h) // 2
    hl.text(im, tx, ty, 'CoCo壱番屋', RED[0], shadow=GOLD[1])
    fill(im, (0, y + 22, FW - 1, y + 24), GLASS_DARK)                # the board's shade on the glass
    fill(im, (0, y + 25, FW - 1, y + 25), EDGE)


def shopfront(im):
    fill(im, (0, SHOP, FW - 1, FOOT - 1), CREAM[2])
    for x0, x1 in WINDOWS:
        fill(im, (x0 - 1, SHOP + 1, x1 + 1, SHOP + 34), EDGE)
        fill(im, (x0, SHOP + 2, x1, SHOP + 33), GLASS)
        glare(im, x0, SHOP + 2, x1, SHOP + 33)
        fill(im, (x0, SHOP + 2, x1, SHOP + 3), GLASS_DARK)
        # the counter and its stools seen through the glass
        fill(im, (x0 + 1, SHOP + 20, x1 - 1, SHOP + 21), W[3])
        fill(im, (x0 + 1, SHOP + 22, x1 - 1, SHOP + 26), W[1])
        for x in range(x0 + 3, x1 - 2, 6):
            fill(im, (x, SHOP + 28, x + 2, SHOP + 29), RED[1])
            fill(im, (x + 1, SHOP + 30, x + 1, SHOP + 33), STEEL[1])
        fill(im, (x0 + 4, SHOP + 6, x0 + 9, SHOP + 6), LAMP)        # a lamp's reflection, dim
        fill(im, (x0 - 1, SHOP + 35, x1 + 1, FOOT - 1), W[1])        # the stall riser, in timber
        fill(im, (x0 - 1, SHOP + 35, x1 + 1, SHOP + 35), W[4])
        fill(im, (x0 - 1, FOOT - 2, x1 + 1, FOOT - 1), W[0])
    for x in (0, WINDOWS[0][1] + 2, WINDOWS[1][0] - 5, FW - 4):       # the piers
        fill(im, (x, SHOP, x + 3, FOOT - 1), CREAM[3])
        fill(im, (x + 3, SHOP, x + 3, FOOT - 1), CREAM[1])
    fill(im, (0, SHOP, 0, FOOT - 1), EDGE)
    fill(im, (FW - 1, SHOP, FW - 1, FOOT - 1), EDGE)

    x0, x1 = DOOR                                                    # the doors: a noren, two leaves
    fill(im, (x0 - 1, SHOP, x1 + 1, FOOT - 1), EDGE)
    mid = (x0 + x1) // 2
    for lx0, lx1 in ((x0, mid - 1), (mid + 2, x1)):
        fill(im, (lx0, SHOP + 1, lx1, FOOT - 1), STEEL[3])
        fill(im, (lx0 + 1, SHOP + 2, lx1 - 1, FOOT - 4), GLASS)
        for t in range(36):
            x, y = lx0 + 2 + t // 3, FOOT - 6 - t
            if x <= lx1 - 2:
                dot(im, x, y, GLARE)
                dot(im, x + 1, y, GLASS_DARK)
        fill(im, (lx0 + 1, FOOT - 3, lx1 - 1, FOOT - 1), STEEL[1])
    fill(im, (mid, SHOP + 1, mid + 1, FOOT - 1), INK)
    fill(im, (mid - 2, SHOP + 22, mid - 1, SHOP + 27), STEEL[5])     # the pulls
    fill(im, (mid + 2, SHOP + 22, mid + 3, SHOP + 27), STEEL[5])
    fill(im, (x0, SHOP + 1, x1, SHOP + 9), GOLD[3])                  # the noren, yellow, split in three
    fill(im, (x0, SHOP + 9, x1, SHOP + 9), GOLD[1])
    for x in (x0 + 9, x0 + 18):
        fill(im, (x, SHOP + 3, x, SHOP + 9), GOLD[1])
    fill(im, (x0, SHOP + 1, x1, SHOP + 1), GOLD[2])


def step(im):
    fill(im, (0, FOOT, FW - 1, FOOT + 1), STEEL[4])
    fill(im, (0, FOOT, FW - 1, FOOT), STEEL[5])
    fill(im, (0, FOOT + 2, FW - 1, FOOT + 4), STEEL[3])
    fill(im, (0, FOOT + 4, FW - 1, FOOT + 4), STEEL[2])
    fill(im, (0, FOOT + 5, FW - 1, FOOT + 5), INK)
    fill(im, (0, FOOT, 0, FOOT + 5), EDGE)
    fill(im, (FW - 1, FOOT, FW - 1, FOOT + 5), EDGE)


def front():
    im = hl.canvas(FW, FH)
    roof(im)
    shopfront(im)
    fascia(im)
    step(im)
    return im


# ---- the floor: cream tiles, four a cell (not outlined) ---------------------------------
def tiles(base, hi, grout):
    def draw():
        im = hl.canvas(32, 32)
        fill(im, (0, 0, 31, 31), base)
        for a in (0, 16):
            fill(im, (a, 0, a, 31), grout)
            fill(im, (0, a, 31, a), grout)
            fill(im, (a + 1, 1, a + 15, 1), hi)
            fill(im, (a + 1, 1, a + 1, 15), hi)
            fill(im, (a + 1, 17, a + 15, 17), hi)
            fill(im, (a + 1, 17, a + 1, 31), hi)
        return im
    return draw


# ---- the back wall, two cells tall: yellow plaster over a timber dado -------------------
CORNICE, RAIL, FOOT_ROW = 5, 40, 62


def bay(im, x0, w):
    x1 = x0 + w - 1
    fill(im, (x0, 0, x1, 0), INK)
    fill(im, (x0, 1, x1, CORNICE), W[2])                 # the cornice
    fill(im, (x0, 1, x1, 1), W[4])
    fill(im, (x0, CORNICE, x1, CORNICE), W[0])
    fill(im, (x0, CORNICE + 1, x1, RAIL - 1), GOLD[3])    # the plaster, in the cornice's shade at the top
    fill(im, (x0, CORNICE + 1, x1, CORNICE + 2), GOLD[2])
    for x in range(x0, x1 + 1):
        if x % 2:
            dot(im, x, CORNICE + 3, GOLD[2])
    fill(im, (x0, RAIL - 1, x1, RAIL - 1), GOLD[2])
    fill(im, (x0, RAIL, x1, RAIL + 2), W[3])              # the dado rail
    fill(im, (x0, RAIL, x1, RAIL), W[5])
    fill(im, (x0, RAIL + 2, x1, RAIL + 2), W[1])
    fill(im, (x0, RAIL + 3, x1, FOOT_ROW - 1), W[2])      # the boards
    for x in range(x0, x1 + 1, 8):
        fill(im, (x, RAIL + 3, x, FOOT_ROW - 1), W[1])
        fill(im, (x + 1, RAIL + 3, x + 1, FOOT_ROW - 1), W[3])
    fill(im, (x0, FOOT_ROW, x1, FOOT_ROW), W[0])
    fill(im, (x0, 63, x1, 63), INK)


def wall():
    im = hl.canvas(32, 64)
    bay(im, 0, 32)
    return im


PHOTO = (('katsu', (W[1], GOLD[2])), ('cheese', (ORANGE[1], GOLD[4])), ('six', (RED[0], RED[2])))


def wall_menu():
    im = hl.canvas(64, 64)
    bay(im, 0, 64)
    fill(im, (6, 8, 59, 37), INK)                         # the board
    fill(im, (7, 9, 58, 36), CREAM[3])
    fill(im, (7, 9, 58, 12), RED[1])                      # its red head
    fill(im, (7, 9, 58, 9), RED[2])
    for i, (_, (roux, top)) in enumerate(PHOTO):          # a photo of each plate, a price under it
        x = 9 + 17 * i
        fill(im, (x, 15, x + 13, 26), STEEL[5])
        fill(im, (x + 1, 17, x + 12, 25), CREAM[3])
        fill(im, (x + 2, 18, x + 6, 24), CREAM[2])        # the rice
        fill(im, (x + 7, 18, x + 11, 24), roux)           # the roux
        fill(im, (x + 7, 20, x + 10, 22), top)            # what is on it
        fill(im, (x + 1, 25, x + 12, 25), STEEL[4])
        fill(im, (x + 2, 29, x + 11, 30), RED[0])         # the price strip
        fill(im, (x + 2, 33, x + 8, 33), STEEL[2])
    fill(im, (8, 37, 59, 38), GOLD[1])                    # its shade on the plaster
    return im


def pot(im, x, base, roux):
    fill(im, (x, base - 9, x + 11, base), STEEL[3])
    fill(im, (x, base - 9, x, base), STEEL[4])
    fill(im, (x + 11, base - 9, x + 11, base), STEEL[1])
    fill(im, (x + 1, base - 10, x + 10, base - 9), roux)
    fill(im, (x + 2, base - 10, x + 4, base - 10), ORANGE[2])
    fill(im, (x - 2, base - 7, x - 1, base - 6), STEEL[1])  # the handles
    fill(im, (x + 12, base - 7, x + 13, base - 6), STEEL[1])
    fill(im, (x, base, x + 11, base), STEEL[0])


def wall_pass():
    im = hl.canvas(128, 64)
    bay(im, 0, 128)
    fill(im, (10, 9, 117, 41), INK)                       # the hatch through to the kitchen
    fill(im, (11, 10, 116, 40), NIGHT[2])
    fill(im, (11, 10, 116, 13), NIGHT[1])
    for x in range(11, 117, 18):                          # the tiled back of the kitchen
        fill(im, (x, 14, x, 31), NIGHT[3])
    fill(im, (11, 22, 116, 22), NIGHT[3])
    pot(im, 20, 31, W[1])
    pot(im, 44, 31, ORANGE[1])
    pot(im, 84, 31, W[1])
    fill(im, (64, 24, 74, 31), STEEL[4])                  # the rice cooker
    fill(im, (64, 24, 74, 24), STEEL[5])
    fill(im, (66, 27, 72, 28), STEEL[2])
    fill(im, (101, 18, 110, 31), STEEL[2])                # the shelf of plates
    for y in (21, 25, 29):
        fill(im, (102, y, 109, y), CREAM[3])
    fill(im, (11, 32, 116, 34), STEEL[4])                 # the pass's steel shelf
    fill(im, (11, 32, 116, 32), STEEL[5])
    fill(im, (11, 34, 116, 34), STEEL[1])
    fill(im, (11, 35, 116, 40), NIGHT[1])
    for x in (30, 70):                                    # plates up, waiting to go out
        fill(im, (x, 30, x + 11, 31), CREAM[3])
        fill(im, (x + 2, 29, x + 5, 30), CREAM[2])
        fill(im, (x + 6, 29, x + 9, 30), W[2])
    fill(im, (14, 9, 113, 11), GOLD[3])                   # a yellow noren over it
    fill(im, (14, 11, 113, 11), GOLD[1])
    for x in range(30, 113, 16):
        fill(im, (x, 9, x, 11), GOLD[1])
    for x in (36, 92):                                    # two lamps over the pass, dim gold
        fill(im, (x, 2, x + 1, 5), INK)
        fill(im, (x - 2, 6, x + 3, 7), LAMP)
        fill(im, (x - 1, 6, x + 2, 6), LAMP_LIT)
    return im


# ---- the furniture ------------------------------------------------------------------
def counter():
    rnd = random.Random(376)
    im = hl.canvas(64, 32)
    fill(im, (0, 2, 63, 12), CREAM[3])                    # the laminate top
    fill(im, (0, 11, 63, 12), CREAM[2])
    for _ in range(6):
        x, y = rnd.randrange(2, 56), rnd.randrange(4, 10)
        fill(im, (x, y, x + rnd.randrange(3, 6), y), CREAM[2])
    fill(im, (0, 13, 63, 14), W[4])                       # the edge
    fill(im, (0, 14, 63, 14), W[2])
    fill(im, (0, 15, 63, 29), W[2])                       # the front, in boards
    for x in range(0, 64, 16):
        fill(im, (x, 15, x, 29), W[1])
        fill(im, (x + 1, 15, x + 1, 29), W[3])
    fill(im, (0, 24, 63, 24), W[0])                       # the foot rail
    fill(im, (0, 25, 63, 25), STEEL[4])
    fill(im, (0, 29, 63, 29), W[0])
    # a spoon stand: a steel cup of spoons
    fill(im, (10, 4, 15, 10), STEEL[3])
    fill(im, (10, 4, 10, 10), STEEL[4])
    fill(im, (15, 4, 15, 10), STEEL[1])
    for x in (11, 13):
        fill(im, (x, 1, x + 1, 3), STEEL[5])
    # a water jug and a glass
    fill(im, (40, 2, 45, 10), BLUE[4])
    fill(im, (40, 2, 40, 10), BLUE[5])
    fill(im, (45, 3, 45, 10), BLUE[2])
    fill(im, (41, 1, 44, 1), STEEL[4])
    fill(im, (46, 4, 47, 7), BLUE[2])
    fill(im, (50, 6, 52, 10), BLUE[5])
    fill(im, (52, 6, 52, 10), BLUE[3])
    # a tin of fukujinzuke
    fill(im, (24, 6, 29, 10), RED[1])
    fill(im, (24, 6, 29, 6), RED[2])
    hl.outline(im)
    return im


def plate_on(im, x, y, roux, top):
    fill(im, (x, y, x + 9, y + 5), STEEL[5])
    fill(im, (x, y + 5, x + 9, y + 5), STEEL[4])
    fill(im, (x + 1, y + 1, x + 4, y + 4), CREAM[3])
    fill(im, (x + 5, y + 1, x + 8, y + 4), roux)
    fill(im, (x + 5, y + 2, x + 7, y + 3), top)


def table():
    im = hl.canvas(64, 32)
    fill(im, (2, 4, 61, 18), CREAM[3])                    # the laminate top
    fill(im, (2, 17, 61, 18), CREAM[2])
    fill(im, (2, 4, 61, 4), STEEL[5])
    fill(im, (2, 19, 61, 20), W[3])                       # the edge
    fill(im, (2, 20, 61, 20), W[1])
    for x in (6, 54):                                     # the legs
        fill(im, (x, 21, x + 3, 28), STEEL[2])
        fill(im, (x, 21, x, 28), STEEL[3])
        fill(im, (x + 3, 21, x + 3, 28), STEEL[1])
    plate_on(im, 8, 7, W[1], GOLD[2])
    plate_on(im, 44, 9, RED[0], RED[2])
    fill(im, (28, 7, 30, 12), BLUE[5])                    # two glasses of water
    fill(im, (30, 7, 30, 12), BLUE[3])
    fill(im, (34, 10, 36, 15), BLUE[5])
    fill(im, (36, 10, 36, 15), BLUE[3])
    hl.outline(im)
    return im


SPRITES = {
    'coco-ichibanya_0_0': front,
    'coco-in-floor-a_0_0': tiles(CREAM[2], CREAM[3], CREAM[1]),
    'coco-in-floor-b_0_0': tiles(STEEL[5], hl.rgb('fafcfd'), STEEL[4]),
    'coco-in-wall_0_0': wall,
    'coco-in-wall-menu_0_0': wall_menu,
    'coco-in-wall-pass_0_0': wall_pass,
    'coco-in-counter_0_0': counter,
    'coco-in-table_0_0': table,
}


def main(argv):
    built = {}
    for key, draw in SPRITES.items():
        im = hl.double(draw())
        im.save(f'assets/sprites/{key}.png')
        built[key] = im
        print(f'{key}: {im.width // 64}x{im.height // 64} cells')
    art_register.register(built)
    if '--sheet' in argv:
        out = argv[argv.index('--sheet') + 1]
        hl.sheet(list(built.values()), out)
        print(f'contact sheet -> {out}')


if __name__ == '__main__':
    main(sys.argv[1:])
