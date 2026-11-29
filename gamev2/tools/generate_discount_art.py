#!/usr/bin/env python3
"""generate_discount_art.py — interior signage for the Dan Takote discount
store (issue #91): the pieces tools/generate_discount_stores.py dresses the
shop floor with.

  don-takote-sign_0_0      5x2  the facade's own sign board, hung on the back wall
  don-takote-wall_0_0      1x1  back-wall panel, lower row: gold over the blue price band
  don-takote-wall-top_0_0  1x1  back-wall panel, upper row: plain gold under a red trim
  don-takote-pop-yen_0_0   1x1  wall POP card: red ¥ on a gold card
  don-takote-pop-sale_0_0  1x1  wall POP card: the octopus mascot on blue

and the sales floor of Sapporo's store (issue #373), drawn with
tools/house_look.py only:

  don-takote-floor_0_0     1x1  the floor tile: four vinyl tiles, steel and snow
  don-takote-goods-snacks_0_0 / -home_0_0 / -toys_0_0
                           1x1  a cell of gondola, packed with stock
  don-takote-pallet_0_0    2x1  wrapped cases of tea on a pallet
  don-takote-wagon_0_0     2x1  the bargain wagon (not `-bin`: the lint reads that as a rubbish bin)
  don-takote-till_0_0      2x1  the checkout
  don-takote-baskets_0_0   1x1  a stack of shopping baskets

The look is the house look of the GuttyKreum pack (the approved Sendai /
Kanazawa / Fukuoka art): every colour is one the pack's own sheets use
(art-source/GuttyKreum), the outline is the pack's navy, not black, the light
comes from the upper left on every piece, and the shop's loud yellow is the
pack's dim gold. Only the sign's LETTERING comes from the facade sprite
(assets/sprites/discount-store_0_0.png, drawn by tools/extract_city.py), and
only as a mask: which cells are ink, by luminance, recoloured here. The board,
its band and studs, the octopus mascot, the panels and the cards are drawn.
So it needs no Japanese font (unlike extract_city.py) - re-run it after
extract_city.py changes the sign.

Like the facade's, the art is drawn at half size and pixel-doubled, so its
pixels are the size of the furniture next to it, with rectangles and points
only (no Pillow ellipse, polygon or slanted line, which move by a pixel
between Pillow versions). Registers every key in config.json spriteMetadata +
tileNames. Needs Pillow.

Run from gamev2/:  python3 tools/generate_discount_art.py [--preview out.png]
"""
import json, math, sys
from PIL import Image, ImageDraw

from generate_hokkaido import outline, rgb
from generate_sendai_art import P_SHADE

FACADE = 'assets/sprites/discount-store_0_0.png'
INK, EDGE = rgb('0a1627'), rgb('172459')
WHITE, WHITE_LO = rgb('fafcfd'), rgb('dae2e4')
GOLD_LIT, GOLD_HI, GOLD, GOLD_LO = rgb('f3d890'), rgb('e3c587'), rgb('c6a663'), rgb('a7843b')
RED_LIT, RED_HI, RED, RED_LO = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
BLUE_HI, BLUE, BLUE_LO = rgb('588cc6'), rgb('425faa'), rgb('314b8e')
SLATE = rgb('5b6c79')


def double(im):
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


def lettering():
    """The two lines of the facade's sign, as cells: (name, hook). Dark on the
    light board, light on the dark band, so it holds if the facade is recoloured."""
    im = Image.open(FACADE).convert('RGB').crop((0, 0, 320, 128)).resize((160, 64), Image.NEAREST)
    px = im.load()
    lum = lambda x, y: (299 * px[x, y][0] + 587 * px[x, y][1] + 114 * px[x, y][2]) // 1000
    name = [(x, y) for y in range(9, 45) for x in range(38, 156) if lum(x, y) < 110]
    hook = [(x, y) for y in range(47, 61) for x in range(4, 156) if lum(x, y) > 150]
    return name, hook


def octopus(im, cx, cy, r):
    """The red octopus off the facade, drawn: a round head cut flat at the
    bottom, a hem, legs every few pixels alternately long and short, square
    eyes and a straight mouth; lit from the upper left and edged in navy."""
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    big = r > 8
    hw = lambda dy: math.isqrt(r * r - dy * dy + r) if -r <= dy < r - 2 else -1
    inside = lambda x, dy: abs(x - cx) <= hw(dy)
    for dy in range(-r, r - 2):
        for x in range(cx - hw(dy), cx + hw(dy) + 1):
            # a ball: a lit rim on the upper left, a shaded one on the lower right
            c = RED_HI if not inside(x - 2, dy - 2) else RED_LO if not inside(x + 2, dy + 2) else RED
            d.point((x, cy + dy), c)
    # the legs: 2 wide every 5, a gap showing between them (every 4 when small), off a hem row
    leg, step, n = (2, 5, 5) if big else (2, 4, 4)
    x0 = cx - (n * step - (step - leg)) // 2
    hem = cy + r - 2
    d.rectangle([x0, hem, x0 + n * step - (step - leg) - 1, hem], fill=RED)
    d.point((x0, hem), RED_HI)
    long_, short = (8, 5) if big else (4, 2)
    for i in range(n):
        x = x0 + i * step
        y1 = hem + (long_ if i % 2 == 0 else short)
        d.rectangle([x, hem + 1, x + leg - 1, y1], fill=RED)
        d.rectangle([x + leg - 1, hem + 1, x + leg - 1, y1], fill=RED_LO)
        if big:
            d.point((x, hem + 1), RED_HI)
    # the face
    if big:
        for ex in (cx - 6, cx + 4):
            d.rectangle([ex, cy - 3, ex + 2, cy], fill=WHITE)
            d.rectangle([ex, cy, ex + 2, cy], fill=WHITE_LO)
            d.point((ex + 1, cy - 1), INK)
        d.rectangle([cx - 3, cy + 4, cx + 3, cy + 4], fill=INK)
        d.rectangle([cx - 6, cy - 6, cx - 5, cy - 6], fill=RED_LIT)
    else:
        for ex in (cx - 4, cx + 3):
            d.rectangle([ex, cy - 1, ex + 1, cy], fill=WHITE)
        d.point((cx - 3, cy), INK)
        d.point((cx + 3, cy), INK)
        d.rectangle([cx - 1, cy + 2, cx + 1, cy + 2], fill=INK)
        d.rectangle([cx - 3, cy - 4, cx - 2, cy - 4], fill=RED_LIT)
    outline(layer, EDGE)
    im.alpha_composite(layer)


def sign():
    """The rooftop board, hung on the back wall: gold board in a red frame with
    its marquee studs, the name in ink, the blue band with the hook line, the
    octopus."""
    W, H = 160, 64
    im = Image.new('RGBA', (W, H), GOLD_HI)
    d = ImageDraw.Draw(im)
    box = lambda x0, y0, x1, y1, c: d.rectangle([x0, y0, x1, y1], fill=c)
    box(0, 0, W - 1, H - 1, EDGE)
    box(1, 1, W - 2, H - 2, RED_LO)                         # the red frame, lit top and left
    box(1, 1, W - 3, H - 3, RED_HI)
    box(2, 2, W - 3, H - 3, GOLD_HI)
    box(2, 2, W - 3, 2, GOLD_LIT)                           # the board: lit top and left, shaded bottom and right
    box(2, 2, 2, 45, GOLD_LIT)
    box(3, 43, W - 3, 45, GOLD)
    box(W - 4, 3, W - 3, 45, GOLD)
    for x in range(8, W - 6, 8):                            # marquee studs
        box(x, 6, x + 1, 7, RED)
        d.point((x, 6), RED_HI)
        d.point((x + 1, 7), RED_LO)
    box(2, 46, W - 3, 46, EDGE)                             # the band
    box(2, 47, W - 3, 61, BLUE)
    box(2, 47, W - 3, 47, BLUE_HI)
    box(2, 60, W - 3, 61, BLUE_LO)
    name, hook = lettering()
    for cells, shade, ink in ((name, GOLD, INK), (hook, BLUE_LO, WHITE)):
        for x, y in cells:
            d.point((x + 1, y + 1), shade)
        for x, y in cells:
            d.point((x, y), ink)
    octopus(im, 21, 25, 11)
    return double(im)


def panel(d, y0, y1):
    """A cell's width of gold wall panel, lit on the left, its seam on the right."""
    d.rectangle([0, y0, 31, y1], fill=GOLD)
    d.rectangle([0, y0, 0, y1], fill=GOLD_HI)
    d.rectangle([31, y0, 31, y1], fill=GOLD_LO)


def wall():
    """One cell of back wall: gold panel, the blue band with white price dashes
    along the bottom, a skirting line where it meets the floor."""
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    panel(d, 0, 19)
    d.rectangle([0, 19, 31, 19], fill=GOLD_LO)
    d.rectangle([0, 20, 31, 20], fill=EDGE)
    d.rectangle([0, 21, 31, 28], fill=BLUE)
    d.rectangle([0, 21, 31, 21], fill=BLUE_HI)
    d.rectangle([0, 27, 31, 28], fill=BLUE_LO)
    for x in range(3, 30, 8):
        d.rectangle([x, 24, x + 3, 24], fill=WHITE)
        d.rectangle([x, 25, x + 3, 25], fill=WHITE_LO)
    d.rectangle([0, 29, 31, 29], fill=SLATE)
    d.rectangle([0, 30, 31, 31], fill=INK)
    return double(im)


def wall_top():
    """The panel row above it: plain gold under a red trim along the ceiling,
    the trim's shade on the panel."""
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    panel(d, 0, 31)
    d.rectangle([0, 0, 31, 0], fill=EDGE)
    d.rectangle([0, 1, 31, 1], fill=RED_HI)
    d.rectangle([0, 2, 31, 3], fill=RED)
    d.rectangle([0, 4, 31, 4], fill=RED_LO)
    d.rectangle([0, 5, 31, 6], fill=GOLD_LO)
    for x in range(0, 32, 2):
        d.point((x, 7), GOLD_LO)
    return double(im)


def card(fill, hi, lo, edge_hi, edge_lo):
    """A POP card hanging on two strings, its shade on the wall; returns (image, draw)."""
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([6, 28, 29, 28], fill=P_SHADE)
    d.rectangle([28, 8, 29, 27], fill=P_SHADE)
    for x in (9, 22):
        d.rectangle([x, 0, x, 5], fill=EDGE)
    d.rectangle([4, 5, 27, 27], fill=fill, outline=EDGE)
    d.rectangle([5, 6, 26, 6], fill=hi)
    d.rectangle([5, 25, 26, 26], fill=lo)
    d.rectangle([6, 7, 25, 25], outline=edge_hi)
    d.rectangle([6, 25, 25, 25], fill=edge_lo)
    d.rectangle([25, 7, 25, 25], fill=edge_lo)
    return im, d


def pop_yen():
    im, d = card(GOLD_HI, GOLD_LIT, GOLD, RED, RED_LO)
    # a chunky yen sign: the Y, then the two bars
    for i in range(5):
        d.rectangle([10 + i, 9 + i, 11 + i, 10 + i], fill=RED)
        d.rectangle([20 - i, 9 + i, 21 - i, 10 + i], fill=RED)
    for i in range(5):                                      # the arms' lit tops
        d.point((11 + i, 9 + i), RED_HI)
        d.point((20 - i, 9 + i), RED_HI)
    d.point((10, 9), RED_HI)
    d.point((21, 9), RED_HI)
    d.rectangle([15, 14, 16, 23], fill=RED)
    d.rectangle([11, 16, 20, 17], fill=RED)
    d.rectangle([11, 20, 20, 21], fill=RED)
    d.rectangle([11, 17, 20, 17], fill=RED_LO)
    d.rectangle([11, 21, 20, 21], fill=RED_LO)
    d.rectangle([15, 23, 16, 23], fill=RED_LO)
    return double(im)


def pop_sale():
    im, d = card(BLUE, BLUE_HI, BLUE_LO, WHITE, WHITE_LO)
    octopus(im, 16, 15, 6)
    return double(im)


# ---- the sales floor (issue #373): tools/house_look.py only ------------------------------
import house_look as hl

T = hl.tone
STOCK = {
    # what a gondola carries: its three shelves, each a run of packs, (width, ramp, tone). Two ramps a kind,
    # so a cell stays inside the recipe's 16 colours
    'snacks': ([(3, 'red', 2), (3, 'gold', 3), (2, 'red', 2), (4, 'gold', 3)],
               [(4, 'gold', 3), (4, 'red', 2)],
               [(2, 'gold', 3), (3, 'red', 2), (3, 'gold', 3), (3, 'red', 2)]),
    'home':   ([(2, 'blue', 3), (2, 'cream', 2), (3, 'blue', 3), (2, 'cream', 2)],
               [(4, 'cream', 2), (4, 'blue', 3)],
               [(3, 'blue', 3), (2, 'cream', 2), (2, 'blue', 3), (3, 'cream', 2)]),
    'toys':   ([(5, 'purple', 3), (4, 'pink', 2)],
               [(3, 'pink', 2), (3, 'purple', 3), (2, 'pink', 2), (4, 'purple', 3)],
               [(4, 'purple', 3), (5, 'pink', 2), (3, 'purple', 3)]),
    # the shelf kinds every store has since issue #430
    'beauty': ([(3, 'pink', 2), (2, 'green', 3), (4, 'pink', 2), (3, 'green', 3)],
               [(2, 'green', 3), (3, 'pink', 2), (2, 'green', 3), (5, 'pink', 2)],
               [(4, 'pink', 2), (3, 'green', 3), (3, 'pink', 2)]),
    'drinks': ([(2, 'blue', 4), (2, 'orange', 2), (2, 'blue', 4), (3, 'orange', 2)],
               [(3, 'orange', 2), (2, 'blue', 4), (2, 'blue', 4), (3, 'orange', 2)],
               [(2, 'blue', 4), (3, 'orange', 2), (2, 'blue', 4), (2, 'orange', 2)]),
    'party':  ([(4, 'purple', 4), (3, 'gold', 3), (2, 'purple', 4), (4, 'gold', 3)],
               [(3, 'gold', 3), (5, 'purple', 4), (3, 'gold', 3)],
               [(2, 'purple', 4), (4, 'gold', 3), (3, 'purple', 4), (3, 'gold', 3)]),
}


def _carton(im, box):
    """A cardboard carton: lit top and left, a tape line down the middle."""
    x0, y0, x1, y1 = box
    hl.fill(im, box, T('gold', 2))
    hl.bevel(im, box, hl.material('gold', 2))
    hl.fill(im, ((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), T('cream', 2))


def _run(im, x0, x1, y0, y1, run):
    """A shelf of goods from x0 to x1: packs of the run's widths, each lit on top, a gap of the back between."""
    hl.fill(im, (x0, y0, x1, y1), T('night', 3))
    x, i = x0, 0
    while x <= x1:
        w, ramp, t = run[i % len(run)]
        w = min(w, x1 - x + 1)
        hl.fill(im, (x, y0 + 1, x + w - 1, y1), T(ramp, t))
        hl.fill(im, (x, y0 + 1, x + w - 1, y0 + 1), T(ramp, t + 1))
        if w > 1:
            hl.fill(im, (x + w - 1, y0 + 2, x + w - 1, y1), T(ramp, t - 1))
        x, i = x + w, i + 1


def _cartons(im):
    for x0, x1, y0 in ((2, 12, 2), (14, 21, 4), (23, 29, 1)):
        _carton(im, (x0, y0, x1, 8))


def _pop_cards(im):
    """POP cards on sticks: a pink one and a green one leaning out over the shelf."""
    for x0, y0, ramp, t in ((3, 0, 'pink', 2), (17, 1, 'green', 3)):
        hl.fill(im, (x0 + 5, y0 + 6, x0 + 5, 8), T('steel', 4))
        hl.fill(im, (x0, y0, x0 + 10, y0 + 5), T(ramp, t)); hl.bevel(im, (x0, y0, x0 + 10, y0 + 5), hl.material(ramp, t))
        hl.fill(im, (x0 + 2, y0 + 2, x0 + 8, y0 + 3), T('cream', 3))


def _bottle_necks(im):
    """The necks of a row of bottles too tall for the top shelf, caps alternately blue and orange."""
    for i, x in enumerate(range(3, 29, 4)):
        ramp = 'blue' if i % 2 == 0 else 'orange'
        hl.fill(im, (x, 4, x + 1, 8), T('blue', 3) if ramp == 'blue' else T('orange', 1))
        hl.fill(im, (x, 4, x, 8), T('blue', 4) if ramp == 'blue' else T('orange', 2))
        hl.fill(im, (x - 1, 2, x + 2, 3), T(ramp, 3))


def _masks(im):
    """A heap of party masks: round faces, purple and gold, with their eye holes."""
    for x0, y0, ramp, t in ((2, 3, 'gold', 3), (10, 1, 'purple', 4), (19, 3, 'gold', 3), (24, 2, 'purple', 4)):
        hl.fill(im, (x0, y0, x0 + 6, 8), T(ramp, t)); hl.fill(im, (x0, y0, x0 + 6, y0), T(ramp, t + 1))
        hl.fill(im, (x0 + 1, y0 + 2, x0 + 2, y0 + 2), T('night', 1)); hl.fill(im, (x0 + 4, y0 + 2, x0 + 5, y0 + 2), T('night', 1))


TOPS = {'beauty': _pop_cards, 'drinks': _bottle_necks, 'party': _masks}


def goods(kind):
    """One cell of gondola, packed: cartons (or the kind's own pile) on its top, three shelves of stock
    behind red price rails."""
    def draw():
        im = hl.canvas(32, 32)
        rows = STOCK[kind]
        hl.fill(im, (1, 8, 30, 30), T('steel', 2))                       # the frame
        hl.fill(im, (1, 8, 1, 30), T('steel', 4)); hl.fill(im, (30, 8, 30, 30), T('steel', 1))
        TOPS.get(kind, _cartons)(im)                                     # the pile on top
        for i, run in enumerate(rows):
            y = 10 + i * 6
            _run(im, 2, 29, y, y + 4, run)
            hl.fill(im, (2, y + 5, 29, y + 5), T('red', 2))               # the price rail
            for x in range(4, 29, 6):
                hl.fill(im, (x, y + 5, x + 2, y + 5), T('gold', 3))
        hl.fill(im, (1, 28, 30, 30), T('steel', 1)); hl.fill(im, (1, 28, 30, 28), T('steel', 4))
        hl.outline(im)
        return hl.double(im)
    return draw


def pallet():
    """Cases of tea on a pallet, three high in their wrap, a price card stuck on the front."""
    im = hl.canvas(64, 32)
    for x in (2, 22, 42):                                               # the pallet's blocks and deck
        hl.fill(im, (x, 27, x + 19, 30), T('gold', 0))
    hl.fill(im, (1, 25, 62, 26), T('gold', 1)); hl.fill(im, (1, 25, 62, 25), T('gold', 2))
    for row, y in enumerate((17, 9, 1)):
        for col in range(4):
            x = 2 + col * 15 + (row % 2) * 1
            hl.shade(im, (x, y, x + 13, y + 7), hl.material('green', 3), part=4)
            hl.fill(im, (x, y + 3, x + 13, y + 4), T('cream', 3))           # the label band
            hl.fill(im, (x + 2, y + 3, x + 6, y + 3), T('green', 1))
            hl.fill(im, (x + 13, y, x + 13, y + 7), T('green', 1))
    px = im.load()
    for i in range(7):                                                  # the wrap catches the light
        px[6 + i, 14 - i] = T('snow', 3); px[36 + i, 20 - i] = T('snow', 3)
    hl.fill(im, (24, 10, 39, 22), T('cream', 3)); hl.bevel(im, (24, 10, 39, 22), hl.material('cream', 2))
    hl.text(im, 26, 11, '安', T('red', 1))
    hl.outline(im)
    return hl.double(im)


def wagon():
    """The bargain wagon: a wire cart on casters heaped with odds and ends, a card on a pole over it."""
    im = hl.canvas(64, 32)
    for x in (5, 56):                                                   # legs and casters
        hl.fill(im, (x, 22, x + 1, 28), T('steel', 3))
        hl.fill(im, (x - 1, 28, x + 2, 30), T('steel', 1)); hl.fill(im, (x, 29, x + 1, 29), T('steel', 4))
    hl.shade(im, (2, 12, 61, 22), hl.material('red', 1))                # the bin's panel
    hl.fill(im, (2, 11, 61, 11), T('steel', 5)); hl.fill(im, (2, 12, 61, 12), T('red', 3))
    for x in range(6, 60, 6):                                           # its wires
        hl.fill(im, (x, 13, x, 22), T('red', 0))
    hl.fill(im, (18, 13, 45, 21), T('gold', 3)); hl.fill(im, (18, 21, 45, 21), T('gold', 2))   # the card on its front
    hl.text(im, 20, 14, 'SALE', T('red', 0))
    heap = [(3, 7, 9, 'blue', 3), (10, 5, 15, 'gold', 3), (16, 8, 21, 'red', 2), (22, 6, 28, 'blue', 3),
            (29, 4, 34, 'gold', 3), (35, 7, 41, 'red', 2), (42, 5, 47, 'blue', 3), (48, 8, 53, 'gold', 3),
            (54, 6, 60, 'red', 2)]
    for x0, y0, x1, ramp, t in heap:
        hl.fill(im, (x0, y0, x1, 10), T(ramp, t))
        hl.fill(im, (x0, y0, x1, y0), T(ramp, t + 1)); hl.fill(im, (x1, y0 + 1, x1, 10), T(ramp, t - 1))
    hl.outline(im)
    return hl.double(im)


def till():
    """The checkout: a register and a belt on a steel top, the lane's red front with its sign."""
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 9, 62, 14), T('steel', 4)); hl.fill(im, (1, 9, 62, 9), T('steel', 5))
    hl.fill(im, (1, 14, 62, 14), T('steel', 2))
    hl.scanlines(im, (26, 10, 60, 13), T('night', 3), T('night', 2))    # the belt
    hl.fill(im, (44, 5, 57, 11), T('gold', 3)); hl.bevel(im, (44, 5, 57, 11), hl.material('gold', 2))   # a basket on it
    for x in range(46, 57, 3):
        hl.fill(im, (x, 7, x, 10), T('gold', 1))
    hl.fill(im, (5, 1, 20, 10), T('steel', 2)); hl.bevel(im, (5, 1, 20, 10), hl.material('steel', 2))   # the register
    hl.fill(im, (7, 3, 14, 6), T('night', 3)); hl.fill(im, (8, 4, 12, 4), T('blue', 4))
    for x in (16, 18):
        for y in (3, 5, 7):
            im.putpixel((x, y), T('steel', 5))
    hl.shade(im, (2, 15, 61, 30), hl.material('red', 1))                # the front
    hl.fill(im, (2, 15, 61, 15), T('red', 0))
    hl.fill(im, (2, 27, 61, 28), T('gold', 2)); hl.fill(im, (2, 27, 61, 27), T('gold', 3))
    hl.text(im, 20, 16, 'レジ', T('cream', 3), T('red', 0))
    hl.outline(im)
    return hl.double(im)


def baskets():
    """The shopping baskets by the door: a stack of five, gold plastic, the top one's handles up."""
    im = hl.canvas(32, 32)
    for i in range(5):
        y = 24 - i * 4
        hl.fill(im, (5, y, 26, y + 5), T('gold', 2))
        hl.fill(im, (4, y, 27, y), T('gold', 3)); hl.fill(im, (4, y + 1, 27, y + 1), T('gold', 1))
        for x in range(7, 26, 3):
            hl.fill(im, (x, y + 2, x, y + 4), T('gold', 0))
    hl.fill(im, (6, 29, 25, 30), T('gold', 0))
    hl.fill(im, (9, 3, 10, 7), T('steel', 3)); hl.fill(im, (21, 3, 22, 7), T('steel', 3))
    hl.fill(im, (9, 2, 22, 3), T('steel', 4)); hl.fill(im, (9, 2, 22, 2), T('steel', 5))
    hl.outline(im)
    return hl.double(im)


def floor():
    """The sales floor: four vinyl tiles a cell, cream and grey by turns, lit top and left, a seam bottom and right."""
    im = hl.canvas(32, 32)
    for ty in range(2):
        for tx in range(2):
            a, hi, lo = ((T('steel', 5), T('snow', 3), T('steel', 4)) if (tx + ty) % 2 == 0
                         else (T('snow', 2), T('snow', 3), T('snow', 1)))
            x, y = tx * 16, ty * 16
            hl.fill(im, (x, y, x + 15, y + 15), a)
            hl.fill(im, (x, y, x + 15, y), hi); hl.fill(im, (x, y, x, y + 15), hi)
            hl.fill(im, (x, y + 15, x + 15, y + 15), lo); hl.fill(im, (x + 15, y, x + 15, y + 15), lo)
    return hl.double(im)


# ---- issue #430: the pieces that make every store too much ------------------------------
def tower():
    """A rack from floor to ceiling: six shelves of mixed packs, cartons jammed in at the top, a price card half way up."""
    im = hl.canvas(32, 64)
    hl.fill(im, (1, 6, 30, 62), T('steel', 2))
    hl.fill(im, (1, 6, 1, 62), T('steel', 4)); hl.fill(im, (30, 6, 30, 62), T('steel', 1))
    for x0, x1, y0 in ((2, 10, 1), (11, 20, 3), (21, 29, 0)):
        _carton(im, (x0, y0, x1, 6))
    # three ramps only, so two cells stay inside the recipe's 16 colours
    runs = [[(3, 'red', 2), (4, 'blue', 3), (3, 'gold', 3)], [(4, 'blue', 3), (3, 'red', 2), (3, 'gold', 3)],
            [(2, 'gold', 3), (5, 'red', 2), (3, 'blue', 3)], [(3, 'blue', 3), (3, 'gold', 3), (4, 'red', 2)],
            [(4, 'red', 2), (3, 'blue', 3), (2, 'gold', 3), (2, 'blue', 3)], [(3, 'red', 2), (3, 'gold', 3), (4, 'blue', 3)]]
    for i, run in enumerate(runs):
        y = 8 + i * 9
        _run(im, 2, 29, y, y + 6, run)
        hl.fill(im, (2, y + 7, 29, y + 7), T('red', 2))
        for x in range(4, 29, 6):
            hl.fill(im, (x, y + 7, x + 2, y + 7), T('gold', 3))
    hl.fill(im, (8, 29, 23, 39), T('gold', 3)); hl.bevel(im, (8, 29, 23, 39), hl.material('gold', 2))   # the price card
    hl.text(im, 10, 30, '99', T('red', 1))
    hl.fill(im, (1, 61, 30, 62), T('steel', 1)); hl.fill(im, (1, 61, 30, 61), T('steel', 4))
    hl.outline(im)
    return hl.double(im)


def _burst(im, cx, cy, r0, r1, points, colour):
    """A starburst, a pixel at a time: inside where the distance is under a radius that swings between r0 and r1."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            dx, dy = x - cx + 0.5, y - cy + 0.5
            a = math.atan2(dy, dx) * points / (2 * math.pi)
            r = r0 + (r1 - r0) * abs(1 - 2 * (a - math.floor(a)))
            if dx * dx + dy * dy <= r * r:
                px[x, y] = colour


def _big_text(im, x, y, s, colour, shadow=None):
    """s at twice the font's size (the poster's shout): its mask pixel-doubled, then set."""
    mask = hl.text_mask(s)
    mask = mask.resize((mask.width * 2, mask.height * 2), Image.NEAREST)
    if shadow:
        im.paste(shadow, (x + 1, y + 1), mask)
    im.paste(colour, (x, y), mask)
    return mask.size


def poster(face, frame, frame_hi, frame_lo):
    """A wall poster two panels tall, built like the ad pool's boards: a frame lit top and left over the face."""
    im = hl.canvas(64, 64)
    hl.fill(im, (1, 1, 62, 62), frame); hl.bevel(im, (1, 1, 62, 62), (frame, frame_hi, frame_lo, None))
    hl.fill(im, (3, 3, 60, 60), face)
    return im


def poster_geki():
    """激安 in red on gold, a starburst behind it, a ¥ card in the corner."""
    im = poster(T('gold', 3), T('red', 2), T('red', 3), T('red', 0))
    _burst(im, 32, 30, 16, 26, 12, T('orange', 3))
    _burst(im, 32, 30, 12, 20, 12, T('gold', 4))
    w, h = hl.text_size('激安')
    _big_text(im, 32 - w, 30 - h, '激安', T('red', 1), T('red', 0))
    hl.fill(im, (5, 49, 58, 58), T('red', 1)); hl.fill(im, (5, 49, 58, 49), T('red', 2))
    hl.text(im, 32 - hl.text_size('SALE')[0] // 2, 49, 'SALE', T('gold', 3))
    hl.outline(im)
    return hl.double(im)


def poster_tokka():
    """大特価 in cream on red over ¥99, a blue band at the foot."""
    im = poster(T('red', 2), T('gold', 2), T('gold', 3), T('gold', 0))
    hl.fill(im, (3, 3, 60, 4), T('red', 3))
    w, h = hl.text_size('大特価')
    hl.text(im, 32 - w // 2, 7, '大特価', T('cream', 3), T('red', 0))
    _burst(im, 32, 37, 13, 21, 10, T('gold', 3))
    w, h = hl.text_size('¥99')
    _big_text(im, 32 - w, 37 - h, '¥99', T('red', 1), T('red', 0))
    hl.fill(im, (3, 54, 60, 60), T('blue', 2)); hl.fill(im, (3, 54, 60, 54), T('blue', 3))
    for x in range(6, 58, 8):
        hl.fill(im, (x, 57, x + 3, 57), T('cream', 3))
    hl.outline(im)
    return hl.double(im)


def banner(face, hi, lo, words, ink, shade, trim):
    """A card hung on two strings over an aisle. It is laid on the gondola cell behind the aisle and drawn in
    that cell's lower half, its strings running up to the ceiling: the aisle stays clear, so a shopper walks
    under it seen whole, and nobody can stand where it hides them (the cell it is on is solid)."""
    im = hl.canvas(64, 32)
    for x in (12, 50):
        hl.fill(im, (x, 0, x, 18), T('steel', 3))
    hl.fill(im, (4, 19, 59, 29), face)
    hl.fill(im, (4, 19, 59, 19), hi); hl.fill(im, (4, 29, 59, 29), lo); hl.fill(im, (59, 19, 59, 29), lo)
    for x in range(5, 58, 4):                                           # a trim of dashes along the hem
        hl.fill(im, (x, 28, x + 1, 28), trim)
    w, h = hl.text_size(words)
    hl.text(im, 32 - w // 2, 20 + (8 - h) // 2, words, ink, shade)
    for x in (7, 55):                                                   # a star either side
        hl.fill(im, (x - 1, 23, x + 1, 23), ink); hl.fill(im, (x, 22, x, 24), ink)
    hl.outline(im)
    return hl.double(im)


def banner_sale():
    return banner(T('red', 2), T('red', 3), T('red', 1), 'SALE', T('gold', 3), T('red', 0), T('gold', 2))


def banner_yasui():
    # 安い! is 12 rows of font, too tall for the card: it shouts the price
    return banner(T('gold', 3), T('gold', 4), T('gold', 2), '¥100', T('red', 1), T('gold', 1), T('red', 2))


def sticker():
    """A floor sticker: a yellow and ink hazard-striped ring round a red 安 on a cream disc, worn at one edge. Flat:
    no outline, transparent round it."""
    im = hl.canvas(32, 32)
    px = im.load()
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            d2 = dx * dx + dy * dy
            if d2 <= 9.5 * 9.5:
                px[x, y] = T('cream', 3)
            elif d2 <= 11 * 11:
                px[x, y] = T('red', 2)
            elif d2 <= 14.5 * 14.5:
                px[x, y] = T('gold', 3) if (x + y) // 3 % 2 else T('night', 1)
    w, h = hl.text_size('安')
    hl.text(im, 16 - (w + 1) // 2, 16 - h // 2, '安', T('red', 1))
    for x, y in ((25, 22), (26, 21), (24, 24), (27, 19), (22, 26), (26, 23), (28, 20), (23, 25), (25, 25)):
        px[x, y] = (0, 0, 0, 0)                                         # the worn edge: scuffed through to the floor
    return hl.double(im)


def beacon():
    """A red patrol lamp on a steel stand, a SALE placard under it."""
    im = hl.canvas(32, 32)
    hl.fill(im, (8, 28, 23, 30), T('steel', 1)); hl.fill(im, (8, 28, 23, 28), T('steel', 4))   # the foot
    hl.fill(im, (15, 9, 16, 27), T('steel', 3)); hl.fill(im, (15, 9, 15, 27), T('steel', 4))   # the pole
    for y, (x0, x1) in zip(range(1, 9), ((14, 17), (13, 18), (12, 19), (11, 20), (11, 20), (11, 20), (11, 20), (10, 21))):
        hl.fill(im, (x0, y, x1, y), T('red', 2))
        hl.fill(im, (x0, y, x0, y), T('red', 3)); hl.fill(im, (x1, y, x1, y), T('red', 1))
    hl.fill(im, (13, 2, 14, 4), T('red', 4))                            # the lamp's shine
    hl.fill(im, (9, 8, 22, 8), T('steel', 2))                           # its base ring
    hl.fill(im, (3, 14, 28, 24), T('gold', 3)); hl.bevel(im, (3, 14, 28, 24), hl.material('gold', 3))
    hl.text(im, 16 - hl.text_size('SALE')[0] // 2, 15, 'SALE', T('red', 1))
    hl.outline(im)
    return hl.double(im)


ART = {
    'don-takote-sign': sign,
    'don-takote-wall': wall,
    'don-takote-wall-top': wall_top,
    'don-takote-pop-yen': pop_yen,
    'don-takote-pop-sale': pop_sale,
    # the sales floor (issue #373)
    'don-takote-floor': floor,
    'don-takote-goods-snacks': goods('snacks'),
    'don-takote-goods-home': goods('home'),
    'don-takote-goods-toys': goods('toys'),
    'don-takote-pallet': pallet,
    'don-takote-wagon': wagon,
    'don-takote-till': till,
    'don-takote-baskets': baskets,
    # every store's loud floor (issue #430)
    'don-takote-goods-beauty': goods('beauty'),
    'don-takote-goods-drinks': goods('drinks'),
    'don-takote-goods-party': goods('party'),
    'don-takote-goods-tower': tower,
    'don-takote-poster-geki': poster_geki,
    'don-takote-poster-tokka': poster_tokka,
    'don-takote-banner-sale': banner_sale,
    'don-takote-banner-yasui': banner_yasui,
    'don-takote-sticker': sticker,
    'don-takote-beacon': beacon,
}
# depthBias 1: these hang ON the wall panel behind them, which Y-sorts to
# the same depth - the bias settles the tie (see shrine-top in tiled/README.md)
ON_WALL = {'don-takote-sign', 'don-takote-pop-yen', 'don-takote-pop-sale', 'don-takote-poster-geki', 'don-takote-poster-tokka'}

# What the store's own signs light, at every hour (the room is `neonLight`; src/utils/Glows.js): spots in
# cells from the sprite's top left. Written to spriteMetadata[key]['glow']. No pulse faster than two a second
PINK, CYAN, YELLOW, COOL, LAMP = 0xff5fa8, 0x4fe0e8, 0xffd24a, 0xbfd4ff, 0xff3020   # Glows.js's names; LAMP is the beacon's
GLOW = {
    'don-takote-sign': [{'x': x, 'y': 0.5, 'r': 1.2, 'ry': 0.6, 'color': YELLOW, 'a': 0.6, 'pulse': {'period': p, 'depth': 0.6}}
                        for x, p in ((1.2, 900), (2.5, 1100), (3.8, 1300))],
    'don-takote-poster-geki': [{'x': 1.0, 'y': 1.0, 'r': 1.1, 'color': PINK, 'a': 0.7, 'flicker': True}],
    'don-takote-poster-tokka': [{'x': 1.0, 'y': 1.0, 'r': 1.1, 'color': CYAN, 'a': 0.7, 'pulse': {'period': 700, 'depth': 0.7}}],
    'don-takote-beacon': [{'x': 0.5, 'y': 0.3, 'r': 1.2, 'color': LAMP, 'a': 0.9, 'pulse': {'period': 600, 'depth': 0.9}}],
    'don-takote-wagon': [{'x': 1.0, 'y': 0.55, 'r': 0.9, 'ry': 0.5, 'color': YELLOW, 'a': 0.5, 'pulse': {'period': 1500, 'depth': 0.5}}],
    'don-takote-till': [{'x': 0.4, 'y': 0.2, 'r': 0.5, 'color': COOL, 'a': 0.5}],
}


def main():
    preview = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    cfg = json.load(open('config.json'))
    out = []
    for name, make in ART.items():
        im = make()
        assert im.width % 64 == 0 and im.height % 64 == 0, (name, im.size)
        key = f'{name}_0_0'
        im.save(f'assets/sprites/{key}.png')
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        if name in ON_WALL:
            cfg['spriteMetadata'][key]['depthBias'] = 1
        if name in GLOW:
            cfg['spriteMetadata'][key]['glow'] = GLOW[name]
        cfg.setdefault('tileNames', {})[key] = name
        out.append(im)
        print(f'{key}: {im.width // 64}x{im.height // 64} cells')
    open('config.json', 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
    if preview:
        sheet = Image.new('RGBA', (sum(i.width + 16 for i in out) + 16, max(i.height for i in out) + 32), (60, 60, 70, 255))
        x = 16
        for i in out:
            sheet.alpha_composite(i, (x, 16)); x += i.width + 16
        sheet.save(preview)


if __name__ == '__main__':
    main()
