#!/usr/bin/env python3
"""generate_osaka_art.py — draw Osaka's own buildings and street pieces (issue #219).

Osaka had three sprites of its own (the Dotonbori arch and wheel, and a
line-art Tsutenkaku) and filled the rest with the shared high-rises and
townhouses, the same kit on two greys either side of the canal. These are the
pieces its three areas are rebuilt from, drawn the way generate_sapporo_art.py
draws Sapporo's: shaded pixel art in the GuttyKreum palette, at half size (one
drawn pixel = one pixel of a 32px tile) and pixel-doubled, lit from the left,
with a 1px ink outline. Osaka is loud, warm and edible, and it is mid November:
no snow. Every name and mascot on a sign is invented; there is no real brand
artwork (no running man, no crab logo, no drummer doll, no lucky imp, no
scowling chef).

Station front (a threshold)
  osaka-station-front_0_0      10x6  Osaka Station as its roof: one sloping
                                     plane of glass wider than the building,
                                     on steel trees; the deck, a gold clock, a
                                     train; four shop bays and the doors
  osaka-wheel-mall_0_0          5x7  a brick mall, a red wheel in its flat roof
                                     (both in the house look: #429, part of #296)
Dotonbori (the canal)
  osaka-crab-restaurant_0_0     4x5  a seafood restaurant under a giant
                                     mechanical crab (riveted, steel joints)
  osaka-takoyaki-stand_0_0      4x4  a takoyaki stand under a giant octopus in
                                     a headband; a steaming griddle, a queue rope
  osaka-gyoza-izakaya_0_0       4x5  an izakaya, a giant plate of gyoza on its roof
  osaka-sprinter-billboard_0_0  6x6  the great neon board on a gantry over a
                                     diner: an invented hurdler, DASH!
  osaka-dragon-ramen_0_0        4x5  a ramen shop; a blue dragon has come
                                     through the sign, tail out of the roof
  osaka-okonomiyaki-front_0_0   3x4  charred boards and copper under a giant
                                     pancake on an iron plate and two turners
  osaka-sign-tower-a_0_0        3x7  a tenant building: a lit floor per bar,
  osaka-sign-tower-b_0_0        4x6  blade signs down both edges, a roof sign
  osaka-boat-pier_0_0           3x3  the river cruise's booth and gangway gate
  osaka-boat-landing_0_0        3x2  (ground) the gangway and a floating stage
  osaka-river-boat_0_0          4x2  the sightseeing boat, moored
  osaka-neon-lanterns_0_0       1x3  a pole of small neon signs; the key holds
                                     `-lanterns`, so DayNight gives it a halo
  osaka-canal-rail_0_0          1x1  the canal's low railing, a span, and
  osaka-canal-rail-post_0_0     1x1  its lamp post; a string of bulbs on both
  osaka-quay-wall_0_0           1x1  (ground) the stone embankment for the
  osaka-quay-wall-drain_0_0     1x1  first water row; one with an outfall
  osaka-queue-rope_0_0          1x1  brass posts and a red rope, tiling
  osaka-menu-board_0_0          1x1  an A-frame menu board
  osaka-boardwalk-autotile_*         the canal promenade: dark ironwood planks
                                     running east-west, a steel edge with studs
                                     (house look, #427)
Shinsekai
  osaka-tsutenkaku_0_0         8x13  Tsutenkaku in shaded steel, open lattice
                                     you see through, on the placeholder's
                                     exact silhouette and cells
  osaka-oni-kushikatsu_0_0      4x5  a kushikatsu shop, the huge scowling oni
                                     sat on its roof: tiger skin, iron club,
                                     one skewer
  osaka-retro-arcade_0_0        4x5  a retro game arcade: GAME as a pink tube,
                                     cabinets behind dark glass, a giant
                                     joystick on the roof
  osaka-shooting-gallery_0_0    3x4  a cork-gun gallery: a giant target and rifle
  osaka-shogi-parlour_0_0       3x4  a shogi parlour under a giant shogi piece
  osaka-tachinomi_0_0           3x4  a standing bar in tin and timber
  osaka-shinsekai-arch_0_0      5x4  the street's arch: SHINSEKAI letter by
                                     letter in discs, lanterns; walk through
  osaka-lucky-idol_0_0          2x3  an invented lucky idol: a round gold owl
                                     painted like a daruma, on a plinth
  osaka-fugu-lantern_0_0        2x3  a giant paper pufferfish hung from a post
  osaka-fugu-sign_0_0           2x2  the same fish on a wall bracket
  osaka-gacha-row_0_0           2x2  eight capsule machines, two high
  osaka-gacha-single_0_0        1x2  two capsule machines, one on the other
  osaka-shinsekai-lanterns_0_0  1x2  a post of paper lanterns (halo)
  osaka-beer-crates_0_0         1x1  stacked bottle crates
  osaka-retro-paving-autotile_*      retro tiled paving: cream and rose
                                     checker, teal insets, a dark red border

Shinsekai's fronts and street pieces (all of the list above but the
Tsutenkaku and the arch) and the two ground families are in the house look
(#427, part of #296): the sheets' colours only, rectangles and pixels, roofs
seen from above, dark glass, lamps in the pack's dim gold, a navy outline,
drawn in the section between the two #427 markers. The station front,
Dotonbori, the arch and the tower are not yet.

This tool writes the PNGs into assets/sprites/ and registers in config.json
only the families in PLACED, the ones generate_osaka.py places (spriteMetadata
with their night glows, and tileNames; roomgen gives them palette slots on first
use, issues #396, #397), and LOOK_UP. The placed pieces have prefabs in
tools/make_prefabs.py (colliders as `solid` below, except that the sign tower
and the arcade keep the two-row roof). Drawn but not placed: the station front,
the wheel mall, the takoyaki stand, the sprinter billboard, sign tower B, the
boat landing and river boat, the quay wall. tsutenkaku_0_0 (the placeholder) is
not touched, and is no longer on the map: Osaka stands osaka-tsutenkaku_0_0.

Deterministic (no randomness, no clock): two runs give byte-identical files.
Needs a python3 with Pillow (plain python3 on this machine has none; use
/Library/Developer/CommandLineTools/usr/bin/python3) and its three sibling
tools, which it imports: generate_hokkaido, generate_sapporo_art,
generate_kanazawa_art. Drawing the sprites needs nothing else; --sheet and
--scenes also READ existing sprites from assets/sprites/ (ground tiles, water,
the player, a few buildings), so they only work inside the repo. Run from gamev2/:
    python3 tools/generate_osaka_art.py [--sheet sheet.png] [--scenes dir] [--manifest out.json]
"""
import json
import math
import os
import sys
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_hokkaido import (rgb, canvas, outline, CLEAR, INK, NAVY,                     # noqa: E402
                               RED, RED_HI, RED_LO, RED_DK, CREAM, CREAM_LO, CREAM_DK,
                               WHITE, GLASS, GLASS_HI, GLASS_DK,
                               WOOD, WOOD_LO, WOOD_DK, STONE, STONE_LO, STONE_DK,
                               GOLD, AMBER)
from generate_sapporo_art import glyphs, glass_door, lantern, star                         # noqa: E402
from generate_kanazawa_art import FONT as _FONT, KANA as _KANA, h3, shade, night, save_png  # noqa: E402
import art_register                                                                         # noqa: E402
import house_look as hl                                                                     # noqa: E402
from generate_sendai_art import pane, roof_tile                                             # noqa: E402

SPR = 'assets/sprites'
# what generate_osaka.py places (issues #396, #397), and so what main() registers in config.json
PLACED = ('osaka-boardwalk-autotile', 'osaka-retro-paving-autotile',
          'osaka-crab-restaurant', 'osaka-okonomiyaki-front',
          'osaka-gyoza-izakaya', 'osaka-dragon-ramen', 'osaka-oni-kushikatsu', 'osaka-retro-arcade',
          'osaka-shogi-parlour', 'osaka-shooting-gallery', 'osaka-tachinomi', 'osaka-shinsekai-arch',
          'osaka-tsutenkaku', 'osaka-boat-pier', 'osaka-canal-rail', 'osaka-canal-rail-post',
          'osaka-neon-lanterns', 'osaka-shinsekai-lanterns', 'osaka-queue-rope', 'osaka-menu-board',
          'osaka-beer-crates', 'osaka-lucky-idol', 'osaka-fugu-lantern', 'osaka-fugu-sign',
          'osaka-gacha-row', 'osaka-gacha-single')
# Tall enough to look up at: sprite family -> rows of building below the sprite
# (config game.lookUp.sprites, see "Looking up at landmarks" in hud-input-touch.md)
LOOK_UP = {'osaka-tsutenkaku': 0}
ROLES = ('center', 'edge-n', 'edge-s', 'edge-e', 'edge-w',
         'corner-ne', 'corner-nw', 'corner-se', 'corner-sw')

# ---- Osaka's colours --------------------------------------------------------------
WARM, LIT = rgb('f6dc8c'), rgb('f2c66a')
VERM, VERM_HI, VERM_LO, VERM_DK = rgb('d8452f'), rgb('f27a55'), rgb('a83224'), rgb('75241f')
YEL, YEL_HI, YEL_LO, YEL_DK = rgb('f6c636'), rgb('ffe680'), rgb('d39a26'), rgb('9c6a1e')
TEAL, TEAL_HI, TEAL_LO, TEAL_DK = rgb('2fa39a'), rgb('6fd6c4'), rgb('1f7773'), rgb('16504f')
PINK, PINK_HI, PINK_LO, PINK_DK = rgb('ee5d93'), rgb('fba5c4'), rgb('c13b74'), rgb('8a2957')
CYAN = rgb('66dcea')
LIME = rgb('8fe08a')
VIOLET, VIOLET_LO, VIOLET_DK = rgb('5b3f8f'), rgb('40296b'), rgb('2a1c4a')
NIGHT = rgb('1b2040')
DARK = rgb('2a2330')
TILE, TILE_HI, TILE_LO, TILE_DK = rgb('efe7d8'), rgb('fffaf0'), rgb('cfc3ad'), rgb('a2947f')     # white facade tile
TAN, TAN_HI, TAN_LO, TAN_DK = rgb('cfa57a'), rgb('e6c39c'), rgb('a97f58'), rgb('7a5a40')          # the station's stone
TERRA, TERRA_HI, TERRA_LO, TERRA_DK = rgb('b9684a'), rgb('d58866'), rgb('93503a'), rgb('6b3a2c')  # terracotta
STEEL, STEEL_HI, STEEL_LO, STEEL_DK = rgb('a9b4c2'), rgb('dfe7ee'), rgb('7a8598'), rgb('4d566b')
TIMBER, TIMBER_HI, TIMBER_LO, TIMBER_DK = rgb('6b4a3a'), rgb('8d6650'), rgb('4b342c'), rgb('2f2224')
KAWARA, KAWARA_HI, KAWARA_LO = rgb('4a4f63'), rgb('6f7690'), rgb('2f3346')
PAPER, PAPER_LO = rgb('f6efdc'), rgb('d6cbb0')
SKIN, SKIN_LO = rgb('f3cfa8'), rgb('cf9f78')
DOUGH, DOUGH_HI, DOUGH_LO, DOUGH_DK = rgb('f2e2bd'), rgb('fff6dc'), rgb('d6bb8a'), rgb('b0834a')
FRY, FRY_HI, FRY_LO = rgb('d9952f'), rgb('f3c45c'), rgb('a3641f')                                  # golden crumb
INDIGO, INDIGO_HI, INDIGO_LO = rgb('2f3f7a'), rgb('4d63ad'), rgb('1e2850')
DRAG, DRAG_HI, DRAG_LO, DRAG_DK = rgb('3b7fd0'), rgb('7fc0f5'), rgb('285a9e'), rgb('1b3a70')     # the dragon's blue

P_RED = (VERM_HI, VERM, VERM_LO, VERM_DK)
P_PINK = (PINK_HI, PINK, PINK_LO, PINK_DK)
P_GOLD = (YEL_HI, YEL, YEL_LO, YEL_DK)
P_DOUGH = (DOUGH_HI, DOUGH, DOUGH_LO, DOUGH_DK)
P_STEEL = (STEEL_HI, STEEL, STEEL_LO, STEEL_DK)
P_DRAG = (DRAG_HI, DRAG, DRAG_LO, DRAG_DK)
P_WHITE = (WHITE, rgb('f1eee6'), rgb('cfc9c0'), rgb('a39c98'))
P_SKIN = (rgb('ffe6c8'), SKIN, SKIN_LO, rgb('a87858'))
P_FRY = (FRY_HI, FRY, FRY_LO, rgb('7a4a1c'))

# ---- lettering: the house 5x7 capitals, completed, and a few more kana ------------
FONT = dict(_FONT)
FONT.update({
    'Q': ['.###.', '#...#', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'],
    'V': ['#...#', '#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..'],
    'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
    '!': ['..#..', '..#..', '..#..', '..#..', '..#..', '.....', '..#..'],
    '1': ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'],
    '0': ['.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.'],
    '-': ['.....', '.....', '.....', '.###.', '.....', '.....', '.....'],
})
KANA = dict(_KANA)
KANA.update({
    'shi': ['.#....#', '..#...#', '#.....#', '.#...#.', '.....#.', '....#..', '.###...'],
    'tsu': ['#.#...#', '#.#...#', '.#.#..#', '.....#.', '.....#.', '....#..', '.###...'],
    'fu':  ['#######', '......#', '......#', '.....#.', '.....#.', '....#..', '.###...'],
    'ne':  ['...#...', '#######', '.....#.', '....#..', '..###.#', '.#.#..#', '...#...'],
    'so':  ['#....#.', '#....#.', '.#...#.', '.....#.', '....#..', '...#...', '.##....'],
    'vbar': ['...#...'] * 7,
    # hand-set characters
    'kushi': ['...#...', '.#####.', '.#.#.#.', '.#####.', '#######', '#..#..#', '#######', '...#...'],   # 串 skewer
    'king':  ['#######', '...#...', '...#...', '.#####.', '...#...', '...#...', '#######'],              # 王
    'big':   ['...#...', '...#...', '#######', '...#...', '..#.#..', '.#...#.', '#.....#'],              # 大
    'sake':  ['#.#####', '.#.#.#.', '#.#####', '..#.#.#', '#.##.##', '#.#...#', '#.#####'],              # 酒, near enough
})


def text(d, s, x, y, fill, scale=1, vertical=False):
    glyphs(d, [FONT[c] for c in s], x, y, fill, scale, 1, vertical)


def kana(d, names, x, y, fill, scale=1, vertical=False):
    glyphs(d, [KANA['vbar' if (vertical and n == 'bar') else n] for n in names], x, y, fill, scale, 1, vertical)


def text_w(s, scale=1):
    return (len(s) * 6 - 1) * scale


def kana_w(n, scale=1):
    return (n * 8 - 1) * scale


def ctext(d, s, cx, y, fill, scale=1, shadow=None):
    x = cx - text_w(s, scale) // 2
    if shadow:
        text(d, s, x + scale, y + scale, shadow, scale)
    text(d, s, x, y, fill, scale)


def ckana(d, names, cx, y, fill, scale=1, shadow=None):
    x = cx - kana_w(len(names), scale) // 2
    if shadow:
        kana(d, names, x + scale, y + scale, shadow, scale)
    kana(d, names, x, y, fill, scale)


# ---- helpers ------------------------------------------------------------------------
def bar(d, x0, y0, x1, y1, base, hi=None, lo=None):
    """A lit block: a highlight down its west edge, shade down its east."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    if hi:
        d.line([(x0, y0), (x0, y1)], fill=hi)
    if lo:
        d.line([(x1, y0), (x1, y1)], fill=lo)


def ball(im, cx, cy, rx, ry, pal, a0=-999, a1=999):
    """A shaded ellipsoid, lit from the upper left: pal = (highlight, base,
    shade, deep shade). Only rows a0..a1 (relative to cy) are drawn."""
    px = im.load()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        if not (0 <= y < im.height) or not (a0 <= y - cy <= a1):
            continue
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if not 0 <= x < im.width:
                continue
            nx, ny = (x - cx) / rx, (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1:
                continue
            t = nx * 0.55 + ny * 0.7
            if t > 0.66:
                c = pal[3]
            elif t > 0.28:
                c = pal[2]
            elif t < -0.42 and r2 < 0.78:
                c = pal[0]
            else:
                c = pal[1]
            px[x, y] = c


def tube(d, pts, w0, w1, pal):
    """A shaded limb along a polyline, tapering from width w0 to w1."""
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(seg) or 1
    samples, run = [], 0
    for i, L in enumerate(seg):
        n = max(1, int(L * 2))
        for k in range(n + (i == len(seg) - 1)):
            t = k / n
            samples.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t,
                            pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, (run + L * t) / total))
        run += L
    for off, shrink, c in ((0, 0, pal[2]), (-0.6, 1.2, pal[1]), (-1.2, 3.2, pal[0])):
        for x, y, t in samples:
            r = (w0 + (w1 - w0) * t) / 2 - shrink / 2
            if r < 0.45:
                continue
            d.ellipse([x + off - r, y + off - r, x + off + r, y + off + r], fill=c)


def bulbs(d, x0, y0, x1, y1, step=4, on=WARM, off=AMBER):
    """A rim of bulbs round a board."""
    k = 0
    for x in range(x0, x1 + 1, step):
        d.point((x, y0), fill=on if k % 2 == 0 else off); d.point((x, y1), fill=off if k % 2 == 0 else on); k += 1
    for y in range(y0 + step, y1, step):
        d.point((x0, y), fill=on if k % 2 == 0 else off); d.point((x1, y), fill=off if k % 2 == 0 else on); k += 1


def board(d, x0, y0, x1, y1, bg, rim=INK, lamp=True, hi=None):
    d.rectangle([x0, y0, x1, y1], fill=rim)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=bg)
    if hi:
        d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=hi)
    if lamp:
        bulbs(d, x0, y0, x1, y1)


def stripes(d, x0, y0, x1, y1, a, b, w=4, lo=None):
    """A striped awning, its lower edge scalloped."""
    for x in range(x0, x1 + 1):
        c = a if ((x - x0) // w) % 2 == 0 else b
        d.line([(x, y0), (x, y1 - (1 if (x - x0) % w in (0, w - 1) else 0))], fill=c)
    d.line([(x0, y0), (x1, y0)], fill=WHITE)
    if lo:
        d.line([(x0, y1 + 1), (x1, y1 + 1)], fill=lo)


def lit_window(d, x0, y0, x1, y1, frame=TIMBER_DK, goods=None, bars=0):
    """A lit shop window; `goods` = rows of coloured stock on shelves."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=WARM)
    d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=WHITE)
    d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=LIT)
    if goods:
        for j, sy in enumerate(range(y0 + 5, y1 - 1, 6)):
            d.line([(x0 + 1, sy), (x1 - 1, sy)], fill=CREAM_DK)
            for i, sx in enumerate(range(x0 + 2, x1 - 2, 3)):
                c = goods[(i + j * 2 + (x0 % 3)) % len(goods)]
                d.rectangle([sx, sy - 3, sx + 1, sy - 1], fill=c)
    if bars:
        for x in range(x0 + bars, x1, bars):
            d.line([(x, y0 + 1), (x, y1 - 1)], fill=frame)


def facade_tile(d, x0, y0, x1, y1, pal=(TILE, TILE_HI, TILE_LO, TILE_DK), tw=8, th=4):
    """A tiled front: faint joints, the east strip in shade."""
    base, hi, lo, dk = pal
    d.rectangle([x0, y0, x1, y1], fill=base)
    for y in range(y0 + th - 1, y1, th):
        d.line([(x0, y), (x1, y)], fill=lo)
    for j, y in enumerate(range(y0, y1, th)):
        for x in range(x0 + (j % 2) * (tw // 2), x1, tw):
            d.line([(x, y), (x, min(y + th - 2, y1))], fill=lo)
    d.line([(x0, y0), (x0, y1)], fill=hi)
    d.rectangle([x1 - 3, y0, x1, y1], fill=lo)
    d.line([(x1, y0), (x1, y1)], fill=dk)


def pent_roof(d, x0, y0, x1, h=7, pal=(KAWARA, KAWARA_HI, KAWARA_LO)):
    """A tiled pent roof over a shopfront: courses of round tiles, a lit lip."""
    base, hi, lo = pal
    for y in range(h):
        a, b = x0 - y // 2, x1 + y // 2
        d.line([(a, y0 + y), (b, y0 + y)], fill=base)
        for x in range(a + (y % 2) * 2, b, 4):
            d.point((x, y0 + y), fill=lo)
        d.point((a, y0 + y), fill=hi)
    d.line([(x0, y0), (x1, y0)], fill=hi)
    d.line([(x0 - h // 2, y0 + h), (x1 + h // 2, y0 + h)], fill=lo)


def steam(im, x, y, n=3, s=0):
    """Wisps of steam rising from (x, y)."""
    ov = Image.new('RGBA', im.size, CLEAR)
    od = ImageDraw.Draw(ov)
    for k in range(n):
        yy = y - k * 5
        xx = x + (1, -1, 2, -2, 0)[(k + s) % 5]
        r = 2 + (k % 2)
        od.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 200 - k * 45))
    im.alpha_composite(ov)
    im.putalpha(im.getchannel('A').point(lambda v: 255 if v else 0))     # over open sky it is solid: no soft pixels


def chochin(d, x, y, w=9, h=12, body=VERM, hi=VERM_HI, lo=VERM_DK, mark=None):
    """A paper lantern (round shouldered), its top at (x, y)."""
    d.rectangle([x + 2, y, x + w - 3, y + 1], fill=INK)
    d.rectangle([x + 1, y + 2, x + w - 2, y + h - 3], fill=body)
    d.rectangle([x, y + 3, x + w - 1, y + h - 4], fill=body)
    d.line([(x, y + 3), (x, y + h - 4)], fill=hi)
    d.line([(x + 1, y + 2), (x + 1, y + h - 3)], fill=hi)
    d.line([(x + w - 1, y + 3), (x + w - 1, y + h - 4)], fill=lo)
    for ry in range(y + 4, y + h - 3, 2):
        d.line([(x + 2, ry), (x + w - 2, ry)], fill=lo)
    if mark:
        d.rectangle([x + w // 2 - 1, y + h // 2 - 2, x + w // 2, y + h // 2 + 1], fill=mark)
    d.rectangle([x + 2, y + h - 2, x + w - 3, y + h - 1], fill=INK)


def person(d, x, y, shirt, hair=INK, cap=None):
    """A shopkeeper behind a counter: head and shoulders, feet off-stage. (x, y) = top of the head."""
    d.rectangle([x - 4, y + 8, x + 4, y + 14], fill=shirt)
    d.rectangle([x - 3, y + 1, x + 3, y + 7], fill=SKIN)
    d.line([(x + 3, y + 2), (x + 3, y + 7)], fill=SKIN_LO)
    d.rectangle([x - 3, y, x + 3, y + 2], fill=cap or hair)
    if cap:
        d.line([(x - 3, y + 2), (x + 3, y + 2)], fill=VERM)
    d.point((x - 2, y + 4), fill=INK); d.point((x + 1, y + 4), fill=INK)
    d.line([(x - 1, y + 6), (x, y + 6)], fill=VERM_LO)


P_TEAL = (TEAL_HI, TEAL, TEAL_LO, TEAL_DK)


# ==============================================================================
# Dotonbori
# ==============================================================================
def mech_crab(im, d, cx, cy):
    """The giant crab: a riveted shell, steel discs at every joint."""
    def joint(x, y, r=2):
        d.ellipse([x - r, y - r, x + r, y + r], fill=STEEL_LO)
        d.ellipse([x - r, y - r, x + r - 1, y + r - 1], fill=STEEL)
        d.point((x - 1, y - 1), fill=WHITE)
    for s in (-1, 1):
        for k in range(4):
            hip = (cx + s * (17 + k * 2), cy + 1 + k * 3)
            knee = (cx + s * (33 + k * 4), cy - 9 + k * 6)
            foot = (cx + s * (45 + k * 3), cy + 5 + k * 8)
            tube(d, [hip, knee], 7, 6, P_RED); tube(d, [knee, foot], 6, 2, P_RED)
            joint(*knee)
        sh, el, hand = (cx + s * 19, cy - 7), (cx + s * 37, cy - 19), (cx + s * 31, cy - 31)
        tube(d, [sh, el], 6, 5, P_RED); tube(d, [el, hand], 5, 6, P_RED)
        ball(im, hand[0] - s * 3, hand[1] - 6, 10, 8, P_RED)
        d.polygon([(hand[0] - s * 14, hand[1] - 10), (hand[0] - s * 4, hand[1] - 6),
                   (hand[0] - s * 14, hand[1] - 5)], fill=CLEAR)
        d.line([(hand[0] - s * 13, hand[1] - 11), (hand[0] - s * 5, hand[1] - 7)], fill=VERM_DK)
        d.point((hand[0] - s * 12, hand[1] - 12), fill=WHITE)
        joint(*el, r=3)
    ball(im, cx, cy, 26, 15, P_RED)
    for s in (-1, 1):
        d.line([(cx + s * 7, cy - 12), (cx + s * 9, cy - 19)], fill=VERM_LO, width=2)
        d.ellipse([cx + s * 9 - 4, cy - 25, cx + s * 9 + 3, cy - 18], fill=WHITE)
        d.rectangle([cx + s * 9 - 1 - (s < 0), cy - 22, cx + s * 9 + (s > 0), cy - 20], fill=INK)
    for dx, dy in ((-15, -3), (-8, -9), (0, -11), (8, -9), (15, -3), (-19, 4), (19, 4)):   # rivets
        d.point((cx + dx, cy + dy), fill=YEL_HI); d.point((cx + dx, cy + dy + 1), fill=VERM_DK)
    d.arc([cx - 16, cy - 12, cx + 16, cy + 6], 20, 160, fill=VERM_LO)            # a seam across the shell
    d.line([(cx - 5, cy + 9), (cx + 5, cy + 9)], fill=VERM_DK)
    d.line([(cx - 3, cy + 11), (cx + 3, cy + 11)], fill=VERM_DK)


def crab_restaurant():
    im, d = canvas(4, 5)                 # 128 x 160
    facade_tile(d, 6, 58, 121, 157)
    bar(d, 4, 54, 123, 58, TILE_HI, WHITE, TILE_LO); d.line([(4, 58), (123, 58)], fill=TILE_DK)
    # the wave board the crab sits on
    board(d, 12, 70, 115, 92, INDIGO, rim=INK, hi=INDIGO_HI)
    for x in range(14, 114):
        y = 87 + round(2 * math.sin(x / 4.0))
        d.line([(x, y), (x, 90)], fill=rgb('3f6aa8'))
        d.point((x, y), fill=WHITE if x % 8 < 3 else rgb('79b4ee'))
    ckana(d, ['ka', 'ni'], 40, 73, WHITE, 1); ctext(d, 'SEAFOOD', 82, 74, YEL_HI, 1)
    # first-floor windows with lattice, lanterns between
    for x in (12, 50, 88):
        lit_window(d, x, 98, x + 27, 112, frame=TIMBER_DK, bars=5)
    for x in (41, 79):
        chochin(d, x, 98, 8, 12, WHITE, WHITE, PAPER_LO, mark=VERM)
    # awning, ground floor
    stripes(d, 4, 116, 123, 123, VERM, WHITE, 6, lo=TILE_DK)
    d.rectangle([7, 125, 120, 157], fill=TIMBER)
    doorway(d, 33, 126, 62, 157, INDIGO, INDIGO_LO, mark=WHITE)
    d.rectangle([66, 128, 117, 150], fill=TIMBER_DK)              # the tank in the window
    d.rectangle([67, 129, 116, 149], fill=rgb('3f6aa8'))
    d.line([(67, 129), (116, 129)], fill=rgb('79b4ee')); d.line([(67, 131), (116, 131)], fill=rgb('5b8dc9'))
    for x, y in ((74, 143), (90, 140), (105, 144)):
        d.rectangle([x - 3, y - 1, x + 3, y + 1], fill=VERM); d.point((x - 2, y - 2), fill=VERM_HI)
        d.line([(x - 5, y + 2), (x - 4, y + 2)], fill=VERM); d.line([(x + 4, y + 2), (x + 5, y + 2)], fill=VERM)
        d.point((x - 4, y - 3), fill=VERM); d.point((x + 4, y - 3), fill=VERM)
    for x in (70, 84, 99, 112):
        d.point((x, 136 - x % 3), fill=WHITE)
    d.rectangle([66, 151, 117, 157], fill=TIMBER_LO)
    d.rectangle([10, 130, 29, 152], fill=PAPER); d.rectangle([10, 130, 29, 131], fill=VERM)   # the menu case
    for y in range(135, 150, 4):
        d.line([(13, y), (26, y)], fill=CREAM_DK)
    d.rectangle([12, 134, 16, 138], fill=VERM)
    d.rectangle([4, 158, 123, 159], fill=STONE_LO)
    mech_crab(im, d, 64, 50)
    outline(im)
    return im


def octopus(im, d, cx, cy):
    """The giant octopus in a headband, one arm up with a takoyaki on a pick."""
    arms = ([(cx - 14, cy + 14), (cx - 30, cy + 22), (cx - 40, cy + 32), (cx - 36, cy + 42)],
            [(cx - 8, cy + 18), (cx - 16, cy + 30), (cx - 22, cy + 37), (cx - 18, cy + 43)],
            [(cx + 14, cy + 14), (cx + 30, cy + 22), (cx + 40, cy + 32), (cx + 36, cy + 42)],
            [(cx + 8, cy + 18), (cx + 16, cy + 30), (cx + 22, cy + 37), (cx + 18, cy + 43)],
            [(cx - 18, cy + 6), (cx - 34, cy + 2), (cx - 42, cy - 10), (cx - 37, cy - 18)],
            [(cx + 18, cy + 6), (cx + 34, cy + 0), (cx + 42, cy - 12)])
    for a in arms:
        tube(d, a, 8, 3.5, P_PINK)
        for i in range(1, len(a)):                                # suckers
            mx, my = (a[i - 1][0] + a[i][0]) // 2, (a[i - 1][1] + a[i][1]) // 2
            d.point((mx + 1, my + 2), fill=PINK_HI)
    # the pick and the takoyaki
    hx, hy = cx + 42, cy - 12
    d.line([(hx, hy), (hx + 5, hy - 16)], fill=WOOD_DK)
    ball(im, hx + 6, hy - 19, 6, 6, P_FRY)
    d.line([(hx + 3, hy - 21), (hx + 9, hy - 20)], fill=rgb('5a3420'))           # sauce
    d.point((hx + 5, hy - 23), fill=LIME); d.point((hx + 8, hy - 22), fill=LIME)
    ball(im, cx, cy, 25, 23, P_PINK)
    # hachimaki
    for x in range(cx - 24, cx + 25):
        nx = (x - cx) / 25.0
        yb = cy - 10 - round(3 * (1 - nx * nx))
        if abs(nx) < 0.93:
            d.line([(x, yb), (x, yb + 3)], fill=WHITE if nx < 0.5 else rgb('cfc9c0'))
    d.ellipse([cx - 3, cy - 14, cx + 2, cy - 10], fill=VERM)
    d.polygon([(cx + 22, cy - 11), (cx + 30, cy - 16), (cx + 28, cy - 9)], fill=WHITE)
    d.polygon([(cx + 22, cy - 9), (cx + 31, cy - 6), (cx + 26, cy - 3)], fill=rgb('cfc9c0'))
    for s in (-1, 1):                                             # eyes, brows, cheeks
        d.ellipse([cx + s * 10 - 4, cy - 4, cx + s * 10 + 4, cy + 6], fill=WHITE)
        d.ellipse([cx + s * 10 - 2 + (s > 0) * -1, cy - 1, cx + s * 10 + 1 + (s > 0) * -1, cy + 4], fill=INK)
        d.point((cx + s * 10 - 1, cy), fill=WHITE)
        d.line([(cx + s * 6, cy - 6), (cx + s * 14, cy - 8)], fill=PINK_DK)
        d.rectangle([cx + s * 17 - 2, cy + 7, cx + s * 17 + 1, cy + 8], fill=VERM_HI)
    d.ellipse([cx - 4, cy + 9, cx + 4, cy + 17], fill=PINK_DK)                  # the spout of a mouth
    d.ellipse([cx - 2, cy + 11, cx + 2, cy + 15], fill=rgb('5e1c3c'))
    d.point((cx - 3, cy + 10), fill=PINK_HI)


def takoyaki_stand():
    im, d = canvas(4, 4)                 # 128 x 128
    cx = 52
    # the stall
    d.rectangle([5, 70, 99, 125], fill=TIMBER)
    d.line([(5, 70), (5, 125)], fill=TIMBER_HI); d.rectangle([96, 70, 99, 125], fill=TIMBER_LO)
    board(d, 8, 72, 96, 90, VERM, rim=VERM_DK, hi=VERM_HI)
    ckana(d, ['ta', 'ko', 'ya', 'ki'], cx, 74, WHITE, 2, shadow=VERM_DK)
    d.rectangle([9, 92, 95, 110], fill=rgb('3a2a2c'))                           # the serving window
    d.rectangle([9, 92, 95, 93], fill=TIMBER_DK)
    person(d, 30, 94, WHITE, cap=WHITE)
    for x in (62, 74, 86):                                                      # paper boats on a shelf
        d.rectangle([x - 4, 97, x + 4, 100], fill=PAPER); d.line([(x - 4, 100), (x + 4, 100)], fill=PAPER_LO)
        d.rectangle([x - 3, 95, x - 1, 96], fill=FRY); d.rectangle([x + 1, 95, x + 3, 96], fill=FRY_LO)
    d.rectangle([10, 105, 94, 110], fill=rgb('2b2a30'))                         # the griddle
    d.line([(10, 105), (94, 105)], fill=STEEL_LO)
    for i, x in enumerate(range(13, 93, 5)):
        c = (FRY, FRY_HI, FRY_LO)[i % 3]
        d.rectangle([x, 106, x + 2, 108], fill=c); d.point((x, 106), fill=FRY_HI)
    d.rectangle([5, 111, 99, 113], fill=WOOD); d.line([(5, 111), (99, 111)], fill=rgb('d2a58c'))
    for i, x in enumerate(range(9, 94, 22)):                                    # banners on the counter front
        d.rectangle([x, 115, x + 17, 124], fill=(WHITE, YEL)[i % 2])
        d.rectangle([x + 2, 117, x + 5, 122], fill=VERM)
        d.line([(x + 8, 118), (x + 14, 118)], fill=INK); d.line([(x + 8, 121), (x + 13, 121)], fill=INK)
    stripes(d, 2, 62, 102, 70, YEL, VERM, 5, lo=TIMBER_DK)
    d.rectangle([3, 58, 101, 61], fill=VERM_LO); d.line([(3, 58), (101, 58)], fill=VERM_HI)
    d.rectangle([4, 126, 100, 127], fill=STONE_LO)
    # the queue rope beside it
    for x in (108, 123):
        d.rectangle([x - 1, 104, x, 124], fill=YEL_LO); d.line([(x - 1, 104), (x - 1, 124)], fill=YEL_HI)
        d.ellipse([x - 3, 100, x + 2, 105], fill=YEL); d.point((x - 2, 101), fill=WHITE)
        d.rectangle([x - 4, 124, x + 3, 126], fill=YEL_DK); d.line([(x - 4, 124), (x + 3, 124)], fill=YEL_LO)
    for x in range(108, 123):
        t = (x - 108) / 14.0
        y = 107 + round(5 * math.sin(math.pi * t))
        d.point((x, y), fill=VERM); d.point((x, y + 1), fill=VERM_LO)
    octopus(im, d, cx, 30)
    steam(im, 46, 100, 3); steam(im, 70, 101, 3, 2)
    outline(im)
    return im


def gyoza(im, d, cx, cy, rx=14, ry=9):
    """One pan-fried dumpling: a pleated crescent, its base browned."""
    ball(im, cx, cy, rx, ry, P_DOUGH)
    ball(im, cx, cy, rx, ry, P_FRY, a0=ry * 0.35)
    for k in range(-3, 4):                                        # the pleats along its crest
        x = cx + k * (rx / 4.2)
        y = cy - ry * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))
        d.line([(x, y + 1), (x + 1, y + 4)], fill=DOUGH_LO)
        d.point((x - 1, y + 1), fill=WHITE)


def skewer(im, d, a, b, bits):
    """A giant skewer from a to b with fried pieces along it."""
    d.line([a, b], fill=WOOD_LO, width=2); d.line([(a[0] - 1, a[1]), (b[0] - 1, b[1])], fill=rgb('d2a58c'))
    for t, kind in bits:
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if kind == 'green':
            ball(im, x, y, 6, 5, (LIME, rgb('5fae5a'), rgb('3f7f48'), rgb('2a5a38')))
        else:
            ball(im, x, y, 7, 6, P_FRY)
            for k in range(5):
                d.point((round(x) - 3 + (k * 3) % 7, round(y) - 2 + (k * 2) % 5), fill=FRY_HI)
        if kind == 'shrimp':
            d.polygon([(x + 5, y - 4), (x + 11, y - 9), (x + 10, y - 2)], fill=VERM)


def neon_pole():
    im, d = canvas(1, 3)                 # 32 x 96
    d.rectangle([15, 8, 16, 92], fill=STEEL_LO); d.line([(15, 8), (15, 92)], fill=STEEL_HI)
    d.rectangle([12, 92, 19, 95], fill=STEEL_DK); d.line([(12, 92), (19, 92)], fill=STEEL_LO)
    ball(im, 15.5, 6, 4, 4, (WHITE, WARM, LIT, AMBER))
    signs = ((1, 12, PINK, PINK_HI, 'sake'), (18, 26, YEL_LO, YEL_HI, 'big'),
             (1, 42, TEAL_LO, CYAN, 'ta'), (18, 56, rgb('3f7f48'), LIME, 'ko'), (1, 70, VERM_LO, WARM, 'ya'))
    for x, y, rim, fg, g in signs:
        d.rectangle([x, y, x + 12, y + 12], fill=rim)
        d.rectangle([x + 1, y + 1, x + 11, y + 11], fill=rgb('1c1a22'))
        kana(d, [g], x + 3, y + 3, fg, 1)
        d.line([(x + 13, y + 5), (14, y + 5)] if x < 10 else [(17, y + 5), (x - 1, y + 5)], fill=STEEL_DK)
    outline(im)
    return im


def queue_rope():
    im, d = canvas(1, 1)
    for x in (5, 26):
        d.rectangle([x, 12, x + 1, 27], fill=YEL_LO); d.line([(x, 12), (x, 27)], fill=YEL_HI)
        d.ellipse([x - 2, 8, x + 3, 13], fill=YEL); d.point((x - 1, 9), fill=WHITE)
        d.rectangle([x - 3, 27, x + 4, 29], fill=YEL_DK); d.line([(x - 3, 27), (x + 4, 27)], fill=YEL_LO)
    for x in range(0, 32):                                        # the rope: post to post, and on to the next tile's
        if x in (5, 6, 26, 27):
            continue
        if 6 < x < 26:
            y = 14 + round(4 * math.sin(math.pi * (x - 7) / 18.0))
        else:
            y = 14 + round(2 * math.sin(math.pi * (((x + 32) if x < 5 else x) - 27) / 10.0))
        d.point((x, y), fill=VERM); d.point((x, y + 1), fill=VERM_DK)
    outline(im)
    return im


def menu_board():
    im, d = canvas(1, 1)
    d.polygon([(8, 9), (23, 9), (25, 28), (6, 28)], fill=TIMBER)
    d.line([(8, 9), (6, 28)], fill=TIMBER_HI); d.line([(23, 9), (25, 28)], fill=TIMBER_DK)
    d.rectangle([9, 11, 22, 25], fill=rgb('24302c'))
    d.rectangle([10, 12, 21, 13], fill=YEL)
    for y, w in ((16, 9), (19, 7), (22, 10)):
        d.line([(11, y), (10 + w, y)], fill=PAPER)
    d.rectangle([18, 18, 20, 20], fill=VERM)
    d.rectangle([6, 29, 8, 30], fill=TIMBER_DK); d.rectangle([23, 29, 25, 30], fill=TIMBER_DK)
    outline(im)
    return im


# ==============================================================================
# Ground families (opaque, 9 autotile roles)
# ==============================================================================
def _edge(role, x, y):
    tail = '' if role == 'center' else role.split('-')[-1]
    a = min(y if 'n' in tail else 99, 31 - y if 's' in tail else 99)
    b = min(x if 'w' in tail else 99, 31 - x if 'e' in tail else 99)
    return min(a, b), (x if a <= b else y)


def family(role, tex, kerb, kw):
    im = Image.new('RGBA', (32, 32), CLEAR)
    px = im.load()
    for y in range(32):
        for x in range(32):
            m, along = _edge(role, x, y)
            px[x, y] = kerb(m, along) if m < kw else tex(x, y)
    return im


# The two grounds in the house look (#427): sheet colours only, each tile and plank lit from the upper left,
# each kerb a lip, a jointed face and one dithered row of its shadow.
DECKING = (rgb('68422d'), rgb('5a3827'), rgb('71412a'), rgb('68422d'))     # ironwood, a tone a row of planks
DECK_HI, DECK_GAP, DECK_BUTT, DECK_GRAIN = rgb('7f513b'), rgb('2a2636'), rgb('4d3326'), rgb('594b45')
EDGE_STEEL, SCREW, STUD = (rgb('a4b0b5'), rgb('848295'), rgb('575f79')), rgb('a4b0b5'), rgb('c6a663')


def board_kerb(m, along):
    if m == 1 and along % 8 == 3:
        return STUD                                               # footlight studs: the pack's dim lamp gold
    if m == 2:
        return EDGE_STEEL[2] if along % 2 else DECK_GAP
    return EDGE_STEEL[m]


RETRO = (rgb('e4cecc'), rgb('c69f96'), rgb('e6d6cd'), rgb('d7b6ab'))       # cream, rose, a worn tile of each
RETRO_HI, RETRO_JOINT = (rgb('fafcfd'), rgb('d7b6ab')), rgb('be9e8c')
INSET_HI, INSET, INSET_LO = rgb('93c297'), rgb('508582'), rgb('395050')
BORDER_HI, BORDER, BORDER_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')


def retro_tex(x, y):
    """Retro tiled paving: an 8px checker of cream and dusty rose, each tile lit along its top row and
    west column, a teal inset over every second crossing of the joints, worn here and there."""
    u, v = (x + 2) % 16, (y + 2) % 16
    if u < 3 and v < 3:
        return INSET_HI if u == 0 or v == 0 else (INSET_LO if u == 2 or v == 2 else INSET)
    if x % 8 == 7 or y % 8 == 7:
        return RETRO_JOINT
    tx, ty = x // 8, y // 8
    if x % 8 == 0 or y % 8 == 0:
        return RETRO_HI[(tx + ty) % 2]
    return RETRO[((tx + ty) % 2) + (2 if h3(tx, ty, 5) < 60 else 0)]


def retro_kerb(m, along):
    if m == 2:
        return BORDER_LO if along % 2 else RETRO_JOINT
    return BORDER_LO if along % 8 == 7 else (BORDER_HI, BORDER)[m]


def ground(fam):
    tex, kerb, kw = {'osaka-boardwalk-autotile': (board_tex, board_kerb, 3),
                     'osaka-retro-paving-autotile': (retro_tex, retro_kerb, 3)}[fam]
    return lambda role: family(role, tex, kerb, kw)


# ==============================================================================
# Shinsekai
# ==============================================================================
BACK = rgb('475069')                     # what shows through a lattice: the far side of it, in shade


def shinsekai_arch():
    im, d = canvas(5, 4)                 # 160 x 128
    cx = 80

    def top(x):
        return 14 + 22 * ((x - cx) / 76.0) ** 2

    # the posts: teal lattice columns on concrete feet
    for x0 in (5, 133):
        d.rectangle([x0, 34, x0 + 21, 122], fill=TEAL_DK)
        for y in range(38, 120, 14):
            d.line([(x0 + 2, y), (x0 + 19, y + 13)], fill=TEAL_LO); d.line([(x0 + 19, y), (x0 + 2, y + 13)], fill=TEAL)
            d.line([(x0, y), (x0 + 21, y)], fill=TEAL_HI)
        d.rectangle([x0, 34, x0 + 3, 122], fill=TEAL_HI); d.rectangle([x0 + 1, 34, x0 + 3, 122], fill=TEAL)
        d.rectangle([x0 + 18, 34, x0 + 21, 122], fill=TEAL_LO)
        d.rectangle([x0 - 2, 120, x0 + 23, 127], fill=STONE); d.line([(x0 - 2, 120), (x0 + 23, 120)], fill=WHITE)
        d.rectangle([x0 - 2, 125, x0 + 23, 127], fill=STONE_LO)
    # the beam: a yellow bow, red rims, a disc for every letter
    for x in range(3, 157):
        t = int(round(top(x)))
        d.line([(x, t), (x, t + 25)], fill=YEL if x < 110 else YEL_LO)
        d.rectangle([x, t, x, t + 2], fill=VERM); d.point((x, t), fill=VERM_HI)
        d.rectangle([x, t + 23, x, t + 25], fill=VERM_LO)
        if x % 4 == 0:
            d.point((x, t + 1), fill=WARM); d.point((x, t + 24), fill=WARM)
    for i, ch in enumerate('SHINSEKAI'):
        x = round(cx + (i - 4) * 15.5)
        y = int(round(top(x))) + 13
        ball(im, x, y, 7.5, 7.5, (VERM_HI, VERM, VERM, VERM_LO))
        d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=VERM_DK)
        text(d, ch, x - 2, y - 3, WHITE, 1)
    # the crown: a starburst
    ball(im, cx, 9, 9, 9, P_TEAL)
    star(d, cx, 9, 7, YEL_HI, edge=YEL_LO)
    for a in range(0, 360, 30):
        r0, r1 = 11, 14
        d.line([(cx + r0 * math.cos(math.radians(a)), 9 + r0 * math.sin(math.radians(a)) * 0.8),
                (cx + r1 * math.cos(math.radians(a)), 9 + r1 * math.sin(math.radians(a)) * 0.8)], fill=YEL)
    # lanterns on a wire under the beam
    for i in range(8):
        x = round(34 + i * 13.1)
        y = int(round(top(x))) + 27
        d.line([(x + 4, y - 1), (x + 4, y)], fill=INK)
        chochin(d, x, y, 9, 12, WHITE, WHITE, PAPER_LO, mark=VERM if i % 2 == 0 else TEAL)
    outline(im)
    return im


# ==============================================================================
# Second pass: shared bits
# ==============================================================================
def walker(d, x, y, shirt, legs=INDIGO_LO, hair=INK):
    """A passer-by, whole: head, hair, shirt, two legs. (x, y) = between the feet."""
    d.rectangle([x - 2, y - 4, x - 1, y], fill=legs); d.rectangle([x + 1, y - 4, x + 2, y], fill=legs)
    d.rectangle([x - 3, y - 10, x + 3, y - 5], fill=shirt)
    d.line([(x - 3, y - 10), (x - 3, y - 6)], fill=SKIN); d.line([(x + 3, y - 10), (x + 3, y - 6)], fill=SKIN_LO)
    d.rectangle([x - 2, y - 15, x + 2, y - 11], fill=SKIN)
    d.line([(x + 2, y - 14), (x + 2, y - 11)], fill=SKIN_LO)
    d.rectangle([x - 2, y - 16, x + 2, y - 14], fill=hair); d.point((x - 2, y - 13), fill=hair)


def doorway(d, x0, y0, x1, y1, col, lo, mark=None, frame=TIMBER_DK):
    """An open way in, unmistakably a door: a heavy frame, the lit room behind,
    a stone step, and a noren parted down the middle."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0 + 2, y0 + 1, x1 - 2, y1 - 3], fill=WARM)
    d.rectangle([x0 + 2, y0 + 16, x1 - 2, y1 - 3], fill=LIT)
    d.rectangle([x0 + 2, y1 - 9, x1 - 2, y1 - 3], fill=rgb('d9952f'))
    d.line([(x0 + 2, y1 - 9), (x1 - 2, y1 - 9)], fill=rgb('a3641f'))          # the floor inside
    d.rectangle([x0 - 1, y1 - 2, x1 + 1, y1], fill=STONE)                     # the step
    d.line([(x0 - 1, y1 - 2), (x1 + 1, y1 - 2)], fill=WHITE); d.line([(x0 - 1, y1), (x1 + 1, y1)], fill=STONE_LO)
    m = (x0 + x1) // 2
    d.line([(x0 - 1, y0), (x1 + 1, y0)], fill=WOOD_DK)
    for a, b in ((x0 + 1, m - 3), (m + 3, x1 - 1)):
        d.rectangle([a, y0 + 1, b, y0 + 12], fill=col)
        d.line([(b, y0 + 1), (b, y0 + 12)], fill=lo)
        c = (a + b) // 2
        d.line([(c, y0 + 8), (c, y0 + 12)], fill=lo)
        if mark:
            d.rectangle([c - 2, y0 + 3, c + 1, y0 + 6], fill=mark)


def outline_hull(im, hull):
    """Ink the outer silhouette only. `hull` (an L mask) counts as solid, so the
    gaps of an open lattice inside it are not edged and stay see-through."""
    f = im.copy()
    hole = ImageChops.multiply(hull, f.getchannel('A').point(lambda v: 0 if v else 255))
    f.paste((1, 2, 3, 255), (0, 0), hole)
    before = f.getchannel('A')
    outline(f)
    im.paste(INK, (0, 0), ImageChops.subtract(f.getchannel('A'), before))


def burst(d, cx, cy, r0, r1, n=9, fill=rgb('2a1418'), turn=8):
    """A jagged hole smashed through a board."""
    pts = []
    for k in range(n * 2):
        r = r0 if k % 2 == 0 else r1
        a = math.radians(k * 180.0 / n + turn)
        pts.append((round(cx + r * math.cos(a)), round(cy + r * 0.85 * math.sin(a))))
    d.polygon(pts, fill=fill)


P_IRON = (rgb('7a8598'), rgb('4d566b'), rgb('363c50'), rgb('23283a'))
P_HORN = (WHITE, DOUGH, DOUGH_LO, DOUGH_DK)


# ==============================================================================
# Station front
# ==============================================================================
# ---- the house look (#429): the station front and the wheel mall in the sheets' colours, rectangles and pixels only ----
import house_look as hl                                      # noqa: E402
from generate_hokkaido import seg                            # noqa: E402
from generate_sendai_art import pane, modelled               # noqa: E402

SF_ST = tuple(rgb(t) for t in ('dae2e4', 'a4b0b5', '848295', '575f79', '47485d'))     # steel, light to dark
SF_DK, SF_DEEP, SF_WHITE = rgb('2a2636'), rgb('191c2a'), rgb('fafcfd')
SF_CR, SF_CR_LO, SF_CR_DK = rgb('e4cecc'), rgb('be9e8c'), rgb('8e7366')                # cream stone
SF_GLASS, SF_GLARE = rgb('2c2d51'), rgb('4b6396')                                      # what pane() paints
SF_ROOF = tuple(rgb(t) for t in ('425faa', '5a86de', '7db9fa', 'bbe9ff'))              # roof glass, dark to light
SF_FAR, SF_FAR_HI = rgb('3c396d'), rgb('444679')
SF_G = tuple(rgb(t) for t in ('86624f', 'a7843b', 'c6a663', 'f3d890'))                 # gold; [2] is the lamps
SF_R = tuple(rgb(t) for t in ('8a3a22', 'aa4d31', 'd16b56', 'e78d7b'))                 # red
SF_OR, SF_OR_HI = rgb('ce6a42'), rgb('f6a583')
SF_GR = tuple(rgb(t) for t in ('506b6b', '6c8e7f', '93c297'))                          # green
SF_NAVY = rgb('314b8e')
SF_WOOD, SF_WOOD_DK = rgb('7f513b'), rgb('594b45')
SF_SKIN = rgb('d7b6ab')
SF_SLATE = tuple(rgb(t) for t in ('444f5e', '5b6c79', '698592'))                       # a flat roof, dark to light
SF_PINK = rgb('ff9b92')
SF_CREAM = (SF_CR, SF_WHITE, SF_CR_LO, SF_CR_DK)                                       # (base, hi, lo, line)
SF_COS = (1000, 981, 924, 831, 707, 556, 383, 195, 0)        # cos(k x 11.25 degrees) x 1000, k = 0..8
SF_MARKS = ((0, -9), (5, -8), (8, -5), (9, 0), (8, 5), (5, 8), (0, 9), (-5, 8), (-8, 5), (-9, 0), (-8, -5), (-5, -8))


def sf_top(x):
    """The station roof's top row at x: high in the west, 20 rows lower in the east."""
    return 3 + (20 * x + 159) // 319


def sf_at(cx, cy, r, k):
    """The point r from (cx, cy) in direction k of 32 (clockwise from east), rounded the same way on both sides."""
    q, i = divmod(k % 32, 8)
    c, s = SF_COS[i], SF_COS[8 - i]
    c, s = ((c, s), (-s, c), (-c, -s), (s, -c))[q]

    def near(v):
        return (abs(v) + 500) // 1000 * (1 if v >= 0 else -1)
    return cx + near(r * c), cy + near(r * s)


def sf_ring(im, cx, cy, r0, r1, colour):
    """Paint the pixels from r0 to r1 out from (cx, cy), an integer test; colour(dx, dy) picks each."""
    px = im.load()
    lo, hi = (r0 * r0 - r0 if r0 else -1), r1 * r1 + r1
    for y in range(cy - r1, cy + r1 + 1):
        for x in range(cx - r1, cx + r1 + 1):
            dx, dy = x - cx, y - cy
            if lo < dx * dx + dy * dy <= hi:
                c = colour(dx, dy)
                if c:
                    px[x, y] = c


def sf_stroke(im, x0, y0, x1, y1, brush):
    """A slanted stroke by seg: brush is ((dx, dy, colour), ...) laid at every step."""
    px = im.load()

    def put(x, y):
        for dx, dy, c in brush:
            px[x + dx, y + dy] = c
    seg(put, x0, y0, x1, y1)


def sf_courses(d, x0, y0, x1, y1, base, hi, joint, w=8, h=4):
    """Stone or brick in courses: a lit top row to each, a joint under it, every other course shifted."""
    for y in range(y0, y1 + 1):
        r = (y - y0) % h
        for x in range(x0, x1 + 1):
            if r == h - 1 or (x - x0 + (w // 2 if (y - y0) // h % 2 else 0)) % w == w - 1:
                c = joint
            else:
                c = hi if r == 0 else base
            d.point((x, y), fill=c)


def sf_piers(d, x0, y0, x1, y1):
    """A cream stone upright: lit down the west column, shaded down the east."""
    d.rectangle([x0, y0, x1, y1], fill=SF_CR)
    d.rectangle([x0, y0, x0, y1], fill=SF_WHITE)
    d.rectangle([x1, y0, x1, y1], fill=SF_CR_LO)


def sf_glass(d, x0, x1, top, bands, bar=10, ridge=2):
    """Roof glass seen from above and in front: bands of 7 rows, lighter toward the eave, one dithered
    row before each join, steel-white bars every `bar` px and at the joins, a slanted glare, a white ridge.
    top(x) is the first row at x."""
    n = 7 * bands
    for x in range(x0, x1 + 1):
        t = top(x)
        for k in range(n):
            b = k // 7
            if k < ridge or (x - x0) % bar == 0 or (k % 7 == 0 and k):
                c = SF_WHITE
            elif ((x + 2 * k) // 14) % 5 == 0:
                c = SF_ROOF[3]
            elif k % 7 == 6 and b < bands - 1 and (x + k) % 2:
                c = SF_ROOF[3 - bands + b + 1]
            else:
                c = SF_ROOF[3 - bands + b]
            d.point((x, t + k), fill=c)


def sf_housing(d, x0, y0, x1, y1):
    """A board's steel housing: the lip lightest, the left lit, the right and foot dark."""
    d.rectangle([x0, y0, x1, y1], fill=SF_ST[2])
    d.rectangle([x0, y0, x0, y1], fill=SF_ST[1])
    d.rectangle([x1, y0, x1, y1], fill=SF_ST[3]); d.rectangle([x0, y1, x1, y1], fill=SF_ST[3])
    d.rectangle([x0, y0, x1, y0], fill=SF_ST[0])


def sf_doors(d, x0, y0, x1, y1, frame=SF_ST[2]):
    """A pair of glazed doors: a pane each side of the middle column, a handle either side of it."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    d.rectangle([x0, y0, x1, y0], fill=SF_ST[1])
    mid = (x0 + x1) // 2
    pane(d, x0 + 1, y0 + 1, mid - 1, y1 - 1)
    pane(d, mid + 1, y0 + 1, x1 - 1, y1 - 1)
    for x in (mid - 2, mid + 2):
        d.rectangle([x, (y0 + y1) // 2 - 1, x, (y0 + y1) // 2 + 1], fill=SF_G[2])


def sf_window(d, x0, y0, x1, y1, frame=SF_ST[3]):
    """A shop window: dark glass in a frame, a dim gold lamp strip at its head."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    pane(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    d.rectangle([x0 + 2, y0 + 1, x1 - 2, y0 + 1], fill=SF_G[2])
    d.point(((x0 + x1) // 2, y0 + 1), fill=SF_G[3])


def sf_sill(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SF_CR)
    d.rectangle([x0, y0, x1, y0], fill=SF_WHITE); d.rectangle([x0, y1, x1, y1], fill=SF_CR_LO)


def sf_flat_roof(d, x0, y0, x1, y1):
    """A flat roof seen from above: slate in a steel coping, a lit row under the coping."""
    d.rectangle([x0, y0, x1, y1], fill=SF_ST[1])
    d.rectangle([x0, y0, x1, y0], fill=SF_ST[0]); d.rectangle([x0, y0, x0, y1], fill=SF_ST[0])
    d.rectangle([x0, y1, x1, y1], fill=SF_ST[2]); d.rectangle([x1, y0, x1, y1], fill=SF_ST[2])
    a, b = x0 + 1, y0 + 1
    for y in range(b, y1):
        for x in range(a, x1):
            joint = (y - b) % 5 == 4 or (x - a + ((y - b) // 5) * 6) % 12 == 11
            d.point((x, y), fill=SF_SLATE[2] if y == b else (SF_SLATE[0] if joint else SF_SLATE[1]))


def sf_walker(d, x, y, shirt, shirt_lo, hair=SF_DEEP, legs=SF_GLASS):
    """A person, 7 x 17, standing with the feet at y: hair, skin, a shirt shaded down its east column."""
    d.rectangle([x - 2, y - 4, x - 1, y], fill=legs); d.rectangle([x + 1, y - 4, x + 2, y], fill=legs)
    d.rectangle([x - 3, y - 10, x + 3, y - 5], fill=shirt)
    d.rectangle([x + 2, y - 10, x + 3, y - 5], fill=shirt_lo)
    d.rectangle([x - 3, y - 8, x - 3, y - 6], fill=SF_SKIN)
    d.rectangle([x - 2, y - 15, x + 2, y - 11], fill=SF_SKIN)
    d.rectangle([x - 2, y - 16, x + 2, y - 14], fill=hair); d.point((x - 2, y - 13), fill=hair)


def sf_bust(d, x, y, fill=SF_DEEP):
    """A head and shoulders seen through glass, the shoulders' foot at y."""
    d.rectangle([x - 2, y - 11, x + 2, y - 7], fill=fill)
    d.rectangle([x - 1, y - 6, x + 1, y - 6], fill=fill)
    d.rectangle([x - 5, y - 5, x + 5, y], fill=fill)


def sf_clock(im, d, cx, cy):
    """The meeting-spot clock, a pixel at a time: a dim gold ring lit on the upper left, a white face shaded
    on the lower right, twelve marks, the hands at ten past ten."""
    def tone(dx, dy):
        q = dx * dx + dy * dy
        if q > 12 * 12 + 12:
            return SF_G[3] if dx + dy < -14 else (SF_G[2] if dx + dy < 0 else SF_G[1])
        if q > 11 * 11 + 11:
            return SF_G[0]
        return SF_CR if dx + dy > 8 else SF_WHITE
    sf_ring(im, cx, cy, 0, 14, tone)
    for k, (dx, dy) in enumerate(SF_MARKS):
        d.point((cx + dx, cy + dy), fill=SF_DK if k % 3 == 0 else SF_ST[3])
    sf_stroke(im, cx, cy, cx - 5, cy - 6, ((0, 0, SF_DK), (1, 0, SF_DK)))
    sf_stroke(im, cx, cy, cx + 7, cy + 2, ((0, 0, SF_DK),))
    d.point((cx, cy), fill=SF_R[1])


def sf_name(im, cx, y, s, colour):
    """A name in full-width capitals, stamped at x and x + 1 for a 2px stroke, centred on cx."""
    w, _ = hl.text_size(s)
    x = cx - (w + 1) // 2
    hl.text(im, x, y, s, colour)
    hl.text(im, x + 1, y, s, colour)


def sf_word(im, x0, x1, y, s, colour, shadow):
    """A fascia's word, centred between x0 and x1, its (+1, +1) shadow in the ground's dark tone."""
    w, _ = hl.text_size(s)
    hl.text(im, (x0 + x1 + 1 - w) // 2, y, s, colour, shadow=shadow)


def sf_gondola(d, gx, gy, gold):
    """A cabin hung level from (gx, gy): a red roof row, a window, cream or gold, lit on the west."""
    base, hi, lo = (SF_G[2], SF_G[3], SF_G[1]) if gold else (SF_CR, SF_WHITE, SF_CR_LO)
    d.point((gx, gy - 1), fill=SF_ST[3])
    d.rectangle([gx - 4, gy, gx + 4, gy + 8], fill=base)
    d.rectangle([gx - 4, gy, gx - 4, gy + 8], fill=hi); d.rectangle([gx + 4, gy, gx + 4, gy + 8], fill=lo)
    d.rectangle([gx - 4, gy + 8, gx + 4, gy + 8], fill=lo)
    d.rectangle([gx - 4, gy, gx + 4, gy], fill=SF_R[1])
    d.rectangle([gx - 3, gy + 2, gx + 3, gy + 4], fill=SF_GLASS); d.point((gx - 3, gy + 2), fill=SF_GLARE)


def station_front():
    """Osaka Station as its roof: one great sloping plane of glass, wider than
    the building and higher than anything beside it, on white steel trees; under
    it the open deck with the gold clock, a train standing at the platform
    behind, and a low stone front of shops with the doors in the middle."""
    im, d = canvas(10, 6)                # 320 x 192
    top = sf_top
    # ---- the far gate building, in shade under the roof ----------------------------
    for x in range(12, 308):
        d.rectangle([x, top(x) + 28, x, 97], fill=SF_FAR)
    for y in range(33, 70, 7):
        for x in range(14, 306):
            if y > top(x) + 30 and x % 6 != 5:
                d.point((x, y), fill=SF_FAR_HI)
                d.rectangle([x, y + 1, x, y + 3], fill=SF_GLASS)
    # ---- a train standing at the platform -----------------------------------------
    d.rectangle([14, 71, 305, 72], fill=SF_ST[2])
    d.rectangle([14, 73, 305, 88], fill=SF_CR)
    d.rectangle([14, 73, 305, 73], fill=SF_WHITE); d.rectangle([14, 87, 305, 88], fill=SF_CR_LO)
    d.rectangle([14, 84, 305, 85], fill=SF_OR)
    for x in range(18, 300, 9):
        k = ((x - 18) % 72) // 9
        if k == 7:
            d.rectangle([x + 2, 73, x + 4, 88], fill=SF_DK)                         # between two cars
        elif k in (2, 5):
            d.rectangle([x, 75, x + 6, 88], fill=SF_ST[1])
            d.rectangle([x, 75, x, 88], fill=SF_ST[0]); d.rectangle([x + 6, 75, x + 6, 88], fill=SF_ST[2])
            d.rectangle([x + 1, 76, x + 2, 82], fill=SF_GLASS); d.rectangle([x + 4, 76, x + 5, 82], fill=SF_GLASS)
        else:
            d.rectangle([x, 76, x + 6, 81], fill=SF_GLASS)
            d.rectangle([x, 76, x + 6, 76], fill=SF_GLARE)
    d.rectangle([12, 89, 307, 91], fill=SF_ST[4])
    # ---- the white steel trees that carry the roof --------------------------------
    for x in (52, 124, 196, 268):
        for bx in (x - 22, x, x + 22):
            seg(lambda a, b: d.point((a, b + 1), fill=SF_ST[1]), x, 66, bx, top(bx) + 27)
            seg(lambda a, b: d.point((a, b), fill=SF_WHITE), x, 66, bx, top(bx) + 27)
        d.rectangle([x - 1, 64, x + 2, 95], fill=SF_ST[0])
        d.rectangle([x - 1, 64, x - 1, 95], fill=SF_WHITE); d.rectangle([x + 2, 64, x + 2, 95], fill=SF_ST[1])
    # ---- the two stone pylons at its ends -----------------------------------------
    for x0 in (8, 298):
        t = top(x0) + 28
        sf_courses(d, x0, t, x0 + 13, 97, SF_CR, SF_CR, SF_CR_LO, w=7, h=5)
        d.rectangle([x0, t, x0, 97], fill=SF_WHITE)
        d.rectangle([x0 + 12, t, x0 + 12, 97], fill=SF_CR_LO); d.rectangle([x0 + 13, t, x0 + 13, 97], fill=SF_CR_DK)
        pane(d, x0 + 5, t + 6, x0 + 8, 90, step=6)
    # ---- people on the deck, the clock they meet under -----------------------------
    crowd = ((30, SF_R[1], SF_R[0], SF_DEEP), (40, SF_CR, SF_CR_LO, SF_WOOD_DK), (70, SF_GR[1], SF_GR[0], SF_DEEP),
             (104, SF_G[2], SF_G[1], SF_DEEP), (112, SF_R[2], SF_R[1], SF_WOOD_DK), (146, SF_NAVY, SF_GLASS, SF_DEEP),
             (170, SF_CR, SF_CR_LO, SF_ST[3]), (216, SF_R[1], SF_R[0], SF_DEEP), (228, SF_GR[2], SF_GR[1], SF_WOOD_DK),
             (250, SF_GR[0], SF_ST[4], SF_DEEP), (284, SF_OR, SF_R[1], SF_DEEP))
    for i, (x, sh, lo, hr) in enumerate(crowd):
        sf_walker(d, x, 95, sh, lo, hr, (SF_GLASS, SF_ST[4])[i % 2])
    cxk, cyk = 88, 53
    d.rectangle([cxk - 2, 62, cxk + 1, 95], fill=SF_G[1])
    d.rectangle([cxk - 2, 62, cxk - 2, 95], fill=SF_G[2]); d.rectangle([cxk + 1, 62, cxk + 1, 95], fill=SF_G[0])
    d.rectangle([cxk - 5, 92, cxk + 4, 95], fill=SF_G[0]); d.rectangle([cxk - 5, 92, cxk + 4, 92], fill=SF_G[1])
    sf_clock(im, d, cxk, cyk)
    d.rectangle([8, 91, 311, 91], fill=SF_WHITE); d.rectangle([8, 92, 311, 92], fill=SF_ST[1])   # the deck's rail
    for x in range(8, 312, 12):
        d.rectangle([x, 93, x, 95], fill=SF_ST[2])
    # ---- the roof: glass seen from above in a white steel grid, a truss under its eave ----
    sf_glass(d, 1, 318, top, 3)
    for x in range(1, 319):
        t = top(x)
        d.rectangle([x, t + 21, x, t + 21], fill=SF_ST[0])
        d.rectangle([x, t + 22, x, t + 26], fill=SF_ST[3])
        w = x % 10
        d.point((x, t + 22 + min(4, w if w < 5 else 10 - w)), fill=SF_ST[1])
        d.point((x, t + 27), fill=SF_ST[2])
    # ---- the stone front under the deck --------------------------------------------
    sf_courses(d, 4, 100, 315, 187, SF_CR, SF_CR, SF_CR_LO, w=10, h=5)
    d.rectangle([1, 96, 318, 99], fill=SF_ST[1])
    d.rectangle([1, 96, 318, 96], fill=SF_ST[0]); d.rectangle([1, 99, 318, 99], fill=SF_ST[2])
    hl.shade(im, (4, 100, 315, 119), SF_CREAM)
    d.rectangle([4, 120, 315, 120], fill=SF_CR_DK)
    sf_name(im, 250, 104, 'ＯＳＡＫＡ', SF_R[0])                                  # the name, east of the doors
    sf_housing(d, 22, 102, 114, 117)                                               # the departures board, west of them
    hl.scanlines(im, (23, 104, 113, 116), SF_DEEP, SF_DK)
    for j, y in enumerate((105, 108, 111, 114)):
        d.rectangle([26, y, 36, y], fill=SF_GR[2])
        d.rectangle([41, y, 41 + 14 + (h3(j, 2, 1) % 4) * 6, y], fill=SF_OR_HI)
        d.rectangle([88, y, 98, y], fill=SF_OR_HI if j % 2 else SF_R[3])
        d.rectangle([103, y, 109, y], fill=SF_ROOF[2])

    def bay(x0, x1, mat, word, fg, shadow):
        hl.shade(im, (x0, 123, x1, 133), mat)
        sf_word(im, x0, x1, 124, word, fg, shadow)
        sf_window(d, x0, 136, x1, 182)
        sf_sill(d, x0, 183, x1, 187)

    # a bakery: loaves on three shelves
    bay(9, 57, (SF_R[1], SF_R[2], SF_R[0], SF_R[0]), 'BAKERY', SF_CR, SF_R[0])
    for j, sy in enumerate((151, 164, 177)):
        d.rectangle([10, sy, 56, sy], fill=SF_WOOD); d.rectangle([10, sy + 1, 56, sy + 1], fill=SF_WOOD_DK)
        for i, x in enumerate(range(13 + (j % 2) * 3, 52, 8)):
            c, hi = ((SF_G[1], SF_G[2]), (SF_OR, SF_OR_HI), (SF_G[0], SF_G[1]))[(i + j) % 3]
            d.rectangle([x, sy - 4, x + 5, sy - 1], fill=c); d.rectangle([x + 1, sy - 5, x + 4, sy - 5], fill=c)
            d.rectangle([x + 1, sy - 4, x + 3, sy - 4], fill=hi)
    # the ticket office: two clerks at a counter
    bay(65, 117, (SF_GR[1], SF_GR[2], SF_GR[0], SF_GR[0]), 'TICKETS', SF_WHITE, SF_GR[0])
    d.rectangle([91, 139, 91, 160], fill=SF_ST[3])
    sf_bust(d, 78, 160); sf_bust(d, 104, 160)
    d.rectangle([66, 161, 116, 164], fill=SF_ST[1])
    d.rectangle([66, 161, 116, 161], fill=SF_ST[0]); d.rectangle([66, 164, 116, 164], fill=SF_ST[2])
    hl.shade(im, (66, 165, 116, 181), (SF_GR[1], SF_GR[2], SF_GR[0], SF_GR[0]))
    for x in (74, 100):
        d.rectangle([x, 169, x + 8, 176], fill=SF_CR); d.rectangle([x, 169, x + 8, 169], fill=SF_WHITE)
        d.rectangle([x + 2, 171, x + 6, 171], fill=SF_GR[0]); d.rectangle([x + 2, 174, x + 5, 174], fill=SF_GR[0])
    # a cafe: two people at a table under a hanging lamp
    bay(203, 251, (SF_NAVY, SF_ROOF[0], SF_GLASS, SF_GLASS), 'CAFE', SF_CR, SF_GLASS)
    sf_bust(d, 215, 163); sf_bust(d, 239, 163)
    d.rectangle([221, 163, 233, 164], fill=SF_WOOD); d.rectangle([227, 165, 227, 167], fill=SF_WOOD_DK)
    d.rectangle([222, 160, 224, 162], fill=SF_WHITE); d.rectangle([230, 160, 232, 162], fill=SF_WHITE)
    d.rectangle([204, 168, 250, 181], fill=SF_WOOD); d.rectangle([204, 168, 250, 168], fill=SF_G[0])
    for x in range(210, 250, 8):
        d.rectangle([x, 170, x, 181], fill=SF_WOOD_DK)
    d.rectangle([227, 139, 227, 140], fill=SF_DK)                                       # a hanging lamp
    d.rectangle([223, 141, 231, 146], fill=SF_NAVY); d.rectangle([223, 141, 231, 141], fill=SF_ROOF[0])
    d.rectangle([224, 147, 230, 147], fill=SF_G[2]); d.point((227, 147), fill=SF_G[3])
    # a station-bento counter: lacquer boxes stacked, a clerk
    bay(261, 311, (SF_R[2], SF_R[3], SF_R[1], SF_R[0]), 'BENTO', SF_WHITE, SF_R[0])
    for j, sy in enumerate((152, 162, 172)):
        d.rectangle([262, sy, 294, sy], fill=SF_WOOD)
        for i, x in enumerate(range(264, 290, 9)):
            d.rectangle([x, sy - 5, x + 6, sy - 1], fill=(SF_R[1], SF_DK, SF_R[0])[(i + j) % 3])
            d.rectangle([x + 1, sy - 4, x + 3, sy - 2], fill=SF_CR)
            d.point((x + 5, sy - 4), fill=(SF_G[2], SF_GR[2], SF_OR_HI)[(i + j * 2) % 3])
    sf_bust(d, 302, 172)
    hl.shade(im, (262, 173, 310, 181), (SF_R[1], SF_R[2], SF_R[0], SF_R[0]))
    for x in (4, 59, 119, 197, 253, 312):                                       # stone piers
        sf_piers(d, x, 122, x + 3, 187)
    # the way in: a glass canopy, two pairs of doors (cells 4 and 5 of row 5)
    d.rectangle([126, 126, 193, 187], fill=SF_ST[3])
    sf_doors(d, 129, 128, 158, 187); sf_doors(d, 161, 128, 190, 187)
    sf_glass(d, 121, 198, lambda x: 112, 1, bar=11)
    d.rectangle([121, 119, 198, 119], fill=SF_ROOF[0])
    d.rectangle([121, 120, 198, 123], fill=SF_ROOF[1])
    d.rectangle([121, 123, 198, 123], fill=SF_ROOF[0])
    for x in range(121, 199, 11):
        d.rectangle([x, 112, x, 123], fill=SF_WHITE)
    d.rectangle([121, 124, 198, 124], fill=SF_ST[0]); d.rectangle([121, 125, 198, 125], fill=SF_ST[1])
    d.rectangle([121, 126, 198, 126], fill=SF_ST[2])
    for x in range(125, 197, 6):
        d.point((x, 127), fill=SF_G[2])
    d.rectangle([2, 188, 317, 190], fill=SF_ST[1])                              # the footing
    d.rectangle([2, 188, 317, 188], fill=SF_ST[0]); d.rectangle([2, 190, 317, 190], fill=SF_ST[2])
    outline(im)
    return im


def wheel_mall():
    """The station district's other landmark: a red wheel rising out of the roof
    of a shopping block."""
    W, H = 160, 224
    im, d = canvas(5, 7)
    cx, cy, R = 80, 68, 62
    hull = Image.new('L', (W, H), 0)
    for dy in range(-R, R + 1):                                    # the disc the ink goes round
        dx = math.isqrt(R * R + R - dy * dy)
        hull.paste(255, (cx - dx, cy + dy, cx + dx + 1, cy + dy + 1))
    # ---- the wheel: a far set of spokes, a near set, two rims, bulbs, gondolas ----
    for k in range(1, 32, 2):
        sf_stroke(im, cx, cy, *sf_at(cx, cy, 60, k), ((0, 0, SF_R[0]),))
    px = im.load()
    for k in range(0, 32, 2):
        def put(x, y):
            px[x, y] = SF_R[3] if x < cx else SF_R[2]
            px[x + 1, y] = SF_R[1]
        seg(put, cx, cy, *sf_at(cx, cy, 60, k))
    sf_ring(im, cx, cy, 59, 62, lambda dx, dy: SF_R[3] if dx + dy < 0 else SF_R[1])
    sf_ring(im, cx, cy, 60, 60, lambda dx, dy: SF_R[2] if dx + dy < 0 else SF_R[0])
    sf_ring(im, cx, cy, 45, 46, lambda dx, dy: SF_R[2] if dx + dy < 0 else SF_R[0])
    for k in range(32):
        d.point(sf_at(cx, cy, 61, k), fill=SF_G[3] if k % 8 == 4 else SF_G[2])
    for k in range(0, 32, 2):
        sf_gondola(d, *sf_at(cx, cy, R, k), gold=k % 4 == 2)
    # ---- the block: a flat roof the wheel stands in, the name, brick, glass ----------
    sf_flat_roof(d, 3, 110, 156, 121)
    for y in range(113, 116):                                      # the wheel's shade on the roof
        for x in range(38, 123):
            if y < 115 or (x + y) % 2:
                d.point((x, y), fill=SF_SLATE[0])
    d.rectangle([33, 111, 38, 112], fill=SF_DK); d.rectangle([122, 111, 127, 112], fill=SF_DK)   # where the rim goes in
    sf_courses(d, 6, 122, 153, 221, SF_R[1], SF_R[2], SF_R[0], w=8, h=4)
    d.rectangle([150, 122, 153, 221], fill=SF_R[0])
    hl.shade(im, (10, 122, 149, 140), SF_CREAM)
    sf_name(im, cx, 127, 'ＷＨＥＥＬ　ＰＬＡＺＡ', SF_R[0])
    d.rectangle([10, 141, 149, 141], fill=SF_R[0])
    d.rectangle([58, 144, 101, 186], fill=SF_ST[2])                 # the glass atrium: floors, escalators
    pane(d, 59, 145, 100, 185)
    for y in (158, 172):
        d.rectangle([59, y, 100, y], fill=SF_ST[1])
    for (a, b) in (((64, 157), (82, 146)), ((78, 171), (96, 159)), ((64, 184), (82, 173))):
        sf_stroke(im, *a, *b, ((0, 0, SF_ST[2]), (0, 1, SF_ST[2]), (0, -2, SF_G[2])))
    for x, y in ((90, 157), (70, 171), (92, 185), (68, 157)):
        d.rectangle([x - 1, y - 6, x + 1, y - 1], fill=SF_DEEP); d.rectangle([x - 1, y - 9, x + 1, y - 7], fill=SF_DEEP)
    for x in (70, 80, 90):
        d.rectangle([x, 145, x, 185], fill=SF_ST[0])
    posters = (SF_PINK, SF_GR[2], SF_G[2], SF_ROOF[2], SF_R[3])
    for j, y in enumerate((146, 160, 174)):                         # display windows either side
        for i, x in enumerate((12, 28, 44, 106, 122, 138)):
            d.rectangle([x, y, x + 11, y + 10], fill=SF_R[0])
            pane(d, x + 1, y + 1, x + 10, y + 9, step=7)
            if (i + j) % 4 != 3:
                d.rectangle([x + 3, y + 3, x + 8, y + 9], fill=posters[(i * 2 + j) % 5])
                d.rectangle([x + 5, y + 5, x + 6, y + 6], fill=SF_CR)
    d.rectangle([2, 188, 157, 193], fill=SF_CR)                    # the canopy
    d.rectangle([2, 188, 157, 188], fill=SF_WHITE); d.rectangle([2, 193, 157, 193], fill=SF_CR_LO)
    d.rectangle([6, 194, 153, 194], fill=SF_R[0])
    for x0, x1 in ((10, 60), (100, 149)):                           # shop windows: mannequins
        sf_window(d, x0, 196, x1, 218, frame=SF_R[0])
        for i, x in enumerate(range(x0 + 8, x1 - 4, 11)):
            sh = posters[(i + x0) % 5]
            sf_walker(d, x, 217, sh, SF_R[1] if sh in (SF_PINK, SF_R[3]) else SF_ST[2], SF_ST[3], (SF_DK, SF_ST[2])[i % 2])
        sf_sill(d, x0, 219, x1, 221)
    sf_doors(d, 66, 196, 93, 221)
    d.rectangle([4, 222, 155, 222], fill=SF_ST[2])
    # ---- the legs that carry the hub down into the roof, and the hub -----------------
    for x in (59, 101):                                             # the plinths
        d.rectangle([x - 4, 114, x + 4, 119], fill=SF_ST[1])
        d.rectangle([x - 4, 114, x + 4, 114], fill=SF_ST[0]); d.rectangle([x + 4, 114, x + 4, 119], fill=SF_ST[2])
        d.rectangle([x - 4, 119, x + 4, 119], fill=SF_ST[2])
        sf_stroke(im, cx, cy, x, 114, ((-1, 0, SF_WHITE), (0, 0, SF_ST[1]), (1, 0, SF_ST[2])))
    hub = hl.canvas(W, H)
    sf_ring(hub, cx, cy, 0, 8, lambda dx, dy: SF_R[2])
    modelled(hub, (cx - 9, cy - 9, cx + 9, cy + 9), SF_R[2], SF_R[3], SF_R[1], SF_R[0])
    hl.stamp(im, hub, 0, 0)
    sf_ring(im, cx, cy, 0, 4, lambda dx, dy: SF_WHITE if dx + dy < -2 else (SF_CR if dx + dy < 3 else SF_CR_LO))
    outline_hull(im, hull)
    return im
# ---- end of the house look (#429) ----


# ==============================================================================
# Dotonbori, redrawn
# ==============================================================================
def gyoza_izakaya():
    im, d = canvas(4, 5)                 # 128 x 160
    # upper storey: plaster between dark posts, a row of lattice windows, the name
    d.rectangle([8, 54, 119, 110], fill=PAPER)
    d.rectangle([112, 54, 119, 110], fill=PAPER_LO)
    for x in (8, 44, 81, 117):
        d.rectangle([x, 54, x + 2, 110], fill=TIMBER); d.line([(x + 2, 54), (x + 2, 110)], fill=TIMBER_DK)
    d.rectangle([8, 76, 119, 78], fill=TIMBER); d.line([(8, 78), (119, 78)], fill=TIMBER_DK)
    for x in (13, 50, 87):
        lit_window(d, x, 58, x + 27, 73, frame=TIMBER_DK, bars=4)
    pent_roof(d, 8, 44, 119, 9)
    d.rectangle([20, 39, 107, 43], fill=KAWARA_LO); d.line([(20, 39), (107, 39)], fill=KAWARA_HI)
    # the plate on the roof and its three dumplings, a fourth lifted in giant chopsticks
    ball(im, 60, 36, 46, 11, (WHITE, rgb('eef2f8'), rgb('c3cde0'), rgb('8ea0c4')))
    d.arc([18, 27, 102, 45], 0, 360, fill=INDIGO_HI)
    d.arc([26, 30, 94, 43], 200, 340, fill=rgb('c3cde0'))
    gyoza(im, d, 36, 28, 13, 9); gyoza(im, d, 84, 28, 13, 9); gyoza(im, d, 60, 31, 14, 10)
    d.line([(127, 3), (90, 14)], fill=VERM_DK, width=2); d.line([(127, 2), (90, 13)], fill=VERM)
    d.line([(127, 12), (92, 20)], fill=VERM_DK, width=2); d.line([(127, 11), (92, 19)], fill=VERM)
    gyoza(im, d, 88, 14, 11, 8)
    d.line([(98, 10), (88, 13)], fill=VERM); d.line([(100, 17), (90, 19)], fill=VERM)
    steam(im, 40, 14, 3); steam(im, 62, 16, 2, 1)
    # the name board in solid letters, lanterns
    board(d, 28, 82, 99, 104, VERM, rim=VERM_DK, lamp=False, hi=VERM_HI)
    ctext(d, 'GYOZA', 64, 86, WHITE, 2)
    d.line([(31, 102), (96, 102)], fill=YEL)
    chochin(d, 12, 82, 13, 22, WHITE, WHITE, PAPER_LO, mark=VERM)
    chochin(d, 103, 82, 13, 22, WHITE, WHITE, PAPER_LO, mark=VERM)
    # the front: pent roof, lattice, noren over the door
    d.rectangle([8, 118, 119, 157], fill=TIMBER)
    d.rectangle([112, 118, 119, 157], fill=TIMBER_LO)
    pent_roof(d, 6, 110, 121, 8)
    doorway(d, 34, 123, 61, 157, INDIGO, INDIGO_LO, mark=WHITE)
    lit_window(d, 68, 126, 114, 148, frame=TIMBER_DK, bars=4)
    for x in (76, 88, 101):                                                     # bottles on the sill
        d.rectangle([x, 140, x + 2, 147], fill=(TEAL_DK, rgb('7a4a1c'), TEAL_LO)[x % 3])
        d.point((x + 1, 139), fill=WHITE)
    d.rectangle([68, 149, 114, 157], fill=TIMBER_LO)
    d.rectangle([12, 128, 29, 150], fill=rgb('1c1a22'))                          # a chalk menu
    for y in range(132, 148, 4):
        d.line([(15, y), (26 - (y % 3), y)], fill=PAPER)
    d.rectangle([14, 144, 18, 147], fill=VERM)
    d.rectangle([6, 158, 121, 159], fill=STONE_LO)
    outline(im)
    return im


def shoe(d, a, t, side):
    """A spiked running shoe from the ankle a to the toe t; the sole and its
    spikes are on `side` (+1 / -1) of that line."""
    tube(d, [a, t], 6.5, 4.5, (WHITE, YEL_HI, YEL, YEL_LO))
    L_ = math.hypot(t[0] - a[0], t[1] - a[1]) or 1
    nx, ny = -(t[1] - a[1]) / L_ * side, (t[0] - a[0]) / L_ * side
    d.line([(a[0] + nx * 3, a[1] + ny * 3), (t[0] + nx * 2.5, t[1] + ny * 2.5)], fill=WHITE)
    for f in (0.35, 0.65, 0.95):
        x, y = a[0] + (t[0] - a[0]) * f + nx * 5, a[1] + (t[1] - a[1]) * f + ny * 5
        d.point((round(x), round(y)), fill=CYAN)
    d.line([(a[0] + (t[0] - a[0]) * 0.4, a[1] + (t[1] - a[1]) * 0.4),
            (a[0] + (t[0] - a[0]) * 0.7 - nx * 2, a[1] + (t[1] - a[1]) * 0.7 - ny * 2)], fill=VERM)   # a stripe


def hand(im, d, x, y, dx, dy):
    ball(im, x, y, 3.5, 3.5, P_SKIN)
    d.line([(x + dx, y + dy), (x + dx * 3, y + dy * 3)], fill=SKIN)
    d.line([(x + dx - dy, y + dy + dx), (x + dx * 3 - dy, y + dy * 3 + dx)], fill=SKIN_LO)


def hurdler(im, d, ox, oy):
    """The billboard's athlete: an invented hurdler, side on, mid-leap, built of
    jointed limbs (thigh, shin, upper arm, forearm), hands and spiked shoes."""
    P = lambda x, y: (ox + x, oy + y)                                             # noqa: E731
    # the far arm, swung back and bent
    tube(d, [P(20, -23), P(6, -33)], 7, 5.5, P_SKIN); tube(d, [P(6, -33), P(-7, -25)], 5.5, 4, P_SKIN)
    ball(im, ox + 6, oy - 33, 3, 3, (SKIN, SKIN, SKIN_LO, SKIN_LO))
    hand(im, d, ox - 9, oy - 24, -1, 0)
    # the trailing leg: thigh back and down, the shin folded flat behind
    tube(d, [P(0, 0), P(-17, 12)], 11, 8, P_SKIN); tube(d, [P(-17, 12), P(-39, 4)], 8, 5, P_SKIN)
    ball(im, ox - 17, oy + 12, 4.5, 4.5, P_SKIN)
    shoe(d, P(-39, 4), P(-51, -2), -1)
    # the trunk, leaning into the leap
    tube(d, [P(2, -2), P(22, -24)], 16, 14, P_TEAL)
    d.rectangle([ox + 7, oy - 18, ox + 16, oy - 9], fill=WHITE)
    text(d, '1', ox + 9, oy - 17, INK, 1)
    d.line([(ox + 15, oy - 28), (ox + 26, oy - 19)], fill=YEL_HI)                 # the singlet's trim
    # the lead leg, out straight over the bar
    tube(d, [P(2, 0), P(27, -6)], 11, 8, P_SKIN); tube(d, [P(27, -6), P(51, -2)], 8, 5, P_SKIN)
    ball(im, ox + 27, oy - 6, 4.5, 4.5, P_SKIN)
    shoe(d, P(51, -2), P(57, -13), 1)
    ball(im, ox + 2, oy - 1, 11, 8, P_GOLD)                                       # shorts
    d.line([(ox - 6, oy + 4), (ox + 10, oy + 5)], fill=WHITE)
    # the near arm, reaching for the toes
    tube(d, [P(22, -22), P(36, -16)], 7, 5.5, P_SKIN); tube(d, [P(36, -16), P(50, -19)], 5.5, 4, P_SKIN)
    ball(im, ox + 36, oy - 16, 3, 3, P_SKIN)
    hand(im, d, ox + 52, oy - 19, 1, 0)
    # head: hair streaming back, a pink headband
    d.rectangle([ox + 24, oy - 30, ox + 28, oy - 26], fill=SKIN_LO)
    ball(im, ox + 31, oy - 36, 8, 8, P_SKIN)
    d.pieslice([ox + 22, oy - 45, ox + 39, oy - 28], 160, 320, fill=INK)
    d.polygon([(ox + 24, oy - 40), (ox + 14, oy - 42), (ox + 22, oy - 35)], fill=INK)
    d.line([(ox + 23, oy - 37), (ox + 38, oy - 40)], fill=PINK, width=2)
    d.polygon([(ox + 23, oy - 37), (ox + 15, oy - 36), (ox + 17, oy - 32)], fill=PINK)
    d.rectangle([ox + 35, oy - 36, ox + 36, oy - 35], fill=INK)
    d.line([(ox + 35, oy - 31), (ox + 38, oy - 31)], fill=VERM_LO)


def sprinter_billboard():
    """The canal's great neon board, six cells wide, on a steel gantry over a
    low black-tiled diner."""
    im, d = canvas(6, 6)                 # 192 x 192
    # ---- the board ----------------------------------------------------------------
    d.rectangle([6, 3, 185, 123], fill=INK)
    for y in range(6, 121):                                       # dusk: violet up top, hot pink low
        t = (y - 6) / 114.0
        c = VIOLET_DK if t < 0.28 else (VIOLET_LO if t < 0.5 else (VIOLET if t < 0.68 else PINK_DK))
        d.line([(9, y), (182, y)], fill=c)
    for x in range(9, 183):                                       # the town's roofs along the horizon
        hgt = 4 + h3(x // 7, 3, 9) % 11
        d.line([(x, 84 - hgt), (x, 84)], fill=VIOLET_DK)
        if x % 7 in (2, 4) and h3(x, hgt, 1) % 3 == 0 and hgt > 5:
            d.point((x, 84 - hgt + 2 + h3(x, 2, 2) % 3), fill=WARM)
    for k in range(6):                                            # the track's lanes sweeping under
        for x in range(9, 183):
            y = 87 + k * 7 + round(((x - 96) / 88.0) ** 2 * (3 + k * 2))
            if y < 121:
                d.point((x, y), fill=PINK_HI if k % 2 == 0 else PINK)
    for i, (x, y, w) in enumerate(((14, 40, 30), (20, 50, 40), (12, 60, 26), (24, 70, 20), (16, 30, 16), (30, 78, 14))):
        d.line([(x, y), (x + w, y)], fill=CYAN if i % 2 == 0 else TEAL_HI)     # speed lines
        d.line([(x + 4, y + 1), (x + w - 6, y + 1)], fill=TEAL_LO)
    for x, y in ((24, 14), (104, 12), (150, 20), (172, 40), (128, 26), (166, 14), (90, 20)):
        d.point((x, y), fill=WHITE)
    star(d, 160, 26, 6, YEL_HI)
    # the hurdle, under him
    d.rectangle([62, 82, 118, 86], fill=WHITE)
    for x in range(62, 118, 10):
        d.rectangle([x, 82, x + 4, 86], fill=VERM)
    for x in (65, 115):
        d.rectangle([x, 87, x + 1, 108], fill=WHITE); d.line([(x - 5, 108), (x + 6, 108)], fill=WHITE)
        d.line([(x - 5, 109), (x + 6, 109)], fill=PINK_DK)
    hurdler(im, d, 86, 66)
    text(d, 'NANIWA', 16, 11, VIOLET, 2); text(d, 'NANIWA', 15, 10, CYAN, 2)
    x = 139 - text_w('DASH!', 3) // 2
    text(d, 'DASH!', x + 2, 99, VERM_DK, 3); text(d, 'DASH!', x + 1, 98, VERM, 3); text(d, 'DASH!', x, 97, YEL_HI, 3)
    bulbs(d, 6, 3, 185, 123, 4)
    # ---- the gantry it stands on ----------------------------------------------------
    for x0 in (14, 92, 170):
        bar(d, x0, 124, x0 + 7, 141, STEEL, STEEL_HI, STEEL_DK)
    d.rectangle([10, 124, 181, 126], fill=STEEL_LO); d.line([(10, 124), (181, 124)], fill=STEEL_HI)
    d.rectangle([10, 136, 181, 138], fill=STEEL_LO); d.line([(10, 136), (181, 136)], fill=STEEL_HI)
    for x in range(22, 170, 12):
        if not 86 < x < 100:
            d.line([(x, 127), (x + 6, 135)], fill=STEEL); d.line([(x + 6, 135), (x + 12, 127)], fill=STEEL_LO)
    for x in (40, 66, 124, 150):                                  # floodlights thrown up at the board
        d.rectangle([x, 120, x + 5, 123], fill=STEEL_DK); d.line([(x + 1, 119), (x + 4, 119)], fill=WARM)
    # ---- the diner at its foot: black tile, a lit band of windows ------------------
    BLK = (rgb('2f3440'), rgb('4a5062'), rgb('23262f'), rgb('15171d'))
    facade_tile(d, 6, 142, 185, 189, pal=BLK, tw=6, th=4)
    bar(d, 4, 139, 187, 143, TEAL, TEAL_HI, TEAL_DK)
    d.rectangle([10, 146, 181, 156], fill=rgb('15171d'))
    ctext(d, 'NANIWA DINER', 96, 148, WARM, 1)
    star(d, 46, 151, 3, PINK_HI); star(d, 146, 151, 3, PINK_HI)
    for x in range(12, 181, 6):
        if not 52 < x < 140:
            d.point((x, 151), fill=CYAN if (x // 6) % 2 else WARM)
    for x0, x1 in ((10, 60), (100, 181)):
        d.rectangle([x0, 160, x1, 184], fill=TEAL_DK)
        d.rectangle([x0 + 1, 161, x1 - 1, 183], fill=WARM); d.line([(x0 + 1, 161), (x1 - 1, 161)], fill=WHITE)
        for i, x in enumerate(range(x0 + 9, x1 - 6, 16)):          # diners in booths
            person(d, x, 166, (VERM, INDIGO, TEAL_DK, PINK_LO, TIMBER)[(i + x0) % 5],
                   hair=(INK, TIMBER_LO, rgb('8a8078'))[i % 3])
            d.rectangle([x + 5, 177, x + 10, 178], fill=WHITE)
        d.rectangle([x0 + 1, 179, x1 - 1, 183], fill=VERM_LO); d.line([(x0 + 1, 179), (x1 - 1, 179)], fill=VERM_HI)
        for x in range(x0 + 16, x1, 16):
            d.line([(x, 161), (x, 183)], fill=TEAL_DK)
    glass_door(d, 66, 160, 93, 189, frame=TEAL_DK)
    d.rectangle([4, 190, 187, 191], fill=STONE_LO)
    outline(im)
    return im


def scales(d, pts, w0, w1, pal):
    """Rows of scales over a tube drawn along pts."""
    j = 0
    total = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)) or 1
    run = 0.0
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L_ = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L_, (x1 - x0) / L_
        for k in range(int(L_ // 4)):
            t = k * 4 / L_
            w = (w0 + (w1 - w0) * (run + L_ * t) / total) / 2 - 2
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for f in ((-0.55, 0.15, 0.8) if j % 2 else (-0.85, -0.2, 0.5)):
                if w < 2.5 and f != 0.15 and f != -0.2:
                    continue
                sx, sy = x + nx * w * f, y + ny * w * f
                d.arc([sx - 2, sy - 2, sx + 2, sy + 2], 10, 170, fill=pal[2])
                d.point((round(sx), round(sy) - 1), fill=pal[0])
            j += 1
        run += L_


def dragon_head(im, d, hx, hy, k=1.2):
    """The dragon's head, three-quarters on: horns, a long snout, jaws wide."""
    S = lambda v: int(round(v * k))                                               # noqa: E731
    for s in (1, 2, 3):                                           # the mane, flaring behind the head
        d.polygon([(hx + S(8 + s * 3), hy - S(10)), (hx + S(16 + s * 6), hy - S(22 - s * 6)),
                   (hx + S(12 + s * 3), hy - S(2 - s * 4))], fill=PINK if s % 2 else PINK_LO)
    for s in (-1, 1):                                             # horns
        tube(d, [(hx + S(s * 7 - 2), hy - S(9)), (hx + S(s * 12 - 2), hy - S(21)), (hx + S(s * 9 - 2), hy - S(28))],
             4 * k, 1.5 * k, P_HORN)
    d.polygon([(hx - S(15), hy - S(2)), (hx - S(24), hy - S(9)), (hx - S(16), hy - S(10))], fill=PINK)      # cheek fins
    d.polygon([(hx + S(13), hy - S(4)), (hx + S(22), hy - S(12)), (hx + S(12), hy - S(10))], fill=PINK_LO)
    ball(im, hx, hy, S(16), S(13), P_DRAG)
    for dx, dy in ((-8, -8), (-2, -10), (4, -9), (-11, -3), (9, -5)):                                        # brow scales
        d.arc([hx + S(dx) - 2, hy + S(dy) - 2, hx + S(dx) + 2, hy + S(dy) + 2], 10, 170, fill=DRAG_LO)
    d.polygon([(hx - S(6), hy + S(8)), (hx + S(20), hy + S(10)), (hx + S(16), hy + S(25)), (hx - S(2), hy + S(20))],
              fill=VERM_DK)                                                                                  # the open mouth
    d.polygon([(hx - S(3), hy + S(10)), (hx + S(17), hy + S(12)), (hx + S(14), hy + S(22)), (hx, hy + S(18))], fill=VERM)
    d.polygon([(hx + S(3), hy + S(15)), (hx + S(12), hy + S(16)), (hx + S(9), hy + S(21))], fill=PINK_HI)   # tongue
    ball(im, hx + S(9), hy + S(23), S(9), S(4), P_DRAG)                                                     # the lower jaw
    ball(im, hx + S(8), hy + S(7), S(14), S(7), P_DRAG)                                                     # the snout
    for x in (0, 6, 12, 17):
        d.polygon([(hx + S(x) - 1, hy + S(13)), (hx + S(x) + 1, hy + S(13)), (hx + S(x), hy + S(17))], fill=WHITE)
    for x in (4, 10, 15):
        d.polygon([(hx + S(x) - 1, hy + S(21)), (hx + S(x) + 1, hy + S(21)), (hx + S(x), hy + S(18))], fill=WHITE)
    d.rectangle([hx + S(15), hy + S(3), hx + S(15) + 1, hy + S(3) + 1], fill=INK)
    d.rectangle([hx + S(9), hy + S(2), hx + S(9) + 1, hy + S(2) + 1], fill=INK)
    for ex, r in ((hx - S(5), S(4)), (hx + S(6), S(3))):                                                     # eyes under a heavy brow
        d.ellipse([ex - r, hy - S(7), ex + r, hy - S(7) + r * 2 - 1], fill=YEL_HI)
        d.line([(ex, hy - S(7) + 1), (ex, hy - S(7) + r * 2 - 2)], fill=INK)
        d.line([(ex - r - 1, hy - S(9)), (ex + r + 1, hy - S(7))], fill=DRAG_DK, width=2)
    d.line([(hx + S(19), hy + S(6)), (hx + S(25), hy + S(1)), (hx + S(27), hy + S(8))], fill=YEL_HI)        # whiskers
    d.line([(hx - S(2), hy + S(9)), (hx - S(10), hy + S(14)), (hx - S(9), hy + S(22))], fill=YEL_HI)
    d.polygon([(hx + S(2), hy + S(26)), (hx + S(8), hy + S(33)), (hx + S(12), hy + S(26))], fill=PINK)      # a beard


def claw(d, a, b):
    """A forearm from a to the paw at b, three talons hooked over what it grips."""
    tube(d, [a, b], 9, 8, P_DRAG)
    for k in (-3, 0, 3):
        d.line([(b[0] + k, b[1] + 2), (b[0] + k, b[1] + 7)], fill=WHITE)
        d.point((b[0] + k + 1, b[1] + 7), fill=PAPER_LO)


def dragon_ramen():
    """A ramen shop whose dragon has come through the sign: the head and both
    claws out of a hole smashed in the board, the tail out through the roof at
    the far end."""
    im, d = canvas(4, 5)                 # 128 x 160
    d.rectangle([6, 46, 121, 157], fill=VERM_LO)                  # red lacquer boards, gold trim
    for y in range(50, 108, 5):
        d.line([(6, y), (121, y)], fill=VERM_DK)
    d.line([(6, 46), (6, 157)], fill=VERM_HI); d.rectangle([116, 46, 121, 157], fill=VERM_DK)
    bar(d, 4, 42, 123, 46, YEL_LO, YEL_HI, YEL_DK)
    board(d, 4, 52, 123, 90, YEL, rim=VERM_DK, hi=YEL_HI)
    kana(d, ['ra', 'bar', 'me', 'n'], 8, 60, VERM, 2)
    ctext(d, 'RAMEN', 38, 79, VERM_DK, 1)
    for i, x in enumerate(range(10, 66, 11)):
        chochin(d, x, 93, 8, 10, VERM, VERM_HI, VERM_DK, mark=YEL_HI if i % 2 else None)
    d.rectangle([4, 105, 123, 110], fill=VERM); d.line([(4, 105), (123, 105)], fill=VERM_HI)
    d.line([(4, 110), (123, 110)], fill=YEL); d.line([(4, 111), (123, 111)], fill=VERM_DK)
    # ---- the ground floor: a ticket machine, the door, the kitchen window -----------
    d.rectangle([8, 112, 119, 157], fill=TIMBER); d.rectangle([114, 112, 119, 157], fill=TIMBER_LO)
    d.rectangle([11, 120, 29, 154], fill=STEEL_LO); d.line([(11, 120), (11, 154)], fill=STEEL_HI)   # meal tickets
    d.rectangle([13, 122, 27, 130], fill=WARM)
    for j, y in enumerate(range(133, 146, 4)):
        for i, x in enumerate(range(13, 27, 4)):
            d.rectangle([x, y, x + 2, y + 2], fill=(VERM, YEL, WHITE, LIME)[(i + j) % 4])
    d.rectangle([14, 148, 26, 151], fill=INK)
    doorway(d, 34, 116, 61, 157, VERM, VERM_DK, mark=YEL_HI)
    d.rectangle([66, 116, 117, 142], fill=TIMBER_DK)
    d.rectangle([67, 117, 116, 141], fill=rgb('3a2a2c'))
    d.rectangle([67, 117, 116, 121], fill=WARM)
    person(d, 80, 121, WHITE, cap=WHITE)
    d.rectangle([94, 124, 110, 135], fill=STEEL_LO); d.line([(94, 124), (110, 124)], fill=STEEL_HI)   # the stock pot
    d.rectangle([96, 122, 108, 123], fill=STEEL)
    d.rectangle([66, 136, 117, 141], fill=WOOD); d.line([(66, 136), (117, 136)], fill=rgb('d2a58c'))
    for x in (74, 88):                                                           # bowls on the pass
        d.rectangle([x - 5, 132, x + 5, 135], fill=WHITE); d.line([(x - 4, 135), (x + 4, 135)], fill=VERM)
        d.line([(x - 4, 131), (x + 4, 131)], fill=rgb('e0b060'))
    d.rectangle([66, 143, 117, 157], fill=TIMBER_LO)
    for x in range(70, 116, 6):
        d.line([(x, 144), (x, 157)], fill=TIMBER_DK)
    d.rectangle([4, 158, 123, 159], fill=STONE_LO)
    # ---- the tail, out through the roof at the west end ------------------------------
    burst(d, 20, 46, 16, 10, 8)
    for sx, sy, tx, ty in ((2, 38, 8, 30), (6, 54, 0, 50), (36, 52, 41, 57)):    # flying splinters
        d.line([(sx, sy), (tx, ty)], fill=VERM_LO, width=2); d.point((tx, ty), fill=YEL)
    tail = [(22, 49), (15, 36), (17, 23), (27, 13), (36, 5)]
    tube(d, [(x + 4, y + 1) for x, y in tail], 15, 3, P_GOLD)                    # the belly
    tube(d, tail, 18, 5, P_DRAG)
    scales(d, tail, 18, 5, P_DRAG)
    for (x, y), (dx, dy) in (((10, 41), (-7, -3)), ((9, 29), (-7, -4)), ((16, 17), (-6, -6))):   # fins down its back
        d.polygon([(x, y - 3), (x + dx, y + dy), (x + 1, y + 3)], fill=PINK); d.point((x + dx + 1, y + dy + 1), fill=PINK_HI)
    d.polygon([(35, 8), (30, 0), (36, 3), (41, 0), (39, 9)], fill=PINK)          # the tuft
    d.line([(35, 7), (32, 2)], fill=PINK_HI)
    # ---- a coil of its body, up through the roof and down again -----------------------
    burst(d, 47, 45, 11, 7, 7); burst(d, 71, 45, 11, 7, 7, turn=20)
    hump = [(47, 48), (48, 33), (59, 24), (70, 33), (71, 48)]
    tube(d, [(x, y + 4) for x, y in hump], 14, 14, P_GOLD)
    tube(d, hump, 17, 17, P_DRAG)
    scales(d, hump, 17, 17, P_DRAG)
    for x, y, dx, dy in ((45, 30, -4, -6), (59, 17, 0, -8), (73, 30, 4, -6)):
        d.polygon([(x - 3, y + 2), (x + dx, y + dy), (x + 3, y + 2)], fill=PINK); d.point((x + dx, y + dy + 2), fill=PINK_HI)
    # ---- the head and claws, out through the board ----------------------------------
    burst(d, 98, 66, 27, 19, 10, turn=3)
    for sx, sy, tx, ty in ((124, 88, 127, 94), (72, 86, 66, 92), (122, 48, 127, 42)):
        d.line([(sx, sy), (tx, ty)], fill=YEL_LO, width=2); d.point((tx, ty), fill=YEL_HI)
    neck = [(114, 50), (106, 56), (98, 60)]
    tube(d, neck, 24, 24, P_DRAG); scales(d, neck, 24, 24, P_DRAG)
    claw(d, (84, 74), (77, 86)); claw(d, (114, 76), (119, 88))
    dragon_head(im, d, 95, 62, 1.2)
    steam(im, 102, 120, 3); steam(im, 76, 128, 2, 1)
    outline(im)
    return im


def okonomiyaki_front():
    """Charred boards and copper: an okonomiyaki house under a giant pancake on
    an iron plate and two steel turners."""
    im, d = canvas(3, 4)                 # 96 x 128
    CHAR, CHAR_HI, CHAR_LO = rgb('3d3539'), rgb('554b50'), rgb('2a2429')
    COP, COP_HI, COP_LO, COP_DK = rgb('c0703c'), rgb('e8a060'), rgb('8f4e2c'), rgb('643624')
    GRN, GRN_LO = rgb('2f7a55'), rgb('1f5a40')
    d.rectangle([5, 44, 90, 125], fill=CHAR)
    for x in range(5, 90, 6):
        d.line([(x, 44), (x, 125)], fill=CHAR_LO); d.line([(x + 1, 44), (x + 1, 125)], fill=CHAR_HI)
    d.rectangle([86, 44, 90, 125], fill=CHAR_LO)
    bar(d, 3, 40, 92, 44, COP, COP_HI, COP_DK); d.line([(3, 40), (92, 40)], fill=COP_HI)
    for x in range(7, 90, 8):
        d.point((x, 42), fill=COP_DK)
    for x in (12, 13, 40, 70, 71, 84):
        d.point((x, 43), fill=TEAL_HI)                                            # verdigris
    # ---- the plate, the pancake, the two turners -----------------------------------
    for s in (0, 1):                                                              # turners, crossed behind the plate
        M = (lambda x: 95 - x) if s else (lambda x: x)                           # noqa: E731
        d.line([(M(9), 3), (M(20), 22)], fill=WOOD_LO, width=4)
        d.line([(M(8), 3), (M(19), 22)], fill=WOOD)
        blade_ = [(M(15), 18), (M(27), 12), (M(40), 30), (M(24), 38)]
        d.polygon(blade_, fill=STEEL)
        d.line([blade_[0], blade_[1]], fill=WHITE); d.line([blade_[2], blade_[3]], fill=STEEL_DK)
        d.line([(M(22), 20), (M(32), 32)], fill=STEEL_HI)
    ball(im, 48, 30, 42, 11, P_IRON)
    d.arc([8, 20, 88, 40], 0, 360, fill=rgb('23283a'))
    PAN = (rgb('f0c070'), rgb('d9973f'), rgb('a86a28'), rgb('7a4a1c'))
    ball(im, 48, 25, 29, 10, PAN)
    ball(im, 48, 23, 23, 7, (rgb('8a4a24'), rgb('6a3418'), rgb('522612'), rgb('40200f')))   # the sauce
    for k in range(-4, 5):                                                        # mayonnaise, in a lattice
        x = 48 + k * 5
        d.line([(x - 4, 28), (x + 4, 18)], fill=PAPER)
    for x, y in ((34, 22), (44, 19), (53, 26), (62, 22), (40, 26), (58, 19), (48, 23)):
        d.point((x, y), fill=LIME); d.point((x + 2, y + 1), fill=rgb('3f7f48'))
    for x, y in ((38, 20), (50, 20), (60, 25), (45, 27)):                         # bonito flakes
        d.line([(x, y), (x + 2, y - 1)], fill=PINK_HI)
    steam(im, 36, 12, 3); steam(im, 56, 10, 3, 2)
    # ---- the name, wooden menu plaques under it -------------------------------------
    d.rectangle([5, 48, 90, 66], fill=COP_DK); d.rectangle([6, 49, 89, 65], fill=GRN_LO)
    d.line([(6, 49), (89, 49)], fill=GRN)
    ctext(d, 'OKONOMI', 48, 51, PAPER, 2)
    for i, x in enumerate(range(9, 84, 11)):
        d.line([(x + 3, 68), (x + 3, 70)], fill=INK)
        d.rectangle([x, 70, x + 7, 84], fill=DOUGH if i != 3 else VERM); d.line([(x, 70), (x, 84)], fill=DOUGH_HI if i != 3 else VERM_HI)
        d.line([(x + 7, 70), (x + 7, 84)], fill=DOUGH_LO if i != 3 else VERM_DK)
        for y in (73, 76, 79):
            d.line([(x + 3, y), (x + 4, y + 1)], fill=INK if i != 3 else WHITE)
        d.point((x + 2, 82), fill=VERM if i != 3 else WHITE)
    for y in range(6):                                                            # a copper hood
        d.line([(3 - y // 2, 87 + y), (92 + y // 2, 87 + y)], fill=COP if y < 4 else COP_LO)
    d.line([(3, 87), (92, 87)], fill=COP_HI); d.line([(1, 93), (94, 93)], fill=COP_DK)
    for x in range(6, 92, 10):
        d.line([(x, 88), (x, 92)], fill=COP_LO)
    # ---- the front -----------------------------------------------------------------
    d.rectangle([8, 97, 30, 117], fill=CHAR_LO)                                   # the griddle window: a cook, two pancakes
    d.rectangle([9, 98, 29, 116], fill=WARM)
    person(d, 19, 99, WHITE, cap=GRN)
    d.rectangle([9, 111, 29, 116], fill=rgb('30323e')); d.line([(9, 111), (29, 111)], fill=STEEL_LO)
    for x in (11, 21):
        d.rectangle([x, 112, x + 6, 114], fill=PAN[1]); d.line([(x + 1, 112), (x + 5, 112)], fill=rgb('6a3418'))
    d.rectangle([8, 118, 30, 125], fill=CHAR_LO)
    doorway(d, 34, 96, 61, 125, GRN, GRN_LO, mark=PAPER, frame=CHAR_LO)
    d.rectangle([65, 97, 87, 117], fill=CHAR_LO)                                  # diners at the iron counter
    d.rectangle([66, 98, 86, 116], fill=WARM)
    person(d, 72, 101, INDIGO); person(d, 81, 102, VERM_LO, hair=TIMBER_LO)
    d.rectangle([66, 113, 86, 116], fill=rgb('30323e'))
    d.rectangle([65, 118, 87, 125], fill=CHAR_LO)
    d.rectangle([3, 126, 92, 127], fill=STONE_LO)
    outline(im)
    return im


def boat_pier():
    """The river cruise's booth on the quay: a wheelhouse of a hut with a yellow
    barrel roof, a porthole and a wave round its skirt, and the gate to the
    gangway under a line of pennants."""
    im, d = canvas(3, 3)                 # 96 x 96
    d.rectangle([5, 40, 61, 93], fill=TILE)
    d.line([(5, 40), (5, 93)], fill=WHITE); d.rectangle([57, 40, 61, 93], fill=TILE_LO)
    d.rectangle([5, 76, 61, 93], fill=INDIGO); d.rectangle([57, 76, 61, 93], fill=INDIGO_LO)
    for x in range(6, 61):
        y = 78 + round(1.6 * math.sin(x / 2.6))
        d.point((x, y), fill=WHITE); d.point((x, y + 6), fill=INDIGO_HI)
    for x in range(1, 66):                                        # the barrel roof
        t = ((x - 33) / 33.0) ** 2
        y0 = 25 + round(12 * t)
        d.line([(x, y0), (x, 38)], fill=YEL_HI if x < 14 else (YEL if x < 46 else YEL_LO))
        if x % 9 == 4:
            d.line([(x, y0 + 1), (x, 38)], fill=YEL_LO if x < 46 else YEL_DK)
        d.point((x, y0), fill=WHITE if x < 46 else YEL_HI)
    d.rectangle([1, 38, 65, 40], fill=INDIGO); d.line([(1, 38), (65, 38)], fill=INDIGO_HI)
    board(d, 9, 3, 59, 22, INDIGO, rim=INK, hi=INDIGO_HI)
    ctext(d, 'BOAT', 34, 6, WHITE, 2)
    d.line([(18, 23), (18, 27)], fill=STEEL_DK); d.line([(50, 23), (50, 27)], fill=STEEL_DK)
    d.rectangle([9, 45, 37, 67], fill=INDIGO_LO)                  # the ticket window
    d.rectangle([10, 46, 36, 66], fill=WARM); d.line([(10, 46), (36, 46)], fill=WHITE)
    person(d, 23, 51, INDIGO, cap=WHITE)
    d.rectangle([8, 68, 38, 70], fill=STEEL_HI); d.line([(8, 70), (38, 70)], fill=STEEL_LO)
    ball(im, 49, 55, 8, 8, (STEEL_HI, YEL, YEL_LO, YEL_DK))       # a brass porthole
    ball(im, 49, 55, 5, 5, (WHITE, rgb('9fd0f2'), rgb('6f9fd6'), rgb('4b6396')))
    d.ellipse([43, 77, 55, 89], fill=VERM); d.ellipse([46, 80, 52, 86], fill=INDIGO)       # a lifebuoy
    d.rectangle([48, 77, 50, 79], fill=WHITE); d.rectangle([48, 87, 50, 89], fill=WHITE)
    d.rectangle([43, 82, 45, 84], fill=WHITE); d.rectangle([53, 82, 55, 84], fill=WHITE)
    d.rectangle([3, 94, 63, 95], fill=STONE_LO)
    # the gate: striped posts, a way-down sign, pennants from the booth
    for x in (69, 92):
        d.rectangle([x - 1, 56, x + 1, 94], fill=YEL)
        for y in range(58, 94, 8):
            d.rectangle([x - 1, y, x + 1, y + 3], fill=INK)
        ball(im, x, 53, 3, 3, (WHITE, WARM, LIT, AMBER))
        d.rectangle([x - 3, 93, x + 3, 95], fill=STONE_DK)
    d.rectangle([73, 60, 88, 72], fill=TEAL_DK); d.rectangle([74, 61, 87, 71], fill=TEAL)
    d.line([(80, 63), (80, 69)], fill=WHITE); d.line([(81, 63), (81, 69)], fill=WHITE)
    d.line([(77, 66), (80, 69)], fill=WHITE); d.line([(84, 66), (81, 69)], fill=WHITE)
    d.line([(69, 60), (73, 62)], fill=STEEL_DK); d.line([(92, 60), (88, 62)], fill=STEEL_DK)
    for i, x in enumerate(range(61, 93, 6)):
        t = (x - 61) / 31.0
        y = round(12 + 38 * t - 8 * math.sin(math.pi * t))
        d.point((x, y), fill=INK); d.point((x + 3, y + 3), fill=INK)
        d.polygon([(x, y + 1), (x + 4, y + 3), (x + 2, y + 8)], fill=(VERM, YEL, TEAL, PINK, WHITE, VERM)[i])
    outline(im)
    return im


DEEP = rgb('2f4585')                     # the canal in shade
RIP = rgb('8fb0ee')                      # a ripple catching the light


def boat_landing():
    """What the pier's gate leads down to, flat on the water: the gangway
    crossing the quay wall and a floating landing stage."""
    im, d = canvas(3, 2)                 # 96 x 64
    # the gangway (column 2): bright at the quay, in the wall's shade lower down
    for y in range(0, 37):
        t = y / 36.0
        x0, x1 = 68 + round(2 * t), 91 - round(2 * t)
        c = (STEEL_HI, STEEL, STEEL_LO)[0 if y < 8 else (1 if y < 22 else 2)]
        d.line([(x0, y), (x1, y)], fill=c)
        if y % 4 == 3:
            d.line([(x0 + 2, y), (x1 - 2, y)], fill=STEEL_DK)      # cleats underfoot
        d.point((x0, y), fill=YEL); d.point((x1, y), fill=YEL_LO)
        d.point((x0 - 1, y), fill=STEEL_DK); d.point((x1 + 1, y), fill=STEEL_DK)
    for y in (2, 13, 24, 34):                                      # the handrail's posts, and its shadow on the water
        d.rectangle([66, y, 67, y + 2], fill=WHITE); d.rectangle([92, y, 93, y + 2], fill=STEEL_HI)
    d.polygon([(93, 20), (95, 22), (95, 36), (93, 36)], fill=DEEP)
    # the landing stage
    d.rectangle([2, 36, 93, 55], fill=rgb('9a8f84'))
    for x in range(2, 94, 7):
        d.line([(x, 37), (x, 55)], fill=rgb('7d7268'))
    d.line([(2, 36), (93, 36)], fill=rgb('c4b9ad'))
    for x in range(2, 94, 8):
        d.rectangle([x, 53, x + 3, 54], fill=YEL); d.rectangle([x + 4, 53, x + 7, 54], fill=INK)
    d.rectangle([2, 56, 93, 59], fill=rgb('4a4440')); d.line([(2, 56), (93, 56)], fill=rgb('6a625c'))
    for x in (12, 38, 64, 86):                                     # tyre fenders
        d.ellipse([x - 4, 54, x + 4, 62], fill=rgb('23262f')); d.ellipse([x - 1, 57, x + 1, 59], fill=rgb('4a4440'))
        d.point((x - 2, 55), fill=STEEL_LO)
    for x in (9, 55):                                              # bollards
        ball(im, x, 42, 4, 3, P_IRON); d.rectangle([x - 2, 43, x + 2, 47], fill=P_IRON[2])
        d.line([(x - 2, 43), (x - 2, 47)], fill=P_IRON[0])
    d.line([(9, 44), (20, 50), (55, 44)], fill=DOUGH_LO)           # a coil of line
    d.line([(0, 61), (95, 61)], fill=DEEP); d.line([(4, 62), (93, 62)], fill=DEEP)
    for x in (6, 24, 46, 72, 90):
        d.line([(x - 3, 63), (x + 3, 63)], fill=RIP)
    outline(im)
    return im


def river_boat():
    """The sightseeing boat, moored: a long low yellow hull, an open deck of
    benches under a flat canopy hung with lanterns, the wheel at the stern."""
    im, d = canvas(4, 2)                 # 128 x 64
    # hull: sheer line rising to the bow (east)
    for x in range(4, 125):
        t = (x - 4) / 120.0
        top = 40 - round(5 * t ** 3) + (2 if x < 8 else 0)
        bot = 56 - (round((x - 112) * 0.55) if x > 112 else 0) - (2 if x < 7 else 0)
        d.line([(x, top), (x, bot)], fill=YEL if x < 96 else YEL_LO)
        d.point((x, top), fill=WHITE); d.point((x, top + 1), fill=YEL_HI)
        d.line([(x, bot - 4), (x, bot)], fill=INDIGO); d.point((x, bot - 5), fill=WHITE)
        d.point((x, bot), fill=INDIGO_LO)
    text(d, 'NANIWA MARU', 26, 43, INDIGO, 1)
    for x in (12, 108):
        d.ellipse([x - 3, 44, x + 3, 50], fill=rgb('23262f')); d.point((x, 47), fill=STEEL_LO)
    # the deck: benches and passengers, the wheelhouse at the stern
    d.rectangle([8, 22, 26, 39], fill=TILE); d.line([(8, 22), (8, 39)], fill=WHITE); d.rectangle([23, 22, 26, 39], fill=TILE_LO)
    d.rectangle([11, 25, 22, 32], fill=rgb('9fd0f2')); d.line([(11, 25), (22, 25)], fill=WHITE)
    d.rectangle([14, 28, 18, 32], fill=INDIGO); d.rectangle([15, 26, 17, 28], fill=SKIN)
    d.rectangle([14, 25, 18, 26], fill=WHITE)
    for i, x in enumerate(range(34, 104, 10)):
        d.rectangle([x, 33, x + 6, 39], fill=VERM); d.line([(x, 33), (x + 6, 33)], fill=VERM_HI)
        if i % 3 != 2:
            c = (INDIGO_HI, TEAL, PINK, TILE, YEL_LO)[i % 5]
            d.rectangle([x + 1, 30, x + 5, 35], fill=c)
            d.rectangle([x + 1, 25, x + 5, 29], fill=SKIN); d.rectangle([x + 1, 24, x + 5, 26], fill=(INK, TIMBER_LO)[i % 2])
    for x in (30, 66, 104):
        d.line([(x, 20), (x, 39)], fill=STEEL); d.line([(x + 1, 20), (x + 1, 39)], fill=STEEL_DK)
    d.rectangle([4, 14, 110, 19], fill=TILE); d.line([(4, 14), (110, 14)], fill=WHITE)
    d.line([(4, 19), (110, 19)], fill=TILE_DK); d.rectangle([4, 17, 110, 18], fill=VERM)
    for i, x in enumerate(range(34, 104, 8)):
        d.rectangle([x, 20, x + 2, 23], fill=(VERM_HI, WARM)[i % 2])
    d.line([(118, 34), (118, 22)], fill=STEEL_DK)                  # a jackstaff and its flag
    d.polygon([(118, 22), (126, 25), (118, 28)], fill=VERM)
    # water: its shadow, ripples at the waterline
    d.line([(6, 57), (122, 57)], fill=DEEP); d.line([(10, 58), (116, 58)], fill=DEEP)
    for x in (10, 30, 52, 76, 98, 118):
        d.line([(x - 4, 59), (x + 2, 59)], fill=RIP)
    outline(im)
    return im


def canal_rail(post=False):
    """The canal's railing, low and open so the water shows: two rails and a
    wire, with (post=True) a lamp standard that the string of bulbs rises to."""
    im, d = canvas(1, 1)
    d.line([(0, 19), (31, 19)], fill=STEEL_HI); d.line([(0, 20), (31, 20)], fill=STEEL_LO)
    d.line([(0, 28), (31, 28)], fill=STEEL); d.line([(0, 29), (31, 29)], fill=STEEL_DK)
    if post:
        bar(d, 14, 9, 17, 29, STEEL, STEEL_HI, STEEL_DK)
        d.rectangle([12, 28, 19, 30], fill=STEEL_LO); d.line([(12, 28), (19, 28)], fill=STEEL_HI)
        ball(im, 15.5, 6, 3.5, 3.5, (WHITE, WARM, LIT, AMBER))
    else:
        d.line([(15, 21), (15, 27)], fill=STEEL_LO)
    outline(im)
    d = ImageDraw.Draw(im)
    d.line([(0, 24), (13 if post else 31, 24)], fill=STEEL_LO)     # the wire: not inked, to stay light
    if post:
        d.line([(18, 24), (31, 24)], fill=STEEL_LO)
    for x in range(32):                                            # the string of bulbs
        if post:
            if 12 <= x <= 19:
                continue
            y = 14 - round(4 * (1 - abs(x - 15.5) / 15.5))
        else:
            y = 14 + round(2 * math.sin(math.pi * x / 31.0))
        d.point((x, y), fill=STEEL_DK)
        if x % 6 == 2:
            c = (WARM, PINK_HI, CYAN, YEL_HI, LIME)[(x // 6 + (2 if post else 0)) % 5]
            d.rectangle([x, y + 1, x + 1, y + 2], fill=c); d.point((x, y + 1), fill=WHITE)
    return im


def quay_wall(drain=False):
    """The canal's embankment, for the water row under a boardwalk's south edge:
    a stone coping, coursed blocks going green toward the waterline, the wall's
    shade and a few ripples on the water (the rest of the cell is clear, so the
    water tile under it shows)."""
    im = Image.new('RGBA', (32, 32), CLEAR)
    d = ImageDraw.Draw(im)
    Q, Q_HI, Q_LO, Q_DK = rgb('9aa0ad'), rgb('c3cad2'), rgb('747a8c'), rgb('545a6e')
    d.rectangle([0, 0, 31, 3], fill=STONE)
    d.line([(0, 0), (31, 0)], fill=WHITE); d.line([(0, 3), (31, 3)], fill=STONE_LO)
    d.line([(0, 4), (31, 4)], fill=Q_DK)
    for x in (15, 31):
        d.line([(x, 1), (x, 3)], fill=STONE_LO)
    for j, y in enumerate(range(5, 23, 6)):
        d.rectangle([0, y, 31, y + 5], fill=(Q, Q, Q_LO)[j])
        d.line([(0, y), (31, y)], fill=(Q_HI, Q_HI, Q)[j]); d.line([(0, y + 5), (31, y + 5)], fill=Q_DK)
        for x in range((j % 2) * 8 + 7, 32, 16):
            d.line([(x, y), (x, y + 5)], fill=Q_DK); d.point((x + 1, y), fill=(Q_HI, Q_HI, Q)[j])
    for x in range(32):                                            # weed and damp above the waterline
        hgt = 1 + (h3(x, 3, 11) % 3)
        d.line([(x, 22 - hgt), (x, 22)], fill=rgb('4f6a5a') if h3(x, 1, 4) % 3 else rgb('3d5248'))
    if drain:
        d.ellipse([11, 8, 20, 17], fill=Q_DK); d.ellipse([12, 9, 19, 16], fill=rgb('1b2040'))
        d.arc([11, 8, 20, 17], 180, 300, fill=Q_HI)
        d.line([(15, 16), (15, 23)], fill=RIP); d.line([(16, 17), (16, 24)], fill=rgb('5f86d6'))
        d.line([(13, 17), (13, 21)], fill=rgb('3d5248')); d.line([(18, 17), (18, 20)], fill=rgb('3d5248'))
        d.rectangle([25, 9, 28, 10], fill=P_IRON[1]); d.arc([24, 10, 29, 16], 0, 180, fill=P_IRON[2])   # a mooring ring
    d.rectangle([0, 23, 31, 26], fill=DEEP)
    for x in range(32):
        if h3(x // 3, 7, 5) % 3 == 0:
            d.point((x, 23), fill=RIP)
        if h3(x // 4, 2, 8) % 4 != 0:
            d.point((x, 27), fill=DEEP)
        if h3(x // 5, 5, 2) % 4 == 0:
            d.point((x, 29), fill=RIP)
    return im


TOWERS = (
    dict(size=(3, 7), fh=23, wall=(rgb('8a7e78'), rgb('a59a92'), rgb('6e645f'), rgb('4f4744')),
         roof=('MINAMI', NIGHT, PINK_HI),
         floors=(('IZAKAYA', VERM, VERM_DK, WHITE, WARM), ('DARTS', DARK, INK, LIME, rgb('c8f0a0')),
                 ('CURRY', YEL, YEL_LO, INK, WARM), ('SAUNA', TEAL_DK, INK, CYAN, rgb('bfeff5')),
                 ('MAHJONG', rgb('2f7a55'), rgb('1f5a40'), WHITE, WARM),
                 ('BILLIARDS', VIOLET, VIOLET_DK, PINK_HI, rgb('fbc5d8')), ('YAKINIKU', VERM_DK, INK, YEL_HI, LIT)),
         left=((['ra', 'bar', 'me', 'n'], VERM_DK, YEL_HI), ('CAFE', NIGHT, CYAN),
               (['ta', 'ko', 'ya', 'ki'], PINK_DK, WHITE), ('GYOZA', DARK, YEL_HI)),
         right=(('SAKE', INDIGO, WARM), (['ka', 'ni'], VERM, WHITE), ('UDON', YEL, INK), ('KUSHI', VERM_DK, WHITE))),
    dict(size=(4, 6), fh=26, wall=(TEAL_DK, TEAL_LO, rgb('123f3f'), rgb('0d2c2e')),
         roof=('NAMBA', VERM, YEL_HI),
         floors=(('MANZAI HALL', VERM, VERM_DK, YEL_HI, WARM), ('JAZZ KISSA', INDIGO, INDIGO_LO, WARM, rgb('ffd9a0')),
                 ('UDON', TILE, TILE_LO, INDIGO, WARM), ('RECORDS', DARK, INK, PINK_HI, rgb('fbc5d8')),
                 ('BAR TAKO', VIOLET, VIOLET_DK, CYAN, rgb('bfeff5'))),
         left=((['ya', 'ki', 'to', 'ri'], VERM_DK, WARM), ('BAR', NIGHT, PINK_HI), (['ra', 'bar', 'me', 'n'], YEL, VERM_DK)),
         right=(('SAKE', DARK, LIME), ('JAZZ', INDIGO_LO, YEL_HI), (['ta', 'ko'], PINK_DK, WHITE))),
)


def blade(d, x, y, word, bg, fg):
    """One projecting vertical sign; returns the y the next one starts at."""
    h = len(word) * 8 + 3
    d.rectangle([x, y, x + 10, y + h], fill=fg)
    d.rectangle([x + 1, y + 1, x + 9, y + h - 1], fill=bg)
    if isinstance(word, str):
        text(d, word, x + 3, y + 3, fg, 1, vertical=True)
    else:
        kana(d, word, x + 2, y + 3, fg, 1, vertical=True)
    return y + h + 4


def sign_tower(v):
    """A narrow tenant building, a different bar or parlour on every floor: a
    lettered fascia and a band of coloured light per storey, blade signs stacked
    down both edges, a bulb sign on the roof. The street's backdrop."""
    T = TOWERS[v]
    cw, ch = T['size']
    W, H = cw * 32, ch * 32
    im, d = canvas(cw, ch)
    x0, x1, fh = 13, W - 14, T['fh']
    wall = T['wall']
    facade_tile(d, x0, 24, x1, H - 3, pal=wall, tw=8, th=4)
    d.rectangle([x0 - 1, 22, x1 + 1, 25], fill=wall[1]); d.line([(x0 - 1, 25), (x1 + 1, 25)], fill=wall[3])
    for i, (word, bg, lo, fg, light) in enumerate(T['floors']):
        y = 27 + i * fh
        d.rectangle([x0 + 2, y, x1 - 2, y + 9], fill=bg)
        d.line([(x0 + 2, y + 9), (x1 - 2, y + 9)], fill=lo)
        ctext(d, word, W // 2, y + 1, fg, 1)
        a, b = y + 11, y + fh - 3
        d.rectangle([x0 + 2, a, x1 - 2, b], fill=wall[3])
        d.rectangle([x0 + 3, a + 1, x1 - 3, b], fill=light)
        d.line([(x0 + 3, a + 1), (x1 - 3, a + 1)], fill=WHITE)
        if i % 3 == 1:                                             # blinds half down
            for yy in range(a + 2, a + 6, 2):
                d.line([(x0 + 3, yy), (x1 - 3, yy)], fill=lo)
        for k, x in enumerate(range(x0 + 6, x1 - 8, 7)):
            if h3(x, i, 5 + v) % 3 == 0:                           # somebody at the window
                d.rectangle([x, b - 4, x + 4, b], fill=(DARK, INDIGO_LO, TIMBER_DK)[k % 3])
                d.rectangle([x + 1, b - 7, x + 3, b - 5], fill=(DARK, INDIGO_LO, TIMBER_DK)[k % 3])
        for x in range(x0 + 14, x1 - 3, 12):
            d.line([(x, a + 1), (x, b)], fill=wall[3])
    # blade signs down both edges
    y = 30
    for word, bg, fg in T['left']:
        d.line([(11, y + 3), (x0, y + 3)], fill=STEEL_DK)
        y = blade(d, 1, y, word, bg, fg)
    y = 34
    for word, bg, fg in T['right']:
        d.line([(x1, y + 3), (W - 12, y + 3)], fill=STEEL_DK)
        y = blade(d, W - 12, y, word, bg, fg)
    # the roof sign on its frame
    word, bg, fg = T['roof']
    tw_ = text_w(word, 2)
    bx0, bx1 = W // 2 - tw_ // 2 - 4, W // 2 + tw_ // 2 + 4
    for x in (bx0 + 6, W // 2, bx1 - 6):
        d.line([(x, 19), (x, 22)], fill=STEEL_DK); d.line([(x - 3, 22), (x + 3, 19)], fill=STEEL_LO)
    board(d, bx0, 1, bx1, 19, bg, rim=INK)
    ctext(d, word, W // 2, 3, fg, 2)
    if v == 1:
        star(d, bx0 - 9, 10, 6, YEL_HI, edge=YEL_LO); star(d, bx1 + 9, 10, 6, YEL_HI, edge=YEL_LO)
    # the ground floor: a tenants' board, the door, a lit shop
    g0 = 27 + len(T['floors']) * fh
    d.rectangle([x0 - 2, g0 - 1, x1 + 2, g0 + 3], fill=STEEL_HI); d.line([(x0 - 2, g0 + 3), (x1 + 2, g0 + 3)], fill=STEEL_DK)
    d.rectangle([x0 + 1, g0 + 4, x1 - 1, H - 3], fill=wall[2])
    d.rectangle([x0 + 3, g0 + 7, 30, H - 8], fill=INK)
    for j, yy in enumerate(range(g0 + 9, H - 10, 3)):
        d.line([(x0 + 5, yy), (28 - (j % 3) * 2, yy)], fill=(WARM, CYAN, PINK_HI, LIME, YEL_HI)[j % 5])
    glass_door(d, 34, g0 + 6, 61, H - 3, frame=wall[3])
    lit_window(d, 66, g0 + 7, x1 - 3, H - 9, frame=wall[3], goods=(VERM, YEL, TEAL, PINK, CREAM_DK))
    d.rectangle([x0 - 2, H - 2, x1 + 2, H - 1], fill=STONE_LO)
    outline(im)
    return im


# ==============================================================================
# Shinsekai, redrawn
# ==============================================================================
def lattice(im, pts, rows, cols, chord=3):
    """An OPEN steel lattice panel, TL TR BR BL. Nothing is drawn behind the
    members: the ground and whatever stands beyond show through. The far face
    is a darker lattice half a bay out of step; every near member has its own
    shaded edge."""
    (x0, y0), (x1, _), (x2, y2), (x3, _) = pts
    lay = Image.new('RGBA', im.size, CLEAR)
    pd = ImageDraw.Draw(lay)
    edge = lambda t: (x0 + (x3 - x0) * t, x1 + (x2 - x1) * t, y0 + (y2 - y0) * t)      # noqa: E731
    for r in range(rows):                                          # the far face
        la, ra, ya = edge(r / rows)
        lb, rb, yb = edge((r + 1) / rows)
        for c in range(cols):
            am = la + (ra - la) * (c + 0.5) / cols
            bm = lb + (rb - lb) * (c + 0.5) / cols
            pd.line([(am, ya), (bm, yb)], fill=BACK)
        pd.line([((la + lb) / 2, (ya + yb) / 2), ((ra + rb) / 2, (ya + yb) / 2)], fill=BACK)
    for r in range(rows):                                          # the near face: crossed braces
        la, ra, ya = edge(r / rows)
        lb, rb, yb = edge((r + 1) / rows)
        for c in range(cols):
            a0, a1 = la + (ra - la) * c / cols, la + (ra - la) * (c + 1) / cols
            b0, b1 = lb + (rb - lb) * c / cols, lb + (rb - lb) * (c + 1) / cols
            east = c >= cols * 0.6
            pd.line([(a0 + 1, ya), (b1 + 1, yb)], fill=STEEL_DK); pd.line([(a0, ya), (b1, yb)], fill=STEEL_LO if east else STEEL)
            pd.line([(a1 + 1, ya), (b0 + 1, yb)], fill=STEEL_DK); pd.line([(a1, ya), (b0, yb)], fill=STEEL if east else STEEL_HI)
    for r in range(rows + 1):
        la, ra, ya = edge(r / rows)
        pd.line([(la, ya), (ra, ya)], fill=STEEL_HI)
        pd.line([(la, ya + 1), (ra, ya + 1)], fill=STEEL_LO)
        pd.line([(la, ya + 2), (ra, ya + 2)], fill=STEEL_DK)
    for c in range(cols + 1):
        t = c / cols
        tp, bt = (x0 + (x1 - x0) * t, y0), (x3 + (x2 - x3) * t, y2)
        col = STEEL_HI if t < 0.3 else (STEEL if t < 0.6 else STEEL_LO)
        w = chord if c in (0, cols) else 2
        pd.line([(tp[0] + 1, tp[1]), (bt[0] + 1, bt[1])], fill=STEEL_DK, width=w)
        pd.line([tp, bt], fill=col, width=w)
        if c == 0:
            pd.line([(tp[0] - 1, tp[1]), (bt[0] - 1, bt[1])], fill=WHITE)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    keep = ImageChops.multiply(mask, lay.getchannel('A'))
    im.paste(lay, (0, 0), keep)
    return mask


def tsutenkaku():
    """Tsutenkaku on the silhouette of the old line-art placeholder: the same
    8x13 cells, legs, archway, deck, shaft and head at the same pixels. The
    steelwork is open: legs and shaft are see-through lattice."""
    W, H = 256, 416
    im, d = canvas(8, 13)
    CX = W // 2
    LEGS = [(66, 282), (190, 282), (232, 414), (24, 414)]
    SHAFT = [(98, 112), (158, 112), (176, 240), (80, 240)]
    # ---- legs + archway -----------------------------------------------------------
    hull = lattice(im, LEGS, rows=8, cols=6, chord=5)
    arch = Image.new('L', (W, H), 0)
    ad = ImageDraw.Draw(arch)
    ad.ellipse([86, 316, 170, 400], fill=255)
    ad.rectangle([86, 358, 170, H], fill=255)
    im.paste(CLEAR, (0, 0), arch)
    hull = ImageChops.subtract(hull, arch)
    d = ImageDraw.Draw(im)
    for k, c in enumerate((STEEL_DK, STEEL_LO, STEEL, STEEL_HI)):                 # the arch's steel rim
        d.arc([86 - 4 + k, 316 - 4 + k, 170 + 4 - k, 400 + 4 - k], 180, 360, fill=c)
        d.line([(86 - 4 + k, 358), (86 - 4 + k, 404)], fill=c)
        d.line([(170 + 4 - k, 358), (170 + 4 - k, 404)], fill=(STEEL_DK, STEEL_DK, STEEL_LO, STEEL)[k])
    d.arc([86, 316, 170, 400], 180, 360, fill=INK)
    d.line([(86, 358), (86, 404)], fill=INK); d.line([(170, 358), (170, 404)], fill=INK)
    for x in range(92, 166, 6):                                                   # bulbs round the arch
        y = 358 - math.sqrt(max(0, 42 ** 2 - (x - 128) ** 2)) - 2
        d.point((x, round(y)), fill=WARM)
    for x0, x1 in ((22, 84), (172, 234)):                                         # concrete footings
        d.rectangle([x0, 402, x1, 414], fill=STONE)
        d.line([(x0, 402), (x1, 402)], fill=WHITE); d.rectangle([x0, 410, x1, 414], fill=STONE_LO)
        d.rectangle([x1 - 5, 403, x1, 414], fill=STONE_LO)
        for x in range(x0 + 8, x1 - 4, 12):
            d.rectangle([x, 405, x + 1, 407], fill=STONE_DK)
    # ---- lower deck -----------------------------------------------------------------
    d.polygon([(58, 270), (198, 270), (190, 282), (66, 282)], fill=STEEL_DK)      # its underside
    for x in range(64, 196, 8):
        d.line([(x, 271), (x + (2 if x < 128 else -2), 281)], fill=STEEL_LO)
    d.rectangle([52, 248, 204, 270], fill=GLASS_DK)                               # the glazed band
    for i, x in enumerate(range(54, 202, 8)):
        lit = i % 5 in (1, 3)
        d.rectangle([x, 250, x + 5, 262], fill=WARM if lit else GLASS)
        d.line([(x, 250), (x + 5, 250)], fill=WHITE if lit else GLASS_HI)
    d.rectangle([52, 264, 204, 270], fill=VERM)                                   # a red fascia with bulbs
    d.line([(52, 264), (204, 264)], fill=VERM_HI); d.line([(52, 270), (204, 270)], fill=VERM_DK)
    for x in range(56, 202, 6):
        d.point((x, 267), fill=WARM)
    d.rectangle([196, 248, 204, 270], fill=GLASS_DK)
    d.polygon([(60, 240), (196, 240), (204, 248), (52, 248)], fill=TEAL_LO)       # its roof
    d.line([(60, 240), (196, 240)], fill=TEAL_HI)
    d.polygon([(60, 241), (128, 241), (128, 247), (53, 247)], fill=TEAL)
    for x in range(64, 196, 10):
        d.line([(x, 241), (x - (3 if x < 128 else -3), 247)], fill=TEAL_DK)
    # ---- shaft ----------------------------------------------------------------------
    hull = ImageChops.lighter(hull, lattice(im, SHAFT, rows=9, cols=4, chord=4))
    d = ImageDraw.Draw(im)
    # neon tubes down every outer edge: the tower's lit outline
    for (ax, ay), (bx, by), s in ((LEGS[0], LEGS[3], 1), (LEGS[1], LEGS[2], -1), (SHAFT[0], SHAFT[3], 1), (SHAFT[1], SHAFT[2], -1)):
        n = int((by - ay) // 6)
        for k in range(1, n):
            x, y = ax + (bx - ax) * k / n + s * 2, ay + (by - ay) * k / n
            if y < 400:
                d.point((round(x), round(y)), fill=WARM if k % 2 else WHITE)
    d.rectangle([CX - 12, 116, CX + 12, 236], fill=INK)                           # the neon sign band
    d.rectangle([CX - 10, 118, CX + 10, 234], fill=NIGHT)
    d.rectangle([CX - 10, 118, CX + 10, 234], outline=PINK)
    d.rectangle([CX - 8, 120, CX + 8, 232], outline=CYAN)
    star(d, CX, 128, 4, YEL_HI); star(d, CX, 224, 4, YEL_HI)
    text(d, 'OSAKA', CX - 5, 138, WHITE, 2, vertical=True)
    # ---- observation head -------------------------------------------------------------
    d.polygon([(84, 96), (172, 96), (158, 112), (98, 112)], fill=STEEL_DK)        # corbelled underside
    for x in range(90, 170, 8):
        d.line([(x, 97), (x + (4 if x < 128 else -4), 111)], fill=STEEL_LO)
    d.line([(84, 96), (172, 96)], fill=STEEL_LO)
    for (x0, x1, y0, y1) in ((84, 172, 76, 96), (92, 164, 56, 76)):
        d.rectangle([x0, y0, x1, y1], fill=STEEL)
        d.line([(x0, y0), (x1, y0)], fill=WHITE)
        d.rectangle([x0, y1 - 3, x1, y1], fill=STEEL_LO)
        d.rectangle([x1 - 8, y0, x1, y1], fill=STEEL_LO)
        for i, x in enumerate(range(x0 + 3, x1 - 6, 8)):
            lit = (i + y0 // 20) % 3 == 0
            d.rectangle([x, y0 + 4, x + 5, y1 - 6], fill=WARM if lit else GLASS)
            d.line([(x, y0 + 4), (x + 5, y0 + 4)], fill=WHITE if lit else GLASS_HI)
    d.line([(84, 76), (91, 76)], fill=WHITE); d.line([(165, 76), (172, 76)], fill=STEEL_HI)
    d.polygon([(104, 44), (152, 44), (164, 56), (92, 56)], fill=TEAL_LO)          # the roof: copper, a ring of neon
    d.polygon([(104, 45), (128, 45), (128, 55), (94, 55)], fill=TEAL)
    d.line([(104, 44), (152, 44)], fill=TEAL_HI)
    for x in range(98, 162, 8):
        d.line([(x + (3 if x < 128 else -3), 45), (x, 55)], fill=TEAL_DK)
    d.line([(93, 55), (163, 55)], fill=YEL_HI)
    d.rectangle([116, 34, 140, 44], fill=STEEL_DK)                                # the lantern room, lit
    d.rectangle([118, 36, 138, 43], fill=WARM); d.line([(118, 36), (138, 36)], fill=WHITE)
    for x in range(122, 138, 5):
        d.line([(x, 36), (x, 43)], fill=STEEL_DK)
    d.rectangle([114, 32, 142, 34], fill=STEEL); d.line([(114, 32), (142, 32)], fill=STEEL_HI)
    d.rectangle([124, 16, 132, 32], fill=STEEL)                                   # mast base
    d.line([(124, 16), (124, 32)], fill=STEEL_HI); d.rectangle([130, 16, 132, 32], fill=STEEL_LO)
    for y in range(20, 32, 4):
        d.line([(124, y), (132, y)], fill=STEEL_DK)
    d.rectangle([CX - 1, 10, CX, 16], fill=STEEL_LO)                              # the mast, a red lamp on it
    d.rectangle([CX - 2, 8, CX + 1, 10], fill=VERM); d.point((CX - 2, 8), fill=VERM_HI)
    outline_hull(im, hull)
    return im


# ---- the house look (#427): Shinsekai's fronts and street pieces in the sheets' colours, rectangles and pixels only ----
SK_RED_HI, SK_RED, SK_RED_LO, SK_RED_DK = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
SK_GOLD_HI, SK_LAMP, SK_GOLD_LO, SK_GOLD_DK = rgb('f3d890'), rgb('c6a663'), rgb('a7843b'), rgb('86624f')
SK_OCHRE, SK_OCHRE_LO = rgb('e3c587'), rgb('c6aa71')
SK_WHITE, SK_CREAM, SK_CREAM_MID, SK_CREAM_LO, SK_CREAM_DK = (rgb(c) for c in 'fafcfd e4cecc d7b6ab be9e8c 8e7366'.split())
SK_STEEL_TOP, SK_STEEL_HI, SK_STEEL, SK_STEEL_LO, SK_STEEL_DK = (rgb(c) for c in 'dae2e4 a4b0b5 848295 575f79 47485d'.split())
SK_CHAR, SK_CHAR_LO = rgb('2a2636'), rgb('191c2a')
SK_WOOD_HI, SK_WOOD, SK_WOOD_MID, SK_WOOD_LO = rgb('bb8971'), rgb('aa775f'), rgb('7f513b'), rgb('5a3827')
SK_MINT_HI, SK_MINT, SK_MINT_MID, SK_MINT_LO, SK_MINT_DK = (rgb(c) for c in 'b1dfdc 93c297 6c8e7f 508582 395050'.split())
SK_VIOLET_HI, SK_VIOLET, SK_VIOLET_LO, SK_VIOLET_DK = (rgb(c) for c in '8f72b6 5c527d 444679 3c396d'.split())
SK_PINK, SK_PINK_MID, SK_PINK_DK = rgb('ff9b92'), rgb('bb6479'), rgb('83374f')
SK_BLUE_HI, SK_BLUE, SK_BLUE_MID, SK_BLUE_DK = (rgb(c) for c in 'bbe9ff 7db9fa 425faa 314b8e'.split())
SK_RUST, SK_RUST_DK = rgb('ce6a42'), rgb('904a37')
SK_GLASS, SK_GLARE = rgb('2c2d51'), rgb('4b6396')                       # pane()'s glass and its glare
SK_FUGU = (rgb('be9e8c'), rgb('a68777'), rgb('8e7366'), rgb('7c5d56'))   # the fish's spotted back, lit to dark

# (hi, base, lo, dk) ramps for sk_ball, a capsule machine's body, a crate
SK_P_RED = (SK_RED_HI, SK_RED, SK_RED_LO, SK_RED_DK)
SK_P_GOLD = (SK_GOLD_HI, SK_LAMP, SK_GOLD_LO, SK_GOLD_DK)
SK_P_OCHRE = (SK_OCHRE, SK_OCHRE_LO, SK_GOLD_LO, SK_GOLD_DK)
SK_P_MINT = (SK_MINT_HI, SK_MINT, SK_MINT_MID, SK_MINT_LO)
SK_P_BLUE = (SK_BLUE_HI, SK_BLUE, SK_BLUE_MID, SK_BLUE_DK)
SK_P_PINK = (SK_PINK, SK_PINK_MID, SK_PINK_DK, rgb('5b283b'))
SK_P_VIOLET = (SK_VIOLET_HI, SK_VIOLET, SK_VIOLET_LO, SK_VIOLET_DK)
SK_P_CREAM = (SK_WHITE, SK_CREAM, SK_CREAM_MID, SK_CREAM_LO)
SK_P_CHAR = (SK_STEEL_LO, SK_CHAR, SK_CHAR_LO, SK_CHAR_LO)

SK_STAR = hl.pixmap(['...#...', '...#...', '#######', '.#####.', '..###..', '.##.##.', '.#...#.'], {'#': SK_WHITE})
SK_HEART = hl.pixmap(['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'], {'#': SK_WHITE})
SK_EYE = hl.pixmap(['.www.', 'wwwww', 'wwkkw', 'wwkkw', '.www.'], {'w': SK_WHITE, 'k': SK_CHAR})
# 16 directions round a circle, a thousandth of the radius: spikes, rays
SK_COS = (981, 831, 556, 195, -195, -556, -831, -981, -981, -831, -556, -195, 195, 556, 831, 981)
SK_SIN = (195, 556, 831, 981, 981, 831, 556, 195, -195, -556, -831, -981, -981, -831, -556, -195)


def sk_tiles(d, x0, y0, x1, y1, base, hi, joint, w=8, h=4):
    """Glazed wall tile in courses: a lit top row to each, a joint under it, every other course shifted."""
    for y in range(y0, y1 + 1):
        r = (y - y0) % h
        for x in range(x0, x1 + 1):
            c = joint if r == h - 1 or (x - x0 + (w // 2 if (y - y0) // h % 2 else 0)) % w == w - 1 else (
                hi if r == 0 else base)
            d.point((x, y), fill=c)


def sk_boards(d, x0, y0, x1, y1, tones, w=6):
    """Upright boards: a lit edge and a dark joint to each, the grain a few darker pixels. tones = (hi, base, lo)."""
    hi, base, lo = tones
    for x in range(x0, x1 + 1):
        k = (x - x0) % w
        for y in range(y0, y1 + 1):
            c = lo if k == w - 1 else (hi if k == 0 else base)
            if k not in (0, w - 1) and h3(x // w, y // 3, 6) % 9 == 0:
                c = lo
            d.point((x, y), fill=c)


def sk_courses(d, x0, y0, x1, y1, tones, h=5):
    """Boards laid flat in courses: each lit along its top row, a joint under it. tones = (hi, base, joint)."""
    hi, base, joint = tones
    for y in range(y0, y1 + 1):
        r = (y - y0) % h
        d.rectangle([x0, y, x1, y], fill=joint if r == h - 1 else (hi if r == 0 else base))


def sk_tin(d, x0, y0, x1, y1, base, hi, lo, dk, ridge=None):
    """A ribbed tin roof seen from above: a ridge cap, a rib every 6, two dark rows at the eave."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    for x in range(x0, x1 + 1, 6):
        d.rectangle([x, y0 + 3, x, y1], fill=lo)
        d.rectangle([x + 1, y0 + 3, min(x + 1, x1), y1 - 3], fill=hi)
    top, mid, low = ridge or (SK_STEEL_TOP, SK_STEEL_HI, SK_STEEL_LO)
    d.rectangle([x0, y0, x1, y0 + 2], fill=mid); d.rectangle([x0, y0, x1, y0], fill=top)
    d.rectangle([x0, y0 + 2, x1, y0 + 2], fill=low)
    d.rectangle([x0, y1 - 2, x1, y1 - 1], fill=lo); d.rectangle([x0, y1, x1, y1], fill=dk)


def sk_deck(d, x0, y0, x1, y1, top=SK_STEEL_HI):
    """A flat roof seen from above: a steel coping lit at the top and left, a grey deck in panels."""
    d.rectangle([x0, y0, x1, y1], fill=SK_STEEL)
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if (x - x0) % 12 == 7 or (y - y0 + (x - x0) // 12 * 4) % 9 == 5:
                d.point((x, y), fill=SK_STEEL_LO)
    d.rectangle([x0, y0, x1, y0], fill=top); d.rectangle([x0, y0 + 1, x1, y0 + 1], fill=SK_STEEL_HI)
    d.rectangle([x0, y0, x0, y1], fill=top); d.rectangle([x0 + 1, y0 + 1, x0 + 1, y1], fill=SK_STEEL_HI)
    d.rectangle([x1 - 1, y0 + 1, x1, y1], fill=SK_STEEL_LO)
    d.rectangle([x0, y1 - 1, x1, y1 - 1], fill=SK_STEEL_HI); d.rectangle([x0, y1, x1, y1], fill=SK_STEEL_LO)


def sk_housing(d, x0, y0, x1, y1, shadow, top=SK_STEEL_HI):
    """A sign board's steel housing: the lip lightest, the bottom and right darkest, and the lip's one
    row of shadow on the face."""
    d.rectangle([x0, y0, x1, y1], fill=SK_STEEL)
    d.rectangle([x0, y0, x1, y0], fill=top); d.rectangle([x0, y0, x0, y1], fill=SK_STEEL_HI)
    d.rectangle([x1, y0, x1, y1], fill=SK_STEEL_LO); d.rectangle([x0, y1, x1, y1], fill=SK_STEEL_LO)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=shadow)


def sk_noren(d, x0, y0, x1, y1, cloth, hi, lo, n=3, rod=None):
    """A split curtain on a rod: n panels, each lit down its left edge and dark down its right, the
    hems a pixel uneven."""
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y0 - 1], fill=rod or SK_WOOD_LO)
    w = (x1 - x0 + 1) // n
    for k in range(n):
        a = x0 + k * w
        b = x1 if k == n - 1 else a + w - 2
        y = y1 - (k % 2)
        d.rectangle([a, y0, b, y], fill=cloth)
        d.rectangle([a, y0, a, y], fill=hi); d.rectangle([b, y0, b, y], fill=lo)


def sk_lantern(d, x, y, w, h, body, hi, lo, mark=None, cap=SK_CHAR):
    """A paper lantern, unlit: a ribbed drum between two dark caps, a mark on its face."""
    d.rectangle([x + 1, y, x + w - 2, y], fill=cap); d.rectangle([x + 1, y + h - 1, x + w - 2, y + h - 1], fill=cap)
    d.rectangle([x, y + 1, x + w - 1, y + h - 2], fill=body)
    d.rectangle([x, y + 1, x, y + h - 2], fill=hi); d.rectangle([x + w - 1, y + 1, x + w - 1, y + h - 2], fill=lo)
    for ry in range(y + 3, y + h - 2, 3):
        d.rectangle([x + 1, ry, x + w - 2, ry], fill=lo)
    if mark:
        m = x + w // 2
        d.rectangle([m - 1, y + h // 2 - 2, m, y + h // 2 + 1], fill=mark)


def sk_step(d, x0, y0, x1, y1):
    """The stone step under a front."""
    d.rectangle([x0, y0, x1, y1], fill=SK_STEEL)
    d.rectangle([x0, y0, x1, y0], fill=SK_STEEL_HI); d.rectangle([x0, y1, x1, y1], fill=SK_STEEL_LO)
    for x in range(x0 + 11, x1, 16):
        d.rectangle([x, y0 + 1, x, y1], fill=SK_STEEL_LO)


def sk_kawara(im, x0, y0, x1, y1):
    """The pack's tiled roof seen from above, its courses counted from y0."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = roof_tile(x, y - y0)


def sk_neon(d, fn, tube, halo):
    """A neon tube: fn(dx, dy, colour) drawn at the four 1px offsets in the halo, then in place in the tube."""
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        fn(dx, dy, halo)
    fn(0, 0, tube)


def sk_ball(im, cx2, cy2, rx2, ry2, tones, keep=None):
    """A filled ellipse by integer test in doubled coordinates (its centre and radii are halves), lit
    from the upper left: tones = (hi, base, lo, dk). keep(nx, ny), the offsets scaled to +-1000,
    limits it to a part."""
    hi, base, lo, dk = tones
    px = im.load()
    for y in range((cy2 - ry2) // 2, (cy2 + ry2) // 2 + 1):
        for x in range((cx2 - rx2) // 2, (cx2 + rx2) // 2 + 1):
            u, v = 2 * x + 1 - cx2, 2 * y + 1 - cy2
            if u * u * ry2 * ry2 + v * v * rx2 * rx2 > rx2 * rx2 * ry2 * ry2:
                continue
            nx, ny = u * 1000 // rx2, v * 1000 // ry2
            if keep and not keep(nx, ny):
                continue
            t = (55 * nx + 70 * ny) // 100
            if t > 660:
                c = dk
            elif t > 280:
                c = lo
            elif t < -420 and nx * nx + ny * ny < 780000:
                c = hi
            else:
                c = base
            px[x, y] = c


def sk_ring(d, cx, cy, r, col):
    """A ring a pixel thick, by the integer circle test."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            q = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if r * r - r < q <= r * r + r:
                d.point((x, y), fill=col)


def sk_limb(d, pts, w, tones):
    """A limb through pts, w wide, a rectangle a step: its west (or top) pixel lit, its east (or bottom)
    one dark. tones = (hi, base, lo)."""
    hi, base, lo = tones
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        flat = abs(x1 - x0) > abs(y1 - y0)
        for n in range(steps + 1):
            x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
            if flat:
                t = y - w // 2
                d.rectangle([x, t, x, t + w - 1], fill=base)
                d.point((x, t), fill=hi); d.point((x, t + w - 1), fill=lo)
            else:
                l = x - w // 2
                d.rectangle([l, y, l + w - 1, y], fill=base)
                d.point((l, y), fill=hi); d.point((l + w - 1, y), fill=lo)


def sk_text2(im, x, y, s, colour, shadow=None, vertical=False):
    """PixelMplus12 stamped twice a pixel apart: a 2px stroke, the shadow (+1, +1) under it."""
    if shadow:
        hl.text(im, x + 2, y + 1, s, shadow, vertical=vertical)
        hl.text(im, x + 1, y + 1, s, shadow, vertical=vertical)
    hl.text(im, x, y, s, colour, vertical=vertical)
    w, h = hl.text(im, x + 1, y, s, colour, vertical=vertical)
    return w + 1, h


def oni(im, d, cx, cy):
    """The shop's mascot sat on its roof: a scowling red oni, wild-haired and horned, a tiger skin
    across his chest, an iron club in one fist and one giant skewer in the other."""
    sk_ball(im, 2 * cx, 2 * (cy + 20), 64, 30, SK_P_RED)                              # bare red shoulders
    for y in range(cy + 13, cy + 27):                                                # the tiger skin, slung across
        a = cx - 28 + max(0, cy + 19 - y) * 2
        b = cx + 26 - max(0, y - (cy + 22)) * 3
        d.rectangle([a, y, b, y], fill=SK_OCHRE if y < cy + 15 else SK_OCHRE_LO)
        for x in range(a + 2, b - 1, 7):                                             # its stripes
            d.rectangle([x + (y - cy) // 3, y, x + (y - cy) // 3 + 1, y], fill=SK_CHAR)
    for s in (-1, 1):                                                                # arms and fists
        sk_limb(d, [(cx + s * 24, cy + 20), (cx + s * 34, cy + 16), (cx + s * 39, cy + 12)], 8,
                (SK_RED_HI, SK_RED, SK_RED_LO))
        d.rectangle([cx + s * 34 - 2, cy + 11, cx + s * 34 + 2, cy + 20], fill=SK_OCHRE)        # a wristband
        d.rectangle([cx + s * 34 + 2, cy + 11, cx + s * 34 + 2, cy + 20], fill=SK_GOLD_LO)
    # the club (west): iron, studded; the skewer (east): one stick of fried pieces
    sk_limb(d, [(cx - 41, cy + 18), (cx - 43, cy - 2)], 5, (SK_STEEL_HI, SK_STEEL, SK_STEEL_LO))
    sk_limb(d, [(cx - 43, cy - 2), (cx - 45, cy - 26)], 9, (SK_STEEL_HI, SK_STEEL, SK_STEEL_LO))
    for k in range(5):
        y = cy - 22 + k * 5
        x = cx - 45 + k // 2
        d.rectangle([x - 5 - (k % 2), y, x - 5, y + 1], fill=SK_STEEL_HI)
        d.rectangle([x + 4, y + 2, x + 5 + (k % 2), y + 3], fill=SK_STEEL_LO)
        d.point((x - 1 + (k % 2) * 2, y + 1), fill=SK_CREAM)
    sk_ball(im, 2 * (cx - 45), 2 * (cy - 27), 12, 8, (SK_STEEL_HI, SK_STEEL, SK_STEEL_LO, SK_STEEL_LO))
    sk_limb(d, [(cx + 41, cy + 18), (cx + 44, cy - 31)], 2, (SK_WOOD, SK_WOOD_MID, SK_WOOD_LO))
    for t, (rx2, ry2) in zip((cy - 24, cy - 14, cy - 4), ((12, 10), (14, 10), (12, 10))):
        x = cx + 44 - (t - cy + 31) // 16
        sk_ball(im, 2 * x + 1, 2 * t, rx2, ry2, (SK_GOLD_HI, SK_LAMP, SK_GOLD_LO, SK_GOLD_LO))
        d.point((x - 2, t + 1), fill=SK_GOLD_LO); d.point((x + 2, t - 1), fill=SK_GOLD_LO)
    for s in (-1, 1):
        sk_ball(im, 2 * (cx + s * 40), 2 * (cy + 11), 16, 14, SK_P_RED)             # the fists
        for k in (-3, 0, 3):
            d.rectangle([cx + s * 40 - 4, cy + 11 + k, cx + s * 40 + 3, cy + 11 + k], fill=SK_RED_LO)
        sk_limb(d, [(cx + s * 9, cy - 14), (cx + s * 14, cy - 22), (cx + s * 15, cy - 29)], 3,
                (SK_WHITE, SK_CREAM, SK_CREAM_LO))                                   # horns
    for dx, dy, r in ((-17, -11, 6), (17, -11, 6), (-11, -17, 6), (11, -17, 6), (-4, -20, 6), (4, -20, 6),
                      (-20, -3, 5), (20, -3, 5)):
        sk_ball(im, 2 * (cx + dx), 2 * (cy + dy), 2 * r, 2 * r, SK_P_CHAR)          # a mop of tight black curls
    sk_ball(im, 2 * cx, 2 * cy, 40, 38, SK_P_RED)                                    # the head
    for dx in (-12, -4, 4, 12):
        sk_ball(im, 2 * (cx + dx), 2 * (cy - 16), 10, 8, SK_P_CHAR)
    for s in (-1, 1):                                                                # the scowl
        sk_limb(d, [(cx + s * 15, cy - 9), (cx + s * 4, cy - 4)], 3, (SK_CHAR, SK_CHAR, SK_CHAR_LO))
        d.rectangle([cx + s * 9 - 3, cy - 3, cx + s * 9 + 2, cy], fill=SK_OCHRE)
        d.rectangle([cx + s * 8 - 1, cy - 2, cx + s * 8, cy], fill=SK_CHAR)
    sk_ball(im, 2 * cx, 2 * (cy + 4), 10, 8, (SK_RED_HI, SK_RED_HI, SK_RED, SK_RED_LO))   # nose
    for x, y in ((-9, 13), (-6, 12), (-3, 11), (3, 11), (6, 12), (9, 13)):          # a turned-down mouth
        d.rectangle([cx + x - 1, cy + y, cx + x + 1, cy + y + 1], fill=SK_CHAR)
    d.rectangle([cx - 2, cy + 10, cx + 2, cy + 11], fill=SK_CHAR)
    for s in (-1, 1):                                                                # fangs, up
        d.rectangle([cx + s * 7 - 1, cy + 8, cx + s * 7, cy + 11], fill=SK_WHITE)
        d.point((cx + s * 7 - 1, cy + 8), fill=SK_CREAM)


def oni_kushikatsu():
    """A kushikatsu shop, 4x5: a flat roof seen from above with the oni sat on it, ochre tile, a red
    board in a steel housing, a row of paper lanterns, a red and cream awning, and a timber ground
    floor with a dark glass window and the door under a red noren."""
    im, d = canvas(4, 5)                 # 128 x 160
    sk_deck(d, 4, 44, 123, 59)
    oni(im, d, 64, 34)
    # ---- the ochre tile front, the board and the lanterns -----------------------------
    sk_tiles(d, 6, 60, 121, 113, SK_OCHRE, SK_WHITE, SK_OCHRE_LO)
    d.rectangle([6, 60, 121, 60], fill=SK_STEEL_LO)                                  # the coping's shadow
    d.rectangle([117, 61, 121, 113], fill=SK_OCHRE_LO)
    sk_housing(d, 10, 66, 117, 89, SK_RED_DK)
    hl.scanlines(im, (11, 68, 116, 88), SK_RED, SK_RED_LO)
    d.rectangle([11, 88, 116, 88], fill=SK_RED_DK)
    sk_text2(im, 46, 72, '串カツ', SK_WHITE, shadow=SK_RED_DK)
    for x in (22, 99):
        hl.stamp(im, SK_STAR, x + 1, 74, SK_RED_DK); hl.stamp(im, SK_STAR, x, 73, SK_OCHRE)
    d.rectangle([10, 90, 117, 90], fill=SK_OCHRE_LO)                                 # the board's shadow
    d.rectangle([8, 92, 119, 92], fill=SK_CHAR)                                       # the lanterns' wire
    for i, x in enumerate(range(9, 114, 12)):
        sk_lantern(d, x, 93, 9, 11, SK_CREAM, SK_WHITE, SK_CREAM_LO, mark=SK_RED_LO if i % 2 == 0 else SK_CHAR)
    # ---- the awning, stripes seen from above, its scalloped hem ---------------------------
    for y in range(105, 114):
        for x in range(4, 124):
            red = (x - 4) // 6 % 2 == 0
            c = (SK_RED if red else SK_WHITE) if y < 111 else (SK_RED_LO if red else SK_CREAM_LO)
            if y == 105:
                c = SK_RED_HI if red else SK_WHITE
            if y == 113 and (x - 4) % 6 in (0, 5):
                continue
            d.point((x, y), fill=c)
    # ---- the ground floor: timber, a dark glass window, the door ---------------------------
    sk_boards(d, 8, 114, 119, 153, (SK_WOOD, SK_WOOD_MID, SK_WOOD_LO))
    d.rectangle([8, 114, 119, 115], fill=SK_CHAR)                                    # the awning's shadow
    d.rectangle([9, 117, 59, 143], fill=SK_WOOD_LO)
    pane(d, 10, 118, 58, 142)
    d.rectangle([10, 136, 58, 137], fill=SK_WOOD_MID); d.rectangle([10, 136, 58, 136], fill=SK_WOOD)   # the counter seen through
    d.rectangle([34, 118, 34, 142], fill=SK_WOOD_LO)
    d.rectangle([9, 144, 59, 145], fill=SK_CREAM_LO); d.rectangle([9, 145, 59, 145], fill=SK_WOOD_LO)   # the sill
    d.rectangle([65, 118, 94, 153], fill=SK_WOOD_LO)                                 # the door (cell 2, 4)
    pane(d, 66, 121, 79, 153); pane(d, 81, 121, 93, 153)
    d.rectangle([80, 121, 80, 153], fill=SK_WOOD_MID)
    d.rectangle([78, 138, 78, 143], fill=SK_OCHRE); d.rectangle([82, 138, 82, 143], fill=SK_OCHRE)  # the pulls
    sk_noren(d, 66, 120, 93, 133, SK_RED, SK_RED_HI, SK_RED_LO, n=3)
    d.rectangle([98, 116, 116, 152], fill=SK_RED_LO)                                 # the sauce rule, a cream notice
    d.rectangle([99, 117, 115, 151], fill=SK_CREAM); d.rectangle([99, 117, 115, 117], fill=SK_WHITE)
    hl.text(im, 102, 120, 'ソース', SK_RED, vertical=True)
    d.rectangle([101, 147, 113, 148], fill=SK_RED_LO)
    sk_step(d, 4, 154, 123, 157)
    outline(im, NAVY)
    return im


def sk_game(d, x, y, col):
    """GAME hand-set in 2px strokes, 10 x 14 a letter on a 13 pitch."""
    G = ((0, 0, 9, 1), (0, 0, 1, 13), (0, 12, 9, 13), (8, 7, 9, 13), (5, 7, 9, 8), (8, 0, 9, 2))
    A = ((0, 2, 1, 13), (8, 2, 9, 13), (2, 0, 7, 1), (1, 1, 1, 2), (8, 1, 8, 2), (0, 7, 9, 8))
    M = ((0, 0, 1, 13), (8, 0, 9, 13), (2, 1, 3, 4), (4, 4, 5, 7), (6, 1, 7, 4))
    E = ((0, 0, 1, 13), (0, 0, 9, 1), (0, 6, 7, 7), (0, 12, 9, 13))
    for i, letter in enumerate((G, A, M, E)):
        for a, b, c, e in letter:
            d.rectangle([x + i * 13 + a, y + b, x + i * 13 + c, y + e], fill=col)


def retro_arcade():
    """A retro game arcade, 4x5: a flat roof seen from above carrying a dark console with a joystick
    the size of a car, violet cladding under a pink cornice, a dark marquee with GAME as a pink tube,
    mint and pink chevrons, a dark glass window onto three cabinets, glass doors under OPEN, and a
    crane machine."""
    im, d = canvas(4, 5)                 # 128 x 160
    sk_deck(d, 4, 40, 123, 55)
    # ---- the console on the roof, its stick and buttons -----------------------------------
    d.rectangle([33, 32, 95, 52], fill=SK_CHAR)
    d.rectangle([33, 32, 95, 33], fill=SK_STEEL); d.rectangle([33, 32, 33, 52], fill=SK_STEEL)
    d.rectangle([95, 33, 95, 52], fill=SK_STEEL_LO); d.rectangle([33, 52, 95, 52], fill=SK_STEEL_LO)
    d.rectangle([34, 34, 94, 34], fill=SK_STEEL_LO)
    sk_ball(im, 100, 74, 16, 8, (SK_STEEL_LO, SK_STEEL_LO, SK_VIOLET_DK, SK_VIOLET_DK))   # the gate
    d.rectangle([48, 14, 51, 37], fill=SK_STEEL); d.rectangle([48, 14, 48, 37], fill=SK_STEEL_HI)
    d.rectangle([51, 14, 51, 37], fill=SK_STEEL_LO)
    sk_ball(im, 100, 24, 21, 21, (SK_PINK, SK_RED, SK_RED_LO, SK_PINK_DK))
    sk_ball(im, 140, 80, 12, 8, (SK_LAMP, SK_LAMP, SK_GOLD_LO, SK_GOLD_LO))             # two fat buttons
    sk_ball(im, 164, 84, 12, 8, (SK_MINT, SK_MINT, SK_MINT_DK, SK_MINT_DK))
    for x, y in ((40, 47), (44, 47), (48, 47)):
        d.rectangle([x, y, x + 1, y + 1], fill=SK_STEEL_LO)
    # ---- the front: violet cladding, a pink cornice -----------------------------------------
    for x in range(6, 122):
        k = (x - 6) % 16
        c = SK_VIOLET_HI if k == 0 else (SK_VIOLET_DK if k == 15 else SK_VIOLET)
        d.rectangle([x, 56, x, 153], fill=c if x < 116 else SK_VIOLET_LO)
    for y in range(64, 153, 24):
        d.rectangle([6, y, 121, y], fill=SK_VIOLET_DK)
    d.rectangle([4, 54, 123, 58], fill=SK_PINK_MID); d.rectangle([4, 54, 123, 54], fill=SK_PINK)
    d.rectangle([4, 58, 123, 58], fill=SK_PINK_DK)
    # ---- the marquee: a dark scanlined board in steel, unlit bulbs round it --------------------
    sk_housing(d, 10, 60, 117, 87, SK_CHAR_LO)
    hl.scanlines(im, (12, 63, 115, 85), SK_CHAR_LO, SK_CHAR)
    for x in range(13, 116, 4):
        d.point((x, 61), fill=SK_LAMP); d.point((x, 86), fill=SK_LAMP)
    for y in range(64, 86, 4):
        d.point((11, y), fill=SK_LAMP); d.point((116, y), fill=SK_LAMP)
    sk_neon(d, lambda dx, dy, c: sk_game(d, 39 + dx, 67 + dy, c), SK_PINK, SK_PINK_DK)
    heart, bot = (['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'],
                  ['#.....#', '##...##', '#######', '#.###.#', '#######', '.#####.', '.#...#.'])
    hl.stamp(im, hl.pixmap(heart, {'#': SK_PINK}), 19, 70)
    hl.stamp(im, hl.pixmap(bot, {'#': SK_BLUE}), 100, 69)
    d.rectangle([102, 72, 102, 72], fill=SK_CHAR); d.rectangle([104, 72, 104, 72], fill=SK_CHAR)
    # ---- a band of chevrons --------------------------------------------------------------
    d.rectangle([6, 89, 121, 95], fill=SK_VIOLET_DK)
    for x0 in range(6, 115, 8):
        col = SK_MINT if (x0 // 8) % 2 else SK_PINK
        for k in range(4):
            d.rectangle([x0 + k, 93 - k, x0 + k, 93 - k], fill=col)
            d.rectangle([x0 + 6 - k, 93 - k, x0 + 6 - k, 93 - k], fill=col)
    # ---- the window onto three cabinets --------------------------------------------------
    d.rectangle([7, 97, 62, 151], fill=SK_PINK_DK)
    pane(d, 8, 98, 61, 150)
    for i, (scr, dark) in enumerate(((SK_PINK, SK_PINK_DK), (SK_BLUE, SK_BLUE_DK), (SK_MINT, SK_MINT_DK))):
        x = 12 + i * 16
        d.rectangle([x, 112, x + 11, 150], fill=SK_CHAR)
        d.rectangle([x, 112, x + 11, 115], fill=dark)
        d.rectangle([x + 2, 118, x + 9, 127], fill=dark)
        d.rectangle([x + 3, 119, x + 8, 126], fill=scr)
        d.rectangle([x + 4, 121, x + 5, 122], fill=dark); d.rectangle([x + 6, 124, x + 7, 124], fill=dark)
        d.rectangle([x, 130, x + 11, 132], fill=SK_STEEL_LO)
        d.point((x + 3, 129), fill=SK_RED); d.point((x + 7, 131), fill=SK_LAMP)
    # ---- the doors, under OPEN --------------------------------------------------------------
    d.rectangle([65, 97, 94, 153], fill=SK_STEEL_LO)
    d.rectangle([66, 99, 93, 110], fill=SK_BLUE_DK); d.rectangle([66, 110, 93, 110], fill=SK_CHAR)
    hl.text(im, 69, 101, 'OPEN', SK_BLUE)
    pane(d, 66, 113, 79, 153); pane(d, 81, 113, 93, 153)
    d.rectangle([80, 113, 80, 153], fill=SK_STEEL)
    d.rectangle([77, 130, 77, 137], fill=SK_STEEL_HI); d.rectangle([83, 130, 83, 137], fill=SK_STEEL_HI)
    # ---- the crane machine -------------------------------------------------------------------
    d.rectangle([97, 97, 120, 151], fill=SK_STEEL)
    d.rectangle([97, 97, 97, 151], fill=SK_STEEL_HI); d.rectangle([120, 97, 120, 151], fill=SK_STEEL_LO)
    pane(d, 99, 99, 118, 128, step=8)
    d.rectangle([108, 101, 109, 109], fill=SK_STEEL_HI); d.rectangle([106, 110, 111, 111], fill=SK_STEEL_HI)
    d.rectangle([105, 112, 105, 114], fill=SK_STEEL_HI); d.rectangle([112, 112, 112, 114], fill=SK_STEEL_HI)
    for i, (x, y) in enumerate(((100, 124), (104, 122), (109, 124), (113, 121), (102, 119), (110, 119), (115, 125))):
        c = (SK_PINK, SK_LAMP, SK_MINT, SK_BLUE, SK_RED, SK_PINK, SK_MINT)[i]
        d.rectangle([x, y, x + 3, y + 3], fill=c); d.rectangle([x + 3, y + 1, x + 3, y + 3], fill=SK_CHAR)
    d.rectangle([99, 130, 118, 149], fill=SK_PINK_MID); d.rectangle([99, 130, 118, 130], fill=SK_PINK)
    d.rectangle([118, 130, 118, 149], fill=SK_PINK_DK)
    d.rectangle([102, 135, 108, 142], fill=SK_CHAR); d.rectangle([112, 135, 115, 138], fill=SK_LAMP)
    d.rectangle([6, 152, 121, 153], fill=SK_VIOLET_DK)
    sk_step(d, 4, 154, 123, 157)
    outline(im, NAVY)
    return im


def shogi_parlour():
    """A shogi parlour, 3x4: a kawara roof seen from above with a giant boxwood king standing through
    it, black boards upstairs with two lattice windows, a kawara pent roof, and a timber ground floor:
    a dark glass window onto a board, the door under a brown noren, a cream board reading 将棋."""
    im, d = canvas(3, 4)                 # 96 x 128
    sk_kawara(im, 2, 26, 93, 43)
    d.rectangle([2, 23, 93, 25], fill=SK_STEEL); d.rectangle([2, 23, 93, 23], fill=SK_STEEL_HI)   # the ridge cap
    d.rectangle([2, 25, 93, 25], fill=SK_STEEL_LO)
    # ---- upstairs: black boards, two lattice windows ------------------------------------------
    sk_boards(d, 5, 44, 90, 84, (SK_STEEL_LO, SK_CHAR, hl.INK))
    d.rectangle([5, 44, 90, 45], fill=hl.INK)                                        # the eave's shadow
    for x in (9, 72):
        d.rectangle([x - 1, 53, x + 15, 73], fill=SK_WOOD_LO)
        pane(d, x, 54, x + 14, 72, step=8)
        for bx in range(x + 3, x + 14, 4):
            d.rectangle([bx, 54, bx, 72], fill=SK_WOOD_LO)
        for by in (60, 66):
            d.rectangle([x, by, x + 14, by], fill=SK_WOOD_LO)
        d.rectangle([x - 1, 74, x + 15, 74], fill=SK_WOOD_MID)
    # ---- the giant piece, a row at a time --------------------------------------------------------
    for y in range(12, 81):
        if y < 23:
            a, b = 48 - (y - 12) * 17 // 11, 48 + (y - 12) * 17 // 11
        else:
            a, b = 31 - (y - 23) * 5 // 57, 65 + (y - 23) * 5 // 57
        d.rectangle([a, y, b, y], fill=SK_OCHRE)
        d.rectangle([a, y, a + 1, y], fill=SK_GOLD_HI)
        d.rectangle([b - 5, y, b, y], fill=SK_OCHRE_LO); d.rectangle([b - 1, y, b, y], fill=SK_GOLD_LO)
        if y < 23 and y > 12:
            d.point((b - 6, y), fill=SK_OCHRE_LO)
    d.rectangle([27, 77, 69, 80], fill=SK_OCHRE_LO); d.rectangle([27, 80, 69, 80], fill=SK_GOLD_LO)   # the foot
    for x, y in ((35, 28), (37, 41), (34, 63), (58, 33), (56, 66), (40, 73)):
        d.rectangle([x, y, x + 2, y], fill=SK_OCHRE_LO)                              # the grain
    for a, b, c, e in ((37, 31, 59, 32), (39, 44, 57, 45), (35, 58, 61, 59), (47, 31, 48, 59)):
        d.rectangle([a, b, c, e], fill=SK_CHAR)                                      # 王
    d.rectangle([43, 63, 52, 72], fill=SK_RED); d.rectangle([43, 63, 52, 63], fill=SK_RED_LO)   # the maker's seal
    d.rectangle([45, 65, 50, 70], fill=SK_OCHRE); d.rectangle([46, 66, 49, 69], fill=SK_RED_LO)
    # ---- the pent roof, the ground floor -----------------------------------------------------------
    sk_kawara(im, 1, 85, 94, 93)
    sk_boards(d, 5, 94, 90, 121, (SK_WOOD, SK_WOOD_MID, SK_WOOD_LO))
    d.rectangle([5, 94, 90, 95], fill=SK_CHAR)
    d.rectangle([7, 98, 31, 118], fill=SK_WOOD_LO)
    pane(d, 8, 99, 30, 117)
    d.rectangle([12, 110, 23, 117], fill=SK_OCHRE_LO); d.rectangle([12, 110, 23, 110], fill=SK_OCHRE)   # a board's corner
    for x in range(14, 23, 3):
        d.rectangle([x, 111, x, 117], fill=SK_GOLD_LO)
    d.rectangle([25, 113, 29, 117], fill=SK_RED); d.rectangle([25, 113, 29, 113], fill=SK_RED_HI)   # two cushions
    d.rectangle([9, 114, 11, 117], fill=SK_RED); d.rectangle([9, 114, 11, 114], fill=SK_RED_HI)
    d.rectangle([33, 96, 62, 121], fill=SK_WOOD_LO)                                  # the door (cell 1, 3)
    pane(d, 34, 99, 47, 121); pane(d, 49, 99, 61, 121)
    d.rectangle([48, 99, 48, 121], fill=SK_WOOD_MID)
    sk_noren(d, 34, 98, 61, 108, SK_WOOD_MID, SK_WOOD, SK_WOOD_LO, n=3)
    d.rectangle([68, 97, 82, 121], fill=SK_WOOD_LO)                                  # the board reading 将棋
    d.rectangle([69, 98, 81, 120], fill=SK_CREAM); d.rectangle([69, 98, 81, 98], fill=SK_WHITE)
    hl.text(im, 70, 98, '将棋', SK_CHAR, vertical=True)
    sk_step(d, 2, 122, 93, 125)
    outline(im, NAVY)
    return im


def shooting_gallery():
    """A cork-gun shooting gallery, 3x4: a low red tin roof seen from above carrying a giant target and
    a giant cork rifle, mint boards, SHATEKI in red on cream, and the open stall: prizes on stepped
    shelves under a string of bulbs, the keeper, rifles and corks on the counter, red stars below."""
    im, d = canvas(3, 4)                 # 96 x 128
    sk_tin(d, 3, 30, 92, 41, SK_RED, SK_RED_HI, SK_RED_LO, SK_RED_DK, ridge=(SK_STEEL_HI, SK_STEEL_HI, SK_STEEL_LO))
    # ---- the rifle along the roof, and the target -----------------------------------------------
    sk_limb(d, [(41, 33), (57, 27)], 6, (SK_WOOD_HI, SK_WOOD, SK_WOOD_MID))
    sk_limb(d, [(57, 26), (88, 15)], 3, (SK_STEEL_HI, SK_STEEL, SK_STEEL_LO))
    d.rectangle([88, 12, 91, 15], fill=SK_CREAM_LO); d.point((88, 12), fill=SK_CREAM)  # the cork in its muzzle
    d.rectangle([61, 31, 61, 34], fill=SK_STEEL_LO); d.rectangle([62, 34, 65, 34], fill=SK_STEEL_LO)
    px = im.load()
    for y in range(1, 40):
        for x in range(7, 46):
            q = (x - 26) * (x - 26) + (y - 20) * (y - 20)
            if q > 19 * 19 + 19:
                continue
            r = 0
            while r < 6 and q > ((3, 7, 10, 13, 16, 19)[r]) ** 2 + (3, 7, 10, 13, 16, 19)[r]:
                r += 1
            c = (SK_LAMP, SK_WHITE, SK_RED, SK_WHITE, SK_RED, SK_RED_LO)[r]
            if r == 5 and (x - 26) + (y - 20) < -6:
                c = SK_RED_HI
            if r == 0 and x < 26 and y < 20:
                c = SK_GOLD_HI
            if c == SK_WHITE and (x - 26) + (y - 20) > 8:
                c = SK_CREAM
            px[x, y] = c
    d.rectangle([30, 13, 33, 16], fill=SK_CREAM_LO); d.point((30, 13), fill=SK_CREAM)   # a cork, just off the gold
    # ---- mint boards, the name ---------------------------------------------------------------------
    sk_courses(d, 5, 42, 90, 121, (SK_MINT_HI, SK_MINT, SK_MINT_MID))
    for y in range(42, 122):
        d.rectangle([85, y, 90, y], fill=SK_MINT_LO if (y - 42) % 5 == 4 else SK_MINT_MID)
    d.rectangle([5, 42, 90, 42], fill=SK_RED_DK)                                     # the roof's shadow
    d.rectangle([6, 46, 89, 64], fill=SK_RED_LO); d.rectangle([6, 46, 89, 46], fill=SK_RED)
    hl.scanlines(im, (8, 48, 87, 62), SK_WHITE, SK_CREAM)
    d.rectangle([8, 48, 87, 48], fill=SK_CREAM_LO)
    hl.text(im, 28, 51, 'SHATEKI', SK_RED_LO)
    # ---- the open stall ----------------------------------------------------------------------------
    d.rectangle([8, 67, 87, 104], fill=SK_CHAR)
    d.rectangle([8, 67, 87, 69], fill=SK_CHAR_LO)
    d.rectangle([9, 71, 86, 71], fill=SK_CHAR_LO)                                    # the bulbs' cord
    for i, x in enumerate(range(11, 86, 6)):
        d.rectangle([x, 72, x + 1, 73], fill=SK_LAMP)
        if i % 3 == 0:
            d.point((x, 72), fill=SK_GOLD_HI)
    goods = (SK_RED, SK_MINT, SK_CREAM, SK_OCHRE, SK_RED_HI, SK_MINT_HI)
    for j, sy in enumerate((83, 92, 101)):                                           # prizes on stepped shelves
        d.rectangle([10 + j * 2, sy, 66 - j * 2, sy], fill=SK_WOOD); d.rectangle([10 + j * 2, sy + 1, 66 - j * 2, sy + 1], fill=SK_WOOD_MID)
        for i, x in enumerate(range(13 + j * 2, 61 - j * 2, 7)):
            c = goods[(i * 2 + j * 3) % len(goods)]
            if (i + j) % 3 == 0:                                                     # a soft toy
                d.rectangle([x, sy - 5, x + 4, sy - 1], fill=c); d.rectangle([x + 1, sy - 6, x + 3, sy - 6], fill=c)
                d.point((x + 1, sy - 4), fill=SK_CHAR_LO); d.point((x + 3, sy - 4), fill=SK_CHAR_LO)
            else:
                t = sy - 6 + (i % 2)
                d.rectangle([x, t, x + 4, sy - 1], fill=c); d.rectangle([x, t, x + 4, t], fill=SK_WHITE)
                d.rectangle([x + 4, t + 1, x + 4, sy - 1], fill=SK_CREAM_LO)
    d.rectangle([74, 80, 80, 81], fill=SK_WHITE); d.rectangle([75, 79, 79, 79], fill=SK_WHITE)   # the keeper
    d.rectangle([75, 82, 79, 86], fill=SK_CREAM_MID); d.rectangle([75, 82, 79, 82], fill=SK_CHAR_LO)
    d.point((76, 84), fill=SK_CHAR_LO); d.point((78, 84), fill=SK_CHAR_LO)
    d.rectangle([72, 87, 82, 103], fill=SK_RED); d.rectangle([72, 87, 72, 103], fill=SK_RED_HI)
    d.rectangle([82, 87, 82, 103], fill=SK_RED_LO)
    d.rectangle([5, 104, 90, 107], fill=SK_WOOD); d.rectangle([5, 104, 90, 104], fill=SK_WOOD_HI)   # the counter
    d.rectangle([5, 107, 90, 107], fill=SK_WOOD_MID)
    for x in (12, 36):                                                               # rifles laid ready
        d.rectangle([x, 101, x + 6, 103], fill=SK_WOOD_MID); d.rectangle([x, 101, x + 6, 101], fill=SK_WOOD_HI)
        d.rectangle([x + 7, 102, x + 19, 102], fill=SK_STEEL); d.rectangle([x + 7, 103, x + 17, 103], fill=SK_STEEL_LO)
    d.rectangle([62, 102, 70, 103], fill=SK_WHITE); d.rectangle([62, 103, 70, 103], fill=SK_CREAM_LO)   # a dish of corks
    for x in (63, 66, 68):
        d.point((x, 101), fill=SK_CREAM_LO)
    # ---- upright boards below, three stars ----------------------------------------------------------
    sk_boards(d, 5, 108, 90, 121, (SK_MINT_HI, SK_MINT, SK_MINT_MID))
    d.rectangle([85, 108, 90, 121], fill=SK_MINT_MID)
    for x in (17, 45, 73):
        hl.stamp(im, SK_STAR, x + 1, 112, SK_RED_LO); hl.stamp(im, SK_STAR, x, 111, SK_RED)
    sk_step(d, 3, 122, 92, 125)
    outline(im, NAVY)
    return im


def tachinomi():
    """A standing bar, 3x4: a rusting tin roof seen from above, corrugated tin wall, TACHINOMI on a
    red board, two posters, a big red lantern, a tin lean-to over a timber ground floor: the bar
    hatch open (bottles, the keeper, mugs) and a lattice glass door under a brown noren."""
    im, d = canvas(3, 4)                 # 96 x 128
    sk_tin(d, 3, 20, 92, 35, SK_STEEL, SK_STEEL_HI, SK_STEEL_LO, SK_STEEL_DK,
           ridge=(SK_STEEL_HI, SK_STEEL_HI, SK_STEEL_LO))
    for x, y in ((14, 27), (15, 28), (38, 25), (61, 30), (62, 30), (80, 26), (27, 31), (71, 24)):
        d.point((x, y), fill=SK_RUST_DK)                                            # rust specks
    # ---- the wall: corrugated tin, rust at the seams ---------------------------------------------
    for x in range(5, 91):
        c = (SK_STEEL_HI, SK_STEEL, SK_STEEL, SK_STEEL_LO)[(x - 5) % 4] if x < 86 else SK_STEEL_LO
        d.rectangle([x, 36, x, 84], fill=c)
    for x, y, n in ((8, 70, 12), (40, 78, 6), (82, 44, 10), (60, 38, 4), (20, 38, 5), (88, 60, 9)):
        for k in range(n):
            d.point((x + (k * 3) % 5 - 2 + (k % 2), y + k), fill=SK_RUST_DK)
    d.rectangle([5, 36, 90, 36], fill=SK_STEEL_DK)
    d.rectangle([11, 41, 73, 57], fill=SK_RED_LO)                                    # the board
    hl.scanlines(im, (12, 42, 72, 56), SK_RED, SK_RED_HI)
    d.rectangle([12, 56, 72, 56], fill=SK_RED_LO)
    hl.text(im, 16, 45, 'TACHINOMI', SK_WHITE, shadow=SK_RED_LO)
    d.rectangle([11, 58, 73, 58], fill=SK_STEEL_LO)
    d.rectangle([12, 61, 33, 80], fill=SK_CREAM); d.rectangle([12, 61, 33, 61], fill=SK_WHITE)   # a poster: a mug
    d.rectangle([33, 62, 33, 80], fill=SK_CREAM_LO); d.rectangle([12, 80, 33, 80], fill=SK_CREAM_LO)
    d.rectangle([17, 68, 25, 77], fill=SK_OCHRE_LO); d.rectangle([17, 68, 17, 77], fill=SK_OCHRE)
    d.rectangle([16, 65, 26, 67], fill=SK_WHITE)
    d.rectangle([26, 70, 28, 74], fill=SK_OCHRE_LO); d.rectangle([26, 71, 26, 73], fill=SK_CREAM)
    d.rectangle([37, 61, 58, 80], fill=SK_MINT_HI); d.rectangle([58, 62, 58, 80], fill=SK_MINT)   # a faded one
    d.rectangle([37, 80, 58, 80], fill=SK_MINT)
    for y in range(64, 76):
        for x in range(42, 54):
            if (2 * x - 95) ** 2 + (2 * y - 139) ** 2 <= 144:
                d.point((x, y), fill=SK_RED if x + y < 116 else SK_RED_LO)
    d.rectangle([40, 77, 55, 77], fill=SK_MINT)
    d.rectangle([78, 54, 78, 55], fill=SK_CHAR)
    sk_lantern(d, 71, 56, 15, 22, SK_RED, SK_RED_HI, SK_RED_LO)
    d.rectangle([73, 61, 83, 72], fill=SK_RED)
    hl.text(im, 73, 61, '酒', SK_CREAM)
    # ---- the lean-to and the ground floor ---------------------------------------------------------
    for y in range(85, 93):
        for x in range(2, 94):
            c = (SK_STEEL_HI, SK_STEEL, SK_STEEL, SK_STEEL_LO)[x % 4]
            if y == 85:
                c = SK_STEEL_HI
            if y == 92:
                c = SK_STEEL_LO if x % 2 else SK_STEEL_DK
            d.point((x, y), fill=c)
    sk_boards(d, 5, 93, 90, 121, (SK_WOOD, SK_WOOD_MID, SK_WOOD_LO))
    d.rectangle([5, 93, 90, 94], fill=SK_CHAR)
    d.rectangle([7, 95, 32, 121], fill=SK_WOOD_LO)                                   # the bar hatch, open
    d.rectangle([8, 96, 31, 110], fill=SK_CHAR)
    d.rectangle([8, 101, 31, 101], fill=SK_WOOD_MID)                                 # the back shelf
    for i, x in enumerate((10, 13, 26, 29)):
        c = (SK_MINT, SK_WOOD_LO, SK_RED_LO, SK_MINT)[i]
        d.rectangle([x, 97, x + 1, 100], fill=c); d.point((x, 97), fill=SK_STEEL_HI)
    d.rectangle([17, 98, 22, 103], fill=SK_CREAM); d.rectangle([17, 98, 22, 98], fill=SK_STEEL_DK)   # the keeper
    d.point((18, 100), fill=SK_CHAR); d.point((21, 100), fill=SK_CHAR)
    d.rectangle([14, 104, 25, 110], fill=SK_WHITE); d.rectangle([14, 104, 14, 110], fill=SK_CREAM)
    d.rectangle([25, 104, 25, 110], fill=SK_CREAM_LO)
    d.rectangle([7, 110, 32, 112], fill=SK_WOOD_MID); d.rectangle([7, 110, 32, 110], fill=SK_WOOD)   # the counter
    d.rectangle([7, 112, 32, 112], fill=SK_WOOD_MID)
    for x in (10, 27):                                                               # mugs on it
        d.rectangle([x, 106, x + 3, 109], fill=SK_OCHRE_LO); d.rectangle([x, 106, x + 3, 106], fill=SK_WHITE)
        d.rectangle([x + 4, 107, x + 4, 108], fill=SK_OCHRE_LO)
    for x in range(8, 32):
        d.rectangle([x, 113, x, 121], fill=SK_WOOD_MID if (x - 8) % 5 else SK_WOOD_LO)
    d.rectangle([33, 95, 62, 121], fill=SK_WOOD_LO)                                  # the door (cell 1, 3)
    pane(d, 34, 98, 47, 121); pane(d, 49, 98, 61, 121)
    for x in (38, 43, 53, 57):
        d.rectangle([x, 98, x, 121], fill=SK_WOOD_MID)
    for y in (104, 110, 116):
        d.rectangle([34, y, 61, y], fill=SK_WOOD_MID)
    d.rectangle([48, 98, 48, 121], fill=SK_WOOD)
    sk_noren(d, 34, 97, 61, 106, SK_WOOD_MID, SK_WOOD, SK_WOOD_LO, n=3)
    for y0 in (102, 112):                                                            # crates by the door
        d.rectangle([66, y0, 83, y0 + 9], fill=SK_OCHRE_LO); d.rectangle([66, y0, 83, y0], fill=SK_OCHRE)
        d.rectangle([66, y0, 66, y0 + 9], fill=SK_OCHRE); d.rectangle([83, y0 + 1, 83, y0 + 9], fill=SK_GOLD_LO)
        d.rectangle([66, y0 + 9, 83, y0 + 9], fill=SK_GOLD_LO); d.rectangle([70, y0 + 2, 79, y0 + 3], fill=SK_GOLD_LO)
    for x in range(68, 82, 4):
        d.rectangle([x, 97, x + 1, 101], fill=SK_WOOD_LO); d.rectangle([x, 96, x + 1, 96], fill=SK_STEEL_HI)
    sk_step(d, 2, 122, 93, 125)
    outline(im, NAVY)
    return im


def lucky_idol():
    """Shinsekai's own idol, invented: Fuku-san, a round gold owl painted like a daruma, its belly
    rubbed bright by passers-by, on a cut stone plinth."""
    im, d = canvas(2, 3)                 # 64 x 96
    cx = 32
    # ---- the plinth: cut stone in courses, a red cloth, a gold-tone plaque ----------------
    d.rectangle([9, 70, 54, 93], fill=SK_STEEL)
    for y in (76, 83, 90):
        d.rectangle([9, y, 54, y], fill=SK_STEEL_LO)
    for y0, y1, xs in ((70, 75, (30,)), (77, 82, (20, 42)), (84, 89, (31,)), (91, 93, (18, 44))):
        for x in xs:
            d.rectangle([x, y0, x, y1], fill=SK_STEEL_LO)
    d.rectangle([9, 70, 10, 93], fill=SK_STEEL_HI); d.rectangle([51, 70, 54, 93], fill=SK_STEEL_LO)
    d.rectangle([7, 91, 56, 93], fill=SK_STEEL); d.rectangle([7, 91, 56, 91], fill=SK_STEEL_HI)
    d.rectangle([7, 93, 56, 93], fill=SK_STEEL_LO)
    d.rectangle([7, 64, 56, 69], fill=SK_RED); d.rectangle([7, 64, 56, 64], fill=SK_RED_HI)
    d.rectangle([7, 68, 56, 69], fill=SK_RED_LO)
    for x in range(8, 56, 2):                                   # the cloth's fringe, one dithered row
        d.point((x, 70), fill=SK_RED_LO)
    d.rectangle([20, 73, 43, 87], fill=SK_GOLD_LO); d.rectangle([21, 74, 42, 86], fill=SK_LAMP)
    d.rectangle([21, 74, 42, 74], fill=SK_GOLD_HI); d.rectangle([21, 86, 42, 86], fill=SK_GOLD_DK)
    hl.text(im, 26, 75, '福', SK_RED_DK)
    # ---- the owl --------------------------------------------------------------------------
    for s in (-1, 1):                                           # ear tufts, stepped
        for y in range(8, 26):
            k = (y - 8) * 10 // 17
            a, b = (cx - 18, cx - 17 + k) if s < 0 else (cx + 17 - k, cx + 18)
            d.rectangle([a, y, b, y], fill=SK_LAMP if s < 0 else SK_GOLD_LO)
            d.point((a if s < 0 else b, y), fill=SK_GOLD_HI if s < 0 else SK_GOLD_DK)
    sk_ball(im, 2 * cx, 84, 46, 48, SK_P_GOLD)
    for s in (-1, 1):                                           # folded wings
        sk_ball(im, 2 * (cx + s * 20), 96, 10, 26, (SK_LAMP, SK_GOLD_LO, SK_GOLD_DK, SK_GOLD_DK))
        for y in (42, 48, 54):
            d.rectangle([cx + s * 20 - 2, y, cx + s * 20 + 2, y], fill=SK_GOLD_DK)
    sk_ball(im, 2 * cx, 114, 26, 18, (SK_WHITE, SK_GOLD_HI, SK_GOLD_HI, SK_LAMP))   # the rubbed belly
    for y, n in ((53, 3), (57, 4), (61, 3)):                    # feathers, in scallops
        for k in range(n):
            x = cx - (n - 1) * 3 + k * 6
            d.point((x - 2, y), fill=SK_LAMP); d.point((x + 2, y), fill=SK_LAMP)
            d.rectangle([x - 1, y + 1, x + 1, y + 1], fill=SK_LAMP)
    sk_ball(im, 2 * cx, 92, 18, 14, SK_P_RED, keep=lambda nx, ny: ny > 0)          # a red bib
    d.rectangle([cx - 1, 50, cx, 51], fill=SK_GOLD_HI)
    for s in (-1, 1):                                           # daruma's painted face: great round eyes
        sk_ball(im, 2 * (cx + s * 9), 66, 18, 18, SK_P_CREAM)
        sk_ring(d, cx + s * 9, 33, 9, SK_GOLD_DK)
        d.rectangle([cx + s * 8 - 3, 31, cx + s * 8 + 2, 37], fill=SK_CHAR)
        d.rectangle([cx + s * 8 - 2, 30, cx + s * 8 + 1, 38], fill=SK_CHAR)
        d.rectangle([cx + s * 8 - 2, 32, cx + s * 8 - 1, 33], fill=SK_WHITE)
        sk_limb(d, [(cx + s * 3, 25), (cx + s * 16, 19), (cx + s * 19, 22)], 3, (SK_STEEL_LO, SK_CHAR, SK_CHAR_LO))
    for y, (a, b) in enumerate(((cx - 4, cx + 3), (cx - 3, cx + 2), (cx - 2, cx + 1), (cx - 2, cx + 1),
                                (cx - 1, cx), (cx - 1, cx))):
        d.rectangle([a, 40 + y, b, 40 + y], fill=SK_RUST)        # the beak
        d.point((b, 40 + y), fill=SK_RUST_DK)
    for s in (-1, 1):                                           # talons on the cloth
        for k in (-3, 0, 3):
            d.rectangle([cx + s * 9 + k - 1, 63, cx + s * 9 + k, 66], fill=SK_RUST)
            d.point((cx + s * 9 + k, 66), fill=SK_RUST_DK)
    outline(im, NAVY)
    return im


def fugu(im, d, cx, cy):
    """The paper pufferfish, unlit: a cream belly, a brown spotted back, short spikes all round, fins,
    paper ribs, big eyes, red lips and a red tassel."""
    rx, ry = 21, 19
    for k in range(16):                                         # spikes all round
        for t in range(1, 4):
            x, y = cx + (rx + t) * SK_COS[k] // 1000, cy + (ry + t) * SK_SIN[k] // 1000
            d.point((x, y), fill=SK_FUGU[3] if SK_SIN[k] < 0 else SK_CREAM_LO)
    for s in (-1, 1):                                           # fins, stepped
        for k in range(3):
            x = cx + s * (rx + 1 + k)
            d.rectangle([x, cy - 3 - k * 2, x, cy + 3 - k], fill=SK_FUGU[2] if s > 0 else SK_FUGU[1])
    sk_ball(im, 2 * cx, 2 * cy, 2 * rx, 2 * ry, (SK_WHITE, SK_CREAM, SK_CREAM_MID, SK_CREAM_LO))
    sk_ball(im, 2 * cx, 2 * cy, 2 * rx, 2 * ry, SK_FUGU, keep=lambda nx, ny: ny < -150 + (nx * nx) // 4000)
    for dx, dy in ((-10, -15), (0, -17), (10, -14), (-5, -10), (6, -10), (-14, -8), (14, -7), (-1, -13)):   # spots
        d.rectangle([cx + dx, cy + dy, cx + dx + 1, cy + dy + 1], fill=SK_WOOD_LO)
    px = im.load()
    for y in (cy + 5, cy + 10, cy + 15):                        # the paper's ribs, on the belly only
        for x in range(cx - rx + 2, cx + rx - 1):
            if px[x, y] in (SK_CREAM, SK_CREAM_MID):
                px[x, y] = SK_CREAM_LO if x > cx + 6 else SK_CREAM_MID
    for s in (-1, 1):
        hl.stamp(im, SK_EYE, cx + s * 10 - 2, cy - 7)
        d.point((cx + s * 10 - 1, cy - 6), fill=SK_FUGU[3])
    d.rectangle([cx - 3, cy + 4, cx + 2, cy + 8], fill=SK_RED)                     # pouting lips
    d.rectangle([cx - 3, cy + 6, cx + 2, cy + 6], fill=SK_RED_LO)
    d.point((cx - 2, cy + 4), fill=SK_RED_HI)
    d.rectangle([cx, cy + ry + 1, cx, cy + ry + 4], fill=SK_CHAR)                 # a tassel
    d.rectangle([cx - 1, cy + ry + 5, cx + 1, cy + ry + 12], fill=SK_RED)
    d.rectangle([cx - 1, cy + ry + 5, cx - 1, cy + ry + 12], fill=SK_RED_HI)
    d.rectangle([cx + 1, cy + ry + 5, cx + 1, cy + ry + 12], fill=SK_RED_LO)


def fugu_lantern():
    im, d = canvas(2, 3)                 # 64 x 96
    d.rectangle([7, 8, 9, 90], fill=SK_WOOD_MID)                # the post, its bracket and brace
    d.rectangle([7, 8, 7, 90], fill=SK_WOOD); d.rectangle([9, 8, 9, 90], fill=SK_WOOD_LO)
    d.rectangle([4, 90, 12, 94], fill=SK_STEEL); d.rectangle([4, 90, 12, 90], fill=SK_STEEL_HI)
    d.rectangle([12, 90, 12, 94], fill=SK_STEEL_LO); d.rectangle([4, 94, 12, 94], fill=SK_STEEL_LO)
    d.rectangle([7, 10, 42, 12], fill=SK_WOOD_MID); d.rectangle([7, 10, 42, 10], fill=SK_WOOD)
    d.rectangle([7, 12, 42, 12], fill=SK_WOOD_LO)
    sk_limb(d, [(10, 24), (22, 13)], 2, (SK_WOOD, SK_WOOD_MID, SK_WOOD_LO))
    d.rectangle([38, 13, 38, 22], fill=SK_CHAR)
    fugu(im, d, 38, 43)
    outline(im, NAVY)
    return im


def fugu_sign():
    """The same fish for a shopfront: hung from an iron wall bracket, no post."""
    im, d = canvas(2, 2)                 # 64 x 64
    d.rectangle([2, 1, 5, 10], fill=SK_STEEL); d.rectangle([2, 1, 2, 10], fill=SK_STEEL_HI)      # the wall plate
    d.rectangle([5, 1, 5, 10], fill=SK_STEEL_LO)
    d.rectangle([5, 3, 38, 4], fill=SK_STEEL); d.rectangle([5, 3, 38, 3], fill=SK_STEEL_HI)
    d.rectangle([5, 4, 38, 4], fill=SK_STEEL_LO)
    sk_limb(d, [(6, 12), (14, 5)], 2, (SK_STEEL_HI, SK_STEEL, SK_STEEL_LO))          # its brace
    d.rectangle([37, 2, 39, 2], fill=SK_STEEL_HI); d.rectangle([39, 3, 39, 5], fill=SK_STEEL_LO)   # the curl
    d.rectangle([33, 5, 33, 8], fill=SK_CHAR)
    fugu(im, d, 33, 29)
    outline(im, NAVY)
    return im


def gacha_machine(d, x, y, w, h, ramp, k, caps=None):
    """One capsule machine: a body in its ramp lit down the west edge, a dark glass capsule window
    with glare and capsules as 2px dots, a cream card with a colour stripe, a steel knob, a dark chute."""
    hi, base, lo = ramp[:3]
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=base)
    d.rectangle([x, y, x + w - 1, y], fill=hi); d.rectangle([x, y, x, y + h - 1], fill=hi)
    d.rectangle([x + w - 1, y + 1, x + w - 1, y + h - 1], fill=lo); d.rectangle([x, y + h - 1, x + w - 1, y + h - 1], fill=lo)
    wx0, wy0, wx1, wy1 = x + 2, y + 2, x + w - 3, y + h // 2
    pane(d, wx0, wy0, wx1, wy1, step=7)
    caps = caps or (SK_RED_HI, SK_MINT, SK_BLUE, SK_PINK, SK_CREAM, SK_OCHRE)
    n = 0
    for cy in range(wy1 - 2, wy0 + 2, -3):                      # capsules piled from the bottom up
        for cx in range(wx0 + 1 + (cy % 2), wx1 - 1, 3):
            if (cx + cy + k) % 5 == 0 and cy < wy0 + 6:
                continue
            d.rectangle([cx, cy, cx + 1, cy + 1], fill=caps[(n + k) % len(caps)])
            n += 1
    ly = wy1 + 2
    d.rectangle([x + 2, ly, x + w // 2 - 1, y + h - 4], fill=SK_CREAM)          # the card
    d.rectangle([x + 2, ly + 1, x + w // 2 - 1, ly + 2], fill=ramp[2])
    kx = x + w // 2 + 1
    d.rectangle([kx, ly, kx + 3, ly + 3], fill=SK_STEEL_HI); d.rectangle([kx + 3, ly, kx + 3, ly + 3], fill=SK_STEEL_LO)
    d.rectangle([kx, ly + 3, kx + 3, ly + 3], fill=SK_STEEL_LO)
    d.rectangle([kx, y + h - 5, kx + 3, y + h - 3], fill=SK_CHAR)               # the chute


def gacha_row():
    """Eight capsule machines, two high and four across, under a red board."""
    im, d = canvas(2, 2)                 # 64 x 64
    d.rectangle([7, 1, 56, 13], fill=SK_RED_DK)
    hl.scanlines(im, (8, 2, 55, 12), SK_RED, SK_RED_LO)
    d.rectangle([8, 2, 55, 2], fill=SK_RED_HI)
    hl.text(im, 18, 3, 'GACHA', SK_CREAM, shadow=SK_RED_DK)
    ramps = (SK_P_RED, SK_P_MINT, SK_P_BLUE, SK_P_OCHRE)
    for r in range(2):
        for i in range(4):
            gacha_machine(d, 2 + i * 15, 14 + r * 23, 15, 23, ramps[(i + r * 2) % 4], i + r * 4)
    d.rectangle([1, 60, 62, 62], fill=SK_STEEL); d.rectangle([1, 60, 62, 60], fill=SK_STEEL_HI)
    d.rectangle([1, 62, 62, 62], fill=SK_STEEL_LO)
    outline(im, NAVY)
    return im


def gacha_single():
    """Two capsule machines, one on the other, under a gold-tone bar and a red star."""
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([9, 11, 22, 13], fill=SK_OCHRE_LO); d.rectangle([9, 11, 22, 11], fill=SK_OCHRE)
    d.rectangle([9, 13, 22, 13], fill=SK_GOLD_LO)
    hl.stamp(im, SK_STAR, 13, 3, SK_RED); d.point((16, 3), fill=SK_RED_HI); d.rectangle([15, 4, 15, 5], fill=SK_RED_HI)
    caps = (SK_RED_HI, SK_CREAM, SK_OCHRE, SK_RED)
    gacha_machine(d, 8, 14, 16, 23, SK_P_RED, 2, caps); gacha_machine(d, 8, 37, 16, 23, SK_P_OCHRE, 5, caps)
    d.rectangle([7, 60, 24, 62], fill=SK_STEEL); d.rectangle([7, 60, 24, 60], fill=SK_STEEL_HI)
    d.rectangle([7, 62, 24, 62], fill=SK_STEEL_LO)
    outline(im, NAVY)
    return im


def shinsekai_lanterns():
    """The lantern street's lamp: a timber post under a small tiled cap, two cross arms, four paper lanterns."""
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([15, 6, 17, 59], fill=SK_WOOD_MID); d.rectangle([15, 6, 15, 59], fill=SK_WOOD)
    d.rectangle([17, 6, 17, 59], fill=SK_WOOD_LO)
    d.rectangle([11, 58, 21, 62], fill=SK_STEEL); d.rectangle([11, 58, 21, 58], fill=SK_STEEL_HI)
    d.rectangle([21, 58, 21, 62], fill=SK_STEEL_LO); d.rectangle([11, 62, 21, 62], fill=SK_STEEL_LO)
    d.rectangle([12, 2, 20, 5], fill=SK_STEEL_LO); d.rectangle([12, 2, 20, 2], fill=SK_STEEL_HI)   # the cap
    for x in range(13, 20, 2):
        d.rectangle([x, 3, x, 4], fill=SK_STEEL)
    for y, a, b in ((8, 2, 29), (30, 5, 26)):                   # the cross arms
        d.rectangle([a, y, b, y + 1], fill=SK_WOOD_MID); d.rectangle([a, y, b, y], fill=SK_WOOD)
    sk_lantern(d, 2, 11, 10, 14, SK_CREAM, SK_WHITE, SK_CREAM_LO, mark=SK_RED_LO)
    sk_lantern(d, 20, 11, 10, 14, SK_CREAM, SK_WHITE, SK_CREAM_LO)
    hl.stamp(im, SK_HEART, 22, 15, SK_LAMP)                     # the street's heart, in the pack's lamp gold
    sk_lantern(d, 4, 33, 9, 12, SK_RED, SK_RED_HI, SK_RED_LO, mark=SK_CREAM)
    sk_lantern(d, 19, 33, 9, 12, SK_CREAM, SK_WHITE, SK_CREAM_LO, mark=SK_RED_LO)
    outline(im, NAVY)
    return im


def beer_crates():
    """Empties out the back of a bar: bottle crates stacked two and one, the brown bottles standing in them."""
    im, d = canvas(1, 1)

    def crate(x, y, ramp, bottles):
        hi, base, lo, dk = ramp
        if bottles:
            for bx in range(x + 2, x + 13, 3):
                d.rectangle([bx, y - 5, bx + 1, y - 1], fill=SK_WOOD_LO); d.point((bx, y - 4), fill=SK_GOLD_LO)
                d.rectangle([bx, y - 6, bx + 1, y - 6], fill=SK_LAMP)
        d.rectangle([x, y, x + 14, y + 9], fill=base)
        d.rectangle([x, y, x + 14, y], fill=hi); d.rectangle([x, y, x, y + 9], fill=hi)
        d.rectangle([x + 14, y + 1, x + 14, y + 9], fill=lo); d.rectangle([x, y + 9, x + 14, y + 9], fill=dk)
        d.rectangle([x + 4, y + 2, x + 10, y + 3], fill=dk)                      # the hand hole
        d.rectangle([x + 1, y + 5, x + 13, y + 5], fill=lo)
        for sx in (x + 2, x + 7, x + 12):
            d.rectangle([sx, y + 6, sx, y + 8], fill=lo)                         # ribs

    crate(2, 20, SK_P_OCHRE, False)
    crate(3, 10, SK_P_RED, True)
    crate(16, 20, SK_P_MINT, True)
    outline(im, NAVY)
    return im
# ---- end of the house look (#427) ----


def board_tex(x, y):
    """Dark ironwood planks running east-west. One butt joint a row, stepped
    half and quarter a tile from row to row so no two line up into a ladder."""
    row = y // 8
    v = (x + (3, 19, 11, 27)[row]) % 32
    if y % 8 == 7:
        return DECK_GAP
    if v == 31:
        return DECK_BUTT
    if v in (1, 29) and y % 8 == 3:
        return SCREW                                              # a screw head either side of the joint
    if y % 8 == 0 or v == 0:
        return DECK_HI
    if h3(x // 4, y, 17) < 26:
        return DECK_GRAIN
    return DECKING[row]


# ==============================================================================
def rows(w, r0, r1):
    return [[c, r] for r in range(r0, r1 + 1) for c in range(w)]


def L(x, y, color, r=0.9, a=0.5, **kw):
    """One glow spot, as src/utils/Glows.js reads it (cells from the sprite's
    top-left; `color` a number)."""
    return dict(x=x, y=y, r=r, color=color, a=a, **kw)


def edge_lights(a, b, n, color, r=0.55, alpha=0.4):
    """n glow spots strung from a to b (cells): a lit edge."""
    return [L(round(a[0] + (b[0] - a[0]) * (k + 0.5) / n, 2), round(a[1] + (b[1] - a[1]) * (k + 0.5) / n, 2), color, r, alpha)
            for k in range(n)]


ST, DB, SK = 'Station front', 'Dotonbori', 'Shinsekai'
G_WARM, G_PAPER, G_RED, G_YEL, G_PINK, G_CYAN, G_COOL = 0xffc070, 0xfff0d0, 0xff6050, 0xffd24a, 0xff5fa8, 0x4fe0e8, 0xbfd4ff
G_LIME, G_NEON = 0x9fe88a, 0xffe2a0

# key, builder, size in cells, district, what the map needs to know, description
#   door: the cell(s) an interior can open ([col,row] from the top-left cell)
#   solid: the cells it stands on; walk: cells you walk THROUGH under it (gates)
#   lit: its lit parts as glow spots (see L)
#   layer: 'standing' = Y-sorted art on a Collidables-type layer, 'ground' = flat, under the player
PIECES = [
    ('osaka-station-front_0_0', station_front, (10, 6), ST, dict(
        door=[[4, 5], [5, 5]], solid=rows(10, 3, 5),
        lit=[L(2.75, 1.56, 0xfff0c0, 0.7, 0.7), L(5, 0.75, G_COOL, 3.2, 0.25, ry=0.8),
             L(2.6, 2.45, 0xffe9b0, 2.4, 0.3, ry=0.4), L(7.4, 2.45, 0xffe9b0, 2.4, 0.3, ry=0.4),
             L(2.1, 3.4, 0xffb347, 1.2, 0.45, ry=0.4), L(7.8, 3.4, G_PAPER, 1.2, 0.3, ry=0.4),
             L(5, 4.9, G_COOL, 1.3, 0.6), L(1.05, 4.95, G_WARM, 0.9, 0.55), L(2.85, 4.9, 0xdfe9f2, 0.9, 0.45),
             L(7.1, 4.95, G_WARM, 0.9, 0.55), L(8.95, 4.95, G_WARM, 0.9, 0.55)]),
     'Osaka Station as its roof: one great sloping plane of glass seen from above, in a white steel grid, '
     'wider than the building and higher than anything beside it, carried on four white steel trees and two '
     'slim stone pylons. Under it the open deck: people along a rail, a dim gold clock on a post (the meeting '
     'spot, west of centre), a cream and orange train standing at the platform behind, the far building in '
     'shade. Below, a cream stone front: a departures board, OSAKA in the cream band east of the doors, a '
     'glass canopy over two pairs of dark glass doors (the two middle cells), and four bays of dark glass '
     'under gold lamp strips: a bakery, the ticket office with two clerks in silhouette, a cafe with two '
     'people at a table, a station-bento counter.'),
    ('osaka-wheel-mall_0_0', wheel_mall, (5, 7), ST, dict(
        door=[[2, 6]], solid=rows(5, 4, 6),
        lit=[L(2.5, 2.1, G_RED, 2.3, 0.35), L(2.5, 2.1, 0xfff0c0, 0.6, 0.6), L(2.5, 4.1, G_PAPER, 2.0, 0.35, ry=0.4),
             L(2.5, 5.15, G_COOL, 0.9, 0.5), L(1.1, 5.1, G_WARM, 1.0, 0.4), L(3.9, 5.1, G_WARM, 1.0, 0.4),
             L(1.1, 6.45, G_WARM, 1.0, 0.6), L(3.9, 6.45, G_WARM, 1.0, 0.6), L(2.5, 6.5, G_COOL, 0.6, 0.4)]),
     'The station district\'s second landmark: a red brick shopping block with a red observation wheel '
     'standing in its flat roof on two white legs (see-through between the spokes; sixteen cream and gold '
     'gondolas, gold bulbs round the rim). WHEEL PLAZA on a cream band, a dark glass atrium with escalators, '
     'display windows with posters, mannequins in the dark shop windows either side of the glass doors. An '
     'invented name; round and red, where the existing dotonbori-wheel is a yellow oval on the discount store.'),
    ('osaka-crab-restaurant_0_0', crab_restaurant, (4, 5), DB, dict(
        door=[[1, 4]], solid=rows(4, 2, 4),
        lit=[L(2, 2.55, 0x8fc4ff, 1.6, 0.5, ry=0.6), L(2, 1.5, G_RED, 1.6, 0.35), L(2, 3.3, G_WARM, 1.7, 0.4, ry=0.5),
             L(2.85, 4.35, 0x6fb4ff, 0.9, 0.6), L(1.5, 4.45, G_WARM, 0.7, 0.6)]),
     'A seafood restaurant in white tile under a giant mechanical crab: a red riveted shell, steel discs at '
     'every joint, both claws up, eyes on stalks; it sits on an indigo wave board (crab in kana, SEAFOOD). '
     'Lattice windows and white lanterns upstairs, a red and white awning, an open doorway with a parted '
     'indigo noren and a stone step, a tank of crabs in the window. An invented crab, not a chain\'s.'),
    ('osaka-takoyaki-stand_0_0', takoyaki_stand, (4, 4), DB, dict(
        solid=rows(3, 2, 3) + [[3, 3]],
        lit=[L(1.6, 2.5, G_RED, 1.5, 0.5, ry=0.5), L(1.6, 3.2, G_WARM, 1.5, 0.65, ry=0.5), L(1.6, 0.95, G_PINK, 1.3, 0.3)]),
     'A takoyaki stand under a giant pink octopus in a headband, one arm up with a takoyaki on a pick, the '
     'others draped over the awning: takoyaki in kana on a red board, a cook at a steaming griddle of '
     'dumplings, paper boats on the shelf, and a queue rope on brass posts in its fourth column. A stall: '
     'no door, you are served at the counter.'),
    ('osaka-gyoza-izakaya_0_0', gyoza_izakaya, (4, 5), DB, dict(
        door=[[1, 4]], solid=rows(4, 2, 4),
        lit=[L(0.58, 2.9, G_PAPER, 0.7, 0.7), L(3.42, 2.9, G_PAPER, 0.7, 0.7), L(2, 2.9, G_RED, 1.2, 0.45, ry=0.5),
             L(2, 2.05, G_WARM, 1.7, 0.35, ry=0.4), L(2.85, 4.3, G_WARM, 0.9, 0.6), L(1.5, 4.4, G_WARM, 0.7, 0.6)]),
     'An izakaya in plaster and dark timber with a giant plate of pan-fried gyoza on its roof, a fourth '
     'dumpling lifted clear in red chopsticks: a row of lit lattice windows upstairs, GYOZA in solid white '
     'letters on a red board between two white lanterns, tiled pent roofs, an open doorway with a parted '
     'indigo noren, bottles in a lattice window, a chalk menu.'),
    ('osaka-sprinter-billboard_0_0', sprinter_billboard, (6, 6), DB, dict(
        door=[[2, 5]], solid=rows(6, 3, 5),
        lit=[L(3, 1.9, G_PINK, 3.0, 0.5, flicker=True), L(3, 0.8, 0x8f6bff, 2.4, 0.35), L(4.35, 3.3, G_YEL, 1.5, 0.55, ry=0.5),
             L(1.2, 0.5, G_CYAN, 1.1, 0.4, ry=0.4), L(3, 4.72, G_WARM, 2.6, 0.4, ry=0.4),
             L(1.1, 5.35, G_WARM, 1.0, 0.6), L(4.4, 5.35, G_WARM, 1.5, 0.6), L(2.5, 5.45, G_COOL, 0.6, 0.4)]),
     'The canal\'s great neon board, six cells wide, on a steel gantry with floodlights over a low '
     'black-tiled diner: an invented hurdler in a teal singlet (number 1) and yellow shorts, side on, '
     'mid-leap over a red and white hurdle, built of jointed limbs with hands and spiked yellow shoes, hair '
     'and a pink headband streaming; the town\'s roofs on the horizon, pink track lanes, speed lines, NANIWA '
     'above and DASH! below, bulbs round the frame. Not the real running man: another event, pose, kit and '
     'sky. Below: NANIWA DINER in lights, diners in booths, a glass door (third cell).'),
    ('osaka-dragon-ramen_0_0', dragon_ramen, (4, 5), DB, dict(
        door=[[1, 4]], solid=rows(4, 2, 4),
        lit=[L(1.25, 2.2, G_YEL, 1.3, 0.55, ry=0.6), L(2.9, 1.9, 0x7fc0f5, 1.0, 0.3), L(1.1, 3.05, G_RED, 1.1, 0.4, ry=0.35),
             L(1.5, 4.3, G_WARM, 0.7, 0.6), L(2.85, 4.0, G_WARM, 0.9, 0.6), L(0.6, 3.95, 0xfff0c0, 0.4, 0.5)]),
     'A ramen shop in red lacquer whose dragon has come through the sign: a thick blue scaled neck, a big '
     'horned head with jaws wide and both claws hooked over the yellow board, out of a jagged hole smashed '
     'in it, splinters flying; the tail, gold-bellied with pink fins, out through the roof at the far end. '
     'Ramen in kana and RAMEN on what is left of the board, red lanterns, a meal-ticket machine, an open '
     'doorway with a parted red noren (second cell), a cook and a stock pot in the kitchen window.'),
    ('osaka-okonomiyaki-front_0_0', okonomiyaki_front, (3, 4), DB, dict(
        door=[[1, 3]], solid=rows(3, 2, 3),
        lit=[L(1.5, 1.78, 0x9fe0b0, 1.3, 0.45, ry=0.4), L(1.5, 0.8, G_WARM, 1.1, 0.25), L(0.6, 3.35, G_WARM, 0.6, 0.6),
             L(2.4, 3.35, G_WARM, 0.6, 0.6), L(1.5, 3.45, G_WARM, 0.7, 0.6)]),
     'An okonomiyaki house in charred boards and copper (the street\'s one dark front): a giant pancake on '
     'an iron plate on the roof, sauce and a lattice of mayonnaise, two giant steel turners crossed behind '
     'it, steam; OKONOMI in cream on dark green, wooden menu plaques, a copper hood, a cook at the griddle '
     'window, an open doorway with a parted green noren, diners at the iron counter.'),
    ('osaka-sign-tower-a_0_0', lambda: sign_tower(0), (3, 7), DB, dict(
        door=[[1, 6]], solid=rows(3, 4, 6),
        lit=[L(1.5, 0.32, G_PINK, 1.3, 0.6, ry=0.4, flicker=True)]
            + [L(1.5, y, c, 1.1, 0.45, ry=0.35) for y, c in ((1.28, G_WARM), (2.0, G_LIME), (2.72, G_WARM), (3.44, G_CYAN),
                                                              (4.16, G_WARM), (4.87, G_PINK), (5.59, G_WARM))]
            + [L(0.2, y, c, 0.45, 0.5) for y, c in ((1.6, G_YEL), (2.8, G_CYAN), (4.0, G_PINK), (5.2, G_YEL))]
            + [L(2.8, y, c, 0.45, 0.5) for y, c in ((1.7, G_WARM), (2.7, G_RED), (3.6, G_YEL), (4.9, G_RED))]
            + [L(1.5, 6.5, G_COOL, 0.6, 0.4), L(2.35, 6.4, G_WARM, 0.6, 0.6)]),
     'The street\'s backdrop: a narrow seven-storey tenant building, a different bar or parlour on every '
     'floor (IZAKAYA, DARTS, CURRY, SAUNA, MAHJONG, BILLIARDS, YAKINIKU), each a lettered fascia over a band '
     'of its own coloured light with people at the windows; vertical blade signs stacked down both edges '
     '(ramen, CAFE, takoyaki, GYOZA; SAKE, crab, UDON, KUSHI); MINAMI in bulbs on the roof; a tenants\' board, '
     'a glass door (middle cell) and a lit shop at the foot. Stand it between the mascot fronts.'),
    ('osaka-sign-tower-b_0_0', lambda: sign_tower(1), (4, 6), DB, dict(
        door=[[1, 5]], solid=rows(4, 3, 5),
        lit=[L(2, 0.32, G_RED, 1.4, 0.6, ry=0.4, flicker=True)]
            + [L(2, y, c, 1.5, 0.45, ry=0.35) for y, c in ((1.28, G_WARM), (2.09, 0xffd9a0), (2.91, G_WARM), (3.72, G_PINK),
                                                            (4.53, G_CYAN))]
            + [L(0.2, y, c, 0.45, 0.5) for y, c in ((1.55, G_WARM), (2.75, G_PINK), (3.7, G_YEL))]
            + [L(3.8, y, c, 0.45, 0.5) for y, c in ((1.65, G_LIME), (2.8, G_YEL), (3.75, G_PINK))]
            + [L(1.5, 5.5, G_COOL, 0.6, 0.4), L(2.85, 5.4, G_WARM, 0.9, 0.6)]),
     'A second, broader tenant building in dark teal tile, five floors (MANZAI HALL, JAZZ KISSA, UDON, '
     'RECORDS, BAR TAKO), blade signs down both edges (yakitori, BAR, ramen; SAKE, JAZZ, tako), NAMBA '
     'between two stars in bulbs on the roof, a glass door (second cell) and a lit shop at the foot.'),
    ('osaka-boat-pier_0_0', boat_pier, (3, 3), DB, dict(
        solid=[[0, 1], [1, 1], [0, 2], [1, 2]], walk=[[2, 2]],
        lit=[L(1.05, 0.4, 0xdfeaff, 0.9, 0.5, ry=0.4), L(0.72, 1.75, G_WARM, 0.6, 0.6), L(1.53, 1.72, 0xbfe4ff, 0.35, 0.5),
             L(2.15, 1.65, G_WARM, 0.35, 0.7), L(2.87, 1.65, G_WARM, 0.35, 0.7)]),
     'The river cruise\'s booth on the quay: a wheelhouse of a hut with a yellow barrel roof, BOAT in white '
     'on indigo with bulbs, a clerk at the ticket window, a brass porthole, a lifebuoy, a wave painted round '
     'its skirt; beside it (third column) the gate to the gangway: two yellow and black lamp posts, a '
     'way-down sign, a line of pennants from the booth. Stand its bottom row on the boardwalk row that '
     'edges the water, leave a gap in the rail at the gate, and put osaka-boat-landing directly below.'),
    ('osaka-boat-landing_0_0', boat_landing, (3, 2), DB, dict(
        layer='ground', walk=[[2, 0], [0, 1], [1, 1], [2, 1]]),
     'What the pier\'s gate leads down to, drawn flat for a ground-type layer (the player walks ON it, it '
     'does not Y-sort): in its top row, third column, a steel gangway with cleats and handrail posts that '
     'crosses the quay wall, bright at the quay and in shade lower down; in its bottom row a floating '
     'landing stage at water level with a yellow and black edge, tyre fenders, two bollards and a coil of '
     'line, its shadow and ripples on the water. Place it on the two water rows straight below the pier, '
     'column for column; the other two cells of its top row are clear (quay wall and water show). The berth '
     'is the water row below it or the cells west of the stage: moor osaka-river-boat there.'),
    ('osaka-river-boat_0_0', river_boat, (4, 2), DB, dict(
        solid=rows(4, 1, 1), lit=[L(2.1, 0.7, G_WARM, 1.6, 0.45, ry=0.4)]),
     'The sightseeing boat, moored: a long low yellow hull with an indigo waterline and NANIWA MARU on its '
     'side, red benches and passengers on an open deck under a flat white canopy hung with lanterns, the '
     'skipper in a wheelhouse at the stern, a red flag at the bow, its own shadow and ripples. Static '
     'scenery for the berth; the passing boats on the declared waterway are a separate, existing system.'),
    ('osaka-neon-lanterns_0_0', neon_pole, (1, 3), DB, dict(solid=[[0, 2]]),
     'A pole of five small neon signs (single characters in pink, yellow, cyan, green, red) under a lamp. '
     'Its key holds -lanterns, so DayNight gives it a halo with no data. Use sparingly: one or two a street.'),
    ('osaka-canal-rail_0_0', canal_rail, (1, 1), DB, dict(solid=[[0, 0]], lit=[L(0.5, 0.5, 0xffd9a0, 0.5, 0.3)]),
     'The canal\'s railing, span: low and open (two rails and a wire, one slim stanchion) so the water and '
     'anyone behind it show, under a sagging string of coloured bulbs. Tiles east-west with itself and '
     'with the post piece.'),
    ('osaka-canal-rail-post_0_0', lambda: canal_rail(True), (1, 1), DB, dict(
        solid=[[0, 0]], lit=[L(0.5, 0.2, G_WARM, 0.6, 0.7)]),
     'The canal\'s railing, post: the same rails with a steel lamp standard that the string of bulbs rises '
     'to. Every third or fourth cell of a run (post, span, span, post ...), and at each end of a gap.'),
    ('osaka-quay-wall_0_0', quay_wall, (1, 1), DB, dict(layer='ground'),
     'The canal\'s embankment, seen from across the water: a pale stone coping, three courses of stone '
     'blocks going green toward the waterline, then the wall\'s shade and a few ripples; the lowest strip of '
     'the cell is clear so the water tile under it shows. A decoration for the FIRST WATER ROW under a '
     'boardwalk\'s south edge (the north bank). The south bank needs none: there you see only the '
     'boardwalk\'s own steel edge.'),
    ('osaka-quay-wall-drain_0_0', lambda: quay_wall(True), (1, 1), DB, dict(layer='ground'),
     'The same wall with a round outfall trickling into the canal and an iron mooring ring: one in every '
     'six or eight cells.'),
    ('osaka-queue-rope_0_0', queue_rope, (1, 1), DB, dict(solid=[[0, 0]]),
     'Brass posts and a red rope, tiling east-west: the queue outside a ramen or takoyaki front.'),
    ('osaka-menu-board_0_0', menu_board, (1, 1), 'any', dict(solid=[[0, 0]]),
     'An A-frame chalk menu board for the pavement.'),
    ('osaka-tsutenkaku_0_0', tsutenkaku, (8, 13), SK, dict(
        solid=[[x, 9] for x in range(2, 6)] + [[x, y] for y in (10, 11) for x in range(1, 7)]
              + [[x, 12] for x in range(8) if x not in (3, 4)],
        walk=[[3, 12], [4, 12]],
        lit=[L(4, 5.5, G_CYAN, 1.0, 0.6, ry=2.2, flicker=True), L(4, 2.4, 0xffd9a0, 1.7, 0.55, ry=0.8),
             L(4, 1.65, G_YEL, 1.3, 0.5, ry=0.4), L(4, 1.25, 0xfff0c0, 0.7, 0.7),
             L(4, 0.28, 0xff4030, 0.4, 0.9, pulse={'period': 2000, 'depth': 0.7}),
             L(4, 8.05, G_WARM, 2.7, 0.6, ry=0.7), L(4, 10.2, 0xffd9a0, 1.7, 0.35)]
            + edge_lights((2.06, 8.9), (0.8, 12.7), 5, G_NEON) + edge_lights((5.94, 8.9), (7.2, 12.7), 5, G_NEON)
            + edge_lights((3.06, 3.6), (2.5, 7.4), 4, G_NEON) + edge_lights((4.94, 3.6), (5.5, 7.4), 4, G_NEON)),
     'Tsutenkaku in shaded steel, to replace the line-art tsutenkaku_0_0 without moving anything: the same '
     '512x832px, anchor, legs, archway, deck, shaft and head at the same pixels, so the placeholder\'s '
     'prefab colliders (given here as solid) and its open archway cells (walk_through) still fit. The '
     'steelwork is OPEN lattice: the ground and whatever stands behind show between the members of the legs '
     'and the shaft (a darker far face behind the near braces), with a line of bulbs down every outer edge. '
     'A steel-rimmed arch with bulbs on concrete footings, a glazed deck with a red fascia under a copper '
     'roof, a neon band reading OSAKA (not the real tower\'s sponsor), a two-storey observation head, a lit '
     'lantern room and a mast with a red lamp. The glow list strings spots down all four edges, so at '
     'night it is a lit outline, not a dark mass.'),
    ('osaka-oni-kushikatsu_0_0', oni_kushikatsu, (4, 5), SK, dict(
        door=[[2, 4]], solid=rows(4, 2, 4),
        lit=[L(2, 2.45, G_RED, 1.7, 0.6, ry=0.5), L(2, 3.05, G_PAPER, 1.8, 0.4, ry=0.4), L(1.05, 4.05, G_WARM, 0.9, 0.6),
             L(2.5, 4.45, G_WARM, 0.7, 0.6), L(2, 1.0, G_RED, 1.3, 0.3)]),
     "Shinsekai's kushikatsu shop in the house look: a flat roof seen from above with a huge scowling "
     'mascot sat on it, an invented red oni with a mop of black curls between cream horns, fangs up, a '
     'tiger skin across his chest and ochre wristbands, a studded iron club in one fist and one giant '
     'skewer of fried pieces in the other. Ochre tile in courses, the skewer character and ka-tsu in white '
     'on a red board in a steel housing, a row of unlit paper lanterns, a red and cream awning, and a '
     'timber ground floor: a dark glass window onto the counter, glass doors under a parted red noren '
     "(third cell), a cream sauce notice. A folk demon, not the real chain's chef."),
    ('osaka-retro-arcade_0_0', retro_arcade, (4, 5), SK, dict(
        door=[[2, 4]], solid=rows(4, 3, 4),
        lit=[L(2, 2.25, G_YEL, 1.8, 0.6, ry=0.6, flicker=True), L(1.1, 3.9, G_CYAN, 1.0, 0.6), L(1.1, 4.1, G_PINK, 0.9, 0.3),
             L(3.4, 3.7, 0xdff1fb, 0.7, 0.6), L(2.5, 4.2, G_COOL, 0.7, 0.4), L(1.55, 0.35, G_RED, 0.6, 0.4)]),
     'A retro game arcade in the house look: a flat roof seen from above carrying a dark console with a '
     'joystick the size of a car (a red ball on a steel stick, two fat buttons), violet cladding under a '
     'pink cornice, GAME as a pink neon tube on a dark scanlined marquee ringed with unlit bulbs between a '
     'pixel heart and an invented pixel critter, mint and pink chevrons, a dark glass window onto three '
     'cabinets, glass doors under OPEN (third cell), a crane machine full of prizes.'),
    ('osaka-shooting-gallery_0_0', shooting_gallery, (3, 4), SK, dict(
        solid=rows(3, 2, 3),
        lit=[L(1.5, 1.72, G_PAPER, 1.3, 0.35, ry=0.4), L(1.5, 2.75, G_WARM, 1.4, 0.6, ry=0.7), L(0.8, 0.62, G_RED, 0.7, 0.3)]),
     'A cork-gun shooting gallery in the house look: a low red tin roof seen from above carrying a giant '
     'red and white target with a cork in it and a giant cork rifle, mint boards in courses, SHATEKI in '
     'red on a cream board, the open stall dark inside under a string of unlit bulbs with prizes and soft '
     'toys on stepped shelves and the keeper at its east end, rifles and a dish of corks on the counter, '
     'red stars on the boards under it. A stall: no door.'),
    ('osaka-shogi-parlour_0_0', shogi_parlour, (3, 4), SK, dict(
        door=[[1, 3]], solid=rows(3, 2, 3),
        lit=[L(0.5, 1.95, G_WARM, 0.5, 0.5), L(2.5, 1.95, G_WARM, 0.5, 0.5), L(0.6, 3.4, G_WARM, 0.6, 0.6),
             L(1.5, 3.45, G_WARM, 0.7, 0.6)]),
     'A shogi parlour in the house look: a kawara roof seen from above with a giant boxwood shogi piece '
     'standing through it (the king, over a red seal), black boards upstairs with two dark lattice '
     'windows, a kawara pent roof, and a timber ground floor: a dark glass window onto a board and two '
     'cushions, glass doors under a parted brown noren (second cell), a cream board reading shogi.'),
    ('osaka-tachinomi_0_0', tachinomi, (3, 4), SK, dict(
        door=[[1, 3]], solid=rows(3, 2, 3),
        lit=[L(2.45, 2.1, G_RED, 0.7, 0.8), L(0.62, 3.2, G_WARM, 0.7, 0.7), L(1.5, 3.45, G_WARM, 0.7, 0.55)]),
     'A standing bar in the house look: a rusting tin roof seen from above, corrugated tin walls rusting '
     'at the seams, TACHINOMI in white on a red board, two posters (a mug, a red disc), a big red lantern '
     'with sake on it, a tin lean-to over a timber ground floor: the bar hatch open and dark (bottles, the '
     'keeper, mugs on the counter) in the first cell, a lattice glass door under a parted brown noren in '
     'the second, two crates of bottles beside it.'),
    ('osaka-shinsekai-arch_0_0', shinsekai_arch, (5, 4), SK, dict(
        solid=[[0, 3], [4, 3]], walk=[[1, 3], [2, 3], [3, 3]],
        lit=[L(2.5, 0.9, G_RED, 2.4, 0.5, ry=0.7), L(2.5, 1.55, G_PAPER, 2.2, 0.5, ry=0.5), L(2.5, 0.3, G_YEL, 0.5, 0.7)]),
     'The lantern street\'s arch: teal lattice posts, a yellow bowed beam with bulbs along both rims and '
     'SHINSEKAI letter by letter on nine red discs, a starburst on top, eight paper lanterns on a wire '
     'beneath. Walk through its three middle cells; only the post cells are solid.'),
    ('osaka-lucky-idol_0_0', lucky_idol, (2, 3), SK, dict(
        solid=[[0, 2], [1, 2]], lit=[L(1, 1.3, G_YEL, 0.9, 0.25)]),
     "Shinsekai's own lucky idol, invented: Fuku-san, a round gold owl painted like a daruma (great round "
     'eyes under sweeping dark brows, ear tufts, an orange beak, a red bib), its feathered belly rubbed '
     'bright, on a cut stone plinth with a red cloth and a gold plaque reading fuku. Neither a beckoning '
     'cat nor the real seated imp. A thing to bump (rub its belly for luck).'),
    ('osaka-fugu-lantern_0_0', fugu_lantern, (2, 3), SK, dict(
        solid=[[0, 2]], walk=[[1, 2]], lit=[L(1.2, 1.35, 0xffe0a0, 1.1, 0.9)]),
     "A giant paper pufferfish hung from a post's bracket, unlit by day: spikes all round, a cream belly "
     "with paper ribs under a brown spotted back, big eyes, pouting lips, a red tassel. Only the post's "
     'cell is solid; you walk under the fish. For a street corner; over a shopfront use osaka-fugu-sign.'),
    ('osaka-fugu-sign_0_0', fugu_sign, (2, 2), SK, dict(
        walk=[[0, 1], [1, 1]], lit=[L(1.03, 0.9, 0xffe0a0, 1.0, 0.9)]),
     'The same pufferfish for a shopfront: hung from an iron wall bracket, no post, nothing solid. Overlay '
     "it on a front's upper rows (it is drawn over the tachinomi in the preview) on a layer above the "
     'building.'),
    ('osaka-gacha-row_0_0', gacha_row, (2, 2), SK, dict(
        solid=[[0, 1], [1, 1]], lit=[L(1, 1.1, 0xdff1fb, 1.0, 0.35)]),
     'Eight capsule machines, two high and four across, in red, mint, blue and ochre, each a dark glass '
     'window of capsules over a card and a steel knob, under a red GACHA board.'),
    ('osaka-gacha-single_0_0', gacha_single, (1, 2), SK, dict(solid=[[0, 1]], lit=[L(0.5, 1.1, 0xdff1fb, 0.6, 0.35)]),
     'Two capsule machines, one on the other, red and ochre, under a gold bar and a red star: ends a row, '
     'or stands by a shop door.'),
    ('osaka-shinsekai-lanterns_0_0', shinsekai_lanterns, (1, 2), SK, dict(solid=[[0, 1]]),
     'A timber post of four unlit paper lanterns (three cream, one red, one with a gold heart) under a '
     "small cap. Its key holds -lanterns, so DayNight gives it a halo with no data: the lantern street's "
     'lamp.'),
    ('osaka-beer-crates_0_0', beer_crates, (1, 1), 'any', dict(solid=[[0, 0]]),
     'Empties out the back of a bar: three bottle crates (ochre, red on top of it, mint beside), hand '
     'holes and ribs, brown bottles with gold caps standing in two of them.'),
]
FAMILIES = [
    ('osaka-boardwalk-autotile', DB,
     "The canal promenade: dark ironwood planks running east-west, one butt joint a row stepped from row "
     "to row so none line up, screw heads, a steel edge with footlight studs. (Sendai's boardwalk is pale "
     "and runs north-south.)"),
    ('osaka-retro-paving-autotile', SK,
     "Shinsekai's retro tiled paving: an 8px checker of cream and dusty rose, a teal inset where four "
     'tiles meet, a dark red tile border. In place of the brown brick there.'),
]
SPRITES = {key: fn for key, fn, *_ in PIECES}
META = {key: m for key, _fn, _size, _district, m, _desc in PIECES}
for _fam, *_ in FAMILIES:
    for _r in ROLES:
        SPRITES[f'{_fam}_{_r}'] = (lambda r=_r, fam=_fam: ground(fam)(r))


def build():
    built = {}
    for key, fn in SPRITES.items():
        im = fn()
        built[key] = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    return built


def halo(key):
    """DayNight's own rule for a lamp halo."""
    return 'lamp-post' in key or '-lanterns' in key


SCENES = ('station', 'dotonbori', 'shinsekai')


def manifest(built, out):
    """What the rebuild needs to place these, as JSON (only the families in
    PLACED are registered in config.json)."""
    sprites = []
    for key, _fn, (w, h), district, m, desc in PIECES:
        im = built[key]
        assert im.size == (w * 64, h * 64), key
        doors = m.get('door') or []
        solid = m.get('solid', [])
        assert all(dc in solid for dc in doors), key
        assert all(0 <= c < w and 0 <= r < h for c, r in solid + m.get('walk', [])), key
        assert all(isinstance(s['color'], int) and 0 <= s['x'] <= w and 0 <= s['y'] <= h for s in m.get('lit', [])), key
        sprites.append({
            'key': key, 'file': f'gamev2/{SPR}/{key}.png', 'size': [w, h], 'px': list(im.size),
            'anchor': [round(32 / im.width, 6), round(32 / im.height, 6)],
            'door': doors[0] if doors else None, 'doors': doors,
            'solid': solid, 'walk_through': m.get('walk', []),
            'night_halo': halo(key),
            'glow': m.get('lit', []),
            'layer': m.get('layer', 'standing'),
            'district': district, 'description': desc,
        })
    doc = {
        'tool': 'gamev2/tools/generate_osaka_art.py',
        'run': 'cd gamev2 && /Library/Developer/CommandLineTools/usr/bin/python3 tools/generate_osaka_art.py '
               '[--sheet out.png] [--scenes dir] [--manifest out.json]   (any python3 with Pillow; plain python3 here '
               'has none. Imports generate_hokkaido, generate_sapporo_art, generate_kanazawa_art from tools/; '
               '--sheet and --scenes also read existing sprites from assets/sprites/, so run it in the repo)',
        'notes': [
            "Files are in gamev2/assets/sprites/<key>.png. A cell is 64x64px in the file (art is drawn at 32px per "
            "cell and pixel-doubled, as generate_sapporo_art.py does); 'size' is in cells.",
            'Only the families in PLACED (' + ', '.join(PLACED) + ') are registered: spriteMetadata and tileNames, '
            'and a tilePalette slot on first use; nothing else is, and there are no prefabs. To register a '
            'multi-cell sprite follow generate_sapporo_art.register: spriteMetadata {frameCount:1, anchorX: '
            "32/widthPx, anchorY: 32/heightPx} (centre of the top-left cell; that is 'anchor'); 1x1 tiles use "
            '0.5/0.5. The map change should also add the tool to check_generators.py.',
            "'doors' (every door cell; 'door' is the first), 'solid' and 'walk_through' are [col,row] from the "
            "sprite's top-left cell. 'solid' is the suggested footprint (rows above it are roof, sign or mascot "
            "the player walks behind). 'walk_through' lists cells of the sprite's own rows that stay walkable: "
            "under the arch, in Tsutenkaku's archway mouth, under the hanging pufferfish, the pier's gate, the "
            'landing stage. Every door is drawn as a door: glass leaves, or an open doorway with a parted noren '
            'and a stone step. The takoyaki stand and the shooting gallery are counters with no door.',
            "'layer': 'standing' is Y-sorted art for a Collidables-type layer. 'ground' (osaka-boat-landing, the "
            'two osaka-quay-wall pieces) is flat art for a layer under the player, laid over the water tiles.',
            "Night: 'night_halo' is true for the two keys that match DayNight's /lamp-post|-lanterns/ rule "
            '(osaka-neon-lanterns for Dotonbori, osaka-shinsekai-lanterns for Shinsekai): they get the lamp halo '
            "with no further data. 'glow' is each other sprite's lit parts as glow spots in the shape "
            "src/utils/Glows.js reads ({x, y, r, ry?, color, a, flicker?, pulse?}: centre in cells from the "
            "sprite's top-left, radius in cells; 'color' is a NUMBER, 0xRRGGBB in decimal): copy the list into "
            "the sprite's spriteMetadata `glow` when it is registered. The billboard, the arcade marquee, the two "
            "roof signs and the tower's neon band flicker; the mast lamp pulses. All of it was checked only in the "
            'Pillow night previews (previews.night), which ignore ry / flicker / pulse, NOT in the running game.',
            'Season: mid November (the posts are 13-16 Nov 2025): no snow anywhere.',
            'Every sign word is generic or invented: OSAKA, BAKERY, TICKETS, CAFE, BENTO, WHEEL PLAZA, SEAFOOD, '
            'GYOZA, NANIWA (an old name for the city), DASH!, NANIWA DINER, RAMEN, OKONOMI, BOAT, NANIWA MARU, '
            'MINAMI and NAMBA (districts), the tenants on the two sign towers, GAME, OPEN, SHATEKI, SHOGI, '
            'TACHINOMI, GACHA, SHINSEKAI, and kana for crab, takoyaki, ramen, yakitori, kushi-katsu, sauce, '
            'fu-ku. No real brand artwork: the crab is a riveted machine with steel joints, the athlete is a '
            'hurdler in teal and yellow at dusk (not the running man on his blue track), the kushikatsu mascot '
            'is a red oni with a club and a tiger skin (not the scowling chef), the idol is a gold owl painted '
            'as a daruma (neither the imp nor a beckoning cat), the dragon is blue with a pink mane (not the '
            'gold one), the octopus wears a headband (Don Takote\'s is a small red one on a sign), the wheel is '
            'an invented mall\'s, and the tower\'s band reads OSAKA.',
            'Tsutenkaku: osaka-tsutenkaku_0_0 is drawn over generate_tsutenkaku.py\'s own coordinates (512x832, '
            'anchor 0.0625 / 0.0385). To swap it in, point the tsutenkaku prefab in make_prefabs.py at the new '
            'key (colliders unchanged) and retire the placeholder\'s palette slot as a dead entry. Its lattice '
            'is see-through, so what is behind it (paving, a far shop) is visible between the members.',
            'Dotonbori as drawn in the preview, north to south: the wall of fronts (mascot shops with the two '
            'sign towers and the billboard between them, so the skyline steps up and down), a three-row '
            'boardwalk, the rail on its last row (post, span, span ...; a gap at the pier\'s gate), '
            'osaka-quay-wall on the first water row, water, and the south bank\'s boardwalk. The pier stands on '
            'the boardwalk with its bottom row on the rail\'s row; the landing is on the two water rows below it '
            'and the boat is moored west of the landing stage. The fronts\' top rows (mascots) overhang whatever '
            'is north of them, so keep two free rows behind a front or back it onto another building. The '
            'existing canal bridge and the passing boats of the declared waterway are meant to be kept.',
            'Kept clear of the other kits: Sapporo owns the fox neon corner (a billboard over a grid of small '
            'signs), the ramen gate, the covered arcade, a flat crab on an arcade shop sign and a station that '
            'is a clock over a name on a glass grid; Sendai the glass arcade, tanabata and the pale north-south '
            'boardwalk; Kanazawa the lattice fronts and andon posts. Osaka\'s station is a roof, its neon is '
            'stacked tenant floors and blade signs, its mascots are three-dimensional.',
            'Dropped in the second pass: osaka-kushikatsu-front_0_0 (it repeated Shinsekai\'s shop); its place '
            'in Dotonbori is taken by osaka-okonomiyaki-front_0_0.',
        ],
        'sprites': sprites,
        'tile_families': [
            {'family': fam, 'roles': list(ROLES), 'files': f'gamev2/{SPR}/{fam}_<role>.png', 'size': [1, 1],
             'px': [64, 64], 'layer': 'ground', 'district': district, 'description': desc}
            for fam, district, desc in FAMILIES],
        'previews': {
            'sheet': '.agent-queue/shots/osaka_art_sheet.png',
            'scenes': [f'.agent-queue/shots/osaka_art_{n}.png' for n in SCENES],
            'night': [f'.agent-queue/shots/osaka_art_{n}_night.png' for n in SCENES],
        },
    }
    with open(out, 'w') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print('manifest ->', out, f'({len(sprites)} sprites, {len(FAMILIES)} families)')


# ---- previews (not part of the game) --------------------------------------------
# These read sprites that are already in assets/sprites/ (ground tiles, water, the
# player, existing buildings), so --sheet and --scenes only work inside the repo.
GRID = ('corner-nw', 'edge-n', 'corner-ne', 'edge-w', 'center', 'edge-e', 'corner-sw', 'edge-s', 'corner-se')


def spr(name):
    return Image.open(f'{SPR}/{name}.png').convert('RGBA')


def rail_run(xs):
    """The rail pieces for a run of cells: a post at each end and every third cell."""
    xs = list(xs)
    return [(x, 'osaka-canal-rail-post_0_0' if (i % 3 == 0 or i == len(xs) - 1) else 'osaka-canal-rail_0_0')
            for i, x in enumerate(xs)]


class Scene:
    def __init__(self, built, w, h, ground_='grey-brick-autotile_center'):
        self.b, self.w, self.h = built, w, h
        self.im = Image.new('RGBA', (w * 64, h * 64), CLEAR)
        g = self.get(ground_)
        for y in range(h):
            for x in range(w):
                self.im.alpha_composite(g, (x * 64, y * 64))
        self.things = []

    def get(self, name):
        return self.b[name] if name in self.b else spr(name)

    def floor(self, fam, *rects):
        cells = {(x, y) for x0, y0, x1, y1 in rects for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
        for x, y in sorted(cells):
            ns = 'n' if (x, y - 1) not in cells else ('s' if (x, y + 1) not in cells else '')
            ew = 'w' if (x - 1, y) not in cells else ('e' if (x + 1, y) not in cells else '')
            role = 'center' if not (ns or ew) else (f'corner-{ns}{ew}' if ns and ew else f'edge-{ns or ew}')
            self.im.alpha_composite(self.get(f'{fam}_{role}'), (x * 64, y * 64))

    def fill(self, name, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.im.alpha_composite(self.get(name), (x * 64, y * 64))

    def flat(self, name, x, y):
        """Lay a ground-layer piece with its top-left cell at (x, y)."""
        self.im.alpha_composite(self.get(name), (x * 64, y * 64))

    def road(self, y, x0, x1):
        for x in range(x0, x1 + 1):
            self.fill('road-edge-top_0_0', x, y, x, y)
            self.fill('road-div-horizontal_0_0', x, y + 1, x, y + 1)
            self.fill('road-edge-bottom_0_0', x, y + 2, x, y + 2)

    def put(self, name, x, base, over=0):
        """Stand a sprite with its left edge on cell x and its feet on row `base`
        (`over` > 0 draws it after everything on that row: a wall-hung sign)."""
        self.things.append((base, over, x, name))

    def save(self, out):
        halos = []
        for base, _over, x, name in sorted(self.things):
            im = self.get(name)
            top = (base + 1) * 64 - im.height
            self.im.alpha_composite(im, (x * 64, top))
            for s in META.get(name, {}).get('lit', []):
                halos.append((x * 64 + s['x'] * 64, top + s['y'] * 64, s['r'] * 64, s['color'], s['a']))
            if halo(name):                                        # DayNight's own lamp halo, on the top cell
                halos.append((x * 64 + 32, top + 32 - 64 * 0.15, 64 * 1.6, 0xffb366, 1.0))
        self.im.save(out)
        print('scene ->', out, self.im.size)
        night(self.im, halos).save(out[:-4] + '_night.png')


def sheet(built, out):
    """Everything on one sheet at the file's size, doubled: the pieces in rows,
    each ground family as a 3x3 patch, the rail on the quay over the water, the
    rope in a run."""
    keys = [k for k, *_ in PIECES]
    lines, line, w = [], [], 0
    for k in keys:
        if w + built[k].width + 24 > 1720 and line:
            lines.append(line); line, w = [], 0
        line.append(k); w += built[k].width + 24
    lines.append(line)
    H = sum(max(built[k].height for k in r) + 40 for r in lines) + 64 * 3 + 60
    im = Image.new('RGBA', (1760, H), rgb('e9eef6'))
    y = 20
    for r in lines:
        h = max(built[k].height for k in r)
        x = 20
        for k in r:
            im.alpha_composite(built[k], (x, y + h - built[k].height))
            x += built[k].width + 24
        y += h + 40
    x = 20
    for fam, *_ in FAMILIES:
        for i, r in enumerate(GRID):
            im.alpha_composite(built[f'{fam}_{r}'], (x + (i % 3) * 64, y + (i // 3) * 64))
        x += 3 * 64 + 24
    water = spr('pond-autotile_center')                           # the quay: boardwalk, rail, wall, water
    for i, (_x, rail) in enumerate(rail_run(range(7))):
        im.alpha_composite(built['osaka-boardwalk-autotile_edge-s'], (x + i * 64, y))
        im.alpha_composite(water, (x + i * 64, y + 64)); im.alpha_composite(water, (x + i * 64, y + 128))
        im.alpha_composite(built['osaka-quay-wall-drain_0_0' if i == 4 else 'osaka-quay-wall_0_0'], (x + i * 64, y + 64))
        im.alpha_composite(built[rail], (x + i * 64, y))
    x += 7 * 64 + 24
    for i in range(3):
        im.alpha_composite(built['osaka-retro-paving-autotile_center'], (x + i * 64, y + 64))
        im.alpha_composite(built['osaka-queue-rope_0_0'], (x + i * 64, y + 64))
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(out)
    print('sheet ->', out, im.size)


def scenes(built, outdir):
    os.makedirs(outdir, exist_ok=True)
    me = 'james_front_frame_0'
    # Station front: the station and the wheel across a concrete plaza, beside a tower the plan keeps, the road
    s = Scene(built, 25, 14, 'light-concrete-autotile_center')
    s.road(11, 0, 24)
    s.put('highrise-yellow_0_0', 0, 8); s.put('osaka-station-front_0_0', 5, 8); s.put('osaka-wheel-mall_0_0', 17, 8)
    s.put('blue-lamp-post_0_0', 4, 10); s.put('blue-lamp-post_0_0', 15, 10)
    s.put('osaka-menu-board_0_0', 13, 9)
    s.put(me, 9, 9); s.put(me, 10, 10); s.put(me, 3, 10); s.put(me, 19, 9); s.put(me, 12, 13); s.put(me, 7, 9)
    s.save(f'{outdir}/osaka_art_station.png')
    # Dotonbori: the wall of fronts on the north bank beside the discount store that is already there, the
    # boardwalk with its rail, the quay wall, the canal, the pier with its landing and the boat, the south bank
    s = Scene(built, 39, 20)
    s.floor('osaka-boardwalk-autotile', (0, 9, 38, 11), (0, 17, 38, 18))
    s.fill('pond-autotile_center', 0, 12, 38, 16)
    for x in range(39):
        s.flat('osaka-quay-wall-drain_0_0' if x % 7 == 3 else 'osaka-quay-wall_0_0', x, 12)
    x = 0
    for name, w in (('osaka-sign-tower-a_0_0', 3), ('osaka-crab-restaurant_0_0', 4), ('osaka-takoyaki-stand_0_0', 4),
                    ('osaka-sprinter-billboard_0_0', 6), ('osaka-dragon-ramen_0_0', 4), ('osaka-sign-tower-b_0_0', 4),
                    ('osaka-gyoza-izakaya_0_0', 4), ('osaka-okonomiyaki-front_0_0', 3), ('osaka-neon-lanterns_0_0', 1),
                    ('discount-store_0_0', 5)):
        s.put(name, x, 8); x += w
    for x, rail in rail_run(range(0, 20)) + rail_run(range(23, 39)):
        s.put(rail, x, 11)
    s.put('osaka-boat-pier_0_0', 20, 11)
    s.flat('osaka-boat-landing_0_0', 20, 12)
    s.put('osaka-river-boat_0_0', 16, 13)
    s.put('osaka-queue-rope_0_0', 11, 9); s.put('osaka-queue-rope_0_0', 12, 9); s.put('osaka-menu-board_0_0', 27, 9)
    s.put('osaka-menu-board_0_0', 4, 9)
    s.put(me, 1, 9); s.put(me, 5, 9); s.put(me, 8, 10); s.put(me, 14, 9); s.put(me, 16, 11); s.put(me, 19, 9)
    s.put(me, 26, 11); s.put(me, 30, 9); s.put(me, 33, 10); s.put(me, 22, 11); s.put(me, 21, 13); s.put(me, 25, 17)
    s.save(f'{outdir}/osaka_art_dotonbori.png')
    # Shinsekai: Tsutenkaku on its paving at the head of the lantern street, the shops either side, the arch
    s = Scene(built, 27, 19)
    s.floor('osaka-retro-paving-autotile', (0, 9, 26, 18))
    s.put('osaka-tsutenkaku_0_0', 8, 13)
    s.put('osaka-oni-kushikatsu_0_0', 0, 12); s.put('osaka-shogi-parlour_0_0', 4, 12)
    s.put('osaka-retro-arcade_0_0', 16, 12); s.put('osaka-shooting-gallery_0_0', 20, 12); s.put('osaka-tachinomi_0_0', 23, 12)
    s.put('osaka-fugu-sign_0_0', 25, 11, over=1)
    s.put('osaka-shinsekai-lanterns_0_0', 7, 13); s.put('osaka-shinsekai-lanterns_0_0', 16, 14)
    s.put('osaka-gacha-row_0_0', 20, 16); s.put('osaka-gacha-single_0_0', 22, 16); s.put('osaka-beer-crates_0_0', 26, 13)
    s.put('osaka-lucky-idol_0_0', 3, 15); s.put('osaka-fugu-lantern_0_0', 16, 17)
    s.put('osaka-shinsekai-arch_0_0', 9, 17)
    s.put('osaka-shinsekai-lanterns_0_0', 7, 17); s.put('osaka-shinsekai-lanterns_0_0', 15, 17)
    s.put('osaka-menu-board_0_0', 1, 13)
    s.put(me, 11, 13); s.put(me, 12, 12); s.put(me, 2, 14); s.put(me, 5, 13); s.put(me, 18, 14); s.put(me, 24, 13)
    s.put(me, 11, 17); s.put(me, 21, 17); s.put(me, 6, 16); s.put(me, 13, 15); s.put(me, 21, 13); s.put(me, 10, 11)
    s.save(f'{outdir}/osaka_art_shinsekai.png')


def main():
    built = build()
    for key, im in built.items():
        save_png(im, f'{SPR}/{key}.png')
        if 'autotile' not in key:
            print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')
    print(', '.join(f[0] for f in FAMILIES) + f': {len(ROLES)} roles each')
    art_register.register({k: im for k, im in built.items() if art_register.name_of(k) in PLACED},
                          {k: m['lit'] for k, m in META.items() if m.get('lit')})
    cfg = json.load(open('config.json'))
    if any(cfg['game']['lookUp']['sprites'].get(k) != v for k, v in LOOK_UP.items()):
        cfg['game']['lookUp']['sprites'].update(LOOK_UP)
        json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)
    for flag, fn in (('--sheet', sheet), ('--scenes', scenes), ('--manifest', manifest)):
        if flag in sys.argv:
            fn(built, sys.argv[sys.argv.index(flag) + 1])


if __name__ == '__main__':
    main()
