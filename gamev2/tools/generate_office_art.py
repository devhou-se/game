#!/usr/bin/env python3
"""generate_office_art.py — the four office-* sprites the shop floors still place,
redrawn on the game's 2x2 grid in the house look (issue #301).

  office-register_0_0       the till on a counter (Tops, over an office-counter2 cell)
  office-plant-b_0_0        a snake plant in a blue glazed pot (the Don Takote door)
  office-poster-menu_0_0    the wall calendar: bumped, it opens Time Travel
  office-poster-photo_0_0   a framed night landscape

They were slices of the old office pack, each 2x2 art pasted one pixel off the
grid; nothing drew them. The keys, the 64x64 size and the centred anchor stay,
so no map or config.json changes: tools/generate_houses.py (the shop floors)
and tools/generate_discount_stores.py place them as before. The rest of the
office kit is still the pack's slices; office-fridge is tools/generate_cooler_art.py.

Drawn in the house look (docs/generators-and-checks.md, "House look:
GuttyKreum"; the helpers are tools/house_look.py): every colour one of the
GuttyKreum sheets', light from the upper left, each closed with the pack's ink,
at half size (32px a cell) and doubled. Rectangles and single pixels only, so a
re-run paints the same pixels on any Pillow. Nothing is lit.

Run from gamev2/:  python3 tools/generate_office_art.py [--sheet out.png]
Needs Pillow. Writes the four PNGs only: the sprites are in config.json already.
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


SPRITES = {'register': register, 'plant-b': plant_b, 'poster-menu': poster_menu, 'poster-photo': poster_photo}


def main(argv):
    built = []
    for name, draw in SPRITES.items():
        key = f'office-{name}_0_0'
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
