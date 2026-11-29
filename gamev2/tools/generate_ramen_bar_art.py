#!/usr/bin/env python3
"""generate_ramen_bar_art.py — the ramen bars' own kit (issue #443): the
ramenya-in-* pieces tools/generate_houses.py's RAMEN layout furnishes
ShopAsahikawa_5_13 and ShopOsaka_45_37 with.

Drawn in the house look (docs/generators-and-checks.md, "House look:
GuttyKreum"; the helpers are tools/house_look.py): every colour one of the
GuttyKreum sheets', light from the upper left, the standing pieces closed with
the pack's ink, drawn at half size (32px a cell) and doubled. Rectangles,
single pixels and the game's 1-bit PixelMplus12 only, and fixed seeds, so a
re-run paints the same pixels on any Pillow. The timber is the Izakaya's
(generate_izakaya_art.W), and the noren piece is drawn on that tool's wall bay,
so a change to the Izakaya's wall drifts this tool until it is re-run.

  ramenya-in-range        4x2  a steel range: a fryer, the noodle boiler, two stock pots, their steam
  ramenya-in-prep         2x2  a steel prep table: a board with chashu, negi, noodles, a stack of bowls
  ramenya-in-wall-noren   3x2  a length of the Izakaya's wall: the kitchen pass under a red ラーメン noren
  ramenya-in-counter      6x1  the counter: a serving ledge, bowls of ramen, water, condiments; the till
  ramenya-in-stool        1x1  a red vinyl stool on a chrome post (a seat: src/utils/Seats.js)

What a bump on each opens is in src/utils/Interactions.js (the counter is the
till; nothing in the kitchen can be reached). No rubbish bin in it.

Run from gamev2/:  python3 tools/generate_ramen_bar_art.py [--sheet out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames;
generate_houses.py appends their palette keys when it places them.
"""
import random
import sys

import art_register
import generate_izakaya_art as iz
import house_look as hl

W = iz.W                            # the Izakaya's timber, dark to light
RED, GOLD, GREEN, BLUE, STEEL, NIGHT, CREAM, PINK = (hl.RAMPS[r] for r in (
    'red', 'gold', 'green', 'blue', 'steel', 'night', 'cream', 'pink'))
INK, INK_DEEP = hl.INK, hl.INK_DEEP
STEAM, STEAM_LO = hl.rgb('fafcfd'), hl.rgb('dae2e4')
fill, rows, dot = hl.fill, iz.rows, iz.dot


def steam(im, x, y, n=3, s=0):
    """Steam: opaque stepped puffs rising from (x, y), lit above, their foot in shade
    (generate_osaka_art.dt_steam's manner)."""
    for k in range(n):
        xx, yy, r = x + (0, 2, -1, 3, 1)[(k + s) % 5], y - k * 5, 2 - (k == n - 1)
        fill(im, (xx - r, yy - r + 1, xx + r, yy + r), STEAM)
        fill(im, (xx - r + 1, yy - r, xx + r - 1, yy + r), STEAM)
        fill(im, (xx - r + 1, yy + r, xx + r, yy + r), STEAM_LO)


# ---- the stool --------------------------------------------------------------------------
STOOL = ['....hhhhhhhh....',
         '..hhrrrrrrrrrl..',
         '.hrrhhrrrrrrrll.',
         '.rrrrrrrrrrrrrl.',
         '.lrrrrrrrrrrrll.',
         '..llllllllllll..',
         '....sdddddds....',
         '.......gd.......',
         '.......gd.......',
         '.......gd.......',
         '.....sgggdds....',
         '.......gd.......',
         '.......gd.......',
         '.......gd.......',
         '....ssssssss....',
         '...dddddddddd...']


def stool():
    im = hl.canvas(32, 32)
    art = hl.pixmap(STOOL, {'h': RED[3], 'r': RED[2], 'l': RED[1], 's': STEEL[3], 'd': STEEL[2], 'g': STEEL[4]})
    fill(im, (10, 28, 21, 28), W[0])            # its shadow on the boards
    hl.stamp(im, art, 8, 11)
    hl.outline(im)
    return im


# ---- what stands on the counter ---------------------------------------------------------
def bowl(im, cx):
    """A bowl of ramen on the counter top, centred on column cx: nori at the back rim,
    the broth, a slice of chashu and negi, a red band round the bowl."""
    fill(im, (cx + 1, 2, cx + 3, 5), NIGHT[2])  # the nori, standing at the back
    dot(im, cx + 1, 2, NIGHT[4])
    rows(im, 2 * cx + 1, 5, (9, 11, 11), CREAM[3])
    rows(im, 2 * cx + 1, 6, (9, 9), GOLD[1])    # the broth
    fill(im, (cx - 4, 6, cx - 3, 7), GOLD[2])
    fill(im, (cx - 2, 6, cx, 7), PINK[2])       # the chashu
    dot(im, cx, 7, PINK[1])
    dot(im, cx + 2, 7, GREEN[4])                # negi
    dot(im, cx + 3, 6, GREEN[4])
    rows(im, 2 * cx + 1, 8, (11, 9), CREAM[3])  # the bowl's side, and its band
    fill(im, (cx - 4, 8, cx + 4, 8), RED[1])
    dot(im, cx + 4, 9, CREAM[2])
    rows(im, 2 * cx + 1, 10, (5,), CREAM[1])    # the foot


def glass(im, x):
    fill(im, (x, 5, x + 2, 9), BLUE[5])
    fill(im, (x, 5, x + 2, 5), STEAM)
    dot(im, x + 2, 7, STEEL[5])
    fill(im, (x, 10, x + 2, 10), STEEL[4])


def jug(im, x):
    fill(im, (x, 3, x + 4, 10), STEEL[4])
    fill(im, (x, 3, x + 4, 3), STEEL[5])
    fill(im, (x, 4, x, 10), STEEL[5])
    fill(im, (x + 4, 4, x + 4, 10), STEEL[3])
    fill(im, (x + 1, 5, x + 3, 8), BLUE[5])
    fill(im, (x + 5, 4, x + 6, 4), STEEL[3])    # its handle
    fill(im, (x + 6, 5, x + 6, 8), STEEL[3])
    dot(im, x - 1, 3, STEEL[4])                 # the spout


def chopsticks(im, x):
    fill(im, (x, 6, x + 6, 10), W[1])
    fill(im, (x, 6, x + 6, 6), W[3])
    fill(im, (x + 1, 4, x + 5, 5), W[5])        # the tips standing in the box
    for i in range(1, 6, 2):
        dot(im, x + i, 4, W[4])


def condiments(im, x):
    fill(im, (x, 6, x + 2, 10), RED[1])         # the shichimi tin
    fill(im, (x, 6, x + 2, 6), RED[2])
    dot(im, x + 1, 8, CREAM[3])
    fill(im, (x + 4, 4, x + 6, 10), NIGHT[2])   # the soy bottle
    fill(im, (x + 5, 2, x + 5, 3), NIGHT[2])
    dot(im, x + 5, 2, RED[1])
    dot(im, x + 4, 5, NIGHT[4])


def counter():
    rnd = random.Random(443)
    im = hl.canvas(192, 32)
    fill(im, (0, 0, 191, 30), INK)
    fill(im, (1, 1, 190, 3), W[5])              # the serving ledge on the kitchen side
    fill(im, (1, 3, 190, 3), W[3])
    fill(im, (1, 4, 190, 12), W[4])             # the top, and its grain
    for _ in range(24):
        x, y = rnd.randrange(2, 182), rnd.randrange(5, 10)
        n = rnd.randrange(4, 9) + 1
        fill(im, (x, y, x + n - 1, y), rnd.choice((W[5], W[3])))
    fill(im, (1, 11, 190, 11), W[3])
    fill(im, (1, 12, 190, 12), W[2])
    fill(im, (1, 13, 190, 13), W[0])
    fill(im, (1, 14, 190, 28), W[1])            # the front, in boards
    for x in range(1, 191, 16):
        fill(im, (x, 14, x, 28), W[0])
        fill(im, (x + 1, 14, x + 1, 28), W[2])
    fill(im, (1, 23, 190, 23), STEEL[3])        # the foot rail
    fill(im, (1, 24, 190, 24), STEEL[4])
    fill(im, (1, 29, 190, 29), W[0])
    fill(im, (190, 14, 190, 29), W[0])
    for seat in (0, 2, 5):                      # seat centres 16 + 32 i
        bowl(im, 16 + 32 * seat)
    chopsticks(im, 40)
    glass(im, 52)
    condiments(im, 60)
    glass(im, 115)
    condiments(im, 124)
    jug(im, 142)
    return im


# ---- the kitchen: the range and the prep table, one line of steel -------------------------
def steel_body(im, x1):
    """The hob or worktop seen from above (y 28..37) and its front to the feet (y 61),
    from x 1 to x1."""
    fill(im, (1, 28, x1, 37), STEEL[4])
    fill(im, (1, 28, x1, 28), STEEL[5])
    fill(im, (1, 37, x1, 37), STEEL[2])
    fill(im, (1, 60, x1, 61), NIGHT[2])         # the dark gap under it
    for x in sorted({1, x1 - 2} | set(range(31, x1 - 2, 32))):
        fill(im, (x, 60, x + 2, 61), STEEL[2])  # its feet
        dot(im, x, 60, STEEL[3])


def stockpot(im, x0, x1, rim):
    """A steel stock pot standing on the hob, foot at y 33, mouth at `rim`, lit from the left."""
    fill(im, (x0, rim + 1, x1, 33), STEEL[3])
    fill(im, (x0, rim + 1, x0 + 1, 33), STEEL[5])
    fill(im, (x0 + 2, rim + 1, x0 + 4, 33), STEEL[4])
    fill(im, (x1 - 3, rim + 1, x1, 33), STEEL[2])
    fill(im, (x1, rim + 1, x1, 33), STEEL[1])
    fill(im, (x0, rim + 5, x1, rim + 5), STEEL[2])  # a pressed band
    fill(im, (x0, rim + 6, x1, rim + 6), STEEL[4])
    fill(im, (x0, rim, x1, rim), STEEL[5])      # the rim
    hy = rim + 8
    fill(im, (x0 - 3, hy, x0 - 1, hy + 2), STEEL[2])    # the side handles
    fill(im, (x0 - 3, hy, x0 - 1, hy), STEEL[4])
    fill(im, (x1 + 1, hy, x1 + 3, hy + 2), STEEL[2])
    fill(im, (x1 + 1, hy, x1 + 3, hy), STEEL[3])
    fill(im, (x0, 32, x1, 33), STEEL[1])        # its shade at the foot
    for x in range(x0 - 2, x1 + 3, 3):          # the ring of flame under it
        fill(im, (x, 34, x + 1, 35), BLUE[3])
        dot(im, x, 34, BLUE[4])


def range_():
    im = hl.canvas(128, 64)
    steel_body(im, 126)
    fill(im, (1, 38, 126, 42), STEEL[2])        # the control strip
    fill(im, (1, 38, 126, 38), STEEL[3])
    for i in range(4):
        x = 32 * i
        fill(im, (x + 14, 39, x + 17, 41), RED[1])  # a knob under each burner
        fill(im, (x + 15, 40, x + 16, 40), NIGHT[2])
        hl.shade(im, (x + 2, 43, x + 29, 59), hl.material('steel', 3))  # its door
        fill(im, (x + 7, 45, x + 24, 46), STEEL[5])     # the handle bar
        fill(im, (x + 7, 46, x + 24, 46), STEEL[2])
        if i:
            fill(im, (x, 43, x + 1, 59), STEEL[1])
    fill(im, (1, 43, 1, 59), STEEL[1])
    fill(im, (126, 43, 126, 59), STEEL[1])
    # cell 0: the fryer, its well of oil flush in the hob, a basket of karaage hooked on its rim
    fill(im, (4, 29, 29, 36), STEEL[1])
    fill(im, (5, 30, 28, 35), GOLD[1])
    fill(im, (5, 30, 28, 30), GOLD[2])
    for x in range(7, 28, 5):
        dot(im, x, 33, GOLD[2])
    fill(im, (8, 23, 21, 31), STEEL[3])         # the wire basket
    fill(im, (8, 23, 21, 23), STEEL[5])
    for x in range(9, 21, 3):
        for y in range(25, 31, 2):
            dot(im, x, y, GOLD[1])
            dot(im, x + 1, y, W[3])
    fill(im, (22, 25, 29, 26), W[4])            # its handle, hooked over the rim
    fill(im, (22, 26, 29, 26), W[3])
    # cell 1: the noodle boiler, a square well of water, four tebo baskets on its rim
    fill(im, (36, 29, 61, 36), STEEL[1])
    fill(im, (37, 30, 60, 35), STEEL[5])
    for x, y in ((39, 31), (45, 34), (52, 31), (58, 33)):
        fill(im, (x, y, x + 1, y), BLUE[5])
    for i in range(4):
        bx = 38 + 6 * i
        fill(im, (bx, 26, bx + 4, 31), STEEL[3])
        fill(im, (bx, 26, bx + 4, 26), STEEL[4])
        fill(im, (bx + 1, 27, bx + 3, 30), STEEL[2])
        fill(im, (bx + 1, 32, bx + 2, 39), W[4])    # the handle, towards the bar
        dot(im, bx + 2, 39, W[3])
    # cells 2 and 3: the big stock pot, and a lower one with its lid ajar
    stockpot(im, 68, 93, 8)
    fill(im, (70, 9, 91, 11), GOLD[1])          # the broth in its mouth
    fill(im, (70, 9, 91, 9), W[3])
    fill(im, (83, 9, 85, 10), GOLD[2])
    fill(im, (86, 2, 87, 11), W[4])             # the ladle, leaning out to the upper right
    fill(im, (87, 2, 87, 11), W[3])
    fill(im, (88, 1, 89, 3), W[4])
    stockpot(im, 100, 123, 13)
    fill(im, (102, 14, 121, 15), GOLD[1])
    fill(im, (99, 10, 116, 12), STEEL[4])       # the lid, pushed back off the mouth
    fill(im, (99, 10, 116, 10), STEEL[5])
    fill(im, (99, 12, 116, 12), STEEL[2])
    fill(im, (106, 8, 109, 9), STEEL[2])        # its knob
    dot(im, 106, 8, STEEL[4])
    hl.outline(im)
    fill(im, (0, 28, 0, 62), INK)
    fill(im, (127, 28, 127, 62), INK)
    fill(im, (0, 62, 127, 62), INK)
    # the steam, after the ink: it is not outlined
    steam(im, 75, 6, n=2, s=0)                  # a column from the big pot's mouth to the top
    steam(im, 81, 7, n=2, s=2)
    steam(im, 119, 8, n=2, s=1)                 # a shorter one from under the lid
    steam(im, 48, 23, n=2, s=3)                 # a wisp off the noodle water
    return im


def prep():
    im = hl.canvas(64, 64)
    steel_body(im, 62)
    fill(im, (1, 38, 62, 41), STEEL[3])         # the apron under the top
    fill(im, (1, 41, 62, 41), STEEL[2])
    fill(im, (1, 42, 62, 59), NIGHT[2])         # the open under-shelf
    fill(im, (1, 42, 3, 59), STEEL[3])
    fill(im, (1, 42, 1, 59), STEEL[4])
    fill(im, (60, 42, 62, 59), STEEL[2])
    fill(im, (4, 42, 59, 42), NIGHT[1])
    fill(im, (4, 57, 59, 58), STEEL[3])         # the shelf
    fill(im, (4, 57, 59, 57), STEEL[4])
    fill(im, (4, 59, 59, 59), STEEL[2])
    fill(im, (8, 47, 24, 56), STEEL[3])         # a steel pot on it
    fill(im, (8, 47, 24, 47), STEEL[5])
    fill(im, (8, 48, 9, 56), STEEL[4])
    fill(im, (22, 48, 24, 56), STEEL[2])
    fill(im, (32, 49, 55, 56), W[2])            # and a crate
    fill(im, (32, 49, 55, 49), W[4])
    fill(im, (32, 52, 55, 52), W[1])
    fill(im, (43, 49, 44, 56), W[1])
    # on the top: a tray of noodle nests, the board with chashu and a knife, a tub of negi
    fill(im, (3, 30, 17, 36), STEEL[3])
    fill(im, (3, 30, 17, 30), STEEL[5])
    for x in (4, 9, 13):
        rows(im, 2 * x + 3, 31, (3, 4, 4, 3), CREAM[2])
        dot(im, x + 1, 32, CREAM[3])
    fill(im, (20, 30, 45, 36), W[4])            # the cutting board
    fill(im, (20, 30, 45, 30), W[5])
    fill(im, (20, 36, 45, 36), W[3])
    fill(im, (23, 31, 31, 34), PINK[2])         # a slab of chashu
    fill(im, (23, 31, 31, 31), PINK[3])
    fill(im, (23, 34, 31, 34), PINK[1])
    fill(im, (31, 31, 31, 34), W[3])
    fill(im, (34, 32, 41, 33), STEEL[5])        # the knife
    fill(im, (34, 33, 41, 33), STEEL[3])
    fill(im, (42, 32, 44, 33), W[1])
    fill(im, (48, 30, 59, 36), STEEL[5])        # the tub of negi
    fill(im, (49, 31, 58, 35), GREEN[3])
    for x in range(49, 58, 2):
        dot(im, x, 32 + x % 3, GREEN[4])
    # at the back: a stack of three bowls (the counter's, from the side) and two bottles of tare
    for i in range(3):
        y = 25 - 5 * i
        rows(im, 2 * 12 + 1, y - 3, (13, 13, 11, 9), CREAM[3])
        fill(im, (6, y - 2, 18, y - 2), RED[1])
        dot(im, 17, y - 1, CREAM[2])
        fill(im, (10, y + 1, 14, y + 1), CREAM[1])
    fill(im, (8, 26, 16, 27), CREAM[1])
    for x, cap in ((24, RED[1]), (30, GOLD[2])):
        fill(im, (x, 19, x + 3, 28), W[1] if cap == RED[1] else NIGHT[2])
        fill(im, (x, 19, x, 28), W[3])
        fill(im, (x + 1, 15, x + 2, 18), NIGHT[2])
        fill(im, (x + 1, 14, x + 2, 14), cap)
        fill(im, (x, 22, x + 3, 25), CREAM[3])  # the label
        dot(im, x + 1, 23, RED[1])
    hl.outline(im)
    fill(im, (0, 28, 0, 62), INK)
    fill(im, (63, 28, 63, 62), INK)
    fill(im, (0, 62, 63, 62), INK)
    return im


# ---- the wall with the pass and its noren -----------------------------------------------
def wall_noren():
    im = hl.canvas(96, 64)
    iz.bay(im, 0, 96)
    hl.scanlines(im, (4, 7, 95, 41), NIGHT[2], NIGHT[3])    # the pass, into the dark kitchen
    fill(im, (4, 7, 95, 7), INK_DEEP)           # under the beam's shadow
    fill(im, (2, 8, 93, 9), GOLD[2])            # the noren's pole
    fill(im, (2, 8, 93, 8), GOLD[3])
    for i, ch in enumerate('ラーメン'):
        x0 = 5 + 23 * i
        box = (x0, 10, x0 + 20, 30)
        hl.shade(im, box, hl.material('red', 1))
        fill(im, (x0 + 20, 10, x0 + 20, 30), RED[0])
        w, _ = hl.text_size(ch)
        hl.text(im, x0 + (20 - w) // 2, 14, ch, CREAM[3], shadow=RED[0])
    return im


SPRITES = {'range': range_, 'prep': prep, 'wall-noren': wall_noren, 'counter': counter, 'stool': stool}


def main(argv):
    built = {}
    for name, draw in SPRITES.items():
        key = f'ramenya-in-{name}_0_0'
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
