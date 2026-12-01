#!/usr/bin/env python3
"""generate_lakebiwa_art.py — Lake Biwa's own art, in the house look (issue #380; #269, part 1).

The room is tools/generate_lakebiwa.py's, a district of the stitched KansaiCity.
Every sprite is drawn with tools/house_look.py by the recipe in
docs/generators-and-checks.md ("House look: GuttyKreum"): colours of the
GuttyKreum sheets only (house_look.RAMPS and the Izakaya's timber), a 1px ink silhouette, light from the
upper left, rectangles and pixels only, at half size (32px a cell) and doubled.

  biwa-hikone-keep_0_0    6x6  Hikone's keep: a coursed stone base, three white tiers
                               under dark tiled roofs, gables on the middle tier,
                               bell-shaped windows, gilt ridge ends, a timber
                               gate in the base, its pair of doors. Looked up at
  biwa-torii_0_0          2x3  Shirahige's torii, standing in the lake: vermilion
                               posts and two lintels under a dark cap, wet at the foot
  biwa-tunnel_0_0         4x3  a concrete portal in a wooded hillside, the mouth on
                               columns 1-2, open to the bottom edge
  biwa-monkey_0_0         1x1  a sitting macaque
  biwa-cycle-sign_0_0     1x2  the Biwaichi's blue board, a bicycle on it, on a pole
  biwa-paddy_0_0          1x1  harvested stubble in rows: ground, opaque, tiles seamlessly
  biwa-station-sign_0_0   2x2  Takashima's nameboard, たかしま over a blue band, on two posts
  biwa-fingerpost_0_0     1x2  a wooden post with two arms, at the seam with Nara

inside the keep (issues #523, #556; tools/generate_houses.py HIKONE, one room):

  biwa-keep-in-wall_0_0           1x2  the hall's wall: a head beam, white plaster between posts,
                                       a tie rail, a skirting (keep_courses: the pieces join)
  biwa-keep-in-wall-loophole_0_0  1x2  the same with a square gun port
  biwa-keep-in-wall-beam_0_0      3x2  the same with a bent pine beam in front of it
  biwa-keep-in-stair-up_0_0       1x3  a steep stair up through the lookout's floor, flat: walked
                                       up from the hall, its top cell the floor's cut edge
  biwa-keep-in-edge_0_0           1x1  the cut edge of the lookout's floor, over the hall's wall
  biwa-keep-in-stair-down_0_0     1x1  its hatch in the lookout's floor, seen from above
  biwa-keep-in-armour_0_0         1x2  the Ii clan's red armour on its box, two tall gold horns
  biwa-keep-in-banner_0_0         1x2  the Ii banner, a gold well-curb on red, on a stand
  biwa-keep-in-window-1..3_0_0    2x2  three bell windows, one view west over the lake

Nothing is random and the only text is set in the game's own font
(fonts/PixelMplus12-Grid.ttf), so a re-run draws the same pixels.

Run from gamev2/:  python3 tools/generate_lakebiwa_art.py [--preview OUT.png]
Needs Pillow. Writes assets/sprites/<key>.png, registers the sprites in config.json
(spriteMetadata, tileNames) and marks the keep in game.lookUp.sprites.
"""
import json
import sys

import art_register
import house_look as hl
from house_look import fill, tone

C = 32                                  # a cell, at half size


def T(ramp, i):
    return tone(ramp, i)


# the Izakaya's timber, dark to light (generate_house_art.py TIMBER): every tone a sheet colour
TIMBER = [hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split()]


# ---- Hikone's keep --------------------------------------------------------------------
def roof(im, cx, y0, y1, hw0, hw1):
    """A tiled hip roof seen from the front, `hw0` half wide at its top row and
    `hw1` at its eave: laid in courses, the west end lit and the east in shade,
    a dark eave lip, its corners turned up."""
    n = y1 - y0
    for y in range(y0, y1 + 1):
        hw = hw0 + (hw1 - hw0) * (y - y0) // max(1, n)
        x0, x1 = cx - hw, cx + hw - 1
        r = y - y0
        if y >= y1 - 1:
            fill(im, (x0, y, x1, y), T('steel', 0))                     # the eave's lip
            continue
        if r == 0:
            fill(im, (x0, y, x1, y), T('steel', 3))                     # the ridge row, lit
            continue
        fill(im, (x0, y, x1, y), T('steel', 1) if r % 3 == 0 else T('steel', 2))
        if r % 3:
            px = im.load()
            for x in range(x0 + (r // 3) % 2, x1 + 1, 4):                # the tiles' rolls
                px[x, y] = T('steel', 3)
        fill(im, (x0, y, x0 + 1, y), T('steel', 3))                     # the lit west hip
        fill(im, (x1 - 1, y, x1, y), T('steel', 1))                     # the east in shade
    for dy, out in ((0, 2), (1, 2), (2, 1)):                            # the upturned corners
        y = y1 - dy
        hw = hw1 + out
        fill(im, (cx - hw, y - 1, cx - hw1 - 1, y), T('steel', 0))
        fill(im, (cx + hw1, y - 1, cx + hw - 1, y), T('steel', 0))


def wall(im, cx, y0, y1, hw):
    """A white plastered tier: lit along the top-left, the roof's lip shading its top row."""
    x0, x1 = cx - hw, cx + hw - 1
    hl.shade(im, (x0, y0, x1, y1), hl.material('cream', 3), part=4)
    fill(im, (x0, y0, x1, y0 + 1), T('cream', 1))                       # the eave's shadow
    fill(im, (x1, y0, x1, y1), T('cream', 2))


def gable(im, gx, top, h):
    """A triangular gable on a roof: a white face under dark barge boards, a gilt boss at its apex."""
    for i in range(h):
        y, hw = top + i, 1 + i * 3 // 2
        fill(im, (gx - hw, y, gx + hw - 1, y), T('steel', 0))
        if hw > 2 and i < h - 1:
            fill(im, (gx - hw + 2, y, gx + hw - 3, y), T('cream', 2) if i % 2 else T('cream', 3))
    fill(im, (gx - 1, top + 2, gx, top + 3), T('gold', 3))
    fill(im, (gx - 1, top + h - 5, gx, top + h - 3), T('night', 2))     # a window in the gable


BELL = hl.pixmap(['..fff..',
                  '.fgggf.',
                  '.fglgf.',
                  '.fgggf.',
                  'fgggggf',
                  'fffffff'], {'f': tone('steel', 0), 'g': tone('night', 2), 'l': tone('night', 4)})
SLOT = hl.pixmap(['fff',
                  'fgf',
                  'fgf',
                  'fgf',
                  'fff'], {'f': tone('steel', 0), 'g': tone('night', 2)})


def stone_base(im, cx, y0, y1, hw0, hw1):
    """The coursed stone base, battered: wider at its foot, light from the west."""
    px = im.load()
    for y in range(y0, y1 + 1):
        hw = hw0 + (hw1 - hw0) * (y - y0) // max(1, y1 - y0)
        x0, x1 = cx - hw, cx + hw - 1
        course, r = (y - y0) // 6, (y - y0) % 6
        if r == 5:
            fill(im, (x0, y, x1, y), T('steel', 2))                      # the bed joint
            continue
        fill(im, (x0, y, x1, y), T('steel', 4) if r else T('steel', 5))
        for x in range(x0 + (course % 2) * 7, x1 + 1, 14):              # the head joints
            px[x, y] = T('steel', 2)
            if r and x + 1 <= x1:
                px[x + 1, y] = T('steel', 5)
        if r in (3, 4):
            for x in range(x0 + 3 + (course % 2) * 7, x1 - 1, 14):
                px[x + 4, y] = T('steel', 3)
        fill(im, (x0, y, x0, y), T('steel', 5))
        fill(im, (x1 - 1, y, x1, y), T('steel', 2))


def hikone_keep():
    im = hl.canvas(6 * C, 6 * C)
    cx = 96
    stone_base(im, cx, 146, 190, 64, 74)
    # the gate in the base (issue #523): the door roomgen.SHOP_DOORS opens, cells +(2,5) and +(3,5),
    # x 64..127 of rows 160..191. A lintel on two posts, its leaves folded back inside them
    fill(im, (cx - 23, 162, cx + 22, 166), TIMBER[2])                   # the lintel
    fill(im, (cx - 23, 162, cx + 22, 162), TIMBER[4])
    fill(im, (cx - 23, 166, cx + 22, 166), TIMBER[0])
    for x0, lit in ((cx - 21, TIMBER[4]), (cx + 18, TIMBER[1])):        # the posts: the west lit, the east in shade
        fill(im, (x0, 167, x0 + 2, 190), TIMBER[3])
        fill(im, (x0, 167, x0, 190), TIMBER[4] if x0 < cx else TIMBER[3])
        fill(im, (x0 + 2, 167, x0 + 2, 190), TIMBER[1] if x0 > cx else TIMBER[3])
    fill(im, (cx - 18, 167, cx + 17, 190), T('night', 2))               # the way in
    fill(im, (cx - 18, 167, cx + 17, 167), T('night', 0))
    for x0, stile in ((cx - 18, cx - 14), (cx + 13, cx + 13)):          # the leaves, folded back
        fill(im, (x0, 168, x0 + 4, 190), TIMBER[1])
        fill(im, (stile, 168, stile, 190), TIMBER[2])
        for y in range(170, 190, 6):
            fill(im, (x0 + 2, y, x0 + 2, y), T('steel', 3))             # the studs
    fill(im, (cx - 13, 190, cx + 12, 190), T('steel', 5))               # the stone sill
    # the first tier: square windows, then its roof
    wall(im, cx, 122, 145, 60)
    for x in range(cx - 52, cx + 52, 12):
        hl.stamp(im, SLOT, x, 130)
    roof(im, cx, 102, 121, 46, 74)
    # the second tier: bell windows, and the roof with its two gables
    wall(im, cx, 78, 101, 44)
    for x in range(cx - 38, cx + 38, 16):
        hl.stamp(im, BELL, x, 88)
    roof(im, cx, 56, 77, 30, 58)
    for gx in (cx - 26, cx + 26):
        gable(im, gx, 58, 14)
    # the top tier: its rail, its bell windows, the top roof and its gilt ridge ends
    wall(im, cx, 34, 55, 28)
    for x in range(cx - 20, cx + 20, 14):
        hl.stamp(im, BELL, x, 40)
    fill(im, (cx - 30, 50, cx + 29, 51), T('night', 1))                 # the balcony's rail
    for x in range(cx - 29, cx + 29, 3):
        fill(im, (x, 52, x, 55), T('night', 3))
    fill(im, (cx - 30, 52, cx + 29, 52), T('night', 4))
    roof(im, cx, 14, 33, 16, 40)
    fill(im, (cx - 18, 10, cx + 17, 13), T('steel', 1))                 # the ridge
    fill(im, (cx - 18, 10, cx + 17, 10), T('steel', 3))
    for x in (cx - 20, cx + 16):                                        # the shachihoko
        fill(im, (x, 5, x + 3, 12), T('gold', 2))
        fill(im, (x, 5, x, 12), T('gold', 3))
        fill(im, (x + 3, 7, x + 3, 12), T('gold', 1))
        fill(im, (x + 1, 4, x + 2, 4), T('gold', 3))
    hl.outline(im)
    return im


# ---- the Shirahige torii ----------------------------------------------------------------
def torii():
    im = hl.canvas(2 * C, 3 * C)
    red = lambda i: T('red', i)
    # the posts, wet at the foot
    for x0 in (10, 47):
        x1 = x0 + 6
        fill(im, (x0, 14, x1, 93), red(2))
        fill(im, (x0, 14, x0, 93), red(3))
        fill(im, (x1 - 1, 14, x1, 93), red(1))
        fill(im, (x0, 80, x1, 93), red(1))                              # wet
        fill(im, (x1 - 1, 80, x1, 93), red(0))
        fill(im, (x0, 80, x0, 93), red(2))
        fill(im, (x0 - 2, 86, x1 + 2, 86), T('blue', 4))                # the ripple round it
        fill(im, (x0 - 1, 87, x1 + 1, 87), T('blue', 5))
    # the second lintel, its wedges, the strut
    fill(im, (5, 24, 58, 28), red(2))
    fill(im, (5, 24, 58, 24), red(3))
    fill(im, (5, 28, 58, 28), red(1))
    for x in (8, 55):
        fill(im, (x, 25, x, 27), red(0))
    fill(im, (29, 14, 34, 23), red(2))
    fill(im, (29, 14, 29, 23), red(3))
    fill(im, (34, 14, 34, 23), red(1))
    fill(im, (30, 16, 33, 21), T('night', 3))                           # the plaque
    fill(im, (30, 16, 33, 16), T('night', 4))
    # the top lintel under its dark cap, the ends swept up
    fill(im, (3, 10, 60, 13), red(2))
    fill(im, (3, 10, 60, 10), red(3))
    fill(im, (3, 13, 60, 13), red(1))
    fill(im, (2, 6, 61, 9), T('night', 2))
    fill(im, (2, 6, 61, 6), T('night', 4))
    fill(im, (2, 4, 5, 6), T('night', 2))
    fill(im, (58, 4, 61, 6), T('night', 2))
    fill(im, (2, 4, 3, 4), T('night', 4))
    fill(im, (58, 4, 59, 4), T('night', 4))
    hl.outline(im)
    return im


# ---- the tunnel at the north end --------------------------------------------------------
CLUMP = ['.hhh..',
         'hhbbb.',
         'hbbbbl',
         'bbbbll',
         '.blll.']


def tunnel():
    im = hl.canvas(4 * C, 3 * C)
    # the hillside: a mound of woodland down to the bottom edge
    for y in range(3, 3 * C):
        inset = max(0, 18 - y) // 2
        bump = (y * 5) % 3 if y < 20 else 0
        fill(im, (1 + inset + bump, y, 126 - inset - bump, y), T('green', 1))
    clump = hl.pixmap(CLUMP, {'h': T('green', 4), 'b': T('green', 3), 'l': T('green', 2)})
    for j, y in enumerate(range(4, 92, 5)):
        for x in range(2 + (j % 2) * 3 + (j * 7) % 4, 122, 7):
            if im.getpixel((min(127, x + 2), min(95, y + 2)))[3]:
                hl.stamp(im, clump, x, y)
    # the concrete portal and its headwall
    fill(im, (22, 26, 105, 95), T('steel', 4))
    hl.scanlines(im, (23, 29, 104, 95), T('steel', 4), T('steel', 3))
    fill(im, (22, 26, 105, 27), T('steel', 5))
    fill(im, (22, 28, 105, 28), T('steel', 2))                          # the coping's shadow
    fill(im, (22, 26, 22, 95), T('steel', 5))
    fill(im, (104, 26, 105, 95), T('steel', 2))
    # the mouth, two cells wide, arched, open to the bottom edge
    for y in range(38, 3 * C):
        step = {38: 12, 39: 8, 40: 5, 41: 3, 42: 2, 43: 1}.get(y, 0)
        fill(im, (31 + step, y, 96 - step, y), T('steel', 1))           # the ring
        if y > 39:
            s = {40: 9, 41: 6, 42: 4, 43: 3, 44: 2, 45: 1}.get(y, 0)
            fill(im, (33 + s, y, 94 - s, y), T('night', 0) if y > 52 else T('night', 2))
    fill(im, (34, 53, 93, 54), T('night', 1))
    for y in range(80, 3 * C):                                          # the road running in
        w = (y - 80) // 2
        fill(im, (52 - w, y, 75 + w, y), T('night', 3) if y % 4 else T('night', 2))
    fill(im, (63, 82, 64, 85), T('gold', 2))                            # its centre line
    fill(im, (63, 90, 64, 95), T('gold', 2))
    # something is moving on the roof
    monkey = hl.pixmap(['.bb.', 'bpbb', 'bbbb', '.bb.'], {'b': T('gold', 1), 'p': T('pink', 2)})
    hl.stamp(im, monkey, 84, 22)
    hl.outline(im)
    return im


# ---- a monkey ----------------------------------------------------------------------------
MONKEY = ['....hhhhh.....',
          '...hhbbbbb....',
          '..hbfffffbl...',
          '..hfPPPPPfl...',
          '..hfePPePfl...',
          '..hfPPpPPfl...',
          '...hfPPPfl....',
          '...hhfffbl....',
          '..hhbbbbbll...',
          '.hhbbbbbbbll..',
          '.hbbbbbbbbbl..',
          'hbbbbbbbbbbbl.',
          'hbbffbbbbffbl.',
          'hbbPPbbbbPPbl.',
          '.bblllllllll.l',
          '..lll..llll..l',
          '............ll']


def monkey():
    im = hl.canvas(C, C)
    pic = hl.pixmap(MONKEY, {'h': T('gold', 3), 'b': T('gold', 2), 'l': T('gold', 1), 'f': T('cream', 2),
                             'P': T('pink', 2), 'p': T('pink', 1), 'e': T('night', 2)})
    hl.stamp(im, pic, 9, 12)
    hl.outline(im)
    return im


# ---- the Biwaichi sign ------------------------------------------------------------------
BIKE = ['......xxx...xx...',
        '.......x.....x...',
        '.......xxxxxxx...',
        '..xxx.x.x...x.xxx.',
        '.x...x...x.x.x...x',
        'x...x.x...xx.x....x',
        'x...xxxxxxxx.x....x',
        'x.....x......x....x',
        '.x...x........x..x.',
        '..xxx..........xx..']


def cycle_sign():
    im = hl.canvas(C, 2 * C)
    fill(im, (14, 26, 17, 60), T('steel', 3))                           # the pole
    fill(im, (14, 26, 14, 60), T('steel', 4))
    fill(im, (17, 26, 17, 60), T('steel', 2))
    fill(im, (12, 59, 19, 61), T('steel', 2))
    fill(im, (12, 59, 19, 59), T('steel', 4))
    fill(im, (3, 4, 28, 27), T('blue', 2))                              # the board
    hl.scanlines(im, (4, 5, 27, 26), T('blue', 2), T('blue', 3))
    hl.bevel(im, (3, 4, 28, 27), hl.material('blue', 2))
    fill(im, (5, 21, 26, 24), T('blue', 1))                             # the band along its foot
    fill(im, (7, 22, 24, 23), T('blue', 5))
    pic = hl.pixmap(BIKE, {'x': T('cream', 3)})
    hl.stamp(im, pic, 7, 8, T('blue', 0))                               # its shadow, then the bicycle
    hl.stamp(im, pic, 6, 7)
    hl.outline(im)
    return im


# ---- the stubble of a harvested paddy -----------------------------------------------------
def paddy():
    im = hl.canvas(C, C)
    px = im.load()
    for y in range(C):
        for x in range(C):
            r, s = y % 4, (x + (y // 4) % 2 * 2) % 4
            if r == 0:
                c = T('gold', 0)                                        # the furrow's shade
            elif r == 1:
                c = T('gold', 3) if s == 0 else T('gold', 2) if s == 1 else T('gold', 1)
            elif r == 2:
                c = T('gold', 2) if s in (0, 1) else T('gold', 1)
            else:
                c = T('gold', 1) if s != 3 else T('cream', 0)
            px[x, y] = c
    for x, y in ((5, 6), (21, 14), (13, 26), (29, 2)):                  # straw left on the field
        px[x, y] = T('gold', 4)
        px[(x + 1) % C, y] = T('gold', 3)
    return im


# ---- Takashima's station sign -------------------------------------------------------------
def station_sign():
    im = hl.canvas(2 * C, 2 * C)
    for x0 in (11, 49):                                                 # the posts
        fill(im, (x0, 34, x0 + 3, 61), T('steel', 3))
        fill(im, (x0, 34, x0, 61), T('steel', 4))
        fill(im, (x0 + 3, 34, x0 + 3, 61), T('steel', 2))
    fill(im, (2, 4, 61, 35), T('steel', 3))                             # the frame
    fill(im, (2, 4, 61, 4), T('steel', 5))
    fill(im, (2, 4, 2, 35), T('steel', 5))
    fill(im, (61, 4, 61, 35), T('steel', 2))
    fill(im, (2, 35, 61, 35), T('steel', 1))
    hl.shade(im, (4, 6, 59, 25), hl.material('cream', 2), part=5)       # the white face
    fill(im, (4, 6, 59, 6), T('cream', 3))
    fill(im, (4, 26, 59, 33), T('blue', 2))                             # the blue band
    fill(im, (4, 26, 59, 26), T('blue', 3))
    fill(im, (4, 33, 59, 33), T('blue', 1))
    for x in (7, 50):                                                   # the neighbours, either way
        fill(im, (x, 29, x + 6, 30), T('cream', 3))
    fill(im, (6, 29, 6, 30), T('cream', 3))
    fill(im, (57, 29, 57, 30), T('cream', 3))
    w, _ = hl.text_size('たかしま')
    hl.text(im, (64 - w) // 2, 10, 'たかしま', T('night', 3))
    hl.outline(im)
    return im


# ---- the fingerpost by the seam -------------------------------------------------------------
def fingerpost():
    im = hl.canvas(C, 2 * C)
    fill(im, (14, 6, 17, 60), T('cream', 1))                            # the post
    fill(im, (14, 6, 14, 60), T('cream', 2))
    fill(im, (17, 6, 17, 60), T('cream', 0))
    fill(im, (13, 4, 18, 5), T('cream', 0))
    fill(im, (12, 58, 19, 61), T('steel', 3))                           # its footing
    fill(im, (12, 58, 19, 58), T('steel', 4))
    for y0, x0, x1, tip in ((10, 8, 26, 'e'), (22, 4, 22, 'w')):        # the arms: north, south
        fill(im, (x0, y0, x1, y0 + 6), T('gold', 2))
        fill(im, (x0, y0, x1, y0), T('gold', 3))
        fill(im, (x0, y0 + 6, x1, y0 + 6), T('gold', 0))
        hl.scanlines(im, (x0 + 2, y0 + 2, x1 - 2, y0 + 4), T('gold', 1), T('gold', 2))
        for i in range(4):                                              # the pointed end
            x = x1 + 1 + i if tip == 'e' else x0 - 1 - i
            fill(im, (x, y0 + i, x, y0 + 6 - i), T('gold', 2) if i < 3 else T('gold', 1))
    hl.outline(im)
    return im


# ---- inside the keep (issues #523, #556; tools/generate_houses.py HIKONE) ------------------
def keep_courses(im):
    """What the hall's wall pieces share, so they join (any width, 64 rows): a head beam, white
    plaster, a tie rail, plaster in shade and a skirting, a post at the start of every cell."""
    w = im.width - 1
    for y, c in ((0, TIMBER[4]), (1, TIMBER[3]), (2, TIMBER[3]), (3, TIMBER[3]), (4, TIMBER[1]), (5, TIMBER[1])):
        fill(im, (0, y, w, y), c)                                       # the head beam
    fill(im, (0, 6, w, 43), T('cream', 3))                              # white plaster
    fill(im, (0, 6, w, 6), T('cream', 2))
    for y, c in ((44, TIMBER[4]), (45, TIMBER[3]), (46, TIMBER[1])):
        fill(im, (0, y, w, y), c)                                       # the tie rail
    fill(im, (0, 47, w, 57), T('cream', 2))                             # plaster in its shade
    fill(im, (0, 58, w, 63), TIMBER[3])                                 # the skirting
    fill(im, (0, 58, w, 58), TIMBER[4])
    fill(im, (0, 63, w, 63), TIMBER[0])
    for x in range(0, im.width, C):                                     # the posts
        fill(im, (x, 6, x + 3, 57), TIMBER[3])
        fill(im, (x, 6, x, 57), TIMBER[4])
        fill(im, (x + 3, 6, x + 3, 57), TIMBER[1])
    return im


def keep_wall():
    return keep_courses(hl.canvas(C, 2 * C))


def keep_loophole():
    im = keep_courses(hl.canvas(C, 2 * C))
    fill(im, (12, 22, 21, 31), TIMBER[2])                               # the frame, lit top and west
    fill(im, (12, 22, 21, 22), TIMBER[4])
    fill(im, (12, 22, 12, 31), TIMBER[4])
    fill(im, (14, 24, 19, 29), T('night', 2))                           # the recess
    fill(im, (15, 25, 18, 28), T('cream', 1))                           # the plaster plug at its back
    return im


BEAM = [(4, 36), (20, 27), (36, 20), (48, 18), (62, 21), (78, 29), (95, 34)]


def beam_y(x):
    """The bent beam's centre line at x: straight between the points of BEAM."""
    for (x0, y0), (x1, y1) in zip(BEAM, BEAM[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) // (x1 - x0)
    return BEAM[0][1] if x < BEAM[0][0] else BEAM[-1][1]


def keep_beam():
    """A pine trunk used as it grew, in front of the white band: 8px thick, struts up to the head beam."""
    im = keep_courses(hl.canvas(3 * C, 2 * C))
    for sx in (30, 64):                                                 # the struts
        fill(im, (sx, 6, sx + 2, beam_y(sx + 1) - 4), TIMBER[3])
        fill(im, (sx, 6, sx, beam_y(sx + 1) - 4), TIMBER[4])
    for x in range(BEAM[0][0], 96):
        yc = beam_y(x)
        fill(im, (x, yc + 5, x, yc + 5), T('cream', 2))                 # its shadow on the plaster
        fill(im, (x, yc - 4, x, yc - 4), TIMBER[5])
        fill(im, (x, yc - 3, x, yc - 3), TIMBER[4])
        fill(im, (x, yc - 2, x, yc), TIMBER[3])
        fill(im, (x, yc + 1, x, yc + 2), TIMBER[2])
        fill(im, (x, yc + 3, x, yc + 3), TIMBER[0])
        if x % 9 == 4:
            fill(im, (x, yc - 1, x, yc - 1), TIMBER[4])                 # the adze's ticks
    for kx in (25, 70):                                                 # two knots
        fill(im, (kx, beam_y(kx), kx + 1, beam_y(kx) + 1), TIMBER[1])
    return im


def keep_edge(im=None):
    """The cut edge of the lookout's floor seen from the front (#556): the lit lip of the boards, a timber band
    with a joist end every 8px, the shadow where it meets the hall wall's head beam. Fills, tiles sideways."""
    im = im or hl.canvas(C, C)
    w = im.width - 1
    fill(im, (0, 0, w, 0), TIMBER[5])                                   # the boards, cut
    fill(im, (0, 1, w, 3), TIMBER[4])
    fill(im, (0, 4, w, 4), TIMBER[0])
    fill(im, (0, 5, w, 6), TIMBER[4])                                   # the band, lit along its top
    fill(im, (0, 7, w, 25), TIMBER[2])
    for x in range(2, im.width, 8):                                     # the joist ends
        fill(im, (x, 10, x + 4, 20), TIMBER[3])
        fill(im, (x, 10, x + 4, 10), TIMBER[4])
        fill(im, (x + 4, 11, x + 4, 20), TIMBER[1])
        fill(im, (x, 21, x + 4, 21), TIMBER[1])
    fill(im, (0, 26, w, 27), TIMBER[3])
    fill(im, (0, 28, w, 29), TIMBER[1])
    fill(im, (0, 30, w, 31), TIMBER[0])                                 # its shadow on the wall's beam
    return im


def keep_stair_up():
    """1x3, flat (#556): a steep stair seen from in front, walked up from the hall through the lookout's floor.
    Its top cell is the floor's cut edge with the stairwell through it; below, the wall's courses either side of
    the dark opening it climbs in, treads every five rows, lit at the foot, darker going up."""
    im = keep_edge(hl.canvas(C, 3 * C))
    wall = keep_courses(hl.canvas(C, 2 * C))
    im.alpha_composite(wall, (0, C))
    fill(im, (4, 0, 27, 95), T('night', 2))                             # the stairwell and the opening under it
    fill(im, (4, 0, 27, 1), T('night', 1))
    for i in range(18):
        yb = 95 - 5 * i
        lip, body, riser = ((TIMBER[5], TIMBER[4], TIMBER[2]) if i < 6 else (TIMBER[4], TIMBER[3], TIMBER[1]) if i < 12
                            else (TIMBER[3], TIMBER[1], TIMBER[0]))
        fill(im, (6, yb - 3, 25, yb - 3), lip)
        fill(im, (6, yb - 2, 25, yb - 1), body)
        fill(im, (6, yb, 25, yb), riser)
        fill(im, (26, yb - 2, 26, yb - 2), T('cream', 1))               # the rope rail
    return im


def keep_stair_down():
    """The hatch from above: a timber frame, treads going down to the south into the dark."""
    im = hl.canvas(C, C)
    fill(im, (0, 0, 31, 31), TIMBER[2])
    fill(im, (3, 3, 28, 3), TIMBER[4])
    fill(im, (3, 3, 3, 28), TIMBER[4])
    for i, c in enumerate((TIMBER[4], TIMBER[3], TIMBER[2], TIMBER[1], T('night', 2))):
        y0 = 4 + i * 5
        fill(im, (4, y0, 28, min(28, y0 + 4)), c)
        if i < 4:
            fill(im, (4, y0 + 4, 28, y0 + 4), TIMBER[0])                # each tread's edge
    return im


def keep_armour():
    """The Ii clan's red armour seated on its box, the two tall gold horns that make it Hikone's."""
    im = hl.canvas(C, 2 * C)
    red = lambda i: T('red', i)
    for x0, lean in ((8, -1), (21, 1)):                                 # the horns, flat gold blades
        for y in range(2, 19):
            x = x0 + lean * ((18 - y) // 6)
            fill(im, (x, y, x + 2, y), T('gold', 2))
            fill(im, (x, y, x, y), T('gold', 3))
            fill(im, (x + 2, y, x + 2, y), T('gold', 1))
    fill(im, (5, 44, 26, 61), red(1))                                   # the box
    fill(im, (5, 44, 26, 44), red(2))
    fill(im, (26, 44, 26, 61), red(0))
    fill(im, (5, 61, 26, 61), red(0))
    for x, y in ((5, 44), (25, 44), (5, 60), (25, 60)):
        fill(im, (x, y, x + 1, y + 1), T('gold', 2))                    # its fittings
    for x in (13, 18):                                                  # 井, the Ii well-curb
        fill(im, (x, 48, x, 57), T('gold', 2))
    for y in (51, 54):
        fill(im, (10, y, 21, y), T('gold', 2))
    for y in range(36, 44):                                             # the skirt, then the cuirass
        fill(im, (7, y, 24, y), red(2) if y % 2 else red(1))
    for y in range(26, 36):
        fill(im, (9, y, 22, y), red(2) if y % 2 else red(1))
    fill(im, (11, 26, 11, 43), red(3))                                  # its sheen
    for x0 in (4, 22):                                                  # the shoulder guards, laced gold
        for y in range(22, 31):
            fill(im, (x0, y, x0 + 5, y), red(2) if y % 2 else red(1))
        for y in (24, 28):
            fill(im, (x0, y, x0 + 5, y), T('gold', 1))
    fill(im, (4, 22, 4, 30), red(3))
    fill(im, (12, 20, 19, 25), T('night', 3))                           # the mask
    fill(im, (13, 22, 14, 22), T('night', 1))
    fill(im, (17, 22, 18, 22), T('night', 1))
    for x in range(9, 23):                                              # the ribbed helmet bowl
        fill(im, (x, 15, x, 19), red(2) if x % 2 else red(1))
    fill(im, (10, 14, 21, 14), red(3))
    fill(im, (8, 19, 23, 20), red(0))                                   # its neck guard's edge
    fill(im, (15, 12, 16, 13), T('gold', 2))                            # the peak
    hl.outline(im)
    return im


def keep_banner():
    """The Ii banner on its stand: a gold well-curb on red."""
    im = hl.canvas(C, 2 * C)
    red = lambda i: T('red', i)
    fill(im, (10, 56, 21, 61), TIMBER[3])                               # the foot
    fill(im, (10, 56, 21, 56), TIMBER[4])
    fill(im, (10, 61, 21, 61), TIMBER[1])
    fill(im, (15, 4, 16, 55), TIMBER[3])                                # the pole
    fill(im, (15, 4, 15, 55), TIMBER[4])
    fill(im, (6, 5, 25, 6), TIMBER[3])                                  # the cross-bar
    fill(im, (6, 5, 25, 5), TIMBER[4])
    fill(im, (7, 8, 24, 46), red(2))                                    # the cloth
    for x in (12, 19):
        fill(im, (x, 8, x, 45), red(1))
    fill(im, (8, 8, 8, 45), red(3))
    fill(im, (7, 46, 24, 46), red(0))
    for x in (12, 18):                                                  # 井, 2px strokes
        fill(im, (x, 12, x + 1, 25), T('gold', 2))
        fill(im, (x + 1, 12, x + 1, 25), T('gold', 1))
    for y in (15, 21):
        fill(im, (10, y, 21, y + 1), T('gold', 2))
        fill(im, (10, y + 1, 21, y + 1), T('gold', 1))
    hl.outline(im)
    return im


# the bell window's half width from its point (row 8) down to where its sides run straight (row 22)
BELL_HW = [1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 19, 20, 21, 22]
HIRA = [(0, 25), (14, 22), (30, 24), (52, 20), (70, 23), (88, 21), (104, 24), (126, 20), (146, 23), (164, 21),
        (180, 24), (191, 23)]
_VIEW = []


def bell(y):
    """(x0, x1) of a pane's bell opening on row y, or None."""
    if 8 <= y < 22:
        hw = BELL_HW[y - 8]
    elif 22 <= y <= 50:
        hw = 22
    else:
        return None
    return 32 - hw, 31 + hw


def keep_view():
    """The lookout's window wall, drawn once (192 x 64) and cut in three: looking west over the lake,
    south on the left, through three bell windows in the hall's plaster."""
    if _VIEW:
        return _VIEW[0]
    im = hl.canvas(6 * C, 2 * C)
    px = im.load()
    fill(im, (0, 0, 191, 63), T('blue', 5))                             # the sky
    fill(im, (0, 0, 191, 13), T('blue', 4))
    for x in range(0, 192, 2):
        px[x, 14] = T('blue', 4)
    for x0, x1, y in ((18, 40, 10), (98, 118, 7), (150, 170, 12)):      # flat clouds
        fill(im, (x0, y, x1, y + 1), T('cream', 3))
        fill(im, (x0 + 4, y - 1, x1 - 6, y - 1), T('cream', 3))
    for (x0, y0), (x1, y1) in zip(HIRA, HIRA[1:]):                      # the Hira range
        for x in range(x0, x1 + 1):
            top = y0 + (y1 - y0) * (x - x0) // max(1, x1 - x0)
            fill(im, (x, top, x, 27), T('steel', 3))
            if y1 > y0:
                fill(im, (x, top, x, min(27, top + 2)), T('steel', 4))  # the faces lit from the west
    fill(im, (0, 28, 191, 28), T('green', 2))                           # the far shore
    fill(im, (0, 29, 191, 31), T('blue', 3))                            # the lake
    fill(im, (0, 32, 191, 43), T('blue', 2))
    for i, y in enumerate(range(33, 43, 3)):
        for x in range((i * 11) % 17, 192, 23):
            fill(im, (x, y, x + 3, y), T('blue', 4))                    # glints
    fill(im, (0, 44, 191, 50), T('green', 3))                           # the near shore
    fill(im, (0, 45, 191, 46), T('cream', 1))                           # the Biwaichi's gravel
    fill(im, (0, 47, 191, 47), T('cream', 2))
    for x0, x1 in ((4, 16), (60, 70), (120, 130), (176, 188)):           # pine tops
        for x in range(x0, x1 + 1):
            top = 40 + abs(x - (x0 + x1) // 2) // 2
            fill(im, (x, top, x, 50), T('green', 1))
            fill(im, (x, top, x, top), T('green', 0) if x > (x0 + x1) // 2 else T('green', 1))
    fill(im, (20, 34, 31, 35), T('cream', 3))                           # pane 1: a white lake boat
    fill(im, (23, 33, 27, 33), T('cream', 3))
    fill(im, (21, 36, 30, 36), T('steel', 4))
    fill(im, (32, 36, 44, 36), T('blue', 4))                            # and its wake
    for x in (94, 99):                                                  # pane 2: a cyclist on the path
        fill(im, (x, 46, x + 1, 46), T('night', 2))
    fill(im, (96, 43, 97, 45), T('red', 2))
    fill(im, (96, 41, 97, 42), T('cream', 1))
    fill(im, (150, 27, 156, 27), T('red', 2))                           # pane 3: the torii in the water
    fill(im, (151, 29, 155, 29), T('red', 2))
    for x in (151, 155):
        fill(im, (x, 28, x, 32), T('red', 2))
    fill(im, (148, 33, 158, 33), T('blue', 5))
    fill(im, (170, 28, 182, 29), T('green', 1))                         # a wooded island
    fill(im, (172, 26, 180, 27), T('green', 1))
    # the wall the windows are cut in: plaster, the head beam, half posts, the skirting, the bell frames
    for n in range(3):
        ox = n * 64
        for y in range(64):
            span = bell(y)
            for x in range(64):
                inside = span and span[0] <= x <= span[1]
                near = any(b and b[0] - 2 <= x <= b[1] + 2 for b in (bell(y + d) for d in (-2, -1, 0, 1, 2)))
                if inside:
                    if (x == span[0] or not bell(y - 1) or not (bell(y - 1)[0] <= x <= bell(y - 1)[1])):
                        px[ox + x, y] = T('steel', 1)                   # the sheen inside its top and west
                    continue
                if near and 6 <= y <= 52:
                    px[ox + x, y] = T('night', 2)                       # the frame
                else:
                    px[ox + x, y] = T('cream', 3) if y < 44 else T('cream', 2)
        fill(im, (ox, 0, ox + 63, 0), TIMBER[4])                        # the head beam
        fill(im, (ox, 1, ox + 63, 3), TIMBER[3])
        fill(im, (ox + 8, 51, ox + 55, 53), TIMBER[3])                  # the sill
        fill(im, (ox + 8, 51, ox + 55, 51), TIMBER[4])
        fill(im, (ox, 58, ox + 63, 63), TIMBER[3])                      # the skirting
        fill(im, (ox, 58, ox + 63, 58), TIMBER[4])
        fill(im, (ox, 63, ox + 63, 63), TIMBER[0])
        fill(im, (ox, 4, ox + 1, 57), TIMBER[1])                        # half a post each side
        fill(im, (ox, 4, ox, 57), TIMBER[3])
        fill(im, (ox + 62, 4, ox + 63, 57), TIMBER[3])
        fill(im, (ox + 63, 4, ox + 63, 57), TIMBER[4])
    _VIEW.append(im)
    return im


def keep_window(n):
    """The builder of pane `n` (1..3) of the lookout's window wall."""
    def build():
        return keep_view().crop(((n - 1) * 64, 0, n * 64, 64))
    return build


SPRITES = {
    'biwa-hikone-keep_0_0': hikone_keep,
    'biwa-torii_0_0': torii,
    'biwa-tunnel_0_0': tunnel,
    'biwa-monkey_0_0': monkey,
    'biwa-cycle-sign_0_0': cycle_sign,
    'biwa-paddy_0_0': paddy,
    'biwa-station-sign_0_0': station_sign,
    'biwa-fingerpost_0_0': fingerpost,
    'biwa-keep-in-wall_0_0': keep_wall,
    'biwa-keep-in-wall-loophole_0_0': keep_loophole,
    'biwa-keep-in-wall-beam_0_0': keep_beam,
    'biwa-keep-in-stair-up_0_0': keep_stair_up,
    'biwa-keep-in-edge_0_0': keep_edge,
    'biwa-keep-in-stair-down_0_0': keep_stair_down,
    'biwa-keep-in-armour_0_0': keep_armour,
    'biwa-keep-in-banner_0_0': keep_banner,
    'biwa-keep-in-window-1_0_0': keep_window(1),
    'biwa-keep-in-window-2_0_0': keep_window(2),
    'biwa-keep-in-window-3_0_0': keep_window(3),
}
# worth looking up at (config game.lookUp.sprites: family -> 0 for a one-sprite landmark)
LOOK_UP = {'biwa-hikone-keep': 0}


def main():
    built = {}
    for key, fn in SPRITES.items():
        im = hl.double(fn())
        im.save(f'assets/sprites/{key}.png')
        built[key] = im
        print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')
    art_register.register(built)
    cfg = json.load(open('config.json'))
    looks = cfg['game'].setdefault('lookUp', {}).setdefault('sprites', {})
    if any(looks.get(k) != v for k, v in LOOK_UP.items()):
        looks.update(LOOK_UP)
        open('config.json', 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        hl.sheet(list(built.values()), out, width=1400)
        print('preview ->', out)


if __name__ == '__main__':
    main()
