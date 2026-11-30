#!/usr/bin/env python3
"""generate_tower_deck_art.py — Fukuoka Tower's observation deck, and the view
the lift shows on the way up to it (issue #242).

In the manner of tools/generate_pub_art.py, whose frame (the side walls, the
front wall, the light through a door), drawing helpers and register() it
imports: shaded pixel art with a 1px ink outline, drawn at half size (32px a
cell) and pixel-doubled. Nothing is random between runs (every scatter is
seeded) and nothing is lettered, so a re-run is identical on any machine.

THE HOUSE LOOK (#321; docs/generators-and-checks.md). Every colour is a
GuttyKreum sheet's: a colour a helper works out (haze, a lit or shaded edge, a
band of water, one a caller hands in) goes through tint()/settle() to the
nearest of a closed sheet list. Buildings show their roofs from above, glass is
dark with a slanted glare, trees are ragged shaded clumps, the outline is the
pack's navy, and everything is drawn with rectangles, level and upright lines
and points. The `rnd` calls are the view's layout: keep their number and order
(and the length of every sequence rnd.choice picks from), or the night's lit
windows and the panes' glow rows in src/utils/Glows.js move.

ONE VIEW, DRAWN ONCE. The panorama north from the tower is three canvases as
wide as the deck's wall (576px as drawn, 18 cells):
  near     the tower's plaza at the bottom, then the road, Seaside Momochi's
           park, the promenade and the beach, Marizon on its pier, and the
           town either side of the bay. Transparent above its skyline.
  far      Hakata Bay, the islands, the horizon and the day sky in flat bands.
           Opaque.
  lights   the lit pixels of `near` and nothing else: windows, lamps, cars.
The lift's ride (src/ViewRide.js) pans `near` and `far` behind its window as
you rise, each bottom-aligned at the ground and top-aligned at the top, tints
both with the hour's grade (DayNight.GRADES) and draws `lights` over `near`
when that grade has lights. The deck's six panes are the same canvases as the
lift shows them at the top (PANE_BAND: the rows that hold the horizon), so
what you rode up to is what the windows show. The room is `daylight`, graded
by the hour as the street is: the panes are drawn by day, once.

Pictures for the ride (whole images, centred, no tile name; saved pixel-doubled):
  view-lift               640x640 the glass lift from inside: steel walls, the
                          counter's dark panel over the window, the cabin floor
                          (the window is a hole: ViewRide.RIDES.lift.window)
  view-fukuoka-near / -far / -lights
                          the middle 384 columns of the three canvases (the
                          lift comes up in the middle of the deck)

Sprites, all `deck-in-<piece>`:
  floor-a / floor-b       dark carpet tiles
  side-w / side-e         the side walls seen along their length
  wall-front              the front wall's head from inside
  lift-w / lift-e         the two halves of a wide lift sill; doorlight:
                          the cabin's light on the carpet (2x3, flat)
  lift-sill               both posts on one tile; doorlight-single:
                          the cabin's light on one column of carpet (1x3, flat)
  window-1 .. window-6    3x5 a pane of the back wall, floor to ceiling (bump one)
  binoculars              1x2 a coin-operated viewer on its post (bump it)
  compass                 2x1 a plinth with a brass map of what is where (bump it)
  locks                   2x2 the fence the padlocks are left on (bump it)
  bench                   2x1 a bench to look out from
  lift-sign               1x2 the sign by the lift (bump it)
  downlight               1x2 a pendant lamp, over your head

The helpers at the top (sky, water, block, tree, lamp, car, cut, picture,
register_pictures) are plain functions: tools/generate_wheel_art.py draws the
view from the Dotonbori wheel with them.

Run from gamev2/:  python3 tools/generate_tower_deck_art.py [--preview out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames,
the pictures in spriteMetadata alone.
"""
import json
import math
import random
import sys

from PIL import Image

from generate_pub_art import (
    C, INK, VOID, WHITE, CREAM, BRASS, BRASS_HI, BRASS_DK, STEEL, STEEL_HI, STEEL_DK, BLACK, GLOW, GLOW_HI,
    new, rgb, box, mix, bar, post, shadow, wall_side, wall_front, doorlight, register,
)

# ---- the palette of a view: GuttyKreum sheet colours only (docs/generators-and-checks.md) -------
SKY = [rgb(h) for h in '5a86de 7db9fa 8ec2fa 9fcbff acd4ff bbe9ff ecfaff'.split()]
HAZE = rgb('d1e2eb')                                               # what distance fades to
SEA_FAR, SEA, SEA_DEEP, GLINT = rgb('8ec2fa'), rgb('5a86de'), rgb('425faa'), rgb('ecfaff')
SAND, SAND_HI, SAND_DK, WET, SURF = rgb('e3c587'), rgb('f3da98'), rgb('c6aa71'), rgb('be9e8c'), rgb('ecfaff')
GRASS, GRASS_HI, GRASS_DK = rgb('678e57'), rgb('83af6f'), rgb('508582')
PAVE, PAVE_HI, PAVE_DK = rgb('b0b5d7'), rgb('c9cbff'), rgb('99a1ca')
ROAD, ROAD_DK, LINE = rgb('53596d'), rgb('47485d'), rgb('dae2e4')
GLASS, GLASS_HI, GLASS_DK = rgb('4b6396'), rgb('7db9fa'), rgb('2c2d51')
WALLS = [rgb(h) for h in 'bcc7cc e4cecc a2a3bd c6aa71 d7b6ab 94a2a8 c69f96'.split()]
RED, RED_HI, RED_DK = rgb('d16b56'), rgb('f6a583'), rgb('aa4d31')
LIT, LIT_HI, LIT_COOL, LIT_RED = rgb('c6a663'), rgb('f3d890'), rgb('d1e2eb'), rgb('d16b56')
LEAF = [rgb(h) for h in 'b1dfdc 93c297 83af6f 508582 425faa 3c396d'.split()]    # a crown, lit to shaded
SLATE, SLATE_HI, SLATE_DK = rgb('698592'), rgb('94a2a8'), rgb('5b6c79')           # a flat roof seen from above
TILE, TILE_HI, TILE_DK = rgb('d16b56'), rgb('f6a583'), rgb('aa4d31')              # a tiled one
KERB, WALK, PATH, PATH_DK = rgb('bcc7cc'), rgb('dae2e4'), rgb('e4cecc'), rgb('d7b6ab')
BARK, SKIN, HAIR, LEGS = rgb('86624f'), rgb('f6a583'), rgb('4d3326'), rgb('3c396d')
SHADOW = rgb('395050')                                             # a tree's shade on the ground
PAINT = {'red': rgb('e77f6a'), 'blue': rgb('5a86de'), 'yellow': rgb('f3da98'), 'green': rgb('6c8e7f'), 'white': WHITE, 'grey': rgb('a2a3bd')}

# Everything a helper works out (a wall in haze, a wall's lit edge, a band of water) is moved
# to the nearest colour of this closed list, so a view is sheet colours whatever it is asked for.
SETTLE = sorted(set(SKY + WALLS + LEAF + [
    HAZE, SEA_FAR, SEA, SEA_DEEP, GLINT, SAND, SAND_HI, SAND_DK, WET, SURF, GRASS, GRASS_HI, GRASS_DK, PAVE, PAVE_HI, PAVE_DK,
    ROAD, ROAD_DK, LINE, GLASS, GLASS_HI, GLASS_DK, RED, RED_HI, RED_DK, SLATE, SLATE_HI, SLATE_DK, KERB, WALK, PATH, PATH_DK,
    INK, WHITE, STEEL, STEEL_HI, STEEL_DK, BARK, SKIN, HAIR, LEGS, SHADOW] + list(PAINT.values()) + [rgb(h) for h in (
        'b7c3e3 a8afde 8e96d3 adb2c2 949bb2 868da9 8689a6 646e86 656e92 556a96 6883a2 4e75b6 588cc6 539ad7 314b8e 2a3151 '
        'bfd2db a0bbc2 a4b0b5 7994b3 9599bb 8085b1 78768a 3c3f79 444679 d2bab0 c2ac9e b2ad73 e78d7b 904a37 8a3a22 '
        '93c297 6c8e7f 7f9488 506b6b 3f827f 2e4040 a7843b 1f1f3b 0a1627').split()]))
_SETTLED = {}


WATER = [rgb(h) for h in 'ecfaff bbe9ff acd4ff 9fcbff 8ec2fa 7db9fa 588cc6 5a86de 4e75b6 425faa 314b8e 172459'.split()]   # what open water is


def settle(c, among=SETTLE):
    """The colour of `among` nearest to c (the first of the list, on a tie)."""
    key = (tuple(c[:3]), id(among))
    if key not in _SETTLED:
        c = key[0]
        _SETTLED[key] = min(among, key=lambda s: (s[0] - c[0]) ** 2 + (s[1] - c[1]) ** 2 + (s[2] - c[2]) ** 2)
    return _SETTLED[key]


def tint(a, b, t, among=SETTLE):
    """a mixed towards b, settled: the only way a view makes a colour it was not given."""
    return settle(mix(a, b, t), among)


# what the night's grade multiplies the street by (src/DayNight.js GRADES.night): only for the
# preview sheet's night frames, which show what ViewRide will draw. The game reads its own.
NIGHT = (0x74, 0x80, 0xc0)


# ---- helpers a view is drawn with -----------------------------------------------------------
# Rectangles, level and upright lines and single points only: no ellipse, arc, polygon or
# slanted line, which one Pillow does not paint as the next does.

def speck(x, y, seed=0):
    """0..99, the same for the same cell on any machine (generate_sendai_art.speck)."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n ^ (n >> 13)) * 1274126177 % 100 if n >= 0 else (-n ^ (-n >> 13)) * 1274126177 % 100


def oval(d, x0, y0, x1, y1, fill, outline=None, top=False, hi=None, dk=None):
    """The pixels of the ellipse in a box (its upper half only: `top`), by whole numbers;
    `hi` its upper-left rim, `dk` its lower-right third."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    inside = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
              if (2 * x - x0 - x1) ** 2 * h * h + (2 * y - y0 - y1) ** 2 * w * w <= w * w * h * h
              and not (top and 2 * y > y0 + y1)}
    for x, y in sorted(inside):
        rim = any(n not in inside for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        u, v = (2 * x - x0 - x1) * 100 // w, (2 * y - y0 - y1) * 100 // h
        c = fill
        if dk is not None and u + 2 * v > 70:
            c = dk
        if hi is not None and u + 2 * v < -110:
            c = hi
        d.point((x, y), fill=outline if rim and outline is not None else c)
    return inside


def slant(d, x, y, n, fill, dx=1):
    """`n` points from (x, y) going up, one column across (dx) for every row."""
    for i in range(n):
        d.point((x + dx * i, y - i), fill=fill)


def sky(d, w, y0, y1, bands=SKY):
    """The day sky from row y0 down to y1 (the horizon): flat bands, the last the palest,
    each a little shallower than the one above it and joined to it by one dithered row."""
    n = len(bands)
    weights = [n - i * 0.6 for i in range(n)]
    total, y = sum(weights), float(y0)
    for i, (band, wt) in enumerate(zip(bands, weights)):
        nxt = y + (y1 - y0 + 1) * wt / total
        d.rectangle([0, round(y), w - 1, max(round(y), round(nxt) - 1)], fill=band)
        if i:
            for x in range(round(y) % 2, w, 2):
                d.point((x, round(y)), fill=bands[i - 1])
        y = nxt
    d.rectangle([0, round(y) - 1, w - 1, y1], fill=bands[-1])


def cloud(d, x, y, w, fill=WHITE, under=HAZE):
    """A flat-bottomed cloud `w` long with its foot on row y: lit on top, shaded underneath."""
    h = max(3, w // 6)
    d.rectangle([x, y - 1, x + w - 1, y], fill=under)
    for a, b, up in ((0.08, 0.92, 1), (0.2, 0.55, 2), (0.48, 0.84, 2), (0.3, 0.7, 3)):
        top = y - 1 - round(h * up / 3)
        d.rectangle([x + round(w * a), top, x + round(w * b), y - 2], fill=fill)
    for i in range(x + 2, x + w - 2, 2):                             # the underside, broken into the body
        d.point((i, y - 2), fill=under)


def water(d, rnd, w, y0, y1, far=SEA_FAR, near=SEA_DEEP, glints=0.012, x0=0):
    """Open water from the horizon (row y0, pale) down to row y1 (deep): bands, each joined to
    the next by one dithered row, and short glints of light that get longer and fewer as the
    water gets nearer."""
    bands, last = 9, None
    for i in range(bands):
        a, b = y0 + (y1 - y0 + 1) * (i / bands) ** 1.6, y0 + (y1 - y0 + 1) * ((i + 1) / bands) ** 1.6
        tone = tint(far, near, (i / (bands - 1)) ** 0.8, WATER)
        d.rectangle([x0, round(a), x0 + w - 1, max(round(a), round(b) - 1)], fill=tone)
        if last is not None and last != tone:
            for x in range(x0 + round(a) % 2, x0 + w, 2):
                d.point((x, round(a)), fill=last)
        last = tone
    for y in range(y0 + 1, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x0 + w):
            if rnd.random() < glints * (1 - 0.6 * t):
                d.line([x, y, x + 1 + round(t * 5), y], fill=tint(GLINT, far, 0.35 * (1 - t), WATER))


def block(d, dl, rnd, x, foot, w, h, wall, roof=3, pitch=(4, 4), pane=(2, 2), lit=0.45, haze=0.0, ink=True,
          glass=GLASS_DK, lamps=(LIT, LIT, LIT_HI, LIT_COOL)):
    """A building as the town's maps draw one: its front `w` x `h` standing on row
    `foot`, its flat roof seen from above, `roof` rows deep, over that. Windows every
    `pitch`, each `pane` big: dark glass with a glare; `lit` of them are also drawn on
    `dl`, the lights picture (None: no lights). `haze` fades it into the distance.
    Returns the row of its roof's top."""
    wall, glass, glare = tint(wall, HAZE, haze), tint(glass, HAZE, haze), tint(GLASS, HAZE, haze)
    hi, dk, edge = tint(wall, WHITE, 0.45), tint(wall, INK, 0.3), tint(INK, HAZE, haze)
    slate, slate_dk = tint(SLATE, HAZE, haze), tint(SLATE_DK, HAZE, haze)
    top = foot - h + 1
    # the roof: slate inside a coping the colour of the wall's lit edge
    d.rectangle([x, top - roof, x + w - 1, top - 1], fill=slate)
    d.line([x, top - roof, x + w - 1, top - roof], fill=hi)
    if roof >= 3:
        d.line([x, top - 1, x + w - 1, top - 1], fill=hi)
        d.line([x, top - roof, x, top - 1], fill=hi)
        d.line([x + w - 1, top - roof, x + w - 1, top - 1], fill=wall)
    if roof >= 5:                                                    # one you look down on: joints, shade, plant
        d.rectangle([x + 1, top - roof + 1, x + w - 2, top - roof + 1], fill=slate_dk)   # the far parapet's shade
        for jx in range(x + 9, x + w - 3, 9):
            d.line([jx, top - roof + 2, jx, top - 2], fill=slate_dk)
        for i, (px0, pw, ph) in enumerate(((x + 4, max(3, w // 6), max(2, roof // 4)), (x + w - 6 - w // 5, max(3, w // 5), max(2, roof // 3)))):
            py0 = top - roof + 3 + i * max(1, roof // 5)
            d.rectangle([px0 + 1, py0 + 1, px0 + pw, py0 + ph], fill=slate_dk)           # its shade, down and right
            d.rectangle([px0, py0, px0 + pw - 1, py0 + ph - 1], fill=tint(STEEL, HAZE, haze), outline=edge if ink else None)
            d.line([px0 + 1, py0 + 1, px0 + pw - 2, py0 + 1], fill=tint(STEEL_HI, HAZE, haze))
    # the front: lit along its top and its left, shaded down its right and towards the ground
    d.rectangle([x, top, x + w - 1, foot], fill=wall)
    d.line([x, top, x + w - 1, top], fill=dk)                        # the coping's shade
    d.line([x, top + 1, x, foot], fill=hi)
    d.line([x + w - 1, top, x + w - 1, foot], fill=dk)
    if h >= 12:                                                      # where it meets the ground: one dithered row
        for i in range(x + 1 + foot % 2, x + w - 1, 2):
            d.point((i, foot - 1), fill=dk)
        d.line([x + 1, foot, x + w - 2, foot], fill=dk)
    if ink:
        d.rectangle([x, top - roof, x + w - 1, foot], outline=edge)
    px, py = pitch
    pw, ph = pane
    cols = max(1, (w - 3) // px)
    left = x + (w - (cols * px - (px - pw))) // 2
    for wy in range(top + 2, foot - ph, py):
        for i in range(cols):
            wx = left + i * px
            d.rectangle([wx, wy, wx + pw - 1, wy + ph - 1], fill=glass)
            if pw >= 2 and ph >= 2:                                  # the glare, slanted
                slant(d, wx + max(0, pw - ph), wy + ph - 1, min(pw, ph), glare)
            if ph >= 5:
                d.line([wx, wy, wx + pw - 1, wy], fill=tint(INK, HAZE, haze))     # the head's shade
            if dl is not None and rnd.random() < lit:
                dl.rectangle([wx, wy, wx + pw - 1, wy + ph - 1], fill=rnd.choice(lamps))
    return top - roof


def tiled(d, x0, y0, x1, y1, ink=True):
    """A tiled roof seen from above: courses of the pack's terracotta, lit along the
    ridge at its top, shaded at the eave."""
    d.rectangle([x0, y0, x1, y1], fill=TILE)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x - x0 + 2 * (y - y0)) % 4 == 0:
                d.point((x, y), fill=TILE_DK)
    d.line([x0, y0 + 1, x1, y0 + 1], fill=TILE_HI)
    d.line([x0, y1 - 1, x1, y1 - 1], fill=TILE_DK)
    if ink:
        d.rectangle([x0, y0, x1, y1], outline=INK)


def tree(d, x, foot, r, ramp=LEAF, ink=True):
    """A tree with its trunk's foot on (x, foot), `r` the radius of its crown: ragged
    clumps of leaf lit from the upper left and going blue, then purple, underneath."""
    cy = foot - r - max(1, r // 3)
    if r >= 4:
        for row, inset in enumerate((2, 0, 0, 2)[:max(2, r // 3)]):  # its shade
            d.line([x - r + 1 + inset, foot - 1 + row, x + r - 1 - inset, foot - 1 + row], fill=SHADOW)
        t = max(0, r // 6)
        d.rectangle([x - t, cy, x + t, foot], fill=BARK)
    clumps = [(x, cy, r, r)] if r < 6 else [(x - r // 3, cy + r // 4, r * 3 // 4, r * 2 // 3), (x + r // 3, cy + r // 5, r * 3 // 4, r * 2 // 3),
                                           (x, cy - r // 4, r * 3 // 4, r * 3 // 4)]
    crown = {}
    for n, (cx, ccy, rx, ry) in enumerate(clumps):
        for yy in range(ccy - ry - 1, ccy + ry + 2):
            for xx in range(cx - rx - 1, cx + rx + 2):
                dx, dy = (xx - cx) * 1000 // rx, (yy - ccy) * 1000 // ry
                if dx * dx + dy * dy > 1000 * (820 + speck(xx // 2, yy // 2, n) * 3):
                    continue
                t = 500 + dy * 55 // 100 + dx * 30 // 100 + (speck(xx, yy // 2, n + 7) - 50) * 3
                crown[xx, yy] = ramp[max(0, min(len(ramp) - 1, t * len(ramp) // 1000))]
    for (xx, yy), c in sorted(crown.items()):
        rim = ink and any(n not in crown for n in ((xx + 1, yy), (xx - 1, yy), (xx, yy + 1), (xx, yy - 1)))
        d.point((xx, yy), fill=INK if rim else c)


def palm(d, x, foot, h):
    """A palm `h` tall: a leaning trunk and a star of fronds."""
    lean = 1 if h < 12 else 2
    for i in range(h + 1):
        d.point((x + lean * i // h, foot - i), fill=BARK)
    cx, cy = x + lean, foot - h
    for dx, dy, c in ((-1, -1, LEAF[3]), (-2, -1, LEAF[3]), (-3, 0, LEAF[3]), (-4, 1, LEAF[4]), (1, -1, LEAF[2]), (2, -1, LEAF[2]), (3, 0, LEAF[3]),
                      (4, 1, LEAF[4]), (0, -1, LEAF[2]), (0, -2, LEAF[1]), (-1, -3, LEAF[2]), (1, -3, LEAF[2]), (-2, 1, LEAF[4]), (2, 1, LEAF[4]),
                      (-1, 0, LEAF[3]), (1, 0, LEAF[3])):
        d.point((cx + dx, cy + dy), fill=c)
    d.point((cx, cy), fill=LEAF[1])


def lamp(d, dl, x, foot, h, glow=LIT_HI):
    """A street lamp `h` tall; on `dl` its head is lit: the pack's dim gold round a small core."""
    d.line([x, foot, x, foot - h], fill=STEEL_DK)
    d.rectangle([x - 1, foot - h - 1, x + 1, foot - h], fill=STEEL_HI, outline=None)
    if h >= 12:
        d.rectangle([x - 2, foot - h - 3, x + 2, foot - h], fill=STEEL_HI, outline=INK)
        d.point((x, foot), fill=INK)
    if dl is not None:
        r = 1 if h < 12 else 2
        dl.rectangle([x - r, foot - h - r - 1, x + r, foot - h], fill=LIT)
        dl.rectangle([x - r + 1, foot - h - r, x + r - 1, foot - h - 1], fill=glow)
        for dx, dy, a in ((0, -r - 2, 110), (0, 1, 150), (-r - 1, -1, 110), (r + 1, -1, 110), (0, 2, 90), (0, 3, 50)):
            dl.point((x + dx, foot - h + dy), fill=LIT + (a,))


def car(d, dl, x, y, w, body, east=True):
    """A car `w` long seen from above, its roof on row y; headlights (and tail lights) on `dl`."""
    h = max(3, w // 2)
    body = settle(body)
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=body, outline=INK)
    d.rectangle([x + w // 4, y + 1, x + w - 1 - w // 4, y + h - 2], fill=tint(body, WHITE, 0.45))
    d.line([x + w // 4, y + h - 2, x + w - 1 - w // 4, y + h - 2], fill=tint(body, INK, 0.3))
    glass_x = x + w - 1 - w // 4 if east else x + w // 4
    d.line([glass_x, y + 1, glass_x, y + h - 2], fill=GLASS_DK)
    d.point((glass_x, y + 1), fill=GLASS)
    if dl is not None:
        front, back = (x + w, x - 1) if east else (x - 1, x + w)
        for yy in (y + 1, y + h - 2):
            dl.point((front, yy), fill=LIT_HI)
            dl.point((front + (1 if east else -1), yy), fill=LIT + (120,))
            dl.point((back + (1 if east else -1), yy), fill=LIT_RED)


def person(d, x, foot, shirt, s=1):
    """Somebody standing on (x, foot), `s` px to the unit."""
    shirt = settle(shirt)
    d.rectangle([x, foot - 3 * s + 1, x + s, foot], fill=LEGS)
    d.rectangle([x - (s > 1), foot - 6 * s + 1, x + s + (s > 1), foot - 3 * s], fill=shirt)
    if s > 1:
        d.line([x + s + 1, foot - 6 * s + 1, x + s + 1, foot - 3 * s], fill=tint(shirt, INK, 0.3))
    d.rectangle([x, foot - 8 * s + 1, x + s, foot - 6 * s], fill=SKIN)
    d.line([x, foot - 8 * s + 1, x + s, foot - 8 * s + 1], fill=HAIR)


def cut(im, x, w, y=0, h=None):
    """The part of a canvas a window shows: `w` columns from x (and `h` rows from y)."""
    return im.crop((x, y, x + w, y + (im.height - y if h is None else h)))


def picture(key, im):
    """Save a whole picture for a cutscene, pixel-doubled, as assets/sprites/<key>.png."""
    big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    big.save(f'assets/sprites/{key}.png')
    print(f'{key}: {big.width}x{big.height}px')
    return big


def register_pictures(keys):
    """Put cutscene pictures in config.json's spriteMetadata: centred, one frame, and no
    tile name (they are not tiles), as the train's and the plane's cabins are."""
    cfg = json.load(open('config.json'))
    for key in keys:
        cfg['spriteMetadata'][key] = {'frameCount': 1, 'anchorX': 0.5, 'anchorY': 0.5}
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)


def night(im, grade=NIGHT):
    """`im` as the night's grade leaves it: every channel multiplied (the preview only)."""
    r, g, b, a = im.split()
    return Image.merge('RGBA', [ch.point(lambda v, m=m: v * m // 255) for ch, m in zip((r, g, b), grade)] + [a])


def framed(frame, window, layers, hs, pans=None):
    """What a ride shows at height `hs` (0..1): each (picture, as tall as it is) of
    `layers` moved down as ViewRide.pan moves it, behind `frame`, whose hole is
    `window` (x, y, w, h). For the preview sheet."""
    x, y, w, h = window
    out = Image.new('RGBA', frame.size, VOID + (255,))
    for layer in layers:
        moved = round(hs * (layer.height - h))
        top = layer.height - h - moved
        out.alpha_composite(layer.crop(((layer.width - w) // 2, top, (layer.width - w) // 2 + w, top + h)), (x, y))
    out.alpha_composite(frame)
    return out


def sheet(ims, out, width=1600):
    """A contact sheet of images, as register()'s --preview makes of sprites."""
    rows, x, y, rowh = [], 16, 16, 0
    for im in ims:
        if x + im.width + 16 > width and x > 16:
            x, y, rowh = 16, y + rowh + 16, 0
        rows.append((im, x, y))
        x += im.width + 16
        rowh = max(rowh, im.height)
    page = Image.new('RGBA', (max(width, max(im.width for im in ims) + 32), y + rowh + 16), (95, 107, 133, 255))
    for im, x, y in rows:
        page.alpha_composite(im.convert('RGBA'), (x, y))
    page.save(out)
    print('preview ->', out)


# ---- the panorama north from Fukuoka Tower ---------------------------------------------------
PAN_W = 18 * C              # as wide as the deck's wall
NEAR_H, FAR_H = 512, 320    # the two layers; the taller one moves further (ViewRide.pan)
LIFT_WIN = (64, 64, 192, 224)       # the hole in view-lift: x, y, w, h as drawn (doubled: ViewRide.RIDES.lift.window)
LIFT_X = (PAN_W - LIFT_WIN[2]) // 2   # the lift's columns of the panorama: its middle
HORIZON = 84                # far's row where the bay meets the sky
PANE_BAND = 24              # the top row of the 160 a pane shows, of the view from the top
SHORE = 150                 # near's row where the beach meets the water, in the middle
PROM, PARK, ROADS, FORE, PLAZA = 204, 216, 276, 306, 398    # near's rows: promenade, park, road, forecourt, plaza
MARIZON = 262               # the pier's middle column
AXIS = (250, 274)           # the paved way from the tower to the pier


def shore(x):
    """near's top row at column x: the beach's edge, rising either side where the bay's
    shores run away to the west and the east."""
    if x < 132:
        return SHORE - round((132 - x) * 0.34)
    if x > 404:
        return SHORE - round((x - 404) * 0.3)
    return SHORE + round(2 * math.sin(x / 23))


def sail(d, x, y, s):
    """A yacht on row y, `s` its size: the lit sail to the left of the mast, the lee one to the
    right, in rows that narrow upward, on a navy hull line."""
    for i in range(s * 2 - 1):
        row = y - 1 - i
        reach = max(0, (s * 2 - 1 - i) * s // (s * 2))
        if reach:
            d.line([x, row, x + reach - 1, row], fill=HAZE)
        if i >= 2:
            back = max(0, (s * 2 - 1 - i) * (s - 1) // (s * 2))
            if back:
                d.line([x - back, row, x - 1, row], fill=WHITE)
    d.line([x, y - s * 2, x, y - 1], fill=WHITE)
    d.line([x - s, y, x + s, y], fill=INK)


def far_layer():
    rnd = random.Random(2421)
    im, d = new(PAN_W, FAR_H)
    sky(d, PAN_W, 0, HORIZON)
    for x, y, w in ((40, 30, 46), (150, 52, 30), (236, 22, 58), (352, 44, 40), (452, 28, 52), (540, 58, 26), (300, 66, 22), (96, 68, 18)):
        cloud(d, x, y, w)
    # the hills behind the far shore, palest of all
    hill, rim = rgb('b7c3e3'), rgb('bbe9ff')
    for x in range(PAN_W):
        top = max(HORIZON - 4 - round(5 * math.sin(x / 41) + 3 * math.sin(x / 13 + 1) + 2 * math.sin(x / 7)), HORIZON - 12)
        d.line([x, top, x, HORIZON], fill=hill)
        d.point((x, top), fill=rim)
    water(d, rnd, PAN_W, HORIZON + 1, FAR_H - 1)
    # Uminonakamichi, the long spit across the mouth of the bay, and Shikanoshima at its end
    spit, wood, crest = rgb('e4cecc'), rgb('6c8e7f'), rgb('93c297')
    d.rectangle([318, HORIZON - 1, PAN_W - 1, HORIZON + 1], fill=spit)
    d.rectangle([340, HORIZON - 3, PAN_W - 1, HORIZON - 1], fill=wood)
    for x in range(340, PAN_W):
        if speck(x // 2, 0, 3) < 45:
            d.point((x, HORIZON - 3), fill=crest)
    for x in range(268, 336):
        top = HORIZON - round(9 * math.sin((x - 268) / 68 * math.pi) ** 0.8)
        d.line([x, top, x, HORIZON + 1], fill=wood)
        if x < 310 or speck(x // 2, 1, 5) < 50:
            d.line([x, top, x, top + speck(x // 2, 1, 5) // 50], fill=crest)
    d.line([268, HORIZON + 2, 335, HORIZON + 2], fill=rim)
    # Nokonoshima, nearer and greener: lit on its crown and to the west, going blue underneath
    for x in range(62, 196):
        t = (x - 62) / 134
        top = HORIZON + 6 - round(21 * math.sin(t * math.pi) ** 0.7 + 2 * math.sin(x / 9))
        height = HORIZON + 8 - top
        for y in range(top, HORIZON + 8):
            k = (y - top) * 100 // height + (x - 62) * 30 // 134 + (speck(x // 2, y // 2, 9) - 50) // 2
            d.point((x, y), fill=LEAF[2] if k < 22 else GRASS if k < 55 else LEAF[3] if k < 88 else LEAF[4])
        d.point((x, top), fill=LEAF[1] if speck(x, 0, 4) < 50 else LEAF[2])
    d.line([60, HORIZON + 8, 198, HORIZON + 8], fill=spit)
    d.line([58, HORIZON + 9, 200, HORIZON + 9], fill=rim)
    # what is on the water: the island ferry and its wake, a freighter far out, sails
    d.rectangle([318, 112, 339, 116], fill=WHITE, outline=INK)
    d.rectangle([322, 108, 334, 112], fill=WHITE, outline=INK)
    d.line([324, 110, 332, 110], fill=GLASS_DK)
    d.point((326, 110), fill=GLASS)
    d.line([319, 114, 338, 114], fill=HAZE)
    d.line([319, 115, 338, 115], fill=RED)
    d.rectangle([330, 104, 332, 108], fill=RED, outline=INK)
    for i in range(9):
        d.line([340 + i * 4, 117 + i // 3, 343 + i * 4, 117 + i // 3], fill=SURF)
    d.rectangle([420, HORIZON + 3, 440, HORIZON + 5], fill=rgb('c69f96'))
    d.line([420, HORIZON + 5, 440, HORIZON + 5], fill=rgb('8e96d3'))
    d.rectangle([434, HORIZON, 439, HORIZON + 2], fill=rgb('dae2e4'))
    for x, y, s in ((214, 126, 7), (236, 134, 5), (392, 124, 6), (120, 122, 5), (506, 110, 4), (40, 132, 6)):
        sail(d, x, y, s)
    return im


def near_layers():
    """The near layer and its lights: (near, lights)."""
    rnd = random.Random(242)
    im, d = new(PAN_W, NEAR_H)
    li, dl = new(PAN_W, NEAR_H)

    # ---- the ground, from the water's edge down to the tower's foot ----------------------
    for x in range(PAN_W):
        top = shore(x)
        beach = 132 <= x <= 404
        d.line([x, top, x, NEAR_H - 1], fill=SAND if beach else PAVE_DK)
        if beach:
            d.line([x, top, x, top + 1], fill=SURF)
            d.point((x, top + 2), fill=SURF if (x // 3) % 3 else WET)
            d.line([x, top + 3, x, top + 6], fill=WET)
            d.point((x, top + 7), fill=SAND_DK if x % 2 else WET)
        else:                                                        # a sea wall, and the town behind it
            d.point((x, top), fill=WHITE)
            d.line([x, top + 1, x, top + 2], fill=WALK)
            d.point((x, top + 3), fill=INK)
    for _ in range(520):                                             # the sand's grain, and who is on it
        x, y = rnd.randrange(134, 403), rnd.randrange(SHORE + 10, PROM - 2)
        d.point((x, y), fill=rnd.choice((SAND_HI, SAND_HI, SAND_DK)))
    red, blue, yellow, green = PAINT['red'], PAINT['blue'], PAINT['yellow'], PAINT['green']
    for x, y, col in ((170, 176, red), (196, 186, blue), (300, 172, yellow), (322, 190, red),
                      (352, 178, green), (384, 186, yellow), (224, 192, green), (150, 190, yellow)):
        d.rectangle([x - 2, y + 1, x + 4, y + 2], fill=SAND_DK)      # a parasol and its shade
        d.rectangle([x - 3, y - 2, x + 3, y], fill=col, outline=INK)
        d.line([x - 2, y - 3, x + 2, y - 3], fill=INK)
        d.line([x - 2, y - 1, x - 1, y - 1], fill=tint(col, WHITE, 0.5))
        d.point((x + 2, y - 1), fill=tint(col, INK, 0.3))
    for x, y in ((208, 174), (340, 168)):                            # beach volleyball
        d.rectangle([x, y, x + 15, y + 9], outline=SAND_HI)
        d.line([x + 7, y - 2, x + 7, y + 9], fill=WHITE)
        d.point((x + 7, y - 2), fill=INK)
    for i, (x, y) in enumerate(((160, 185), (186, 171), (238, 181), (292, 187), (312, 166), (366, 173), (374, 195), (218, 199), (334, 199), (394, 180))):
        person(d, x, y, (red, blue, WHITE, yellow)[i % 4])
    # two beach houses under the promenade, lit after dark
    for x, wall in ((176, WALLS[1]), (346, WALLS[4])):
        block(d, dl, rnd, x, PROM - 3, 22, 8, wall, roof=4, pitch=(5, 4), pane=(3, 3), lit=1.0, lamps=(LIT, LIT_HI))
        tiled(d, x - 1, PROM - 17, x + 22, PROM - 11)

    # the promenade: a pale walk, palms and lamps along it
    d.rectangle([0, PROM, PAN_W - 1, PARK - 1], fill=WALK)
    d.line([0, PROM, PAN_W - 1, PROM], fill=WHITE)
    d.line([0, PARK - 2, PAN_W - 1, PARK - 2], fill=KERB)
    d.line([0, PARK - 1, PAN_W - 1, PARK - 1], fill=PAVE_DK)
    for x in range(8, PAN_W, 12):
        d.point((x, PROM + 5), fill=PAVE_DK)

    # the park: lawns, the paved way down its middle, paths, trees
    d.rectangle([0, PARK, PAN_W - 1, ROADS - 1], fill=GRASS)
    for _ in range(900):
        x, y = rnd.randrange(PAN_W), rnd.randrange(PARK + 1, ROADS - 1)
        d.line([x, y, x + rnd.randrange(1, 4), y], fill=rnd.choice((GRASS_HI, GRASS_HI, GRASS_DK)))
    for x in range(PAN_W):                                           # a path that wanders across
        y = PARK + 28 + round(9 * math.sin(x / 37) + 4 * math.sin(x / 11))
        d.line([x, y, x, y + 2], fill=PATH)
        d.point((x, y + 3), fill=PATH_DK)
        d.point((x, y + 4), fill=GRASS_DK)

    # the road: kerbs, lanes, a crossing on the tower's axis
    d.rectangle([0, ROADS, PAN_W - 1, FORE - 1], fill=ROAD)
    d.rectangle([0, ROADS, PAN_W - 1, ROADS + 2], fill=KERB)
    d.line([0, ROADS, PAN_W - 1, ROADS], fill=WALK)
    d.line([0, ROADS + 3, PAN_W - 1, ROADS + 3], fill=ROAD_DK)
    d.rectangle([0, FORE - 3, PAN_W - 1, FORE - 1], fill=KERB)
    d.line([0, FORE - 3, PAN_W - 1, FORE - 3], fill=WALK)
    d.line([0, FORE - 4, PAN_W - 1, FORE - 4], fill=ROAD_DK)
    for x in range(0, PAN_W, 14):
        d.line([x, ROADS + 14, x + 6, ROADS + 14], fill=SAND)
    for x in range(AXIS[0] - 4, AXIS[1] + 5, 4):
        d.rectangle([x, ROADS + 5, x + 1, FORE - 6], fill=LINE)

    # the forecourt: paving between the two buildings at the tower's foot, and the plaza itself
    d.rectangle([0, FORE, PAN_W - 1, NEAR_H - 1], fill=PAVE)
    for y in range(FORE + 4, NEAR_H, 16):
        d.line([0, y, PAN_W - 1, y], fill=PAVE_DK)
    for x in range(0, PAN_W, 16):
        d.line([x, FORE, x, NEAR_H - 1], fill=PAVE_DK)
    for _ in range(150):                                             # the plaza's odd pale flags
        x, y = rnd.randrange(0, PAN_W, 16), FORE + 4 + 16 * rnd.randrange((NEAR_H - FORE) // 16)
        d.rectangle([x + 1, y + 1, x + 15, y + 15], fill=rnd.choice((PAVE_HI, PAVE_HI, rgb('a8afde'))))
    # the way from the tower to the pier, through all of it
    d.rectangle([AXIS[0], PARK, AXIS[1], ROADS - 1], fill=PATH)
    d.line([AXIS[0] - 1, PARK, AXIS[0] - 1, ROADS - 1], fill=GRASS_DK)
    d.line([AXIS[1] + 1, PARK, AXIS[1] + 1, ROADS - 1], fill=GRASS_DK)
    for y in range(PARK + 4, ROADS - 2, 8):
        d.line([AXIS[0] + 3, y, AXIS[1] - 3, y], fill=PATH_DK)

    # ---- the far shores: the town to the west, the city and the dome to the east ----------
    # (back rows first; each row's feet a little lower, its blocks a little bigger and clearer)
    def town(x0, x1, rows, top_of, gap=(0, 0)):
        for n, (dy, hs, ws, haze) in enumerate(rows):
            x = x0 + rnd.randrange(0, 4)
            while x < x1:
                w = rnd.randrange(*ws)
                foot = top_of(x + w // 2) + dy + rnd.randrange(0, 3)
                if gap[0] < x + w and x < gap[1]:                    # left clear: something stands here
                    x = gap[1]
                    continue
                block(d, dl, rnd, x, foot, w, rnd.randrange(*hs), rnd.choice(WALLS), roof=rnd.choice((1, 2, 2, 3)),
                      pitch=(3, 3) if n < 2 else (4, 4), pane=(1, 1) if n < 2 else (2, 2), lit=0.4, haze=haze, ink=n >= 2)
                x += w + rnd.randrange(0, 3)

    west = [(6, (5, 11), (5, 9), 0.5), (15, (7, 16), (6, 11), 0.34), (27, (9, 20), (8, 14), 0.18)]
    east = [(6, (6, 14), (5, 9), 0.5), (15, (9, 22), (6, 11), 0.34), (27, (12, 28), (8, 14), 0.2), (42, (14, 30), (10, 17), 0.08)]
    town(0, 122, west, shore)
    town(414, PAN_W, east[:3], shore)
    # the baseball dome: a low silver shell on a drum, a ring of lights under its rim
    dx, dy = 470, shore(470) + 30
    d.rectangle([dx - 33, dy - 4, dx + 33, dy + 8], fill=rgb('adb2c2'), outline=INK)
    d.rectangle([dx - 32, dy + 6, dx + 32, dy + 7], fill=rgb('949bb2'))
    for x in range(dx - 30, dx + 31, 6):
        d.line([x, dy - 2, x, dy + 6], fill=STEEL_DK)
        dl.rectangle([x + 2, dy + 1, x + 3, dy + 3], fill=LIT_COOL)
    shell = oval(d, dx - 36, dy - 25, dx + 36, dy + 15, rgb('bcc7cc'), outline=INK, top=True, hi=rgb('dae2e4'), dk=rgb('a4b0b5'))
    inner = lambda x, y: all(n in shell for n in ((x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    for k in (-24, -12, 0, 12, 24):                                  # its ribs, running up to the crown
        for y in range(dy - 24, dy - 4):
            x = dx + k - round(k * 0.75 * (dy - 5 - y) / 19)
            if inner(x, y):
                d.point((x, y), fill=rgb('949bb2'))
    for x in range(dx - 30, dx - 6, 2):                              # the light along its shoulder
        y = min(yy for xx, yy in shell if xx == x) + 2
        if inner(x, y):
            d.point((x, y), fill=WHITE)
    d.line([dx - 36, dy - 5, dx + 36, dy - 5], fill=INK)
    # the hotel beside it: a tall blue slab with a rounded head, the tallest thing on the shore
    hx, hf = 524, shore(524) + 34
    d.rectangle([hx, hf - 74, hx + 15, hf], fill=SEA_DEEP, outline=INK)
    for y in range(hf - 73, hf):                                     # the sky in its glass, slanted
        for x in range(hx + 1, hx + 15):
            if (x + y) % 14 < 4:
                d.point((x, y), fill=SEA)
    d.line([hx + 1, hf - 73, hx + 1, hf - 1], fill=GLASS_HI)
    d.line([hx + 14, hf - 73, hx + 14, hf - 1], fill=rgb('314b8e'))
    oval(d, hx, hf - 82, hx + 15, hf - 66, SEA, outline=INK, top=True, hi=GLASS_HI)
    for wy in range(hf - 70, hf - 3, 4):
        for wx in range(hx + 4, hx + 13, 3):
            d.point((wx, wy), fill=GLASS_DK)
            if rnd.random() < 0.55:
                dl.point((wx, wy), fill=rnd.choice((LIT, LIT_HI)))
    dl.point((hx + 7, hf - 83), fill=LIT_RED)
    town(404, PAN_W, east[3:], shore, gap=(dx - 40, dx + 40))
    for x in range(dx - 34, dx + 36, 10):                            # the trees round the dome
        tree(d, x, dy + 14 + (x % 3), 3, ink=False)
    for x in range(410, PAN_W, 17):                                  # trees along the sea wall
        tree(d, x, shore(x) + 62 + (x % 5), 4, ink=False)
    town(0, 126, [(52, (14, 26), (12, 18), 0.05)], shore)
    for x in range(6, 130, 19):
        tree(d, x, shore(x) + 70 + (x % 4), 4, ink=False)

    # ---- Marizon: the pier out from the middle of the beach, the hall and the chapel on it --
    mx = MARIZON
    d.rectangle([mx - 6, 126, mx + 6, PROM], fill=PATH_DK, outline=INK)               # the boardwalk
    for y in range(128, PROM, 4):
        d.line([mx - 5, y, mx + 5, y], fill=WET)
    for y in range(132, PROM - 4, 12):
        lamp(d, dl, mx - 7, y + 4, 5)
        lamp(d, dl, mx + 7, y + 4, 5)
    for y in range(100, 131):                                        # the deck it all stands on, its corners cut
        inset = max(0, 106 - y, y - 124) * 5 // 6
        x0, x1 = mx - 31 + inset, mx + 31 - inset
        d.line([x0, y, x1, y], fill=INK if y in (100, 130) else WHITE if y == 101 else PATH_DK if y == 129 else PATH)
        if y == 128:
            for x in range(x0 + 1 + y % 2, x1, 2):
                d.point((x, y), fill=PATH_DK)
        d.point((x0, y), fill=INK)
        d.point((x1, y), fill=INK)
    for x in range(mx - 28, mx + 29, 7):                             # its piles, in the water
        d.line([x, 131, x, 134], fill=rgb('646e86'))
    block(d, dl, rnd, mx - 24, 122, 30, 12, rgb('e4cecc'), roof=6, pitch=(4, 5), pane=(2, 3), lit=0.9, lamps=(LIT, LIT_HI))
    tiled(d, mx - 25, 103, mx + 6, 111)                              # terracotta roofs
    block(d, dl, rnd, mx + 9, 122, 16, 10, rgb('e4cecc'), roof=4, pitch=(4, 4), pane=(2, 3), lit=0.9, lamps=(LIT, LIT_HI))
    tiled(d, mx + 8, 107, mx + 25, 113)
    for y in range(92, 109):                                         # the chapel's spire, lit on the west
        half = (y - 92) * 4 // 16
        d.line([mx + 17 - half, y, mx + 16, y], fill=TILE_HI)
        d.line([mx + 17, y, mx + 17 + half, y], fill=TILE)
        d.point((mx + 17 - half, y), fill=INK)
        d.point((mx + 17 + half, y), fill=INK)
    d.line([mx + 17 - 4, 108, mx + 17 + 4, 108], fill=INK)
    d.line([mx + 17, 88, mx + 17, 92], fill=INK)
    d.line([mx + 15, 90, mx + 19, 90], fill=INK)
    dl.point((mx + 17, 96), fill=LIT_HI)
    for x in (mx - 28, mx - 14, mx, mx + 14, mx + 28):
        lamp(d, dl, x, 129, 5)
    d.rectangle([mx + 32, 114, mx + 46, 118], fill=WHITE, outline=INK)                 # the ferry at its landing
    d.rectangle([mx + 35, 111, mx + 42, 114], fill=WHITE, outline=INK)
    d.line([mx + 33, 117, mx + 45, 117], fill=GLASS)
    dl.line([mx + 36, 112, mx + 41, 112], fill=LIT_HI)

    # ---- along the promenade and through the park ------------------------------------------
    for x in range(10, PAN_W, 26):
        if not AXIS[0] - 8 < x < AXIS[1] + 8:
            palm(d, x, PROM + 3, 11)
    for x in range(23, PAN_W, 26):
        if not AXIS[0] - 8 < x < AXIS[1] + 8:
            lamp(d, dl, x, PROM + 8, 9)
    for x, y, r in ((204, 244, 6), (222, 236, 5), (236, 262, 7), (296, 240, 6), (312, 258, 7), (334, 236, 5), (350, 262, 7), (372, 244, 6),
                    (196, 268, 7), (286, 268, 7), (30, 240, 6), (64, 262, 7), (110, 244, 6), (150, 264, 7), (420, 244, 6), (460, 262, 7),
                    (510, 240, 6), (548, 264, 7), (176, 238, 5), (396, 266, 6)):
        tree(d, x, y, r)
    for y in (PARK + 14, PARK + 38):
        lamp(d, dl, AXIS[0] - 3, y, 11)
        lamp(d, dl, AXIS[1] + 3, y, 11)
    for i, (x, y) in enumerate(((256, 232), (266, 250), (258, 268), (214, 252), (326, 250), (300, 228))):
        person(d, x, y, (red, WHITE, blue)[i % 3])

    # ---- the road's traffic ------------------------------------------------------------------
    for x, col, east_bound in ((200, red, True), (232, WHITE, True), (300, blue, True), (356, yellow, True),
                               (40, WHITE, True), (120, green, True), (470, red, True), (540, WHITE, True)):
        car(d, dl, x, ROADS + 17, 12, col, east=True)
    for x, col in ((214, yellow), (282, WHITE), (330, PAINT['grey']), (372, red), (70, blue), (160, WHITE),
                   (430, green), (500, yellow)):
        car(d, dl, x, ROADS + 6, 12, col, east=False)
    d.rectangle([318, ROADS + 16, 343, ROADS + 23], fill=green, outline=INK)                # a bus
    d.rectangle([321, ROADS + 18, 340, ROADS + 21], fill=WHITE)
    d.line([321, ROADS + 21, 340, ROADS + 21], fill=HAZE)
    d.line([341, ROADS + 18, 341, ROADS + 21], fill=GLASS_DK)
    d.line([318, ROADS + 16, 343, ROADS + 16], fill=INK)

    # ---- the tower's foot: two buildings either side of the forecourt, then the plaza --------
    block(d, dl, rnd, 150, FORE + 78, 86, 46, WALLS[0], roof=26, pitch=(9, 11), pane=(6, 7), lit=0.6)
    block(d, dl, rnd, 292, FORE + 70, 100, 38, WALLS[3], roof=24, pitch=(10, 11), pane=(7, 7), lit=0.6)
    block(d, dl, rnd, 0, FORE + 74, 130, 42, WALLS[2], roof=24, pitch=(9, 11), pane=(6, 7), lit=0.6)
    block(d, dl, rnd, 412, FORE + 80, 164, 48, WALLS[1], roof=24, pitch=(9, 11), pane=(6, 7), lit=0.6)
    for x in (246, 280):                                             # trees up the forecourt
        for y in (FORE + 22, FORE + 50, FORE + 78):
            tree(d, x, y, 8)
    lamp(d, dl, 263, FORE + 40, 16)
    lamp(d, dl, 263, FORE + 82, 18)
    for x, y, r in ((206, 430, 11), (338, 436, 12), (232, 476, 13), (366, 486, 13), (60, 440, 12), (130, 480, 13), (450, 436, 12), (520, 482, 13)):
        tree(d, x, y, r)
    for x, y in ((276, 440), (304, 496), (196, 500), (372, 444)):
        lamp(d, dl, x, y, 26)
    for x, y in ((250, 452), (318, 468)):                            # benches
        box(d, x, y, x + 18, y + 4, BARK)
        d.line([x + 1, y + 1, x + 17, y + 1], fill=WET)
        d.line([x + 2, y + 5, x + 2, y + 7], fill=INK)
        d.line([x + 16, y + 5, x + 16, y + 7], fill=INK)
    for i, (x, y) in enumerate(((262, 470), (290, 452), (300, 486), (226, 504), (346, 506), (270, 506), (212, 456))):
        person(d, x, y, (red, WHITE, blue, yellow)[i % 4], s=2)
    return im, li


# ---- the lift ----------------------------------------------------------------------------------
CAB, CAB_HI, CAB_MID, CAB_DK = rgb('565c7a'), rgb('8085b1'), rgb('636b8e'), rgb('3a3b54')
CEILING, RUBBER, STUD = rgb('2f3551'), rgb('39374c'), rgb('565c7a')
PANEL = rgb('080d16')
LIFT_PANEL = (100, 18, 120, 32)     # the counter's panel: x, y, w, h as drawn (doubled: ViewRide.RIDES.lift.panel)
ROUND = (5, 3, 2, 1, 1)             # how far each of the cabin's first and last five rows is cut back: its corners


def knob(d, x, y, fill):
    """A round button or eyepiece, 7x7 with its top-left at (x, y): rimmed in ink, one point of light."""
    d.rectangle([x + 1, y, x + 5, y + 6], fill=INK)
    d.rectangle([x, y + 1, x + 6, y + 5], fill=INK)
    d.rectangle([x + 2, y + 1, x + 4, y + 5], fill=fill)
    d.rectangle([x + 1, y + 2, x + 5, y + 4], fill=fill)
    d.point((x + 2, y + 2), fill=WHITE)


def lift_frame():
    """The lift from inside, 320x320: you stand facing the glass."""
    im, d = new(320, 320)
    wx, wy, ww, wh = LIFT_WIN
    d.rectangle([0, 0, 319, 319], fill=CAB_DK, outline=INK)
    # the ceiling, with its two lamps
    d.rectangle([1, 1, 318, 12], fill=CEILING)
    d.line([10, 12, 309, 12], fill=INK)
    for x in (70, 236):
        d.rectangle([x, 4, x + 13, 9], fill=GLOW, outline=INK)
        d.rectangle([x + 4, 6, x + 9, 7], fill=GLOW_HI)
        d.line([x + 2, 10, x + 11, 10], fill=GLOW)
    # the walls either side of the glass: brushed steel panels, shaded away from the window
    for x0, x1 in ((6, wx - 8), (wx + ww + 7, 313)):
        d.rectangle([x0, 14, x1, 292], fill=CAB)
        for x in range(x0 + 3, x1 - 2, 3):
            d.line([x, 16, x, 290], fill=CAB_HI if (x // 3) % 4 == 0 else CAB_MID)
        d.rectangle([x1 - 6, 15, x1 - 1, 291], fill=CAB_DK)
        for y in range(15, 292, 2):
            d.point((x1 - 7, y), fill=CAB_DK)
        for y in (104, 200):
            d.line([x0, y, x1, y], fill=CAB_DK)
            d.line([x0, y + 1, x1, y + 1], fill=CAB_HI)
        d.rectangle([x0, 14, x1, 292], outline=INK)
    # the buttons, on the right wall; a notice on the left
    box(d, 276, 136, 298, 196, CEILING)
    for i, y in enumerate(range(142, 190, 9)):
        knob(d, 280, y, GLOW if i == 0 else STEEL)
        knob(d, 289, y, STEEL)
    box(d, 20, 136, 44, 168, CREAM)
    for y in range(141, 164):                                        # the tower, on the notice
        half = (y - 141) * 5 // 22
        d.line([32 - half, y, 31, y], fill=GLASS_HI)
        d.line([32, y, 32 + half, y], fill=GLASS)
        d.point((32 - half, y), fill=INK)
        d.point((32 + half, y), fill=INK)
    d.line([27, 163, 37, 163], fill=INK)
    d.line([32, 137, 32, 140], fill=RED)
    # above the glass: the head of the wall, and the counter's panel
    d.rectangle([wx - 8, 14, wx + ww + 7, wy - 8], fill=CAB)
    d.line([wx - 7, 15, wx + ww + 6, 15], fill=CAB_HI)
    d.rectangle([wx - 8, 14, wx + ww + 7, wy - 8], outline=INK)
    px, py, pw, ph = LIFT_PANEL
    bar(d, px - 4, py - 4, px + pw + 3, py + ph + 3, STEEL, STEEL_HI, STEEL_DK)
    box(d, px, py, px + pw - 1, py + ph - 1, PANEL)
    # the window's steel frame, and the glass: a hole
    bar(d, wx - 8, wy - 8, wx + ww + 7, wy + wh + 7, STEEL, STEEL_HI, STEEL_DK)
    d.rectangle([wx - 2, wy - 2, wx + ww + 1, wy + wh + 1], fill=STEEL_DK, outline=INK)
    im.paste((0, 0, 0, 0), (wx, wy, wx + ww, wy + wh))
    for x in (wx + ww // 3, wx + 2 * ww // 3):                       # two glazing bars
        d.rectangle([x - 1, wy, x + 1, wy + wh - 1], fill=STEEL_DK)
        d.line([x - 1, wy, x - 1, wy + wh - 1], fill=STEEL)
    for x0, y0, n in ((wx + 14, wy + 6, 30), (wx + 22, wy + 6, 18), (wx + 150, wy + 40, 26)):   # light on the glass
        for i in range(n):
            d.point((x0 + i // 2, y0 + i), fill=WHITE + (46,))
    # the handrail across it
    for x in (wx + 10, wx + ww - 14):
        box(d, x, wy + wh - 52, x + 3, wy + wh - 40, STEEL_DK)
    bar(d, wx - 2, wy + wh - 58, wx + ww + 1, wy + wh - 52, BRASS, BRASS_HI, BRASS_DK)
    # the floor: dark rubber, studded, a lit strip along the sill
    d.rectangle([4, 293, 315, 315], fill=RUBBER)
    d.line([4, 293, 315, 293], fill=INK)
    d.rectangle([wx - 8, 294, wx + ww + 7, 296], fill=STEEL_HI)
    for y in range(300, 315, 5):
        for x in range(10 + (y % 2) * 3, 312, 7):
            d.point((x, y), fill=STUD)
    # the cabin's rounded corners: the first and last rows cut back, an ink point at each cut
    for i, r in enumerate(ROUND):
        for y in (i, 319 - i):
            im.paste((0, 0, 0, 0), (0, y, r, y + 1))
            im.paste((0, 0, 0, 0), (320 - r, y, 320, y + 1))
            d.point((r, y), fill=INK)
            d.point((319 - r, y), fill=INK)
    return im


# ---- the deck's own pieces -----------------------------------------------------------------------
CARPET, CARPET_ALT, CARPET_HI, CARPET_DK = rgb('3a3b54'), rgb('39374c'), rgb('50577a'), rgb('2c2d51')
DECK = {'head': rgb('50577a'), 'head_hi': rgb('8085b1'), 'head_dk': rgb('3a3b54'), 'face': rgb('656e92'), 'face_hi': rgb('868da9'),
        'face_dk': rgb('50577a'), 'trim': STEEL, 'post': STEEL, 'post_hi': STEEL_HI, 'post_dk': STEEL_DK, 'sill': STEEL_DK}
GRILLE = rgb('47485d')
VIEWER, VIEWER_HI, VIEWER_DK = rgb('4e75b6'), rgb('8ec2fa'), rgb('314b8e')
PLINTH, PLINTH_HI, PLINTH_DK = rgb('636b8e'), rgb('99a1ca'), rgb('47485d')
MESH, MESH_HI = rgb('47485d'), rgb('646e86')
CUSHION, CUSHION_HI, CUSHION_DK, CUSHION_SEAM = rgb('3f827f'), rgb('6c8e7f'), rgb('395050'), rgb('2e4040')
SIGN, SIGN_HI = rgb('2e2f54'), rgb('444679')
CAN, CAN_HI = rgb('2a2636'), rgb('47485d')
# a padlock's colour, and the colour of its shade and its shackle
LOCK_DK = {RED: rgb('8a3a22'), rgb('e78d7b'): rgb('aa4d31'), rgb('bb6479'): rgb('83374f'), BRASS: BRASS_DK, BRASS_HI: BRASS,
           STEEL_HI: STEEL_DK, BRASS_DK: rgb('86624f')}


def foot_plate(d, x0, y0, x1):
    """The round foot a post stands on, seen from above, seven rows from y0 across x0..x1:
    steel rimmed in ink, lit along its far edge."""
    for i, inset in enumerate((3, 1, 0, 0, 0, 1, 3)):
        y, a, b = y0 + i, x0 + inset, x1 - inset
        d.line([a, y, b, y], fill=INK if i in (0, 6) else STEEL if i == 1 else STEEL_DK)
        d.point((a, y), fill=INK)
        d.point((b, y), fill=INK)


def carpet(alt):
    """A carpet tile: flecked, a seam along two of its edges."""
    def draw():
        rnd = random.Random(7 + alt)
        im, d = new(C, C)
        d.rectangle([0, 0, 31, 31], fill=CARPET_ALT if alt else CARPET)
        for _ in range(46):
            x, y = rnd.randrange(32), rnd.randrange(32)
            d.point((x, y), fill=rnd.choice((CARPET_HI, CARPET_DK, CARPET_DK)))
        d.line([0, 31, 31, 31], fill=CARPET_DK)
        d.line([31, 0, 31, 31], fill=CARPET_DK)
        return im
    return draw


def lift_sill(posts):
    """A tile of the open lift: its steel sill, lit cabin floor and one or both door posts."""
    def draw():
        im, d = new(C, C)
        for y0, y1, fill in ((0, 17, STEEL_HI), (18, 26, rgb('ecfaff')), (27, 31, WHITE)):   # the cabin's floor, lit
            d.rectangle([0, y0, 31, y1], fill=fill)
            if y0:
                for x in range(y0 % 2, 32, 2):
                    d.point((x, y0), fill=STEEL_HI if y0 == 18 else rgb('ecfaff'))
        for x in range(3, 32, 6):
            for y in range(15, 32, 5):
                d.point((x + (y % 2) * 3, y), fill=STEEL)
        bar(d, -1, 0, 32, 9, STEEL, STEEL_HI, STEEL_DK)             # the sill, grooved for the doors
        d.line([0, 4, 31, 4], fill=STEEL_DK)
        d.line([0, 6, 31, 6], fill=INK)
        for x0 in posts:
            post(d, x0, -1, x0 + 5, 32, DECK['post'], DECK['post_hi'], DECK['post_dk'])
            d.rectangle([x0 + 1, 12, x0 + 4, 14], fill=GLOW)             # its light curtain
            d.rectangle([x0 + 2, 13, x0 + 3, 13], fill=GLOW_HI)
        return im
    return draw


def pane(n, view):
    """Pane `n` (1..6) of the back wall, 3x5: its 96 columns of the view from the top,
    between mullions, on a low steel sill."""
    def draw():
        im, d = new(3 * C, 5 * C)
        im.paste(cut(view, (n - 1) * 3 * C, 3 * C), (0, 0))
        for x0, y0, length in ((18, 8, 44), (26, 8, 26), (70, 30, 36)) if n % 2 else ((58, 12, 40), (12, 40, 24)):
            for i in range(length):                                 # light on the glass
                x, y = x0 + i // 2, y0 + i
                im.putpixel((x, y), tint(im.getpixel((x, y))[:3], WHITE, 0.3) + (255,))
        d.rectangle([0, 0, 95, 5], fill=DECK['head'])               # the head of the wall
        d.line([0, 1, 95, 1], fill=DECK['head_hi'])
        d.line([0, 4, 95, 4], fill=DECK['head_dk'])
        d.line([0, 5, 95, 5], fill=INK)
        d.rectangle([0, 148, 95, 159], fill=STEEL_DK)               # the sill
        d.line([0, 148, 95, 148], fill=INK)
        d.line([0, 150, 95, 150], fill=STEEL)
        d.line([0, 159, 95, 159], fill=INK)
        for x in range(6, 96, 12):
            d.line([x, 153, x + 5, 153], fill=GRILLE)               # the heating grille in it
            d.line([x, 156, x + 5, 156], fill=GRILLE)
        for x0 in (0, 93):                                          # half a mullion each side
            d.rectangle([x0, 6, x0 + 2, 147], fill=STEEL)
            d.line([x0 + (2 if x0 == 0 else 0), 6, x0 + (2 if x0 == 0 else 0), 147], fill=INK)
            d.line([x0 + (0 if x0 == 0 else 2), 6, x0 + (0 if x0 == 0 else 2), 147], fill=STEEL_HI if x0 else STEEL_DK)
        bar(d, 2, 118, 93, 121, STEEL, STEEL_HI, STEEL_DK)          # a rail to lean on
        return im
    return draw


def binoculars():
    """A coin-operated viewer, 1x2: you see its back; it looks out of the window."""
    im, d = new(C, 2 * C)
    shadow(d, 7, 55, 25, 61)
    foot_plate(d, 8, 53, 23)                                        # the foot plate
    post(d, 13, 30, 18, 55, STEEL, STEEL_HI, STEEL_DK)
    box(d, 11, 38, 20, 46, BRASS)                                   # the coin box
    d.line([14, 41, 17, 41], fill=INK)
    d.point((12, 39), fill=BRASS_HI)
    d.line([12, 45, 19, 45], fill=BRASS_DK)
    # the head: lit along its top and left, shaded underneath and down its right, its corners cut
    d.rectangle([6, 14, 25, 31], fill=VIEWER, outline=INK)
    d.rectangle([5, 15, 26, 30], outline=INK)
    d.rectangle([6, 15, 25, 30], fill=VIEWER)
    d.line([7, 15, 24, 15], fill=VIEWER_HI)
    d.line([6, 16, 6, 28], fill=VIEWER_HI)
    d.rectangle([7, 29, 25, 30], fill=VIEWER_DK)
    d.line([25, 16, 25, 30], fill=VIEWER_DK)
    for x in range(8, 25, 2):
        d.point((x, 28), fill=VIEWER_DK)
    for x in (8, 18):                                               # the eyepieces, towards you
        knob(d, x, 20, BLACK)
    d.rectangle([14, 10, 17, 14], fill=STEEL, outline=INK)          # the sight on top
    d.line([15, 11, 15, 13], fill=STEEL_HI)
    return im


def compass():
    """A plinth with a brass map of the bay let into its top, 2x1."""
    im, d = new(2 * C, C)
    shadow(d, 3, 26, 61, 31)
    box(d, 4, 16, 59, 28, PLINTH)                                   # the plinth's front
    for x in range(5 + 25 % 2, 59, 2):
        d.point((x, 25), fill=PLINTH_DK)
    d.line([5, 26, 58, 26], fill=PLINTH_DK)
    d.line([5, 27, 58, 27], fill=PLINTH_DK)
    for y in range(3, 17):                                          # its top, seen from above
        inset = (16 - y) * 4 // 13
        a, b = 4 + inset, 59 - inset
        d.line([a, y, b, y], fill=INK if y == 3 else WHITE if y == 4 else PLINTH_HI)
        d.point((a, y), fill=INK)
        d.point((b, y), fill=INK)
    d.line([4, 16, 59, 16], fill=INK)
    oval(d, 13, 4, 50, 15, BRASS, outline=INK, hi=BRASS_HI, dk=BRASS_DK)
    d.line([31, 6, 31, 13], fill=BRASS_DK)
    d.line([16, 9, 47, 9], fill=BRASS_DK)
    for y, half in ((5, 0), (6, 1), (7, 1), (8, 2)):                # north
        d.line([31 - half, y, 31 + half, y], fill=RED)
    d.point((31, 9), fill=INK)
    for x, y in ((21, 7), (40, 7), (24, 12), (39, 12), (44, 10)):
        d.point((x, y), fill=BRASS_DK)
    return im


def locks():
    """The lovers' fence, 2x2: a heart of padlocks on a mesh between two posts."""
    rnd = random.Random(11)
    im, d = new(2 * C, 2 * C)
    shadow(d, 3, 56, 61, 62)
    box(d, 6, 12, 57, 52, MESH)                                     # the mesh
    for x in range(10, 56, 4):
        d.line([x, 13, x, 51], fill=MESH_HI)
    for y in range(16, 52, 4):
        d.line([7, y, 56, y], fill=MESH_HI)
    heart, rest = [RED, RED, rgb('e78d7b'), rgb('bb6479')], [BRASS, BRASS_HI, STEEL_HI, BRASS_DK]
    for y in range(15, 50, 3):                                      # the heart, in locks
        for x in range(9, 55, 3):
            u, v = (x - 31.5) / 17, (30 - y) / 15 + 0.2
            inside = (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0
            if inside or rnd.random() < 0.22:
                col = rnd.choice(heart if inside else rest)
                d.rectangle([x, y, x + 1, y + 1], fill=col)
                d.point((x + 1, y + 1), fill=LOCK_DK[col])
                d.point((x, y - 1), fill=LOCK_DK[col])
    for x in (2, 56):
        post(d, x, 6, x + 5, 59, STEEL, STEEL_HI, STEEL_DK)
        d.rectangle([x - 1, 4, x + 6, 7], fill=STEEL_HI, outline=INK)
    bar(d, 6, 10, 57, 13, STEEL, STEEL_HI, STEEL_DK)
    return im


def bench():
    """A backless bench, 2x1: upholstered, on steel legs."""
    im, d = new(2 * C, C)
    shadow(d, 4, 25, 60, 31)
    for x in (9, 51):
        box(d, x, 20, x + 3, 28, STEEL_DK)
    box(d, 4, 15, 59, 22, CUSHION_DK)                               # the cushion's front
    d.line([5, 21, 58, 21], fill=CUSHION_SEAM)
    for y in range(5, 16):                                          # its top, seen from above
        inset = 3 * (15 - y) // 10
        a, b = 4 + inset, 59 - inset
        d.line([a, y, b, y], fill=INK if y in (5, 15) else CUSHION_HI if y == 7 else CUSHION)
        d.point((a, y), fill=INK)
        d.point((b, y), fill=INK)
    for x in range(6 + 14 % 2, 58, 2):
        d.point((x, 14), fill=CUSHION_DK)
    for x in (22, 41):
        d.line([x, 6, x, 14], fill=CUSHION_SEAM)
        d.line([x, 16, x, 21], fill=CUSHION_SEAM)
    return im


def lift_sign():
    """The sign that stands by the lift, 1x2: up and down, and the tower."""
    im, d = new(C, 2 * C)
    shadow(d, 8, 56, 24, 61)
    foot_plate(d, 9, 54, 22)
    post(d, 14, 34, 17, 55, STEEL, STEEL_HI, STEEL_DK)
    box(d, 4, 8, 27, 36, SIGN)
    d.rectangle([5, 9, 26, 10], fill=SIGN_HI)
    for i in range(9):                                              # up, and down
        half = i * 5 // 8
        d.line([11 - half, 13 + i, 11 + half, 13 + i], fill=BRASS)
        d.line([11 - half, 32 - i, 11 + half, 32 - i], fill=WHITE)
    for y in range(12, 33):                                         # the tower
        half = (y - 12) * 3 // 20
        d.line([22 - half, y, 22 + half, y], fill=GLASS_HI)
        d.point((22 + half, y), fill=GLASS)
    d.line([22, 9, 22, 11], fill=RED)
    return im


def downlight():
    """A pendant lamp, 1x2: hung from the ceiling, over your head."""
    im, d = new(C, 2 * C)
    d.line([15, 0, 15, 30], fill=BLACK)
    d.line([16, 0, 16, 30], fill=CAN_HI)
    d.rectangle([11, 30, 20, 43], fill=CAN, outline=INK)            # the can
    d.line([12, 31, 12, 42], fill=CAN_HI)
    d.rectangle([10, 43, 21, 45], fill=STEEL_DK, outline=INK)
    d.rectangle([12, 46, 19, 49], fill=GLOW)                        # the light under it
    d.rectangle([11, 46, 20, 48], fill=GLOW)
    d.rectangle([14, 46, 17, 47], fill=GLOW_HI)
    return im


def panorama():
    """(near, far, lights) and the view from the top that the panes are cut from."""
    near, lights = near_layers()
    far = far_layer()
    top = Image.new('RGBA', (PAN_W, 5 * C))
    top.alpha_composite(cut(far, 0, PAN_W, PANE_BAND, 5 * C))
    top.alpha_composite(cut(near, 0, PAN_W, PANE_BAND, 5 * C))
    return near, far, lights, top


def sprites(view):
    p = 'deck-in-'
    out = {
        p + 'floor-a': carpet(0), p + 'floor-b': carpet(1),
        p + 'side-w': wall_side(DECK, 'w'), p + 'side-e': wall_side(DECK, 'e'),
        p + 'wall-front': wall_front(DECK),
        p + 'lift-w': lift_sill((0,)), p + 'lift-e': lift_sill((26,)),
        p + 'lift-sill': lift_sill((0, 26)),
        p + 'doorlight': doorlight, p + 'doorlight-single': lambda: doorlight(1),
        p + 'binoculars': binoculars, p + 'compass': compass, p + 'locks': locks, p + 'bench': bench,
        p + 'lift-sign': lift_sign, p + 'downlight': downlight,
    }
    for n in range(1, 7):
        out[f'{p}window-{n}'] = pane(n, view)
    return out


# The pendant lamps are Tops under four rows tall: lifted in front of whatever taller
# thing stands behind them. The light out of the lift lies on the carpet.
DEPTH_BIAS = {'deck-in-downlight': 10, 'deck-in-doorlight': -40, 'deck-in-doorlight-single': -40}


def main(argv):
    near, far, lights, top = panorama()
    register(sprites(top), DEPTH_BIAS)
    frame = lift_frame()
    pictures = {'view-lift': frame}
    for name, layer in (('near', near), ('far', far), ('lights', lights)):
        pictures[f'view-fukuoka-{name}'] = cut(layer, LIFT_X, LIFT_WIN[2])
    for key, im in pictures.items():
        picture(key, im)
    register_pictures(pictures)

    if '--preview' in argv:
        # the ride as ViewRide draws it, at the foot, half way and the top, by day and by night;
        # then the wall of panes, the canvases, and the pieces
        day = [pictures['view-fukuoka-far'], pictures['view-fukuoka-near']]
        dark = [night(pictures['view-fukuoka-far']), night(pictures['view-fukuoka-near']), pictures['view-fukuoka-lights']]
        ims = [framed(frame, LIFT_WIN, layers, h) for layers in (day, dark) for h in (0, 0.5, 1)]
        wall = Image.new('RGBA', (PAN_W, 5 * C))
        built = {name: fn() for name, fn in sprites(top).items()}
        for n in range(1, 7):
            wall.alpha_composite(built[f'deck-in-window-{n}'], ((n - 1) * 3 * C, 0))
        glow = night(wall)
        glow.alpha_composite(cut(lights, 0, PAN_W, PANE_BAND, 5 * C))
        ims += [wall, glow, near, far, lights]
        ims += [im.resize((im.width * 2, im.height * 2), Image.NEAREST) for name, im in built.items() if 'window' not in name]
        sheet(ims, argv[argv.index('--preview') + 1], width=2000)


if __name__ == '__main__':
    main(sys.argv)
