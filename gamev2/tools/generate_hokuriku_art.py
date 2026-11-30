#!/usr/bin/env python3
"""generate_hokuriku_art.py — draw the Hokuriku sprites (issue #68, stage 3):
Kanazawa, Shirakawa-go and Toyama.

No asset pack has them, so they are drawn here in the GuttyKreum house look
(docs/generators-and-checks.md, "House look: GuttyKreum"), as the chaya
teahouses were first (#290): only the sheets' colours, a navy ink silhouette,
roofs seen from above or as the pack's kawara, dark glass with a slanted glare
and unlit paper, lamps in the pack's dim gold, foliage as ragged clumps. At half
size and pixel-doubled; rectangles and pixel access only, integers only.
tools/tests/hokuriku-art.test.js holds every sprite to it.

Kanazawa
  kanazawa-ishikawa-gate_0_0   8x4  Kanazawa Castle's Ishikawa gate: a turret on its
                                    stone base, the roofed gateway two cells wide
                                    and the long wall, under hipped lead roofs
  kanazawa-kotoji_0_0          2x2  Kenrokuen's two-legged Kotoji stone lantern
  kanazawa-chaya-a/-b_0_0      4x4  Higashi Chaya teahouses: bengara lattice,
                                    bamboo blinds, a noren and a paper lantern
  kanazawa-whisky-bar_0_0      4x4  the whisky bar: its roof from above, black
                                    boards, bottles behind dark glass
  kanazawa-canal-bridge_0_0    2x4  a stone slab bridge over the Nagamachi canal
                                    (flat: Non-Collidables + depthBias, walked ON)
  hokuriku-ginkgo_0_0          2x3  a ginkgo in November gold
Shirakawa-go
  shirakawa-gassho_0_0         5x5  a gassho-zukuri farmhouse, gable on: the combed
                                    thatch seen from above, tiers of paper windows
  shirakawa-gassho-small_0_0   4x4  a smaller one
  shirakawa-paddy_0_0          1x1  a harvested rice paddy (a Floor tile)
  shirakawa-hasa_0_0           3x2  sheaves drying on a rack
  shirakawa-bridge_0_0         8x2  the suspension footbridge over the Sho river:
                                    the deck row is walked ON (flat), the row above
                                    is its far cable and hangers
  shirakawa-lookout_0_0        4x1  the viewpoint's rail and its signboard
  shirakawa-peak_0_0           6x4  a mountain: snow on the peak, autumn below
  shirakawa-bear-sign_0_0      1x2  the bear warning
  inside the big gassho farmhouse, a museum (issue #517; tools/generate_houses.py GASSHO):
  gassho-in-wall_0_0           1x2  earth between smoke-dark posts over a board wainscot
  gassho-in-wall-hatch_0_0     1x2  the same with the loft's hatch, the ladder going up it
  gassho-in-wall-tools_0_0     2x2  a hoe, a sickle, a two-man saw and snowshoes on pegs
  gassho-in-wall-mino_0_0      1x2  a straw raincoat under a sedge hat
  gassho-in-ladder_0_0         1x2  the loft ladder, roped off (furniture, not a stair)
  gassho-in-trays_0_0          1x2  a rack of silkworm trays
  gassho-in-bales_0_0          1x1  three rice bales
Toyama
  toyama-glass-museum_0_0      6x6  the Glass Art Museum: its roof from above, a
                                    facade of glass and steel strips round a cedar
                                    atrium
  toyama-tram_0_0              5x2  a low-floor tram at its stop, heading west
  toyama-tram-rail_0_0         1x1  tram rails set in the asphalt (a Floor tile)
  toyama-tram-stop_0_0         3x2  the stop's shelter
  toyama-ramen_0_0             4x4  the black-ramen shop: kawara roofs, black
                                    boards, a counter behind dark glass
  toyama-port-tower_0_0        3x7  the port observation tower, built like a
                                    harbour lantern

Deterministic and idempotent: writes the PNGs in assets/sprites/ whose pixels
changed, registers them in config.json spriteMetadata + tileNames, and asks the
camera to look up at the port tower (game.lookUp.sprites). Needs Pillow.

Run from gamev2/ BEFORE make_prefabs.py and the three generators:
    python3 tools/generate_hokuriku_art.py [--preview out.png]
"""
import json
import math
import sys
from PIL import Image

from generate_hokkaido import rgb, canvas, outline, CREAM, WHITE
from generate_sendai_art import (roof_tile, foliage, stem, limb, ground_shade, speck, pane,
                                 NEEDLE, AUTUMN)
import house_look as hl

SPR = 'assets/sprites'

# The old look's colours the T_NOREN keys below are written in.
BENGARA = rgb('8f4a3a')
INDIGO, INDIGO_HI = rgb('2c3d6a'), rgb('4b6396')


def _ka():
    """generate_kanazawa_art's castle and shopfront helpers. Imported when a builder
    runs, not at the top: that file imports kawara and bars from this one."""
    import generate_kanazawa_art
    return generate_kanazawa_art


def R(im, x0, y0, x1, y1, c):
    hl.fill(im, (x0, y0, x1, y1), c)


# The teahouses are drawn in the manner of the GuttyKreum pack's machiya: its
# kawara roofs as straight bands of small tiles, its red-browns for the
# bengara, dark openings behind the lattice and reed blinds in place of lit
# yellow paper. Rectangles and points only.
T_INK, T_EDGE = rgb('0a1627'), rgb('172459')
T_RIDGE, T_RIDGE_HI, T_EAVE = rgb('434857'), rgb('53596d'), rgb('191c2a')
T_WALL, T_WALL_HI, T_WALL_LO, T_WALL_DK = rgb('71412a'), rgb('aa775f'), rgb('5a3827'), rgb('3f210f')
T_DARK, T_DARK_LO = rgb('2c2d51'), rgb('2a3151')
T_REED, T_REED_LO = rgb('be9e8c'), rgb('aa775f')
T_PAPER, T_PAPER_HI, T_RED = rgb('e4cecc'), rgb('fafcfd'), rgb('aa4d31')
T_STONE, T_STONE_LO = rgb('848295'), rgb('53596d')
T_NOREN = {INDIGO: rgb('314b8e'), INDIGO_HI: rgb('4b6396'), CREAM: T_PAPER, WHITE: T_PAPER_HI, BENGARA: T_RED}


def kawara(im, d, x0, y0, x1, y1):
    """A band of roof: a ridge course, the tiles, a dark eave."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = roof_tile(x, y - y0)
    d.rectangle([x0, y0, x1, y0 + 2], fill=T_RIDGE); d.rectangle([x0, y0, x1, y0], fill=T_RIDGE_HI)
    d.rectangle([x0, y1 - 1, x1, y1], fill=T_EAVE)
    d.rectangle([x0, y0, x0, y1], fill=T_EDGE); d.rectangle([x1, y0, x1, y1], fill=T_EDGE)


def bars(d, x0, y0, x1, y1, bar, back, step=3):
    d.rectangle([x0, y0, x1, y1], fill=back)
    for x in range(x0, x1 + 1, step):
        d.rectangle([x, y0, x, y1], fill=bar)


def chaya(noren, blinds):
    cloth, cloth_hi, crest = (T_NOREN[c] for c in noren)

    def build():
        im, d = canvas(4, 4)             # 128 x 128; the door is column 1 (x 32-63)
        kawara(im, d, 0, 3, 127, 36)                                  # the main roof
        # the upper floor: bengara lattice, reed blinds rolled half down
        d.rectangle([2, 37, 125, 70], fill=T_WALL)
        d.rectangle([2, 37, 125, 39], fill=T_WALL_DK)                 # the eave's shade
        d.rectangle([2, 40, 2, 70], fill=T_WALL_HI); d.rectangle([122, 40, 125, 70], fill=T_WALL_LO)
        for i, x0 in enumerate((9, 39, 69, 99)):
            d.rectangle([x0 - 1, 41, x0 + 22, 67], fill=T_INK)
            bars(d, x0, 42, x0 + 21, 66, T_WALL_LO, T_DARK)
            if i in blinds:
                d.rectangle([x0, 42, x0 + 21, 54], fill=T_REED)
                for y in range(44, 55, 2):
                    d.rectangle([x0, y, x0 + 21, y], fill=T_REED_LO)
                d.rectangle([x0, 55, x0 + 21, 55], fill=T_DARK_LO)
            d.rectangle([x0 - 1, 68, x0 + 22, 69], fill=T_WALL_DK)
        kawara(im, d, 0, 71, 127, 85)                                 # the pent roof over the ground floor
        # the ground floor: fine kimusuko lattice, the doorway under its noren
        d.rectangle([2, 86, 125, 123], fill=T_WALL_LO)
        d.rectangle([2, 86, 125, 88], fill=T_WALL_DK)
        bars(d, 6, 90, 29, 118, T_WALL, T_WALL_DK, 2)
        bars(d, 68, 90, 121, 118, T_WALL, T_WALL_DK, 2)
        d.rectangle([3, 119, 124, 123], fill=T_WALL_DK)
        d.rectangle([33, 87, 62, 123], fill=T_INK)
        d.rectangle([34, 88, 61, 123], fill=T_DARK)
        d.rectangle([36, 104, 47, 123], fill=T_WALL_DK); d.rectangle([49, 104, 59, 123], fill=T_WALL_DK)
        d.rectangle([36, 104, 36, 123], fill=T_WALL_LO); d.rectangle([49, 104, 49, 123], fill=T_WALL_LO)
        d.rectangle([34, 88, 61, 103], fill=cloth)
        d.rectangle([34, 88, 61, 88], fill=cloth_hi)
        for x in (43, 52):
            d.rectangle([x, 92, x, 103], fill=T_DARK)
        d.rectangle([46, 92, 49, 97], fill=crest); d.rectangle([45, 93, 50, 96], fill=crest)
        # a paper lantern by the door
        d.rectangle([64, 92, 66, 94], fill=T_INK)
        d.rectangle([61, 94, 69, 109], fill=T_INK)
        d.rectangle([62, 95, 68, 108], fill=T_PAPER); d.rectangle([62, 95, 62, 108], fill=T_PAPER_HI)
        d.rectangle([62, 95, 68, 96], fill=T_EAVE); d.rectangle([62, 107, 68, 108], fill=T_EAVE)
        d.rectangle([64, 99, 66, 104], fill=T_RED)
        d.rectangle([0, 124, 127, 127], fill=T_STONE_LO); d.rectangle([0, 124, 127, 124], fill=T_STONE)
        outline(im, T_INK)
        return im
    return build




# ---- the house look's colours: every one a GuttyKreum sheet colour -----------------------
K_INK = rgb('0a1627')
K_GINKGO = [rgb(c) for c in ('ffecb8', 'f3d890', 'c6a663', 'a7843b', '86624f', '5b283b')]
K_THATCH = [rgb(c) for c in ('be9e8c', 'a68777', '8e7366', '775d4e', '6b5241', '584a43')]
K_TB, K_TB_HI, K_TB_LO, K_TB_DK = rgb('71412a'), rgb('aa775f'), rgb('5a3827'), rgb('3f210f')
K_STRAW = [rgb(c) for c in ('f3da98', 'e3c587', 'c6aa71', 'a7843b', '86624f')]
K_BLACK, K_IRON, K_SOOT = rgb('47485d'), rgb('2a2636'), rgb('191c2a')       # black boards, iron, cable
K_ROCK = [rgb(c) for c in ('a4b0b5', '848295', '575f79', '53596d', '47485d')]
K_JOINT = rgb('2e4040')
K_SNOW = [rgb(c) for c in ('fafcfd', 'dae2e4', 'a4b0b5', '949bb2')]
K_EARTH = [rgb(c) for c in ('a68777', '968576', '8e7366', '775d4e')]
K_WATER, K_WATER_LO = rgb('d3f4ff'), rgb('a0bbc2')
K_TEAL = [rgb(c) for c in ('8fb2b0', '4a9488', '508582', '357570')]
K_MGLASS = [rgb(c) for c in ('bbe9ff', '7db9fa', '5a86de', '314b8e')]
K_STEEL = [rgb(c) for c in ('d1e2eb', 'bcc7cc', '949bb2', '646e86')]
K_RED_HI, K_RED, K_RED_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
K_PAPER_HI, K_PAPER, K_PAPER_LO = rgb('fafcfd'), rgb('e4cecc'), rgb('be9e8c')
K_LAMP, K_LAMP_HI = rgb('c6a663'), rgb('f3d890')
K_GLASS, K_GLASS_LO, K_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
K_STONE, K_STONE_LO = rgb('848295'), rgb('53596d')


def stepped(x0, y0, x1, y1, y):
    """x on the line (x0, y0)-(x1, y1) at row y, in integers: a slope as stepped runs."""
    return x0 + (x1 - x0) * (y - y0) // (y1 - y0)


def timber_post(im, x0, y0, x1, y1):
    """An upright: lit west column, shaded east column."""
    R(im, x0, y0, x1, y1, K_TB)
    R(im, x0, y0, x0, y1, K_TB_HI)
    R(im, x1, y0, x1, y1, K_TB_LO)


def timber_rail(im, x0, y0, x1, y1):
    """A rail: lit top row, shaded bottom row."""
    R(im, x0, y0, x1, y1, K_TB)
    R(im, x0, y0, x1, y0, K_TB_HI)
    R(im, x0, y1, x1, y1, K_TB_LO)


# ---------------------------------------------------------------- Kanazawa
def ishikawa_gate():
    ka = _ka()
    im, d = canvas(8, 4)                 # 256 x 128; the gateway is columns 3-4 (x 96-159)
    # ---- the long wall either side of the gate: stone base, namako, plaster, a lead coping
    for x0, x1, s in ((84, 95, 1), (160, 255, 2)):
        ka.stonework(im, x0, 96, x1, 127, s)
        ka.namako(im, x0, 84, x1, 95)
        ka.plaster(im, x0, 66, x1, 83, east=0)
        ka.lead_band(im, x0, 56, x1, 65)
    for x in range(176, 250, 22):                                 # loopholes, dark
        R(im, x - 1, 71, x + 4, 78, ka.C_PL_SH)
        R(im, x, 72, x + 3, 77, K_GLASS)
        R(im, x, 72, x + 3, 72, K_GLASS_LO)
        R(im, x - 1, 78, x + 4, 78, ka.C_PL)
    # ---- the gate: its own hipped roof, a lintel, iron-bound posts, the leaves folded back
    ka.lead_hip(im, 82, 173, 30, 45, 18, 6)
    ka.sill_beam(im, 88, 49, 167, 57)
    for x in range(94, 166, 9):
        R(im, x, 52, x + 1, 54, ka.C_IRON)
        R(im, x, 52, x, 52, ka.C_IRON_HI)
    for x0 in (92, 156):
        ka.iron_post(im, x0, 58, x0 + 7, 127, (72, 96, 118))
    for x0 in (100, 150):
        R(im, x0, 58, x0 + 5, 126, K_TB_DK)
        R(im, x0 + 2, 60, x0 + 2, 125, K_TB_LO)
        for y in range(64, 124, 8):
            R(im, x0 + 4, y, x0 + 4, y, ka.C_IRON_HI)
    R(im, 106, 58, 149, 60, ka.C_SOFFIT)                          # the passage's ceiling: opaque
    R(im, 106, 58, 149, 58, ka.C_IRON)
    # ---- the turret on the left: a taller base, the sill, namako, a plaster storey, a hipped roof
    ka.stonework(im, 4, 84, 83, 127, 3)
    ka.sill_beam(im, 6, 80, 81, 83)
    ka.namako(im, 8, 68, 79, 79, shade_from=73)
    ka.plaster(im, 8, 40, 79, 67, east=6)
    ka.musha(im, 15, 49, 28, 59)
    ka.musha(im, 36, 49, 51, 59)
    ka.musha(im, 59, 49, 72, 59)
    ka.lead_hip(im, 0, 87, 12, 35, 22, 8)
    hl.outline(im)
    return im


def kotoji():
    im, d = canvas(2, 2)                 # 64 x 64
    hi, base, lo, dk, deep = K_ROCK
    # the rock the short leg stands on, stepped
    for y0, y1, x0, x1 in ((50, 52, 37, 55), (53, 57, 34, 58), (58, 62, 31, 61)):
        R(im, x0, y0, x1, y1, base)
        R(im, x0, y0, x1, y0, hi)
        R(im, x1 - 4, y0 + 1, x1, y1, lo)
    R(im, 44, 55, 46, 55, dk); R(im, 51, 60, 53, 60, dk)
    # the long leg to the west and the short one to the east, each a stepped run
    for y in range(37, 62):
        x = stepped(26, 37, 16, 61, y)
        R(im, x, y, x + 3, y, base); R(im, x, y, x, y, hi); R(im, x + 3, y, x + 3, y, lo)
    for y in range(37, 51):
        x = stepped(37, 37, 46, 50, y)
        R(im, x, y, x + 3, y, base); R(im, x, y, x, y, hi); R(im, x + 3, y, x + 3, y, lo)
    # the platform, the fire box (dark, a dim core), the cap and its jewel
    R(im, 19, 32, 45, 36, base); R(im, 19, 32, 45, 32, hi); R(im, 19, 36, 45, 36, dk)
    R(im, 41, 33, 45, 35, lo)
    R(im, 23, 20, 41, 31, base); R(im, 23, 20, 23, 31, hi); R(im, 39, 20, 41, 31, lo)
    R(im, 26, 22, 38, 30, K_GLASS); R(im, 26, 22, 38, 22, K_GLASS_LO)
    R(im, 31, 25, 32, 26, K_LAMP)
    R(im, 32, 22, 32, 24, deep); R(im, 32, 27, 32, 30, deep)
    for i in range(10):                                           # the cap: a wide hat, stepped
        y, w = 10 + i, 7 + i * 19 // 10
        R(im, 32 - w, y, 31 + w, y, base)
        R(im, 32 - w, y, 33 - w, y, hi)
        R(im, 28 + w, y, 31 + w, y, lo)
    R(im, 15, 10, 48, 10, hi)
    R(im, 13, 20, 50, 20, dk)
    R(im, 22, 19, 41, 19, deep)
    R(im, 29, 5, 35, 9, base); R(im, 29, 5, 29, 9, hi); R(im, 34, 5, 35, 9, lo)
    R(im, 31, 2, 33, 4, base); R(im, 31, 2, 31, 4, hi)
    hl.outline(im)
    return im


def whisky_bar():
    ka = _ka()
    im, d = canvas(4, 4)                 # 128 x 128; the door is column 1 (x 32-63)
    # ---- the roof from above: a water tank and a flue standing on it, each with its shadow
    ka.roof_plan(im, 1, 2, 126, 36)
    ka.disc(d, 33, 22, 8, ka.H_SLATE_LO)
    ka.disc(d, 30, 19, 8, K_STONE)
    for dy in range(-8, 9):
        w = math.isqrt(64 - dy * dy)
        R(im, 30 - w, 19 + dy, 31 - w, 19 + dy, ka.H_COPING_HI)
        R(im, 29 + w, 19 + dy, 30 + w, 19 + dy, ka.H_SLATE_JOINT)
    ka.disc(d, 30, 19, 2, ka.H_SLATE_JOINT)
    R(im, 90, 15, 100, 25, ka.H_SLATE_LO)                        # the flue, a square stack
    R(im, 88, 13, 97, 22, ka.H_SLATE_JOINT)
    R(im, 88, 13, 97, 13, ka.H_COPING_HI); R(im, 88, 13, 88, 22, ka.H_COPING_HI)
    R(im, 90, 15, 95, 20, K_SOOT)
    # ---- the upper floor: black boards, two windows with bottles behind them, the board
    R(im, 3, 37, 124, 78, K_BLACK)
    for x in range(8, 124, 6):
        R(im, x, 40, x, 78, K_IRON)
    R(im, 3, 37, 124, 39, K_SOOT)                                 # the coping's shadow
    R(im, 120, 40, 124, 78, K_IRON)
    for x in (10, 96):
        R(im, x - 1, 44, x + 22, 70, K_TB_DK)
        pane(d, x, 45, x + 21, 69, step=8)
        R(im, x + 10, 45, x + 11, 69, K_TB_DK)
        ka.bottles(d, x + 2, x + 20, 58, x)
        R(im, x - 2, 71, x + 23, 72, K_TB); R(im, x - 2, 71, x + 23, 71, K_TB_HI)
    R(im, 39, 45, 88, 66, K_TB_DK)                                # the board, unlit
    R(im, 40, 46, 87, 65, K_IRON)
    R(im, 40, 46, 87, 46, K_BLACK)
    w, h = hl.text_size('BAR')
    hl.text(im, 64 - w // 2, 51, 'BAR', K_LAMP, shadow=K_SOOT)
    R(im, 60, 40, 67, 44, K_TB_DK)
    # ---- the canopy over the pavement, its shadow on the timber
    R(im, 0, 79, 127, 86, ka.H_SLATE)
    for y in range(80, 86, 2):
        R(im, 0, y, 127, y, ka.H_SLATE_HI)
    R(im, 0, 79, 127, 79, ka.H_COPING_HI)
    R(im, 0, 86, 127, 86, K_JOINT)
    # ---- the ground floor: timber, the door, the bottle window, a cask, a lamp
    R(im, 4, 87, 123, 123, K_TB)
    for x in range(9, 123, 6):
        R(im, x, 87, x, 123, K_TB_LO)
    R(im, 4, 87, 4, 123, K_TB_HI)
    R(im, 119, 87, 123, 123, K_TB_LO)
    R(im, 4, 87, 123, 89, K_TB_DK)
    ka.lattice_doors(d, 34, 90, 61, 123, K_TB_DK, K_TB_LO)
    R(im, 70, 92, 117, 116, K_TB_DK)
    pane(d, 71, 93, 116, 115)
    ka.bottles(d, 73, 115, 104, 3)
    ka.bottles(d, 73, 115, 114, 1)
    for k, inset in enumerate((3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2)):
        y = 102 + k                                               # a cask on end
        R(im, 8 + inset, y, 28 - inset, y, K_TB_DK)
        R(im, 9 + inset, y, 27 - inset, y, K_TB_HI)
        R(im, 19, y, 27 - inset, y, K_TB_LO)
    for y in (106, 117):
        R(im, 9, y, 27, y, K_SOOT)
    R(im, 14, 103, 14, 123, K_TB); R(im, 23, 103, 23, 123, K_TB_DK)
    R(im, 64, 90, 67, 90, K_SOOT); R(im, 66, 91, 66, 93, K_SOOT)  # the lamp on its bracket
    R(im, 64, 94, 68, 103, K_LAMP)
    R(im, 64, 94, 68, 94, K_SOOT); R(im, 64, 103, 68, 103, K_SOOT)
    R(im, 65, 97, 66, 98, K_LAMP_HI)
    R(im, 68, 95, 68, 102, ka.H_GOLD_LO)
    ka.stone_foot(d, 0, 127)
    hl.outline(im)
    return im


def canal_bridge():
    im, d = canvas(2, 4)                 # 64 x 128, walked north-south
    tones = (K_STEEL[1], K_ROCK[0], K_STEEL[2])
    px = im.load()
    for col, (x0, x1) in enumerate(((8, 23), (24, 39), (40, 55))):   # slabs three across, staggered
        off = (0, 8, 4)[col]
        for y in range(128):
            slab, v = (y + off) // 16, (y + off) % 16
            base = tones[speck(col, slab, 3) % 3]
            for x in range(x0, x1 + 1):
                if x == x0 or v == 15:
                    c = K_STONE_LO
                elif v == 0:
                    c = K_SNOW[1]
                elif v == 14 or x == x1:
                    c = K_ROCK[2] if v == 14 else K_STEEL[3]
                else:
                    c = base
                    s = speck(x, y, slab * 3 + col)
                    if s < 9:
                        c = K_STEEL[3] if base != K_STEEL[2] else K_STEEL[1]
                    elif s > 94:
                        c = K_SNOW[1]
                px[x, y] = c
    for x0 in (2, 56):                                            # the kerbs, capstones every 16 rows
        for y in range(128):
            v = y % 16
            for x in range(x0, x0 + 6):
                c = K_STONE if 0 < x - x0 < 5 else (K_ROCK[0] if x == x0 else K_ROCK[2])
                if v == 15:
                    c = K_STONE_LO
                elif v == 0:
                    c = K_SNOW[1]
                elif v == 14:
                    c = K_ROCK[2]
                px[x, y] = c
    hl.outline(im)
    return im


def ginkgo():
    im, d = canvas(2, 3)                 # 64 x 96
    ground_shade(d, 33, 88, 16)
    stem(d, 30, 58, 92, 5)
    limb(d, 31, 70, 22, 58); limb(d, 33, 68, 43, 56)
    foliage(im, [(21, 54, 12, 10), (44, 52, 12, 10), (32, 44, 16, 11), (24, 33, 13, 10), (41, 31, 13, 10),
                 (32, 22, 12, 10), (32, 11, 8, 8)], K_GINKGO, 4)
    px = im.load()
    for x, y in ((20, 90), (25, 92), (41, 90), (46, 92), (38, 91)):   # fallen leaves, on the shade
        px[x, y] = K_GINKGO[1]; px[x + 1, y] = K_GINKGO[3]
    hl.outline(im)
    return im


# ---------------------------------------------------------------- Shirakawa-go
def thatch(im, cw, ch):
    """A gassho roof seen from above and in front: the ridge runs back `depth` rows from
    the gable, the west slope lit and the east in shade, the thatch combed down each, its
    thick cut edge over the gable and along the eaves. Returns (g0, eave, half): the
    gable's peak row, the eave row and the half-width at the eave."""
    px = im.load()
    W, H = cw * 32, ch * 32
    cx, half, depth = W // 2, W // 2 - 2, 22 + 2 * cw
    apex, eave = 5, H - 42
    g0, rise = apex + depth, eave - apex - depth
    T = K_THATCH
    for y in range(apex, eave + 1):
        wo = min(half, (y - apex) * half // rise)                  # the silhouette's half-width
        wi = (y - g0) * half // rise if y >= g0 else -1            # the gable's
        for x in range(cx - wo, cx + wo):
            west = x < cx
            dx = cx - 1 - x if west else x - cx                    # columns out from the ridge
            if dx < wi:
                continue                                           # the gable wall, below
            k = wo - dx                                            # columns in from the verge
            if west:
                c = T[0] if k < 2 or (k % 6 == 0 and speck(x, y // 3, 1) < 45) else (T[2] if k % 6 == 5 else T[1])
            else:
                c = T[4] if k < 2 or k % 6 == 5 else (T[2] if k % 6 == 2 and speck(x, y // 3, 2) < 35 else T[3])
            if 0 <= dx - wi < 5 and wi >= 0:                       # the cut edge over the gable, in layers
                j = dx - wi
                c = T[5] if j in (0, 4) or (y + j) % 4 == 0 else (T[2] if west and j == 2 and y % 4 == 2 else
                                                                 T[3] if west and j == 2 else T[4])
            px[x, y] = c
    for y in range(eave + 1, eave + 7):                            # the eaves' cut ends
        for x in list(range(cx - half, cx - half + 14)) + list(range(cx + half - 14, cx + half)):
            px[x, y] = T[5] if y >= eave + 5 or (x + y) % 3 == 0 else T[4]
    R(im, cx - 4, apex - 3, cx + 3, g0 + 2, T[2])                  # the ridge, and the bundles lashed over it
    R(im, cx - 4, apex - 3, cx - 3, g0 + 2, T[0]); R(im, cx + 2, apex - 3, cx + 3, g0 + 2, T[4])
    for y in range(apex, g0 + 1, 5):
        R(im, cx - 6, y, cx + 5, y + 1, T[1]); R(im, cx - 6, y + 2, cx + 5, y + 2, T[5])
        R(im, cx - 6, y, cx - 5, y + 1, T[0]); R(im, cx + 4, y, cx + 5, y + 1, T[3])
    for y in range(g0 + 1, eave + 1):                              # the gable's boards
        w = (y - g0) * half // rise
        for x in range(cx - w, cx + w):
            px[x, y] = K_TB_DK if x < cx - w + 3 else (K_TB_LO if (x - cx) % 5 == 0 or x >= cx + w - 3 else K_TB)
    return g0, eave, half


def shoji(im, x0, y0, x1, y1, pitch=5):
    """A paper screen, unlit: a dark frame, the paper's lit left column and shaded top row,
    a mullion every `pitch` columns and a transom."""
    R(im, x0, y0, x1, y1, K_TB_DK)
    R(im, x0 + 1, y0 + 1, x1 - 1, y1 - 1, K_PAPER)
    R(im, x0 + 1, y0 + 1, x1 - 1, y0 + 1, K_PAPER_LO)
    R(im, x0 + 1, y0 + 2, x0 + 1, y1 - 1, K_PAPER_HI)
    for x in range(x0 + pitch, x1, pitch):
        R(im, x, y0 + 1, x, y1 - 1, K_TB_LO)
    R(im, x0 + 1, (y0 + y1) // 2, x1 - 1, (y0 + y1) // 2, K_TB_LO)


def gassho(cw, ch):
    def build():
        im, d = canvas(cw, ch)
        W, H = cw * 32, ch * 32
        cx = W // 2
        eave = H - 42
        # the ground floor: boards under the eave's shadow, lit west, shaded east
        R(im, 14, eave + 1, W - 15, H - 6, K_TB)
        for x in range(16, W - 15, 5):
            R(im, x, eave + 1, x, H - 6, K_TB_LO)
        R(im, 14, eave + 1, 14, H - 6, K_TB_HI)
        R(im, W - 18, eave + 1, W - 15, H - 6, K_TB_LO)
        R(im, 14, eave + 1, W - 15, eave + 3, K_TB_DK)
        g0, eave, half = thatch(im, cw, ch)
        rise = eave - g0
        # the gable's tiers of paper windows, a beam over each
        for n, y in ((1, g0 + 14), (2, g0 + 33), (3, g0 + 52), (4, g0 + 71)):
            if y + 13 > eave - 3:
                continue
            w = (y - 4 - g0) * half // rise - 5
            R(im, cx - w, y - 4, cx + w - 1, y - 2, K_TB_DK)
            R(im, cx - w, y - 4, cx + w - 1, y - 4, K_TB_HI)
            span = n * 13 - 3
            for i in range(n):
                x0 = cx - span // 2 + i * 13
                R(im, x0, y, x0 + 9, y + 12, K_TB_DK)
                R(im, x0 + 1, y + 1, x0 + 8, y + 11, K_PAPER)
                R(im, x0 + 1, y + 1, x0 + 8, y + 1, K_PAPER_LO)
                R(im, x0 + 1, y + 2, x0 + 1, y + 11, K_PAPER_HI)
                R(im, x0 + 4, y + 1, x0 + 5, y + 11, K_TB_LO)
                R(im, x0 + 1, y + 6, x0 + 8, y + 6, K_TB_LO)
        # the doorway: dark behind two barred leaves over their kick boards
        R(im, cx - 13, eave + 7, cx + 12, H - 6, K_TB_DK)
        R(im, cx - 12, eave + 8, cx + 11, H - 6, K_GLASS)
        R(im, cx - 12, eave + 8, cx + 11, eave + 9, K_GLASS_LO)
        for a, b in ((cx - 11, cx - 1), (cx + 1, cx + 10)):
            bars(d, a, eave + 10, b, H - 12, K_TB_LO, K_GLASS, 3)
            R(im, a, H - 11, b, H - 6, K_TB)
            R(im, a, H - 11, b, H - 11, K_TB_HI)
        for x0 in (20, W - 42):                                   # two paper screens
            shoji(im, x0, eave + 9, x0 + 21, H - 14)
        R(im, 12, H - 5, W - 13, H - 1, K_STONE_LO)               # the stone foot
        R(im, 12, H - 5, W - 13, H - 5, K_STONE)
        for x in range(18, W - 13, 12):
            R(im, x, H - 4, x, H - 1, K_JOINT)
        hl.outline(im)
        return im
    return build


def paddy():
    """A harvested paddy: furrows of wet earth, a row of cut stubble on each, the sky
    in a puddle. Full bleed; every row and column wraps, so it tiles both ways."""
    im = hl.canvas(32, 32)
    px = im.load()
    hi, mid, lo, dk = K_EARTH
    for y in range(32):
        v = y % 8
        for x in range(32):
            if v == 7:
                c = dk                                             # the furrow's shadowed side
            elif v < 4:
                c = mid if speck(x, y, 11) > 12 else lo
            else:
                c = hi if speck(x, y, 12) > 10 else mid
            px[x, y] = c
    for band in range(4):                                          # the stubble: 1x2 tufts
        y = band * 8 + 4
        for x in range(32):
            if (x + band * 2) % 3 == 0 and speck(x, band, 13) < 70:
                top = K_STRAW[0] if speck(x, band, 14) < 50 else K_STRAW[1]
                px[x, y] = top
                px[x, y + 1] = K_STRAW[2]
                px[x, y + 2] = lo
    for x0, y, n in ((5, 2, 5), (19, 10, 6), (23, 26, 4), (9, 18, 5)):   # standing water
        for i in range(n):
            px[(x0 + i) % 32, y] = K_WATER_LO
        px[(x0 + 1) % 32, y] = K_WATER
        for i in range(1, n - 1):
            px[(x0 + i) % 32, y + 1] = K_WATER_LO
    return im


def hasa():
    im, d = canvas(3, 2)                 # 96 x 64
    for x in (7, 46, 85):                                         # posts
        timber_post(im, x, 6, x + 2, 61)
        R(im, x, 6, x + 2, 6, K_TB_HI)
    for y in (13, 35):                                            # rails
        timber_rail(im, 3, y, 92, y + 1)
    S = K_STRAW
    px = im.load()
    for row, y in enumerate((15, 37)):                            # sheaves, the lower row over the upper rail
        for i, x in enumerate(range(5, 88, 6)):
            old = (i + row) % 3 == 0
            ramp = S[1:] if old else S[:4]
            for r in range(18):
                yy = y + r - 2
                if r < 5:
                    x0, x1 = x + 1, x + 4                          # the tie: narrow
                else:
                    f = min(2, (r - 5) // 4)                       # the skirt flares in steps
                    x0, x1 = x + 1 - f, x + 4 + f
                for xx in range(x0, x1 + 1):
                    k = xx - x0
                    c = ramp[0] if k == 0 else (ramp[1] if k < (x1 - x0) // 2 + 1 else ramp[2])
                    if xx == x1:
                        c = ramp[3]
                    if r == 17 and (xx + i) % 2:
                        c = S[4]
                    px[xx, yy] = c
            R(im, x + 1, y + 3, x + 4, y + 3, S[4])                 # the binding
            R(im, x + 1, y + 3, x + 1, y + 3, S[3])
    hl.outline(im)
    return im


def suspension_bridge():
    im, d = canvas(8, 2)                 # 256 x 64: row 0 the far cable, row 1 the deck you walk on
    SAG = [(3 * 2 * (14400 - (x - 128) ** 2) + 14400) // 28800 for x in range(256)]   # 0..3, deepest mid-span
    CABLE = [6 + (22 * 2 * (13924 - (x - 128) ** 2) + 13924) // 27848 for x in range(256)]
    px = im.load()
    # the deck: planks across it, a joint every 6 columns, the lit top row
    for x in range(8, 248):
        y = 36 + SAG[x]
        plank = x // 6
        base = (K_TB, K_TB_LO, K_TB, K_TB_HI, K_TB_LO, K_TB)[speck(plank, 0, 21) % 6]
        for yy in range(y, y + 23):
            v = yy - y
            if v == 0:
                c = K_TB_HI
            elif v >= 21 or x % 6 == 5:
                c = K_TB_DK
            elif v == 20:
                c = K_TB_LO
            else:
                c = base
                if x % 6 == 2 and v in (4, 16):
                    c = K_TB_DK                                    # the nails
            px[x, yy] = c
    for x in range(8, 248):                                       # the rope rails, stanchions every 12
        px[x, 33 + SAG[x]] = K_THATCH[2]
        px[x, 60 + SAG[x]] = K_THATCH[2]
    for x in range(14, 246, 12):
        R(im, x, 34 + SAG[x], x, 35 + SAG[x], K_THATCH[3])
        R(im, x, 58 + SAG[x], x, 59 + SAG[x], K_THATCH[3])
    # the far cable from tower to tower, and its hangers down to the rail
    for x in range(10, 246):
        px[x, CABLE[x]] = K_BLACK
        px[x, CABLE[x] + 1] = K_IRON
    for x in range(22, 240, 12):
        R(im, x, CABLE[x] + 2, x, 32 + SAG[x], K_IRON)
    # the towers at each bank: red, lit west, a dark cap and band, on stone
    for x0 in (2, 246):
        R(im, x0, 2, x0 + 7, 61, K_RED)
        R(im, x0, 2, x0, 61, K_RED_HI)
        R(im, x0 + 6, 2, x0 + 7, 61, K_RED_LO)
        R(im, x0 - 1, 2, x0 + 8, 5, K_IRON); R(im, x0 - 1, 2, x0 + 8, 2, K_BLACK)
        R(im, x0 - 1, 30, x0 + 8, 32, K_IRON)
        R(im, x0 - 1, 58, x0 + 8, 62, K_STONE_LO); R(im, x0 - 1, 58, x0 + 8, 58, K_STONE)
    hl.outline(im)
    return im


SIGN_PICTURE = (                         # the viewpoint's board: the peaks and a gassho roof
    'ssssssssssssssssssss',
    'sssssssswsssssssssss',
    'ssssssswwwssssssssss',
    'sssssswwrwwsssswssss',
    'sssssswrrrwssswwwsss',
    'ssssswrrrrrlswwrwsss',
    'sssssrrrrrrllwrrrlss',
    'ssssrrrrrrrrllrrrrls',
    'sssrrrrrtrrrrlrrrrll',
    'ssrrrrrtTtrrrllrrrrl',
    'sgggggtTTTtggggggggg',
    'gggggtTTTTTtgggggggg',
    'GGGGGbbbbbbbGGGGGGGG',
)


def lookout():
    im, d = canvas(4, 1)                 # 128 x 32
    for x in (2, 34, 66, 98, 122):                                # posts
        timber_post(im, x, 8, x + 3, 30)
    for y in (11, 20):                                            # rails
        timber_rail(im, 2, y, 125, y + 2)
    # the signboard: the village and its peaks
    R(im, 40, 1, 63, 17, K_TB_DK)
    R(im, 41, 2, 62, 16, K_TB)
    R(im, 41, 2, 62, 2, K_TB_HI)
    timber_post(im, 50, 17, 53, 21)
    pic = hl.pixmap(SIGN_PICTURE, {'s': K_PAPER, 'w': K_PAPER_HI, 'r': K_ROCK[1], 'l': K_ROCK[2],
                                   't': K_THATCH[1], 'T': K_THATCH[3], 'b': K_TB_DK,
                                   'g': rgb('6c8e7f'), 'G': rgb('506b6b')})
    hl.stamp(im, pic, 42, 3)
    hl.outline(im)
    return im


RIDGE = [(0, 122), (14, 100), (30, 84), (44, 58), (58, 44), (72, 22), (88, 6), (100, 16),
         (112, 12), (126, 36), (142, 52), (156, 78), (172, 96), (191, 120)]


def ridge_top(x):
    for (x0, y0), (x1, y1) in zip(RIDGE, RIDGE[1:]):
        if x0 <= x <= x1:
            return y0 + ((y1 - y0) * (x - x0) * 2 + (x1 - x0)) // (2 * (x1 - x0))
    return 127


def peak():
    im, d = canvas(6, 4)                 # 192 x 128
    px = im.load()
    S, K = K_SNOW, K_ROCK
    top = [ridge_top(x) for x in range(192)]

    def face(x, y):
        """0 a lit west face, 1 a shaded east one, by the spurs falling from the two summits."""
        a, v, b = 88 + (y - 6) // 5, 100 + (y - 16) // 4, 112 + (y - 12) // 3
        return 0 if x < a or v <= x < b else 1

    def treeline(x):
        return min(top[x] + 55, max(top[x] + 7, 80)) + speck(x // 4, 0, 31) % 5

    for x in range(192):
        snow = 30 + speck(x // 3, 0, 32) % 9 + (6 if (x // 7) % 2 else 0)
        for y in range(top[x], 128):
            sh = face(x, y)
            h = y - top[x]
            if y < snow and h < 44:
                c = (S[1] if h > 6 and y > snow - 4 else S[0]) if not sh else (S[3] if y > snow - 5 else S[2])
                if h < 2:
                    c = S[0] if not sh else S[2]
            else:
                stratum = (y + (x // 8) * 2) // 6                  # strata stepping down eastward
                v = (y + (x // 8) * 2) % 6
                if not sh:
                    c = K[1] if stratum % 3 else K[0]
                    if v == 5:
                        c = K[2]
                else:
                    c = K[3] if stratum % 3 else K[2]
                    if v == 5:
                        c = K[4]
                if y < snow + 3:
                    c = S[2] if not sh else S[3]                   # the snow's lower edge, thinned
            px[x, y] = c
    for x0, y0, x1, y1 in ((88, 10, 76, 44), (112, 16, 122, 50), (58, 48, 50, 74), (142, 56, 150, 80)):
        for y in range(y0, y1 + 1):                               # gullies, 1px stepped runs
            x = stepped(x0, y0, x1, y1, y)
            if px[x, y][3]:
                px[x, y] = K[4] if face(x, y) else K[2]
    # the forest: clumps drawn on their own image, kept only on the mountain below the tree line
    trees = hl.canvas(192, 128)
    ramps = (NEEDLE, AUTUMN, NEEDLE, K_GINKGO[2:], NEEDLE, AUTUMN)
    n = 0
    for row, y in enumerate(range(62, 134, 7)):
        for x in range(-4 + (row % 2) * 6, 198, 12):
            if y + 4 < treeline(max(0, min(191, x))):
                continue
            ramp = ramps[(speck(x, row, 33) + row) % len(ramps)]
            foliage(trees, [(x, y, 7 + speck(x, y, 34) % 3, 5)], ramp, 40 + n)
            n += 1
    tp = trees.load()
    for x in range(192):
        t = treeline(x)
        for y in range(top[x], 128):
            if y >= t - 3 and tp[x, y][3] and (y >= t or speck(x, y, 35) < 50):
                px[x, y] = tp[x, y]
    hl.outline(im)
    return im


BEAR = (
    '.##......##.',
    '####....####',
    '############',
    '.##########.',
    '.##o####o##.',
    '.##########.',
    '..###mm###..',
    '..##mmmm##..',
    '...##nn##...',
    '....####....',
)


def bear_sign():
    im, d = canvas(1, 2)                 # 32 x 64
    timber_post(im, 14, 33, 17, 60)
    R(im, 11, 59, 20, 62, K_STONE_LO); R(im, 11, 59, 20, 59, K_STONE)
    R(im, 3, 6, 28, 32, K_STRAW[0])                               # the board
    R(im, 3, 6, 28, 6, K_GINKGO[0])
    R(im, 3, 30, 28, 32, K_STRAW[2]); R(im, 27, 7, 28, 32, K_STRAW[2])
    R(im, 3, 7, 28, 11, K_RED)
    R(im, 3, 7, 28, 7, K_RED_HI); R(im, 3, 11, 28, 11, K_RED_LO)
    R(im, 7, 9, 24, 9, K_PAPER_HI)
    bear = hl.pixmap(BEAR, {'#': K_IRON, 'o': K_PAPER_HI, 'm': K_STRAW[2], 'n': K_IRON})
    hl.stamp(im, bear, 10, 16)
    hl.outline(im)
    return im


# ---------------------------------------------------------------- Toyama
def glass_museum():
    ka = _ka()
    im, d = canvas(6, 6)                 # 192 x 192; the doors are columns 2-3 (x 64-127)
    px = im.load()
    # ---- the roof from above, two rooflights over the atrium
    ka.roof_plan(im, 2, 2, 189, 40)
    for x0 in (70, 100):
        R(im, x0, 10, x0 + 21, 30, K_STEEL[3])
        R(im, x0 + 1, 11, x0 + 20, 29, K_MGLASS[3])
        for x in range(x0 + 1, x0 + 21):
            for y in range(11, 30):
                if (x - x0 + 29 - y) % 9 in (0, 1):
                    px[x, y] = K_MGLASS[2]
        R(im, x0 + 1, 11, x0 + 20, 11, K_GLASS_LO)
        R(im, x0 + 11, 11, x0 + 11, 29, K_STEEL[3])
    # ---- the facade: tall strips of glass and steel in runs of unequal width
    x, i = 6, 0
    while x <= 185:
        w = 3 + speck(i, 0, 41) % 5
        x1 = min(185, x + w - 1)
        glass = i % 2 == 0
        y = 41
        k = 0
        while y <= 149:
            h = 12 + speck(i, k, 42) % 18
            y1 = min(149, y + h - 1)
            for xx in range(x, x1 + 1):
                for yy in range(y, y1 + 1):
                    if glass:
                        tone = K_MGLASS[2] if speck(i, k, 43) % 3 else K_MGLASS[1]
                        if yy - y < 2:
                            c = K_MGLASS[3]                        # each pane's dark head
                        elif (xx - x + y1 - yy) % 11 in (0, 1):
                            c = K_MGLASS[0] if tone == K_MGLASS[1] else K_MGLASS[1]   # the glare, slanted
                        else:
                            c = tone
                    else:
                        tone = K_STEEL[1] if speck(i, k, 44) % 3 else K_STEEL[0]
                        c = K_STEEL[0] if xx == x else (K_STEEL[2] if xx == x1 else tone)
                        if yy == y1:
                            c = K_STEEL[3]
                    px[xx, yy] = c
            y, k = y1 + 1, k + 1
        x, i = x1 + 1, i + 1
    R(im, 4, 41, 187, 43, K_STEEL[3])                             # the coping's shadow
    R(im, 182, 44, 185, 149, K_STEEL[2])
    # ---- the cedar atrium, seen through a tall slot over the doors
    R(im, 78, 48, 113, 149, K_STEEL[3])
    R(im, 80, 50, 111, 149, K_GLASS)
    for j, y in enumerate(range(53, 149, 6)):
        x0 = 82 + (j * 5) % 7
        R(im, x0, y, x0 + 22, y, K_TB_HI)
        R(im, x0, y + 1, x0 + 22, y + 2, K_TB)
        R(im, x0, y + 3, x0 + 22, y + 3, K_TB_LO)
    R(im, 80, 50, 111, 51, K_GLASS_LO)
    # ---- the fascia and its name, the glass ground floor, the doors
    R(im, 2, 150, 189, 160, K_STEEL[3])
    R(im, 2, 150, 189, 150, K_STEEL[0])
    R(im, 2, 160, 189, 160, K_JOINT)
    w, h = hl.text_size('GLASS')
    hl.text(im, 96 - w // 2, 151, 'GLASS', K_STEEL[0], shadow=K_JOINT)
    R(im, 6, 161, 185, 187, K_STEEL[2])
    for x0 in (7, 22, 37, 52, 129, 144, 159, 174):
        pane(d, x0, 162, min(184, x0 + 13) if x0 != 52 else 62, 187)
    R(im, 64, 161, 127, 187, K_STEEL[3])
    for x0 in (66, 96):
        pane(d, x0, 163, x0 + 29, 187, step=8)
        R(im, x0 + 14, 163, x0 + 15, 187, K_STEEL[3])
        R(im, x0 + 12, 174, x0 + 12, 179, K_STEEL[0]); R(im, x0 + 17, 174, x0 + 17, 179, K_STEEL[0])
    R(im, 6, 161, 185, 161, K_STEEL[3])
    ka.stone_foot(d, 2, 189, 188, 191)
    hl.outline(im)
    return im


def tram():
    ka = _ka()
    im, d = canvas(5, 2)                 # 160 x 64, heading west: the head lamp is at the west end
    T = K_TEAL
    # ---- the roof from above: teal, three cars, the equipment boxes and the pantograph
    for i, (xa, xb) in enumerate(((10, 149), (7, 152), (5, 154), (4, 155))):
        R(im, xa, 9 + i, xb, 9 + i, T[0] if i < 2 else T[2])
    R(im, 4, 13, 155, 19, T[0])
    R(im, 4, 13, 155, 13, K_STEEL[0])
    R(im, 4, 19, 155, 19, T[2])
    for x0, x1 in ((18, 46), (112, 140)):
        R(im, x0, 11, x1, 16, K_STEEL[1]); R(im, x0, 11, x1, 11, K_STEEL[0])
        R(im, x0, 16, x1, 16, K_STEEL[3]); R(im, x1 - 1, 11, x1, 16, K_STEEL[2])
        for x in range(x0 + 4, x1, 6):
            R(im, x, 13, x + 1, 14, K_STEEL[3])
    R(im, 72, 8, 88, 12, K_IRON)                                  # the pantograph, stepped
    for k in range(6):
        R(im, 75 + k, 7 - k, 76 + k, 7 - k, K_IRON)
        R(im, 85 - k, 7 - k, 86 - k, 7 - k, K_IRON)
    R(im, 74, 1, 87, 1, K_BLACK)
    # ---- the body: a pale band, the window band, the teal skirt, stepped ends
    R(im, 4, 20, 155, 56, K_STEEL[0])
    R(im, 4, 20, 155, 21, K_STEEL[1])
    R(im, 4, 44, 155, 56, T[1])
    R(im, 4, 44, 155, 44, T[0])
    R(im, 4, 52, 155, 56, T[3])
    R(im, 4, 56, 155, 56, K_JOINT)
    R(im, 150, 22, 155, 56, K_STEEL[1])                           # the east end turned from the light
    R(im, 150, 44, 155, 56, T[3])
    for x0, x1 in ((10, 66), (74, 86), (94, 149)):                # the window band
        R(im, x0, 24, x1, 41, K_STEEL[3])
        pane(d, x0 + 1, 25, x1 - 1, 40)
    for x in (24, 38, 52, 108, 122, 136):
        R(im, x, 25, x, 40, K_STEEL[3])
    for x0 in (28, 112):                                          # doors, dark glass
        R(im, x0, 24, x0 + 19, 54, K_STEEL[3])
        pane(d, x0 + 1, 26, x0 + 9, 52, step=6)
        pane(d, x0 + 11, 26, x0 + 18, 52, step=6)
    for x in (70, 90):                                            # the joints between the cars
        R(im, x, 20, x + 2, 56, K_IRON); R(im, x + 1, 20, x + 1, 56, K_BLACK)
    for y, inset in ((20, 4), (21, 2), (22, 1), (23, 0), (53, 0), (54, 1), (55, 2), (56, 4)):
        R(im, 4, y, 3 + inset, y, (0, 0, 0, 0))                    # the rounded ends, stepped
        R(im, 156 - inset, y, 155, y, (0, 0, 0, 0))
    R(im, 5, 32, 7, 38, K_LAMP); R(im, 5, 32, 7, 32, K_LAMP_HI)   # the head lamp west, the tail east
    R(im, 152, 32, 154, 38, K_RED); R(im, 152, 32, 154, 32, K_RED_HI)
    for x in (22, 56, 104, 138):                                  # wheels under the skirt
        ka.disc(d, x, 58, 4, K_IRON)
        R(im, x - 1, 57, x, 58, K_STONE)
    hl.outline(im)
    return im


def tram_rail():
    """road-plain with a pair of rails let into it, running east-west. Full bleed."""
    im = Image.open(f'{SPR}/road-plain_0_0.png').convert('RGBA')
    px = im.load()
    for y0 in (18, 44):
        for x in range(64):
            px[x, y0] = K_IRON; px[x, y0 + 1] = K_SNOW[1]
            px[x, y0 + 2] = K_STONE; px[x, y0 + 3] = K_IRON
    return im


def tram_stop():
    im, d = canvas(3, 2)                 # 96 x 64
    T = K_TEAL
    # the platform, stone, its pale edge and the tactile strip
    R(im, 2, 54, 93, 62, K_ROCK[0])
    R(im, 2, 54, 93, 54, K_SNOW[1])
    R(im, 2, 58, 93, 62, K_STONE)
    R(im, 2, 61, 93, 62, K_STONE_LO)
    for x in range(5, 92, 6):
        R(im, x, 56, x + 2, 56, K_LAMP)
    for x in range(14, 93, 16):
        R(im, x, 58, x, 60, K_STONE_LO)
    # the back: an opaque pane, a timetable, the bench in front
    R(im, 13, 15, 81, 41, K_STEEL[3])
    pane(d, 14, 16, 80, 40)
    R(im, 47, 16, 47, 40, K_STEEL[3])
    R(im, 64, 19, 77, 38, K_IRON)
    R(im, 65, 20, 76, 37, K_PAPER_HI)
    R(im, 65, 20, 76, 23, T[1])
    R(im, 76, 24, 76, 37, K_PAPER)
    for y in range(26, 37, 3):
        R(im, 67, y, 74, y, K_IRON)
    for x in (10, 82):                                            # posts
        R(im, x, 12, x + 2, 54, K_STEEL[2])
        R(im, x, 12, x, 54, K_STEEL[0])
    R(im, 22, 44, 60, 47, K_TB); R(im, 22, 44, 60, 44, K_TB_HI); R(im, 22, 47, 60, 47, K_TB_LO)
    R(im, 24, 48, 25, 53, K_IRON); R(im, 57, 48, 58, 53, K_IRON)
    # the shelter's roof seen from above: teal, lit west edge, dark east, its front edge
    R(im, 3, 3, 92, 11, T[0])
    for y in range(4, 11, 2):
        R(im, 6, y, 89, y, T[2])
    R(im, 3, 3, 4, 11, K_STEEL[0])
    R(im, 89, 3, 92, 11, T[3])
    R(im, 3, 3, 92, 3, K_STEEL[0])
    R(im, 3, 12, 92, 13, T[3]); R(im, 3, 13, 92, 13, K_JOINT)
    hl.outline(im)
    return im


def ramen_shop():
    ka = _ka()
    im, d = canvas(4, 4)                 # 128 x 128; the door is column 1 (x 32-63)
    kawara(im, d, 0, 3, 127, 36)                                  # the main roof
    # ---- the upper floor: black-stained boards, barred windows, the bowl sign
    R(im, 2, 37, 125, 70, K_BLACK)
    for x in range(7, 124, 6):
        R(im, x, 40, x, 70, K_IRON)
    R(im, 2, 37, 125, 39, K_SOOT)
    R(im, 121, 40, 125, 70, K_IRON)
    for x0 in (9, 47):
        R(im, x0 - 1, 43, x0 + 28, 66, K_SOOT)
        bars(d, x0, 44, x0 + 27, 65, K_BLACK, K_GLASS)
        R(im, x0, 44, x0 + 27, 44, K_GLASS_LO)
        R(im, x0 - 1, 67, x0 + 28, 68, K_TB_DK)
    ka.disc(d, 103, 55, 12, K_SOOT)                               # the sign: a black bowl on a red disc
    ka.disc(d, 103, 55, 11, K_RED)
    for dy in range(-11, 12):
        w = math.isqrt(121 - dy * dy)
        R(im, 103 - w, 55 + dy, 104 - w, 55 + dy, K_RED_HI)
        R(im, 102 + w, 55 + dy, 103 + w, 55 + dy, K_RED_LO)
    for k, (a, b) in enumerate(((95, 111), (95, 111), (96, 110), (97, 109), (99, 107))):
        R(im, a, 55 + k, b, 55 + k, K_IRON)
    R(im, 95, 54, 111, 54, K_BLACK)
    for sx in (99, 103, 107):
        R(im, sx, 47, sx, 48, K_PAPER_HI); R(im, sx + 1, 49, sx + 1, 51, K_PAPER_HI)
    kawara(im, d, 0, 71, 127, 85)                                 # the pent roof
    # ---- the ground floor: black boards, the counter window, the door under its noren
    R(im, 2, 86, 125, 123, K_BLACK)
    for x in range(7, 124, 6):
        R(im, x, 89, x, 123, K_IRON)
    R(im, 2, 86, 125, 88, K_SOOT)
    R(im, 121, 89, 125, 123, K_IRON)
    R(im, 65, 91, 122, 118, K_TB_DK)
    pane(d, 66, 92, 121, 117)
    for x in range(69, 118, 7):                                   # bowls on the counter, stools below
        R(im, x, 103, x + 4, 104, K_SOOT); R(im, x + 1, 105, x + 3, 105, K_SOOT)
        R(im, x, 111, x + 3, 112, K_SOOT); R(im, x + 1, 113, x + 2, 117, K_SOOT)
    R(im, 66, 106, 121, 108, K_TB); R(im, 66, 106, 121, 106, K_TB_HI); R(im, 66, 108, 121, 108, K_TB_LO)
    ka.lattice_doors(d, 34, 89, 61, 123, K_TB_DK, K_TB_LO)
    ka.noren_h(d, 34, 90, 61, 104, K_IRON, K_BLACK, K_SOOT, slits=2, pole=K_TB_DK)
    R(im, 46, 94, 49, 99, K_PAPER)                               # the noren's mark
    R(im, 47, 95, 48, 98, K_IRON)
    # the standing board beside the door, ラーメン down it, and the red lantern
    R(im, 17, 74, 31, 123, K_TB_DK)
    R(im, 18, 75, 30, 121, K_PAPER)
    R(im, 18, 75, 18, 121, K_PAPER_HI)
    R(im, 18, 120, 30, 121, K_PAPER_LO)
    w, h = hl.text_size('ラーメン', vertical=True, pitch=11)
    hl.text(im, 24 - w // 2, 78, 'ラーメン', K_IRON, vertical=True, pitch=11)
    ka.lantern_h(d, 4, 91, 11, 20, K_RED, K_RED_HI, K_RED_LO, mark=K_IRON)
    ka.stone_foot(d, 0, 127)
    hl.outline(im)
    return im


def port_tower():
    ka = _ka()
    im, d = canvas(3, 7)                 # 96 x 224
    px = im.load()
    cx = 48
    # ---- the stone podium in three steps, the door at its centre
    for x0, x1, y0, y1, s in ((10, 85, 190, 203, 1), (6, 89, 204, 213, 2), (2, 93, 214, 221, 3)):
        ka.stonework(im, x0, y0, x1, y1, s)
        R(im, x0, y0, x1, y0, ka.C_ST_HI)
    R(im, 2, 222, 93, 223, ka.C_ST_DK)
    R(im, cx - 9, 199, cx + 8, 221, K_IRON)
    pane(d, cx - 8, 200, cx + 7, 221, step=7)
    R(im, cx, 200, cx, 221, K_IRON)
    # ---- the shaft: plaster, tapering in steps, its east third in shade, a course every 8 rows
    for y in range(76, 190):
        hw = 13 + (y - 76) // 8
        R(im, cx - hw, y, cx + hw - 1, y, K_PAPER_HI)
        R(im, cx + hw * 1 // 3, y, cx + hw - 1, y, K_PAPER)
        if (y - 76) % 8 == 7:
            R(im, cx - hw, y, cx + hw - 1, y, K_PAPER_LO)
    for y in range(90, 186, 24):                                  # a slit on each floor, dark
        R(im, cx - 3, y, cx + 2, y + 10, K_PAPER_LO)
        R(im, cx - 2, y + 1, cx + 1, y + 9, K_GLASS)
        R(im, cx - 2, y + 1, cx + 1, y + 1, K_GLASS_LO)
        px[cx - 1, y + 7] = K_GLARE; px[cx, y + 6] = K_GLARE
    # ---- the gallery: stepped brackets, a slab, its rail
    for i in range(6):
        R(im, cx - 14 - i * 2, 75 - i, cx + 13 + i * 2, 75 - i, K_PAPER_LO if i % 2 else K_PAPER)
    R(im, cx - 30, 65, cx + 29, 69, K_STONE); R(im, cx - 30, 65, cx + 29, 65, K_ROCK[0])
    R(im, cx - 30, 69, cx + 29, 69, K_STONE_LO)
    R(im, cx - 30, 56, cx + 29, 57, K_IRON); R(im, cx - 30, 56, cx + 29, 56, K_BLACK)
    for x in range(cx - 30, cx + 30, 4):
        R(im, x, 58, x, 64, K_IRON)
    R(im, cx + 29, 58, cx + 29, 64, K_IRON)
    # ---- the lamp room: dark glass with its glare, plaster corners
    R(im, cx - 24, 36, cx + 23, 64, K_PAPER_HI)
    R(im, cx + 18, 36, cx + 23, 64, K_PAPER)
    pane(d, cx - 21, 39, cx + 20, 61, step=10)
    for x in range(cx - 14, cx + 20, 7):
        R(im, x, 39, x, 61, K_PAPER)
    R(im, cx - 24, 62, cx + 23, 64, K_PAPER_LO)
    # ---- the cap: kawara stepped in, an eave, a finial in the pack's dim gold
    for i, y0 in enumerate(range(32, 13, -3)):
        hw = 34 - i * 5
        for y in range(y0 - 2, y0 + 1):
            for x in range(cx - hw, cx + hw):
                px[x, y] = roof_tile(x, y)
        R(im, cx - hw, y0 - 2, cx - hw + 1, y0, T_RIDGE_HI)
        R(im, cx - hw, y0, cx + hw - 1, y0, T_EAVE)
    R(im, cx - 35, 33, cx + 34, 35, T_EAVE)
    R(im, cx - 35, 33, cx + 34, 33, T_RIDGE_HI)
    R(im, cx - 1, 6, cx, 12, K_IRON)
    ka.disc(d, cx, 5, 3, K_LAMP)
    R(im, cx - 2, 3, cx - 1, 4, K_LAMP_HI)
    hl.outline(im)
    return im


# ---- inside the gassho farmhouse (issue #517; tools/generate_houses.py GASSHO) ----
def farm_wall(im, x0):
    """One cell's width of the farmhouse's wall (32 x 64) from column x0: a smoke-dark beam,
    earth between posts, a board wainscot. Every wall piece starts from it, so they join."""
    R(im, x0, 0, x0 + 31, 0, K_TB_LO)                             # the beam
    R(im, x0, 1, x0 + 31, 5, K_TB_DK)
    R(im, x0, 6, x0 + 31, 6, K_SOOT)
    for y in range(7, 38):                                        # the earth
        for x in range(x0, x0 + 32):
            c = K_EARTH[3] if y == 7 else K_EARTH[2] if y % 4 == 2 else K_EARTH[1]
            if y > 8 and c == K_EARTH[1] and speck(x - x0, y, 5) < 7:
                c = K_EARTH[0]
            im.putpixel((x, y), c)
    timber_rail(im, x0, 38, x0 + 31, 40)                          # the wainscot
    R(im, x0, 41, x0 + 31, 61, K_TB)
    for x in range(x0 + 6, x0 + 32, 7):
        R(im, x, 41, x, 61, K_TB_DK)
    R(im, x0, 62, x0 + 31, 63, K_TB_DK)
    timber_post(im, x0, 7, x0 + 3, 63)                            # the post


def gassho_in_wall():
    im, _ = canvas(1, 2)
    farm_wall(im, 0)
    return im


def ladder_rails(im, y0, y1, rail, hi, lo):
    """The ladder's two rails, x 8..11 and 20..23, an ink edge either side (x 7, 12, 19, 24)."""
    for a in (8, 20):
        R(im, a - 1, y0, a + 4, y1, K_INK)
        R(im, a, y0, a + 3, y1, rail)
        R(im, a, y0, a, y1, hi)
        R(im, a + 3, y0, a + 3, y1, lo)


def gassho_in_wall_hatch():
    """The wall with the loft's hatch cut through the beam, the ladder running on up it, dim."""
    im, _ = canvas(1, 2)
    farm_wall(im, 0)
    R(im, 5, 0, 26, 33, K_TB)                                     # the frame
    R(im, 5, 0, 6, 31, K_TB_HI)
    R(im, 25, 0, 26, 31, K_TB_LO)
    timber_rail(im, 5, 32, 26, 33)                                # the sill
    R(im, 7, 0, 24, 31, K_SOOT)                                   # the opening, dark
    for y in range(22, 32, 2):
        R(im, 7, y, 24, y, K_GLASS_LO)
    ladder_rails(im, 0, 31, K_TB_LO, K_TB, K_TB_DK)
    for y in (5, 13, 21, 29):
        R(im, 12, y, 19, y + 2, K_TB_LO)
        R(im, 12, y, 19, y, K_TB)
    return im


def gassho_in_ladder():
    """The ladder from the hatch's sill to the floor, its rungs carrying on the hatch's,
    roped off with a paper tag."""
    im, _ = canvas(1, 2)
    for a in (8, 20):
        timber_post(im, a, 0, a + 3, 59)
        R(im, a, 57, a + 3, 59, K_TB_DK)                          # the feet
    for y in range(5, 56, 8):
        timber_rail(im, 12, y, 19, y + 2)
    R(im, 6, 25, 25, 26, K_RED)                                   # the rope, and its tag
    R(im, 6, 25, 25, 25, K_RED_HI)
    R(im, 6, 26, 25, 26, K_RED_LO)
    R(im, 14, 27, 15, 27, K_RED_LO)
    R(im, 12, 28, 17, 33, K_PAPER)
    R(im, 12, 28, 17, 28, K_PAPER_HI)
    R(im, 13, 30, 16, 30, K_PAPER_LO); R(im, 13, 32, 15, 32, K_PAPER_LO)
    hl.outline(im)
    return im


SICKLE = (
    '..ssss..',
    '.s....s.',
    's......s',
    '.......s',
    '.......s',
    '......s.',
    '.....t..',
    '.....t..',
    '.....t..',
    '.....t..',
    '.....t..',
    '.....d..',
)


def snowshoe(im, cx, cy):
    """A round snowshoe: a straw ring with its lashings across it."""
    for y in range(cy - 7, cy + 8):
        for x in range(cx - 7, cx + 8):
            r2 = (x - cx) ** 2 + (y - cy) ** 2
            if 25 <= r2 <= 42:
                im.putpixel((x, y), K_STRAW[1] if x < cx and y < cy else K_STRAW[3])
            elif 16 <= r2 <= 56:
                im.putpixel((x, y), K_INK)
    R(im, cx - 4, cy, cx + 4, cy, K_STRAW[2])
    R(im, cx, cy - 4, cx, cy + 4, K_STRAW[2])
    R(im, cx - 1, cy - 1, cx + 1, cy + 1, K_TB_DK)


def gassho_in_wall_tools():
    """Two cells of wall, and hung from a peg rail: a hoe, a sickle, a two-man saw, a pair of
    round snowshoes, and the museum's paper label."""
    im, _ = canvas(2, 2)
    farm_wall(im, 0)
    farm_wall(im, 32)
    timber_rail(im, 2, 9, 61, 10)                                 # the peg rail
    for x in (6, 17, 27, 47, 55):
        R(im, x, 11, x + 1, 12, K_TB_DK)
    R(im, 5, 11, 8, 36, K_INK)                                    # the hoe: its handle, its blade
    R(im, 6, 12, 7, 33, K_TB); R(im, 6, 12, 6, 33, K_TB_HI)
    R(im, 2, 30, 13, 36, K_INK)
    R(im, 3, 31, 12, 35, K_IRON)
    R(im, 3, 31, 12, 31, K_STEEL[3]); R(im, 3, 35, 12, 35, K_STEEL[2])
    sickle = hl.pixmap(SICKLE, {'s': K_STEEL[1], 't': K_TB, 'd': K_TB_DK})   # the sickle, inked round
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        hl.stamp(im, sickle, 13 + dx, 13 + dy, K_INK)
    hl.stamp(im, sickle, 13, 13)
    R(im, 24, 13, 58, 21, K_INK)                                  # the two-man saw: blade, teeth, a grip each end
    R(im, 28, 14, 54, 19, K_STEEL[1])
    R(im, 28, 14, 54, 14, K_STEEL[0])
    for x in range(28, 55, 2):
        R(im, x, 20, x, 20, K_STEEL[2])
    for a in (25, 55):
        R(im, a, 14, a + 2, 20, K_TB)
        R(im, a, 14, a, 20, K_TB_HI)
    for cx in (40, 54):                                           # the snowshoes, under the saw
        snowshoe(im, cx, 29)
    R(im, 23, 27, 31, 34, K_INK)                                  # the label card
    R(im, 24, 28, 30, 33, K_PAPER)
    R(im, 24, 28, 30, 28, K_PAPER_HI)
    R(im, 25, 30, 29, 30, K_PAPER_LO); R(im, 25, 32, 28, 32, K_PAPER_LO)
    return im


def gassho_in_wall_mino():
    """The wall with a sedge hat on a peg over a straw raincoat in three ragged tiers."""
    im, _ = canvas(1, 2)
    farm_wall(im, 0)
    R(im, 15, 9, 16, 10, K_TB_DK)                                 # the peg
    for y in range(10, 16):                                       # the hat, a flat cone
        x0, x1 = stepped(14, 10, 4, 15, y), stepped(17, 10, 27, 15, y)
        R(im, x0 - 1, y, x1 + 1, y, K_INK)
    for y in range(11, 15):
        x0, x1 = stepped(14, 10, 4, 15, y), stepped(17, 10, 27, 15, y)
        R(im, x0, y, (x0 + x1) // 2, y, K_STRAW[1])
        R(im, (x0 + x1) // 2 + 1, y, x1, y, K_STRAW[3])
    R(im, 15, 10, 16, 10, K_STRAW[0])
    for i, (x0, x1, y0, y1) in enumerate(((9, 22, 16, 23), (7, 24, 22, 30), (5, 26, 29, 37))):
        R(im, x0 - 1, y0, x1 + 1, y1 - 1, K_INK)                  # each tier, strands to a ragged hem
        for x in range(x0, x1 + 1):
            hem = y1 - (1 if (x + i) % 3 == 0 else 0)
            c = K_STRAW[1 + (x - x0) % 4 // 2 + (2 if x > (x0 + x1) // 2 else 0)]
            R(im, x, y0, x, hem, c)
            if hem < y1:
                R(im, x, y1, x, y1, K_INK)
        R(im, x0, y0, x1, y0, K_STRAW[4])
    return im


def gassho_in_trays():
    """A timber rack of five round bamboo trays: mulberry leaves and the silkworms on them."""
    im, _ = canvas(1, 2)
    for a in (3, 26):
        timber_post(im, a, 6, a + 2, 60)
    for y in (14, 24, 34, 44, 54):
        timber_rail(im, 3, y, 28, y + 1)
        R(im, 6, y - 7, 25, y - 1, K_STRAW[2])                    # the tray, its rim lit along the top
        R(im, 7, y - 7, 24, y - 7, K_STRAW[1])
        R(im, 7, y - 6, 24, y - 2, K_TEAL[1])
        for x in range(7, 25):
            for yy in range(y - 6, y - 1):
                n = speck(x, yy, y)
                if n < 22:
                    im.putpixel((x, yy), K_TEAL[0])
                elif n > 88:
                    im.putpixel((x, yy), K_TEAL[3])
                elif (x + yy * 3) % 7 == 0:
                    im.putpixel((x, yy), K_SNOW[0])
        R(im, 6, y - 1, 25, y - 1, K_STRAW[3])
    hl.outline(im)
    return im


def gassho_in_bales():
    """Three rice bales in woven straw, two under one, each lying on its side."""
    im, _ = canvas(1, 1)
    for x0, y0 in ((9, 5), (2, 17), (16, 17)):
        x1, y1 = x0 + 13, y0 + 12
        R(im, x0 + 1, y0, x1 - 1, y1, K_STRAW[1])
        R(im, x0, y0 + 1, x1, y1 - 1, K_STRAW[1])
        R(im, x0 + 1, y0, x1 - 1, y0, K_STRAW[0])                 # lit top, shaded under
        R(im, x0, y1 - 3, x1, y1 - 1, K_STRAW[2])
        R(im, x0 + 1, y1, x1 - 1, y1, K_STRAW[3])
        R(im, x1, y0 + 1, x1, y1 - 1, K_STRAW[3])
        for bx in (x0 + 3, x0 + 7, x0 + 10):                      # the rope bands
            R(im, bx, y0, bx, y1, K_STRAW[4])
    hl.outline(im)
    return im


# ---- inside the Glass Art Museum and the port tower (issue #516; tools/generate_houses.py MUSEUM, TOWER, LOOKOUT)
def museum_wall():
    """The gallery's back wall: a steel head, cedar louvres over dark glass, a pale skirting.
    Fills its box and tiles sideways (every period divides 32)."""
    im, d = canvas(1, 2)                 # 32 x 64
    R(im, 0, 0, 31, 2, K_STEEL[3])
    R(im, 0, 0, 31, 0, K_STEEL[1])
    R(im, 0, 3, 31, 55, K_GLASS)
    for j, y in enumerate(range(3, 55, 6)):     # a course: a lit row, two of board, a shaded row, two of glass
        for yy, c in ((y, K_TB_HI), (y + 1, K_TB), (y + 2, K_TB), (y + 3, K_TB_LO)):
            if yy <= 55:
                R(im, 0, yy, 31, yy, c)
        gap = (j * 13) % 32                     # each board broken by a gap that moves along a course
        R(im, gap, y, min(31, gap + 1), min(55, y + 3), K_GLASS)
        if gap == 31:
            R(im, 0, y, 0, min(55, y + 3), K_GLASS)
    R(im, 0, 56, 31, 56, K_STEEL[0])
    R(im, 0, 57, 31, 62, K_STEEL[1])
    R(im, 0, 63, 31, 63, K_STEEL[3])
    return im


# a float's colours: lit, body, shade
FLOATS = [(K_MGLASS[0], K_MGLASS[1], K_MGLASS[2]), (K_MGLASS[1], K_MGLASS[2], K_MGLASS[3]),
          (K_TEAL[0], K_TEAL[1], K_TEAL[3]), (K_RED_HI, K_RED, K_RED_LO),
          (K_GINKGO[0], K_GINKGO[2], K_GINKGO[3]), (K_SNOW[0], K_SNOW[1], K_SNOW[2])]


def glass_float(im, d, x, y, r, k):
    """A glass float: a disc, its shade lower right, a lit pixel upper left."""
    lit, body, shade = FLOATS[k % len(FLOATS)]
    ka = _ka()
    ka.disc(d, x + 1, y + 1, r, shade)
    ka.disc(d, x, y, r, body)
    R(im, x - r // 2, y - r // 2, x - r // 2, y - r // 2, lit)


def museum_boat():
    """Chihuly's float boat: a wooden rowing boat heaped with glass floats on a black gloss dais."""
    im, d = canvas(3, 2)                 # 96 x 64
    R(im, 2, 22, 93, 55, K_SOOT)
    R(im, 2, 56, 93, 61, K_BLACK)
    R(im, 2, 22, 93, 22, K_IRON)
    for x, y in ((8, 26), (9, 27), (78, 48), (79, 49), (85, 30), (20, 50)):     # the gloss
        R(im, x, y, x, y, K_GLARE)
    cy, hh = 28, 12

    def span(y, inset=0):
        dy = abs(y - cy)
        return 10 + dy * dy // 16 + inset, 86 - dy * dy * 3 // 16 - dy - inset

    for y in range(cy - hh, cy + hh + 1):           # the hull's side, under the gunwale
        x0, x1 = span(y)
        R(im, x0, y + 4, x1, y + 4, K_TB)
    for y in range(cy - hh, cy + hh + 1):
        x0, x1 = span(y)
        R(im, x0, y, x1, y, K_TB_HI)
    for y in range(cy - hh + 2, cy + hh - 1):
        x0, x1 = span(y, 2)
        if x1 > x0:
            R(im, x0, y, x1, y, K_TB_DK)
    k = 0
    for y in range(cy - 8, cy + 10, 5):             # the heap, row by row
        x0, x1 = span(y, 4)
        for x in range(x0 + 2, x1 - 1, 6):
            r = 2 + speck(x, y, 5) % 3
            glass_float(im, d, x + speck(x, y, 6) % 3, y, r, k + speck(x, y, 7) % 6)
            k += 1
    for x, y, r, kk in ((14, 50, 3, 3), (30, 52, 2, 0), (52, 49, 4, 4), (70, 52, 3, 2), (88, 46, 2, 5)):
        glass_float(im, d, x, y, r, kk)             # rolled onto the dais, each over its reflection
        R(im, x, y + r + 2, x, y + r + 2, K_GLARE)
    hl.outline(im)
    return im


def museum_reeds():
    """Glass reeds rising from a cedar log in the foot cell."""
    im, d = canvas(1, 2)                 # 32 x 64
    R(im, 3, 48, 28, 60, K_TB)
    R(im, 3, 48, 28, 49, K_TB_HI)
    R(im, 3, 59, 28, 60, K_TB_LO)
    for y in (52, 56):
        R(im, 10, y, 27, y, K_TB_DK)
    R(im, 3, 48, 8, 60, K_TB_HI)                    # the end grain: rings
    R(im, 4, 50, 7, 58, K_TB_LO)
    R(im, 5, 52, 6, 56, K_TB)
    for i, (x, top, lean) in enumerate(((6, 18, 0), (9, 8, 1), (11, 26, 0), (13, 4, 0), (15, 14, -1),
                                         (17, 22, 0), (19, 10, 0), (21, 28, 1), (23, 16, 0), (25, 30, -1))):
        for y in range(top, 50):
            xx = x + (stepped(0, top, lean, 50, y) if lean else 0)
            c0, c1 = (K_MGLASS[0], K_MGLASS[0]) if y < top + 2 else (K_MGLASS[1], K_MGLASS[2])
            R(im, xx, y, xx, y, c0)
            R(im, xx + 1, y, xx + 1, y, c1)
    hl.outline(im)
    return im


def plinth(im):
    """A white plinth in the foot cell, its label card on the front."""
    R(im, 6, 40, 25, 61, K_SNOW[1])
    R(im, 6, 40, 25, 43, K_SNOW[0])
    R(im, 22, 44, 25, 61, K_SNOW[2])
    R(im, 9, 50, 17, 55, K_PAPER)
    R(im, 10, 51, 15, 51, K_INK)
    R(im, 10, 53, 13, 53, K_INK)


def museum_work_a():
    """A tall vase, amber to red, on its plinth."""
    im, d = canvas(1, 2)                 # 32 x 64
    plinth(im)
    ramp = [K_GINKGO[0], K_GINKGO[2], K_GINKGO[3], K_RED_HI, K_RED, K_RED_LO, K_RED_LO]
    cx = 16
    for y in range(10, 41):
        hw = 4 if y < 12 else 2 if y < 18 else min(7, 2 + (y - 17)) if y < 30 else max(3, 7 - (y - 33)) if y > 33 else 7
        band = (y - 10) * 6 // 31
        R(im, cx - hw, y, cx + hw - 1, y, ramp[band])
        R(im, cx + hw // 3, y, cx + hw - 1, y, ramp[band + 1])          # its east third in shade
        if 18 <= y <= 34:
            R(im, cx - hw + 1, y, cx - hw + 1, y, K_SNOW[0])     # the glare down its west side
    hl.outline(im)
    return im


def museum_work_b():
    """A wide fluted sea-form bowl with a white lip, on its plinth."""
    im, d = canvas(1, 2)                 # 32 x 64
    plinth(im)
    cx = 16
    for y in range(20, 41):
        hw = 11 - (y - 22) * 8 // 16 if y >= 22 else 11
        hw = max(3, hw)
        for x in range(cx - hw, cx + hw):
            flute = ((x - cx + 16) // 3) % 2
            if y < 24:
                c = K_TEAL[3]                                    # the bowl's inside
            elif x >= cx + hw - hw // 3:
                c = K_TEAL[3] if flute else K_MGLASS[3]
            else:
                c = K_TEAL[1] if flute else K_MGLASS[1]
            R(im, x, y, x, y, c)
    for x in range(cx - 11, cx + 11):
        R(im, x, 20 + ((x - cx + 16) // 3) % 2, x, 21, K_SNOW[0])   # the lip, wavy
    R(im, cx - 8, 26, cx - 8, 30, K_MGLASS[0])
    hl.outline(im)
    return im


def museum_desk():
    """The reception desk from the visitors' side: a white top over cedar slats; floor guides,
    the INFO plate and a small blue vase on it."""
    im, d = canvas(2, 1)                 # 64 x 32
    R(im, 22, 0, 47, 11, K_GLASS)                     # the plate, standing at the back
    R(im, 22, 0, 47, 0, K_GLARE)
    w, h = hl.text_size('INFO')
    hl.text(im, 35 - w // 2, 1, 'INFO', K_STEEL[0])
    R(im, 2, 11, 61, 15, K_SNOW[0])
    R(im, 2, 11, 61, 11, K_SNOW[1])
    for x in range(2, 62):
        R(im, x, 16, x, 29, (K_TB_HI, K_TB, K_TB, K_TB_LO)[(x - 2) % 4])
    R(im, 2, 29, 61, 29, K_TB_DK)
    R(im, 7, 6, 18, 12, K_PAPER)                       # the floor guides, a stack
    for y in (8, 10):
        R(im, 7, y, 18, y, K_PAPER_LO)
    R(im, 53, 4, 55, 5, K_MGLASS[1])                   # the vase
    R(im, 52, 6, 56, 12, K_MGLASS[2])
    R(im, 52, 6, 52, 11, K_MGLASS[0])
    R(im, 56, 7, 56, 12, K_MGLASS[3])
    hl.outline(im)
    return im


def tower_wall(im, w):
    """The tower lobby's wall, `w` wide: a dark beam, the shaft's plaster, the podium's stone as a dado."""
    ka = _ka()
    px = im.load()
    R(im, 0, 0, w - 1, 0, K_TB)
    R(im, 0, 1, w - 1, 2, K_TB_LO)
    R(im, 0, 3, w - 1, 3, K_TB_DK)
    for y in range(4, 34):
        for x in range(w):
            c = K_PAPER_LO if (y - 4) % 8 == 7 else K_PAPER if speck(x % 32, y, 51) < 12 else K_PAPER_HI
            px[x, y] = c
    ka.stonework(im, 0, 34, w - 1, 61, 1)
    R(im, 0, 34, w - 1, 34, ka.C_ST_HI)
    R(im, 0, 62, w - 1, 63, ka.C_ST_DK)


def tower_in_wall():
    im, d = canvas(1, 2)                 # 32 x 64
    tower_wall(im, 32)
    return im


def tower_board():
    """The wall, with a framed notice of the tower: up the lift."""
    im, d = canvas(1, 2)                 # 32 x 64
    tower_wall(im, 32)
    R(im, 4, 8, 27, 30, K_TB)
    R(im, 4, 8, 27, 8, K_TB_HI)
    R(im, 6, 10, 25, 28, K_PAPER)
    R(im, 9, 12, 12, 14, K_IRON)                        # the tower: a dark cap, a white shaft
    R(im, 9, 15, 12, 25, K_PAPER_HI)
    R(im, 8, 26, 13, 26, K_STONE)
    R(im, 18, 12, 18, 17, K_RED)                        # an up arrow
    R(im, 17, 13, 19, 13, K_RED); R(im, 16, 14, 16, 14, K_RED); R(im, 20, 14, 20, 14, K_RED)
    for y, x1 in ((20, 23), (23, 22), (26, 23)):
        R(im, 16, y, x1, y, K_INK)
    return im


def tower_lift():
    """The lift on the lobby's back wall, its doors open on a lit cabin."""
    im, d = canvas(2, 2)                 # 64 x 64
    tower_wall(im, 64)
    R(im, 8, 6, 55, 63, K_STEEL[3])
    R(im, 10, 12, 53, 63, K_STEEL[2])                    # the cabin's back panels
    for x in (24, 39):
        R(im, x, 18, x, 51, K_STEEL[3])
    R(im, 20, 14, 43, 16, K_SNOW[0])                     # the ceiling light
    R(im, 16, 40, 47, 40, K_STEEL[0])                    # the handrail
    R(im, 10, 52, 53, 63, K_STEEL[0])                    # its floor
    for x0 in (10, 48):                                  # a leaf at each side
        R(im, x0, 12, x0 + 5, 63, K_STEEL[1])
        R(im, x0, 12, x0, 63, K_STEEL[0])
        R(im, x0 + 5, 12, x0 + 5, 63, K_STEEL[2])
    R(im, 27, 7, 36, 10, K_IRON)                         # the indicator, going up
    for x, y in ((31, 8), (32, 8), (30, 9), (33, 9)):
        R(im, x, y, x, y, K_LAMP)
    R(im, 58, 24, 61, 31, K_STEEL[3])                    # the call button
    R(im, 59, 25, 60, 30, K_STEEL[1])
    R(im, 59, 26, 60, 27, K_LAMP)
    return im


def tower_sill():
    """The lift's doorway seen from inside the lookout: a grooved sill and the cabin's lit floor."""
    im, d = canvas(2, 1)                 # 64 x 32
    R(im, 0, 0, 63, 7, K_STEEL[2])
    R(im, 0, 0, 63, 0, K_STEEL[0])
    R(im, 0, 4, 63, 4, K_STEEL[3])
    R(im, 0, 8, 63, 17, K_STEEL[0])
    for x in range(0, 64, 2):
        R(im, x, 18, x, 18, K_STEEL[0])
    for x in range(1, 64, 2):
        R(im, x, 18, x, 18, K_SNOW[0])
    R(im, 0, 19, 63, 31, K_SNOW[0])
    for x in range(10, 56, 9):
        R(im, x, 12, x, 12, K_STEEL[1])
    for x0 in (0, 59):
        R(im, x0, 0, x0 + 4, 31, K_STEEL[2])
        R(im, x0, 0, x0, 31, K_STEEL[1])
        R(im, x0 + 4, 0, x0 + 4, 31, K_STEEL[3])
    return im


# the Tateyama range across the four panes: (x, top row), walked with `stepped`
TATEYAMA = [(0, 30), (22, 24), (40, 27), (62, 20), (84, 25), (104, 18), (126, 22), (150, 14), (166, 19),
            (180, 16), (198, 24), (220, 21), (240, 27), (255, 29)]
SNOWLINE = 31                            # rows below it are rock
# one step lighter within a colour's own ramp: the glare on the glass
LIGHTER = {K_MGLASS[3]: K_MGLASS[2], K_MGLASS[2]: K_MGLASS[1], K_MGLASS[1]: K_MGLASS[0], K_MGLASS[0]: K_WATER,
           K_WATER: K_SNOW[0], K_SNOW[3]: K_SNOW[2], K_SNOW[2]: K_SNOW[1], K_SNOW[1]: K_SNOW[0],
           K_ROCK[2]: K_ROCK[1], K_ROCK[1]: K_ROCK[0], K_TEAL[3]: K_TEAL[2], K_RED_LO: K_RED, K_RED: K_RED_HI,
           K_SOOT: K_IRON, K_IRON: K_BLACK}
_VIEW = []


def tower_view():
    """The lookout's window wall, drawn once (256 x 96) and cut in four: the sky, the Tateyama range,
    the far shore, the bay and the port, behind a beam, mullions and a plaster sill."""
    if _VIEW:
        return _VIEW[0]
    im, d = canvas(8, 3)
    px = im.load()
    # the sky in three bands, a dithered row between each
    for y in range(6, 40):
        for x in range(256):
            band = 0 if y < 14 else 1 if y < 23 else 2
            if y in (14, 23) and x % 2:
                band -= 1
            px[x, y] = (K_MGLASS[1], K_MGLASS[0], K_WATER)[band]
    for x0, x1, y in ((30, 61, 10), (170, 195, 8)):     # flat clouds
        R(im, x0, y, x1, y + 2, K_SNOW[0])
        R(im, x0 + 5, y - 2, x1 - 8, y - 1, K_SNOW[0])
        R(im, x0 + 2, y + 3, x1 - 2, y + 3, K_SNOW[1])
    # the range: snow on the west faces, shade on the east, rock below the snow line, haze at its foot
    for (x0, y0), (x1, y1) in zip(TATEYAMA, TATEYAMA[1:]):
        for x in range(x0, x1 + 1 if x1 == 255 else x1):
            top = y0 + (y1 - y0) * (x - x0) // (x1 - x0)
            east = y1 > y0                               # the slope falls to the east: a shaded face
            for y in range(top, 40):
                if y >= 37:
                    c = K_SNOW[3]
                elif y < SNOWLINE + speck(x // 3, 0, 52) % 4:
                    c = (K_SNOW[1] if y - top < 3 else K_SNOW[2]) if east else K_SNOW[0]
                else:
                    c = K_ROCK[2] if east else K_ROCK[1]
                px[x, y] = c
    R(im, 0, 40, 255, 41, K_TEAL[2])                     # the far shore
    R(im, 0, 42, 255, 42, K_TEAL[3])
    for y0, y1, c in ((43, 49, K_MGLASS[0]), (50, 57, K_MGLASS[1]), (58, 67, K_MGLASS[2]), (68, 83, K_MGLASS[3])):
        R(im, 0, y0, 255, y1, c)                         # the bay, pale to deep
    for y in range(44, 82, 3):
        for x in range(0, 256, 4):
            if speck(x, y, 53) < 6:
                R(im, x, y, x + 2, y, K_SNOW[0])         # glints
    # pane 1: the quay and a crane
    R(im, 0, 72, 63, 83, K_STONE)
    R(im, 0, 72, 63, 72, K_ROCK[0])
    R(im, 0, 82, 63, 83, K_STONE_LO)
    R(im, 12, 40, 14, 71, K_RED)                         # the crane's mast, its jib, its cable
    R(im, 12, 40, 12, 71, K_RED_HI)
    R(im, 6, 40, 44, 42, K_RED)
    R(im, 6, 40, 44, 40, K_RED_HI)
    R(im, 38, 43, 38, 58, K_SOOT)
    R(im, 36, 59, 40, 61, K_SOOT)
    R(im, 14, 64, 22, 71, K_SOOT)                        # its cab
    # pane 2: a moored freighter, a white bridge and a funnel
    R(im, 68, 66, 124, 75, K_RED)
    R(im, 68, 66, 124, 66, K_RED_HI)
    R(im, 70, 74, 122, 75, K_RED_LO)
    R(im, 70, 76, 122, 77, K_SOOT)
    R(im, 106, 54, 118, 65, K_SNOW[0])
    R(im, 117, 54, 118, 65, K_SNOW[1])
    for x in range(108, 117, 3):
        R(im, x, 57, x + 1, 58, K_IRON)
    R(im, 100, 48, 104, 65, K_SOOT)
    R(im, 100, 50, 104, 51, K_RED)
    for x in range(74, 98, 8):                           # its containers
        R(im, x, 60, x + 6, 65, K_MGLASS[2] if x % 16 else K_RED_LO)
    # pane 3: open water and a fishing boat
    R(im, 150, 64, 168, 67, K_SNOW[0])
    R(im, 150, 67, 168, 67, K_SNOW[1])
    R(im, 152, 68, 166, 68, K_SOOT)
    R(im, 156, 58, 160, 63, K_SNOW[1])
    R(im, 158, 50, 158, 57, K_IRON)
    # pane 4: the breakwater and its red light
    R(im, 192, 70, 255, 74, K_STONE)
    R(im, 192, 70, 255, 70, K_ROCK[0])
    R(im, 192, 74, 255, 74, K_STONE_LO)
    R(im, 236, 54, 241, 69, K_RED)
    R(im, 236, 54, 236, 69, K_RED_HI)
    R(im, 241, 54, 241, 69, K_RED_LO)
    R(im, 235, 52, 242, 53, K_SNOW[0])
    # each pane's glass: two slanted glares
    for n in range(4):
        for gx, ln in ((n * 64 + 10, 14), (n * 64 + 16, 8)):
            for t in range(ln):
                x, y = gx + t, 70 - t * 4
                for yy in (y, y + 1, y + 2, y + 3):
                    if 6 <= yy <= 83 and px[x, yy][:3] in LIGHTER:
                        px[x, yy] = LIGHTER[px[x, yy][:3]]
    # the wall's beam, the sill, the mullions
    R(im, 0, 0, 255, 1, K_TB)
    R(im, 0, 2, 255, 4, K_TB_LO)
    R(im, 0, 5, 255, 5, K_TB_DK)
    R(im, 0, 84, 255, 85, K_PAPER_HI)
    R(im, 0, 86, 255, 93, K_PAPER)
    R(im, 0, 94, 255, 95, K_PAPER_LO)
    for n in range(4):
        R(im, n * 64, 6, n * 64, 83, K_IRON)
        R(im, n * 64 + 1, 6, n * 64 + 1, 83, K_BLACK)
        R(im, n * 64 + 62, 6, n * 64 + 62, 83, K_BLACK)
        R(im, n * 64 + 63, 6, n * 64 + 63, 83, K_IRON)
    _VIEW.append(im)
    return im


def tower_window(n):
    """The builder of pane `n` (1..4) of the lookout's window wall."""
    def build():
        return tower_view().crop(((n - 1) * 64, 0, n * 64, 96))
    return build


SPRITES = {      # key: (builder, scale, tileNames label)
    'kanazawa-ishikawa-gate_0_0': (ishikawa_gate, 2, 'kanazawa-ishikawa-gate'),
    'kanazawa-kotoji_0_0': (kotoji, 2, 'kanazawa-kotoji'),
    'kanazawa-chaya-a_0_0': (chaya((INDIGO, INDIGO_HI, WHITE), (0, 2)), 2, 'kanazawa-chaya-a'),
    'kanazawa-chaya-b_0_0': (chaya((CREAM, WHITE, BENGARA), (1, 2, 3)), 2, 'kanazawa-chaya-b'),
    'kanazawa-whisky-bar_0_0': (whisky_bar, 2, 'kanazawa-whisky-bar'),
    'kanazawa-canal-bridge_0_0': (canal_bridge, 2, 'kanazawa-canal-bridge'),
    'hokuriku-ginkgo_0_0': (ginkgo, 2, 'hokuriku-ginkgo'),
    'shirakawa-gassho_0_0': (gassho(5, 5), 2, 'shirakawa-gassho'),
    'shirakawa-gassho-small_0_0': (gassho(4, 4), 2, 'shirakawa-gassho-small'),
    'shirakawa-paddy_0_0': (paddy, 2, 'shirakawa-paddy'),
    'shirakawa-hasa_0_0': (hasa, 2, 'shirakawa-hasa'),
    'shirakawa-bridge_0_0': (suspension_bridge, 2, 'shirakawa-bridge'),
    'shirakawa-lookout_0_0': (lookout, 2, 'shirakawa-lookout'),
    'shirakawa-peak_0_0': (peak, 2, 'shirakawa-peak'),
    'shirakawa-bear-sign_0_0': (bear_sign, 2, 'shirakawa-bear-sign'),
    'gassho-in-wall_0_0': (gassho_in_wall, 2, 'gassho-in-wall'),
    'gassho-in-wall-hatch_0_0': (gassho_in_wall_hatch, 2, 'gassho-in-wall-hatch'),
    'gassho-in-wall-tools_0_0': (gassho_in_wall_tools, 2, 'gassho-in-wall-tools'),
    'gassho-in-wall-mino_0_0': (gassho_in_wall_mino, 2, 'gassho-in-wall-mino'),
    'gassho-in-ladder_0_0': (gassho_in_ladder, 2, 'gassho-in-ladder'),
    'gassho-in-trays_0_0': (gassho_in_trays, 2, 'gassho-in-trays'),
    'gassho-in-bales_0_0': (gassho_in_bales, 2, 'gassho-in-bales'),
    'toyama-glass-museum_0_0': (glass_museum, 2, 'toyama-glass-museum'),
    'toyama-tram_0_0': (tram, 2, 'toyama-tram'),
    'toyama-tram-rail_0_0': (tram_rail, 1, 'toyama-tram-rail'),
    'toyama-tram-stop_0_0': (tram_stop, 2, 'toyama-tram-stop'),
    'toyama-ramen_0_0': (ramen_shop, 2, 'toyama-ramen'),
    'toyama-port-tower_0_0': (port_tower, 2, 'toyama-port-tower'),
    'toyama-museum-in-wall_0_0': (museum_wall, 2, 'toyama-museum-in-wall'),
    'toyama-museum-in-boat_0_0': (museum_boat, 2, 'toyama-museum-in-boat'),
    'toyama-museum-in-reeds_0_0': (museum_reeds, 2, 'toyama-museum-in-reeds'),
    'toyama-museum-in-work-a_0_0': (museum_work_a, 2, 'toyama-museum-in-work-a'),
    'toyama-museum-in-work-b_0_0': (museum_work_b, 2, 'toyama-museum-in-work-b'),
    'toyama-museum-in-desk_0_0': (museum_desk, 2, 'toyama-museum-in-desk'),
    'toyama-tower-in-wall_0_0': (tower_in_wall, 2, 'toyama-tower-in-wall'),
    'toyama-tower-in-board_0_0': (tower_board, 2, 'toyama-tower-in-board'),
    'toyama-tower-in-lift_0_0': (tower_lift, 2, 'toyama-tower-in-lift'),
    'toyama-tower-in-sill_0_0': (tower_sill, 2, 'toyama-tower-in-sill'),
    'toyama-tower-in-window-1_0_0': (tower_window(1), 2, 'toyama-tower-in-window-1'),
    'toyama-tower-in-window-2_0_0': (tower_window(2), 2, 'toyama-tower-in-window-2'),
    'toyama-tower-in-window-3_0_0': (tower_window(3), 2, 'toyama-tower-in-window-3'),
    'toyama-tower-in-window-4_0_0': (tower_window(4), 2, 'toyama-tower-in-window-4'),
}

# Flat decks you walk ON: Non-Collidables with a depth nudge that puts them over
# the Water layer and under everyone standing on them (the asahikawa-bridge
# recipe, see generate_hokkaido.FLAT).
FLAT = {'kanazawa-canal-bridge_0_0': -200, 'shirakawa-bridge_0_0': -200}
# Worth looking up at (config game.lookUp.sprites: family -> 0 for a one-sprite landmark)
LOOK_UP = {'toyama-port-tower': 0}


def main():
    built = {}
    for key, (fn, scale, _) in SPRITES.items():
        im = fn()
        if scale != 1:
            im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        _ka().save_png(im, f'{SPR}/{key}.png')
        built[key] = im
        print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')

    cfg = json.load(open('config.json'))
    for key, (_, _, label) in SPRITES.items():
        im = built[key]
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 32 / im.width, 'anchorY': 32 / im.height}
        if key in FLAT:
            cfg['spriteMetadata'][key]['depthBias'] = FLAT[key]
        cfg.setdefault('tileNames', {})[key] = label
    cfg['game'].setdefault('lookUp', {}).setdefault('sprites', {}).update(LOOK_UP)
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)

    if '--preview' in sys.argv:
        out = sys.argv[sys.argv.index('--preview') + 1]
        ims = list(built.values())
        rows, row, width = [], [], 0
        for im in ims:                                            # wrap the sheet at ~1500px
            if width + im.width > 1500 and row:
                rows.append(row); row, width = [], 0
            row.append(im); width += im.width + 16
        rows.append(row)
        heights = [max(i.height for i in r) + 16 for r in rows]
        sheet = Image.new('RGBA', (1540, sum(heights) + 16), rgb('83af6f'))
        y = 16
        for r, h in zip(rows, heights):
            x = 16
            for im in r:
                sheet.alpha_composite(im, (x, y + h - 16 - im.height)); x += im.width + 16
            y += h
        sheet.save(out)
        print('preview ->', out)


if __name__ == '__main__':
    main()
