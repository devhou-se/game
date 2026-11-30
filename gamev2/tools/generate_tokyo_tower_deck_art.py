#!/usr/bin/env python3
"""generate_tokyo_tower_deck_art.py — the Main Deck up Tokyo Tower, the view its
lift shows on the way up, and the door in the tower's waist (issue #500).

In the manner of tools/generate_tsutenkaku_deck_art.py and under its rules: the
wheel's sizes and fade() (tools/generate_wheel_art.py), the view helpers
(block, tree, lamp, car, person), panes, lift sign, cut, picture,
register_pictures and preview sheet of tools/generate_tower_deck_art.py;
shaded pixel art drawn at half size and pixel-doubled, every scatter seeded,
nothing lettered, so a re-run is identical on any machine.

THE HOUSE LOOK (docs/generators-and-checks.md). GuttyKreum sheet colours only:
every colour is a named sheet hex and anything worked out goes through tint().
Drawn with rectangles, level and upright lines and points only (and the tower
tool's oval() and slant(), which are those). The `rnd` calls and everything
drawn on the lights picture keep their number, order and place: Glows.js
lights the panes where the lights picture is lit.

ONE VIEW, LOOKING NORTH UP THE TOWER'S AXIS. Three canvases as wide as the
deck's wall (288 px as drawn, nine cells; the wheel's VW) and as tall as the
wheel's:
  far      the sky, the pale hills and the plain out to them, Mount Fuji left
           of the axis (a liberty: it is west, not north). Opaque.
  near     at the bottom Shiba Park at your feet (gravel, the round plaza's
           green, trees, a pagoda's roofs, people, the tower's own legs running
           out of frame); then the avenue with its crossing and cars; then
           roofs, street after street, the street on the axis narrowing away;
           then the Imperial Palace across its moat, the bridge on the axis,
           the hall's wide roof among pines, Tokyo Station's red brick front
           to the right of it; on the skyline Shinjuku's towers to the left
           and the Skytree to the right. Transparent above its skyline (row
           SKYLINE) but for what stands over it. The palace is drawn higher
           than the street in front of the tower would put it, so that the
           deck's panes (rows PANE_BAND.. of the canvas) take it in.
  lights   the lit pixels of `near` and nothing else: windows, lamps, cars,
           the Skytree.
The lift's ride (src/ViewRide.js, RIDES['tokyo-tower']) shows the middle 192
columns of each as it rises; the deck's three panes are the whole width as the
lift shows it at the top (PANE_BAND), so what you rode up to is what the
windows show. The room is `daylight`: the panes are drawn by day, once.

Pictures (whole images, centred, no tile name; saved pixel-doubled):
  view-tokyo-tower-far / -near / -lights   576x480, 576x800, 576x800
  (the ride's frame is the Fukuoka lift's own, view-lift)

Sprites:
  tokyo-tower-in-window-1 .. 3   3x5 a pane of the deck's back wall (bump one)
  tokyo-tower-in-sign            1x2 the sign by the lift, on both floors (bump it)
  tokyo-tower-in-shrine          1x2 Tower Daijingu, the deck's little shrine (bump it)
  tokyo-tower-in-skywalk         2x1 the window in the floor (bump it)
  tokyo-tower-entrance           2x1 Foot Town's doors as they show in the tower's
                                 waist, opaque, laid on Park's Collidables over
                                 the tower with a depthBias (see main)
The lobby's lift and its wall of souvenirs, tokyo-tower-in-lift and
tokyo-tower-in-wall-gifts, are tools/generate_house_art.py's.

Run from gamev2/:  python3 tools/generate_tokyo_tower_deck_art.py [--preview out.png]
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
    LIT, LIT_HI, LIT_COOL, LIT_RED, PATH, PATH_DK, KERB, WALK, PAINT, GRASS, GRASS_HI, GRASS_DK, LEAF, SLATE, SLATE_HI, SLATE_DK,
    SAND, SAND_HI, SAND_DK, CARPET, CARPET_DK,
    tint, speck, oval, slant, sky, cloud, water, block, tree, lamp, car, person, cut, picture, register_pictures, night, framed, sheet,
    pane, lift_sign, lift_frame, LIFT_WIN, PANE_BAND,
)
from generate_wheel_art import fade, VW, NEAR_H, FAR_H, HORIZON, SKYLINE, HILL, HILL_HI, PLAIN, GROUND, PAVING, SHIRTS, CANAL_FAR

AXIS = 144                  # the avenue north from the tower: the canvas's middle column
FUJI = (112, HORIZON - 44)   # Mount Fuji's peak, left of the axis
SKYTREE = 218               # the Skytree's column, right of the axis
GARDEN = (138, 163)         # the palace's grounds behind its wall: pines, the hall
WALL = (164, 169)           # the palace's white wall: its dark coping, then its face
MOAT = (171, 178)           # the moat's water
BANK = 180                  # the outer bank's last row
STATION = (204, 286, 162)   # Tokyo Station's front: its columns, its feet
AVENUE = (304, 322)         # the avenue's road; its pavements either side
PARK = 330                  # Shiba Park from here down
PINES = [LEAF[3], LEAF[3], LEAF[4], LEAF[4], LEAF[5]]   # a pine's crown, darker than a park tree's


def street_half(y):
    """Half the width of the street north up the axis at row y: it narrows to the palace bridge."""
    return 3 + round(11 * (y - BANK) / (AVENUE[0] - BANK))


# ---- far: the sky, the hills, Fuji, the plain --------------------------------------------------------------
def fuji(d):
    """A broad cone of level lines rising over the hills, its top third under snow with a ragged lower edge;
    lit down its left side."""
    px, py = FUJI
    for y in range(py, HORIZON - 3):
        k = y - py
        half = 1 + k * 11 // 10 + k * k // 60
        d.line([px - half, y, px + half, y], fill=HILL)
        d.point((px - half, y), fill=HILL_HI)
    for x in range(px - 24, px + 25):
        k = abs(x - px)
        snow = py + 13 + speck(x, 0, 5) % 5 - (2 if k < 3 else 0)
        for y in range(py, snow):
            kk = y - py
            half = 1 + kk * 11 // 10 + kk * kk // 60
            if abs(x - px) <= half:
                d.point((x, y), fill=WHITE if x <= px + kk // 4 else HAZE)


def far_layer():
    rnd = random.Random(50001)
    im, d = new(VW, FAR_H)
    sky(d, VW, 0, HORIZON)
    for x, y, w in ((150, 26, 48), (214, 44, 36), (8, 40, 30), (250, 20, 28), (176, 64, 22), (196, 56, 18)):
        cloud(d, x, y, w)
    for x in range(VW):                                              # the hills the plain ends at
        top = max(HORIZON - 5 - round(4 * math.sin(x / 31 + 1) + 3 * math.sin(x / 13) + 2 * math.sin(x / 6 + 3)), HORIZON - 13)
        d.line([x, top, x, HORIZON], fill=HILL)
        d.point((x, top), fill=HILL_HI)
    fuji(d)
    fade(d, HORIZON + 1, FAR_H - 1, PLAIN)
    foot = HORIZON + 4
    while foot < FAR_H + 24:                                         # block after block, out to the hills
        t = min(1.0, (foot - HORIZON) / (FAR_H - HORIZON))
        x = -rnd.randrange(0, 6)
        while x < VW:
            w = rnd.randrange(4 + round(t * 7), 8 + round(t * 12))
            block(d, None, rnd, x, foot + rnd.randrange(0, 3), w, rnd.randrange(3 + round(t * 10), 7 + round(t * 20)), rnd.choice(WALLS),
                  roof=rnd.choice((1, 2, 2)), pitch=(3, 3), pane=(1, 1), haze=0.82 - 0.4 * t, ink=False)
            x += w + rnd.randrange(0, 3)
        foot += 5 + round(t * 12)
    return im


# ---- near: from the skyline down to the tower's feet --------------------------------------------------------
def skytree(d, dl, x, foot):
    """The Skytree on the skyline, small: a mast of upright lines tapering to its tip, two decks bulging off
    it, lit up it at night."""
    top = 12
    for y in range(top, foot + 1):
        half = (y - top) * 3 // (foot - top)
        d.line([x - half, y, x + half, y], fill=tint(STEEL_HI, HAZE, 0.3))
        d.point((x + half, y), fill=tint(STEEL, HAZE, 0.3))
    d.line([x, top - 8, x, top], fill=tint(STEEL, HAZE, 0.3))       # the aerial
    for y, half in ((46, 3), (60, 4)):                               # the two decks
        d.rectangle([x - half, y, x + half, y + 2], fill=tint(GLASS, HAZE, 0.3))
        d.line([x - half, y, x + half, y], fill=tint(STEEL_HI, HAZE, 0.2))
        dl.line([x - half + 1, y + 1, x + half - 1, y + 1], fill=LIT_COOL)
    for y in range(top + 2, foot, 7):
        dl.point((x, y), fill=LIT_COOL if y % 2 else LIT_HI)
    dl.point((x, top - 8), fill=LIT_RED)


def palace(d, dl, rnd):
    """The Imperial Palace across its moat: the grounds and their pines, the hall's wide roof on the axis,
    the white wall under its dark coping, the moat, the bridge on the axis."""
    fade(d, GARDEN[0], GARDEN[1], [tint(GRASS_DK, HAZE, 0.3), tint(GRASS, HAZE, 0.2)])
    # the hall: a white front under a wide roof, grey-green, its ridge lit
    hx0, hx1, hy = AXIS - 30, AXIS + 30, 156
    d.rectangle([hx0 + 4, hy, hx1 - 4, GARDEN[1] - 1], fill=tint(WHITE, HAZE, 0.2))
    for x in range(hx0 + 8, hx1 - 6, 6):
        d.line([x, hy + 1, x, GARDEN[1] - 2], fill=tint(SLATE_DK, HAZE, 0.2))
    d.rectangle([hx0, hy - 8, hx1, hy], fill=tint(SLATE, HAZE, 0.2))
    d.line([hx0 + 6, hy - 8, hx1 - 6, hy - 8], fill=tint(SLATE_HI, HAZE, 0.2))
    d.line([hx0, hy, hx1, hy], fill=tint(SLATE_DK, HAZE, 0.2))
    for x in range(hx0 + 2, hx1 - 1, 3):
        d.point((x, hy - 3), fill=tint(SLATE_DK, HAZE, 0.2))
    for x in range(hx0 + 10, hx1 - 9, 8):
        dl.point((x, hy + 4), fill=LIT)
    # pines either side of it, and down the grounds
    for x, y, r in ((22, 150, 4), (44, 160, 5), (70, 148, 4), (92, 161, 5), (200, 160, 5), (232, 150, 4), (258, 161, 5), (280, 148, 4),
                    (104, 152, 3), (186, 152, 3)):
        tree(d, x, y, r, ramp=PINES, ink=False)
    # Tokyo Station, right of the palace: a long low front of red brick, a small dome at either end
    sx0, sx1, sf = STATION
    d.rectangle([sx0, sf - 9, sx1, sf], fill=RED_DK)
    d.line([sx0, sf - 9, sx1, sf - 9], fill=RED)
    for y in range(sf - 7, sf, 3):
        d.line([sx0, y, sx1, y], fill=tint(RED_DK, INK, 0.2))
    for x in range(sx0 + 3, sx1 - 2, 4):
        d.rectangle([x, sf - 6, x + 1, sf - 4], fill=WHITE)
        if rnd.random() < 0.5:
            dl.rectangle([x, sf - 6, x + 1, sf - 4], fill=LIT)
    d.rectangle([sx0, sf - 11, sx1, sf - 10], fill=SLATE)
    for cx in (sx0 + 8, sx1 - 8):
        oval(d, cx - 6, sf - 20, cx + 6, sf - 8, SLATE_DK, top=True, hi=SLATE_HI)
        d.line([cx, sf - 21, cx, sf - 19], fill=STEEL_DK)
    # the wall: its dark coping, its white face
    d.rectangle([0, WALL[0], VW - 1, WALL[0] + 1], fill=SLATE_DK)
    d.line([0, WALL[0], VW - 1, WALL[0]], fill=SLATE)
    d.rectangle([0, WALL[0] + 2, VW - 1, WALL[1]], fill=tint(WHITE, HAZE, 0.15))
    d.line([0, WALL[1], VW - 1, WALL[1]], fill=KERB)
    # the moat between its stone banks, and the bridge that carries the axis over it
    d.line([0, MOAT[0] - 1, VW - 1, MOAT[0] - 1], fill=tint(KERB, INK, 0.2))
    water(d, rnd, VW, MOAT[0], MOAT[1], far=CANAL_FAR, near=SEA_DEEP, glints=0.03)
    d.rectangle([0, MOAT[1] + 1, VW - 1, BANK], fill=KERB)
    d.line([0, MOAT[1] + 1, VW - 1, MOAT[1] + 1], fill=tint(KERB, INK, 0.2))
    bw = street_half(BANK) + 2
    d.rectangle([AXIS - bw, MOAT[0] - 1, AXIS + bw, MOAT[1] + 1], fill=PAVE)
    for x in (AXIS - bw, AXIS + bw):
        d.line([x, MOAT[0] - 1, x, MOAT[1] + 1], fill=STEEL_DK)
        dl.point((x, MOAT[0] - 2), fill=LIT_HI)


def near_layers():
    """The near layer and its lights: (near, lights)."""
    rnd = random.Random(5000)
    im, d = new(VW, NEAR_H)
    li, dl = new(VW, NEAR_H)

    # ---- the skyline: Shinjuku's towers to the left, the Skytree to the right -------------------------------
    for x, w, h in ((6, 12, 62), (20, 10, 74), (33, 13, 54), (49, 9, 82), (61, 11, 66), (75, 10, 50)):
        block(d, dl, rnd, x, SKYLINE + 8, w, h, rgb('7994b3'), roof=2, pitch=(3, 3), pane=(1, 2), lit=0.5, haze=0.45, ink=False,
              glass=GLASS)
    skytree(d, dl, SKYTREE, SKYLINE + 6)

    # ---- the ground under the town, and the far roofs up to the palace ----------------------------------------
    fade(d, SKYLINE, GARDEN[0] - 1, GROUND[:2])
    for foot, hs, ws, haze in ((124, (5, 9), (6, 10), 0.55), (131, (6, 10), (7, 11), 0.5), (137, (6, 11), (8, 12), 0.45)):
        x = -rnd.randrange(0, 8)
        while x < VW:
            w = rnd.randrange(*ws)
            block(d, dl, rnd, x, foot + rnd.randrange(0, 2), w, rnd.randrange(*hs), rnd.choice(WALLS), roof=2, pitch=(3, 3), pane=(1, 1),
                  lit=0.4, haze=haze, ink=False)
            x += w + rnd.randrange(0, 3)

    palace(d, dl, rnd)

    # ---- the town between the palace and the avenue; the street up the axis ------------------------------------
    fade(d, BANK + 1, AVENUE[0] - 4, GROUND[1:])
    fade(d, BANK + 1, AVENUE[0] - 4, PAVING, span=lambda y: (AXIS - street_half(y), AXIS + street_half(y)))
    for y in range(BANK + 1, AVENUE[0] - 4):
        if y % 9 < 5:
            d.point((AXIS, y), fill=LINE)
    for y in range(BANK + 8, AVENUE[0] - 10, 11):                    # its lamps, either side
        hw = street_half(y)
        for x in (AXIS - hw + 1, AXIS + hw - 1):
            dl.point((x, y), fill=LIT_HI)
            dl.point((x, y + 1), fill=LIT + (130,))
    rows = [(196, (10, 16), (9, 14), 0.2), (214, (12, 20), (11, 17), 0.14), (236, (14, 24), (12, 20), 0.08),
            (262, (16, 28), (14, 24), 0.03), (294, (20, 34), (16, 28), 0.0)]
    for n, (foot, hs, ws, haze) in enumerate(rows):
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
            big = n >= 2
            block(d, dl, rnd, x, foot + rnd.randrange(0, 3), w, rnd.randrange(*hs), rnd.choice(WALLS), roof=rnd.choice((2, 3, 3, 4)) + (2 if big else 0),
                  pitch=(4, 4) if big else (3, 3), pane=(2, 2) if big else (1, 1), lit=0.42, haze=haze, ink=n >= 1)
            x += w + rnd.randrange(0, 3)
    for x, y, r in ((30, 230, 4), (250, 222, 4), (104, 256, 5), (190, 252, 5), (60, 286, 5), (226, 290, 5)):
        tree(d, x, y, r, ink=False)

    # ---- the avenue: a pavement either side, the road, its crossing on the axis, its cars ----------------------
    d.rectangle([0, AVENUE[0] - 3, VW - 1, AVENUE[0] - 1], fill=PAVE)
    d.line([0, AVENUE[0] - 3, VW - 1, AVENUE[0] - 3], fill=PAVE_HI)
    d.rectangle([0, AVENUE[0], VW - 1, AVENUE[1]], fill=ROAD)
    d.line([0, AVENUE[0], VW - 1, AVENUE[0]], fill=ROAD_DK)
    mid = (AVENUE[0] + AVENUE[1]) // 2
    for x in range(0, VW, 10):
        if abs(x - AXIS) > 14:
            d.line([x, mid, x + 5, mid], fill=LINE)
    for x in range(AXIS - 10, AXIS + 11, 3):                         # the zebra crossing, its stripes across the way
        d.line([x, AVENUE[0] + 1, x, AVENUE[1] - 1], fill=LINE)
    d.rectangle([0, AVENUE[1] + 1, VW - 1, PARK - 1], fill=PAVE)
    d.line([0, AVENUE[1] + 1, VW - 1, AVENUE[1] + 1], fill=PAVE_HI)
    for y in range(AVENUE[1] + 4, PARK, 3):
        d.line([0, y, VW - 1, y], fill=PAVE_DK)
    for x, y, w, body, east in ((40, AVENUE[0] + 3, 12, PAINT['white'], True), (204, AVENUE[0] + 3, 12, PAINT['red'], True),
                                (100, AVENUE[1] - 8, 14, PAINT['blue'], False)):
        car(d, dl, x, y, w, body, east)
    for x in (16, 76, 212, 272):
        lamp(d, dl, x, AVENUE[1] + 4, 10)

    # ---- Shiba Park at your feet: gravel, the round plaza's green border, trees, a pagoda, people --------------
    d.rectangle([0, PARK, VW - 1, NEAR_H - 1], fill=PATH)
    for y in range(PARK, NEAR_H):
        for x in range(0, VW):
            if speck(x, y, 9) < 12:
                d.point((x, y), fill=PATH_DK)
    d.line([0, PARK, VW - 1, PARK], fill=KERB)
    oval(d, AXIS - 86, 352, AXIS + 86, 448, GRASS, hi=GRASS_HI, dk=GRASS_DK)    # the plaza's green ring
    oval(d, AXIS - 66, 364, AXIS + 66, 436, PATH)
    for y in range(366, NEAR_H):
        for x in range(AXIS - 60, AXIS + 61):
            if speck(x, y, 11) < 10 and im.getpixel((x, y))[:3] == PATH:
                d.point((x, y), fill=PATH_DK)
    for i in range(5):                                               # a five-tier pagoda, small, at the right
        w = 22 - 3 * i
        y = 372 - 8 * i
        d.rectangle([262 - w // 2, y - 3, 262 + w // 2, y], fill=RED_DK, outline=INK)
        d.line([262 - w // 2 + 1, y - 2, 262 + w // 2 - 1, y - 2], fill=RED)
        d.rectangle([262 - w // 2 + 3, y + 1, 262 + w // 2 - 3, y + 4], fill=WHITE)
    d.line([262, 334, 262, 337], fill=BRASS)
    for x, y, r in ((14, 352, 7), (34, 344, 6), (8, 384, 8), (52, 360, 6), (236, 346, 6), (282, 360, 7), (216, 360, 5), (272, 396, 8)):
        tree(d, x, y, r)
    for i, (x, y) in enumerate(((96, 342), (118, 338), (170, 344), (190, 340), (130, 372), (160, 380), (110, 392), (178, 396),
                                (72, 376), (212, 384), (246, 394), (40, 396))):
        person(d, x, y, SHIRTS[i % 4], s=2 if y > 375 else 1)
    # the tower's own legs, running out of frame at the bottom: a red lattice beam with a white band
    for side in (-1, 1):
        x0 = AXIS + side * 104
        for i in range(7):
            slant(d, x0 - side * i, NEAR_H - 1, 42, RED if i in (1, 2) else RED_DK if i != 0 else INK, dx=side)
        for i in range(7):
            for k in range(14, 20):
                d.point((x0 - side * i + side * k, NEAR_H - 1 - k), fill=WHITE)
    return im, li


# ---- the deck's own pieces -----------------------------------------------------------------------------------
TIMBER, TIMBER_HI, TIMBER_DK = SAND, SAND_HI, SAND_DK                # the shrine's pale timber
ROOF, ROOF_HI, ROOF_DK = rgb('6c8e7f'), rgb('93c297'), rgb('506b6b')   # its grey-green roof


def shrine():
    """Tower Daijingu, 1x2, facing you: a steel-grey plinth in the lower cell with a slatted offering box on
    its front; on it a miniature shrine in pale timber under a grey-green roof with crossed finials, a straw
    rope with three white paper streamers across its front, a small vase either side."""
    im, d = new(C, 2 * C)
    oval(d, 1, 57, 30, 63, SHADE + (90,))                            # its shade on the carpet
    box(d, 3, 36, 28, 59, STEEL)                                     # the plinth
    d.line([4, 37, 27, 37], fill=STEEL_HI)
    d.line([4, 37, 4, 58], fill=STEEL_HI)
    d.line([27, 38, 27, 58], fill=STEEL_DK)
    box(d, 8, 46, 23, 56, TIMBER_DK)                                 # the offering box, slatted
    for x in range(10, 22, 3):
        d.line([x, 47, x, 49], fill=INK)
    d.line([9, 47, 22, 47], fill=TIMBER)
    box(d, 8, 21, 23, 36, TIMBER)                                    # the shrine: its body
    d.line([9, 22, 22, 22], fill=TIMBER_HI)
    d.line([9, 22, 9, 35], fill=TIMBER_HI)
    box(d, 12, 25, 19, 35, TIMBER_DK)                                # its doors
    d.line([15, 26, 15, 34], fill=INK)
    d.point((14, 30), fill=BRASS)
    d.point((16, 30), fill=BRASS)
    for i in range(6):                                               # the roof, wider at its eaves
        d.line([10 - i, 14 + i, 21 + i, 14 + i], fill=ROOF_HI if i < 2 else ROOF if i < 5 else ROOF_DK)
    d.line([4, 20, 27, 20], fill=INK)
    d.line([10, 13, 21, 13], fill=INK)
    for k in range(5):                                               # the crossed finials at each end
        d.point((10 - k // 2 + k, 12 - k), fill=TIMBER_DK)
        d.point((21 + k // 2 - k, 12 - k), fill=TIMBER_DK)
    d.line([7, 23, 24, 23], fill=BRASS_DK)                           # the straw rope, and its three streamers
    d.line([7, 24, 24, 24], fill=BRASS)
    for x in (9, 15, 21):
        d.line([x, 25, x, 28], fill=WHITE)
        d.point((x + 1, 26), fill=WHITE)
        d.point((x + 1, 28), fill=WHITE)
    for x in (4, 25):                                                # the vases, a sprig of green in each
        box(d, x, 31, x + 2, 36, GLASS)
        d.line([x + 1, 28, x + 1, 30], fill=LEAF[3])
        d.point((x, 28), fill=LEAF[2])
        d.point((x + 2, 29), fill=LEAF[2])
    return im


def skywalk():
    """The window in the floor, 2x1: a steel frame set in the carpet with a short brass post at each corner and
    a rail between them, glass inside, and straight down through it the tower's red lattice crossing on the
    diagonal, far below it the park's gravel and three small tree crowns; one slanted glare."""
    im, d = new(2 * C, C)
    d.rectangle([3, 4, 60, 29], fill=PATH)                           # the park, a long way down
    for y in range(4, 30):
        for x in range(3, 61):
            if speck(x, y, 3) < 14:
                d.point((x, y), fill=PATH_DK)
    for x, y in ((14, 12), (44, 22), (52, 9)):
        oval(d, x - 3, y - 3, x + 3, y + 3, LEAF[3], hi=LEAF[2], dk=LEAF[4])
    for x0 in (8, 30):                                               # the lattice, crossing on the diagonal
        slant(d, x0, 29, 26, RED, dx=1)
        slant(d, x0 + 1, 29, 26, RED_DK, dx=1)
    for x0 in (56, 34):
        slant(d, x0, 29, 26, RED, dx=-1)
        slant(d, x0 - 1, 29, 26, RED_DK, dx=-1)
    for x0 in (20, 46):                                              # the light on the glass
        slant(d, x0, 26, 18, tint(PATH, WHITE, 0.6))
    bar(d, 0, 1, 63, 3, STEEL, STEEL_HI, STEEL_DK)                   # the frame round it
    bar(d, 0, 29, 63, 31, STEEL, STEEL_HI, STEEL_DK)
    post(d, 0, 1, 2, 31, STEEL, STEEL_HI, STEEL_DK)
    post(d, 61, 1, 63, 31, STEEL, STEEL_HI, STEEL_DK)
    d.line([3, 0, 60, 0], fill=BRASS)                                # the rail between the posts
    for x in (0, 60):                                                # a brass post at each corner
        box(d, x, 0, x + 3, 3, BRASS)
        d.point((x + 1, 1), fill=BRASS_HI)
        box(d, x, 27, x + 3, 30, BRASS)
        d.point((x + 1, 28), fill=BRASS_HI)
    return im


def entrance():
    """Foot Town's doors as they show in the tower's waist, 2x1, opaque all over: a canopy in the tower's red
    with a row of bulbs, then the doorway: dark glass, the two glass leaves open against steel posts, the
    hall's lit floor between them, a steel threshold."""
    im, d = new(2 * C, C)
    d.rectangle([0, 0, 63, 31], fill=GLASS_DK)
    bar(d, 0, 0, 63, 8, RED, RED_HI, RED_DK)                         # the canopy
    for x in range(4, 61, 6):
        d.rectangle([x, 4, x + 1, 5], fill=GLOW_HI)
    d.rectangle([10, 9, 53, 28], fill=PATH)                          # the hall's floor, lit, seen through it
    for y in range(11, 28, 4):
        d.line([10, y, 53, y], fill=PATH_DK)
    d.rectangle([16, 9, 47, 23], fill=GLOW_HI)                       # the light on it, warm
    d.rectangle([20, 9, 43, 16], fill=WHITE)
    for x0, x1 in ((4, 9), (54, 59)):                                # the two glass leaves, open against the sides
        box(d, x0, 9, x1, 28, GLASS)
        d.line([x0 + 1, 10, x0 + 1, 27], fill=GLASS_HI)
    post(d, 0, 9, 3, 31, STEEL, STEEL_HI, STEEL_DK)
    post(d, 60, 9, 63, 31, STEEL, STEEL_HI, STEEL_DK)
    bar(d, 4, 29, 59, 31, STEEL, STEEL_HI, STEEL_DK)                 # the threshold
    return im


def sprites(top):
    p = 'tokyo-tower-'
    out = {f'{p}in-window-{n}': pane(n, top) for n in range(1, 4)}
    out.update({f'{p}in-sign': lift_sign, f'{p}in-shrine': shrine, f'{p}in-skywalk': skywalk, f'{p}entrance': entrance})
    return out


def panorama():
    """(near, far, lights) and the view from the top that the panes are cut from."""
    near, lights = near_layers()
    far = far_layer()
    top = Image.new('RGBA', (VW, 5 * C))
    top.alpha_composite(cut(far, 0, VW, PANE_BAND, 5 * C))
    top.alpha_composite(cut(near, 0, VW, PANE_BAND, 5 * C))
    return near, far, lights, top


def main(argv):
    near, far, lights, top = panorama()
    # the entrance stands on Park's Collidables over the tower's waist: the tower sorts at its feet, two rows
    # below the door's (row 32: 320), the entrance at its own (row 30: 300). 300 + 25 draws it over the tower
    register(sprites(top), {'tokyo-tower-entrance': 25})
    pictures = {'view-tokyo-tower-far': far, 'view-tokyo-tower-near': near, 'view-tokyo-tower-lights': lights}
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
            wall.alpha_composite(built[f'tokyo-tower-in-window-{n}'], ((n - 1) * 3 * C, 0))
        glow = night(wall)
        glow.alpha_composite(cut(lights, 0, VW, PANE_BAND, 5 * C))
        ims += [im.resize((im.width * 2, im.height * 2), Image.NEAREST) for im in (wall, glow)]
        ims += [near, far, lights]
        ims += [im.resize((im.width * 4, im.height * 4), Image.NEAREST) for name, im in built.items() if 'window' not in name]
        sheet(ims, argv[argv.index('--preview') + 1], width=2000)


if __name__ == '__main__':
    main(sys.argv)
