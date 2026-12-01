#!/usr/bin/env python3
"""generate_karuizawa_art.py — draw Karuizawa's sprites (issues #68, #256).

Karuizawa is the fifth district of the stitched `TokyoCity`, out of Shinjuku's
west gate (tools/generate_karuizawa.py). No asset pack has its art, so it is
drawn here in the house look (docs/generators-and-checks.md, issue #317): the
GuttyKreum sheets' colours only, at half size and pixel-doubled, with a 1px ink
outline in the pack's navy.

  karuizawa-fingerpost_0_0     1x2  the fingerpost inside the gate: a wooden
                                    post on a stone foot, one cream arm pointing
                                    east (Shinjuku, then Tokyo), one west (up
                                    the road)
  karuizawa-larch_0_0          2x3  a larch in November: a narrow cone of
                                    drooping boughs, ragged gold clumps shading
                                    through green and teal into blue and
                                    purple, on a straight bare trunk, needles
                                    in its ground shade
  karuizawa-larch_0_1          2x4  the same tree a row taller
  karuizawa-falls_0_0          8x3  Shiraito Falls: a low, wide, mossy rock wall
                                    curved round its pool, hundreds of white
                                    threads coming out of a seam in the face (not
                                    over the top), foam at the foot. The end cells
                                    of its bottom row are rock arms on the bank;
                                    between them the last rows are clear, and the
                                    pool (pond-autotile, on the Water layer) shows
  karuizawa-corn-stall_0_0     3x2  the roadside corn stand by the bus stop: an
                                    indigo striped awning on two posts, cobs on a
                                    charcoal grill, a basket of corn in the husk,
                                    the counter to the south

Kyu-Karuizawa Ginza's three shopfronts (issue #261, part 2 of #256), each 3x4
with its door in the middle cell of its bottom row (roomgen.SHOP_DOORS) and
its window and door the pack's dark glass by day and in GLOW at night, the
glow spots written to its spriteMetadata (src/utils/Glows.js). Autumn, no snow; the lettering is too
small to read:

  karuizawa-shop-bakery_0_0    3x4  the tiny boulangerie: cream plaster and
                                    dark half-timbering under a steep red-brown
                                    gable, a window of loaves and an apple
                                    pie, a board with a loaf on it
  karuizawa-shop-jam_0_0       3x4  the jam and souvenir shop: white clapboard
                                    under a green roof with a dormer, two
                                    windows of red, purple and orange jars, a
                                    board with a jar on it
  karuizawa-shop-lounge_0_0    3x4  the cocktail lounge: dark timber over a
                                    stone dado under a low slate gable, a small
                                    window with bottles, a brass lantern
                                    by the door, a board with a cocktail glass

And the inside of each (issue #562; tools/generate_houses.py BOULANGERIE, JAMSHOP, LOUNGE), in the fronts' own
colours. A wall piece (1x2 or wider, 2 rows) fills its cells and carries its room's beam and skirting; the rest
stand on the floor, outlined:

  karuizawa-bakery-in-floor           1x1  terracotta quarry tiles, four to a cell
  karuizawa-bakery-in-wall            1x2  the half-timbering from inside: plaster between posts, a boarded dado
  karuizawa-bakery-in-wall-shelves    3x2  the same wall with three shelves of bread, sacks of flour
  karuizawa-bakery-in-wall-oven       2x2  the brick oven under the chimney, its door open on embers, a peel
  karuizawa-bakery-in-counter         3x1  the pastry case (the till): croissants and tarts behind glass
  karuizawa-bakery-in-breads          2x1  a trestle table of baskets, baguettes and round loaves
  karuizawa-bakery-in-trays           1x1  a stand of baking trays, a jar of tongs
  karuizawa-jam-in-wall-a, -b         1x2  the back wall of jars: small jars; tall jars, juice, tins
  karuizawa-jam-in-counter            2x1  white clapboard under a timber top, wrapping paper, the till
  karuizawa-jam-in-table              2x1  the tasting table: a checked cloth, open jars, crackers
  karuizawa-jam-in-apples             1x1  the front's crate of apples
  karuizawa-jam-in-postcards          1x2  a spinner of postcards: the falls, the larches, the woods
  karuizawa-lounge-in-wall            1x2  dark boards over the stone dado
  karuizawa-lounge-in-wall-fireplace  3x2  the stone chimney breast, a mantel, a fire, logs in a niche
  karuizawa-lounge-in-wall-backbar    3x2  a dark mirror, two shelves of bottles, cupboards
  karuizawa-lounge-in-counter         3x1  the bar (the till): a shaker, cocktails, a brass rail
  karuizawa-lounge-in-armchair        1x1  a wing chair in oxblood leather (a seat)
  karuizawa-lounge-in-table           1x1  a low round table, a candle, nuts
  karuizawa-lounge-in-rug             1x1  an oxblood weave
  karuizawa-lounge-in-lantern         1x2  the front's brass lantern on a chain, hung over the bar

And, at the head of the road (issue #262, part 3): the larches (a 2x3 and a 2x4),
Shiraito Falls (8x3) and the corn stall (3x2). Nothing here is lettered but the
shopfronts' boards: the falls and the stall need no font.

Deterministic and idempotent: rewrites the PNGs in assets/sprites/ and
registers them in config.json spriteMetadata + tileNames. Needs Pillow.

Run from gamev2/ BEFORE generate_karuizawa.py:
    python3 tools/generate_karuizawa_art.py [--preview out.png]
"""
import json
import math
import random
import sys
from PIL import Image

from generate_hokkaido import C, rgb, canvas, outline
from generate_sendai_art import foliage, ground_shade, pane, roof_tile, speck, stem, LEAF

# The house look (docs/generators-and-checks.md, "House look: GuttyKreum"): every colour here is one of the
# GuttyKreum sheets' (tools/tests/karuizawa-art.test.js holds the sprites to them). The names are this file's
# own, so a redraw of another town's tool does not move Karuizawa.
INK = rgb('0a1627')
WHITE, PAPER, PAPER_LO, PAPER_DK = rgb('ffffff'), rgb('fafcfd'), rgb('dae2e4'), rgb('a4b0b5')    # paint, clapboard
CREAM, CREAM_LO, CREAM_DK = rgb('e4cecc'), rgb('be9e8c'), rgb('8e7366')
WOOD, WOOD_HI, WOOD_LO, WOOD_DK = rgb('bb8971'), rgb('d7b6ab'), rgb('86624f'), rgb('594b45')
STONE, STONE_LO, STONE_DK = rgb('bcc7cc'), rgb('848295'), rgb('47485d')
RED, RED_HI, RED_LO, RED_DK = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31'), rgb('8a3a22')
GOLD, GOLD_HI, GOLD_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b')         # the pack's dim gold: lamps, brass, corn, bread
NAVY, GLASS = rgb('172459'), rgb('2c2d51')
GREEN_HI, GREEN, GREEN_LO = rgb('93c297'), rgb('6c8e7f'), rgb('506b6b')      # husks, stalks
# the Ginza's own colours
PLASTER, PLASTER_LO = rgb('e4cecc'), rgb('d7b6ab')
TIMBER, TIMBER_HI, TIMBER_LO = rgb('6d483b'), rgb('86624f'), rgb('4d3326')   # half-timbering, frames
BRICK, BRICK_LO = rgb('aa4d31'), rgb('8a3a22')
CRUST, CRUST_HI, CRUST_LO = GOLD, GOLD_HI, GOLD_LO                           # bread
MOSS, MOSS_HI, MOSS_LO = rgb('506b6b'), rgb('6c8e7f'), rgb('395050')         # the jam shop's roof and paint
MOSS_ROOF = [rgb(c) for c in ('2e4040', '395050', '6c8e7f', '4a6262', '506b6b')]   # roof_tile's five tones, in green
JAMS = (rgb('d16b56'), rgb('8f72b6'), rgb('ce6a42'))                         # strawberry, blueberry, apricot
DUSK, DUSK_LO, DUSK_HI = rgb('493938'), rgb('2a2636'), rgb('6d574e')         # the lounge's dark boards
OXBLOOD, OXBLOOD_LO, OXBLOOD_HI = rgb('8a3a22'), rgb('5b283b'), rgb('aa4d31')
SLATE, SLATE_HI, SLATE_LO = rgb('53596d'), rgb('78768a'), rgb('39374c')
LEAVES = (rgb('ce6a42'), rgb('aa4d31'), rgb('c6a663'))                       # fallen maple and larch
# the falls', the larches' and the stall's own colours
LARCH = [rgb(c) for c in 'f3d890 c6a663 c6a663 c6a663 c6a663 a7843b a7843b a7843b 93c297 508582 425faa 3c396d'.split()]
WATER, WATER_LO, WATER_HI = WHITE, rgb('d1e2eb'), rgb('8ec2fa')              # WATER_HI is pond-autotile's own highlight
BARK, BARK_LO = rgb('7f513b'), rgb('594b45')
ROCK, ROCK_HI, ROCK_LO, ROCK_DK, ROCK_WET = rgb('848295'), rgb('a4b0b5'), rgb('5f6177'), rgb('47485d'), rgb('2a3151')
INDIGO, INDIGO_HI, INDIGO_LO = rgb('314b8e'), rgb('425faa'), rgb('172459')
BOOTH, BOOTH_LO = rgb('322b38'), rgb('21272d')                               # the stall's back cloth, in shadow
EMBER, HUSK_HI, ICE = rgb('ce6a42'), rgb('b1dfdc'), rgb('bbe9ff')            # a coal; a husk's lit edge; the cocktail glass
CRUST_PALE, CHALK, GLARE = rgb('e3c587'), rgb('21272d'), rgb('4b6396')       # a pale loaf; a blackboard; the glare on dark glass
SHADE = rgb('2a3151', 90)                                                    # the pack's ground shade


def on_shade(im, cx, y, w):
    """The sprite, outlined, over the pack's ground shade (2a3151 at alpha 90): the shade gets no ink."""
    outline(im, INK)
    out, d = canvas(im.width // C, im.height // C)
    ground_shade(d, cx, y, w)
    out.alpha_composite(im)
    return out


def fingerpost():
    im, d = canvas(1, 2)                 # 32 x 64; it stands on the lower cell
    d.rectangle([14, 6, 17, 60], fill=WOOD); d.line([(17, 6), (17, 60)], fill=WOOD_LO)
    d.rectangle([13, 4, 18, 6], fill=WOOD_LO); d.line([(13, 4), (18, 4)], fill=WOOD)     # the cap
    d.rectangle([11, 59, 20, 62], fill=STONE_LO); d.line([(11, 59), (20, 59)], fill=STONE)
    # the arms: a board with a pointed end, a line of lettering, its lower edge in shadow
    for y, tip, back in ((10, 29, 9), (21, 2, 22)):         # east (Shinjuku, Tokyo) above, west (the road) below
        x0, x1 = sorted((back, tip + (-4 if tip > back else 4)))
        d.rectangle([x0, y, x1, y + 7], fill=CREAM)
        d.polygon([(tip, y + 3), (tip, y + 4), (x1 if tip > back else x0, y + 7),
                   (x1 if tip > back else x0, y)], fill=CREAM)
        d.line([(x0, y), (x1, y)], fill=WHITE)
        d.line([(x0, y + 7), (x1, y + 7)], fill=CREAM_LO)
        for x in range(x0 + 2, x1 - 1, 2):                  # the name, too small to read
            d.point((x, y + 3), fill=WOOD_DK); d.point((x, y + 4), fill=CREAM_DK)
        d.point((15, y + 2), fill=WOOD_DK); d.point((16, y + 5), fill=WOOD_DK)           # the nails
    outline(im, INK)
    return im


def larch(rows):
    """A larch in November, `rows` cells tall: tiers of drooping boughs, narrow
    at the leader and widest low down, ragged gold clumps shading through green
    and teal into blue and purple, on a straight trunk that is bare in the
    bottom cell. Lit from the upper left."""
    def build():
        im, d = canvas(2, rows)
        h = rows * C
        stem(d, 30, 10, h - 7, 4)
        d.rectangle([28, h - 7, 35, h - 6], fill=BARK_LO); d.rectangle([28, h - 7, 29, h - 7], fill=BARK)   # the root flare
        tiers = 3 * rows - 2                                              # 7 or 10
        clumps = []
        for i in reversed(range(tiers)):                                  # the lowest first: each tier hangs over the one below
            y = 12 + i * (h - 48) // (tiers - 1)
            w = 6 + i * (18 if rows == 3 else 20) // (tiers - 1) + (i * 5 % 3 - 1)   # how far the bough reaches
            lean = i % 2                                                  # no two tiers end alike
            if w > 12:                                                    # the ends droop, and hang lowest at the tips
                clumps += [(33 - w + lean, y + 4, 4, 3), (30 + w - lean, y + 4, 4, 3)]
            if w > 8:
                clumps += [(32 - w // 2, y + 2, w // 3 + 2, 4), (31 + w // 2, y + 2, w // 3 + 2, 4)]
            clumps.append((32, y, max(4, w // 2), 4))
        foliage(im, clumps + [(32, 6, 2, 6)], LARCH, 3 * rows)            # and the leader
        im = on_shade(im, 32, h - 10, 16)
        px = im.load()
        for y in range(h - 10, h - 4):                                    # fallen needles in the shade
            for x in range(14, 51):
                if px[x, y][3] == 90 and speck(x, y, rows) < 8:
                    px[x, y] = (GOLD, GOLD_LO)[speck(x, y, 1) % 2]
        return im
    return build


def falls():
    """Shiraito Falls, 8x3: the wall is drawn as a shallow horseshoe (its middle
    further off, so higher up the picture, its two ends coming forward as rock
    arms). The water comes out of a seam part-way down the face, not over the
    top. Under the six middle cells the picture stops short of its bottom edge:
    the pool lies there, on the Water layer."""
    im, d = canvas(8, 3)
    W = 8 * C
    rnd = random.Random(262)
    bow = lambda x: ((x - (W - 1) / 2) / ((W - 1) / 2)) ** 2             # 0 in the middle, 1 at either end
    top = lambda x: 9 + round(8 * bow(x))                                # the wall's top edge
    foot = lambda x: 74 + round(6 * bow(x))                              # the foot of the face, behind the foam
    seam = lambda x: top(x) + 19 + round(1.5 * math.sin(x / 9)) + (x % 23 == 0)
    A, B = C + 3, W - C - 4                                              # the curtain: x = A..B

    # ---- the face: banded rock, darker and wet below the seam -----------------------
    for x in range(2, W - 2):
        for y in range(top(x), foot(x) + 1):
            band = (y - top(x) + round(2 * math.sin(x / 17))) // 5
            c = (ROCK, ROCK_LO)[band % 2]
            if (x * 7 + y * 13) % 11 == 0:
                c = ROCK_LO if c == ROCK else ROCK_DK
            if A - 2 <= x <= B + 2 and y >= seam(x):
                c = ROCK_WET if (x + y // 3) % 5 else ROCK_DK
            d.point((x, y), fill=c)
        if A - 2 <= x <= B + 2:
            d.point((x, seam(x) - 2), fill=ROCK_HI)                       # the lip the water comes out under
            d.point((x, seam(x) - 1), fill=ROCK_DK)
    # ---- the arms: boulders either side, down to the bank ------------------------------
    for side in (0, 1):
        m = (lambda x: W - 1 - x) if side else (lambda x: x)
        for x0, y0, x1, y1 in ((1, 40, 30, 82), (4, 62, 37, 94), (0, 70, 20, 93)):
            l, r = sorted((m(x0), m(x1)))
            d.ellipse([l, y0, r, y1], fill=ROCK_LO)
            d.ellipse([l + 1, y0, r - 4, y1 - 6], fill=ROCK)              # lit from the upper left, both sides
            d.chord([l, y0, r, y1], 25, 155, fill=ROCK_DK)
            d.line([(l + 5, y0 + 5), (l + 12, y0 + 3)], fill=ROCK_HI)
        d.line([(m(22), 66), (m(30), 70)], fill=ROCK_DK)                  # a crack between the boulders
        foliage(im, [(m(15), 46, 11, 5)], LEAF, 3 + side)                  # moss on its shoulder
    # ---- moss and ferns along the top, hanging a little way down the face --------------
    for n, x in enumerate(range(7, W - 4, 11)):                           # ferns hanging a little way down the face
        if n % 3 != 1:
            foliage(im, [(x + 4, top(x) + 6 + n % 2, 4, 4 + n % 3)], LEAF, 40 + n)
    foliage(im, [(x, top(x) + 1 - (n % 3 == 0), 8 + n % 2, 4 + n % 2) for n, x in enumerate(range(8, W - 6, 10))],
            LEAF, 262)                                                    # and cushions of moss over them
    for x in (20, 58, 97, 141, 176, 215, 238):                            # larch needles blown onto it
        d.point((x, top(x) + 1), fill=GOLD); d.point((x + 3, top(x) - 1), fill=GOLD_HI)
    outline(im, INK)
    # ---- the threads: drawn after the outline, so no ink runs along the foam -----------
    run = 0
    for x in range(A, B + 1):
        r = rnd.random()
        end = foot(x) + rnd.randint(0, 2)
        if r < 0.66 and run < 2 and x % 31 > 2:                           # thin: never three abreast, and a few bare ribs of rock
            run += 1
            y0 = seam(x) + rnd.choice((0, 0, 0, 1, 2, 6, 11))            # most from the seam, some from lower cracks
            c = WATER if r < 0.36 else WATER_LO if r < 0.54 else WATER_HI
            d.line([(x, y0), (x, end)], fill=c)
            if r < 0.1:                                                   # a thread broken on a ledge
                d.line([(x, y0 + 14), (x, y0 + 16)], fill=ROCK_WET)
        else:
            run = 0
            for y in range(foot(x) - 14, end + 1):                        # spray between the threads, thicker lower down
                if rnd.random() < (y - foot(x) + 15) / 22:
                    d.point((x, y), fill=WATER_LO if (x + y) % 3 else WATER_HI)
    for x in range(A - 2, B + 3):                                         # foam where they land, and the mist over it
        t = min(x - (A - 2), B + 2 - x)
        y0 = foot(x) - (2 if t > 2 else 0) - rnd.randint(0, 2)
        y1 = foot(x) + 5 + rnd.randint(0, 2) - (2 if t < 2 else 0)
        for y in range(y0, y1 + 1):
            c = WATER if y < y1 - 1 else WATER_LO if y < y1 else WATER_HI
            if (x + y * 3) % 7 == 0 and y > y0:
                c = WATER_LO
            d.point((x, y), fill=c)
        if rnd.random() < 0.3:
            d.point((x, y0 - 2 - rnd.randint(0, 5)), fill=WATER)
        if rnd.random() < 0.25:                                           # a ripple going out over the pool
            d.point((x, y1 + 2 + rnd.randint(0, 2)), fill=WATER_HI)
    return im


def corn_stall():
    """The roadside stand, 3x2: its counter is the lower cell, bumped from the south."""
    im, d = canvas(3, 2)                 # 96 x 64
    # ---- inside: the back cloth in shadow --------------------------------------------
    d.rectangle([7, 18, 88, 40], fill=BOOTH)
    d.rectangle([7, 18, 88, 22], fill=BOOTH_LO)
    # ---- the awning: a lean-to of striped canvas, a scalloped valance -----------------
    for y in range(2, 17):
        x0, x1 = 6 - (y - 2) // 4, 89 + (y - 2) // 4
        for x in range(x0, x1 + 1):
            band = ((x - 3) // 6) % 2
            c = (CREAM, INDIGO)[band]
            if y < 4:
                c = (PAPER, INDIGO_HI)[band]                          # the ridge pole catches the light
            if y > 13:
                c = (CREAM_LO, INDIGO_LO)[band]
            d.point((x, y), fill=c)
    for x in range(2, 94):
        band = ((x - 3) // 6) % 2
        d.line([(x, 17), (x, 20 + ((x - 3) % 6 in (2, 3)) - ((x - 3) % 6 in (0, 5)))], fill=(CREAM, INDIGO)[band])
    d.line([(2, 17), (93, 17)], fill=INK)                                 # the fold where the valance hangs
    for x in (5, 89):                                                     # the posts
        d.rectangle([x, 21, x + 1, 60], fill=WOOD)
        d.line([(x + 1, 21), (x + 1, 60)], fill=WOOD_LO)
    # ---- the counter -------------------------------------------------------------------
    d.rectangle([3, 39, 92, 42], fill=WOOD); d.line([(3, 39), (92, 39)], fill=WOOD_HI)
    d.rectangle([4, 43, 91, 60], fill=WOOD_LO); d.line([(4, 43), (91, 43)], fill=WOOD_DK)
    for x in range(4, 92, 11):
        d.line([(x, 44), (x, 60)], fill=WOOD_DK)                          # its boards
    d.line([(4, 60), (91, 60)], fill=WOOD_DK)
    d.rectangle([3, 61, 92, 62], fill=SHADE)
    d.rectangle([41, 46, 54, 56], fill=CREAM); d.line([(41, 56), (54, 56)], fill=CREAM_LO)      # the price card: a cob, no words
    d.rectangle([44, 50, 50, 52], fill=GOLD); d.line([(44, 50), (50, 50)], fill=GOLD_HI)
    d.line([(51, 49), (52, 48)], fill=GREEN); d.line([(51, 53), (52, 54)], fill=GREEN)
    d.point((47, 44), fill=WOOD_DK)                                       # its pin
    # ---- the charcoal grill, cobs turning on it ------------------------------------------
    d.rectangle([13, 31, 52, 38], fill=STONE_DK); d.line([(13, 31), (52, 31)], fill=STONE_LO)
    d.rectangle([12, 30, 53, 30], fill=STONE)
    for x in range(15, 52, 2):
        d.point((x, 37), fill=RED_HI if (x // 2) % 3 else EMBER)   # the coals, through the vents
    for k, x in enumerate(range(16, 46, 12)):
        y = 26 + (k == 1)
        d.rectangle([x + 1, y, x + 8, y + 3], fill=GOLD)                 # a cob: rounded ends, rows of kernels
        d.line([(x, y + 1), (x, y + 2)], fill=GOLD); d.line([(x + 9, y + 1), (x + 9, y + 2)], fill=GOLD_LO)
        d.line([(x + 1, y), (x + 8, y)], fill=GOLD_HI)
        d.line([(x + 1, y + 3), (x + 8, y + 3)], fill=GOLD_LO)
        for kx in range(x + 2, x + 9, 2):
            d.point((kx, y + 1), fill=GOLD_HI); d.point((kx - 1, y + 2), fill=GOLD_LO)
        d.point((x + 3 + k, y + 2), fill=BARK); d.point((x + 6, y + 1), fill=BARK)   # where the soy has caught
        d.line([(x - 3, y + 2), (x - 1, y + 2)], fill=CREAM)              # the stick
    for sx, sy in ((19, 22), (20, 20), (30, 23), (31, 21), (41, 22), (40, 19)):
        d.point((sx, sy), fill=STONE_LO if sy % 2 else CREAM_DK)          # smoke
    # ---- a basket of corn in the husk, and a brush in its pot of soy ---------------------
    d.rectangle([64, 31, 84, 38], fill=WOOD)
    for x in range(64, 85, 3):
        d.line([(x, 31), (x, 38)], fill=WOOD_LO)
    d.line([(64, 34), (84, 34)], fill=WOOD_LO); d.line([(63, 30), (85, 30)], fill=WOOD_HI)
    for k, x in enumerate((65, 70, 75, 80)):                              # cobs stood in it, husks peeled back off the tip
        y = 22 + (k * 2) % 3
        d.rectangle([x, y + 3, x + 3, 29], fill=GREEN_HI)
        d.line([(x + 3, y + 3), (x + 3, 29)], fill=GREEN); d.line([(x, y + 4), (x, 29)], fill=HUSK_HI)
        d.rectangle([x + 1, y, x + 2, y + 3], fill=GOLD); d.point((x + 1, y), fill=GOLD_HI)
        d.point((x - 1, y + 2), fill=GREEN_HI); d.point((x + 4, y + 2), fill=GREEN)                # the husk, opened
    d.rectangle([55, 33, 59, 38], fill=WOOD_DK); d.line([(55, 33), (59, 33)], fill=BOOTH_LO)
    d.line([(58, 32), (60, 27)], fill=CREAM)
    outline(im, INK)
    return im


def gable(d, apex, eave, half, thick, hi, mid, lo, step=5):
    """The roof of a front gable as it is seen from the street: a band `thick`
    deep down each slope from the apex (y, on the centre line) to the eaves
    (y, `half` columns out), lit along its top and shaded along its foot."""
    for x in range(48 - half, 48 + half):
        out = abs(x - 47.5)
        y = apex + round((eave - apex) * out / half)
        d.line([(x, y), (x, y + thick - 1)], fill=lo if int(out) % step == step - 1 else mid)
        d.point((x, y), fill=hi)
        d.point((x, y + thick - 1), fill=lo)


def lettering(d, x0, x1, y, ink, soft):
    """A line of a name, too small to read."""
    for x in range(x0, x1 + 1):
        if (x - x0) % 4 != 3:
            d.point((x, y + (x * 7) % 2), fill=ink); d.point((x, y + 2), fill=soft if (x * 5) % 3 else ink)


def loaf(d, x0, y0, x1, y1, crust=CRUST):
    d.ellipse([x0, y0, x1, y1], fill=crust)
    d.chord([x0, y0, x1, y1], 20, 160, fill=CRUST_LO)
    for x in range(x0 + 2, x1 - 1, 3):
        d.line([(x + 1, y0 + 1), (x, y0 + 2)], fill=CRUST_HI)


def stone_course(d, x0, y0, x1, y1, rows=7, bond=10):
    """Dressed stone: a lit top edge, courses `rows` deep with staggered joints."""
    d.rectangle([x0, y0, x1, y1], fill=STONE_LO)
    d.line([(x0, y0), (x1, y0)], fill=STONE)
    for n, y in enumerate(range(y0 + rows, y1 + 1, rows)):
        d.line([(x0, y), (x1, y)], fill=STONE_DK)
    for n, y in enumerate(range(y0, y1 + 1, rows)):
        for x in range(x0 + 3 + (n % 2) * (bond // 2), x1, bond):
            d.line([(x, y + 1), (x, min(y1, y + rows - 1))], fill=STONE_DK)
            if x + 1 <= x1:
                d.point((x + 1, y + 1), fill=STONE)


def fallen(d, cells):
    """Autumn: a few fallen leaves, one pixel each."""
    for n, (x, y) in enumerate(cells):
        d.point((x, y), fill=LEAVES[n % 3])


def step(d, x0, x1):
    """The door's stone step, on the sprite's bottom edge."""
    d.rectangle([x0, 124, x1, 126], fill=STONE_LO)
    d.line([(x0, 124), (x1, 124)], fill=STONE)


def shop_bakery():
    """The tiny boulangerie: a half-timbered front gable, steep and red-brown."""
    im, d = canvas(3, 4)                 # 96 x 128; the door is cell (1, 3)
    # the chimney, behind the east slope
    d.rectangle([65, 9, 74, 38], fill=BRICK)
    for y in range(11, 38, 3):
        d.line([(65, y), (74, y)], fill=BRICK_LO)
    d.rectangle([73, 9, 74, 38], fill=BRICK_LO)
    d.rectangle([63, 6, 76, 8], fill=STONE_LO); d.line([(63, 6), (76, 6)], fill=STONE)
    # the wall: plaster up into the gable
    d.polygon([(11, 126), (11, 50), (47, 12), (48, 12), (84, 50), (84, 126)], fill=PLASTER)
    d.rectangle([79, 58, 81, 119], fill=PLASTER_LO)                       # the shaded end
    gable(d, 5, 55, 45, 7, RED_HI, RED_LO, RED_DK)
    # the timbers of the gable: king post, collar, two struts, the tie beam
    d.rectangle([47, 13, 48, 53], fill=TIMBER)
    d.rectangle([27, 37, 68, 38], fill=TIMBER); d.line([(27, 39), (68, 39)], fill=PLASTER_LO)
    for a, b in (((22, 53), (36, 40)), ((73, 53), (59, 40))):
        d.line([a, b], fill=TIMBER, width=2)
    d.ellipse([44, 22, 51, 29], fill=TIMBER); d.ellipse([45, 23, 50, 28], fill=GLASS)      # the vent in the peak
    d.point((46, 24), fill=STONE_LO)
    # the attic window between the struts
    d.rectangle([40, 41, 55, 53], fill=TIMBER)
    pane(d, 42, 43, 53, 52)
    d.line([(47, 43), (47, 52)], fill=TIMBER); d.line([(48, 43), (48, 52)], fill=TIMBER)
    d.rectangle([9, 54, 86, 57], fill=TIMBER); d.line([(9, 54), (86, 54)], fill=TIMBER_HI)
    d.line([(11, 58), (84, 58)], fill=PLASTER_LO)
    # the ground floor's frame: corner posts, the posts of the door, a rail over the heads
    for x in (11, 35, 58, 82):
        d.rectangle([x, 58, x + 2, 123], fill=TIMBER); d.line([(x, 58), (x, 123)], fill=TIMBER_HI)
    d.rectangle([11, 74, 84, 76], fill=TIMBER); d.line([(11, 74), (84, 74)], fill=TIMBER_HI)
    # the board: a loaf, and the name
    d.rectangle([17, 60, 78, 71], fill=WOOD_LO)
    d.rectangle([18, 61, 77, 70], fill=CREAM); d.line([(18, 70), (77, 70)], fill=CREAM_LO)
    loaf(d, 22, 62, 34, 69)
    lettering(d, 40, 72, 64, TIMBER_LO, CREAM_DK)
    # the window: loaves on the upper shelf, an apple pie and a roll below
    d.rectangle([15, 79, 33, 108], fill=TIMBER_LO)
    pane(d, 17, 81, 31, 106)
    for y in (93, 105):
        d.line([(17, y), (31, y)], fill=WOOD_LO)
    loaf(d, 18, 86, 24, 92); loaf(d, 25, 87, 30, 92, CRUST_PALE)
    d.ellipse([18, 99, 27, 104], fill=CRUST_PALE); d.arc([18, 99, 27, 104], 0, 180, fill=CRUST_LO)      # the pie
    for x, y in ((20, 101), (22, 100), (24, 101), (22, 102), (25, 100)):
        d.point((x, y), fill=RED_LO)
    d.line([(20, 99), (25, 99)], fill=CRUST_HI)
    d.ellipse([28, 101, 31, 104], fill=CRUST)
    # the flower box under it: autumn chrysanthemums
    d.rectangle([14, 111, 34, 115], fill=WOOD_LO); d.line([(14, 111), (34, 111)], fill=WOOD)
    for n, x in enumerate(range(15, 34, 2)):
        d.point((x, 110 - n % 2), fill=LEAVES[n % 3]); d.point((x + 1, 110), fill=MOSS)
    # the plinth
    d.rectangle([11, 120, 84, 126], fill=STONE_LO); d.line([(11, 120), (84, 120)], fill=STONE)
    for x in range(16, 84, 9):
        d.line([(x, 122), (x, 126)], fill=STONE_DK)
    # the door (cell 1, 3): boards under a glazed half
    d.rectangle([38, 77, 57, 126], fill=TIMBER_LO)
    d.rectangle([40, 79, 55, 126], fill=WOOD); d.line([(40, 79), (40, 126)], fill=WOOD_HI)
    for x in (45, 50):
        d.line([(x, 101), (x, 126)], fill=WOOD_LO)
    d.rectangle([42, 82, 53, 98], fill=TIMBER_LO)
    pane(d, 43, 83, 52, 97)
    d.line([(43, 90), (52, 90)], fill=TIMBER_LO); d.line([(47, 83), (47, 97)], fill=TIMBER_LO)
    d.rectangle([53, 103, 54, 107], fill=GOLD)
    step(d, 36, 59)
    # the east bay: a small window, and the chalkboard on the step
    d.rectangle([63, 79, 79, 96], fill=TIMBER_LO)
    pane(d, 65, 81, 77, 94)
    d.line([(71, 81), (71, 94)], fill=TIMBER_LO); d.line([(65, 87), (77, 87)], fill=TIMBER_LO)
    d.polygon([(63, 126), (66, 103), (78, 103), (81, 126)], fill=WOOD_LO)
    d.rectangle([67, 105, 77, 120], fill=CHALK)
    loaf(d, 68, 107, 76, 112, CRUST_PALE)
    for n, y in enumerate((115, 118)):
        d.line([(69, y), (75 - n * 2, y)], fill=PAPER_LO)
    fallen(d, [(20, 43), (9, 51), (70, 33), (88, 52), (30, 28)])
    outline(im, INK)
    return im


def jar(d, x, y, jam, lid):
    """A jar of jam standing on y (its foot on y - 1), 3 wide: the jam, a lid, a glint."""
    d.rectangle([x, y - 4, x + 2, y - 1], fill=jam)
    d.line([(x, y - 5), (x + 2, y - 5)], fill=lid)
    d.point((x, y - 3), fill=WHITE)


def jam_shelves(d, x0, y0, x1, y1, first=0):
    """A window of jam behind dark glass: three shelves of jars, a lid on each."""
    d.rectangle([x0, y0, x1, y1], fill=MOSS_LO)
    pane(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2)
    for row, y in enumerate(range(y0 + 10, y1 - 1, 9)):
        d.line([(x0 + 2, y), (x1 - 2, y)], fill=WOOD_LO)
        for n, x in enumerate(range(x0 + 3, x1 - 4, 5)):
            jar(d, x, y, JAMS[(first + row + n) % 3], WHITE if (row + n) % 2 else GOLD)


def shop_jam():
    """The jam and souvenir shop: white clapboard, a wide green roof, a dormer."""
    im, d = canvas(3, 4)                 # 96 x 128; the door is cell (1, 3)
    # the wall
    d.rectangle([7, 52, 88, 126], fill=PAPER)
    for y in range(60, 122, 3):
        d.line([(7, y), (88, y)], fill=PAPER_LO)
    d.rectangle([7, 52, 8, 126], fill=WHITE); d.rectangle([87, 52, 88, 126], fill=PAPER_LO)
    # the roof: hipped, the eaves to the street
    for y in range(22, 54):                                               # the pack's tile, in green
        x0 = 2 + (53 - y) * 14 // 31
        for x in range(x0, 96 - x0):
            d.point((x, y), fill=roof_tile(x, y - 22, MOSS_ROOF))
        d.point((x0, y), fill=MOSS_HI)
    d.line([(16, 22), (79, 22)], fill=MOSS_HI); d.line([(16, 23), (79, 23)], fill=MOSS_HI)
    d.rectangle([1, 54, 94, 56], fill=WHITE); d.line([(1, 56), (94, 56)], fill=PAPER_LO)
    d.line([(7, 57), (88, 57)], fill=CREAM_DK)                            # the eaves' shadow
    # the dormer: a small gable of its own, a lit window in its face
    for y in range(9, 28):
        half = (y - 9) + 1
        d.line([(47 - half, y), (48 + half, y)], fill=MOSS)
        d.point((47 - half, y), fill=MOSS_HI); d.point((48 + half, y), fill=MOSS_LO)
    for y in range(15, 28):
        half = (y - 15)
        d.line([(47 - half, y), (48 + half, y)], fill=PAPER)
    d.rectangle([36, 28, 59, 45], fill=PAPER)
    for y in range(30, 45, 3):
        d.line([(36, y), (59, y)], fill=PAPER_LO)
    d.line([(58, 28), (58, 45)], fill=PAPER_LO); d.line([(59, 28), (59, 45)], fill=PAPER_LO)
    d.rectangle([41, 24, 54, 41], fill=MOSS_LO)
    pane(d, 43, 26, 52, 39)
    d.line([(47, 26), (47, 39)], fill=MOSS_LO); d.line([(48, 26), (48, 39)], fill=MOSS_LO)
    d.line([(43, 32), (52, 32)], fill=MOSS_LO)
    d.line([(34, 46), (61, 46)], fill=MOSS_LO)
    # the board: a jar between two words
    d.rectangle([14, 59, 81, 72], fill=MOSS_LO)
    d.rectangle([16, 61, 79, 70], fill=CREAM); d.line([(16, 70), (79, 70)], fill=CREAM_LO)
    d.rectangle([44, 64, 51, 69], fill=JAMS[0]); d.rectangle([45, 62, 50, 63], fill=GOLD)
    d.rectangle([45, 66, 50, 67], fill=WHITE); d.point((44, 64), fill=RED_HI)
    lettering(d, 20, 39, 64, MOSS_LO, MOSS)
    lettering(d, 56, 75, 64, MOSS_LO, MOSS)
    # two windows of jars
    jam_shelves(d, 9, 77, 34, 108)
    jam_shelves(d, 61, 77, 86, 108, first=1)
    # a bench under the west window, a crate of apples under the east
    d.rectangle([11, 114, 32, 116], fill=WOOD); d.line([(11, 117), (32, 117)], fill=WOOD_LO)
    for x in (12, 30):
        d.rectangle([x, 118, x + 1, 126], fill=WOOD_LO)
    d.rectangle([13, 109, 18, 113], fill=JAMS[2]); d.line([(13, 108), (18, 108)], fill=GOLD)      # a big jar on it
    d.rectangle([14, 110, 17, 111], fill=WHITE)
    d.rectangle([64, 114, 84, 126], fill=WOOD)
    for y in (117, 121, 125):
        d.line([(64, y), (84, y)], fill=WOOD_LO)
    d.line([(64, 114), (64, 126)], fill=WOOD_LO); d.line([(84, 114), (84, 126)], fill=WOOD_LO)
    for n, x in enumerate(range(65, 82, 4)):
        d.ellipse([x, 110 + n % 2, x + 3, 113 + n % 2], fill=RED if n % 3 else RED_LO)
        d.point((x + 1, 111 + n % 2), fill=RED_HI)
    # the door (cell 1, 3): green, glazed above, a panel below
    d.rectangle([37, 76, 58, 126], fill=WHITE); d.line([(58, 76), (58, 126)], fill=PAPER_LO)
    d.rectangle([39, 78, 56, 126], fill=MOSS); d.line([(39, 78), (39, 126)], fill=MOSS_HI)
    d.rectangle([42, 81, 53, 100], fill=MOSS_LO)
    pane(d, 43, 82, 52, 99)
    d.line([(47, 82), (47, 99)], fill=MOSS_LO); d.line([(48, 82), (48, 99)], fill=MOSS_LO)
    d.line([(43, 90), (52, 90)], fill=MOSS_LO)
    d.rectangle([42, 105, 53, 120], outline=MOSS_LO)
    d.rectangle([54, 101, 55, 105], fill=GOLD)
    step(d, 35, 60)
    fallen(d, [(24, 30), (70, 36), (12, 47), (83, 49), (60, 25)])
    outline(im, INK)
    return im


def bottle(d, x, y, glass, tall):
    """A bottle standing on y (its foot on y - 1), 3 wide and `tall`: the body, the neck, a cream label, a glint."""
    d.rectangle([x, y - tall + 4, x + 2, y - 1], fill=glass)
    d.line([(x + 1, y - tall), (x + 1, y - tall + 3)], fill=glass)
    d.line([(x, y - 4), (x + 2, y - 4)], fill=CREAM)
    d.point((x, y - tall + 5), fill=WHITE)


def shop_lounge():
    """The cocktail lounge: dark boards over a stone dado, a low slate gable."""
    im, d = canvas(3, 4)                 # 96 x 128; the door is cell (1, 3)
    # the stone chimney, up through the west slope
    stone_course(d, 14, 8, 25, 44, rows=5, bond=6)
    d.rectangle([12, 5, 27, 7], fill=STONE); d.line([(12, 7), (27, 7)], fill=STONE_DK)
    # the wall: upright boards
    d.polygon([(8, 126), (8, 38), (47, 23), (48, 23), (87, 38), (87, 126)], fill=DUSK)
    for x in range(12, 85, 4):
        d.line([(x, 24 + round(abs(x - 47.5) * 15 / 39.5)), (x, 104)], fill=DUSK_LO)
    d.line([(8, 38), (8, 104)], fill=DUSK_HI); d.rectangle([85, 38, 87, 104], fill=DUSK_LO)
    gable(d, 16, 34, 46, 7, SLATE_HI, SLATE, SLATE_LO, step=6)
    # the round window in the peak, the name board under it
    d.ellipse([42, 27, 53, 38], fill=TIMBER_HI); d.ellipse([44, 29, 51, 36], fill=GLASS)
    d.line([(47, 29), (47, 36)], fill=TIMBER_HI); d.line([(48, 29), (48, 36)], fill=TIMBER_HI)
    d.line([(44, 32), (51, 32)], fill=TIMBER_HI); d.point((45, 30), fill=GLARE)
    d.rectangle([22, 44, 73, 55], fill=GOLD)
    d.rectangle([23, 45, 72, 54], fill=CHALK)
    lettering(d, 28, 67, 48, GOLD, GOLD_LO)
    # the stone dado
    stone_course(d, 6, 104, 89, 126)
    # the window: bottles against the light
    d.rectangle([11, 68, 31, 94], fill=TIMBER_HI); d.line([(10, 95), (32, 95)], fill=TIMBER_HI)
    d.line([(10, 96), (32, 96)], fill=DUSK_LO)
    pane(d, 13, 70, 29, 92)
    d.rectangle([13, 89, 29, 92], fill=TIMBER_LO); d.line([(13, 88), (29, 88)], fill=TIMBER_HI)   # the shelf they stand on
    for n, x in enumerate((14, 19, 24)):
        bottle(d, x, 88, *((GREEN_LO, 12), (RED_LO, 9), (INDIGO_HI, 11))[n])
    # the door (cell 1, 3): oxblood, a small lit pane, brass on it
    d.rectangle([37, 66, 58, 126], fill=TIMBER_HI); d.line([(37, 66), (58, 66)], fill=WOOD)
    d.rectangle([39, 68, 56, 126], fill=OXBLOOD); d.line([(39, 68), (39, 126)], fill=OXBLOOD_HI)
    d.rectangle([43, 72, 52, 82], fill=OXBLOOD_LO)
    pane(d, 44, 73, 51, 81, step=6)
    d.line([(47, 73), (47, 81)], fill=OXBLOOD_LO); d.line([(48, 73), (48, 81)], fill=OXBLOOD_LO)
    d.rectangle([42, 87, 53, 103], outline=OXBLOOD_LO); d.rectangle([42, 107, 53, 119], outline=OXBLOOD_LO)
    d.rectangle([40, 122, 55, 123], fill=GOLD)
    d.rectangle([53, 94, 54, 99], fill=GOLD)
    step(d, 35, 60)
    # the brass lantern by the door
    d.line([(60, 72), (64, 72)], fill=GOLD); d.line([(64, 72), (64, 74)], fill=GOLD)
    d.rectangle([62, 75, 66, 76], fill=GOLD)
    d.rectangle([62, 77, 66, 83], fill=GOLD); d.rectangle([64, 78, 64, 82], fill=GOLD_HI)
    d.line([(62, 77), (62, 83)], fill=GOLD_LO); d.line([(66, 77), (66, 83)], fill=GOLD_LO)
    d.rectangle([62, 84, 66, 84], fill=GOLD); d.point((64, 85), fill=GOLD)
    # the hanging board: a cocktail glass
    d.line([(69, 61), (86, 61)], fill=TIMBER_LO)
    for x in (72, 83):
        d.line([(x, 62), (x, 64)], fill=GOLD)
    d.rectangle([69, 65, 86, 86], fill=GOLD)
    d.rectangle([70, 66, 85, 85], fill=NAVY)
    d.polygon([(72, 69), (83, 69), (78, 75), (77, 75)], fill=ICE)
    d.line([(72, 69), (83, 69)], fill=WHITE)
    d.line([(77, 76), (77, 81)], fill=WHITE); d.line([(78, 76), (78, 81)], fill=ICE)
    d.line([(74, 82), (81, 82)], fill=WHITE)
    d.rectangle([75, 70, 76, 71], fill=RED); d.line([(77, 68), (80, 67)], fill=GOLD)
    # a whisky barrel on the step, firewood stacked against the dado
    d.rectangle([70, 105, 84, 126], fill=WOOD); d.rectangle([69, 109, 85, 122], fill=WOOD)
    for x in range(72, 84, 3):
        d.line([(x, 105), (x, 126)], fill=WOOD_LO)
    for y in (108, 123):
        d.line([(70, y), (84, y)], fill=STONE_DK)
    d.line([(69, 115), (85, 115)], fill=STONE_DK)
    d.ellipse([70, 102, 84, 107], fill=WOOD_HI); d.ellipse([72, 103, 82, 106], fill=WOOD)
    for row, y in enumerate((121, 116, 111)):
        for x in range(11 + row * 2, 31 - row * 2, 5):
            d.ellipse([x, y, x + 4, y + 4], fill=WOOD_LO); d.ellipse([x + 1, y + 1, x + 3, y + 3], fill=WOOD_HI)
            d.point((x + 2, y + 2), fill=WOOD_LO)
    fallen(d, [(30, 24), (66, 27), (80, 33), (20, 30)])
    outline(im, INK)
    return im



# ---- inside the Ginza's three (issue #562; tools/generate_houses.py BOULANGERIE, JAMSHOP, LOUNGE) -----------
# Each room is its front from inside, in the front's colours. A wall piece fills its cells and carries its room's
# plain wall's beam and skirting on the same rows, so the pieces join; anything stood on the floor is outlined.
TILE, TILE_HI, JOINT, TILE_LIT = rgb('aa4d31'), rgb('ce6a42'), rgb('904a37'), rgb('d16b56')   # terracotta quarry tiles


def bakery_floor():
    """1x1: terracotta quarry tiles, four to a cell, the two faces alternating, a worn fleck here and there."""
    im, d = canvas(1, 1)
    for ty in (0, 16):
        for tx in (0, 16):
            d.rectangle([tx, ty, tx + 14, ty + 14], fill=(TILE, TILE_HI)[(tx + ty) // 16 % 2])
            d.line([(tx, ty), (tx + 13, ty)], fill=TILE_LIT if (tx + ty) // 16 % 2 else TILE_HI)   # lit along the top
            d.line([(tx + 15, ty), (tx + 15, ty + 15)], fill=JOINT)
            d.line([(tx, ty + 15), (tx + 15, ty + 15)], fill=JOINT)
    for x, y in ((5, 9), (22, 4), (27, 22), (9, 26), (12, 3)):
        d.point((x, y), fill=rgb('f6a583'))                               # worn
    d.point((20, 27), fill=JOINT); d.point((4, 20), fill=JOINT)
    return im


def bakery_wall_on(d, w):
    """The bakery's back wall from inside, `w` cells wide: the beam, cream plaster between posts, the
    rail, a boarded dado, the skirting. Rows 0-3 and 60-63 are every bakery wall piece's."""
    W = w * C
    d.rectangle([0, 0, W - 1, 3], fill=TIMBER); d.line([(0, 0), (W - 1, 0)], fill=TIMBER_HI); d.line([(0, 3), (W - 1, 3)], fill=TIMBER_LO)
    d.rectangle([0, 4, W - 1, 37], fill=PLASTER)
    d.line([(0, 4), (W - 1, 4)], fill=PLASTER_LO)                         # in the beam's shadow
    for x0 in range(0, W, C):
        d.rectangle([x0 + 20, 27, x0 + 31, 37], fill=PLASTER_LO)         # the plaster in two tones
        d.rectangle([x0, 4, x0 + 2, 37], fill=TIMBER); d.line([(x0, 4), (x0, 37)], fill=TIMBER_HI)
        for x, y in ((x0 + 12, 30), (x0 + 26, 12), (x0 + 8, 34)):
            d.point((x, y), fill=CREAM_LO)
    d.rectangle([0, 38, W - 1, 40], fill=TIMBER); d.line([(0, 38), (W - 1, 38)], fill=TIMBER_HI)
    d.rectangle([0, 41, W - 1, 59], fill=WOOD_LO); d.line([(0, 41), (W - 1, 41)], fill=WOOD)
    for x in range(7, W, 8):
        d.line([(x, 42), (x, 59)], fill=WOOD_DK)
    d.rectangle([0, 60, W - 1, 63], fill=TIMBER_LO); d.line([(0, 60), (W - 1, 60)], fill=TIMBER)


def bakery_wall():
    """1x2 fill: the plain wall."""
    im, d = canvas(1, 2)
    bakery_wall_on(d, 1)
    return im


def bakery_wall_shelves():
    """3x2 fill: the wall carrying three timber shelves of bread behind the baker: boules and batards, a basket
    of baguettes, the apple pie of the front's window, rolls and paper bags; two sacks of flour on the dado."""
    im, d = canvas(3, 2)
    bakery_wall_on(d, 3)
    d.rectangle([3, 6, 92, 37], fill=TIMBER_LO)                           # the shelves' back
    for x in (3, 47, 91):                                                 # the uprights
        d.rectangle([x, 6, x + 1, 37], fill=TIMBER); d.line([(x, 6), (x, 37)], fill=TIMBER_HI)
    d.line([(3, 5), (92, 5)], fill=TIMBER_HI)
    for y in (15, 26):                                                    # the boards (the rail is the third)
        d.line([(3, y), (92, y)], fill=TIMBER_HI); d.line([(3, y + 1), (92, y + 1)], fill=TIMBER)
    # the top shelf: boules and batards
    for n, x in enumerate(range(6, 44, 9)):
        loaf(d, x, 9, x + 7, 14, (CRUST, CRUST_PALE)[n % 2])
    for x in (50, 64, 78):
        loaf(d, x, 10, x + 11, 14)
    # the middle shelf: a basket of baguettes, round loaves, the pie
    for n, x in enumerate(range(8, 21, 3)):
        d.line([(x, 17 + n % 2), (x, 22)], fill=CRUST); d.line([(x + 1, 18 + n % 2), (x + 1, 22)], fill=CRUST_LO)
        d.point((x, 17 + n % 2), fill=CRUST_HI)
    d.rectangle([6, 21, 22, 25], fill=WOOD)
    for x in range(7, 22, 2):
        d.point((x, 22), fill=WOOD_LO); d.point((x + 1, 24), fill=WOOD_LO)
    d.line([(6, 21), (22, 21)], fill=WOOD_HI)
    for n, x in enumerate((26, 34)):
        loaf(d, x, 20, x + 7, 25, (CRUST_PALE, CRUST)[n])
    d.rectangle([52, 21, 70, 23], fill=CRUST_PALE); d.line([(53, 20), (69, 20)], fill=CRUST_HI)        # the apple pie
    for x in range(54, 69, 3):
        d.point((x, 21 + x % 2), fill=RED_LO)
    d.rectangle([51, 24, 71, 25], fill=GOLD_LO)
    for x in (76, 82):                                                    # paper bags, folded over
        d.rectangle([x, 18, x + 4, 25], fill=CREAM); d.line([(x, 18), (x + 4, 18)], fill=CREAM_LO)
        d.line([(x + 4, 19), (x + 4, 25)], fill=CREAM_DK)
    # the bottom shelf: rolls in rows, two long loaves
    for n, x in enumerate(range(6, 40, 5)):
        d.rectangle([x, 33, x + 3, 36], fill=(CRUST, CRUST_PALE)[n % 2]); d.line([(x, 33), (x + 3, 33)], fill=CRUST_HI)
        d.point((x + 3, 36), fill=CRUST_LO)
    for x in (50, 68):
        loaf(d, x, 31, x + 15, 36, CRUST_PALE if x == 50 else CRUST)
    # two sacks of flour on the dado
    for x in (8, 22):
        d.rectangle([x, 45, x + 10, 59], fill=CREAM); d.line([(x, 45), (x + 10, 45)], fill=PAPER)
        d.line([(x + 10, 46), (x + 10, 59)], fill=CREAM_LO); d.line([(x + 2, 44), (x + 8, 44)], fill=CREAM_LO)
        lettering(d, x + 2, x + 8, 50, CREAM_DK, CREAM_LO)
    return im


def bakery_wall_oven():
    """2x2 fill: the brick oven, a chimney breast in courses up the whole wall (the front's chimney), a stone
    lintel over the mouth, the iron door open on embers, a peel leaning beside it."""
    im, d = canvas(2, 2)
    bakery_wall_on(d, 2)
    d.rectangle([6, 0, 57, 63], fill=BRICK)
    for n, y in enumerate(range(3, 64, 4)):                               # the courses
        d.line([(6, y), (57, y)], fill=BRICK_LO)
        for x in range(8 + (n % 2) * 4, 57, 8):
            d.line([(x, y - 3), (x, y - 1)], fill=BRICK_LO)
    d.line([(6, 0), (6, 63)], fill=RED); d.line([(57, 0), (57, 63)], fill=BRICK_LO)
    # the mouth under a stone lintel, stepped into an arch
    d.rectangle([13, 25, 50, 29], fill=STONE_LO); d.line([(13, 25), (50, 25)], fill=STONE)
    for x in range(19, 46, 6):
        d.line([(x, 26), (x, 29)], fill=STONE_DK)
    d.rectangle([17, 32, 46, 50], fill=BOOTH_LO)
    d.line([(21, 30), (42, 30)], fill=BOOTH_LO); d.line([(19, 31), (44, 31)], fill=BOOTH_LO)
    d.rectangle([20, 34, 43, 36], fill=BOOTH)                             # the oven's vault, sooted
    for x in range(19, 45):                                               # the embers on its floor
        d.point((x, 49 - (x * 3) % 2), fill=(EMBER, RED_HI, BRICK)[(x * 5) % 3])
        if x % 4 == 1:
            d.point((x, 47), fill=EMBER)
    d.point((26, 46), fill=RED_HI); d.point((35, 46), fill=GOLD)
    # the sill and the door: iron, swung open to the west
    d.rectangle([13, 51, 50, 54], fill=STONE_LO); d.line([(13, 51), (50, 51)], fill=STONE); d.line([(13, 54), (50, 54)], fill=STONE_DK)
    d.rectangle([9, 31, 15, 50], fill=STONE_DK); d.line([(9, 31), (9, 50)], fill=STONE_LO)
    d.rectangle([11, 39, 12, 41], fill=GOLD_LO)
    # the peel, leaning on the east of the breast
    d.line([(53, 30), (53, 62)], fill=WOOD); d.line([(54, 30), (54, 62)], fill=WOOD_LO)
    d.rectangle([50, 14, 56, 29], fill=WOOD_HI); d.line([(56, 14), (56, 29)], fill=WOOD); d.line([(50, 14), (56, 14)], fill=WOOD)
    return im


def bakery_counter():
    """3x1 stands: the pastry case, the till: a timber frame, a pale top, a glazed front with croissants and
    tarts on two shelves, a small brass till on its east end."""
    im, d = canvas(3, 1)
    d.rectangle([1, 8, 94, 30], fill=TIMBER); d.line([(1, 8), (1, 30)], fill=TIMBER_HI)
    d.rectangle([2, 8, 93, 9], fill=PAPER_LO); d.line([(2, 8), (93, 8)], fill=PAPER)     # the top
    pane(d, 4, 11, 91, 22)
    d.line([(4, 16), (91, 16)], fill=WOOD_LO)                             # the shelf inside
    for n, x in enumerate(range(7, 88, 9)):                               # croissants above, tarts below
        d.rectangle([x + 1, 13, x + 5, 15], fill=CRUST); d.line([(x + 2, 13), (x + 4, 13)], fill=CRUST_HI)
        d.point((x, 15), fill=CRUST_LO); d.point((x + 6, 15), fill=CRUST_LO); d.point((x + 3, 15), fill=CRUST_LO)
        d.rectangle([x, 19, x + 6, 21], fill=CRUST_PALE)
        d.line([(x + 1, 19), (x + 5, 19)], fill=(RED, JAMS[1], EMBER)[n % 3])
        d.point((x + 3, 20), fill=(RED_LO, RED, GOLD)[n % 3])
    d.line([(4, 22), (91, 22)], fill=WOOD_LO)
    d.rectangle([2, 23, 93, 30], fill=TIMBER_LO)                          # the base, in boards
    for x in range(10, 93, 12):
        d.line([(x, 24), (x, 30)], fill=TIMBER)
    d.line([(2, 23), (93, 23)], fill=TIMBER_HI)
    d.rectangle([77, 1, 90, 7], fill=GOLD); d.line([(77, 1), (90, 1)], fill=GOLD_HI)      # the till
    d.line([(90, 2), (90, 7)], fill=GOLD_LO); d.rectangle([79, 2, 86, 3], fill=NAVY)
    for x in range(79, 89, 2):
        d.point((x, 5), fill=CREAM)
    d.rectangle([60, 4, 70, 7], fill=PAPER); d.line([(60, 7), (70, 7)], fill=PAPER_LO)    # a stack of paper for the bread
    outline(im, INK)
    return im


def bakery_breads():
    """2x1 stands: a trestle table, a basket of baguettes standing, a basket of round loaves, a chalk price card."""
    im, d = canvas(2, 1)
    for x in (6, 56):                                                     # the trestles
        d.line([(x, 18), (x + 3, 29)], fill=WOOD_LO); d.line([(x + 3, 18), (x, 29)], fill=WOOD_LO)
    d.line([(8, 25), (57, 25)], fill=WOOD_LO)
    d.rectangle([2, 15, 61, 17], fill=WOOD); d.line([(2, 15), (61, 15)], fill=WOOD_HI); d.line([(2, 17), (61, 17)], fill=WOOD_LO)
    for n, x in enumerate(range(7, 20, 2)):                               # baguettes, stood in a basket
        top = 2 + (n * 3) % 4
        d.line([(x, top), (x, 10)], fill=CRUST if n % 2 else CRUST_PALE)
        d.point((x, top), fill=CRUST_HI)
        if n % 2:
            d.point((x, top + 3), fill=CRUST_LO)
    d.rectangle([5, 9, 21, 14], fill=WOOD_LO)
    for x in range(6, 21, 2):
        d.point((x, 10 + x % 4 // 2), fill=WOOD); d.point((x, 13), fill=WOOD)
    d.line([(5, 9), (21, 9)], fill=WOOD)
    d.rectangle([25, 10, 46, 14], fill=WOOD_LO); d.line([(25, 10), (46, 10)], fill=WOOD)  # round loaves
    for n, x in enumerate((25, 32, 39)):
        loaf(d, x, 5, x + 7, 11, (CRUST, CRUST_PALE, CRUST)[n])
    d.rectangle([50, 5, 59, 13], fill=CHALK); d.line([(50, 5), (59, 5)], fill=WOOD_LO)    # the price card
    d.line([(52, 8), (57, 8)], fill=PAPER_LO); d.line([(52, 10), (55, 10)], fill=PAPER_LO)
    d.line([(51, 14), (58, 14)], fill=WOOD_LO)
    outline(im, INK)
    return im


def bakery_trays():
    """1x1 stands: a stand with a stack of baking trays and a jar of tongs."""
    im, d = canvas(1, 1)
    for x in (4, 20):                                                     # the stand
        d.line([(x, 8), (x, 29)], fill=STONE_DK); d.line([(x + 1, 8), (x + 1, 29)], fill=STONE_LO)
    for y in range(9, 25, 2):                                             # the trays
        d.line([(5, y), (20, y)], fill=STONE); d.line([(5, y + 1), (20, y + 1)], fill=STONE_LO)
        d.point((20, y), fill=STONE_DK)
    d.line([(4, 26), (21, 26)], fill=STONE_DK)
    d.line([(24, 6), (25, 18)], fill=STONE); d.line([(28, 6), (27, 18)], fill=STONE_LO)   # the tongs
    d.point((24, 5), fill=STONE_LO); d.point((28, 5), fill=STONE_DK)
    d.rectangle([23, 17, 29, 28], fill=PAPER_DK); d.line([(23, 17), (23, 28)], fill=ICE)  # their jar
    d.line([(23, 17), (29, 17)], fill=WHITE); d.line([(29, 18), (29, 28)], fill=STONE_LO)
    outline(im, INK)
    return im


def jam_wall(which):
    """1x2 fill: the back wall is the shelves of jars: a green cornice, a white upright on the left seam, four
    shelves on white boards, a green skirting. `a` small jars, stacked; `b` tall jars, bottles of juice, cream
    tins and a price tag."""
    def build():
        im, d = canvas(1, 2)
        d.rectangle([0, 0, 31, 3], fill=MOSS); d.line([(0, 0), (31, 0)], fill=MOSS_HI); d.line([(0, 3), (31, 3)], fill=MOSS_LO)
        d.rectangle([0, 4, 31, 59], fill=CREAM_LO)                        # the shelves' back
        d.line([(0, 4), (31, 4)], fill=CREAM_DK)
        for y in (16, 29, 42, 55):
            d.line([(0, y), (31, y)], fill=PAPER); d.line([(0, y + 1), (31, y + 1)], fill=PAPER_DK)
        for row, y in enumerate((16, 29, 42, 55)):
            if which == 'a':
                for n, x in enumerate(range(4, 27, 5)):
                    jar(d, x, y, JAMS[(row + n) % 3], WHITE if (row + n) % 2 else GOLD)
                    if (n + row) % 3 != 2 and x < 25:                     # stacked two high
                        jar(d, x + 2, y - 5, JAMS[(row + n + 1) % 3], GOLD if (row + n) % 2 else WHITE)
            elif row in (0, 2):                                           # tall jars
                for n, x in enumerate(range(4, 27, 5)):
                    d.rectangle([x, y - 7, x + 2, y - 1], fill=(JAMS[(n + row) % 3], GOLD)[n % 4 == 3])
                    d.line([(x, y - 8), (x + 2, y - 8)], fill=(GOLD, WHITE)[n % 2]); d.point((x, y - 6), fill=WHITE)
                    d.line([(x, y - 4), (x + 2, y - 4)], fill=CREAM)
            elif row == 1:                                                # bottles of apple juice
                for n, x in enumerate(range(4, 27, 4)):
                    bottle(d, x, y, (GOLD_LO, GOLD, RED_LO)[n % 3], 9)
            else:                                                         # cream tins, a jar on top of two
                for n, x in enumerate(range(4, 25, 6)):
                    d.rectangle([x, y - 5, x + 4, y - 1], fill=CREAM); d.line([(x, y - 5), (x + 4, y - 5)], fill=PAPER)
                    d.line([(x, y - 3), (x + 4, y - 3)], fill=MOSS); d.point((x + 4, y - 2), fill=CREAM_DK)
                jar(d, 10, y - 5, JAMS[0], GOLD)
        if which == 'b':                                                  # a price tag on a string
            d.point((22, 30), fill=CREAM_DK); d.rectangle([20, 31, 25, 34], fill=WHITE); d.line([(21, 33), (24, 33)], fill=RED_LO)
        d.rectangle([0, 4, 1, 59], fill=PAPER); d.line([(0, 4), (0, 59)], fill=WHITE); d.line([(2, 5), (2, 59)], fill=CREAM_DK)
        d.rectangle([0, 60, 31, 63], fill=MOSS_LO); d.line([(0, 60), (31, 60)], fill=MOSS)
        return im
    return build


def jam_counter():
    """2x1 stands: white clapboard under a timber top with green trim; a roll of wrapping paper, a jar tied with
    a ribbon, and the till on the east half."""
    im, d = canvas(2, 1)
    d.rectangle([1, 12, 62, 30], fill=PAPER)
    for y in range(15, 30, 3):
        d.line([(1, y), (62, y)], fill=PAPER_LO)
    d.line([(1, 12), (1, 30)], fill=WHITE); d.line([(62, 12), (62, 30)], fill=PAPER_DK)
    d.rectangle([1, 8, 62, 10], fill=TIMBER); d.line([(1, 8), (62, 8)], fill=TIMBER_HI)
    d.line([(1, 11), (62, 11)], fill=MOSS)
    d.rectangle([4, 4, 19, 7], fill=CREAM); d.line([(4, 4), (19, 4)], fill=PAPER)        # the wrapping paper
    for x in range(6, 19, 4):
        d.line([(x, 5), (x, 7)], fill=RED)
    d.rectangle([19, 4, 20, 7], fill=CREAM_LO)
    d.rectangle([25, 2, 29, 7], fill=JAMS[1]); d.line([(25, 1), (29, 1)], fill=GOLD)     # a jar with a ribbon
    d.line([(25, 4), (29, 4)], fill=RED); d.point((30, 3), fill=RED); d.point((30, 5), fill=RED); d.point((25, 3), fill=WHITE)
    d.rectangle([42, 1, 57, 7], fill=STONE); d.line([(42, 1), (57, 1)], fill=PAPER_LO)    # the till
    d.line([(57, 2), (57, 7)], fill=STONE_LO); d.rectangle([44, 2, 50, 3], fill=NAVY)
    for x in range(44, 56, 2):
        d.point((x, 5), fill=PAPER)
    outline(im, INK)
    return im


def jam_table():
    """2x1 stands: the tasting table, a red-and-white checked cloth, open jars with spoons in them, a plate of
    crackers."""
    im, d = canvas(2, 1)
    for x in (6, 56):
        d.rectangle([x, 23, x + 1, 29], fill=WOOD_LO)
    for y in range(8, 23):
        for x in range(2, 62):
            check = (x // 2 + y // 2) % 2
            c = (WHITE, RED)[check] if y < 18 else (PAPER_LO, RED_LO)[check]   # the drop of the cloth, in shade
            d.point((x, y), fill=c)
    d.line([(2, 22), (61, 22)], fill=RED_DK)
    for n, x in enumerate((7, 16, 25)):                                   # open jars, a spoon in each
        d.rectangle([x, 5, x + 4, 10], fill=JAMS[n]); d.line([(x, 5), (x + 4, 5)], fill=PAPER_LO)
        d.point((x, 7), fill=WHITE)
        d.line([(x + 3, 1), (x + 3, 5)], fill=STONE); d.point((x + 3, 1), fill=STONE_LO)
    d.rectangle([38, 9, 56, 11], fill=PAPER); d.line([(38, 11), (56, 11)], fill=PAPER_DK)  # the plate
    for x in range(40, 54, 4):
        d.rectangle([x, 7, x + 2, 8], fill=CRUST_PALE); d.point((x + 1, 7), fill=CRUST_LO)
    outline(im, INK)
    return im


def jam_apples():
    """1x1 stands: the front's crate of apples."""
    im, d = canvas(1, 1)
    d.rectangle([3, 14, 28, 29], fill=WOOD)
    for y in (18, 23, 28):
        d.line([(3, y), (28, y)], fill=WOOD_LO)
    d.line([(3, 14), (3, 29)], fill=WOOD_HI); d.line([(28, 14), (28, 29)], fill=WOOD_LO)
    for row, y in enumerate((9, 6)):
        for n, x in enumerate(range(4 + row * 2, 25 - row * 2, 4)):
            d.ellipse([x, y + n % 2, x + 3, y + 3 + n % 2], fill=RED if (n + row) % 3 else RED_LO)
            d.point((x + 1, y + 1 + n % 2), fill=RED_HI)
    d.point((15, 5), fill=GREEN_LO); d.point((16, 4), fill=GREEN)        # a leaf
    outline(im, INK)
    return im


def jam_postcards():
    """1x2 stands: a wire spinner of postcards on a round foot: the falls in blue, the larches in gold, the
    woods in green, a chapel; a little sign on top."""
    im, d = canvas(1, 2)
    d.rectangle([8, 58, 23, 60], fill=STONE_DK); d.line([(9, 57), (22, 57)], fill=STONE_LO)
    d.line([(15, 12), (15, 57)], fill=STONE); d.line([(16, 12), (16, 57)], fill=STONE_LO)
    d.rectangle([9, 3, 22, 8], fill=CREAM); d.line([(9, 8), (22, 8)], fill=CREAM_LO)      # the sign
    lettering(d, 11, 20, 4, MOSS_LO, MOSS)
    d.line([(15, 9), (15, 11)], fill=STONE_DK)
    pictures = ((INDIGO_HI, WHITE), (GOLD, GOLD_LO), (GREEN, GREEN_HI), (PAPER_LO, CREAM_DK))
    for tier, y in enumerate((13, 26, 39)):
        d.line([(3, y + 11), (28, y + 11)], fill=STONE_DK)                # the wire it hangs on
        for n, x in enumerate((3, 10, 17, 23)):
            ground, mark = pictures[(n + tier) % 4]
            d.rectangle([x, y, x + 5, y + 9], fill=PAPER)
            d.rectangle([x + 1, y + 1, x + 4, y + 6], fill=ground)
            if ground == INDIGO_HI:                                       # the falls' threads
                d.line([(x + 2, y + 2), (x + 2, y + 6)], fill=mark); d.point((x + 4, y + 3), fill=mark)
            elif ground == GOLD:                                          # a larch
                d.line([(x + 2, y + 2), (x + 2, y + 6)], fill=mark); d.line([(x + 1, y + 5), (x + 3, y + 5)], fill=mark)
            elif ground == GREEN:
                d.line([(x + 1, y + 2), (x + 4, y + 2)], fill=mark)
            else:                                                         # the chapel's roof
                d.line([(x + 1, y + 4), (x + 2, y + 2)], fill=mark); d.line([(x + 3, y + 2), (x + 4, y + 4)], fill=mark)
            d.line([(x + 1, y + 8), (x + 4, y + 8)], fill=PAPER_DK)
    outline(im, INK)
    return im


def lounge_wall_on(d, w):
    """The lounge's back wall from inside, `w` cells wide: a dark beam, upright boards, the stone dado from row 44,
    a skirting. Rows 0-3 and 60-63 are every lounge wall piece's."""
    W = w * C
    d.rectangle([0, 0, W - 1, 3], fill=TIMBER_LO); d.line([(0, 0), (W - 1, 0)], fill=TIMBER)
    d.rectangle([0, 4, W - 1, 43], fill=DUSK)
    for x in range(0, W, 4):
        d.line([(x, 5), (x, 43)], fill=DUSK_HI)                           # each board lit on its west edge...
        d.line([(x + 3, 5), (x + 3, 43)], fill=DUSK_LO)                   # ...its seam on the east
    d.line([(0, 4), (W - 1, 4)], fill=DUSK_LO)
    stone_course(d, 0, 44, W, 59, rows=5, bond=8)
    d.rectangle([0, 60, W - 1, 63], fill=TIMBER_LO); d.line([(0, 60), (W - 1, 60)], fill=TIMBER)


def lounge_wall():
    """1x2 fill: the plain wall."""
    im, d = canvas(1, 2)
    lounge_wall_on(d, 1)
    return im


def lounge_wall_fireplace():
    """3x2 fill: a stone chimney breast the height of the wall, a timber mantel with two brass candlesticks and a
    small picture of the larches over it, the hearth with a fire of split logs, more logs in a niche to the
    west, the fire irons to the east; the lounge wall either side."""
    im, d = canvas(3, 2)
    lounge_wall_on(d, 3)
    stone_course(d, 8, 0, 87, 63, rows=6, bond=8)
    d.line([(8, 0), (8, 63)], fill=STONE); d.line([(87, 0), (87, 63)], fill=STONE_DK)
    # the picture and the mantel
    d.rectangle([37, 5, 58, 17], fill=GOLD_LO); d.rectangle([38, 6, 57, 16], fill=WATER_LO)
    d.rectangle([38, 13, 57, 16], fill=GREEN_LO)
    for x in (42, 48, 53):
        d.line([(x, 9), (x, 14)], fill=GOLD); d.line([(x - 1, 12), (x + 1, 12)], fill=GOLD)
        d.point((x, 8), fill=GOLD_HI)
    d.rectangle([5, 20, 90, 23], fill=TIMBER); d.line([(5, 20), (90, 20)], fill=TIMBER_HI); d.line([(5, 23), (90, 23)], fill=TIMBER_LO)
    d.line([(9, 24), (86, 24)], fill=STONE_DK)
    for x in (20, 75):                                                    # the candlesticks
        d.line([(x - 1, 19), (x + 1, 19)], fill=GOLD_LO); d.line([(x, 14), (x, 18)], fill=GOLD)
        d.rectangle([x - 1, 13, x + 1, 13], fill=GOLD)
        d.line([(x, 9), (x, 12)], fill=CREAM); d.point((x, 8), fill=GOLD_HI)
    # the hearth: a stone lintel over a dark mouth, the fire on two logs
    d.rectangle([27, 29, 68, 31], fill=STONE); d.line([(27, 31), (68, 31)], fill=STONE_DK)
    d.rectangle([30, 32, 65, 56], fill=BOOTH_LO)
    d.rectangle([31, 32, 64, 35], fill=BOOTH)
    for n, x in enumerate(range(34, 62)):                                 # the flames, in tongues
        h = (4, 8, 12, 9, 5, 10, 14, 11, 6, 9, 13, 8, 4)[(x - 34) // 2 % 13] + (x % 2)
        for k in range(h):
            y = 51 - k
            d.point((x, y), fill=EMBER if k < h * 0.35 else RED_HI if k < h * 0.6 else GOLD if k < h - 1 else GOLD_HI)
    d.rectangle([33, 51, 62, 53], fill=WOOD_LO); d.line([(33, 51), (62, 51)], fill=WOOD)   # the logs
    d.rectangle([36, 54, 58, 55], fill=BARK); d.point((33, 52), fill=WOOD_HI); d.point((62, 52), fill=WOOD_HI)
    for x in range(35, 61, 3):
        d.point((x, 52), fill=EMBER)
    d.rectangle([24, 57, 71, 59], fill=STONE); d.line([(24, 57), (71, 57)], fill=PAPER_DK); d.line([(24, 59), (71, 59)], fill=STONE_DK)
    # the log niche to the west, the fire irons to the east
    d.rectangle([12, 34, 24, 56], fill=BOOTH)
    for row, y in enumerate(range(52, 34, -4)):
        for x in range(13 + row % 2, 22, 4):
            d.rectangle([x, y, x + 3, y + 3], fill=WOOD_LO); d.rectangle([x + 1, y + 1, x + 2, y + 2], fill=WOOD_HI)
    d.line([(77, 38), (77, 56)], fill=STONE_DK); d.line([(80, 40), (80, 56)], fill=STONE_DK)
    d.rectangle([75, 56, 82, 57], fill=STONE_DK); d.point((77, 37), fill=GOLD); d.point((80, 39), fill=GOLD)
    d.line([(78, 38), (79, 38)], fill=GOLD_LO)
    return im


def lounge_wall_backbar():
    """3x2 fill: the back-bar, a timber frame round a dark mirror, two shelves of the front's bottles, upturned
    cocktail glasses, cupboards with brass knobs down to the skirting."""
    im, d = canvas(3, 2)
    lounge_wall_on(d, 3)
    d.rectangle([3, 5, 92, 43], fill=TIMBER); d.line([(3, 5), (92, 5)], fill=TIMBER_HI); d.line([(3, 5), (3, 43)], fill=TIMBER_HI)
    pane(d, 6, 8, 89, 39, step=10)
    glass = (GREEN_LO, RED_LO, INDIGO_HI, GOLD_LO, GREEN, OXBLOOD)
    for shelf, y in enumerate((22, 38)):
        for n, x in enumerate(range(8, 88, 5)):
            if shelf and 52 <= x <= 72:                                   # the glasses, upturned
                if n % 2 == 0:
                    d.line([(x, y - 1), (x + 4, y - 1)], fill=ICE); d.line([(x + 1, y - 2), (x + 3, y - 2)], fill=ICE)
                    d.line([(x + 2, y - 5), (x + 2, y - 3)], fill=WHITE); d.line([(x + 1, y - 6), (x + 3, y - 6)], fill=WHITE)
                continue
            bottle(d, x, y, glass[(n + shelf * 3) % 6], 9 + (n * 7 + shelf) % 5)
        d.line([(6, y), (89, y)], fill=TIMBER_HI); d.line([(6, y + 1), (89, y + 1)], fill=TIMBER_LO)
    d.rectangle([3, 41, 92, 43], fill=TIMBER); d.line([(3, 41), (92, 41)], fill=TIMBER_HI)
    d.rectangle([3, 44, 92, 59], fill=TIMBER_LO)                          # the cupboards
    for b in range(4):
        x0 = 5 + b * 22
        d.rectangle([x0, 45, x0 + 19, 58], fill=TIMBER); d.line([(x0, 45), (x0 + 19, 45)], fill=TIMBER_HI)
        d.line([(x0, 45), (x0, 58)], fill=TIMBER_HI)
        d.rectangle([x0 + 3, 48, x0 + 16, 55], outline=TIMBER_LO)
        d.point((x0 + (17 if b % 2 == 0 else 2), 51), fill=GOLD)
    return im


def lounge_counter():
    """3x1 stands: the bar, dark timber: a lit top edge, a panelled front, a brass foot rail; a shaker, the front's
    cocktail glass with its cherry, a small brass till at the east end."""
    im, d = canvas(3, 1)
    d.rectangle([1, 9, 94, 12], fill=TIMBER); d.line([(1, 9), (94, 9)], fill=TIMBER_HI); d.line([(1, 12), (94, 12)], fill=TIMBER_LO)
    d.rectangle([2, 13, 93, 26], fill=DUSK)
    for x in range(3, 90, 15):                                            # the panels
        d.rectangle([x + 1, 15, x + 13, 24], fill=DUSK)
        d.line([(x + 1, 15), (x + 13, 15)], fill=DUSK_HI); d.line([(x + 1, 15), (x + 1, 24)], fill=DUSK_HI)
        d.line([(x + 2, 24), (x + 13, 24)], fill=DUSK_LO); d.line([(x + 13, 16), (x + 13, 24)], fill=DUSK_LO)
    d.line([(2, 27), (93, 27)], fill=GOLD); d.line([(2, 28), (93, 28)], fill=GOLD_LO)    # the brass foot rail
    d.rectangle([2, 29, 93, 30], fill=DUSK_LO)
    d.rectangle([12, 3, 15, 8], fill=STONE); d.line([(15, 3), (15, 8)], fill=STONE_LO)   # the shaker
    d.rectangle([13, 1, 14, 2], fill=STONE_LO)
    for x in (26, 44):                                                    # two cocktails, a cherry in one
        d.line([(x, 2), (x + 6, 2)], fill=WHITE); d.line([(x + 1, 3), (x + 5, 3)], fill=ICE)
        d.line([(x + 2, 4), (x + 4, 4)], fill=ICE); d.line([(x + 3, 5), (x + 3, 7)], fill=WHITE)
        d.line([(x + 1, 8), (x + 5, 8)], fill=WHITE)
    d.point((28, 3), fill=RED); d.point((47, 1), fill=GOLD)
    d.rectangle([56, 6, 66, 8], fill=CREAM_LO); d.line([(57, 5), (65, 5)], fill=WOOD_HI)    # a dish of nuts
    for x in range(58, 65, 2):
        d.point((x, 5), fill=GOLD_LO)
    d.rectangle([77, 1, 90, 8], fill=GOLD); d.line([(77, 1), (90, 1)], fill=GOLD_HI)      # the till
    d.line([(90, 2), (90, 8)], fill=GOLD_LO); d.rectangle([79, 2, 86, 3], fill=NAVY)
    for x in range(79, 89, 2):
        d.point((x, 6), fill=CREAM)
    outline(im, INK)
    return im


def lounge_armchair():
    """1x1 stands: a wing chair from the front in oxblood leather, brass studs, dark feet; the Devhouses'
    armchair's proportions, so the same pose sits in it."""
    im, d = canvas(1, 1)
    d.rectangle([7, 2, 24, 15], fill=OXBLOOD); d.line([(8, 2), (23, 2)], fill=OXBLOOD_HI)    # the back
    for x, y in ((11, 6), (16, 6), (21, 6), (13, 10), (18, 10)):
        d.point((x, y), fill=OXBLOOD_LO)
    d.rectangle([4, 4, 8, 14], fill=OXBLOOD_HI); d.line([(4, 4), (4, 14)], fill=RED)         # the wings
    d.rectangle([23, 4, 27, 14], fill=OXBLOOD); d.line([(27, 4), (27, 14)], fill=OXBLOOD_LO)
    d.rectangle([9, 15, 22, 21], fill=OXBLOOD_HI); d.line([(9, 15), (22, 15)], fill=RED)     # the cushion
    d.line([(9, 21), (22, 21)], fill=OXBLOOD)
    d.rectangle([9, 22, 22, 26], fill=OXBLOOD_LO)
    for x0 in (3, 23):                                                    # the arms, rolled
        d.rectangle([x0, 13, x0 + 5, 26], fill=OXBLOOD); d.line([(x0, 13), (x0 + 5, 13)], fill=OXBLOOD_HI)
        d.line([(x0 + 5 if x0 > 3 else x0, 14), (x0 + 5 if x0 > 3 else x0, 26)], fill=OXBLOOD_LO if x0 > 3 else OXBLOOD_HI)
        for y in range(16, 26, 3):
            d.point((x0 + 2, y), fill=GOLD)
    for x in (5, 25):
        d.rectangle([x, 27, x + 1, 28], fill=WOOD_DK)
    outline(im, INK)
    return im


def lounge_table():
    """1x1 stands: a low round table, a candle in a glass, a dish of nuts."""
    im, d = canvas(1, 1)
    d.rectangle([14, 20, 17, 26], fill=TIMBER_LO); d.line([(14, 20), (14, 26)], fill=TIMBER)    # the pedestal
    d.rectangle([10, 27, 21, 28], fill=TIMBER_LO)
    d.line([(9, 15), (22, 15)], fill=TIMBER_HI)                           # the top
    d.rectangle([6, 16, 25, 18], fill=TIMBER); d.line([(7, 19), (24, 19)], fill=TIMBER_LO)
    d.line([(6, 16), (8, 16)], fill=TIMBER_HI)
    d.rectangle([9, 9, 13, 15], fill=PAPER_DK); d.line([(9, 9), (9, 15)], fill=ICE)        # the candle in its glass
    d.rectangle([10, 11, 12, 15], fill=CREAM); d.point((11, 10), fill=GOLD_HI); d.point((11, 9), fill=GOLD)
    d.rectangle([16, 13, 23, 15], fill=CREAM_LO); d.line([(16, 13), (23, 13)], fill=CREAM)  # the nuts
    for x in range(17, 23, 2):
        d.point((x, 12), fill=WOOD_HI); d.point((x + 1, 12), fill=GOLD_LO)
    outline(im, INK)
    return im


def lounge_rug():
    """1x1 fill: an oxblood weave in rows of two reds, a small gold motif."""
    im, d = canvas(1, 1)
    for y in range(C):
        for x in range(C):
            c = (OXBLOOD, OXBLOOD_LO)[y // 2 % 2]
            if (x + 2 * (y // 2)) % 4 == 0:
                c = OXBLOOD_HI if c == OXBLOOD else OXBLOOD
            if abs(x - 15.5) + abs(y - 15.5) in (4, 5) or (x, y) in ((15, 15), (16, 16)):
                c = GOLD_LO
            d.point((x, y), fill=c)
    return im


def lounge_lantern():
    """1x2, hung: the front's brass lantern on a chain from the top edge, its cage on rows 38-52, a candle in it."""
    im, d = canvas(1, 2)
    for y in range(0, 38):
        d.point((15, y), fill=GOLD_LO if y % 3 != 2 else STONE_DK); d.point((16, y), fill=STONE_DK if y % 3 != 2 else GOLD_LO)
    d.rectangle([13, 38, 18, 38], fill=GOLD)
    d.rectangle([11, 39, 20, 40], fill=GOLD); d.line([(11, 39), (20, 39)], fill=GOLD_HI)
    d.rectangle([12, 41, 19, 49], fill=GLASS)                             # the glass, dark by day
    d.line([(12, 41), (12, 49)], fill=GOLD_HI); d.line([(19, 41), (19, 49)], fill=GOLD_LO)
    d.line([(15, 42), (16, 42)], fill=GLARE)
    d.rectangle([15, 45, 16, 49], fill=CREAM); d.point((15, 44), fill=GOLD)
    d.rectangle([11, 50, 20, 51], fill=GOLD); d.line([(11, 51), (20, 51)], fill=GOLD_LO)
    d.line([(14, 52), (17, 52)], fill=GOLD_LO)
    outline(im, INK)
    return im

# What each front lights at night: glow spots (src/utils/Glows.js), in cells from the
# sprite's top-left, written to its spriteMetadata. The fingerpost has none.
WARM, GLOW_AMBER = 0xf6dc8c, 0xffb366
GLOW = {
    'karuizawa-shop-bakery_0_0': [{'x': 0.75, 'y': 2.9, 'r': 0.9, 'color': WARM, 'a': 0.5},        # the bread window
                                  {'x': 1.85, 'y': 2.8, 'r': 1.0, 'ry': 0.8, 'color': WARM, 'a': 0.5}],   # the door glass, the east window
    'karuizawa-shop-jam_0_0': [{'x': 0.67, 'y': 2.9, 'r': 0.9, 'color': WARM, 'a': 0.5},           # the west window of jars
                               {'x': 2.3, 'y': 2.9, 'r': 0.9, 'color': WARM, 'a': 0.5},            # the east one
                               {'x': 1.5, 'y': 2.85, 'r': 0.6, 'color': WARM, 'a': 0.4}],          # the door glass
    'karuizawa-shop-lounge_0_0': [{'x': 0.66, 'y': 2.5, 'r': 0.9, 'color': GLOW_AMBER, 'a': 0.55},      # the window of bottles
                                  {'x': 2.0, 'y': 2.5, 'r': 0.6, 'color': GLOW_AMBER, 'a': 0.6}],       # the lantern by the door
    # inside the lounge (#562), which is lanternLight: the fire, the lanterns over the bar, the bottles
    'karuizawa-lounge-in-wall-fireplace_0_0': [{'x': 1.5, 'y': 1.45, 'r': 1.4, 'ry': 1.0, 'color': 0xff9a4a, 'a': 0.7,
                                                'pulse': {'period': 2600, 'depth': 0.25}}],
    'karuizawa-lounge-in-lantern_0_0': [{'x': 0.5, 'y': 1.45, 'r': 1.4, 'color': GLOW_AMBER, 'a': 0.6}],
    'karuizawa-lounge-in-wall-backbar_0_0': [{'x': 1.5, 'y': 0.8, 'r': 1.6, 'ry': 0.8, 'color': WARM, 'a': 0.45}],
}

SPRITES = {      # key: (builder, scale, tileNames label)
    'karuizawa-fingerpost_0_0': (fingerpost, 2, 'karuizawa-fingerpost'),
    'karuizawa-shop-bakery_0_0': (shop_bakery, 2, 'karuizawa-shop-bakery'),
    'karuizawa-shop-jam_0_0': (shop_jam, 2, 'karuizawa-shop-jam'),
    'karuizawa-shop-lounge_0_0': (shop_lounge, 2, 'karuizawa-shop-lounge'),
    'karuizawa-larch_0_0': (larch(3), 2, 'karuizawa-larch'),
    'karuizawa-larch_0_1': (larch(4), 2, 'karuizawa-larch'),
    'karuizawa-falls_0_0': (falls, 2, 'karuizawa-falls'),
    'karuizawa-corn-stall_0_0': (corn_stall, 2, 'karuizawa-corn-stall'),
    # inside the Ginza's three (issue #562)
    'karuizawa-bakery-in-floor_0_0': (bakery_floor, 2, 'karuizawa-bakery-in-floor'),
    'karuizawa-bakery-in-wall_0_0': (bakery_wall, 2, 'karuizawa-bakery-in-wall'),
    'karuizawa-bakery-in-wall-shelves_0_0': (bakery_wall_shelves, 2, 'karuizawa-bakery-in-wall-shelves'),
    'karuizawa-bakery-in-wall-oven_0_0': (bakery_wall_oven, 2, 'karuizawa-bakery-in-wall-oven'),
    'karuizawa-bakery-in-counter_0_0': (bakery_counter, 2, 'karuizawa-bakery-in-counter'),
    'karuizawa-bakery-in-breads_0_0': (bakery_breads, 2, 'karuizawa-bakery-in-breads'),
    'karuizawa-bakery-in-trays_0_0': (bakery_trays, 2, 'karuizawa-bakery-in-trays'),
    'karuizawa-jam-in-wall-a_0_0': (jam_wall('a'), 2, 'karuizawa-jam-in-wall-a'),
    'karuizawa-jam-in-wall-b_0_0': (jam_wall('b'), 2, 'karuizawa-jam-in-wall-b'),
    'karuizawa-jam-in-counter_0_0': (jam_counter, 2, 'karuizawa-jam-in-counter'),
    'karuizawa-jam-in-table_0_0': (jam_table, 2, 'karuizawa-jam-in-table'),
    'karuizawa-jam-in-apples_0_0': (jam_apples, 2, 'karuizawa-jam-in-apples'),
    'karuizawa-jam-in-postcards_0_0': (jam_postcards, 2, 'karuizawa-jam-in-postcards'),
    'karuizawa-lounge-in-wall_0_0': (lounge_wall, 2, 'karuizawa-lounge-in-wall'),
    'karuizawa-lounge-in-wall-fireplace_0_0': (lounge_wall_fireplace, 2, 'karuizawa-lounge-in-wall-fireplace'),
    'karuizawa-lounge-in-wall-backbar_0_0': (lounge_wall_backbar, 2, 'karuizawa-lounge-in-wall-backbar'),
    'karuizawa-lounge-in-counter_0_0': (lounge_counter, 2, 'karuizawa-lounge-in-counter'),
    'karuizawa-lounge-in-armchair_0_0': (lounge_armchair, 2, 'karuizawa-lounge-in-armchair'),
    'karuizawa-lounge-in-table_0_0': (lounge_table, 2, 'karuizawa-lounge-in-table'),
    'karuizawa-lounge-in-rug_0_0': (lounge_rug, 2, 'karuizawa-lounge-in-rug'),
    'karuizawa-lounge-in-lantern_0_0': (lounge_lantern, 2, 'karuizawa-lounge-in-lantern'),
}


def main():
    built = {}
    for key, (fn, scale, _) in SPRITES.items():
        im = fn()
        if scale != 1:
            im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        im.save(f'assets/sprites/{key}.png')
        built[key] = im
        print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')

    cfg = json.load(open('config.json'))
    for key, (_, _, label) in SPRITES.items():
        im = built[key]
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        if key in GLOW:
            cfg['spriteMetadata'][key]['glow'] = GLOW[key]
        cfg.setdefault('tileNames', {})[key] = label
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        sheet = Image.new('RGBA', (sum(im.width + 16 for im in built.values()) + 16,
                                   max(im.height for im in built.values()) + 32), rgb('83af6f'))
        x = 16
        for im in built.values():
            sheet.alpha_composite(im, (x, sheet.height - 16 - im.height)); x += im.width + 16
        sheet.save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
