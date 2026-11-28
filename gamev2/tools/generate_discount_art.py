#!/usr/bin/env python3
"""generate_discount_art.py — interior signage for the Don Takote discount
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


def goods(kind):
    """One cell of gondola, packed: cartons piled on its top, three shelves of stock behind red price rails."""
    def draw():
        im = hl.canvas(32, 32)
        rows = STOCK[kind]
        hl.fill(im, (1, 8, 30, 30), T('steel', 2))                       # the frame
        hl.fill(im, (1, 8, 1, 30), T('steel', 4)); hl.fill(im, (30, 8, 30, 30), T('steel', 1))
        for x0, x1, y0 in ((2, 12, 2), (14, 21, 4), (23, 29, 1)):         # the pile on top
            _carton(im, (x0, y0, x1, 8))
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
}
# depthBias 1: these hang ON the wall panel behind them, which Y-sorts to
# the same depth - the bias settles the tie (see shrine-top in tiled/README.md)
ON_WALL = {'don-takote-sign', 'don-takote-pop-yen', 'don-takote-pop-sale'}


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
