#!/usr/bin/env python3
"""generate_sendai_art.py — draw the Sendai sprites (issue #66).

No asset pack has Sendai, Matsushima or the Nikka distillery, so they are
drawn here the way tools/generate_hokkaido.py draws Hokkaido: shaded pixel art
in the GuttyKreum palette, at half size and pixel-doubled, with a 1px ink
outline. Nothing here is a white line-art placeholder.

  sendai-masamune_0_0        3x4   Date Masamune on horseback, in bronze, on a
                                    tall stone plinth (the Aoba Castle statue)
  sendai-zuihoden_0_0        7x5   Zuihoden, his mausoleum: black lacquer walls,
                                    gold fittings, a band of painted brackets
                                    under a heavy tiled roof, on a stone base
  sendai-gate_0_0            4x3   a samurai gate: two posts under a hipped tiled
                                    roof seen from above, two cells of open
                                    gateway between them
  sendai-earthen-wall_0_0    1x2   an earthen wall under a tiled coping; tiles
                                    side by side into a run of any length
  sendai-pine_0_0            2x3   a Japanese black pine (cloud-pruned pads)
  sendai-cedar_0_0           2x4   a tall cedar, for Zuihoden's hillside
  sendai-maple_0_0           2x3   a maple in autumn colour (Sakunami, late October)
  sendai-stone-lantern_0_0   1x2   an ishidoro stone lantern
  sendai-pub_0_0             5x5   the British-style pub the baseball was watched
                                    in: red fascia, dark wood front, lit windows
  sendai-kiln_0_0            5x6   the distillery's red-brick kiln house with its
                                    pagoda-roofed kiln tower (Nikka Miyagikyo):
                                    dark tile roofs seen from above, dark arched
                                    glass, dim gold lamps, NIKKA on the board
  sendai-barrels_0_0         2x2   three whisky casks, stacked
  matsushima-islet_0_0       3x2   a grey-white faceted rock islet (the shore
                                    boulders' stone), undercut at the waterline,
                                    with a sea cave and ragged pines on top
  matsushima-islet-small_0_0 2x2   a small one with a single pine
  matsushima-ball-rock_0_0   2x2   "a rock with a ball on top" (post 487): a
                                    round boulder on a low crag
  matsushima-ferry_0_0       5x2   the two-deck sightseeing boat, moored, in the
                                    three-quarter view: awning and wheelhouse
                                    roof seen from above
  matsushima-pier_0_0        5x1   the timber pier it is moored at, boards and
                                    posts in plan (flat: Non-Collidables +
                                    depthBias, you walk ON it)
  pond-autotile_edge-w       1x1   the pond set's missing west bank (edge-e
                                    mirrored), so water can have a shore down
                                    its west side - the bay's

Masamune, the gate, the earthen wall, the kiln and the casks are in the house
look (#324), as the trees and the pub are; the wall's coping, plaster and
footing are also the courses generate_kansai_art.py draws Himeji's with.

Deterministic and idempotent: rewrites the PNGs in assets/sprites/ and
registers them in config.json spriteMetadata + tileNames. Needs Pillow.

Run from gamev2/ BEFORE make_prefabs.py / generate_sendai.py:
    python3 tools/generate_sendai_art.py [--preview out.png]
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

from generate_hokkaido import (C, CLEAR, rgb, canvas, outline, window,
                               INK, RED, RED_HI, RED_LO, CREAM,
                               WHITE, GLASS, GLASS_HI, WOOD, WOOD_LO, WOOD_DK,
                               STONE, STONE_LO, STONE_DK, GREEN, GREEN_LO, GREEN_HI, GOLD, AMBER)

LACQUER, LACQUER_HI, LACQUER_LO = rgb('23232e'), rgb('3b3d52'), rgb('15151c')
GOLD_HI, GOLD_LO = rgb('f0d98c'), rgb('8f7440')
SLATE, SLATE_HI, SLATE_LO = rgb('3f4c60'), rgb('62748c'), rgb('2a3344')
BRONZE, BRONZE_HI, BRONZE_LO = rgb('4f6359'), rgb('7d9584'), rgb('2f3d3a')
PINE, PINE_HI, PINE_LO, PINE_DK = rgb('3a6b55'), rgb('6aa56a'), rgb('2a4f47'), rgb('1c3636')
BARK, BARK_LO = rgb('7a5645'), rgb('513a33')
CEDAR, CEDAR_HI, CEDAR_LO = rgb('2f5a4c'), rgb('4f8468'), rgb('1f3f3c')
MAPLE, MAPLE_HI, MAPLE_LO, MAPLE_OR = rgb('cf5a45'), rgb('ee8a58'), rgb('9a3b33'), rgb('f0a84a')
ROCK, ROCK_HI, ROCK_LO, ROCK_DK = rgb('d9cfba'), rgb('f0e9d8'), rgb('b3a48c'), rgb('85776a')
BRICK, BRICK_HI, BRICK_LO = rgb('b55a40'), rgb('d07a5c'), rgb('8a4030')
HULL, HULL_LO = rgb('f4f6fa'), rgb('c4d0e2')
BLUE, BLUE_DK = rgb('4b6396'), rgb('2c3d6a')
PUB_GREEN, PUB_GREEN_HI, PUB_GREEN_LO = rgb('2f4a44'), rgb('46695c'), rgb('1e302f')
LIT, LIT_HI = rgb('f2c66a'), rgb('fbe6a4')

FONT = {     # 5x7 capitals, hand-set (no font file needed)
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'B': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
    'W': ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'],
    'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'I': ['.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'],
    'S': ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
    'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
    'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
    'N': ['#...#', '##..#', '#.#.#', '#.#.#', '#..##', '#...#', '#...#'],
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
}


def text(d, s, x, y, fill, gap=1):
    for ch in s:
        for gy, row in enumerate(FONT[ch]):
            for gx, c in enumerate(row):
                if c == '#':
                    d.point((x + gx, y + gy), fill=fill)
        x += 5 + gap
    return x


def text_width(s, gap=1):
    return len(s) * (5 + gap) - gap


def roof_rows(y0, y1, top, bottom):
    """Scanlines of a roof that widens from `top` (x0, x1) at y0 to `bottom` at y1."""
    out = []
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        out.append((y, round(top[0] + (bottom[0] - top[0]) * t), round(top[1] + (bottom[1] - top[1]) * t)))
    return out


def blob(d, cx, cy, rx, ry, base, hi, lo, seed=0):
    """A foliage pad: an ellipse lit from the upper left, with a dappled edge."""
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=base)
    d.ellipse([cx - rx + 1, cy - ry, cx + rx - 3, cy + ry - 3], fill=hi)
    d.ellipse([cx - rx + 3, cy - ry + 2, cx + rx - 1, cy + ry], fill=base)
    d.chord([cx - rx, cy - ry, cx + rx, cy + ry], 20, 160, fill=lo)
    for i in range(rx):
        px = cx - rx + 2 + (i * 5 + seed * 3) % max(1, 2 * rx - 3)
        py = cy - ry + 1 + (i * 7 + seed) % max(1, 2 * ry - 2)
        inside = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 < 0.8
        if inside:
            d.point((px, py), fill=hi if (i + seed) % 3 else lo)


# ------------------------------------------------------------------------------
def masamune():
    im, d = canvas(3, 4)                 # 96 x 128
    # ---- the plinth: cut stone, battered, a cap and a foot ----------------------
    for y in range(67, 124):
        w = 26 + (y - 66) * 6 // 60
        course = (y - 67) // 10
        for x in range(48 - w, 48 + w):
            if (y - 67) % 10 == 9 or (x + (7 if course % 2 else 0)) % 14 == 0:
                c = H_STONE_LO                                    # the joints, in running bond
            elif x < 48 - w + 2 or (y - 67) % 10 == 0:
                c = H_STONE_HI
            elif x > 47 + w - 7:
                c = H_STONE_LO                                    # the east face, in shade
            else:
                c = H_STONE
            d.point((x, y), fill=c)
        d.point((47 + w, y), fill=H_STONE_DK)
    d.rectangle([22, 67, 73, 68], fill=H_STONE_LO)                # the cap's shade
    d.rectangle([17, 60, 78, 66], fill=H_STONE); d.rectangle([17, 60, 78, 61], fill=H_STONE_HI)
    d.rectangle([73, 62, 78, 66], fill=H_STONE_LO); d.rectangle([17, 66, 78, 66], fill=H_STONE_DK)
    d.rectangle([14, 123, 81, 127], fill=H_STONE); d.rectangle([14, 123, 81, 123], fill=H_STONE_HI)
    d.rectangle([75, 124, 81, 127], fill=H_STONE_LO); d.rectangle([14, 127, 81, 127], fill=H_STONE_DK)
    d.rectangle([36, 88, 59, 102], fill=H_GREEN_LO)               # the bronze plaque
    d.rectangle([37, 89, 58, 101], fill=H_GREEN); d.rectangle([37, 89, 58, 89], fill=H_GREEN_HI)
    for y, x1 in ((92, 55), (95, 52), (98, 54)):
        d.rectangle([40, y, x1, y], fill=H_GOLD)
    # ---- the horse, facing right, a foreleg lifted -------------------------------
    B = H_GREEN_HI
    d.rectangle([24, 57, 72, 59], fill=B)                         # the bronze base
    oval(d, 47, 38, 18, 7, B)                                     # the barrel
    oval(d, 34, 37, 8, 8, B)                                      # the haunch
    oval(d, 60, 37, 7, 8, B)                                      # the shoulder
    for y in range(14, 37):                                       # the neck, arched
        d.rectangle([66 - (y - 14) * 9 // 16 if y < 30 else 57, y, 72 - max(0, y - 22) * 6 // 12, y], fill=B)
    for y, x0, x1 in ((12, 69, 70), (13, 69, 70), (12, 72, 72), (13, 72, 72), (14, 68, 73), (15, 67, 75),
                      (16, 67, 77), (17, 67, 78), (18, 67, 80), (19, 67, 81), (20, 67, 82), (21, 68, 83),
                      (22, 69, 84), (23, 77, 84), (24, 79, 84), (25, 80, 84), (26, 81, 83)):
        d.rectangle([x0, y, x1, y], fill=B)                       # the head, the ears
    cast(d, [(31, 43), (29, 49)], 5, B); cast(d, [(29, 49), (31, 55)], 3, B)      # the hind legs
    cast(d, [(38, 44), (40, 50)], 4, B); cast(d, [(40, 50), (39, 55)], 3, B)
    cast(d, [(59, 44), (59, 50)], 4, B); cast(d, [(59, 50), (60, 55)], 3, B)      # the standing foreleg
    cast(d, [(64, 42), (70, 44)], 4, B); cast(d, [(70, 44), (69, 50)], 3, B)      # the lifted one
    for x0, y in ((30, 55), (38, 55), (59, 55), (67, 50)):                        # the hooves
        d.rectangle([x0, y, x0 + 4, y + 1], fill=B)
    cast(d, [(27, 31), (23, 35)], 3, B); cast(d, [(23, 35), (21, 44)], 4, B); cast(d, [(21, 44), (22, 52)], 3, B)   # the tail
    modelled(im, (0, 0, 95, 59), B, H_GREEN_TOP, H_GREEN, H_GREEN_LO)
    for n in range(8):
        d.point((64 + n * 4 // 8, 30 - n * 2), fill=H_GREEN)      # the mane
        d.point((65 + n, 27 - n * 4 // 8), fill=H_GREEN_LO)       # the reins
    d.point((76, 18), fill=H_GREEN_LO); d.point((83, 24), fill=H_GREEN)            # the eye, the nostril
    for x, y in ((33, 36), (36, 39), (61, 35), (57, 39), (30, 46)):                # verdigris in the hollows
        d.point((x, y), fill=H_GREEN_TOP)
    # ---- the rider, cast apart and set on it: armour, the sword, the crescent helmet
    rider, rd = canvas(3, 4)
    for y, x0, x1 in ((6, 44, 50), (7, 43, 51), (8, 42, 52), (9, 41, 53), (10, 40, 54),      # the helmet, its neck guard
                      (11, 41, 50), (12, 42, 50), (13, 43, 50), (14, 45, 49), (15, 44, 50),  # the face, the collar
                      (16, 41, 53), (17, 39, 55), (18, 38, 56), (19, 38, 56), (20, 38, 56),  # shoulder guards
                      (21, 38, 56), (22, 39, 55), (23, 39, 52), (24, 39, 52), (25, 39, 52),
                      (26, 40, 52), (27, 43, 51), (28, 43, 51), (29, 42, 52), (30, 41, 53),  # the waist, the belt
                      (31, 40, 54), (32, 40, 54), (33, 40, 54), (34, 40, 54)):               # the skirt of the armour
        rd.rectangle([x0, y, x1, y], fill=B)
    cast(rd, [(50, 34), (52, 42)], 5, B)                          # his leg, the stirrup
    rd.rectangle([50, 43, 56, 45], fill=B)
    cast(rd, [(55, 22), (59, 27)], 3, B); cast(rd, [(59, 27), (64, 27)], 3, B)     # the arm to the reins
    cast(rd, [(39, 27), (30, 33)], 2, B)                          # the scabbard
    modelled(rider, (0, 0, 95, 59), B, H_GREEN_TOP, H_GREEN, H_GREEN_LO)
    for y in (20, 24):                                            # the lames of the armour
        rd.rectangle([43, y, 51, y], fill=H_GREEN)
    rd.rectangle([42, 29, 52, 29], fill=H_GREEN_LO)               # the belt
    for x in range(42, 54, 3):
        rd.rectangle([x, 31, x, 33], fill=H_GREEN)                # the skirt's plates
    rd.rectangle([45, 11, 49, 13], fill=H_GREEN_TOP); rd.point((48, 12), fill=H_GREEN_LO)   # the face, in the light
    px, rp = im.load(), rider.load()
    for y in range(60):                                           # a dark line where he covers the horse
        for x in range(96):
            if not rp[x, y][3] and px[x, y][3] and any(rp[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = H_GREEN_LO
    im.alpha_composite(rider)
    for y, crest in ((5, ((44, 50),)), (4, ((41, 43), (51, 53))), (3, ((39, 40), (54, 55))),
                     (2, ((37, 38), (56, 57))), (1, ((36, 37), (57, 58)))):
        for x0, x1 in crest:                                      # the crescent crest
            d.rectangle([x0, y, x1, y], fill=H_GOLD)
    d.point((36, 1), fill=H_GOLD_HI); d.point((39, 3), fill=H_GOLD_HI); d.rectangle([45, 5, 50, 5], fill=H_GOLD_LO)
    outline(im)
    return im


# ------------------------------------------------------------------------------
def zuihoden():
    im, d = canvas(7, 5)                 # 224 x 160
    cx = 112
    # ---- the stone base and the steps -----------------------------------------
    d.rectangle([10, 144, 213, 157], fill=STONE)
    d.line([(10, 144), (213, 144)], fill=WHITE)
    d.rectangle([10, 153, 213, 157], fill=STONE_LO)
    for x in range(22, 212, 16):
        d.line([(x, 146), (x, 152)], fill=STONE_LO)
    d.rectangle([92, 142, 131, 157], fill=STONE)
    for y in (145, 149, 153):
        d.line([(92, y), (131, y)], fill=STONE_LO)
    d.line([(92, 142), (131, 142)], fill=WHITE)

    # ---- the hall: black lacquer between gold-capped pillars -------------------
    d.rectangle([22, 96, 201, 143], fill=LACQUER)
    d.rectangle([22, 96, 201, 98], fill=LACQUER_HI)
    d.rectangle([22, 138, 201, 143], fill=LACQUER_LO)
    for x in (22, 52, 82, 136, 166, 196):                         # pillars
        d.rectangle([x, 96, x + 5, 143], fill=LACQUER_HI)
        d.line([(x + 5, 96), (x + 5, 143)], fill=LACQUER_LO)
        d.rectangle([x - 1, 96, x + 6, 99], fill=GOLD); d.line([(x - 1, 96), (x + 6, 96)], fill=GOLD_HI)
        d.rectangle([x - 1, 139, x + 6, 142], fill=GOLD); d.line([(x - 1, 142), (x + 6, 142)], fill=GOLD_LO)
    for x0 in (30, 60, 144, 174):                                 # panelled bays: gold-framed lattice
        d.rectangle([x0, 104, x0 + 19, 134], fill=GOLD_LO)
        d.rectangle([x0 + 1, 105, x0 + 18, 133], fill=LACQUER_LO)
        for x in range(x0 + 3, x0 + 18, 3):
            d.line([(x, 106), (x, 132)], fill=GOLD_LO)
        d.line([(x0 + 1, 119), (x0 + 18, 119)], fill=GOLD)
        d.point((x0 + 9, 119), fill=GOLD_HI); d.point((x0 + 10, 119), fill=GOLD_HI)
    # the doors: red lacquer frame, black leaves, a gold crest on each
    d.rectangle([90, 100, 133, 143], fill=RED_LO)
    d.rectangle([92, 102, 131, 143], fill=LACQUER_LO)
    d.rectangle([93, 103, 110, 143], fill=LACQUER); d.rectangle([113, 103, 130, 143], fill=LACQUER)
    for mx in (101, 121):
        d.ellipse([mx - 5, 112, mx + 5, 122], fill=GOLD)
        d.ellipse([mx - 3, 114, mx + 3, 120], fill=LACQUER)
        d.point((mx, 117), fill=GOLD_HI)
        d.rectangle([mx - 6, 130, mx + 6, 131], fill=GOLD_LO)
    d.rectangle([111, 103, 112, 143], fill=GOLD_LO)
    d.point((109, 126), fill=GOLD_HI); d.point((114, 126), fill=GOLD_HI)

    # ---- the painted bracket band under the eaves ------------------------------
    d.rectangle([16, 84, 207, 95], fill=LACQUER_LO)
    paint = (RED, GOLD, GREEN_HI, GLASS_HI, GOLD, RED)
    for i, x in enumerate(range(18, 206, 6)):
        col = paint[i % len(paint)]
        d.rectangle([x, 86, x + 3, 89], fill=col)
        d.rectangle([x + 1, 90, x + 4, 93], fill=paint[(i + 2) % len(paint)])
        d.point((x, 86), fill=WHITE)
    d.line([(16, 84), (207, 84)], fill=GOLD); d.line([(16, 95), (207, 95)], fill=GOLD_LO)

    # ---- the roof: the pack's own wide temple roof, cut from its atlas and
    # laid to this hall's width - the courses of tile under a ridge beam with
    # its three round caps and horned ends - in a dark slate, the beam gilded --
    atlas = Image.open(PACK_ROOF_ATLAS).convert('RGBA')
    piece = atlas.crop((360, 196, 504, 256))
    repaint(piece, PACK_ROOF_SLATE)
    for x in (16, 112):                                           # two tiers of twelve courses, 96 wide
        im.alpha_composite(piece.crop((24, 23, 120, 52)), (x, 23))
        im.alpha_composite(piece.crop((24, 23, 120, 55)), (x, 52))
    im.alpha_composite(piece.crop((40, 23, 56, 52)), (104, 23))    # a whole course over the join
    im.alpha_composite(piece.crop((40, 23, 56, 55)), (104, 52))
    for x in range(26, 198, 8):                                   # the ridge beam, a tile at a time
        im.alpha_composite(piece.crop((31, 6, 39, 23)), (x, 6))
    im.alpha_composite(piece.crop((5, 6, 31, 23)), (0, 6))
    im.alpha_composite(piece.crop((114, 6, 140, 23)), (198, 6))
    im.alpha_composite(piece.crop((61, 6, 84, 23)), (cx - 12, 6))
    # the front gable over the doors, with the crest of the Date
    for y in range(44, 81):
        w = (y - 44) * 34 // 36
        d.line([(cx - 2 - w, y), (cx + 1 + w, y)], fill=LACQUER if y > 50 else SLATE_LO)
    for y in range(42, 81):                                       # its gold-edged bargeboards
        w = (y - 42) * 36 // 38
        d.line([(cx - 5 - w, y), (cx - 2 - w, y)], fill=SLATE_HI)
        d.line([(cx + 1 + w, y), (cx + 4 + w, y)], fill=SLATE_LO)
        d.point((cx - 2 - w, y), fill=GOLD); d.point((cx + 1 + w, y), fill=GOLD_LO)
    d.ellipse([cx - 9, 58, cx + 8, 75], fill=GOLD)
    d.ellipse([cx - 6, 61, cx + 5, 72], fill=LACQUER)
    d.ellipse([cx - 3, 64, cx + 2, 69], fill=GOLD_HI)
    d.rectangle([cx - 2, 36, cx + 1, 44], fill=GOLD)              # finial
    repaint(im, {LACQUER: rgb('1b1e2a'), LACQUER_LO: rgb('080d16'), LACQUER_HI: rgb('413f53'), SLATE_HI: rgb('53596d'),
                 SLATE_LO: rgb('191c2a'), SLATE: rgb('293038'),
                 GOLD_LO: rgb('a7843b'), GOLD_HI: rgb('f3d890'), rgb('ffffff'): P_WHITE, rgb('89af78'): rgb('83af6f')})
    outline(im, P_INK)
    return im


def coping(d, x0, x1, y):
    """A wall's tiled coping, 14px deep from y: the ridge, a fall of the pack's
    tiles, the round tile ends, its shade on the wall. The tiles count from x 0
    and from the coping's own top, so two pieces side by side join."""
    d.rectangle([x0, y, x1, y + 2], fill=H_RIDGE)
    d.rectangle([x0, y, x1, y], fill=H_RIDGE_HI)
    for x in range(x0, x1 + 1):
        if x % 8 == 7:
            d.rectangle([x, y + 1, x, y + 2], fill=H_GREEN_LO)
        for row in range(9):
            d.point((x, y + 3 + row), fill=roof_tile(x, row))
        d.point((x, y + 12), fill=ROOF_TILE[1] if x % 4 == 3 else H_RIDGE_HI)
    d.rectangle([x0, y + 13, x1, y + 13], fill=H_EARTH_DK)


def plaster(d, x0, x1, y0, y1):
    """Rammed earth: the coping's shade at the top, a course line every 9 rows
    with a lit lip under it, straw and grit."""
    for y in range(y0, y1 + 1):
        r = y - y0
        for x in range(x0, x1 + 1):
            if r < 2 or (r == 2 and (x + y) % 2):
                c = H_EARTH_LO
            elif r % 9 == 7 and r < y1 - y0 - 3:
                c = H_EARTH_LO
            elif r % 9 == 8 and r < y1 - y0 - 3:
                c = H_EARTH_HI
            elif y > y1 - 2:
                c = H_EARTH_LO
            else:
                n = speck(x, r, 24)
                c = H_EARTH_HI if n < 5 else H_EARTH_LO if n > 93 else H_EARTH
            d.point((x, y), fill=c)


def footing(d, x0, x1, y0, y1):
    """Cut stone under a wall: courses of 4 rows, stones 16 long, staggered."""
    for y in range(y0, y1 + 1):
        r = y - y0
        for x in range(x0, x1 + 1):
            if y == y1:
                c = H_STONE_DK
            elif r % 4 == 3 or (x + (8 if r // 4 % 2 else 0)) % 16 == 15:
                c = H_STONE_LO
            elif r % 4 == 0:
                c = H_STONE_HI
            else:
                c = H_STONE
            d.point((x, y), fill=c)


def earthen_wall():
    im, d = canvas(1, 2)                 # 32 x 64: the wall fills the lower cell and a half
    coping(d, 0, 31, 12)
    plaster(d, 0, 31, 26, 55)
    footing(d, 0, 31, 56, 63)
    outline(im)
    return im


def gate():
    im, d = canvas(4, 3)                 # 128 x 96
    # wing walls joining the earthen wall either side
    for x0, x1 in ((0, 21), (106, 127)):
        coping(d, x0, x1, 44)
        plaster(d, x0, x1, 58, 87)
        footing(d, x0, x1, 88, 95)
    # the posts and the lintel
    for x0 in (22, 96):
        d.rectangle([x0, 40, x0 + 9, 95], fill=H_WOOD)
        d.rectangle([x0, 40, x0 + 1, 95], fill=H_WOOD_HI)
        d.rectangle([x0 + 7, 40, x0 + 9, 95], fill=H_WOOD_LO)
        for y in range(50, 90, 5):
            d.point((x0 + 3 + y % 3, y), fill=H_WOOD_LO)          # the grain
        for y in (60, 78):                                        # iron bands
            d.rectangle([x0, y, x0 + 9, y + 2], fill=H_IRON); d.rectangle([x0, y, x0 + 6, y], fill=H_IRON_HI)
        d.rectangle([x0 - 1, 90, x0 + 10, 95], fill=H_STONE)      # a stone under each
        d.rectangle([x0 - 1, 90, x0 + 10, 90], fill=H_STONE_HI); d.rectangle([x0 + 8, 91, x0 + 10, 95], fill=H_STONE_LO)
        d.rectangle([x0 - 1, 95, x0 + 10, 95], fill=H_STONE_DK)
    d.rectangle([18, 39, 109, 47], fill=H_WOOD)
    d.rectangle([18, 39, 109, 40], fill=H_WOOD_LO)                # the eave's shade
    d.rectangle([18, 41, 109, 41], fill=H_WOOD_HI); d.rectangle([18, 46, 109, 47], fill=H_WOOD_LO)
    d.rectangle([104, 41, 109, 47], fill=H_WOOD_LO)
    for x in range(26, 108, 12):
        if x != 62:
            d.rectangle([x, 42, x + 1, 44], fill=H_IRON); d.point((x, 42), fill=H_IRON_HI)   # nail heads
    d.rectangle([61, 42, 66, 45], fill=H_GOLD); d.rectangle([63, 43, 64, 44], fill=H_WOOD_LO)   # the crest
    d.point((61, 42), fill=H_GOLD_HI); d.rectangle([61, 45, 66, 45], fill=H_GOLD_LO)
    # the open leaves, folded back against the posts
    for x0, x1 in ((32, 37), (90, 95)):
        d.rectangle([x0, 48, x1, 93], fill=H_WOOD_LO)
        d.rectangle([x0, 48, x1, 49], fill=H_IRON)                # the lintel's shade
        d.rectangle([x0 + 2, 50, x0 + 2, 93], fill=H_WOOD)
        d.rectangle([x1, 50, x1, 93], fill=H_IRON)
        for y in (58, 82):
            d.rectangle([x0, y, x1, y], fill=H_IRON_HI)
        d.point((x0 + 4, 70), fill=H_GOLD)
    # the roof, seen from above: a hipped fall of tiles under its ridge
    hip_roof(d, 11, 35, (20, 107), 16, 6)
    eave(d, 4, 123, 36)
    d.rectangle([4, 38, 123, 38], fill=ROOF_TILE[0])
    ridge(d, 18, 109, 5, 6)
    d.rectangle([18, 10, 109, 10], fill=ROOF_TILE[0])
    for x0 in (14, 108):                                          # the ridge-end tiles
        d.rectangle([x0, 2, x0 + 5, 10], fill=H_RIDGE); d.rectangle([x0, 2, x0 + 5, 2], fill=H_RIDGE_HI)
        d.rectangle([x0, 3, x0, 10], fill=H_RIDGE_HI); d.rectangle([x0 + 5, 3, x0 + 5, 10], fill=H_GREEN_LO)
        d.rectangle([x0 + 2, 5, x0 + 3, 6], fill=H_GOLD)
    outline(im)
    return im


# ------------------------------------------------------------------------------
# The trees and the pub are drawn in the manner of the GuttyKreum pack: its own
# colours (art-source/GuttyKreum), foliage that runs from a pale green through
# teal and blue to a purple shade the way the pack's trees do, dark glass with
# a slanted glare, and the pack's near-black navy for the outline. Rectangles
# and points only, so any Pillow draws the same pixels.
P_INK, P_EDGE = rgb('080d16'), rgb('172459')
LEAF = [rgb(c) for c in ('b1dfdc', '93c297', '83af6f', '508582', '425faa', '3c396d')]
NEEDLE = [rgb(c) for c in ('93c297', '83af6f', '508582', '4a6262', '3c396d', '2a3151')]
AUTUMN = [rgb(c) for c in ('e4cecc', 'e78d7b', 'd16b56', 'aa4d31', '83374f', '5b283b')]
P_BARK, P_BARK_HI, P_BARK_LO = rgb('7f513b'), rgb('a68777'), rgb('594b45')
P_SHADE = rgb('2a3151', 90)
P_ROOF, P_ROOF_HI, P_ROOF_RIB, P_ROOF_LO = rgb('5b6c79'), rgb('698592'), rgb('4a6262'), rgb('2e4040')
P_STEEL, P_STEEL_HI = rgb('94a2a8'), rgb('d1e2eb')
P_SIDING, P_SIDING_HI, P_SIDING_LO, P_SIDING_DK = rgb('a68777'), rgb('be9e8c'), rgb('8e7366'), rgb('7c5d56')
P_PLASTER, P_WHITE, P_GREY = rgb('e4cecc'), rgb('fafcfd'), rgb('a4b0b5')
P_GLASS, P_GLASS_LO, P_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
P_RED, P_RED_HI, P_RED_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
P_JOIN, P_JOIN_HI, P_JOIN_LO = rgb('4a6262'), rgb('508582'), rgb('2e4040')
P_WOOD, P_WOOD_LO = rgb('7f513b'), rgb('594b45')
P_LAMP, P_LAMP_HI = rgb('c6a663'), rgb('f3d890')


def speck(x, y, seed=0):
    """0..99, the same for the same cell on any machine."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n ^ (n >> 13)) * 1274126177 % 100 if n >= 0 else (-n ^ (-n >> 13)) * 1274126177 % 100


PACK_ROOF_ATLAS = '../art-source/GuttyKreum/TemplesShrines_v2/Non-RPGMaker_Tilemap/Main_Tilemap.png'
PACK_ROOF_SLATE = {rgb(a): rgb(b) for a, b in (
    ('1f1f3b', '0a1627'), ('2e2f54', '21272d'), ('3f3651', '293038'), ('3c3a4c', '293038'), ('3c396d', '293038'),
    ('3c3f79', '2e4040'), ('47485d', '2e4040'), ('314b8e', '2e4040'), ('50577a', '395050'), ('585575', '395050'),
    ('425faa', '434857'), ('4b6396', '434857'), ('556a96', '53596d'), ('656e92', '646e86'), ('539ad7', '646e86'),
    ('8ec2fa', '848295'), ('7db9fa', 'c6a663'), ('bbe9ff', 'f3d890'))}
ROOF_TILE = [rgb(c) for c in ('0a1627', '172459', '434857', '2e4040', '395050')]


ROOF_LIT = [rgb(c) for c in ('0a1627', '172459', '53596d', '395050', '434857')]
ROOF_SHADE = [rgb(c) for c in ('080d16', '0a1627', '2e4040', '21272d', '293038')]


def roof_tile(x, y, tones=None):
    """The pack's kawara: small tiles in courses, a blue joint down each, every other course shifted."""
    if tones:
        return tones[ROOF_TILE.index(roof_tile(x, y))]
    row = y % 5
    col = (x + (2 if y // 5 % 2 else 0)) % 4
    if row == 4:
        return ROOF_TILE[0]
    if col == 3:
        return ROOF_TILE[1]
    if row == 0:
        return ROOF_TILE[2]
    return ROOF_TILE[3] if col == 2 or row == 3 else ROOF_TILE[4]


def repaint(im, swap, roof=()):
    """Every pixel of a colour in `swap` becomes its pack colour; one in `roof` becomes roof tile."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c in roof:
                px[x, y] = roof_tile(x, y)
            elif c in swap:
                px[x, y] = swap[c]


def foliage(im, clumps, ramp, seed=0):
    """Leafy clumps (cx, cy, rx, ry), each lit from the upper left and dark
    underneath, a later one over an earlier one, their edges ragged."""
    px = im.load()
    for n, (cx, cy, rx, ry) in enumerate(clumps):
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                if not (0 <= x < im.width and 0 <= y < im.height):
                    continue
                dx, dy = (x - cx) * 1000 // rx, (y - cy) * 1000 // ry
                rag = speck(x // 2, y // 2, seed + n)
                if dx * dx + dy * dy > 1000 * (820 + rag * 3):
                    continue
                t = 500 + dy * 55 // 100 + dx * 30 // 100 + (speck(x, y // 2, seed + n + 7) - 50) * 3
                px[x, y] = ramp[max(0, min(len(ramp) - 1, t * len(ramp) // 1000))]


def ground_shade(d, cx, y, w):
    for row, inset in enumerate((4, 1, 0, 0, 1, 4)):
        d.rectangle([cx - w + inset, y + row, cx + w - inset, y + row], fill=P_SHADE)


def trunk(d, pts, w=4):
    d.line(pts, fill=BARK, width=w)
    d.line([(x + w // 2, y) for x, y in pts], fill=BARK_LO)


def stem(d, x, y0, y1, w=4):
    """An upright trunk: bark, a lit left edge, a dark right one."""
    d.rectangle([x, y0, x + w - 1, y1], fill=P_BARK)
    d.rectangle([x, y0, x, y1], fill=P_BARK_HI)
    d.rectangle([x + w - 1, y0, x + w - 1, y1], fill=P_BARK_LO)


def limb(d, x0, y0, x1, y1, w=3):
    """A slanted bough, a point at a time."""
    steps = max(abs(x1 - x0), abs(y1 - y0))
    for n in range(steps + 1):
        x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
        d.rectangle([x, y, x + w - 1, y], fill=P_BARK)
        d.point((x + w - 1, y), fill=P_BARK_LO)


def pine():
    im, d = canvas(2, 3)                 # 64 x 96
    ground_shade(d, 34, 88, 17)
    limb(d, 31, 91, 29, 74, 5); limb(d, 29, 74, 35, 58, 5); limb(d, 35, 58, 30, 44, 4); limb(d, 30, 44, 33, 28, 4)
    limb(d, 35, 60, 47, 53); limb(d, 30, 46, 17, 43)
    foliage(im, [(16, 40, 14, 7), (48, 50, 13, 7), (34, 28, 17, 8), (22, 21, 12, 7), (45, 16, 12, 7), (32, 9, 11, 6)],
            NEEDLE, 3)
    outline(im, P_INK)
    return im


def cedar():
    im, d = canvas(2, 4)                 # 64 x 128
    ground_shade(d, 33, 120, 17)
    stem(d, 29, 96, 124, 6)
    tiers = [(32, 102 - n * 7, 22 - n * 19 // 13, 7) for n in range(14)]
    foliage(im, tiers + [(32, 6, 2, 5)], NEEDLE, 5)
    outline(im, P_INK)
    return im


def maple():
    im, d = canvas(2, 3)                 # 64 x 96
    ground_shade(d, 34, 88, 17)
    stem(d, 30, 60, 92, 5)
    limb(d, 31, 68, 21, 52); limb(d, 33, 66, 44, 50)
    foliage(im, [(20, 45, 15, 12), (45, 43, 15, 12), (32, 34, 14, 10), (19, 22, 12, 10), (44, 19, 13, 10),
                 (32, 15, 13, 11)], AUTUMN, 9)
    outline(im, P_INK)
    return im


def stone_lantern():
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([8, 58, 23, 62], fill=STONE_LO); d.line([(8, 58), (23, 58)], fill=STONE)      # base
    d.rectangle([13, 38, 18, 58], fill=STONE); d.line([(18, 38), (18, 58)], fill=STONE_LO)    # shaft
    d.line([(13, 38), (13, 58)], fill=P_WHITE)
    d.rectangle([9, 34, 22, 38], fill=STONE); d.line([(9, 38), (22, 38)], fill=STONE_DK)      # platform
    d.rectangle([10, 22, 21, 34], fill=STONE_LO)                                              # the light box
    d.rectangle([12, 24, 19, 32], fill=P_LAMP); d.rectangle([13, 25, 16, 28], fill=P_LAMP_HI)
    d.line([(15, 24), (15, 32)], fill=STONE_DK); d.line([(16, 24), (16, 32)], fill=STONE_DK)
    d.polygon([(4, 22), (27, 22), (20, 13), (11, 13)], fill=STONE)                            # the roof
    d.line([(11, 13), (4, 22)], fill=P_WHITE); d.line([(20, 13), (27, 22)], fill=STONE_LO)
    d.line([(4, 22), (27, 22)], fill=STONE_DK)
    d.rectangle([14, 8, 17, 13], fill=STONE); d.rectangle([15, 5, 16, 8], fill=STONE_LO)      # the jewel
    outline(im, P_INK)
    return im


# ------------------------------------------------------------------------------
def lit_window(d, x0, y0, x1, y1, frame):
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=LIT)
    d.rectangle([x0 + 2, y0 + 2, (x0 + x1) // 2 - 1, (y0 + y1) // 2 - 1], fill=LIT_HI)
    d.line([((x0 + x1) // 2, y0 + 1), ((x0 + x1) // 2, y1 - 1)], fill=frame)
    d.line([(x0 + 1, (y0 + y1) // 2), (x1 - 1, (y0 + y1) // 2)], fill=frame)


def pane(d, x0, y0, x1, y1, step=9):
    """The pack's window: dark glass, a slanted glare, a shaded head."""
    d.rectangle([x0, y0, x1, y1], fill=P_GLASS)
    for k in range(-(y1 - y0), x1 - x0, step):
        for t in range(y1 - y0 + 1):
            x, y = x0 + k + t, y1 - t
            if x0 <= x <= x1:
                d.point((x, y), fill=P_GLARE)
    d.rectangle([x0, y0, x1, y0 + 1], fill=P_GLASS_LO)


def pub():
    im, d = canvas(5, 5)                 # 160 x 160
    # ---- the roof, seen from above: ribbed sheet, a ridge cap, a brick stack ---
    d.rectangle([0, 2, 159, 54], fill=P_EDGE)
    d.rectangle([1, 3, 158, 53], fill=P_ROOF)
    for x in range(1, 159, 6):
        d.rectangle([x, 6, x, 53], fill=P_ROOF_RIB)
        d.rectangle([x + 1, 6, x + 1, 49], fill=P_ROOF_HI)
    d.rectangle([1, 3, 158, 5], fill=P_STEEL); d.rectangle([1, 3, 158, 3], fill=P_STEEL_HI)
    d.rectangle([1, 50, 158, 53], fill=P_ROOF_LO)
    d.rectangle([22, 10, 39, 30], fill=P_EDGE)                    # the stack
    d.rectangle([23, 11, 38, 29], fill=P_RED)
    for y in range(15, 30, 4):
        d.rectangle([23, y, 38, y], fill=P_RED_LO)
    d.rectangle([35, 11, 38, 29], fill=P_RED_LO)
    d.rectangle([21, 9, 40, 12], fill=P_EDGE); d.rectangle([22, 10, 39, 11], fill=P_STEEL)
    d.rectangle([24, 31, 41, 33], fill=P_ROOF_LO)
    # ---- the upper storey: weatherboard, four sash windows, the hanging sign ---
    d.rectangle([0, 55, 159, 97], fill=P_SIDING)
    for y in range(61, 97, 6):
        d.rectangle([1, y, 158, y], fill=P_SIDING_LO)
    d.rectangle([1, 55, 158, 58], fill=P_SIDING_DK)               # the eave's shade
    d.rectangle([1, 59, 2, 97], fill=P_SIDING_HI); d.rectangle([155, 59, 158, 97], fill=P_SIDING_LO)
    d.rectangle([0, 55, 0, 97], fill=P_EDGE); d.rectangle([159, 55, 159, 97], fill=P_EDGE)
    for x in (14, 44, 100, 130):
        d.rectangle([x - 2, 63, x + 17, 89], fill=P_EDGE)
        d.rectangle([x - 1, 64, x + 16, 88], fill=P_PLASTER)
        pane(d, x + 1, 66, x + 14, 86)
        d.rectangle([x + 7, 66, x + 8, 86], fill=P_PLASTER); d.rectangle([x + 1, 75, x + 14, 76], fill=P_PLASTER)
        d.rectangle([x - 3, 89, x + 18, 94], fill=P_EDGE)         # a window box of flowers
        d.rectangle([x - 2, 90, x + 17, 93], fill=P_JOIN)
        for n in range(x - 1, x + 17, 3):
            d.point((n, 90), fill=(P_RED_HI, P_PLASTER, P_WHITE)[(n // 3) % 3]); d.point((n + 1, 91), fill=P_JOIN_HI)
    d.rectangle([72, 59, 87, 59], fill=P_INK); d.rectangle([79, 59, 80, 63], fill=P_INK)
    d.rectangle([69, 63, 90, 90], fill=P_EDGE); d.rectangle([70, 64, 89, 89], fill=P_RED)
    d.rectangle([70, 87, 89, 89], fill=P_RED_LO)
    d.rectangle([75, 70, 83, 82], fill=P_PLASTER); d.rectangle([75, 70, 83, 72], fill=P_WHITE)   # a pint, on the board
    d.rectangle([84, 73, 86, 79], fill=P_PLASTER); d.rectangle([84, 75, 84, 77], fill=P_RED)
    d.rectangle([82, 73, 83, 82], fill=P_SIDING_HI)
    # ---- the fascia: red, lined, white capitals --------------------------------
    d.rectangle([0, 98, 159, 117], fill=P_EDGE)
    d.rectangle([1, 99, 158, 116], fill=P_RED)
    d.rectangle([1, 99, 158, 100], fill=P_RED_HI); d.rectangle([1, 114, 158, 116], fill=P_RED_LO)
    d.rectangle([4, 102, 155, 102], fill=P_SIDING_HI); d.rectangle([4, 112, 155, 112], fill=P_SIDING_HI)
    label = 'PUB'
    text(d, label, 80 - (text_width(label, 3)) // 2, 104, P_WHITE, gap=3)
    for sx in (42, 116):                                          # a star either side
        d.rectangle([sx - 3, 106, sx + 3, 107], fill=P_PLASTER); d.rectangle([sx - 1, 104, sx, 109], fill=P_PLASTER)
        d.point((sx - 2, 109), fill=P_PLASTER); d.point((sx + 2, 109), fill=P_PLASTER)
    # ---- the ground floor: dark green joinery, two bays, the door --------------
    d.rectangle([0, 118, 159, 156], fill=P_EDGE)
    d.rectangle([1, 118, 158, 156], fill=P_JOIN)
    d.rectangle([1, 118, 158, 120], fill=P_JOIN_LO)
    d.rectangle([1, 148, 158, 156], fill=P_JOIN_LO); d.rectangle([1, 148, 158, 148], fill=P_JOIN_HI)
    for x in (1, 60, 96, 155):                                    # pilasters
        d.rectangle([x, 121, x + 3, 156], fill=P_JOIN_HI); d.rectangle([x + 3, 121, x + 3, 156], fill=P_JOIN_LO)
        d.rectangle([x, 123, x + 3, 124], fill=P_SIDING_HI)
    for x0 in (9, 103):
        d.rectangle([x0, 123, x0 + 47, 146], fill=P_EDGE)
        pane(d, x0 + 1, 124, x0 + 46, 145, 13)
        d.rectangle([x0 + 1, 141, x0 + 46, 145], fill=P_WOOD_LO)  # the bar, through the glass
        d.rectangle([x0 + 1, 141, x0 + 46, 141], fill=P_WOOD)
        for x in (x0 + 16, x0 + 31):
            d.rectangle([x, 124, x, 145], fill=P_JOIN_LO)
    d.rectangle([65, 121, 94, 156], fill=P_EDGE)                  # the door
    d.rectangle([66, 122, 93, 156], fill=P_WOOD_LO)
    for x0 in (68, 81):
        d.rectangle([x0, 124, x0 + 10, 156], fill=P_WOOD)
        d.rectangle([x0, 124, x0, 156], fill=P_SIDING)
        pane(d, x0 + 2, 127, x0 + 8, 142, 7)
        d.rectangle([x0 + 2, 146, x0 + 8, 153], fill=P_WOOD_LO)
    d.point((78, 144), fill=P_PLASTER); d.point((81, 144), fill=P_PLASTER)
    for x in (62, 97):                                            # carriage lamps by the door
        d.rectangle([x - 2, 124, x + 1, 131], fill=P_INK); d.rectangle([x - 1, 125, x, 130], fill=P_PLASTER)
    d.rectangle([0, 157, 159, 157], fill=P_GREY); d.rectangle([0, 158, 159, 158], fill=P_ROOF_HI)
    d.rectangle([0, 159, 159, 159], fill=P_INK)
    return im


# ------------------------------------------------------------------------------
# The landmarks in the house look (#324): colours of the GuttyKreum sheets only.
H_BRICK, H_BRICK_HI, H_BRICK_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
H_CREAM, H_CREAM_HI, H_CREAM_LO, H_CREAM_DK = rgb('e4cecc'), rgb('fafcfd'), rgb('be9e8c'), rgb('8e7366')
H_EARTH, H_EARTH_HI, H_EARTH_LO, H_EARTH_DK = rgb('e3c587'), rgb('e4cecc'), rgb('c6aa71'), rgb('8e7366')
H_STONE, H_STONE_HI, H_STONE_LO, H_STONE_DK = rgb('a4b0b5'), rgb('dae2e4'), rgb('848295'), rgb('575f79')
H_WOOD, H_WOOD_HI, H_WOOD_LO = rgb('7f513b'), rgb('a68777'), rgb('594b45')
H_IRON, H_IRON_HI = rgb('2a2636'), rgb('47485d')
H_GREEN, H_GREEN_HI, H_GREEN_TOP, H_GREEN_LO = rgb('395050'), rgb('506b6b'), rgb('6c8e7f'), rgb('2e4040')   # bronze, paint
H_OAK, H_OAK_HI, H_OAK_LO, H_OAK_DK = rgb('aa775f'), rgb('bb8971'), rgb('86624f'), rgb('71412a')
H_HOOP, H_HOOP_HI, H_HOOP_LO = rgb('53596d'), rgb('be9e8c'), rgb('434857')
H_GOLD, H_GOLD_HI, H_GOLD_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b')
H_RIDGE, H_RIDGE_HI = rgb('434857'), rgb('53596d')
H_ROOF_SH = [rgb(c) for c in ('0a1627', '0a1627', '395050', '2e4040', '2e4040')]    # a fall turned from the light


def hip_roof(d, y0, y1, top, run, hip, shade=None):
    """The pack's tiles on a hipped roof seen from above: rows y0..y1 widen from
    `top` (x0, x1) by `run` either side; the front fall widens by `hip`, the
    west end outside it is lit and the east end in shade. `shade` (x0, x1) is a
    span of the front fall in something's shadow."""
    for y in range(y0, y1 + 1):
        out, mid = (y - y0) * run // (y1 - y0), (y - y0) * hip // (y1 - y0)
        hw, he = top[0] - mid, top[1] + mid
        for x in range(top[0] - out, top[1] + out + 1):
            if x == hw and hip < run:
                c = H_RIDGE_HI                                    # the west hip, lit
            elif x == he and hip < run:
                c = H_ROOF_SH[0]
            elif x < hw:
                c = roof_tile(y - y0, x, ROOF_LIT)                # the hip ends' courses run the other way
            elif x > he:
                c = roof_tile(y - y0, x, H_ROOF_SH)
            else:
                dark = shade and shade[0] <= x <= shade[1]
                c = roof_tile(x, y - y0, H_ROOF_SH if dark else None)
            d.point((x, y), fill=c)


def eave(d, x0, x1, y):
    """A roof's lip, 2 rows from y: the round tile ends, lit, over their own dark."""
    d.rectangle([x0, y, x1, y], fill=H_RIDGE_HI)
    for x in range(x0, x1 + 1):
        if x % 4 == 3:
            d.point((x, y), fill=ROOF_TILE[1])
    d.rectangle([x0, y + 1, x1, y + 1], fill=H_GREEN_LO)


def ridge(d, x0, x1, y, rows=3):
    """A ridge of capping tiles, `rows` deep from y: lit along the top, a joint every 8."""
    d.rectangle([x0, y, x1, y + rows - 1], fill=H_RIDGE)
    d.rectangle([x0, y, x1, y], fill=H_RIDGE_HI)
    for x in range(x0, x1 + 1):
        if x % 8 == 7:
            d.rectangle([x, y + 1, x, y + rows - 1], fill=H_GREEN_LO)


def brickwork(d, x0, y0, x1, y1, east=4):
    """Brick in courses of 3 rows, stretchers 8 long, one lit here and there, the east end in shade."""
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        for x in range(x0, x1 + 1):
            if (y - y0) % 3 == 2 or (x + course * 4) % 8 == 0 or x > x1 - east:
                c = H_BRICK_LO
            elif (y - y0) % 3 == 0 and ((x + course * 4) // 8 + course) % 3 == 0:
                c = H_BRICK_HI
            else:
                c = H_BRICK
            d.point((x, y), fill=c)


def arch(d, x0, y0, x1, y1, c):
    """A round-headed box, a row at a time."""
    r = (x1 - x0 + 1) // 2
    for k in range(r):
        inset = r - (math.isqrt(4 * r * r - (2 * (r - k) - 1) ** 2) + 1) // 2
        d.rectangle([x0 + inset, y0 + k, x1 - inset, y0 + k], fill=c)
    d.rectangle([x0, y0 + r, x1, y1], fill=c)


def arched_pane(im, d, x0, y0, x1, y1, step=7):
    """pane() under a round head: dark glass, a slanted glare, a shaded head."""
    arch(d, x0, y0, x1, y1, P_GLASS)
    px = im.load()
    for x in range(x0, x1 + 1):
        top = next(y for y in range(y0, y1 + 1) if px[x, y] == P_GLASS)
        for y in range(top, y1 + 1):
            px[x, y] = P_GLASS_LO if y < top + 2 else P_GLARE if (x - x0 + y1 - y) % step == 0 else P_GLASS


def disc(r):
    """A disc's half-widths, a row at a time from the top (2r + 1 rows): whole numbers only."""
    return [math.isqrt(r * r - dy * dy + r) for dy in range(-r, r + 1)]


def cast(d, pts, w, c):
    """A limb of a casting through pts, w wide, a rectangle a step."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for n in range(steps + 1):
            x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
            if abs(x1 - x0) > abs(y1 - y0):
                d.rectangle([x, y - w // 2, x, y - w // 2 + w - 1], fill=c)
            else:
                d.rectangle([x - w // 2, y, x - w // 2 + w - 1, y], fill=c)


def oval(d, cx, cy, rx, ry, c):
    for dy in range(-ry, ry + 1):
        hw = math.isqrt(rx * rx * (ry * ry - dy * dy) // (ry * ry))
        d.rectangle([cx - hw, cy + dy, cx + hw, cy + dy], fill=c)


def modelled(im, box, base, hi, lo, dk):
    """Light a one-colour casting from the upper left. Of the `base` pixels in
    the box: one with nothing east of it or under it turns `dk`; the lowest
    rows of a mass (a quarter of its depth, 3 at most) and its east side `lo`;
    one with nothing over it or west of it `hi`."""
    px = im.load()
    x0, y0, x1, y1 = box
    solid = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if px[x, y] == base}

    def run(x, y, dx, dy):
        n = 0
        while (x + dx * (n + 1), y + dy * (n + 1)) in solid:
            n += 1
        return n
    for x, y in solid:
        up, down, west, east = run(x, y, 0, -1), run(x, y, 0, 1), run(x, y, -1, 0), run(x, y, 1, 0)
        if east == 0 or down == 0:
            px[x, y] = dk
        elif up == 0 or west == 0:
            px[x, y] = hi
        elif down <= min(3, (up + down) // 4) or east <= min(2, (west + east) // 5):
            px[x, y] = lo


# ------------------------------------------------------------------------------
def kiln():
    im, d = canvas(5, 6)                 # 160 x 192
    cx = 80
    # ---- the malt house's roof, seen from above: a hipped wing either side of the tower
    hip_roof(d, 101, 128, (20, 139), 20, 8, shade=(112, 121))
    ridge(d, 18, 141, 98)
    eave(d, 0, 159, 129)
    # ---- its brick front, the eave's shade along the top, a stone plinth --------
    brickwork(d, 6, 131, 153, 183)
    d.rectangle([6, 131, 153, 132], fill=H_BRICK_LO)
    for x in range(6, 154, 2):
        d.point((x, 133), fill=H_BRICK_LO)
    d.rectangle([4, 184, 155, 189], fill=H_CREAM_LO); d.rectangle([4, 184, 155, 184], fill=H_CREAM)
    d.rectangle([4, 189, 155, 189], fill=H_CREAM_DK); d.rectangle([149, 185, 155, 189], fill=H_CREAM_DK)
    for x in (14, 36, 110, 132):                                  # arched windows in stone, dark glass
        arch(d, x, 136, x + 13, 168, H_CREAM)
        d.rectangle([x, 143, x, 168], fill=H_CREAM_HI); d.rectangle([x + 13, 143, x + 13, 168], fill=H_CREAM_LO)
        arch(d, x + 2, 138, x + 11, 166, H_GREEN_LO)
        arched_pane(im, d, x + 3, 139, x + 10, 165)
        d.rectangle([x + 6, 139, x + 7, 165], fill=H_GREEN_LO); d.rectangle([x + 3, 152, x + 10, 152], fill=H_GREEN_LO)
        d.rectangle([x - 1, 167, x + 14, 168], fill=H_CREAM_HI); d.rectangle([x - 1, 169, x + 14, 169], fill=H_BRICK_LO)
    d.rectangle([62, 146, 97, 183], fill=H_CREAM)                 # the doorway: green doors in a stone surround
    d.rectangle([62, 146, 62, 183], fill=H_CREAM_HI); d.rectangle([97, 146, 97, 183], fill=H_CREAM_LO)
    d.rectangle([65, 149, 94, 183], fill=H_GREEN_LO)
    for x0 in (66, 81):                                           # two panelled leaves
        d.rectangle([x0, 150, x0 + 12, 183], fill=H_GREEN)
        d.rectangle([x0, 150, x0, 183], fill=H_GREEN_HI)
        d.rectangle([x0 + 2, 153, x0 + 10, 164], fill=H_GREEN_LO); d.rectangle([x0 + 3, 154, x0 + 10, 164], fill=H_GREEN)
        d.rectangle([x0 + 2, 168, x0 + 10, 180], fill=H_GREEN_LO); d.rectangle([x0 + 3, 169, x0 + 10, 180], fill=H_GREEN)
    d.point((78, 167), fill=H_GOLD); d.point((81, 167), fill=H_GOLD)
    d.rectangle([60, 184, 99, 189], fill=H_CREAM); d.rectangle([60, 184, 99, 184], fill=H_CREAM_HI)   # the step
    d.rectangle([60, 189, 99, 189], fill=H_CREAM_LO)
    for x in (54, 102):                                           # a lamp either side: dim gold
        d.rectangle([x, 150, x + 3, 157], fill=INK); d.rectangle([x + 1, 151, x + 2, 156], fill=H_GOLD)
        d.point((x + 1, 152), fill=H_GOLD_HI)
        d.rectangle([x + 1, 148, x + 2, 149], fill=INK)
    d.rectangle([58, 134, 101, 145], fill=H_GOLD)                 # the name board
    d.rectangle([59, 135, 100, 144], fill=P_GLASS)
    text(d, 'NIKKA', 80 - text_width('NIKKA') // 2, 136, H_CREAM)       # the distillery's real name (#529)
    # ---- the kiln tower rising through the roof --------------------------------
    brickwork(d, 48, 62, 111, 130, east=6)
    d.rectangle([46, 60, 113, 63], fill=H_CREAM); d.rectangle([46, 60, 113, 60], fill=H_CREAM_HI)   # a stone band
    d.rectangle([108, 61, 113, 63], fill=H_CREAM_LO); d.rectangle([46, 63, 113, 63], fill=H_CREAM_LO)
    d.rectangle([48, 64, 111, 66], fill=H_BRICK_LO)               # the pagoda's shade
    d.rectangle([48, 128, 111, 130], fill=H_BRICK_LO)
    for x in (58, 88):                                            # louvred vents
        d.rectangle([x, 76, x + 13, 100], fill=H_CREAM)
        d.rectangle([x, 76, x, 100], fill=H_CREAM_HI); d.rectangle([x + 13, 76, x + 13, 100], fill=H_CREAM_LO)
        for y in range(78, 99):
            d.rectangle([x + 2, y, x + 11, y], fill=(P_GLASS_LO, P_GLASS, H_RIDGE)[(y - 78) % 3])
        d.rectangle([x + 2, 78, x + 11, 79], fill=P_GLASS_LO)
        d.rectangle([x - 1, 100, x + 14, 101], fill=H_CREAM_HI); d.rectangle([x - 1, 102, x + 14, 102], fill=H_BRICK_LO)
    # ---- the pagoda roof: a steep hipped roof, a louvred lantern, a little cap --
    hip_roof(d, 34, 58, (cx - 12, cx + 11), 30, 12)
    eave(d, 36, 123, 59)
    d.rectangle([36, 61, 123, 61], fill=ROOF_TILE[0])
    d.rectangle([cx - 10, 23, cx + 9, 33], fill=H_CREAM_LO)       # the lantern
    for y in range(24, 34, 3):
        d.rectangle([cx - 9, y, cx + 8, y], fill=H_CREAM_DK)
    d.rectangle([cx - 10, 23, cx - 10, 33], fill=H_CREAM); d.rectangle([cx + 7, 23, cx + 9, 33], fill=H_CREAM_DK)
    d.rectangle([cx - 10, 23, cx + 9, 23], fill=H_CREAM_DK)
    hip_roof(d, 10, 20, (cx - 3, cx + 2), 13, 5)
    eave(d, cx - 17, cx + 16, 21)
    d.rectangle([cx - 1, 3, cx, 9], fill=H_RIDGE_HI); d.rectangle([cx, 3, cx, 9], fill=H_RIDGE)   # the finial
    d.rectangle([cx - 2, 4, cx + 1, 6], fill=H_GOLD); d.point((cx - 2, 4), fill=H_GOLD_HI)
    outline(im)
    return im


def cask(d, cx, cy, r=13):
    """A cask seen end on: an iron hoop, the chime, the head's boards lit from the upper left, a bung."""
    for dy, hw in zip(range(-r, r + 1), disc(r)):
        for dx in range(-hw, hw + 1):
            q, lean = dx * dx + dy * dy, dx + dy
            if q > (r - 2) * (r - 2) + 2:
                c = H_HOOP_HI if lean * 2 < -r else H_HOOP_LO if lean * 2 > r else H_HOOP
            elif q > (r - 3) * (r - 3) + 2:
                c = H_OAK_DK
            elif (dx + r) % 4 == 1:
                c = H_OAK_DK if lean > 0 else H_OAK_LO
            else:
                c = H_OAK_HI if lean * 10 < -5 * r else H_OAK_LO if lean * 10 > 6 * r else H_OAK
            d.point((cx + dx, cy + dy), fill=c)
    d.rectangle([cx - 4, cy - 3, cx + 3, cy + 1], fill=H_CREAM)   # the stencil, and the bung
    d.rectangle([cx - 3, cy - 1, cx + 2, cy - 1], fill=INK)
    d.rectangle([cx - 3, cy + 5, cx - 2, cy + 6], fill=H_OAK_DK)


def barrels():
    im, d = canvas(2, 2)                 # 64 x 64
    ground_shade(d, 32, 57, 29)
    d.rectangle([4, 57, 59, 60], fill=H_OAK_LO); d.rectangle([4, 57, 59, 57], fill=H_OAK)    # the rack
    d.rectangle([4, 60, 59, 60], fill=H_OAK_DK)
    for x in (4, 32, 59):                                         # the chocks
        for k in range(4):
            d.rectangle([x - k, 53 + k, x + k, 53 + k], fill=H_OAK_LO if k else H_OAK)
    cask(d, 18, 44); cask(d, 46, 44); cask(d, 32, 20)
    px = im.load()
    for dx in range(-9, 10):                                      # the top cask's shade on the two under it
        for y in range(31, 36):
            if px[32 + dx, y] in (H_OAK, H_OAK_HI):
                px[32 + dx, y] = H_OAK_LO
    outline(im)
    return im


# ------------------------------------------------------------------------------
def rock(d, x0, x1, y0, y1, seed=0):
    """A Matsushima islet's rock: a pale tuff crag, uneven along the top, wider
    at the foot, banded, with the notch the sea has cut along its waterline.
    Kept for generate_sendai_town_art.py's Godaido; the bay's islets use crag."""
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0)
        edge = min(t, 1 - t)                                      # 0 at the ends
        top = y0 + (6 if edge < 0.06 else 3 if edge < 0.14 else 0) \
            + (1 if (x * 7 + seed * 5) % 11 < 3 else 0) - (1 if (x * 5 + seed) % 13 == 0 else 0)
        d.line([(x, top), (x, y1)], fill=ROCK)
        d.point((x, top), fill=ROCK_HI); d.point((x, top + 1), fill=ROCK_HI)
        if t > 0.72:
            d.line([(x, top + 2), (x, y1)], fill=ROCK_LO)         # the east face, in shade
        if t < 0.08:
            d.line([(x, top), (x, y1)], fill=ROCK_HI)
    for i, y in enumerate(range(y0 + 7, y1 - 5, 5)):              # the strata, broken
        for x in range(x0 + 3, x1 - 2):
            if (x + i * 5 + seed) % 9 != 0:
                d.point((x, y + ((x + seed) // 14) % 2), fill=ROCK_LO if x < x0 + (x1 - x0) * 0.72 else ROCK_DK)
    d.rectangle([x0 + 1, y1 - 3, x1 - 1, y1 - 1], fill=ROCK_DK)   # the waterline notch
    for x in range(x0 + 2, x1 - 1, 7):
        d.rectangle([x, y1 - 4, x + 2, y1 - 3], fill=ROCK_LO)
    d.line([(x0 - 1, y1), (x1 + 1, y1)], fill=WHITE)              # surf at the foot
    for x in range(x0 - 3, x1 + 4, 5):
        d.point((x, y1 + 1), fill=WHITE)


# ---- Matsushima bay, in the pack's look ---------------------------------------
# The stone is the grey-white of the pond set's own boulders (the ones along the
# bay's shore), lit from the upper left; the pale rim is the one that set draws
# where stone meets water. Rectangles, points and limb() only, in whole numbers.
BAY_STONE = [rgb(c) for c in ('ffffff', 'f2f2f2', 'e3e3e3', 'bebaba', '919191', '737373', '47485d')]
P_FOAM = rgb('8ec2fa')
P_DECK, P_DECK_HI, P_DECK_JOINT = rgb('967f79'), rgb('c69f96'), rgb('3c396d')
P_TIMBER, P_TIMBER_LO = rgb('bb8971'), rgb('86624f')     # with P_PLASTER lit, P_BARK_LO dark
P_HULL_LO, P_HULL_DK = rgb('dae2e4'), rgb('848295')    # with P_WHITE, P_GREY
P_BOOT, P_BOOT_HI = rgb('172459'), rgb('314b8e')
P_STRIPE, P_STRIPE_HI, P_STRIPE_LO, P_STRIPE_DK = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31'), rgb('8a3a22')
P_STEEL_DK, P_SOOT = rgb('575f79'), rgb('2a2636')


def crag(im, x0, x1, y0, y1, seed=0):
    """A Matsushima islet's rock, x0..x1 wide, its top at y0 and its foot in the
    water at y1: grey-white stone in upright facets, each with a lit west edge and
    a crevice on its east, the whole darker to the east and toward the water,
    broken strata across it, the notch the sea has cut under it."""
    px = im.load()
    w = x1 - x0
    fx, facets = x0, []                                           # the facets: (first column, last, how far its top drops)
    while fx <= x1:
        fw = 5 + speck(fx, 7, seed) % 6
        if x1 - (fx + fw) < 4:
            fw = x1 - fx + 1
        facets.append((fx, fx + fw - 1, speck(fx, 8, seed) % 3))
        fx += fw
    for i, (a, b, drop) in enumerate(facets):
        for x in range(a, b + 1):
            e = min(x - x0, x1 - x)                               # 0 at the ends
            top = y0 + drop + (7 if e < 2 else 4 if e < 4 else 2 if e < 7 else 0)
            foot = y1 - (1 if e < 3 else 0)
            for y in range(top, foot + 1):
                if y > y1 - 3:                                    # the notch, cut back under the rock
                    if e < 2:
                        continue
                    px[x, y] = BAY_STONE[5 if (y == y1 - 2 and speck(x // 2, y, seed) < 60) else 6]
                    continue
                t = (a + b) // 2 - x0                             # the facet's place across the rock
                n = 1 if t * 100 < w * 18 else 2 if t * 100 < w * 45 else 3
                n += (i + seed) % 2 if 0 < i < len(facets) - 1 and t * 100 >= w * 22 else 0
                if x == a and i:
                    n -= 1                                        # its lit edge
                elif x == b and i < len(facets) - 1:
                    n += 2                                        # the crevice
                elif x == b - 1 and b - a > 5:
                    n += 1
                if y - top < 2:
                    n -= 1                                        # the lit top
                if y > y1 - 4 - (y1 - y0) // 4 - speck(a, 1, seed) % 3:
                    n += 1                                        # darker toward the water
                if (y - y0 + drop * 2) % 6 == 5 and speck(x // 3, y, seed) >= 30 and x != a:
                    n += 1                                        # the strata, broken
                px[x, y] = BAY_STONE[max(0, min(5, n))]


def surf(im, x0, x1, y):
    """The pale rim where stone or a hull meets the water, drawn after the outline."""
    px = im.load()
    for x in range(x0, x1 + 1):
        if y < im.height and px[x, y][3] == 0 and (x + y) % 7 != 0:
            px[x, y] = P_FOAM
        if y + 1 < im.height and px[x, y + 1][3] == 0 and x % 5 < 2:
            px[x, y + 1] = P_FOAM


def bay_pine(im, d, x, y, seed=0, lean=1):
    """A wind-bent pine rooted at (x, y): a thin bent trunk and three pads of needles."""
    limb(d, x, y, x + lean * 2, y - 8, 2); limb(d, x + lean * 2, y - 8, x - lean, y - 17, 2)
    limb(d, x + lean * 2, y - 9, x + lean * 6, y - 13, 2)
    foliage(im, [(x - lean * 5, y - 14, 8, 4), (x + lean * 6, y - 18, 8, 4), (x - lean, y - 23, 7, 4)], NEEDLE, seed)


def scrub(im, x0, x1, y, seed=0):
    """Low growth along a rock's top: a ragged run of small clumps."""
    foliage(im, [(x, y - speck(x, 0, seed) % 2, 5, 3) for x in range(x0 + 4, x1 - 2, 7)], NEEDLE, seed)


def islet():
    im, d = canvas(3, 2)                 # 96 x 64
    crag(im, 10, 85, 30, 57, 1)
    px = im.load()
    for y in range(46, 55):                                       # a sea cave
        for x in range(40, 48):
            if not (y < 48 and x in (40, 47)):
                px[x, y] = BAY_STONE[6] if x > 41 and y > 47 else BAY_STONE[5]
    scrub(im, 11, 84, 31, 4)
    bay_pine(im, d, 24, 31, 1, -1); bay_pine(im, d, 48, 30, 3, 1); bay_pine(im, d, 70, 31, 5, 1)
    outline(im, P_INK)
    surf(im, 9, 86, 59)
    return im


def islet_small():
    im, d = canvas(2, 2)                 # 64 x 64
    crag(im, 16, 48, 33, 57, 2)
    scrub(im, 17, 47, 34, 6)
    bay_pine(im, d, 32, 34, 2, 1)
    outline(im, P_INK)
    surf(im, 15, 49, 59)
    return im


def ball_rock():
    im, d = canvas(2, 2)                 # 64 x 64
    crag(im, 11, 52, 41, 57, 3)
    px = im.load()
    cx, cy, r = 32, 29, 12                                        # the ball: a boulder, lit from the upper left
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy > r * r + r // 2:
                continue
            s = dx * 5 + dy * 7 + (speck(x // 2, y // 2, 9) - 50) * r // 40
            n = 0 if s < -8 * r else 1 if s < -4 * r else 2 if s < 0 else 3 if s < 4 * r else 4 if s < 7 * r else 5
            if dy in (-2, 5) and speck(x // 3, y, 9) >= 30 and n < 5:
                n += 1                                            # two bands round it
            px[x, y] = BAY_STONE[n]
    for x in range(22, 44):                                       # its shade on the rock it sits on
        for y in range(41, 44):
            if px[x, y][3] and (x - cx) ** 2 + (y - cy) ** 2 > r * r + r // 2:
                px[x, y] = BAY_STONE[4 if y < 43 else 3]
    foliage(im, [(15, 42, 5, 3), (49, 42, 5, 3)], NEEDLE, 8)
    outline(im, P_INK)
    surf(im, 10, 53, 59)
    return im


def ferry():
    im, d = canvas(5, 2)                 # 160 x 64, bow to the right
    R = lambda x0, y0, x1, y1, c: d.rectangle([x0, y0, x1, y1], fill=c)   # noqa: E731
    # ---- the hull's near side: white topsides, a red stripe, a navy boot, the stem raked
    for y in range(44, 58):
        x0 = 8 + (1 if y > 49 else 0) + (1 if y > 54 else 0)
        x1 = 157 - (y - 44) * 11 // 13
        c = P_WHITE if y < 48 else P_STRIPE if y == 49 else P_STRIPE_LO if y == 50 else P_HULL_LO if y < 54 \
            else P_BOOT_HI if y == 54 else P_BOOT
        R(x0, y, x1, y, c)
        if 50 < y < 54:
            R(x1 - 3, y, x1, y, P_GREY)                        # the bow turns away
    for x in range(10, 150, 2):
        d.point((x + 1, 53), fill=P_GREY)                      # one dithered row above the boot
    R(8, 44, 157, 44, P_GREY)                                  # the deck's edge
    for bx in (30, 92):                                           # lifebuoys
        R(bx, 45, bx + 5, 48, P_STRIPE); R(bx + 1, 44, bx + 4, 49, P_STRIPE)
        R(bx + 2, 46, bx + 3, 47, P_HULL_LO); d.point((bx + 1, 45), fill=P_STRIPE_HI)
        d.point((bx + 4, 48), fill=P_STRIPE_LO)
    # ---- the aft deck and the foredeck, seen from above: boards, a white bulwark
    for x in range(8, 18):
        for y in range(31, 44):
            d.point((x, y), fill=P_DECK_JOINT if y % 4 == 3 else P_DECK_HI if y % 4 == 0 else P_DECK)
    R(8, 29, 17, 30, P_WHITE); R(8, 30, 17, 30, P_GREY); R(8, 31, 9, 43, P_WHITE); R(9, 31, 9, 43, P_GREY)
    for x in range(127, 158):
        far = 31 + (x - 127) * 12 // 30
        for y in range(far, 44):
            c = P_WHITE if y < far + 2 else P_GREY if y == far + 2 else \
                P_DECK_JOINT if y % 4 == 3 else P_DECK_HI if y % 4 == 0 else P_DECK
            d.point((x, y), fill=c)
    R(136, 38, 141, 41, P_HULL_DK); R(136, 38, 141, 38, P_HULL_LO); R(141, 39, 141, 41, P_STEEL_DK)   # the windlass
    R(150, 30, 150, 40, P_HULL_DK)                                # the jack staff and its pennant
    R(144, 29, 149, 32, P_STRIPE); R(144, 29, 149, 29, P_STRIPE_HI); R(144, 32, 145, 32, CLEAR)
    # ---- the saloon: a white wall, a row of dark windows
    R(16, 33, 126, 43, P_WHITE); R(16, 33, 126, 34, P_GREY)     # the shade of the deck above
    R(16, 42, 126, 43, P_HULL_LO); R(16, 33, 16, 43, P_HULL_LO)
    for x in range(20, 122, 9):
        pane(d, x, 36, x + 5, 40, 5)
    # ---- the upper deck, open under its awning: the far rail in the dark, white stanchions
    R(18, 27, 104, 32, P_GLASS)
    R(18, 30, 104, 30, P_HULL_DK)
    for x in range(20, 104, 8):
        R(x, 27, x, 32, P_WHITE)
    R(18, 32, 104, 32, P_HULL_LO)
    # ---- the awning, seen from above: ribbed white sheet, a red edge
    R(16, 9, 106, 26, P_HULL_LO)
    for x in range(19, 106, 6):
        R(x, 10, x, 24, P_GREY); R(x + 1, 10, x + 1, 23, P_WHITE)
    R(16, 9, 106, 9, P_WHITE); R(16, 24, 106, 24, P_GREY)
    R(16, 25, 106, 25, P_STRIPE); R(16, 26, 106, 26, P_STRIPE_LO)
    R(105, 10, 106, 24, P_GREY)
    # the funnel, standing on it, and its shade
    R(66, 13, 73, 18, P_GREY); R(68, 19, 75, 20, P_GREY)
    R(58, 2, 67, 16, P_STRIPE); R(58, 2, 59, 16, P_STRIPE_HI); R(65, 2, 67, 16, P_STRIPE_LO)
    R(58, 6, 67, 8, P_WHITE); R(65, 6, 67, 8, P_HULL_LO)
    R(58, 2, 67, 3, P_SOOT); R(59, 2, 66, 2, P_HULL_DK)
    R(58, 16, 67, 16, P_STRIPE_DK)
    # ---- the wheelhouse forward: its roof from above, a wide dark window
    R(106, 24, 128, 33, P_WHITE); R(127, 24, 128, 33, P_HULL_LO)
    pane(d, 109, 26, 125, 31, 6)
    R(104, 12, 130, 23, P_GREY); R(104, 12, 130, 12, P_WHITE); R(104, 12, 104, 22, P_WHITE)
    R(105, 13, 129, 13, P_HULL_LO)
    R(104, 22, 130, 23, P_HULL_DK); R(129, 13, 130, 23, P_HULL_DK)
    R(116, 4, 117, 14, P_HULL_DK); R(111, 5, 122, 6, P_HULL_LO); R(111, 6, 122, 6, P_HULL_DK)       # the radar
    outline(im, P_INK)
    surf(im, 9, 147, 59)
    return im


def pier():
    im, d = canvas(5, 1)                 # 160 x 32
    for x in range(0, 158):                                       # boards laid across the walk, 8 wide
        board, col = x // 8, x % 8
        base = P_BARK_HI if speck(board, 0, 5) < 30 else P_TIMBER
        for y in range(6, 24):
            c = P_TIMBER_LO if col == 7 else P_DECK_HI if col == 0 else base
            if y == 6 and col != 7:
                c = P_DECK                                        # the string's shade
            if col in (2, 5) and y in (8, 21):
                c = P_BARK_LO                                   # nails
            if col == 3 and y == 9 + speck(board, 1, 5) % 11 and speck(board, 2, 5) < 45:
                c = P_TIMBER_LO                                   # a knot
            d.point((x, y), fill=c)
    d.rectangle([0, 3, 157, 3], fill=P_PLASTER); d.rectangle([0, 4, 157, 4], fill=P_TIMBER)     # the north string
    d.rectangle([0, 5, 157, 5], fill=P_TIMBER_LO)
    d.rectangle([0, 24, 157, 24], fill=P_PLASTER); d.rectangle([0, 25, 157, 25], fill=P_TIMBER)   # the south one
    d.rectangle([0, 26, 157, 27], fill=P_TIMBER_LO); d.rectangle([0, 28, 157, 28], fill=P_BARK_LO)  # ...and its face
    d.rectangle([156, 6, 157, 27], fill=P_TIMBER_LO); d.rectangle([156, 3, 157, 5], fill=P_TIMBER)
    for x in range(6, 158, 30):                                   # mooring posts along both edges
        for y in (0, 22):
            d.rectangle([x, y, x + 4, y + 7], fill=P_TIMBER)
            d.rectangle([x, y, x + 4, y + 1], fill=P_PLASTER); d.rectangle([x, y, x, y + 7], fill=P_PLASTER)
            d.rectangle([x + 4, y + 2, x + 4, y + 7], fill=P_TIMBER_LO); d.rectangle([x, y + 7, x + 4, y + 7], fill=P_BARK_LO)
            d.rectangle([x + 5, y + 6, x + 6, y + 7], fill=P_TIMBER_LO)       # its shade on the boards
        d.rectangle([x, 29, x + 4, 30], fill=P_BARK_LO)         # the pile under it
    outline(im, P_INK)
    px = im.load()
    for x in range(34, 158):                                      # the deck's shade on the water
        for y in (30, 31):
            if px[x, y][3] == 0:
                px[x, y] = P_SHADE
    return im


def shore_west():
    """pond-autotile_edge-e mirrored: the rocks on the west, the water to the east."""
    return Image.open(f'{SPR}/pond-autotile_edge-e.png').convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)


SPR = 'assets/sprites'

SPRITES = {      # key: (builder, pixel-double?, tileNames label)
    'sendai-masamune_0_0': (masamune, True, 'sendai-masamune'),
    'sendai-zuihoden_0_0': (zuihoden, True, 'sendai-zuihoden'),
    'sendai-gate_0_0': (gate, True, 'sendai-gate'),
    'sendai-earthen-wall_0_0': (earthen_wall, True, 'sendai-earthen-wall'),
    'sendai-pine_0_0': (pine, True, 'sendai-pine'),
    'sendai-cedar_0_0': (cedar, True, 'sendai-cedar'),
    'sendai-maple_0_0': (maple, True, 'sendai-maple'),
    'sendai-stone-lantern_0_0': (stone_lantern, True, 'sendai-stone-lantern'),
    'sendai-pub_0_0': (pub, True, 'sendai-pub'),
    'sendai-kiln_0_0': (kiln, True, 'sendai-kiln'),
    'sendai-barrels_0_0': (barrels, True, 'sendai-barrels'),
    'matsushima-islet_0_0': (islet, True, 'matsushima-islet'),
    'matsushima-islet-small_0_0': (islet_small, True, 'matsushima-islet-small'),
    'matsushima-ball-rock_0_0': (ball_rock, True, 'matsushima-ball-rock'),
    'matsushima-ferry_0_0': (ferry, True, 'matsushima-ferry'),
    'matsushima-pier_0_0': (pier, True, 'matsushima-pier'),
    'pond-autotile_edge-w': (shore_west, False, 'pond-autotile'),
}

# The pier lies flat on the water: Non-Collidables with a depth nudge that puts
# it over the Water layer and under everyone standing on it (the
# asahikawa-bridge recipe, see generate_hokkaido.FLAT).
FLAT = {'matsushima-pier_0_0': -200}


def save_png(im, path):
    """Write im unless the file already holds these pixels, so a rerun leaves the
    committed PNGs byte for byte as they are whatever Pillow's encoder does (#418:
    pond-autotile_edge-w, the mirror of a committed PNG, came out as other bytes)."""
    if os.path.exists(path):
        with Image.open(path) as old:
            if old.size == im.size and old.convert('RGBA').tobytes() == im.convert('RGBA').tobytes():
                return False
    im.save(path)
    return True


def main():
    built = {}
    for key, (fn, double, _) in SPRITES.items():
        im = fn()
        if double:
            im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        save_png(im, f'{SPR}/{key}.png')
        built[key] = im
        print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')

    cfg = json.load(open('config.json'))
    for key, (_, _, label) in SPRITES.items():
        im = built[key]
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        if key in FLAT:
            cfg['spriteMetadata'][key]['depthBias'] = FLAT[key]
        cfg.setdefault('tileNames', {})[key] = label
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        ims = list(built.values())
        sheet = Image.new('RGBA', (sum(i.width + 16 for i in ims) + 16, max(i.height for i in ims) + 32),
                          rgb('83af6f'))
        x = 16
        for im in ims:
            sheet.alpha_composite(im, (x, sheet.height - 16 - im.height)); x += im.width + 16
        sheet.save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
