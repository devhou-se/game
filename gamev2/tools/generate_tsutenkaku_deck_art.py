#!/usr/bin/env python3
"""generate_tsutenkaku_deck_art.py — the Golden Deck up Tsutenkaku in Osaka, and
the view its lift shows on the way up (issue #519).

In the manner of tools/generate_wheel_art.py, whose far layer, fade(), board()
and sizes it takes, and tools/generate_tower_deck_art.py, whose view helpers
(block, tree, lamp, car, person), panes, lift sign, cut, picture,
register_pictures and preview sheet it imports: shaded pixel art drawn at half
size and pixel-doubled, every scatter seeded, nothing lettered, so a re-run is
identical on any machine.

THE HOUSE LOOK (docs/generators-and-checks.md). GuttyKreum sheet colours only:
every colour is a named sheet hex and anything worked out goes through tint().
Drawn with rectangles, level and upright lines and points only (and the tower
tool's oval() and slant(), which are those). The `rnd` calls and everything
drawn on the lights picture keep their number, order and place: Glows.js
lights the panes where the lights picture is lit.

ONE VIEW, LOOKING NORTH UP THE TOWER'S AXIS. Three canvases as wide as the
deck's wall (288 px as drawn, nine cells; the wheel's VW) and as tall as the
wheel's:
  far      the wheel's far layer turned round: the same plain and hills, seen
           the other way. Opaque.
  near     at the bottom Shinsekai at your feet (its paving, the tower garden,
           a front either side with its board, paper lanterns, people); then
           the Shinsekai gate and the avenue with its crossing and cars; then
           roofs, street after street, the street on the axis narrowing away
           with its lamps, the canal across the town with the bridge on the
           axis, and on the skyline right of the axis the ferris wheel (the
           wheel's view has Tsutenkaku in it: this is the other way).
           Transparent above its skyline (row SKYLINE).
  lights   the lit pixels of `near` and nothing else: windows, lamps,
           lanterns, boards, cars, the wheel's rim.
The lift's ride (src/ViewRide.js, RIDES.tsutenkaku) shows the middle 192
columns of each as it rises; the deck's three panes are the whole width as the
lift shows it at the top (PANE_BAND), so what you rode up to is what the
windows show. The room is `daylight`: the panes are drawn by day, once.

Pictures (whole images, centred, no tile name; saved pixel-doubled):
  view-tsutenkaku-far / -near / -lights   576x480, 576x800, 576x800
  (the ride's frame is the Fukuoka lift's own, view-lift)

Sprites:
  tsutenkaku-in-window-1 .. 3   3x5 a pane of the deck's back wall (bump one)
  tsutenkaku-in-sign            1x2 the sign by the lift, on both floors (bump it)
  tsutenkaku-in-billiken        1x2 Billiken on his plinth, his feet out to be
                                rubbed (bump him)
  tsutenkaku-entrance           2x2 the lift hall's front, flat: it shows on the
                                street through the tower's archway, laid on
                                Over Floor by tools/generate_osaka.py
The lobby's lift itself, tsutenkaku-in-lift, is tools/generate_house_art.py's.

Run from gamev2/:  python3 tools/generate_tsutenkaku_deck_art.py [--preview out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames,
the pictures in spriteMetadata alone.
"""
import math
import random
import sys

from PIL import Image

from generate_pub_art import INK, WHITE, BRASS, BRASS_HI, BRASS_DK, STEEL, STEEL_HI, STEEL_DK, GLOW, GLOW_HI, SHADE, new, rgb, box, bar, post, register
from generate_tower_deck_art import (
    C, HAZE, SEA_DEEP, PAVE, PAVE_HI, PAVE_DK, ROAD, ROAD_DK, LINE, GLASS, GLASS_HI, GLASS_DK, WALLS, RED, RED_HI, RED_DK,
    LIT, LIT_HI, LIT_RED, PATH, PATH_DK, KERB, PAINT,
    tint, oval, slant, water, block, tree, lamp, car, person, cut, picture, register_pictures, night, framed, sheet,
    pane, lift_sign, lift_frame, LIFT_WIN, PANE_BAND,
)
from generate_wheel_art import (
    far_layer, fade, board, VW, NEAR_H, SKYLINE, YELLOW, CORAL, BLUE, MINT, PAPER, PINK, BOARDS, DARK_BOARD, GROUND, PAVING,
    SHIRTS, CANAL_FAR, CANAL_SHADE, WALK_JOINT,
)

AXIS = 144                  # the street north from the tower: the canvas's middle column
CANAL = (150, 156)          # the canal across the town: its water's rows
AVENUE = (304, 322)         # the avenue's road; its pavements either side
GATE = (300, 329)           # the Shinsekai gate: the beam's row and the posts' feet
FEET = 372                  # the feet of the fronts at the tower's foot
WHEEL_AT = (214, SKYLINE - 16, 13)   # the ferris wheel: its hub, its radius
WOOD, WOOD_HI, WOOD_DK = rgb('71412a'), rgb('85553e'), rgb('4d3326')


def street_half(y):
    """Half the width of the street north up the axis at row y: it narrows into the distance."""
    return 3 + round(11 * (y - SKYLINE) / (AVENUE[0] - SKYLINE))


def ferris_wheel(d, dl, cx, cy, r):
    """Osaka's wheel on the skyline, small: a red rim, four spokes, a hub, its gondolas, two legs. Its rim is lit at night."""
    for leg in (-1, 1):                                              # the legs, splayed to the ground
        for i in range(r + 4):
            d.point((cx + leg * (i // 3), cy + i), fill=RED_DK)
    for i in range(-r + 1, r):                                       # the spokes
        d.point((cx + i, cy), fill=RED_DK)
        d.point((cx, cy + i), fill=RED_DK)
    for s in (1, -1):
        slant(d, cx - s * (r - 4), cy + r - 4, 2 * r - 7, RED_DK, dx=s)
    rim = []
    for step in range(96):
        a = step * math.pi / 48
        for rr in (r, r - 1):
            rim.append((round(cx + rr * math.cos(a)), round(cy + rr * math.sin(a))))
    for i, p in enumerate(sorted(set(rim))):
        d.point(p, fill=RED_HI if p[1] < cy and p[0] < cx else RED)
        if i % 3 == 0:
            dl.point(p, fill=LIT_RED if i % 2 else LIT_HI)
    for k in range(8):                                               # the gondolas, hanging off the rim
        a = k * math.pi / 4
        gx, gy = round(cx + (r + 1) * math.cos(a)), round(cy + (r + 1) * math.sin(a))
        d.rectangle([gx - 1, gy, gx + 1, gy + 1], fill=PAINT['white'], outline=None)
        d.point((gx, gy + 1), fill=INK)
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=WHITE)
    d.point((cx, cy), fill=INK)


def lantern_post(d, dl, x, foot):
    """A paper-lantern post of Shinsekai's plaza: a timber post, a red lantern either side of its head."""
    d.line([x, foot - 9, x, foot], fill=WOOD_DK)
    d.line([x - 2, foot - 9, x + 2, foot - 9], fill=WOOD)
    for lx in (x - 2, x + 2):
        d.rectangle([lx - 1, foot - 8, lx, foot - 6], fill=RED)
        d.point((lx - 1, foot - 8), fill=RED_HI)
        dl.rectangle([lx - 1, foot - 8, lx, foot - 6], fill=LIT_HI)
    d.point((x, foot), fill=INK)


def near_layers():
    """The near layer and its lights: (near, lights)."""
    rnd = random.Random(5190)
    im, d = new(VW, NEAR_H)
    li, dl = new(VW, NEAR_H)

    # ---- the ground under the town: streets, paler the further off; the street up the axis ---
    fade(d, SKYLINE, AVENUE[0] - 4, GROUND)
    fade(d, SKYLINE, AVENUE[0] - 4, PAVING, span=lambda y: (AXIS - street_half(y), AXIS + street_half(y)))
    for y in range(SKYLINE, AVENUE[0] - 4):
        if y % 9 < 5:
            d.point((AXIS, y), fill=LINE)
    for y in range(SKYLINE + 12, AVENUE[0] - 10, 11):                # its lamps, either side
        hw = street_half(y)
        for x in (AXIS - hw + 1, AXIS + hw - 1):
            dl.point((x, y), fill=LIT_HI)
            dl.point((x, y + 1), fill=LIT + (130,))

    # ---- the ferris wheel, on the skyline right of the axis -----------------------------------
    ferris_wheel(d, dl, *WHEEL_AT)

    # ---- the roofs: back rows first, each row's feet lower, its blocks bigger and clearer ----
    # the canal crosses between the third and the fourth row: those behind it are drawn before it
    rows = [(125, (7, 13), (6, 10), 0.52), (136, (8, 15), (7, 11), 0.44), (147, (9, 16), (8, 12), 0.38),
            (170, (12, 21), (9, 15), 0.28), (190, (14, 25), (10, 17), 0.2), (213, (17, 30), (12, 20), 0.13),
            (240, (20, 36), (14, 23), 0.07), (270, (24, 40), (16, 26), 0.03), (296, (24, 40), (18, 28), 0.0)]

    def roofs(n, foot, hs, ws, haze):
        hw = street_half(foot) + 1
        x = -rnd.randrange(0, 8)
        while x < VW:
            w = rnd.randrange(*ws)
            if x < AXIS + hw and x + w > AXIS - hw:                  # the street is left clear
                if AXIS - hw - x >= ws[0]:
                    w = AXIS - hw - x
                else:
                    x = AXIS + hw
                    continue
            big = n >= 4
            block(d, dl, rnd, x, foot + rnd.randrange(0, 3), w, rnd.randrange(*hs), rnd.choice(WALLS), roof=rnd.choice((2, 3, 3, 4)) + (2 if big else 0),
                  pitch=(4, 4) if big else (3, 3), pane=(2, 2) if big else (1, 1), lit=0.42, haze=haze, ink=n >= 2)
            if big and rnd.random() < 0.3:                           # a sign down the side of one
                col = rnd.choice(BOARDS)
                sx, sy = x + w - 3, foot - rnd.randrange(12, 18)
                for t in (d, dl):
                    t.rectangle([sx, sy, sx + 1, sy + 8], fill=col)
            x += w + rnd.randrange(0, 3)

    for n, row in enumerate(rows[:3]):
        roofs(n, *row)

    # ---- the canal across the town, and the bridge that carries the street over it ----------
    d.line([0, CANAL[0] - 1, VW - 1, CANAL[0] - 1], fill=tint(KERB, HAZE, 0.3))
    water(d, rnd, VW, CANAL[0], CANAL[1], far=CANAL_FAR, near=SEA_DEEP, glints=0.03)
    d.line([0, CANAL[0], VW - 1, CANAL[0]], fill=CANAL_SHADE)
    d.line([0, CANAL[1] + 1, VW - 1, CANAL[1] + 1], fill=tint(KERB, HAZE, 0.2))
    hw = street_half(CANAL[1]) + 2
    d.rectangle([AXIS - hw, CANAL[0] - 1, AXIS + hw, CANAL[1] + 1], fill=tint(PAVE, HAZE, 0.3))
    for x in (AXIS - hw, AXIS + hw):
        d.line([x, CANAL[0] - 1, x, CANAL[1] + 1], fill=tint(STEEL_DK, HAZE, 0.2))
        dl.point((x, CANAL[0] - 2), fill=LIT_HI)
    for i in range(VW // 12):                                        # what the windows throw on the water
        x = rnd.randrange(VW)
        if abs(x - AXIS) > hw + 2:
            dl.line([x, CANAL[0] + 2 + i % 4, x + rnd.randrange(2, 6), CANAL[0] + 2 + i % 4], fill=LIT + (120,))

    for n, row in enumerate(rows[3:], 3):
        roofs(n, *row)
    for x, y, r in ((34, 200, 4), (120, 226, 5), (238, 196, 4), (270, 250, 5), (182, 236, 4), (60, 178, 3)):
        tree(d, x, y, r, ink=False)

    # ---- the avenue: a pavement either side, the road, its crossing on the axis, its cars ------
    d.rectangle([0, AVENUE[0] - 3, VW - 1, AVENUE[0] - 1], fill=PAVE)
    d.line([0, AVENUE[0] - 3, VW - 1, AVENUE[0] - 3], fill=PAVE_HI)
    d.rectangle([0, AVENUE[0], VW - 1, AVENUE[1]], fill=ROAD)
    d.line([0, AVENUE[0], VW - 1, AVENUE[0]], fill=ROAD_DK)
    for x in range(0, VW, 10):
        if abs(x - AXIS) > 14:
            d.line([x, (AVENUE[0] + AVENUE[1]) // 2, x + 5, (AVENUE[0] + AVENUE[1]) // 2], fill=LINE)
    for y in range(AVENUE[0] + 2, AVENUE[1] - 1, 3):                 # the zebra crossing
        d.line([AXIS - 10, y, AXIS + 10, y], fill=LINE)
    d.rectangle([0, AVENUE[1] + 1, VW - 1, GATE[1]], fill=PAVE)
    d.line([0, AVENUE[1] + 1, VW - 1, AVENUE[1] + 1], fill=PAVE_HI)
    for y in range(AVENUE[1] + 4, GATE[1], 3):
        d.line([0, y, VW - 1, y], fill=PAVE_DK)
    for x, y, w, body, east in ((30, AVENUE[0] + 3, 12, PAINT['white'], True), (196, AVENUE[0] + 3, 12, PAINT['red'], True),
                                (92, AVENUE[1] - 8, 14, PAINT['blue'], False)):
        car(d, dl, x, y, w, body, east)
    for x in (12, 70, 214, 270):
        lamp(d, dl, x, AVENUE[1] + 4, 10)

    # ---- the Shinsekai gate across the street: two mint posts, a cream beam hung with red discs ----
    gx0, gx1 = AXIS - 22, AXIS + 22
    for x in (gx0, gx1 - 2):
        post(d, x, GATE[0], x + 2, GATE[1], MINT, PAINT['white'], PAINT['green'])
    bar(d, gx0 - 6, GATE[0] - 4, gx1 + 6, GATE[0] + 1, PATH, WHITE, PATH_DK)
    for x in range(gx0 - 2, gx1 + 3, 6):
        d.rectangle([x, GATE[0] + 2, x + 2, GATE[0] + 4], fill=RED)
        d.point((x, GATE[0] + 2), fill=RED_HI)
        dl.rectangle([x, GATE[0] + 2, x + 2, GATE[0] + 4], fill=LIT_RED)

    # ---- Shinsekai at your feet: the retro paving, laid as brick in two pinks -----------------
    d.rectangle([0, GATE[1] + 1, VW - 1, NEAR_H - 1], fill=PATH)
    for y in range(GATE[1] + 1, NEAR_H, 4):
        d.line([0, y, VW - 1, y], fill=WALK_JOINT)
        for x in range((y // 4 % 2) * 4, VW, 8):
            d.line([x, y + 1, x, y + 3], fill=WALK_JOINT)
            d.rectangle([x + 1, y + 1, x + 3, y + 3], fill=PATH_DK if (x // 8 + y // 4) % 3 == 0 else PATH)

    # ---- a front either side of the street, each with its board and its awning ---------------
    fronts = [(2, 46, 34, WALLS[2], 'octopus', PAPER, CORAL), (52, 40, 30, WALLS[4], 'star', DARK_BOARD, YELLOW),
              (196, 40, 32, WALLS[1], 'fish', BLUE, PAPER), (240, 46, 36, WALLS[6], 'rings', YELLOW, CORAL)]
    for i, (x, w, h, wall, kind, ground, ink) in enumerate(fronts):
        block(d, dl, rnd, x, FEET, w, h, wall, roof=6, pitch=(6, 7), pane=(3, 3), lit=0.55)
        bw, bh = min(w - 8, 26), 13
        bx, by = x + (w - bw) // 2, FEET - h + 4
        board(d, dl, bx, by, bw, bh, ground, kind, ink)
        awn = BOARDS[(i * 2 + 1) % len(BOARDS)]
        d.rectangle([x + 2, FEET - 9, x + w - 3, FEET - 1], fill=GLASS_DK)
        dl.rectangle([x + 3, FEET - 6, x + w - 4, FEET - 2], fill=LIT)
        d.rectangle([x + 1, FEET - 12, x + w - 2, FEET - 9], fill=awn, outline=INK)
        for sx in range(x + 3, x + w - 3, 4):
            d.line([sx, FEET - 11, sx, FEET - 10], fill=WHITE)

    # ---- the tower garden at its foot, the lanterns, who is out -------------------------------
    for x, y, r in ((104, 399, 7), (124, 396, 6), (144, 399, 8), (164, 396, 6), (184, 399, 7)):
        tree(d, x, y, r)
    for x in (98, 190, 40, 250):
        lantern_post(d, dl, x, FEET + 8 if x in (98, 190) else NEAR_H - 6)
    for i, (x, y) in enumerate(((110, 352), (132, 346), (152, 358), (170, 340), (124, 372), (160, 376),
                                (20, 384), (64, 390), (88, 380), (206, 386), (232, 392), (276, 384))):
        person(d, x, y, SHIRTS[i % 4], s=2 if y > 375 else 1)
    return im, li


# ---- the deck's own pieces -----------------------------------------------------------------------
def billiken():
    """Billiken on his plinth, 1x2, facing you: the seated gold figure (a pointed tuft, slanted eyes, a wide
    grin, arms at his sides) on a dark timber plinth with a brass plate, his bare soles out over its edge."""
    im, d = new(C, 2 * C)
    oval(d, 2, 57, 29, 63, SHADE + (90,))                            # his shade on the carpet
    box(d, 4, 40, 27, 59, WOOD)                                      # the plinth
    d.line([5, 41, 26, 41], fill=WOOD_HI)
    d.line([5, 41, 5, 58], fill=WOOD_HI)
    d.line([26, 42, 26, 58], fill=WOOD_DK)
    d.line([5, 58, 25, 58], fill=WOOD_DK)
    box(d, 10, 47, 21, 52, BRASS)                                    # its plate (nothing on it)
    d.line([11, 48, 20, 48], fill=BRASS_HI)
    # him: the belly and the legs folded under it, lit from the upper left; his arms down his sides
    oval(d, 6, 20, 25, 40, BRASS, outline=INK, hi=BRASS_HI, dk=BRASS_DK)
    for x in (10, 21):
        d.line([x, 25, x, 34], fill=INK)
    for x in (8, 23):                                                # his hands, on his knees
        d.rectangle([x, 35, x + 1, 36], fill=BRASS_HI if x < 20 else BRASS)
    d.point((15, 31), fill=BRASS_DK)                                 # his navel
    # his feet, soles out to you over the plinth's edge: rubbed pale
    for x0 in (9, 18):
        box(d, x0, 38, x0 + 4, 44, GLOW_HI)
        d.line([x0 + 1, 39, x0 + 3, 39], fill=WHITE)
        d.point((x0 + 2, 43), fill=BRASS)
    # the head: a broad face, the pointed tuft on top
    oval(d, 7, 6, 24, 22, BRASS, outline=INK, hi=BRASS_HI, dk=BRASS_DK)
    for i in range(6):
        half = i // 2
        d.line([15 - half, i + 1, 16 + half, i + 1], fill=BRASS_HI if i < 3 else BRASS)
        d.point((15 - half - 1, i + 1), fill=INK)
        d.point((16 + half + 1, i + 1), fill=INK)
    d.line([15, 0, 16, 0], fill=INK)
    for x, y in ((11, 12), (12, 13), (13, 13), (18, 13), (19, 13), (20, 12)):     # the eyes, slanted up and out
        d.point((x, y), fill=INK)
    d.line([11, 16, 20, 16], fill=INK)                               # the grin: wide, up at its ends
    d.point((10, 15), fill=INK)
    d.point((21, 15), fill=INK)
    d.line([12, 17, 19, 17], fill=RED_DK)
    d.line([13, 18, 18, 18], fill=INK)
    return im


def entrance():
    """The lift hall's front, 2x2, flat: what shows through the tower's archway. The lower row is the doorway
    (the two door cells): a steel threshold, the glass leaves open, warm light on the floor between them. Above
    it a fascia in the tower's red with a gold arrow up and a row of bulbs, dark glass over that. The arch's
    curve hides the top corners: what matters is in the middle 48 columns."""
    im, d = new(2 * C, 2 * C)
    d.rectangle([0, 0, 63, 63], fill=GLASS_DK)                       # the hall's glass front
    for x in (8, 31, 55):
        d.line([x, 0, x, 20], fill=STEEL_DK)
    slant(d, 14, 18, 12, GLASS)
    slant(d, 38, 18, 9, GLASS)
    bar(d, 0, 21, 63, 33, RED, RED_HI, RED_DK)                       # the fascia
    for i in range(5):                                               # the arrow up, in gold
        d.line([31 - i, 23 + i, 32 + i, 23 + i], fill=BRASS_HI if i < 2 else BRASS)
    d.rectangle([30, 28, 33, 31], fill=BRASS)
    for x in range(4, 61, 6):                                        # its bulbs
        if not 22 < x < 42:
            d.rectangle([x, 26, x + 1, 27], fill=GLOW_HI)
    d.rectangle([0, 34, 63, 63], fill=GLASS_DK)                      # the doorway
    d.rectangle([10, 34, 53, 57], fill=PATH)                         # the hall's floor, lit, seen through it
    for y in range(36, 57, 4):
        d.line([10, y, 53, y], fill=PATH_DK)
    d.rectangle([16, 34, 47, 52], fill=GLOW_HI)                      # the light on it, warm
    d.rectangle([20, 34, 43, 46], fill=WHITE)
    for x0, x1 in ((4, 9), (54, 59)):                                # the two glass leaves, open against the sides
        box(d, x0, 34, x1, 57, GLASS)
        d.line([x0 + 1, 35, x0 + 1, 56], fill=GLASS_HI)
    post(d, 0, 34, 3, 63, STEEL, STEEL_HI, STEEL_DK)
    post(d, 60, 34, 63, 63, STEEL, STEEL_HI, STEEL_DK)
    bar(d, 4, 58, 59, 63, STEEL, STEEL_HI, STEEL_DK)                 # the threshold
    return im


def sprites(top):
    p = 'tsutenkaku-'
    out = {f'{p}in-window-{n}': pane(n, top) for n in range(1, 4)}
    out.update({f'{p}in-sign': lift_sign, f'{p}in-billiken': billiken, f'{p}entrance': entrance})
    return out


def panorama():
    """(near, far, lights) and the view from the top that the panes are cut from."""
    near, lights = near_layers()
    far = far_layer().transpose(Image.FLIP_LEFT_RIGHT)
    top = Image.new('RGBA', (VW, 5 * C))
    top.alpha_composite(cut(far, 0, VW, PANE_BAND, 5 * C))
    top.alpha_composite(cut(near, 0, VW, PANE_BAND, 5 * C))
    return near, far, lights, top


def main(argv):
    near, far, lights, top = panorama()
    register(sprites(top))
    pictures = {'view-tsutenkaku-far': far, 'view-tsutenkaku-near': near, 'view-tsutenkaku-lights': lights}
    for key, im in pictures.items():
        picture(key, im)
    register_pictures(pictures)

    if '--preview' in argv:
        # the ride as ViewRide draws it, at the foot, half way and the top, by day and by night; then the
        # wall of panes by day and night, the canvases, and the pieces
        frame = lift_frame()
        day, dark = [far, near], [night(far), night(near), lights]
        ims = [framed(frame, LIFT_WIN, layers, h) for layers in (day, dark) for h in (0, 0.5, 1)]
        built = {name: fn() for name, fn in sprites(top).items()}
        wall = Image.new('RGBA', (VW, 5 * C))
        for n in range(1, 4):
            wall.alpha_composite(built[f'tsutenkaku-in-window-{n}'], ((n - 1) * 3 * C, 0))
        glow = night(wall)
        glow.alpha_composite(cut(lights, 0, VW, PANE_BAND, 5 * C))
        ims += [im.resize((im.width * 2, im.height * 2), Image.NEAREST) for im in (wall, glow)]
        ims += [near, far, lights]
        ims += [im.resize((im.width * 4, im.height * 4), Image.NEAREST) for name, im in built.items() if 'window' not in name]
        sheet(ims, argv[argv.index('--preview') + 1], width=2000)


if __name__ == '__main__':
    main(sys.argv)
