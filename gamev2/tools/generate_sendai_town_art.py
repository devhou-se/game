#!/usr/bin/env python3
"""generate_sendai_town_art.py — Sendai's own town pieces, drawn ahead of its rebuild (issue #219).

tools/generate_sendai_art.py gave Sendai its landmarks (the Masamune statue,
Zuihoden, the kiln, the bay's islets). Everything between them is shared kit:
the station is a townhouse, the centre is the standard road cross, and the
samurai quarter is the machiya, townhouses, earthen wall and gate that other
towns use too. These are the pieces the rebuild replaces that kit with, in the
style of generate_sapporo_art.py / generate_kanazawa_art.py: shaded pixel art
in the GuttyKreum palette, drawn at 32px per cell and pixel-doubled, lit from
the west, a 1px ink outline; the Samurai quarter is in the house look, lit
from the upper left (#333). Late October: autumn colour, no snow.

Sendai's look is the Date clan's: BLACK LACQUER AND GOLD under verdigris copper
and thatch, on cut grey stone. Nothing here is Kanazawa's white plaster, ochre
earth, straw mats or dark-red lattice.

The station front, the deck, the arcade's gate, roof and two shops and the
tanabata poles are redrawn in the house look (#336, part of #288): the
GuttyKreum sheets' own colours only (their SA_ palette), rectangles and
pixels, dark glass with a slanted glare where they were lit yellow (their
glow spots light them at night), roofs seen from above on the station and
the shops, ground shade laid after the outline.

Station front
  sendai-station-front_0_0     9x5  the long pale-tile station under flat roofs
                                    seen from above: arched windows, a
                                    stained-glass window over the doors (the
                                    meeting spot), the deck's rail along it
  sendai-deck-span_0_0         3x3  the elevated pedestrian deck, east-west: its
                                    rail at the station's, a pier, shadow under
  sendai-deck-span-v_0_0       1x3  the deck running north-south (a spur)
  sendai-deck-end-e/-w/-s_0_0  1x3  its ends, the rail returned over a pier
  sendai-deck-stair-e/-w_0_0   3x3  the stair down, seen from its side
  sendai-tanabata-a_0_0        1x3  a bamboo pole with one great kusudama and
  sendai-tanabata-b_0_0        3x3  its paper streamers; a pair on a cross pole
Downtown / Jozenji-dori
  sendai-zelkova-a/-b_0_0      3x4  keyaki in autumn gold, the avenue's trees
                                    (a broad one and a narrower, redder one)
  sendai-jozenji-statue_0_0    2x3  a bronze dancer on a block, for the median
  sendai-gyutan_0_0            4x4  a beef-tongue grill: charred timber, coals
                                    in the window, a flue with smoke
  sendai-zunda_0_0             3x3  a zunda sweet shop in sage green
  sendai-izakaya_0_0           3x4  an alley izakaya: lanterns, a long noren
  sendai-midrise_0_0           4x6  a pale-tile store, in place of the shared towers
  sendai-arcade-gate_0_0       4x5  the covered street's mouth: a tall portal
                                    under the gable of a pitched glass roof
  sendai-arcade-roof_0_0       4x4  a length of that roof, its glass see-through
  sendai-kokeshi-shop_0_0      3x3  the arcade's shops: kokeshi dolls, and
  sendai-sasakama-shop_0_0     3x3  bamboo-leaf fish cakes toasting
Samurai quarter
  sendai-samurai-gate_0_0      4x3  a residence gate: black lacquer, gold
                                    fittings, a copper hip roof seen from above,
                                    an invented mon
  sendai-board-fence*_0_0           black board-and-batten fence on cut stone:
                                    straight and -wicket (1x2); -corner-e,
                                    -corner-w, -v, -end (1x3: a north-south
                                    run is seen end-on)
  sendai-samurai-house-a_0_0   5x4  a thatched house, an engawa and paper screens
  sendai-samurai-house-b_0_0   4x4  a smaller one, a shingle pent roof over
                                    its engawa
  sendai-samurai-store_0_0     3x3  a thatched outbuilding, firewood under its eave
  sendai-well_0_0              1x2  a roofed stone well
  sendai-propped-pine_0_0      3x3  an old pine, its long limb on props
  sendai-kabuto-stand_0_0      2x3  armour on its chest before a gold screen:
                                    the crescent-moon helmet (the hero prop)
  sendai-andon-lamp-post_0_0   1x2  the quarter's lamp (it gets the lamp halo)
  sendai-stepping-stone-a/-b/-c 1x1 stones to lay on the lane's gravel
Distillery yard
  sendai-distillery-warehouse_0_0 6x4  a red-brick still house; a copper pot
                                    still through its arched window, its own door
  sendai-cask-rack_0_0         3x2  five casks end-on, stacked on chocks
  sendai-red-maple_0_0         3x4  a big maple in deep red
  sendai-yamadera_0_0          6x6  the hill behind, a backdrop: a wooded
                                    mountain, two crags, a red hall, a lookout
Matsushima bay (land side)
  sendai-godaido_0_0           4x4  Godaido hall on its rock islet, a stone quay
  sendai-red-bridge_0_0        2x1  its vermilion bridge (flat, walked on)
  sendai-red-bridge-head_0_0   1x1  the bridge's first cell, with newel posts
  sendai-cruise-booth_0_0      3x3  the bay cruise's ticket booth
  sendai-oyster-shack_0_0      4x3  a grilled-oyster shack
  sendai-bay-lamp-post_0_0     1x2  the bay front's lamp (it gets the lamp halo)
Ground (9 autotile roles each, opaque)
  sendai-plaza-autotile_*           the station plaza: slabs in brick bands
  sendai-jozenji-autotile_*         the avenue's median walk: pavers, leaves
  sendai-arcade-floor-autotile_*    the arcade's polished tile
  sendai-samurai-lane-autotile_*    plain raked gravel, a stone kerb
  sendai-brick-yard-autotile_*      the distillery yard's worn brick
  sendai-boardwalk-autotile_*       the bay's timber boardwalk

This tool writes the PNGs into assets/sprites/ and NOTHING else: no config.json,
no prefabs. The pub is not redrawn (sendai-pub_0_0 is already its own).

Deterministic (no randomness, no clock): two runs give byte-identical files.
Needs Pillow. Run from gamev2/:
    python3 tools/generate_sendai_town_art.py [--sheet sheet.png] [--scenes dir] [--manifest out.json]
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_hokkaido import (rgb, canvas, outline, CLEAR, INK, NAVY,                     # noqa: E402
                               RED, RED_LO, RED_DK, CREAM, CREAM_LO, CREAM_DK,
                               WHITE, GLASS, GLASS_HI, GLASS_DK,
                               WOOD, WOOD_LO, WOOD_DK, STONE, STONE_LO, STONE_DK,
                               GREEN_LO, GREEN_HI, GOLD, AMBER)
from generate_sendai_art import (blob, trunk, rock, SLATE, SLATE_HI, SLATE_LO, PINE, PINE_HI, PINE_LO,   # noqa: E402
                                 PINE_DK, BARK, BARK_LO, LACQUER, LACQUER_HI, LACQUER_LO,
                                 GOLD_HI, GOLD_LO, ROCK, ROCK_HI, ROCK_LO, ROCK_DK,
                                 BRONZE, BRONZE_HI, BRONZE_LO, pane, roof_tile)
from generate_sapporo_art import brick, glass_door, lantern, spaced, BRICK, BRICK_HI, BRICK_LO, BRICK_DK   # noqa: E402
from generate_kanazawa_art import text, kana, text_w, h3, shade, curve_rows, night, roof, save_png     # noqa: E402
from generate_sendai_art import foliage, roof_tile, ground_shade, speck, pane as dark_pane, NEEDLE         # noqa: E402
import house_look as hl                                                                                # noqa: E402

SPR = 'assets/sprites'
ROLES = ('center', 'edge-n', 'edge-s', 'edge-e', 'edge-w',
         'corner-ne', 'corner-nw', 'corner-se', 'corner-sw')

# ---- Sendai's colours -------------------------------------------------------------
LQ, LQ_HI, LQ_LO, LQ_MID = LACQUER, LACQUER_HI, LACQUER_LO, rgb('2e2f3e')
COPPER_P = (rgb('6fa593'), rgb('4d8173'), rgb('a5d1bb'), rgb('335a55'))      # verdigris: light, seam, lit, deep
THATCH, THATCH_HI, THATCH_LO, THATCH_DK = rgb('b3956a'), rgb('d6bd8c'), rgb('8c7350'), rgb('5f4d3b')
SHINGLE, SHINGLE_HI, SHINGLE_LO, SHINGLE_DK = rgb('9a948f'), rgb('c4beb4'), rgb('77716f'), rgb('55505a')
ASH, ASH_HI, ASH_LO, ASH_DK = rgb('9aa0ae'), rgb('c3c8d2'), rgb('747a8c'), rgb('525769')     # cut grey stone
PAPER, PAPER_LO = rgb('f1e9d6'), rgb('cfc4aa')
WARM, LIT = rgb('f6dc8c'), rgb('f2c66a')
KEY, KEY_HI, KEY_LO, KEY_DK = rgb('e0a63a'), rgb('f6d66a'), rgb('b8792c'), rgb('8a5526')     # keyaki in gold
RUS, RUS_HI, RUS_LO = rgb('d0853a'), rgb('eeb054'), rgb('a05c2a')                             # and in russet
MAP, MAP_HI, MAP_LO, MAP_DK = rgb('c23a3c'), rgb('e8684a'), rgb('8e2a36'), rgb('641f2e')     # maple red
ZBARK, ZBARK_HI, ZBARK_LO = rgb('8a8078'), rgb('ada39a'), rgb('5f5753')                       # keyaki's grey bark
UMBER, UMBER_LO = rgb('6e4a3a'), rgb('4c332c')
ZUN, ZUN_HI, ZUN_LO, ZUN_DK = rgb('bcd3ac'), rgb('dde9d0'), rgb('95b189'), rgb('5f8763')     # zunda green
CU, CU_HI, CU_LO, CU_DK = rgb('c9793f'), rgb('f4bd7c'), rgb('96502e'), rgb('63351f')         # polished copper
COAL, EMBER = rgb('f0903a'), rgb('d9482e')
VERM, VERM_HI, VERM_LO = rgb('d4503a'), rgb('ee7a5c'), rgb('9c3628')                          # vermilion
SOOT = rgb('2b2a30')

CHAR, CHAR_HI, CHAR_LO = rgb('3a3336'), rgb('554a4c'), rgb('241f23')                          # charred cedar
SEA_BLUE, SEA_HI, SEA_DK = rgb('3f6aa8'), rgb('79b4ee'), rgb('2b4a80')
WARM_HEX, COAL_HEX, CU_HEX, RED_HEX = '#f6dc8c', '#f0903a', '#f4bd7c', '#d16b56'

# The Samurai quarter is in the house look (docs/generators-and-checks.md): GuttyKreum's sheet colours only (#333)
S_LQ, S_LQ_HI, S_LQ_EDGE, S_LQ_LO = rgb('1b1e2a'), rgb('2a2636'), rgb('413f53'), rgb('080d16')   # black lacquer
S_CU_HI, S_CU, S_CU_LO, S_CU_DK = rgb('93c297'), rgb('6c8e7f'), rgb('506b6b'), rgb('395050')     # verdigris copper
S_GILT_HI, S_GILT, S_GILT_LO, S_GILT_DK = rgb('f3d890'), rgb('c6a663'), rgb('a7843b'), rgb('86624f')
S_TH_HI, S_TH, S_TH_LO, S_TH_DK = rgb('c6aa71'), rgb('b2a168'), rgb('928372'), rgb('716555')     # thatch
S_ST_HI, S_ST, S_ST_LO, S_ST_DK = rgb('dae2e4'), rgb('a4b0b5'), rgb('848295'), rgb('575f79')     # cut grey stone
S_WD_HI, S_WD, S_WD_LO = rgb('a68777'), rgb('7f513b'), rgb('594b45')                              # bare timber, bark
S_DARK, S_DARK_LO, S_RED, S_WORN = rgb('2c2d51'), rgb('2a3151'), rgb('aa4d31'), rgb('bcc7cc')

GYU = ['.#.#...', '.#####.', '#..#...', '#######', '...#...', '...#...', '...#...']      # 牛, hand-set


# ---- helpers ----------------------------------------------------------------------
def bar(d, x0, y0, x1, y1, base, hi=None, lo=None):
    """A lit block: a highlight down its west edge, shade down its east."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    if hi:
        d.line([(x0, y0), (x0, y1)], fill=hi)
    if lo:
        d.line([(x1, y0), (x1, y1)], fill=lo)


def glyph(d, rows, x, y, fill, scale=1):
    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch == '#':
                d.rectangle([x + gx * scale, y + gy * scale, x + gx * scale + scale - 1, y + gy * scale + scale - 1],
                            fill=fill)


def puff(im, cx, cy, r, col=(236, 236, 240), a=120):
    """A soft puff of smoke or steam, blended over what is drawn."""
    ov = Image.new('RGBA', im.size, CLEAR)
    od = ImageDraw.Draw(ov)
    od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    od.ellipse([cx - r + 1, cy - r, cx + r - 2, cy + r - 2], fill=(255, 255, 255, min(255, a + 40)))
    im.alpha_composite(ov)


def grounded(im, ellipses=(), rects=(), a=90, leaves=None, polys=()):
    """Lay soft ground shadows UNDER a finished (outlined) sprite, so the ink
    outline does not ring them. rects are (x0, y0, x1, y1[, alpha]); polys are
    (points, alpha)."""
    base = Image.new('RGBA', im.size, CLEAR)
    bd = ImageDraw.Draw(base)
    for box in ellipses:
        bd.ellipse(list(box), fill=(30, 50, 70, a))
    for box in rects:
        bd.rectangle(list(box[:4]), fill=(20, 26, 50, box[4] if len(box) > 4 else a))
    for pts, pa in polys:
        bd.polygon(list(pts), fill=(20, 26, 50, pa))
    if leaves:
        x0, x1, y0, y1, cols, n, seed = leaves
        for i in range(n):                                        # leaves lying under a tree
            x = x0 + h3(i, seed, 3) % max(1, x1 - x0)
            y = y0 + h3(seed, i, 8) % max(1, y1 - y0)
            bd.point((x, y), fill=cols[i % len(cols)])
            if i % 3 == 0:
                bd.point((x + 1, y), fill=cols[(i + 1) % len(cols)])
    base.alpha_composite(im)
    return base


def block(d, x0, y0, x1, y1, base, hi=None, lo=None):
    """A box lit from the upper left: `hi` along its top and west edge, `lo`
    along its foot and east edge (`lo` wins the corners)."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    if hi:
        d.rectangle([x0, y0, x1, y0], fill=hi); d.rectangle([x0, y0, x0, y1], fill=hi)
    if lo:
        d.rectangle([x0, y1, x1, y1], fill=lo); d.rectangle([x1, y0, x1, y1], fill=lo)


def pix(d, rows, x, y, tones):
    """A hand-set picture: one character a pixel, '.' clear, every other
    character a key of `tones`."""
    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch != '.':
                d.point((x + gx, y + gy), fill=tones[ch])


def lacquer_boards(d, x0, y0, x1, y1, batten=8, off=3, studs=False):
    """Shitami-ita in black lacquer: lapped boards 4px deep, each with a lit
    upper arris and the shadow of its lap, under thin battens lit down their
    west side; `studs` are gilt nails."""
    for y in range(y0, y1 + 1):
        k = (y - y0) % 4
        d.rectangle([x0, y, x1, y], fill=S_LQ_HI if k == 0 else (S_LQ_LO if k == 3 else S_LQ))
    for x in range(x0, x1 + 1):
        if (x - off) % batten == 0:
            d.rectangle([x, y0, x, y1], fill=S_LQ_EDGE)
            if x + 1 <= x1:
                d.rectangle([x + 1, y0, x + 1, y1], fill=S_LQ_LO)
            if studs:
                d.point((x, y0 + 2), fill=S_GILT_HI); d.point((x, y1 - 2), fill=S_GILT)


def ashlar(d, x0, y0, x1, y1, ch=6, bw=16, seed=0):
    """Cut grey stone in courses (period 32 in x, so a run joins)."""
    tones = (ASH, rgb('a6acb9'), rgb('8f95a5'), ASH, rgb('a0a3b4'))
    for y in range(y0, y1 + 1):
        j = (y - y0) // ch
        yy = (y - y0) % ch
        for x in range(x0, x1 + 1):
            u = (x + j * (bw // 2) + seed * 5) % 32
            b = u // bw
            if yy == ch - 1 or u % bw == bw - 1:
                c = ASH_DK
            elif yy == 0:
                c = ASH_HI
            elif u % bw == 0:
                c = ASH_HI
            else:
                c = tones[(b + j * 2 + seed) % 5]
                if h3(x % 32, y, 7 + seed) < 10:
                    c = ASH_LO
            d.point((x, y), fill=c)


def cut_stone(d, x0, y0, x1, y1, ch=6, bw=16, seed=0):
    """Cut grey stone in the house look, laid as ashlar is (period 32 in x, so a
    run joins): each block lit along its top and west edge, shaded along its
    foot, a dark joint under and east of it."""
    for y in range(y0, y1 + 1):
        j, yy = (y - y0) // ch, (y - y0) % ch
        for x in range(x0, x1 + 1):
            u = (x + j * (bw // 2) + seed * 5) % 32 % bw
            if yy == ch - 1 or u == bw - 1:
                c = S_ST_DK
            elif yy == 0 or u == 0:
                c = S_ST_HI
            elif yy == ch - 2:
                c = S_ST_LO
            else:
                c = S_ST
            d.point((x, y), fill=c)


def hip_cells(x0, x1, top, eave, run, side_rows):
    """A hipped roof seen from above, a pixel at a time, laid out as Kanazawa's
    lead_hip is: the front slope falls from `top` to `eave` between two hips
    that start `run` in from either end and reach the eave's corners; outside
    them the hip ends widen to the full width in `side_rows` rows. Yields
    (x, y, part, n): part 'w' / 'e' is a hip end (n pixels in from its outer
    edge), 'hw' / 'he' a hip (n is -1, 0, 1 across it, west to east), 'f' the
    front slope (n pixels west of the east hip)."""
    for y in range(top, eave + 1):
        hip = (y - top) * run // (eave - top)
        side = min(run, (y - top) * run // side_rows)
        hw, he, ow, oe = x0 + run - hip, x1 - run + hip, x0 + run - side, x1 - run + side
        for x in range(ow, oe + 1):
            if x < hw - 1:
                yield x, y, 'w', x - ow
            elif x > he + 1:
                yield x, y, 'e', oe - x
            elif x <= hw + 1:
                yield x, y, 'hw', x - hw
            elif x >= he - 1:
                yield x, y, 'he', x - he
            else:
                yield x, y, 'f', he - 2 - x


def copper_roof(d, x0, x1, top, eave, run, side_rows, gilt=True, seam=6):
    """A verdigris copper hip roof seen from above: sheet copper with standing
    seams that run down each slope (upright on the front slope, level on the
    hip ends), the west hip end lit and the east in shade, an eave lip of 3
    rows under `eave`, a ridge bar in the 4 rows above `top`; with `gilt`,
    gilded ridge ends and a gilt nail at each seam along the eave."""
    for x, y, part, n in hip_cells(x0, x1, top, eave, run, side_rows):
        if part == 'w':
            c = S_CU if (y - top) % seam == seam - 1 else S_CU_HI
        elif part == 'e':
            c = S_CU_DK if (y - top) % seam == seam - 1 else S_CU_LO
        elif part == 'hw':
            c = S_CU_DK if n == 1 else S_CU_HI
        elif part == 'he':
            c = S_CU_HI if n == -1 else S_CU_DK
        elif y == top:
            c = S_CU_LO                                           # the ridge bar's shadow
        elif n < 8:                                               # the slope's east end turns from the light
            c = S_CU_DK if (x - x0) % seam == 3 else S_CU_LO
        else:
            c = S_CU_LO if (x - x0) % seam == 3 else S_CU
        d.point((x, y), fill=c)
    d.rectangle([x0, eave + 1, x1, eave + 1], fill=S_CU_HI)
    d.rectangle([x0, eave + 2, x1, eave + 2], fill=S_CU_LO)
    d.rectangle([x0, eave + 3, x1, eave + 3], fill=S_CU_DK)
    a, b = x0 + run - 2, x1 - run + 2
    d.rectangle([a, top - 4, b, top - 1], fill=S_CU_LO)
    d.rectangle([a, top - 4, b, top - 4], fill=S_CU_HI)
    d.rectangle([a, top - 1, b, top - 1], fill=S_CU_DK)
    for x in range(a + 3, b - 1, seam):
        d.rectangle([x, top - 3, x, top - 2], fill=S_CU_DK)
    if gilt:
        for x in range(x0 + 3, x1, seam):
            d.point((x, eave + 2), fill=S_GILT)
        for cx in (a - 4, b - 1):
            block(d, cx, top - 6, cx + 5, top, S_GILT, S_GILT_HI, S_GILT_LO)


def thatch_roof(d, x0, x1, top, eave, run, side_rows):
    """A thatched hip roof seen from above: combed reed laid in layers (a shadow
    line where one laps the next: every 8 rows down the front slope, every 8
    columns out along the hip ends), the hips soft, the west end lit and the
    east in shade, a thick cut eave of 5 rows under `eave`, a bark ridge in the
    7 rows down to `top` held by straddling poles."""
    for x, y, part, n in hip_cells(x0, x1, top, eave, run, side_rows):
        if part in ('w', 'e'):
            reed = n % 8 == 0 or h3(x // 3, y, 5) < 22            # the reeds run out to the end's own eave
            c = (S_TH if reed else S_TH_HI) if part == 'w' else (S_TH_DK if reed else S_TH_LO)
        elif part == 'hw':
            c = S_TH_HI
        elif part == 'he':
            c = S_TH_DK
        else:
            k = h3(x, (y - top) // 3, 5)
            lap = (y - top) % 8 == 7 or y == top
            if n < 10 or (n < 12 and (x + y) % 2):                # the slope's east end turns from the light
                c = S_TH_DK if lap else (S_TH if k < 24 else S_TH_LO)
            else:
                c = S_TH_LO if lap or k > 228 else (S_TH_HI if k < 30 else S_TH)
        d.point((x, y), fill=c)
    d.rectangle([x0, eave + 1, x1, eave + 1], fill=S_TH_LO)       # the eave's cut edge, in its own shade
    d.rectangle([x0, eave + 2, x1, eave + 4], fill=S_TH_DK)
    for x in range(x0 + x0 % 2, x1 + 1, 2):
        d.rectangle([x, eave + 2, x, eave + 4], fill=S_TH_LO if x % 6 else S_TH)
    d.rectangle([x0, eave + 5, x1, eave + 5], fill=S_WD_LO)
    a, b = x0 + run, x1 - run
    d.rectangle([a - 3, top - 6, b + 3, top], fill=S_WD)
    d.rectangle([a - 3, top - 6, b + 3, top - 6], fill=S_WD_HI)
    d.rectangle([a - 3, top, b + 3, top], fill=S_WD_LO)
    n = max(3, (b - a) // 16)
    for i in range(n + 1):                                        # the straddling poles
        x = a + (2 * i * (b - a) + n) // (2 * n)
        d.rectangle([x - 1, top - 9, x + 1, top + 3], fill=S_TH_HI)
        d.rectangle([x + 1, top - 9, x + 1, top + 3], fill=S_TH_LO)


def shingle_pent(d, y0, y1, x0, x1):
    """A pent roof of weathered board shingles seen from above, 3px proud of
    x0..x1 either side: thin courses 3 rows deep, each lit along its head and
    dark where the next laps it, the joints staggered."""
    for y in range(y0, y1 + 1):
        k, course = (y - y0) % 3, (y - y0) // 3
        for x in range(x0 - 3, x1 + 4):
            if k == 2 or (k == 1 and (x + course * 2) % 5 == 0):
                c = S_WD_LO
            else:
                c = S_WD_HI if k == 0 else S_WD
            d.point((x, y), fill=c)
    d.rectangle([x0 - 3, y1 + 1, x1 + 3, y1 + 1], fill=S_WD_LO)
    d.rectangle([x0 - 3, y1 + 2, x1 + 3, y1 + 2], fill=S_LQ_LO)


def shoji(d, x0, y0, x1, y1, lit=False, cw=5, chh=6):
    """A paper screen: a dark frame, a lattice, paper that glows if lit."""
    d.rectangle([x0, y0, x1, y1], fill=LQ)
    paper = WARM if lit else PAPER
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=paper)
    for x in range(x0 + 1 + cw, x1, cw + 1):
        d.line([(x, y0 + 1), (x, y1 - 1)], fill=rgb('8a7a66') if not lit else rgb('c79a4a'))
    for y in range(y0 + 1 + chh, y1, chh + 1):
        d.line([(x0 + 1, y), (x1 - 1, y)], fill=rgb('8a7a66') if not lit else rgb('c79a4a'))
    d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=PAPER_LO if not lit else LIT)


MON = {3: ['..hhg..', '.hkkkg.', 'hkkkkkg', 'gkckckl', 'gkccckl', '.gkkkl.', '..gll..'],
       6: ['....hhhhg....', '..hhkkkkkgg..', '.hkkkkkkkkkg.', '.hkkkkkkkkkg.', 'hkkkkkkkkkkkg',
           'hkkckkkkkckkg', 'gkkckkkkkckkl', 'gkkcckkkcckkl', 'gkkkccccckkkl', '.gkkkccckkkl.',
           '.gkkkkkkkkkl.', '..ggkkkkkll..', '....gglll....']}


def mon(d, cx, cy, r=6):
    """The quarter's invented crest, hand-set at r 3 or 6: a crescent, horns up,
    in a gold ring lit from the upper left. Not a real mon."""
    pix(d, MON[r], cx - r, cy - r, {'h': S_GILT_HI, 'g': S_GILT, 'l': S_GILT_LO, 'c': S_GILT_HI, 'k': S_LQ_LO})


def arch_window(d, x, y0, y1, w, glass=GLASS, hi=GLASS_HI, frame=UMBER, bars=True):
    """A tall round-headed window."""
    r = w // 2
    d.rectangle([x, y0 + r, x + w, y1], fill=frame)
    d.pieslice([x, y0, x + w, y0 + w], 180, 360, fill=frame)
    d.rectangle([x + 1, y0 + r, x + w - 1, y1 - 1], fill=glass)
    d.pieslice([x + 1, y0 + 1, x + w - 1, y0 + w - 1], 180, 360, fill=glass)
    d.line([(x + 2, y0 + r - 1), (x + 2, y1 - 3)], fill=hi)
    if bars:
        d.line([(x + r, y0 + 1), (x + r, y1 - 1)], fill=frame)
        for y in range(y0 + r + 1, y1 - 2, 9):
            d.line([(x + 1, y), (x + w - 1, y)], fill=frame)


# ==============================================================================
# Station front
# ==============================================================================
# ---- station, deck and arcade in the house look (#336) ----
# The fourteen station, deck, arcade and tanabata pieces are drawn in the GuttyKreum house look (#288): only
# the sheets' colours, rectangles and pixels, an ink silhouette, light from the upper left, dark glass with a
# slanted glare where the old art was lit yellow. The module's own GLASS, GOLD, STONE and the rest are the
# old colours the other sprites still use, so these carry their own SA_ names.
SA_INK, SA_NAVY = rgb('0a1627'), rgb('172459')
SA_WHITE, SA_STEEL_HI, SA_STEEL = rgb('fafcfd'), rgb('dae2e4'), rgb('a4b0b5')
SA_STEEL_LO, SA_STEEL_DK, SA_STEEL_DEEP = rgb('848295'), rgb('575f79'), rgb('47485d')
SA_TILE_HI, SA_TILE, SA_TILE_LO, SA_TILE_DK = rgb('ffe2e0'), rgb('e4cecc'), rgb('be9e8c'), rgb('8e7366')
SA_GLASS, SA_GLASS_LO, SA_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
SA_SLATE, SA_SLATE_LO = rgb('5b6c79'), rgb('2e4040')
SA_KAWARA_HI = rgb('434857')
SA_PAVE_HI, SA_PAVE, SA_PAVE_J = rgb('d2d2d2'), rgb('bebaba'), rgb('aaaaaa')
SA_GOLD_HI, SA_GOLD, SA_GOLD_LO = rgb('f3d890'), rgb('c6a663'), rgb('a7843b')
SA_RED_HI, SA_RED, SA_RED_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
SA_BLUE_DK, SA_BLUE, SA_BLUE_HI = rgb('314b8e'), rgb('425faa'), rgb('5a86de')
SA_BLUE_PALE, SA_BLUE_ICE = rgb('7db9fa'), rgb('bbe9ff')
SA_MOSS_HI, SA_MOSS, SA_MOSS_LO, SA_MOSS_DK = rgb('93c297'), rgb('6c8e7f'), rgb('506b6b'), rgb('395050')
SA_WOOD_HI, SA_WOOD, SA_WOOD_LO = rgb('a68777'), rgb('7f513b'), rgb('594b45')
SA_IND_HI, SA_IND, SA_IND_LO = rgb('444679'), rgb('3c396d'), rgb('2e2f54')
SA_BAM_HI, SA_BAM, SA_BAM_LO, SA_BAM_DK = rgb('b0c276'), rgb('83af6f'), rgb('678e57'), rgb('506d33')
SA_PINK, SA_PINK_LO, SA_PINK_DK = rgb('ff9b92'), rgb('bb6479'), rgb('83374f')
SA_SKIN = rgb('ffd4b9')
SA_SHADE = rgb('2a3151')                 # only ever translucent: the shade on the ground
SA_KUSU_PINK = ((SA_TILE_HI, SA_PINK, SA_PINK_LO, SA_PINK_DK),
                ((SA_PINK, SA_PINK_LO), (SA_GOLD, SA_GOLD_LO), (SA_TILE_HI, SA_PINK), (SA_RED_HI, SA_RED)))
SA_KUSU_BLUE = ((SA_BLUE_ICE, SA_BLUE_PALE, SA_BLUE_HI, SA_BLUE),
                ((SA_BLUE_PALE, SA_BLUE_HI), (SA_WHITE, SA_STEEL), (SA_BLUE_HI, SA_BLUE), (SA_BLUE_ICE, SA_BLUE_PALE)))
SA_KUSU_MOSS = ((SA_BAM_HI, SA_MOSS_HI, SA_MOSS, SA_MOSS_LO),
                ((SA_MOSS_HI, SA_MOSS), (SA_GOLD, SA_GOLD_LO), (SA_WHITE, SA_STEEL), (SA_MOSS, SA_MOSS_LO)))
SA_HILL = (0, 1, 2, 3, 4, 5, 5, 6, 6, 6, 5, 5, 4, 3, 2, 1, 0, -1, -2, -3, -3, -4, -4, -4, -3, -3, -2, -1)
SA_WAVE = (0, 0, 1, 1, 2, 2, 1, 1, 0, 0, -1, -1, -2, -2, -1, -1)
SA_RING = ['..###..', '.#...#.', '#.....#', '#.....#', '#.....#', '.#...#.', '..###..']
SA_CAKE = ['..###.....', '.#######..', '##########', '.#######..', '..###.....']      # a bamboo leaf
SA_LEAF = ['...##...', '..####..', '.######.', '########', '.######.', '..####..', '...##...']


def sa_face(d, x0, y0, x1, y1, base, hi=None, lo=None):
    """A lit block: base, its west column hi, its east column lo."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    if hi:
        d.rectangle([x0, y0, x0, y1], fill=hi)
    if lo:
        d.rectangle([x1, y0, x1, y1], fill=lo)


def sa_seg(x0, y0, x1, y1):
    """The cells of a stepped line from (x0, y0) to (x1, y1), whole numbers only."""
    dx, dy = x1 - x0, y1 - y0
    n = max(abs(dx), abs(dy), 1)
    return [(x0 + (dx * 2 * k + n) // (2 * n), y0 + (dy * 2 * k + n) // (2 * n)) for k in range(n + 1)]


def sa_cast(im, rects, checker=()):
    """Shade on the ground, laid after the outline on pixels still clear: (x0, y0, x1, y1, alpha) each;
    a checker rect shades every other pixel."""
    px = im.load()
    for boxes, odd in ((rects, False), (checker, True)):
        for x0, y0, x1, y1, a in boxes:
            for y in range(max(0, y0), min(im.height - 1, y1) + 1):
                for x in range(max(0, x0), min(im.width - 1, x1) + 1):
                    if px[x, y][3] == 0 and not (odd and (x + y) % 2):
                        px[x, y] = SA_SHADE[:3] + (a,)


def sa_label(d, s, x, y, fill, shadow, scale=2):
    """Lettering lighter than its ground, with a shadow one pixel down and right."""
    text(d, s, x + 1, y + 1, shadow, scale=scale)
    text(d, s, x, y, fill, scale=scale)


def sa_kawara(d, x0, y0, x1, y1):
    """The pack's roof tiles, by pixel, their courses counted from y0."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d.point((x, y), fill=roof_tile(x, y - y0))


def sa_flat_roof(d, x0, y0, x1, y1):
    """A flat roof seen from above: slate in a steel coping, edged in navy, the coping's shade on the slate."""
    d.rectangle([x0, y0, x1, y1], fill=SA_NAVY)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=SA_STEEL)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=SA_STEEL_HI)
    d.rectangle([x0 + 1, y0 + 1, x0 + 1, y1 - 1], fill=SA_STEEL_HI)
    d.rectangle([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=SA_STEEL_LO)
    a, b = x0 + 3, y0 + 3
    for y in range(b, y1 - 2):
        for x in range(a, x1 - 2):
            joint = (y - b) % 9 == 8 or (x - a + ((y - b) // 9) * 7) % 14 == 13
            d.point((x, y), fill=SA_SLATE_LO if joint or x == a or y == b else SA_SLATE)


def sa_roof_unit(d, x, y):
    """Roof plant, 14 x 8, casting its shade down and east."""
    d.rectangle([x + 2, y + 2, x + 15, y + 9], fill=SA_SLATE_LO)
    d.rectangle([x, y, x + 13, y + 7], fill=SA_STEEL_LO)
    d.rectangle([x + 1, y + 1, x + 12, y + 6], fill=SA_STEEL)
    d.rectangle([x + 1, y + 1, x + 12, y + 1], fill=SA_STEEL_HI)
    d.rectangle([x + 3, y + 3, x + 8, y + 5], fill=SA_STEEL_DEEP)
    for yy in (y + 3, y + 5):
        d.rectangle([x + 10, yy, x + 11, yy], fill=SA_STEEL_DEEP)


def sa_arch(d, x, y0, y1):
    """A tall round-headed window, 11 wide: dark glass in a tile frame, a mullion and transoms."""
    for k, inset in enumerate((3, 2, 1)):
        d.rectangle([x + inset, y0 + k, x + 10 - inset, y0 + k], fill=SA_TILE_DK)
    d.rectangle([x, y0 + 3, x + 10, y1], fill=SA_TILE_DK)
    pane(d, x + 1, y0 + 4, x + 9, y1 - 1)
    d.rectangle([x + 3, y0 + 1, x + 7, y0 + 1], fill=SA_GLASS_LO)
    d.rectangle([x + 2, y0 + 2, x + 8, y0 + 3], fill=SA_GLASS_LO)
    d.rectangle([x + 5, y0 + 1, x + 5, y1 - 1], fill=SA_TILE_DK)
    for y in range(y0 + 13, y1 - 1, 13):
        d.rectangle([x + 1, y, x + 9, y], fill=SA_TILE_DK)


def sa_stained(d, x0, y0, x1, y1):
    """The meeting spot: a sun in its ring over a sky, hills and a river, in dark pack tones leaded in ink."""
    d.rectangle([x0, y0, x1, y1], fill=SA_INK)
    cx, cy = (x0 + x1) // 2, y1 - 22

    def field(x, y):
        if y > y1 - 9 + SA_WAVE[(x - x0) // 3 % 16]:
            return 4                                              # the river
        if y > y1 - 19 - SA_HILL[(x - x0) // 3 % 28]:
            return 3                                              # the hills
        r2 = 100 * (x - cx) ** 2 + 121 * (y - cy) ** 2
        return 2 if r2 < 22500 else (1 if r2 < 48400 else 0)      # the sun, its ring, the sky

    tones = ((SA_BLUE_DK, SA_BLUE), (SA_RED, SA_RED_HI), (SA_GOLD_LO, SA_GOLD), (SA_MOSS_LO, SA_MOSS),
             (SA_BLUE, SA_BLUE_HI))
    bars = set()
    for k in (1, 2, 3):
        b = x0 + (x1 - x0) * k // 4
        bars |= {b, b + 1}
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            f = field(x, y)
            if x in bars or field(x + 1, y) != f or field(x, y + 1) != f:
                continue                                          # the leading stays ink
            d.point((x, y), fill=tones[f][1 if (x + y) % 13 == 0 else 0])
    for y in (y0 + 2, y0 + 3):
        for x in range(x0 + 2, x1 - 1):
            if x not in bars:
                d.point((x, y), fill=SA_GLASS_LO)


# the pedestrian deck: one rail, slab and paving for the station and every piece
def sa_deck_px(x, y):
    """The deck's paving seen from above (period 8 both ways, so pieces join)."""
    if y % 8 == 0 or (x + (y // 8) * 4) % 8 == 0:
        return SA_PAVE_J
    return SA_PAVE_HI if h3(x % 32, y % 32, 4) < 8 else SA_PAVE


def sa_paving(d, x0, y0, x1, y1, strip=None):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d.point((x, y), fill=sa_deck_px(x, y))
    if strip is not None:                                         # the tactile strip along it
        for x in range(x0, x1 + 1):
            if x % 16 < 10:
                d.rectangle([x, strip, x, strip + 2], fill=SA_GOLD)
                d.point((x, strip + 3), fill=SA_GOLD_LO)


def sa_rail(d, x0, x1, y):
    """The deck's glass rail seen from the south: 6px, its top at y, posts every 8px, a slanted glare."""
    d.rectangle([x0, y, x1, y], fill=SA_STEEL_HI)
    d.rectangle([x0, y + 1, x1, y + 5], fill=SA_GLASS)
    d.rectangle([x0, y + 1, x1, y + 1], fill=SA_GLASS_LO)
    for x in range(x0, x1 + 1):
        if x % 8 == 0:
            d.rectangle([x, y + 1, x, y + 5], fill=SA_STEEL_LO)
        elif x % 8 in (3, 4, 5):
            d.point((x, y + 7 - x % 8), fill=SA_GLARE)


def sa_back_rail(d, x0, x1, y):
    """The far rail, over the paving's north edge: 4px."""
    d.rectangle([x0, y, x1, y], fill=SA_STEEL_HI)
    d.rectangle([x0, y + 1, x1, y + 3], fill=SA_GLASS)
    d.rectangle([x0, y + 1, x1, y + 1], fill=SA_GLASS_LO)
    for x in range(x0, x1 + 1):
        if x % 8 == 0:
            d.rectangle([x, y + 1, x, y + 3], fill=SA_STEEL_LO)
        elif x % 8 in (4, 5):
            d.point((x, y + 7 - x % 8), fill=SA_GLARE)


def sa_slab(d, x0, x1, y):
    """The slab's south edge (7px) and the soffit under it (4px)."""
    d.rectangle([x0, y, x1, y + 4], fill=SA_STEEL)
    d.rectangle([x0, y, x1, y], fill=SA_STEEL_HI)
    d.rectangle([x0, y + 5, x1, y + 6], fill=SA_STEEL_LO)
    d.rectangle([x0, y + 7, x1, y + 10], fill=SA_STEEL_DEEP)


def sa_pier(d, cx, y0, y1):
    """A pair of concrete columns under a cross head."""
    d.rectangle([cx - 14, y0, cx + 13, y0 + 5], fill=SA_STEEL_LO)
    d.rectangle([cx - 14, y0, cx + 13, y0], fill=SA_STEEL)
    d.rectangle([cx - 14, y0 + 5, cx + 13, y0 + 5], fill=SA_STEEL_DK)
    for x in (cx - 11, cx + 4):
        sa_face(d, x, y0 + 6, x + 6, y1 - 3, SA_STEEL, SA_STEEL_HI, SA_STEEL_LO)
        d.rectangle([x + 5, y0 + 6, x + 5, y1 - 3], fill=SA_STEEL_LO)
        d.rectangle([x, y0 + 6, x + 6, y0 + 7], fill=SA_STEEL_LO)              # the head's shadow on it
        d.rectangle([x - 2, y1 - 3, x + 8, y1], fill=SA_STEEL_LO)
        d.rectangle([x - 2, y1 - 3, x + 8, y1 - 3], fill=SA_STEEL)


def sa_rail_above(d, x, y0, y1, west):
    """A side rail seen from above, 3 columns, a post across it every 8 rows."""
    for k, c in enumerate((SA_STEEL_DK, SA_STEEL_HI, SA_STEEL_LO) if west else (SA_STEEL, SA_STEEL_HI, SA_STEEL_DK)):
        d.rectangle([x + k, y0, x + k, y1], fill=c)
    for y in range(y0, y1 + 1):
        if y % 8 == 0:
            d.rectangle([x, y, x + 2, y], fill=SA_STEEL_DK)


def sa_deck_shade(im, x0, x1):
    """The dark under a length of deck: deepest up under the slab, then its shadow on the ground."""
    sa_cast(im, [(x0, 51, x1, 58, 140), (x0, 59, x1, 93, 90)], [(x0, 94, x1, 95, 90)])


def sa_kusudama(d, cx, y, cols, r=7, length=44, n=7):
    """A tanabata decoration: a paper flower ball on a hoop and its fall of folded paper strips.
    cols = ((hi, base, lo, line), strips), strips pairs of (paper, fold)."""
    (hi, base, lo, line), strips = cols
    top = y + 2 * r - 1
    x0 = cx - (n * 3 - 1) // 2
    for i in range(n):                                            # the streamers
        x = x0 + i * 3
        ln = length - ((i * 5 + 2) % 7) - abs(i - n // 2)
        paper, fold = strips[i % len(strips)]
        d.rectangle([x, top, x + 1, top + ln], fill=paper)
        d.rectangle([x + 2, top, x + 2, top + ln - 1], fill=fold)
        for yy in range(top + 3 + i % 3, top + ln, 7):            # the printed pattern on the paper
            d.point((x + (yy // 7) % 2, yy), fill=fold)
    d.rectangle([cx - r + 2, top - 1, cx + r - 2, top + 1], fill=line)        # the hoop the strips hang from
    for dy in range(-r, r + 1):                                   # the ball, lit from the upper left
        half = math.isqrt(r * r + r - dy * dy)
        for dx in range(-half, half + 1):
            t = dx + dy
            c = hi if t < -r + 2 else (lo if t > r - 3 else base)
            if (2 * dx + 3 * dy) % 5 == 0 and abs(t) < r:         # the folded paper flowers
                c = hi if c == base else (base if c == hi else c)
            d.point((cx + dx, y + r + dy), fill=c)


def sa_doll(d, x, y, band, s=1, body=SA_TILE, body_lo=SA_TILE_LO, ink=False):
    """A kokeshi doll: a round head with a black fringe on a plain turned body, banded in colour.
    6 x 13 at s=1 (x, y its top-left)."""
    w = 6 * s
    if ink:
        d.rectangle([x - 1, y - 1, x + w, y + 5 * s], fill=SA_INK)
        d.rectangle([x + s - 1, y + 5 * s, x + w - s, y + 13 * s], fill=SA_INK)
    d.rectangle([x, y + s, x + w - 1, y + 5 * s - 1], fill=SA_SKIN)
    d.rectangle([x + s, y, x + w - 1 - s, y + s - 1], fill=SA_INK)                     # hair
    d.rectangle([x, y + s, x + w - 1, y + s], fill=SA_INK)
    d.rectangle([x + s, y + 3 * s, x + 2 * s - 1, y + 4 * s - 1], fill=SA_INK)         # eyes
    d.rectangle([x + w - 2 * s, y + 3 * s, x + w - s - 1, y + 4 * s - 1], fill=SA_INK)
    d.rectangle([x + s, y + 5 * s, x + w - 1 - s, y + 13 * s - 1], fill=body)          # the body
    d.rectangle([x + w - 1 - s, y + 5 * s, x + w - 1 - s, y + 13 * s - 1], fill=body_lo)
    for yy in (6, 11):
        d.rectangle([x + s, y + yy * s, x + w - 1 - s, y + yy * s + s - 1], fill=band)
    d.rectangle([x + 2 * s, y + 8 * s, x + 3 * s - 1, y + 9 * s - 1], fill=band)       # a painted flower
    d.rectangle([x + 3 * s, y + 9 * s, x + 4 * s - 1, y + 10 * s - 1], fill=SA_MOSS_LO)


def sa_shop_roof(d):
    """A shop's kawara roof seen from above, over its top rows."""
    sa_kawara(d, 2, 2, 93, 16)
    d.rectangle([2, 2, 93, 2], fill=SA_KAWARA_HI)


def sa_posts(d, xs, y0):
    for x in xs:
        for k, c in enumerate((SA_WOOD_HI, SA_WOOD, SA_WOOD_LO)):
            d.rectangle([x + k, y0, x + k, 90], fill=c)


def sa_foot(d):
    d.rectangle([3, 90, 92, 94], fill=SA_STEEL)
    d.rectangle([3, 90, 92, 90], fill=SA_STEEL_HI)
    d.rectangle([3, 94, 92, 94], fill=SA_STEEL_LO)


def sa_door_pair(d, x0, y0, x1, y1, frame):
    """A pair of glazed doors: a pane each side of the middle column, a handle either side of it."""
    d.rectangle([x0, y0, x1, y1], fill=frame)
    mid = (x0 + x1) // 2
    pane(d, x0 + 1, y0 + 1, mid - 1, y1 - 1)
    pane(d, mid + 1, y0 + 1, x1 - 1, y1 - 1)
    for x in (mid - 2, mid + 2):
        d.point((x, (y0 + y1) // 2), fill=SA_GOLD)


def sa_bitmap(d, rows, x, y, fill):
    for gy, row in enumerate(rows):
        for gx, ch in enumerate(row):
            if ch == '#':
                d.point((x + gx, y + gy), fill=fill)


def sa_cake(d, x, y):
    """A sasa-kamaboko: a bamboo-leaf fish cake, toasted, on a skewer."""
    sa_bitmap(d, SA_CAKE, x, y, SA_TILE)
    sa_bitmap(d, [SA_CAKE[3]], x, y + 3, SA_TILE_LO)
    for p in ((x + 3, y + 2), (x + 5, y + 1), (x + 6, y + 3)):
        d.point(p, fill=SA_WOOD_HI)
    d.rectangle([x + 10, y + 2, x + 12, y + 2], fill=SA_WOOD)


def station_front():
    im, d = canvas(9, 5)                 # 288 x 160
    # ---- the long body: pale tile, the wings and the raised centre -----------------
    d.rectangle([4, 36, 91, 97], fill=SA_TILE); d.rectangle([196, 36, 283, 97], fill=SA_TILE)
    d.rectangle([92, 13, 195, 102], fill=SA_TILE)
    for y in range(40, 98, 8):                                    # the tile courses
        d.rectangle([4, y, 283, y], fill=SA_TILE_LO)
    for y in (16, 24):
        d.rectangle([92, y, 195, y], fill=SA_TILE_LO)
    for x in range(4, 284, 16):
        for y in range(37, 98):
            if (y // 8) % 2 == (x // 16) % 2 and y % 8:
                d.point((x, y), fill=SA_TILE_LO)
    d.rectangle([4, 36, 91, 36], fill=SA_TILE_LO); d.rectangle([196, 36, 283, 36], fill=SA_TILE_LO)
    d.rectangle([4, 37, 5, 97], fill=SA_WHITE); d.rectangle([92, 13, 93, 35], fill=SA_WHITE)
    d.rectangle([281, 36, 283, 97], fill=SA_TILE_LO); d.rectangle([283, 36, 283, 97], fill=SA_TILE_DK)
    d.rectangle([194, 13, 195, 35], fill=SA_TILE_LO)
    # ---- the roofs, seen from above ---------------------------------------------------
    sa_flat_roof(d, 2, 14, 91, 35); sa_flat_roof(d, 196, 14, 285, 35); sa_flat_roof(d, 90, 2, 197, 12)
    d.rectangle([199, 17, 203, 32], fill=SA_SLATE_LO)            # the centre's shade on the east roof
    for x in (18, 58, 222, 258):
        sa_roof_unit(d, x, 19)
    # ---- the name board ------------------------------------------------------------------
    d.rectangle([104, 15, 183, 31], fill=SA_NAVY); d.rectangle([105, 16, 182, 30], fill=SA_BLUE_DK)
    d.rectangle([105, 16, 182, 16], fill=SA_BLUE)
    sa_label(d, 'SENDAI', 144 - text_w('SENDAI'), 17, SA_WHITE, SA_NAVY)
    # ---- the wings' tall arched windows ------------------------------------------------
    for x in list(range(12, 92, 16)) + list(range(200, 268, 16)):
        sa_arch(d, x, 44, 96)
        d.rectangle([x - 1, 97, x + 11, 97], fill=SA_WHITE)       # the sill
    # ---- the centre: the stained glass in a steel frame -----------------------------------
    sa_face(d, 98, 36, 189, 102, SA_STEEL_HI, SA_WHITE, SA_STEEL)
    d.rectangle([98, 36, 189, 36], fill=SA_WHITE); d.rectangle([98, 102, 189, 102], fill=SA_STEEL_LO)
    sa_stained(d, 103, 40, 184, 97)
    # ---- the pedestrian deck where it meets the station: a rail, a slab -----------------
    sa_slab(d, 0, 287, 104)                                       # the same rail and slab the deck pieces carry
    sa_rail(d, 0, 287, 98)
    # ---- the ground floor under the deck: columns, shops, the doors ---------------------
    d.rectangle([4, 115, 283, 151], fill=SA_GLASS)
    fascia = ((SA_RED, SA_RED_HI), (SA_MOSS_LO, SA_MOSS), (SA_BLUE_DK, SA_BLUE))
    goods = (SA_RED_HI, SA_WHITE, SA_MOSS, SA_GOLD, SA_BLUE_HI)
    for i, x0 in enumerate((10, 40, 70, 196, 226, 256)):          # shop windows
        c, up = fascia[i % 3]
        d.rectangle([x0, 120, x0 + 24, 125], fill=c); d.rectangle([x0, 120, x0 + 24, 120], fill=up)
        pane(d, x0, 126, x0 + 24, 150)
        for shelf in (139, 148):
            d.rectangle([x0, shelf, x0 + 24, shelf], fill=SA_STEEL_LO)
            for k in range(7):                                    # goods on the shelves
                gx = x0 + 2 + k * 3
                d.rectangle([gx, shelf - 3 - (k + i) % 2, gx + 1, shelf - 1], fill=goods[(k + i + shelf) % 5])
        d.rectangle([x0 + 12, 126, x0 + 12, 150], fill=SA_STEEL_LO)
    for k in range(3):                                            # three pairs of doors (cells 3-5, row 4)
        x0 = 99 + k * 31
        d.rectangle([x0, 120, x0 + 27, 151], fill=SA_STEEL); d.rectangle([x0, 120, x0 + 27, 120], fill=SA_STEEL_HI)
        for lx in (x0 + 1, x0 + 15):
            d.rectangle([lx, 122, lx + 11, 151], fill=SA_BLUE_DK)
            for j, p in enumerate(sa_seg(lx, 151, lx + 11, 124)):
                if j % 9 != 8:
                    d.point(p, fill=SA_BLUE_HI)
            d.rectangle([lx, 122, lx + 11, 123], fill=SA_NAVY)
        d.point((x0 + 11, 137), fill=SA_GOLD); d.point((x0 + 16, 137), fill=SA_GOLD)
    d.rectangle([97, 115, 190, 119], fill=SA_GOLD)               # the sign band over the doors
    d.rectangle([97, 119, 190, 119], fill=SA_TILE_DK)
    for x in range(102, 188, 10):
        d.rectangle([x, 117, x + 5, 117], fill=SA_TILE_DK)
    for x in (4, 34, 64, 93, 189, 220, 250, 278):                 # the deck's columns
        sa_face(d, x, 111, x + 5, 151, SA_STEEL_HI, SA_WHITE, SA_STEEL)
        d.rectangle([x + 4, 111, x + 4, 151], fill=SA_STEEL); d.rectangle([x, 111, x + 5, 114], fill=SA_STEEL)
    d.rectangle([2, 152, 285, 157], fill=SA_STEEL); d.rectangle([2, 152, 285, 152], fill=SA_STEEL_HI)
    d.rectangle([2, 156, 285, 157], fill=SA_STEEL_LO)
    outline(im)
    return im


def deck_span():
    """A length of the deck running east-west, 3x3. From the top: the far
    rail, the paving seen from above, the near rail and the slab (at the
    height of the station front's own, so a run joins it), then the dark
    under it: a pier of two columns in the middle cell, shadow on the ground."""
    im, d = canvas(3, 3)                 # 96 x 96
    sa_back_rail(d, 0, 95, 4)
    sa_paving(d, 0, 8, 95, 33, strip=19)
    sa_rail(d, 0, 95, 34); sa_slab(d, 0, 95, 40)
    for x in (10, 78):                                            # lights under the deck
        d.rectangle([x, 49, x + 7, 50], fill=SA_GOLD); d.rectangle([x + 2, 49, x + 5, 49], fill=SA_GOLD_HI)
    sa_pier(d, 48, 51, 93)
    outline(im)
    sa_deck_shade(im, 0, 95)
    return im


def deck_end(east):
    """The deck's end, 1x3: the rail returns across it over a last pier."""
    im, d = canvas(1, 3)                 # 32 x 96
    a, b = (0, 22) if east else (9, 31)
    sa_back_rail(d, a, b, 4)
    sa_paving(d, a, 8, b, 33, strip=19)
    sa_rail(d, a, b, 34); sa_slab(d, a, b, 40)
    sa_rail_above(d, b - 2 if east else a, 4, 39, west=not east)  # the end rail, seen from above
    sa_pier(d, 11 if east else 20, 51, 93)
    outline(im)
    sa_deck_shade(im, *((0, 25) if east else (6, 31)))
    return im


def deck_span_v():
    """A length of the deck running north-south, 1x3 and stacked down the map:
    the paving between its two rails seen from above; under its south end the
    slab's edge and its shadow. Each piece's paving covers the end of the one
    north of it, so only the last shows an end."""
    im, d = canvas(1, 3)                 # 32 x 96
    sa_paving(d, 3, 0, 28, 39)
    for y in range(0, 40):
        if y % 16 < 10:
            d.rectangle([14, y, 16, y], fill=SA_GOLD); d.point((17, y), fill=SA_GOLD_LO)
    sa_rail_above(d, 0, 0, 39, west=True); sa_rail_above(d, 29, 0, 39, west=False)
    sa_slab(d, 0, 31, 40)
    outline(im)
    sa_deck_shade(im, 0, 31)
    return im


def deck_end_s():
    """The south end of a north-south run, 1x3: the rail across it, a pier."""
    im, d = canvas(1, 3)                 # 32 x 96
    sa_paving(d, 3, 0, 28, 33)
    for y in range(0, 26):
        if y % 16 < 10:
            d.rectangle([14, y, 16, y], fill=SA_GOLD); d.point((17, y), fill=SA_GOLD_LO)
    sa_rail_above(d, 0, 0, 33, west=True); sa_rail_above(d, 29, 0, 33, west=False)
    sa_rail(d, 0, 31, 34); sa_slab(d, 0, 31, 40)
    sa_pier(d, 16, 51, 93)
    outline(im)
    sa_deck_shade(im, 0, 31)
    return im


def deck_stair(east):
    """The stair from the deck down to the street, 3x3, seen from its side:
    a landing level with the deck (a pier under it), then thirteen treads
    falling away east (or west) between two glass balustrades on sloping
    stringers, a prop under the flight, a tactile mat at its foot."""
    im, d = canvas(3, 3)                 # 96 x 96
    fx = (lambda x: x) if east else (lambda x: 95 - x)
    la, lb = (0, 19) if east else (76, 95)
    sa_back_rail(d, la, lb, 4)
    sa_paving(d, la, 8, lb, 33)
    sa_rail(d, la, lb, 34); sa_slab(d, la, lb, 40)
    for x in (16, 18):                                            # the warning strip at the stair's head
        for y in range(9, 33, 2):
            d.point((fx(x), y), fill=SA_GOLD)
    sa_pier(d, 10 if east else 85, 51, 93)
    prop = fx(54)
    sa_face(d, prop - 3, 80, prop + 3, 90, SA_STEEL, SA_STEEL_HI, SA_STEEL_LO)    # the prop under the flight
    d.rectangle([prop - 5, 90, prop + 5, 93], fill=SA_STEEL_LO); d.rectangle([prop - 5, 90, prop + 5, 90], fill=SA_STEEL)

    def col(x, y0, y1, c):
        if y0 <= 93:
            d.rectangle([x, y0, x, min(93, y1)], fill=c)

    riser = SA_STEEL_LO if east else SA_PAVE_J
    flight = []
    for i in range(13):
        drop = 4 * (i + 1) + (1 if i == 12 else 0)
        for k in range(5):                                        # k = 0 at the uphill side
            x = fx(20 + 5 * i + k)
            post = (i % 3 == 0 and k == 0)
            col(x, 4 + drop, 4 + drop, SA_STEEL_HI)               # the far balustrade
            col(x, 5 + drop, 7 + drop, SA_STEEL_LO if post else SA_GLASS)
            col(x, 8 + drop, 33 + drop, riser if k == 0 else (SA_PAVE_HI if k == 4 else SA_PAVE))   # the tread
            if k == 4:                                            # the nosing, gold at each end
                col(x, 8 + drop, 10 + drop, SA_GOLD); col(x, 31 + drop, 33 + drop, SA_GOLD)
            elif k:
                col(x, 21 + drop, 21 + drop, SA_PAVE_J)
            col(x, 34 + drop, 34 + drop, SA_STEEL_HI)             # the near balustrade
            col(x, 35 + drop, 39 + drop, SA_STEEL_LO if post else SA_GLASS)
            if not post and k in (2, 3):
                col(x, 39 - k + drop, 39 - k + drop, SA_GLARE)
            col(x, 40 + drop, 40 + drop, SA_STEEL_HI)             # the stringer
            col(x, 41 + drop, 44 + drop, SA_STEEL)
            col(x, 45 + drop, 46 + drop, SA_STEEL_LO)
            col(x, 47 + drop, 48 + drop, SA_STEEL_DEEP)
            flight.append((x, 49 + drop, x, 93, 90))
    for x in (85, 86):                                            # newel posts at the foot
        col(fx(x), 55, 60, SA_STEEL_DK); col(fx(x), 85, 93, SA_STEEL_DK)
    for x in range(88, 94):                                       # the tactile mat on the ground
        for y in range(63, 91):
            d.point((fx(x), y), fill=SA_GOLD_LO if x % 2 == 0 and y % 2 else SA_GOLD)
    outline(im)
    sa_deck_shade(im, *((la, lb + 1) if east else (la - 1, lb)))
    sa_cast(im, flight)
    return im


def tanabata(variant):
    if variant == 'a':
        im, d = canvas(1, 3)             # 32 x 96
        sh = (12, 10)
        pole, nodes = (6, 10), range(18, 92, 13)
    else:
        im, d = canvas(3, 3)             # 96 x 96: a pair on a cross pole; the pole stands in the middle cell
        sh = (48, 12)
        pole, nodes = (48, 6), range(16, 92, 13)
    px_, top = pole
    for k, c in enumerate((SA_BAM_HI, SA_BAM, SA_BAM_LO)):        # the bamboo pole
        d.rectangle([px_ - 1 + k, top, px_ - 1 + k, 92], fill=c)
    for y in nodes:
        d.rectangle([px_ - 1, y, px_ + 1, y], fill=SA_BAM_DK)
    if variant == 'a':
        tip = sa_seg(6, 10, 10, 5) + sa_seg(10, 5, 18, 4)        # the tip, bent by the weight
        for x, y in tip:
            d.point((x, y - 1), fill=SA_BAM_HI)
        for x, y in tip:
            d.rectangle([x, y, x, y + 1], fill=SA_BAM)
        leaves = ((9, 2), (12, 0), (2, 7), (1, 13))
    else:
        for x, y in sa_seg(12, 10, 84, 7):                        # the cross pole
            d.point((x, y - 1), fill=SA_BAM_HI); d.point((x, y), fill=SA_BAM); d.point((x, y + 1), fill=SA_BAM_LO)
        leaves = ((51, 2), (42, 3), (8, 6), (84, 3))
    for x, y in leaves:
        d.rectangle([x, y, x + 1, y], fill=SA_BAM_LO); d.rectangle([x + 2, y + 1, x + 3, y + 1], fill=SA_BAM_DK)
    if variant == 'a':
        d.rectangle([18, 4, 18, 8], fill=SA_TILE_LO)              # the string
        sa_kusudama(d, 18, 8, SA_KUSU_PINK, r=7, length=58, n=7)
        d.rectangle([2, 90, 10, 93], fill=SA_STEEL_LO); d.rectangle([2, 90, 10, 90], fill=SA_STEEL)
    else:
        d.rectangle([22, 10, 22, 13], fill=SA_TILE_LO); d.rectangle([74, 8, 74, 14], fill=SA_TILE_LO)
        sa_kusudama(d, 22, 13, SA_KUSU_BLUE, length=52)
        sa_kusudama(d, 74, 14, SA_KUSU_MOSS, length=46)
        wishes = ((SA_WHITE, SA_STEEL), (SA_GOLD, SA_GOLD_LO), (SA_PINK, SA_PINK_LO), (SA_WHITE, SA_STEEL))
        for i, x in enumerate(range(36, 62, 4)):                  # paper strips of wishes on the pole
            if x != 48:
                paper, fold = wishes[i % 4]
                y0, y1 = 12 + i % 2 * 3, 22 + i % 3 * 3
                d.rectangle([x, y0, x, y1], fill=paper); d.rectangle([x + 1, y0, x + 1, y1], fill=fold)
        d.rectangle([43, 90, 53, 93], fill=SA_STEEL_LO); d.rectangle([43, 90, 53, 90], fill=SA_STEEL)
    outline(im)
    cx, hw = sh
    sa_cast(im, [(cx - hw + inset, 88 + j, cx + hw - inset, 88 + j, 90) for j, inset in enumerate((4, 1, 0, 0, 1, 4))])
    return im


# ==============================================================================
# Downtown / Jozenji-dori
# ==============================================================================
# ---- the house look (#343): the downtown pieces in the sheets' colours, rectangles and pixels only ----
D_KEYAKI_GOLD = [rgb(c) for c in 'f3d890 f3d890 c6a663 c6a663 c6a663 a7843b a7843b 93c297 508582 425faa 3c396d'.split()]
D_KEYAKI_RUSSET = [rgb(c) for c in 'f6a583 f6a583 ce6a42 ce6a42 ce6a42 aa4d31 aa4d31 6c8e7f 508582 314b8e 3c396d'.split()]
D_GREY, D_GREY_HI, D_GREY_TOP, D_GREY_LO = rgb('848295'), rgb('a4b0b5'), rgb('dae2e4'), rgb('575f79')   # bark, granite, steel
D_BRONZE, D_BRONZE_HI, D_BRONZE_LO = rgb('7f513b'), rgb('a68777'), rgb('594b45')                      # bronze, wood
D_SLATE, D_SLATE_HI, D_SLATE_LO = rgb('5b6c79'), rgb('698592'), rgb('444f5e')
D_CHAR, D_CHAR_HI, D_CHAR_LO = rgb('2a2636'), rgb('47485d'), rgb('191c2a')                            # charred cedar
D_PAPER, D_PAPER_HI, D_PAPER_JOINT, D_PAPER_LO = rgb('e4cecc'), rgb('fafcfd'), rgb('d7b6ab'), rgb('be9e8c')
D_RED, D_RED_HI, D_RED_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
D_GOLD, D_GOLD_LO = rgb('c6a663'), rgb('a7843b')                                                    # the pack's dim gold
D_INDIGO, D_INDIGO_HI, D_INDIGO_LO = rgb('314b8e'), rgb('4b6396'), rgb('172459')
D_SAGE_HI, D_SAGE, D_SAGE_LO, D_SAGE_DK = rgb('b1dfdc'), rgb('93c297'), rgb('6c8e7f'), rgb('508582')
D_GREEN, D_GREEN_HI, D_GREEN_LO = rgb('395050'), rgb('506b6b'), rgb('2e4040')
D_SKIN, D_EMBER, D_GLASS_LO = rgb('f6a583'), rgb('ce6a42'), rgb('2a3151')
D_INK = hl.INK


def bough(d, pts, w, base, hi, lo):
    """A limb through pts, w wide, a rectangle a step: its west (or top) pixel lit, its east (or bottom) one dark."""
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


def kawara(im, x0, y0, x1, y1):
    """The pack's tiled roof seen from above, its courses counted from y0."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = roof_tile(x, y - y0)


def slab_roof(im, x0, y0, x1, y1):
    """A flat roof seen from above: a 3 px steel coping lit from the upper left, a dark line inside it,
    slate panels 9 wide with staggered joints, the row under the top coping lit."""
    hl.fill(im, (x0, y0, x1, y1), D_GREY_HI)
    hl.fill(im, (x0, y0, x1, y0), D_GREY_TOP); hl.fill(im, (x0, y0, x0, y1), D_GREY_TOP)
    hl.fill(im, (x0, y1, x1, y1), D_GREY); hl.fill(im, (x1, y0, x1, y1), D_GREY)
    hl.fill(im, (x0 + 3, y0 + 3, x1 - 3, y1 - 3), D_SLATE_LO)
    px = im.load()
    for y in range(y0 + 4, y1 - 3):
        for x in range(x0 + 4, x1 - 3):
            r = y - y0 - 4
            joint = r % 8 == 7 or (x - x0 - 4 + (4 if r // 8 % 2 else 0)) % 9 == 8
            px[x, y] = D_SLATE_LO if joint else (D_SLATE_HI if r == 0 else D_SLATE)


def on_shade(im, cx, y, w):
    """The sprite, outlined, over its ground shade (2a3151 at alpha 90, as maple() has): the shade gets no ink."""
    hl.outline(im)
    out = hl.canvas(*im.size)
    ground_shade(ImageDraw.Draw(out), cx, y, w)
    out.alpha_composite(im)
    return out


def akachochin(d, x0, y0, x1, y1):
    """A red paper lantern: lit down its west side, dark down its east, ribbed, capped in ink."""
    d.rectangle([x0, y0 + 1, x1, y1 - 1], fill=D_RED)
    d.rectangle([x0, y0 + 1, x0, y1 - 1], fill=D_RED_HI); d.rectangle([x1, y0 + 1, x1, y1 - 1], fill=D_RED_LO)
    for y in range(y0 + 4, y1 - 1, 4):
        d.rectangle([x0 + 1, y, x1 - 1, y], fill=D_RED_LO)
    d.rectangle([x0 + 1, y0, x1 - 1, y0], fill=D_INK); d.rectangle([x0 + 1, y1, x1 - 1, y1], fill=D_INK)


def zelkova(variant):
    """A keyaki: a smooth grey trunk that forks low into a vase of rising
    limbs, a broad dome of small leaves gone gold (or russet), the ramp
    shading through green and teal into blue and purple underneath."""
    im, d = canvas(3, 4)                 # 96 x 128
    cx, base = 48, 122
    if variant == 'a':
        tw, top, flare = 9, 86, (8, 7, 7, 6, 6, 5, 5, 5)
        boughs = (([(cx - 2, 90), (30, 62), (18, 44)], 5), ([(cx - 1, 88), (40, 56), (36, 30)], 5),
                  ([(cx + 1, 88), (56, 56), (60, 28)], 5), ([(cx + 2, 90), (66, 64), (80, 46)], 5),
                  ([(cx, 86), (48, 50), (48, 22)], 4))
        clumps = ((20, 62, 11, 8), (76, 64, 11, 8), (32, 56, 12, 8), (64, 57, 12, 8), (14, 51, 13, 11),
                  (82, 53, 13, 11), (48, 46, 16, 11), (26, 36, 17, 13), (70, 36, 17, 13), (48, 25, 21, 14),
                  (34, 16, 15, 10), (62, 15, 15, 10), (48, 10, 13, 8))
        ramp, seed, shade_w, leaves, spread = D_KEYAKI_GOLD, 3, 30, (D_GOLD, D_GOLD_LO), 25
    else:
        tw, top, flare = 7, 80, (6, 5, 5, 4, 4, 4, 4)
        boughs = (([(47, 84), (38, 58), (32, 40)], 4), ([(48, 82), (46, 50), (44, 24)], 4),
                  ([(49, 84), (58, 56), (64, 36)], 4))
        clumps = ((34, 58, 9, 7), (62, 58, 9, 7), (48, 45, 12, 9), (30, 46, 12, 10), (66, 44, 12, 10),
                  (40, 30, 14, 11), (58, 28, 14, 11), (48, 17, 15, 11), (48, 9, 11, 7))
        ramp, seed, shade_w, leaves, spread = D_KEYAKI_RUSSET, 11, 22, (D_EMBER, D_RED), 17
    l = cx - tw // 2
    d.rectangle([l, top, l + tw - 1, base], fill=D_GREY)
    d.rectangle([l, top, l, base], fill=D_GREY_HI); d.rectangle([l + tw - 1, top, l + tw - 1, base], fill=D_GREY_LO)
    for k, hw in enumerate(flare):                                # the root flare, up from the foot
        d.rectangle([cx - hw, base - k, cx + hw, base - k], fill=D_GREY)
        d.point((cx - hw, base - k), fill=D_GREY_HI); d.point((cx + hw, base - k), fill=D_GREY_LO)
    for y in range(top + 4, base - 10, 7):                        # the bark's flaking plates
        d.point((cx - 1, y), fill=D_GREY_LO); d.point((cx + 1, y + 3), fill=D_GREY_TOP)
    for pts, w in boughs:
        bough(d, pts, w, D_GREY, D_GREY_HI, D_GREY_LO)
    foliage(im, clumps, ramp, seed)
    im = on_shade(im, cx, base - 3, shade_w)
    px = im.load()
    for y in range(120, 124):                                     # fallen leaves in the shade
        for x in range(cx - spread, cx + spread + 1):
            if px[x, y][3] == 90 and speck(x, y, 5) < 9:
                px[x, y] = leaves[speck(x, y, 6) % 2]
    return im


def jozenji_statue():
    """A bronze for the avenue's median, 2x3: a dancer on a granite block, the
    left arm flung up, the right held out with a bird on the hand, striding."""
    im, d = canvas(2, 3)                 # 64 x 96
    for y in range(68, 90):                                       # the granite block: courses, staggered stones
        for x in range(13, 51):
            r = y - 68
            joint = r % 11 == 10 or (x - 13 + (9 if r // 11 % 2 else 0)) % 19 == 18
            d.point((x, y), fill=D_GREY if joint else D_GREY_HI)
    d.rectangle([13, 68, 13, 89], fill=D_GREY_TOP); d.rectangle([47, 68, 50, 89], fill=D_GREY)
    d.rectangle([11, 64, 52, 66], fill=D_GREY_TOP); d.rectangle([11, 67, 52, 67], fill=D_GREY)          # the cap
    d.rectangle([10, 90, 53, 92], fill=D_GREY); d.rectangle([10, 90, 53, 90], fill=D_GREY_HI)            # the foot
    d.rectangle([10, 92, 53, 92], fill=D_GREY_LO)
    d.rectangle([24, 75, 39, 82], fill=D_BRONZE_LO)                                                     # the plate
    d.rectangle([26, 77, 37, 77], fill=D_GOLD); d.rectangle([26, 80, 34, 80], fill=D_GOLD_LO)
    B, H, L = D_BRONZE, D_BRONZE_HI, D_BRONZE_LO
    d.rectangle([24, 61, 40, 63], fill=L); d.rectangle([24, 61, 40, 61], fill=B)                     # the base plate
    bough(d, [(27, 61), (29, 52), (31, 44)], 4, B, H, L)          # the standing leg
    bough(d, [(39, 60), (37, 52), (34, 44)], 4, B, H, L)          # the trailing leg, on its toe
    for y in range(35, 47):                                       # the hips, a short skirt swung out
        x0, x1 = 29 - (y - 35) * 3 // 11, 37 + (y - 35) * 2 // 11
        d.rectangle([x0, y, x1, y], fill=B); d.point((x0, y), fill=H); d.point((x1, y), fill=L)
    d.rectangle([27, 47, 39, 47], fill=L)
    d.rectangle([29, 24, 36, 36], fill=B)                         # the torso
    d.rectangle([29, 24, 29, 35], fill=H); d.rectangle([36, 25, 36, 36], fill=L)
    d.rectangle([30, 30, 35, 30], fill=L)
    bough(d, [(30, 26), (24, 19), (21, 8)], 3, B, H, L)           # the left arm, flung up
    d.rectangle([20, 5, 22, 8], fill=H)
    bough(d, [(36, 26), (43, 24), (49, 19)], 3, B, H, L)          # the right arm, held out
    for y, x0, x1 in ((14, 51, 52), (15, 50, 56), (16, 49, 54), (17, 48, 53), (18, 50, 55), (19, 50, 54)):
        d.rectangle([x0, y, x1, y], fill=B)                       # the bird on her hand
    d.rectangle([50, 15, 52, 15], fill=H); d.rectangle([50, 18, 54, 18], fill=L); d.point((54, 15), fill=D_GOLD)
    d.rectangle([31, 21, 34, 24], fill=L)                         # the neck
    for y, x0, x1 in ((13, 31, 34), (14, 30, 35), (15, 29, 36), (16, 29, 36), (17, 29, 36), (18, 29, 36),
                      (19, 29, 36), (20, 30, 35), (21, 31, 34)):  # the head, turned up to the bird
        d.rectangle([x0, y, x1, y], fill=B)
        d.point((x0, y), fill=H if y < 18 else B); d.point((x1, y), fill=L)
    d.rectangle([28, 13, 31, 17], fill=L); d.rectangle([26, 15, 30, 18], fill=L)                     # hair in a knot
    d.point((27, 15), fill=B)
    for x, y in ((31, 40), (33, 43), (30, 28), (28, 55), (38, 56), (33, 19)):                      # verdigris in the folds
        d.point((x, y), fill=D_SAGE_DK)
    return on_shade(im, 32, 90, 26)


def coals(d, x0, y0, x1, y1):
    """A charcoal bed under a mesh: black with pieces glowing."""
    d.rectangle([x0, y0, x1, y1], fill=SOOT)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            k = h3(x, y, 8)
            if k < 70:
                d.point((x, y), fill=COAL if k < 30 else EMBER)
            elif k < 82:
                d.point((x, y), fill=AMBER)


def gyutan():
    """A gyutan grill, 4x4: a kawara roof seen from above, charred cedar
    boards, a black name board lettered in dim gold, a steel flue and its
    smoke; below, the grill window with its cook and coals, paper doors
    under a dark red noren, a red lantern and the menu."""
    im, d = canvas(4, 4)                 # 128 x 128
    kawara(im, 2, 7, 125, 26)                                     # the roof, seen from above
    d.rectangle([2, 4, 125, 6], fill=roof_tile(0, 0)); d.rectangle([2, 4, 125, 4], fill=D_GREEN)    # the ridge cap
    d.rectangle([2, 27, 125, 27], fill=D_INK)
    for x in range(4, 124):                                       # the upper wall: charred cedar boards
        for y in range(28, 72):
            k = (x - 4) % 6
            c = D_CHAR_LO if k == 5 else (D_CHAR_HI if k == 0 else D_CHAR)
            if k not in (0, 5) and speck(x // 6, y // 2, 6) < 12:
                c = D_CHAR_LO                                     # the alligator skin of the burn
            d.point((x, y), fill=c)
    d.rectangle([4, 28, 123, 29], fill=D_CHAR_LO)                 # the eave's shadow
    d.rectangle([20, 32, 83, 62], fill=D_CHAR_LO)                 # the name board: gold on black
    d.rectangle([20, 32, 83, 62], outline=D_GOLD); d.rectangle([22, 34, 81, 60], outline=D_GOLD_LO)
    for ch, x in (('牛', 28), ('タ', 46), ('ン', 64)):
        hl.text(im, x, 41, ch, D_GOLD)
    d.rectangle([90, 34, 99, 60], fill=D_RED)                     # an upright tab: charcoal-grilled
    d.rectangle([90, 34, 90, 60], fill=D_RED_HI); d.rectangle([99, 34, 99, 60], fill=D_RED_LO)
    for y in (38, 45, 52):
        d.rectangle([93, y, 96, y + 3], fill=D_PAPER)
    # ---- the flue up the east side, and its smoke ---------------------------------
    d.rectangle([104, 12, 111, 76], fill=D_GREY)
    d.rectangle([104, 12, 104, 76], fill=D_GREY_HI); d.rectangle([110, 12, 111, 76], fill=D_GREY_LO)
    for y in (22, 40, 58):
        d.rectangle([104, y, 111, y], fill=D_GREY_LO)
    d.rectangle([102, 10, 113, 13], fill=D_GREY); d.rectangle([102, 10, 113, 10], fill=D_GREY_HI)
    for x0, y0, x1, y1 in ((105, 6, 110, 9), (108, 3, 114, 7), (113, 1, 119, 4), (118, 3, 122, 5)):   # opaque, stepped
        d.rectangle([x0, y0, x1, y1], fill=D_GREY_TOP); d.rectangle([x0, y1, x1, y1], fill=D_GREY_HI)
    # ---- the pent roof over the front: two courses of kawara, a gilt-dotted eave ---
    kawara(im, 1, 72, 126, 82)
    for x in range(3, 126, 5):
        d.point((x, 82), fill=D_GOLD)
    d.rectangle([1, 83, 126, 83], fill=D_INK)
    # ---- the ground floor ------------------------------------------------------------
    d.rectangle([6, 84, 121, 122], fill=D_CHAR_LO)
    for x in (6, 62, 92, 118):                                    # posts
        d.rectangle([x, 84, x + 3, 122], fill=D_CHAR)
        d.rectangle([x, 84, x, 122], fill=D_CHAR_HI)
    # the grill window (cells 0-1), open: the hood's lamp, the cook, the mesh, slices of tongue, the coals
    d.rectangle([10, 88, 61, 116], fill=D_CHAR)
    d.rectangle([10, 88, 61, 90], fill=D_GOLD); d.rectangle([10, 90, 61, 90], fill=D_GOLD_LO)
    d.rectangle([29, 91, 37, 94], fill=D_PAPER_HI); d.rectangle([29, 94, 37, 94], fill=D_GREY_TOP)  # the cook, in whites
    d.rectangle([30, 95, 36, 99], fill=D_SKIN); d.point((31, 97), fill=D_INK); d.point((35, 97), fill=D_INK)
    d.rectangle([25, 100, 41, 106], fill=D_PAPER_HI)
    d.rectangle([38, 100, 41, 106], fill=D_GREY_TOP); d.rectangle([25, 106, 41, 106], fill=D_GREY_TOP)
    d.rectangle([42, 102, 47, 104], fill=D_SKIN)                  # an arm, turning a slice
    d.rectangle([12, 108, 59, 108], fill=D_GREY)                  # the mesh
    for x in range(16, 56, 9):                                    # slices of tongue on it
        d.rectangle([x, 106, x + 4, 107], fill=D_RED_HI); d.point((x + 1, 106), fill=D_SKIN)
    for y in range(110, 116):                                     # the coal bed
        for x in range(12, 60):
            k = speck(x, y, 8)
            d.point((x, y), fill=D_EMBER if k < 22 else (D_RED if k < 55 else D_CHAR_LO))
    for x in range(12, 60, 3):
        d.point((x, 109), fill=D_GREY)
    d.rectangle([10, 116, 61, 122], fill=D_CHAR); d.rectangle([10, 116, 61, 116], fill=D_CHAR_HI)
    # the door (cell 2): paper leaves under a short noren
    d.rectangle([66, 88, 91, 122], fill=D_CHAR)
    for x0 in (67, 79):
        d.rectangle([x0, 96, x0 + 11, 121], fill=D_PAPER)
        for x in range(x0, x0 + 12, 3):
            d.rectangle([x, 96, x, 121], fill=D_BRONZE_LO)
        for y in range(96, 122, 5):
            d.rectangle([x0, y, x0 + 11, y], fill=D_BRONZE_LO)
        d.rectangle([x0 + 11, 96, x0 + 11, 121], fill=D_BRONZE_LO)
    d.rectangle([64, 85, 93, 85], fill=D_GOLD_LO)                 # the noren's rod
    for k in range(3):
        x0 = 65 + k * 9 + (1 if k else 0)
        d.rectangle([x0, 86, x0 + 8, 98 + (k % 2)], fill=D_RED_LO)
        d.rectangle([x0, 86, x0, 98 + (k % 2)], fill=D_RED)
    hl.text(im, 73, 87, '牛', D_PAPER)
    # the east bay (cell 3): a red lantern, the menu, a stack of charcoal sacks
    akachochin(d, 96, 88, 104, 103)
    d.rectangle([110, 92, 117, 108], fill=D_PAPER); d.rectangle([110, 92, 117, 92], fill=D_PAPER_HI)
    for y in (95, 98, 101, 104):
        d.rectangle([112, y, 115, y], fill=D_PAPER_LO)
    d.rectangle([96, 110, 112, 121], fill=D_PAPER_LO); d.rectangle([96, 110, 112, 110], fill=D_PAPER)
    d.rectangle([96, 115, 112, 115], fill=D_BRONZE_LO); d.rectangle([104, 110, 104, 121], fill=D_BRONZE_LO)
    d.rectangle([4, 122, 123, 126], fill=D_GREY); d.rectangle([4, 122, 123, 122], fill=D_GREY_HI)   # the step
    d.rectangle([4, 126, 123, 126], fill=D_GREY_LO)
    hl.outline(im)
    return im


def edamame(d, x, y, c=D_SAGE_DK, hi=D_SAGE):
    """A pod: three beans in a row."""
    d.rectangle([x, y + 1, x + 9, y + 3], fill=c)
    for k in range(3):
        d.rectangle([x + k * 3 + 1, y, x + k * 3 + 2, y + 4], fill=c)
        d.point((x + k * 3 + 1, y + 1), fill=hi)
    d.point((x + 10, y + 2), fill=c)


def zunda():
    """A zunda sweet shop, 3x3: a slate roof seen from above, sage courses, a
    ZUNDA board with pods, a striped awning, the window with its clerk, shakes
    and plates of mochi, a glass door under a short green noren."""
    im, d = canvas(3, 3)                 # 96 x 96
    slab_roof(im, 3, 2, 92, 15)
    d.rectangle([62, 4, 76, 11], fill=D_SAGE_DK)                  # a roof vent
    d.rectangle([62, 4, 76, 4], fill=D_SAGE_LO); d.rectangle([62, 4, 62, 11], fill=D_SAGE_LO)
    d.rectangle([62, 11, 76, 11], fill=D_GREEN); d.rectangle([76, 4, 76, 11], fill=D_GREEN)
    d.rectangle([5, 16, 90, 90], fill=D_SAGE)                     # the wall, in sage courses
    for y in range(23, 90, 8):
        d.rectangle([5, y, 90, y], fill=D_SAGE_LO)
    d.rectangle([5, 16, 5, 90], fill=D_SAGE_HI); d.rectangle([84, 16, 90, 90], fill=D_SAGE_LO)
    d.rectangle([8, 18, 87, 35], fill=D_PAPER); d.rectangle([8, 18, 87, 18], fill=D_PAPER_HI)        # the board
    d.rectangle([8, 18, 87, 35], outline=D_SAGE_DK)
    for i, ch in enumerate('ZUNDA'):
        hl.text(im, 30 + i * 10, 22, ch, D_GREEN)
    edamame(d, 11, 21); edamame(d, 13, 28, D_GREEN)
    for x in range(3, 93):                                        # the awning: green and white scallops
        stripe = ((x - 3) // 6) % 2
        for y in range(38, 46):
            d.point((x, y), fill=(D_SAGE_DK if y > 43 else D_SAGE_LO) if stripe else (D_PAPER if y > 43 else D_PAPER_HI))
        if (x - 3) % 6 in (1, 2, 3, 4):
            d.point((x, 46), fill=D_SAGE_DK if stripe else D_PAPER)
    # the window (cells 0-1): the clerk before dark glass, shakes, plates of zunda mochi
    d.rectangle([9, 50, 55, 84], fill=D_PAPER_HI)
    dark_pane(d, 10, 51, 54, 73)
    d.rectangle([32, 51, 32, 73], fill=D_PAPER_HI)
    d.rectangle([33, 52, 45, 56], fill=D_SAGE_DK); d.rectangle([33, 52, 45, 52], fill=D_SAGE_LO)    # the clerk's cap
    d.rectangle([34, 57, 44, 66], fill=D_SKIN); d.point((36, 60), fill=D_INK); d.point((41, 60), fill=D_INK)
    d.rectangle([31, 66, 47, 73], fill=D_SAGE); d.rectangle([31, 66, 47, 66], fill=D_SAGE_HI)       # the apron
    for x0, y0 in ((14, 58), (22, 62)):                           # zunda shakes
        d.rectangle([x0, y0, x0 + 5, 73], fill=D_PAPER_HI); d.rectangle([x0, y0, x0 + 5, y0 + 3], fill=D_SAGE)
        d.rectangle([x0 + 5, y0 + 4, x0 + 5, 73], fill=D_PAPER)
    d.rectangle([17, 53, 17, 57], fill=D_RED)
    d.rectangle([10, 74, 54, 83], fill=D_PAPER); d.rectangle([10, 74, 54, 74], fill=D_PAPER_HI)     # the counter
    for x in (13, 24, 45):                                        # mochi under green paste, on plates
        d.rectangle([x - 1, 80, x + 8, 81], fill=D_PAPER_HI); d.rectangle([x - 1, 82, x + 8, 82], fill=D_PAPER_JOINT)
        for k in range(3):
            d.rectangle([x + k * 3, 77, x + k * 3 + 1, 79], fill=D_SAGE)
            d.point((x + k * 3, 77), fill=D_SAGE_HI)
    # the door (cell 2): dark glass under a short green noren with a pod on it
    d.rectangle([62, 50, 85, 90], fill=D_PAPER_HI)
    dark_pane(d, 63, 61, 84, 89)
    d.rectangle([73, 61, 73, 89], fill=D_PAPER_HI)
    d.rectangle([63, 51, 84, 60], fill=D_SAGE_DK); d.rectangle([63, 51, 84, 51], fill=D_SAGE_LO)
    d.rectangle([70, 52, 70, 60], fill=D_GREEN); d.rectangle([77, 52, 77, 60], fill=D_GREEN)
    edamame(d, 66, 54, D_SAGE_HI, D_PAPER_HI)
    d.point((71, 76), fill=D_PAPER); d.point((75, 76), fill=D_PAPER)
    d.rectangle([5, 84, 61, 90], fill=D_PAPER); d.rectangle([5, 84, 61, 84], fill=D_PAPER_HI)       # the stall riser
    for x in range(8, 60, 6):
        d.rectangle([x, 86, x + 3, 88], fill=D_SAGE)
    d.rectangle([3, 90, 92, 94], fill=D_GREY); d.rectangle([3, 90, 92, 90], fill=D_GREY_HI)          # the step
    d.rectangle([3, 94, 92, 94], fill=D_GREY_LO)
    hl.outline(im)
    return im


def arcade_gate():
    """The mouth of the covered street: two tall clad pylons carrying the
    gable end of a pitched glass roof, the name board right across between
    them, banners and a kusudama hung in the head of the opening. A tall
    rectangular portal, not an arch."""
    im, d = canvas(4, 5)                 # 128 x 160
    cx = 64
    # ---- the glazed gable: dark glass with a slanted glare ------------------------------
    for y in range(6, 41):
        half = ((y - 5) * 124 + 35) // 70
        for u in range(-half, half):
            x, west = cx + u, u < 0
            if 2 * half - abs(2 * u + 1) < 7:
                c = SA_WHITE if west else SA_STEEL                # the rake
            elif u % 14 in (0, 13) or (40 - y) % 12 == 0:
                c = SA_STEEL_HI if west else SA_STEEL_LO          # mullions and transoms
            elif (40 - y) % 12 == 11:
                c = SA_GLASS_LO
            else:
                c = SA_GLARE if (x + y) % 11 == 0 else SA_GLASS
            d.point((x, y), fill=c)
    d.rectangle([61, 2, 66, 7], fill=SA_STEEL_HI); d.rectangle([64, 2, 66, 7], fill=SA_STEEL)
    d.rectangle([62, 0, 65, 1], fill=SA_GOLD)
    d.rectangle([0, 40, 127, 45], fill=SA_STEEL_HI)               # the tie beam the roof springs from
    d.rectangle([0, 40, 127, 40], fill=SA_WHITE)
    d.rectangle([0, 44, 127, 44], fill=SA_STEEL); d.rectangle([0, 45, 127, 45], fill=SA_STEEL_LO)
    for x in range(6, 124, 10):
        d.point((x, 42), fill=SA_STEEL_LO)
    # ---- the pylons -------------------------------------------------------------------
    for x0 in (3, 110):
        sa_face(d, x0, 46, x0 + 14, 152, SA_STEEL_HI, SA_WHITE, SA_STEEL_LO)
        d.rectangle([x0 + 11, 46, x0 + 13, 152], fill=SA_STEEL)
        d.rectangle([x0, 46, x0 + 14, 46], fill=SA_STEEL)
        for y in range(64, 150, 22):
            d.rectangle([x0 + 1, y, x0 + 14, y], fill=SA_STEEL_LO)
        for y in (50, 144):
            d.rectangle([x0, y, x0 + 14, y + 1], fill=SA_GOLD); d.rectangle([x0, y + 2, x0 + 14, y + 2], fill=SA_GOLD_LO)
        d.rectangle([x0 + 3, 98, x0 + 10, 126], fill=SA_NAVY)     # a poster case
        d.rectangle([x0 + 4, 99, x0 + 9, 110], fill=SA_GOLD); d.rectangle([x0 + 4, 113, x0 + 9, 125], fill=SA_RED)
        for y in (103, 106):
            d.rectangle([x0 + 5, y, x0 + 8, y], fill=SA_GOLD_LO)
        for y in (118, 121):
            d.rectangle([x0 + 5, y, x0 + 8, y], fill=SA_RED_LO)
        d.rectangle([x0 - 2, 150, x0 + 16, 155], fill=SA_STEEL_LO); d.rectangle([x0 - 2, 150, x0 + 16, 150], fill=SA_STEEL)
    # ---- the name board right across, gold on indigo ------------------------------------
    d.rectangle([18, 46, 109, 71], fill=SA_GOLD_LO)
    d.rectangle([19, 47, 108, 70], fill=SA_IND_LO)
    d.rectangle([19, 47, 108, 48], fill=SA_NAVY)                  # the beam's shade
    d.rectangle([19, 69, 108, 70], fill=SA_IND)
    spaced(im, 22, 52, 'クリスロード', SA_GOLD, SA_NAVY, 14)          # Clis Road, the real arcade (#529)
    d.rectangle([18, 72, 109, 74], fill=SA_STEEL_LO); d.rectangle([18, 72, 109, 72], fill=SA_STEEL_HI)
    for x in range(21, 108, 6):                                   # bulbs along the board's foot
        d.point((x, 73), fill=SA_GOLD)
    # ---- what hangs in the head of the opening -------------------------------------------
    banners = ((SA_RED, SA_RED_HI, SA_RED_LO), (SA_GOLD, SA_GOLD_HI, SA_GOLD_LO),
               (SA_MOSS_LO, SA_MOSS, SA_MOSS_DK), (SA_RED, SA_RED_HI, SA_RED_LO))
    for (c, hi, lo), x in zip(banners, (22, 36, 84, 98)):
        d.rectangle([x, 75, x + 7, 101], fill=c)
        d.rectangle([x, 102, x + 2, 102], fill=c); d.rectangle([x + 5, 102, x + 7, 102], fill=c)   # the notched tail
        d.rectangle([x, 103, x + 1, 104], fill=c); d.rectangle([x + 6, 103, x + 7, 104], fill=c)
        d.rectangle([x, 75, x, 104], fill=hi); d.rectangle([x + 7, 75, x + 7, 104], fill=lo)
        for y in (79, 85, 91):
            d.rectangle([x + 2, y, x + 5, y + 3], fill=SA_TILE_HI)
    sa_kusudama(d, cx, 75, SA_KUSU_PINK, r=7, length=36, n=9)
    outline(im)
    return im


def arcade_roof():
    """A length of the arcade's pitched glass roof, 4x4, on a short steel
    post each side: the two falls seen from above and the south (the west one
    lit), a ridge and rafters in pale steel, like a station canopy. Its
    glass is nearly clear, so the floor and whoever walks on it show. It is drawn two cells above the ground
    (the height of the deck), over its own row and the row south of it, so
    pieces stand every second row behind the gate and make one roof."""
    im, d = canvas(4, 4)                 # 128 x 128
    for x0 in (2, 120):                                           # the posts
        sa_face(d, x0, 91, x0 + 5, 120, SA_STEEL_HI, SA_WHITE, SA_STEEL_LO)
        d.rectangle([x0 + 4, 91, x0 + 4, 120], fill=SA_STEEL)
        d.rectangle([x0 - 1, 119, x0 + 6, 123], fill=SA_STEEL_LO); d.rectangle([x0 - 1, 119, x0 + 6, 119], fill=SA_STEEL)
        d.rectangle([x0, 100, x0 + 5, 101], fill=SA_GOLD)
    west_pane, east_pane, glare = SA_BLUE_ICE[:3] + (70,), SA_BLUE_PALE[:3] + (95,), SA_WHITE[:3] + (130,)
    edge = {}
    for x in range(2, 126):
        ys = 77 + (28 * abs(2 * x - 127) + 123) // 246            # the roof's south edge at this x: a low pitch
        edge[x] = ys
        west = x < 64
        for y in range(ys - 64, ys):
            v = y - (ys - 64)
            if x < 6:
                c = SA_STEEL if x == 5 else SA_STEEL_HI           # the eave beams the posts carry
            elif x > 121:
                c = SA_STEEL_LO if x == 122 else SA_STEEL
            elif 61 <= x <= 66:
                c = SA_WHITE if x < 63 else (SA_STEEL if x < 65 else SA_STEEL_LO)      # the ridge
            elif v % 16 == 0 or x in (33, 94):
                c = SA_STEEL_HI if west else SA_STEEL             # rafters across each fall, one purlin
            elif (x + v) % 16 == 5 and v % 16 not in (1, 15):
                c = glare                                         # the panes stay see-through
            else:
                c = west_pane if west else east_pane
            d.point((x, y), fill=c)
    for x in (20, 46, 80, 106):                                   # lamps hung under the rafters
        d.rectangle([x, edge[x] - 2, x + 3, edge[x] - 1], fill=SA_GOLD)
    outline(im)
    px = im.load()
    for x in range(1, 127):                                       # no ink where the next piece north joins
        ys = edge.get(x, edge.get(x + 1, edge.get(x - 1)))
        for y in (ys - 65, ys - 66):
            if 0 <= y and px[x, y] == INK and 6 <= x <= 121:
                px[x, y] = CLEAR
    return im


# ==============================================================================
# Samurai quarter: black lacquer and gold
# ==============================================================================
def gold_band(d, x0, y, x1, h=2):
    d.rectangle([x0, y, x1, y + h - 1], fill=S_GILT)
    d.point((x0, y), fill=S_GILT_HI)
    if h > 1:
        d.rectangle([x0, y + h - 1, x1, y + h - 1], fill=S_GILT_LO)


def lq_post(d, x0, y0, x1, y1, bands=True):
    """A black-lacquer post lit down its west arris, with gilt bands if asked."""
    d.rectangle([x0, y0, x1, y1], fill=S_LQ)
    d.rectangle([x0, y0, x0, y1], fill=S_LQ_EDGE)
    d.rectangle([x1, y0, x1, y1], fill=S_LQ_LO)
    if x1 - x0 >= 4:
        d.rectangle([x0 + 1, y0, x0 + 1, y1], fill=S_LQ_HI)
    if bands:
        gold_band(d, x0, y0 + 2, x1, 2)
        gold_band(d, x0, y1 - 5, x1, 3)


def taper(d, y0, y1, top, bottom, fill):
    """Rows y0..y1 whose ends run straight from `top` (x0, x1) to `bottom`."""
    n = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = y - y0
        d.rectangle([top[0] + (bottom[0] - top[0]) * t // n, y, top[1] + (bottom[1] - top[1]) * t // n, y], fill=fill)


def samurai_gate():
    im, d = canvas(4, 3)                 # 128 x 96
    copper_roof(d, 1, 126, 12, 33, 13, 8)
    d.rectangle([8, 37, 119, 37], fill=S_LQ_LO)                   # the eave's shadow
    # the lintel: lacquer, gilded ends, the mon
    block(d, 8, 38, 119, 49, S_LQ, S_LQ_EDGE, S_LQ_LO)
    d.rectangle([9, 39, 118, 39], fill=S_LQ_HI)
    for x0 in (8, 114):
        block(d, x0, 38, x0 + 5, 49, S_GILT, S_GILT_HI, S_GILT_LO)
    for x in range(22, 108, 8):                                   # gilt nail covers
        if abs(x - 62) > 10:
            d.rectangle([x, 42, x + 1, 44], fill=S_GILT); d.point((x, 42), fill=S_GILT_HI)
            d.point((x + 1, 45), fill=S_LQ_LO)
    mon(d, 64, 43, 6)
    # the wing walls: a little copper cap, black boards, cut stone
    for x0, x1 in ((2, 13), (114, 125)):
        d.rectangle([x0, 51, x1, 53], fill=S_CU); d.rectangle([x0, 51, x1, 51], fill=S_CU_HI)
        d.rectangle([x0, 54, x1, 54], fill=S_CU_DK)
        lacquer_boards(d, x0, 55, x1, 83, batten=6, off=x0 + 2)
        cut_stone(d, x0, 84, x1, 91, ch=4, bw=8)
    # the posts and the leaves folded back
    for x0 in (14, 104):
        lq_post(d, x0, 50, x0 + 9, 88)
        block(d, x0 - 1, 88, x0 + 10, 92, S_ST, S_ST_HI, S_ST_DK)
    for x0 in (24, 97):
        block(d, x0, 51, x0 + 6, 89, S_LQ_HI, S_LQ_EDGE if x0 == 24 else None, S_LQ_LO)
        for y in range(56, 88, 8):
            d.point((x0 + 2, y), fill=S_GILT); d.point((x0 + 4, y), fill=S_GILT_LO)
        gold_band(d, x0, 68, x0 + 6, 2)
    d.rectangle([31, 50, 96, 52], fill=S_LQ_LO)                   # the shadow under the lintel
    outline(im)
    return im


def fence(kind):
    """One piece of the black board fence. `h` (1x2) runs east-west: a copper
    ridge on a board cap, lapped black boards with battens and gilt nails, on
    two courses of cut stone; `wicket` (1x2) is a roofed side gate, walked
    through. The rest are 1x3, because a fence running NORTH-SOUTH is seen
    end-on: all that shows of it is its cap from above, a narrow copper strip
    between two board edges, a cell and a half up the map from where it
    stands (the fence is as tall as the east-west run). `v` is a length of
    that strip; `end` is the same with the fence's south end under it - the
    copper cap, the board cap, a gilt-banded post, the stone footing, drawn to
    the east-west run's own heights; `corner-e` / `corner-w` end an east-west
    run where the fence turns north: the face stops at a corner post and the
    cap turns up the map over a mitre (`v` goes in the cells above)."""
    tall = kind in ('v', 'end', 'corner-e', 'corner-w')
    im, d = canvas(1, 3 if tall else 2)  # 32 x 96 or 32 x 64
    oy = 32 if tall else 0

    def cap_h(x0, x1, y=oy + 16):
        d.rectangle([x0, y, x1, y], fill=S_CU_HI); d.rectangle([x0, y + 1, x1, y + 1], fill=S_CU)
        for x in range(x0 - x0 % 8, x1 + 1, 8):                   # a seam in the copper every 8px
            if x >= x0:
                d.point((x, y + 1), fill=S_CU_DK)
        d.rectangle([x0, y + 2, x1, y + 6], fill=S_LQ_HI)         # the board cap
        d.rectangle([x0, y + 2, x1, y + 2], fill=S_LQ_EDGE)
        d.rectangle([x0, y + 6, x1, y + 7], fill=S_LQ_LO)         # its foot and its shadow on the boards

    def face(x0, x1):
        lacquer_boards(d, x0, oy + 24, x1, oy + 51, studs=True)
        cut_stone(d, x0, oy + 52, x1, oy + 63)

    # a north-south run from the south and a little west: the stone foot, the boards' lit laps, the copper cap
    STRIP = ((6, S_ST_HI), (7, S_ST), (8, S_LQ_EDGE), (9, S_LQ), (10, S_LQ_LO), (11, S_LQ_EDGE), (12, S_LQ),
             (13, S_LQ_LO), (14, S_CU_HI), (15, S_CU), (16, S_CU), (17, S_CU_LO), (18, S_CU_DK), (19, S_LQ_LO))

    def cap_v(y0, y1):
        for y in range(y0, y1 + 1):
            for x, c in STRIP:
                d.point((x, y), fill=c)
            if y % 8 == 3:                                        # a batten, a gilt nail at each lap
                d.rectangle([8, y, 13, y], fill=S_LQ_HI)
                d.point((9, y), fill=S_GILT_HI); d.point((12, y), fill=S_GILT)
            elif y % 8 == 4:
                d.rectangle([8, y, 13, y], fill=S_LQ_LO)
            if y % 8 == 7:                                        # a seam in the copper
                d.rectangle([14, y, 18, y], fill=S_CU_DK)
            if y % 16 == 15:                                      # a joint in the stone
                d.rectangle([6, y, 7, y], fill=S_ST_DK)

    if kind == 'h':
        cap_h(0, 31); face(0, 31)
    elif kind == 'v':
        cap_v(17, 48)
    elif kind == 'end':
        cap_v(17, 47)
        cap_h(6, 20, 48)                                          # the fence end-on: its copper cap, its board cap
        lq_post(d, 8, 56, 18, 83)
        cut_stone(d, 6, 84, 20, 95, bw=8, seed=2)
        d.rectangle([6, 84, 6, 95], fill=S_ST_HI); d.rectangle([20, 84, 20, 95], fill=S_ST_DK)
    elif kind in ('corner-e', 'corner-w'):
        east = kind == 'corner-e'
        fx0, fx1 = (0, 19) if east else (6, 31)
        cap_v(17, 47)                                             # the run going north
        cap_h(0 if east else 5, 20 if east else 31)               # its copper turns along the east-west cap
        face(fx0, fx1)
        px = fx1 - 5 if east else fx0
        lq_post(d, px, oy + 24, px + 5, oy + 51)                  # the corner post
        d.point((14, 47), fill=S_CU_DK); d.point((15, 48), fill=S_CU_DK)         # the mitre in the copper
    elif kind == 'wicket':
        copper_roof(d, 0, 31, 8, 14, 6, 4, gilt=False)
        d.rectangle([0, 18, 31, 18], fill=S_LQ_LO)                # the eave's shadow
        block(d, 0, 19, 31, 24, S_LQ, S_LQ_EDGE, S_LQ_LO)
        mon(d, 15, 21, 3)
        for x0 in (0, 27):
            lq_post(d, x0, 25, x0 + 4, 60)
            block(d, x0, 60, x0 + 4, 63, S_ST, S_ST_HI, S_ST_DK)
        block(d, 5, 25, 8, 61, S_LQ_HI, S_LQ_EDGE, S_LQ_LO)       # the leaf, folded back
        d.point((6, 34), fill=S_GILT); d.point((6, 44), fill=S_GILT); d.point((6, 54), fill=S_GILT_LO)
    outline(im)
    if tall:                                                      # no ink across a run: pieces stack seamlessly
        px = im.load()
        for x in range(32):
            px[x, 16] = CLEAR
            if kind == 'v':
                px[x, 49] = CLEAR
    return im


def paper_screen(d, x0, y0, x1, y1, cw=5, chh=6):
    """A paper screen in the house look, never lit: a lacquer frame, a lattice,
    cool white paper with the head rail's shadow along its top."""
    d.rectangle([x0, y0, x1, y1], fill=S_LQ)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=S_ST_HI)
    for x in range(x0 + 1 + cw, x1, cw + 1):
        d.rectangle([x, y0 + 1, x, y1 - 1], fill=S_ST)
    for y in range(y0 + 1 + chh, y1, chh + 1):
        d.rectangle([x0 + 1, y, x1 - 1, y], fill=S_ST)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=S_ST_LO)


def engawa(d, x0, x1, y0, y1, open_at=None):
    """A veranda: paper screens behind a timber deck on short posts and stones.
    y0 is the screens' head, y1 the ground; screen `open_at` is slid back on an
    alcove with a scroll."""
    deck = y1 - 12
    n = max(1, (x1 - x0 + 1) // 13)
    for i in range(n):
        a, b = x0 + i * (x1 - x0 + 1) // n, x0 + (i + 1) * (x1 - x0 + 1) // n - 1
        if i == open_at:                                          # the room: an alcove, a scroll, tatami
            d.rectangle([a, y0, b, deck - 1], fill=S_DARK); d.rectangle([a, y0, b, y0 + 1], fill=S_DARK_LO)
            d.rectangle([a + 4, y0 + 4, b - 4, deck - 8], fill=S_ST_HI)
            d.rectangle([a + 4, y0 + 4, b - 4, y0 + 4], fill=S_GILT_LO)
            d.rectangle([a + 4, deck - 8, b - 4, deck - 8], fill=S_GILT_LO)
            for k in range(6):                                    # a brush stroke
                d.rectangle([a + 6 + k, y0 + 8 + k * 2, a + 6 + k, y0 + 9 + k * 2], fill=S_LQ)
            d.rectangle([a + 1, deck - 4, b - 1, deck - 1], fill=S_TH)
            d.rectangle([a + 1, deck - 4, b - 1, deck - 4], fill=S_TH_HI)
        else:
            paper_screen(d, a, y0, b, deck - 1)
    d.rectangle([x0, y0 - 3, x1, y0 - 1], fill=S_LQ); d.rectangle([x0, y0 - 3, x1, y0 - 3], fill=S_LQ_EDGE)
    d.rectangle([x0 - 1, deck, x1 + 1, deck + 3], fill=S_WD)      # the deck, its boards end-on
    d.rectangle([x0 - 1, deck, x1 + 1, deck], fill=S_WD_HI)
    for x in range(x0, x1 + 1, 4):
        d.rectangle([x, deck + 1, x, deck + 3], fill=S_WD_LO)
    d.rectangle([x0 - 1, deck + 4, x1 + 1, deck + 4], fill=S_WD_LO)
    d.rectangle([x0, deck + 5, x1, y1], fill=S_LQ_LO)             # under the floor
    for x in range(x0 + 3, x1 - 2, 14):
        d.rectangle([x, deck + 5, x + 2, y1 - 3], fill=S_WD_LO)
        d.rectangle([x - 1, y1 - 2, x + 3, y1], fill=S_ST); d.rectangle([x - 1, y1 - 2, x + 3, y1 - 2], fill=S_ST_HI)


def entry(d, x0, y0, x1, y1):
    """The way in: one lattice leaf slid back on the dark of the entry (a step
    up into the house, a lamp in dim gold inside), the other closed, under a
    gilt-nailed head."""
    d.rectangle([x0, y0, x1, y1], fill=S_LQ)
    m = (x0 + x1) // 2
    d.rectangle([x0 + 1, y0 + 7, m, y1], fill=S_DARK)             # the open half
    d.rectangle([x0 + 1, y0 + 7, m, y0 + 8], fill=S_DARK_LO)
    d.rectangle([x0 + 3, y1 - 12, m - 2, y1 - 6], fill=S_WD)      # a step up into the house
    d.rectangle([x0 + 3, y1 - 12, m - 2, y1 - 12], fill=S_WD_HI)
    d.rectangle([x0 + 3, y1 - 6, m - 2, y1 - 6], fill=S_WD_LO)
    d.rectangle([x0 + 4, y0 + 13, x0 + 6, y0 + 17], fill=S_GILT)  # the lamp
    d.point((x0 + 5, y0 + 14), fill=S_GILT_HI); d.rectangle([x0 + 4, y0 + 17, x0 + 6, y0 + 17], fill=S_GILT_LO)
    d.rectangle([m + 1, y0 + 7, x1 - 1, y1], fill=S_WD_LO)        # the closed leaf: a timber lattice
    for x in range(m + 2, x1 - 1, 2):
        d.rectangle([x, y0 + 8, x, y1 - 1], fill=S_WD)
    for y in (y0 + 16, y0 + 28):
        d.rectangle([m + 1, y, x1 - 1, y], fill=S_WD_LO)
    d.rectangle([x0, y0, x1, y0 + 6], fill=S_LQ_HI); d.rectangle([x0, y0, x1, y0], fill=S_LQ_EDGE)
    for x in range(x0 + 3, x1 - 1, 5):
        d.point((x, y0 + 3), fill=S_GILT)
    d.rectangle([x0, y0 + 6, x1, y0 + 6], fill=S_GILT_LO)


def step_stone(d, x0, x1, y):
    """The shoe stone before a door: one long pale slab, standing proud."""
    d.rectangle([x0, y, x1, y + 4], fill=rgb('c9ccd4'))
    d.line([(x0, y), (x1, y)], fill=WHITE); d.line([(x0, y + 4), (x1, y + 4)], fill=ASH_DK)
    d.line([(x0, y), (x0, y + 3)], fill=WHITE); d.line([(x1, y + 1), (x1, y + 4)], fill=ASH_LO)


def shoe_stone(d, x0, x1, y):
    """step_stone in the house look: the long slab before a door."""
    block(d, x0, y, x1, y + 4, S_ST, S_ST_HI, S_ST_DK)
    d.rectangle([x0 + 1, y + 3, x1 - 1, y + 3], fill=S_ST_LO)


def samurai_house(variant):
    if variant == 'a':
        im, d = canvas(5, 4)             # 160 x 128: thatch over an engawa, the door, a boarded bay
        thatch_roof(d, 3, 156, 16, 62, 43, 20)
        d.rectangle([8, 68, 151, 120], fill=S_LQ_LO)
        engawa(d, 12, 61, 74, 120, open_at=2)
        entry(d, 66, 72, 93, 116)
        mon(d, 79, 75, 3)
        lacquer_boards(d, 99, 69, 148, 113, studs=True)
        d.rectangle([108, 78, 139, 97], fill=S_LQ_LO)             # a barred window, gilt-framed
        d.rectangle([109, 79, 138, 96], fill=S_DARK); d.rectangle([109, 79, 138, 80], fill=S_DARK_LO)
        for x in range(111, 138, 4):
            d.rectangle([x, 79, x + 1, 96], fill=S_WD_LO); d.rectangle([x, 79, x, 96], fill=S_WD)
        d.rectangle([107, 77, 140, 77], fill=S_GILT); d.rectangle([107, 98, 140, 98], fill=S_GILT_LO)
        cut_stone(d, 98, 114, 149, 120, ch=7, bw=16)
        block(d, 138, 104, 147, 119, S_WD, S_WD_HI, S_WD_LO)      # a rain tub, a dipper on it
        d.rectangle([139, 108, 146, 108], fill=S_WD_LO); d.rectangle([139, 115, 146, 115], fill=S_WD_LO)
        d.rectangle([139, 102, 146, 103], fill=S_DARK); d.rectangle([141, 102, 145, 102], fill=S_WD_HI)
        for x in (8, 62, 95, 149):
            lq_post(d, x, 68, x + 2, 120, bands=False)
        block(d, 6, 121, 153, 123, S_ST_LO, S_ST, S_ST_DK)
        shoe_stone(d, 66, 93, 118)
    else:
        im, d = canvas(4, 4)             # 128 x 128: thatch above, a shingle pent over door and engawa
        thatch_roof(d, 5, 122, 16, 50, 31, 14)
        d.rectangle([8, 56, 119, 61], fill=S_LQ)                  # the wall between the two roofs
        d.rectangle([8, 56, 119, 56], fill=S_LQ_LO)
        for x in range(12, 118, 10):
            d.rectangle([x, 57, x + 5, 60], fill=S_ST_HI); d.rectangle([x, 57, x + 5, 57], fill=S_ST_LO)
        shingle_pent(d, 62, 73, 6, 121)
        d.rectangle([8, 76, 119, 120], fill=S_LQ_LO)
        lacquer_boards(d, 9, 77, 35, 113, studs=True)
        for y in range(84, 101):                                  # a round paper window in a gilt rim
            for x in range(14, 31):
                r2 = (x - 22) ** 2 + (y - 92) ** 2
                if r2 <= 72:
                    c = S_ST_HI if r2 <= 50 else (S_GILT_HI if x + y < 108 else (S_GILT_LO if x + y > 120 else S_GILT))
                    d.point((x, y), fill=S_ST if r2 <= 50 and (x in (18, 22, 26) or y == 92) else c)
        cut_stone(d, 9, 114, 36, 120, ch=7, bw=16)
        entry(d, 39, 78, 60, 116)
        engawa(d, 65, 118, 81, 120)
        for x in (6, 36, 61, 119):
            lq_post(d, x, 76, x + 2, 120, bands=False)
        block(d, 4, 121, 123, 123, S_ST_LO, S_ST, S_ST_DK)
        shoe_stone(d, 39, 60, 118)
    outline(im)
    return im


PULLEY = ['.oooo.', 'ohhhoo', 'ohllol', 'oollol', 'oooool', '.llll.']


def well():
    im, d = canvas(1, 2)                 # 32 x 64
    copper_roof(d, 2, 29, 6, 12, 6, 4, gilt=False)
    d.rectangle([4, 16, 27, 16], fill=S_LQ_LO)                    # the eave's shadow
    for x0 in (5, 24):                                            # the posts
        lq_post(d, x0, 17, x0 + 2, 47, bands=False)
    block(d, 4, 17, 27, 19, S_LQ, S_LQ_EDGE, S_LQ_LO)             # the beam the pulley hangs from
    pix(d, PULLEY, 13, 20, {'o': S_WD, 'h': S_WD_HI, 'l': S_WD_LO})
    d.rectangle([13, 26, 13, 44], fill=S_WD_HI); d.rectangle([18, 26, 18, 33], fill=S_WD_HI)   # the rope
    block(d, 16, 33, 21, 39, S_WD, S_WD_HI, S_WD_LO)              # the bucket
    d.rectangle([17, 36, 20, 36], fill=S_WD_LO)
    # the stone curb: a square of cut blocks, the dark of the shaft
    block(d, 3, 42, 28, 47, S_ST_HI, None, S_ST_LO)
    d.rectangle([7, 43, 24, 46], fill=S_DARK)
    d.rectangle([7, 43, 24, 43], fill=S_ST_DK)
    cut_stone(d, 3, 48, 28, 59, ch=6, bw=13, seed=1)
    d.rectangle([3, 48, 3, 59], fill=S_ST_HI); d.rectangle([28, 48, 28, 59], fill=S_ST_DK)
    d.rectangle([2, 60, 29, 61], fill=S_ST_LO); d.rectangle([2, 61, 29, 61], fill=S_ST_DK)
    for x, y in ((5, 58), (9, 59), (25, 57)):                     # moss at its foot
        d.point((x, y), fill=S_CU)
    outline(im)
    return im


def pine_bough(d, x0, y0, x1, y1, w=3):
    """A pine bough a pixel at a time, `w` thick: lit along its top or west
    side, dark along its foot or east side."""
    steps = max(abs(x1 - x0), abs(y1 - y0))
    flat = abs(x1 - x0) >= abs(y1 - y0)
    for n in range(steps + 1):
        x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
        if flat:
            d.rectangle([x, y, x, y + w - 1], fill=S_WD)
            d.point((x, y), fill=S_WD_HI); d.point((x, y + w - 1), fill=S_WD_LO)
        else:
            d.rectangle([x, y, x + w - 1, y], fill=S_WD)
            d.point((x, y), fill=S_WD_HI); d.point((x + w - 1, y), fill=S_WD_LO)


def propped_pine():
    im, d = canvas(3, 3)                 # 96 x 96
    ground_shade(d, 22, 88, 16)
    # the trunk leans east; one long limb runs out level and is carried on props
    pine_bough(d, 17, 92, 19, 76, 7); pine_bough(d, 19, 76, 27, 62, 7); pine_bough(d, 27, 62, 28, 48, 6); pine_bough(d, 28, 48, 22, 36, 5)
    pine_bough(d, 30, 60, 46, 56, 5); pine_bough(d, 46, 56, 66, 58, 5); pine_bough(d, 66, 58, 90, 54, 4)
    pine_bough(d, 30, 50, 40, 40, 3); pine_bough(d, 40, 40, 52, 35, 3)
    pine_bough(d, 25, 40, 14, 34, 3)
    for x, top in ((68, 62), (84, 59)):                           # the props: a post and a padded crutch
        block(d, x, top, x + 2, 92, S_WD, None, None)
        d.rectangle([x, top, x, 92], fill=S_WD_HI); d.rectangle([x + 2, top, x + 2, 92], fill=S_WD_LO)
        d.rectangle([x - 3, top - 1, x + 5, top + 1], fill=S_WD_LO); d.rectangle([x - 3, top - 1, x + 5, top - 1], fill=S_WD)
        d.rectangle([x - 1, top - 3, x + 3, top - 2], fill=S_TH_HI)   # straw rope padding
        d.rectangle([x - 2, 92, x + 4, 92], fill=S_ST_LO)
    foliage(im, [(12, 32, 12, 6), (24, 24, 15, 8), (44, 18, 14, 7), (56, 30, 12, 6), (30, 12, 11, 6),
                 (48, 49, 12, 6), (66, 50, 11, 5), (85, 47, 9, 5), (66, 41, 10, 5)], NEEDLE, 4)
    outline(im)
    return im


def kabuto_stand():
    im, d = canvas(2, 3)                 # 64 x 96
    # ---- a low dais and a folding screen in gold leaf behind ---------------------
    block(d, 4, 84, 59, 90, S_LQ, S_LQ_EDGE, S_LQ_LO)
    gold_band(d, 4, 86, 59, 2)
    block(d, 2, 91, 61, 93, S_ST, S_ST_HI, S_ST_DK)
    for i in range(4):                                            # four leaves of the screen, zig-zag
        x0, top = 6 + i * 13, 30 + (2 if i % 2 else 0)
        leaf, line, hi = (S_GILT_LO, S_GILT_DK, S_GILT) if i % 2 else (S_GILT, S_GILT_LO, S_GILT_HI)
        d.rectangle([x0, top, x0 + 12, 83], fill=S_LQ)
        d.rectangle([x0 + 1, top + 1, x0 + 11, 82], fill=leaf)
        for y in range(top + 9, 82, 9):                           # the squares of leaf
            d.rectangle([x0 + 1, y, x0 + 11, y], fill=line)
        d.rectangle([x0 + 6, top + 1, x0 + 6, 82], fill=line)
        d.rectangle([x0 + 1, top + 1, x0 + 11, top + 1], fill=hi)
    for k in range(9):                                            # a painted pine bough on the leaves
        d.point((10 + k, 62 - k), fill=S_CU_DK); d.point((45 + k, 66 - k), fill=S_CU_DK)
    for x, y in ((12, 57), (15, 54), (17, 51), (48, 60), (51, 57)):
        d.rectangle([x, y, x + 2, y + 1], fill=S_CU_LO)
    # ---- the armour chest ------------------------------------------------------------
    block(d, 19, 68, 44, 83, S_LQ, S_LQ_EDGE, S_LQ_LO)
    d.rectangle([20, 69, 43, 69], fill=S_LQ_HI)
    gold_band(d, 19, 71, 44, 1); gold_band(d, 19, 80, 44, 1)
    mon(d, 32, 76, 3)
    # ---- the cuirass: black plates laced in gold, shoulder guards, a skirt -------
    taper(d, 46, 62, (24, 39), (22, 41), S_LQ_HI)
    for y in range(48, 62, 3):
        d.rectangle([24, y, 39, y], fill=S_GILT if y % 2 else S_GILT_LO)
    taper(d, 46, 62, (24, 24), (22, 22), S_LQ_EDGE)
    d.rectangle([31, 46, 32, 62], fill=S_LQ_LO)
    for x0 in (16, 41):                                           # sode
        d.rectangle([x0, 45, x0 + 6, 58], fill=S_LQ)
        for y in range(47, 58, 3):
            d.rectangle([x0, y, x0 + 6, y], fill=S_GILT)
        d.rectangle([x0, 45, x0, 58], fill=S_LQ_EDGE); d.rectangle([x0 + 6, 45, x0 + 6, 58], fill=S_LQ_LO)
    for x0 in (22, 27, 32, 37):                                   # kusazuri tassets
        d.rectangle([x0, 62, x0 + 3, 67], fill=S_LQ)
        d.rectangle([x0, 64, x0 + 3, 64], fill=S_GILT); d.rectangle([x0, 66, x0 + 3, 66], fill=S_RED)
    # ---- the helmet: a black bowl, a flared neck guard, the mask, the crescent ----
    taper(d, 38, 44, (24, 39), (21, 42), S_LQ)                    # the shikoro
    d.rectangle([22, 42, 41, 42], fill=S_GILT); d.rectangle([23, 40, 40, 40], fill=S_GILT_LO)
    d.rectangle([27, 38, 36, 45], fill=S_LQ_HI)                   # the menpo: a dark iron half-mask
    d.rectangle([27, 38, 27, 45], fill=S_LQ_EDGE)
    d.rectangle([28, 40, 30, 40], fill=S_LQ_LO); d.rectangle([33, 40, 35, 40], fill=S_LQ_LO)
    d.point((31, 41), fill=S_LQ_EDGE); d.rectangle([32, 42, 32, 43], fill=S_LQ_EDGE)        # its nose
    d.rectangle([28, 45, 35, 45], fill=S_RED)                     # the cord under the chin
    for y in range(26, 36):                                       # the bowl
        for x in range(24, 40):
            if (2 * x - 63) ** 2 * 81 + (y - 35) ** 2 * 256 <= 256 * 81:
                rib = (x - 26) % 3 == 0 and y > 27
                d.point((x, y), fill=(S_LQ_EDGE if x < 31 else S_LQ_LO) if rib else S_LQ)
    d.rectangle([24, 35, 39, 37], fill=S_LQ_HI); d.rectangle([24, 35, 39, 35], fill=S_GILT)  # the peak
    # the crescent: one great thin moon of gold, its horns up, the east one longer
    moon = set()
    for y in range(4, 36):
        for x in range(8, 58):
            outer = ((x - 33) * 19) ** 2 + ((y - 14) * 23) ** 2 <= (23 * 19) ** 2
            inner = ((2 * x - 69) * 39) ** 2 + ((2 * y - 19) * 44) ** 2 <= (44 * 39) ** 2
            if outer and not inner and not (x < 14 and y < 14):
                moon.add((x, y))
    for x, y in sorted(moon):
        lit = (x - 1, y) not in moon and x < 33
        d.point((x, y), fill=S_GILT_HI if lit else (S_GILT if x < 46 else S_GILT_LO))
    block(d, 30, 31, 34, 34, S_GILT, None, S_GILT_LO); d.point((30, 31), fill=S_GILT_HI)   # its socket on the peak
    outline(im)
    return im


# ==============================================================================
# The distillery yard, and Yamadera on the hill behind
# ==============================================================================
import house_look as hl                 # noqa: E402
import generate_sendai_art as sa        # noqa: E402  (as modules: this file has a limb() of its own)
import generate_kanazawa_art as ka      # noqa: E402

DY_INK = hl.INK
DY_BRICK, DY_BRICK_HI, DY_BRICK_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
DY_STONE, DY_STONE_HI, DY_STONE_LO, DY_STONE_DK = rgb('e4cecc'), rgb('fafcfd'), rgb('be9e8c'), rgb('8e7366')
DY_GREEN, DY_GREEN_HI, DY_GREEN_LO = rgb('395050'), rgb('506b6b'), rgb('2e4040')
DY_CU = [rgb(c) for c in ('f6a583', 'f6a583', 'ce6a42', 'aa4d31', '8a3a22')]          # copper, lit to shade
DY_OAK, DY_OAK_HI, DY_OAK_LO, DY_OAK_DK = rgb('aa775f'), rgb('bb8971'), rgb('86624f'), rgb('71412a')
DY_HOOP, DY_HOOP_HI, DY_HOOP_LO = rgb('53596d'), rgb('be9e8c'), rgb('434857')
DY_ROOF_LIT = [rgb(c) for c in ('0a1627', '172459', '53596d', '395050', '434857')]    # a fall facing west
DY_ROOF_SH = [rgb(c) for c in ('0a1627', '0a1627', '395050', '2e4040', '2e4040')]     # a fall facing east
DY_RIDGE, DY_RIDGE_HI = rgb('434857'), rgb('53596d')
DY_FLAME = [rgb(c) for c in ('f6a583', 'e77f6a', 'ce6a42', 'aa4d31', '8a3a22', '5b283b')]   # the red maple
DY_GINKGO = [rgb(c) for c in ('f3d890', 'c6a663', 'c6a663', 'a7843b', '86624f', '5b283b')]
DY_ICHO = DY_GINKGO[1:4] + DY_GINKGO[3:]                                 # the hill's gold: no lamp yellow in it
DY_FIR = sa.NEEDLE[1:]
DY_MOMIJI = sa.AUTUMN[1:]
DY_HILL_ROOF = [rgb(c) for c in ('0a1627', '172459', '434857', '2e4040', '2e4040')]
DY_TIMBER, DY_TIMBER_LO = rgb('86624f'), rgb('5b283b')


def dy_disc(r):
    """A disc's half-widths, a row at a time from the top (2r + 1 rows): whole numbers only."""
    return [math.isqrt(r * r - dy * dy + r) for dy in range(-r, r + 1)]


def dy_arch(im, x0, y0, x1, y1, c):
    """A round-headed box, in rows."""
    r = (x1 - x0 + 1) // 2
    for k in range(r):
        inset = r - (math.isqrt(4 * r * r - (2 * (r - k) - 1) ** 2) + 1) // 2
        hl.fill(im, (x0 + inset, y0 + k, x1 - inset, y0 + k), c)
    hl.fill(im, (x0, y0 + r, x1, y1), c)


def dy_glazed(im, x0, y0, x1, y1, step=9):
    """generate_sendai_art.pane under a round head: dark glass, a slanted glare, a shaded head."""
    dy_arch(im, x0, y0, x1, y1, sa.P_GLASS)
    px = im.load()
    for x in range(x0, x1 + 1):
        top = next(y for y in range(y0, y1 + 1) if px[x, y] == sa.P_GLASS)
        for y in range(top, y1 + 1):
            px[x, y] = sa.P_GLASS_LO if y < top + 2 else sa.P_GLARE if (x - x0 + y1 - y) % step == 0 else sa.P_GLASS


def cask_end(im, cx, cy, r, mark=0):
    """A cask seen end on: an iron hoop, the chime, the head's boards lit from the upper left, a stencil."""
    px = im.load()
    for dy, hw in zip(range(-r, r + 1), dy_disc(r)):
        for dx in range(-hw, hw + 1):
            q, lean = dx * dx + dy * dy, dx + dy
            if q > (r - 2) * (r - 2) + 2:                         # the hoop
                c = DY_HOOP_HI if lean * 2 < -r else DY_HOOP_LO if lean * 2 > r else DY_HOOP
            elif q > (r - 3) * (r - 3) + 2:                       # the chime
                c = DY_OAK_DK
            elif (dx + r) % 4 == 1:                               # a joint between two boards
                c = DY_OAK_DK if lean > 0 or r <= 10 else DY_OAK_LO
            else:
                c = DY_OAK_HI if lean * 10 < -5 * r else (DY_OAK_LO if r > 10 else DY_OAK_DK) if lean * 10 > 6 * r else DY_OAK
            px[cx + dx, cy + dy] = c
    if r > 10:                                                    # the stencil, and the bung
        hl.fill(im, (cx - 4, cy - 3, cx + 3, cy + 1), DY_STONE if mark % 2 == 0 else DY_OAK_DK)
        hl.fill(im, (cx - 3, cy - 1, cx + 2, cy - 1), DY_INK if mark % 2 == 0 else DY_STONE)
        hl.fill(im, (cx + (2 if mark % 2 else -3), cy + 5, cx + (3 if mark % 2 else -2), cy + 6), DY_OAK_DK)
    else:
        hl.fill(im, (cx - 2, cy - 1, cx + 1, cy), DY_STONE if mark % 2 == 0 else DY_OAK_DK)


DY_NECK = (2, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6, 7, 8, 9)


def pot_still(im, cx, base):
    """A copper pot still in rows: the lyne arm, the tapering neck, the round pot on a brick hearth,
    banded from a lit upper left to a shaded lower right."""
    px = im.load()

    def cu(dx, dy, r):
        return DY_CU[max(0, min(4, (dx * 3 + dy * 4 + 5 * r) * 5 // (10 * r)))]
    for n in range(20):                                           # the lyne arm, bending away east
        y = base - 48 + n * n // 70
        hl.fill(im, (cx + n, y, cx + n, y + 2), DY_CU[2])
        px[cx + n, y] = DY_CU[1]; px[cx + n, y + 2] = DY_CU[4]
    for k, w in enumerate(DY_NECK):                                  # the neck
        y = base - 45 + k
        for dx in range(-w, w + 1):
            px[cx + dx, y] = DY_CU[1] if dx <= -w + 1 else DY_CU[4] if dx == w else DY_CU[3] if dx >= w - 1 - w // 3 else DY_CU[2]
    hl.fill(im, (cx - 9, base - 31, cx + 9, base - 31), DY_CU[4])  # the collar
    r = 14
    for dy, hw in zip(range(-r, r + 1), dy_disc(r)):                 # the pot
        for dx in range(-hw, hw + 1):
            px[cx + dx, base - 17 + dy] = cu(dx, dy, r)
    hl.fill(im, (cx - 9, base - 26, cx - 8, base - 23), DY_STONE_HI)  # a glint
    for dx in range(-13, 14):                                     # a riveted seam
        px[cx + dx, base - 15] = DY_CU[4]
        if dx % 3 == 0:
            px[cx + dx, base - 16] = DY_CU[1]
    for dy, hw in zip(range(-3, 4), dy_disc(3)):                     # the manhole
        hl.fill(im, (cx + 5 - hw, base - 9 + dy, cx + 5 + hw, base - 9 + dy), DY_CU[4])
    hl.fill(im, (cx + 4, base - 10, cx + 5, base - 9), DY_CU[2])
    hl.fill(im, (cx - 16, base - 4, cx + 16, base), DY_BRICK_LO)   # the hearth, a fire door in it
    hl.fill(im, (cx - 16, base - 4, cx + 16, base - 4), DY_BRICK)
    hl.fill(im, (cx - 5, base - 2, cx + 5, base), DY_INK)
    hl.fill(im, (cx - 3, base - 1, cx + 2, base - 1), sa.P_LAMP); px[cx - 1, base - 1] = sa.P_LAMP_HI


def dy_stack(im, x, y):
    """A brick chimney stack on the roof, seen from above, and its shade on the tiles."""
    px = im.load()
    for yy in range(y + 4, y + 22):                               # the shade, east and south of it
        for xx in range(x + 3, x + 18):
            if yy > y + 16 or xx > x + 12:
                px[xx, yy] = sa.roof_tile(xx, yy, DY_ROOF_SH)
    hl.fill(im, (x, y, x + 12, y + 16), DY_INK)
    hl.fill(im, (x + 1, y + 4, x + 11, y + 15), DY_BRICK)
    for yy in range(y + 6, y + 16, 3):
        hl.fill(im, (x + 1, yy, x + 11, yy), DY_BRICK_LO)
    hl.fill(im, (x + 9, y + 4, x + 11, y + 15), DY_BRICK_LO)
    hl.fill(im, (x + 1, y + 1, x + 11, y + 3), DY_STONE_LO)        # the cap, and its flue
    hl.fill(im, (x + 1, y + 1, x + 11, y + 1), DY_STONE)
    hl.fill(im, (x + 4, y + 2, x + 8, y + 3), DY_INK)


def distillery_warehouse():
    im, d = canvas(6, 4)                 # 192 x 128
    px = im.load()
    # ---- the roof, seen from above: tile courses under a ridge, two brick stacks ----
    for y in range(6, 44):
        for x in range(1, 191):
            px[x, y] = sa.roof_tile(x, y, DY_ROOF_SH if x > 183 else None)
    hl.fill(im, (1, 2, 190, 5), DY_RIDGE); hl.fill(im, (1, 2, 190, 2), DY_RIDGE_HI)
    hl.fill(im, (1, 5, 190, 5), DY_INK)
    for x in range(6, 190, 8):
        hl.fill(im, (x, 3, x, 4), DY_GREEN_LO)
    hl.fill(im, (1, 6, 2, 43), DY_RIDGE_HI)                        # the west verge, lit
    hl.fill(im, (1, 44, 190, 44), DY_RIDGE_HI); hl.fill(im, (1, 45, 190, 45), DY_GREEN_LO)   # the eave's lip
    hl.fill(im, (1, 46, 190, 46), DY_INK)
    dy_stack(im, 26, 9); dy_stack(im, 150, 9)
    # ---- the cross roof over the still room: a ridge coming south, a fall either side ----
    for y in range(6, 48):
        half = min(29, (y - 5) * 29 // 38)
        for x in range(96 - half, 97 + half):
            c = sa.roof_tile(y, x, DY_ROOF_LIT) if x < 95 else sa.roof_tile(y, 192 - x, DY_ROOF_SH)
            px[x, y] = c
        px[96 - half, y] = DY_INK if y < 44 else DY_RIDGE_HI        # the valleys, then the verges
        px[96 + half, y] = DY_INK
    hl.fill(im, (95, 3, 97, 47), DY_RIDGE); hl.fill(im, (95, 3, 95, 47), DY_RIDGE_HI)
    hl.fill(im, (97, 6, 97, 47), DY_INK)
    hl.fill(im, (67, 48, 125, 48), DY_RIDGE_HI); hl.fill(im, (67, 49, 125, 49), DY_GREEN_LO)
    hl.fill(im, (67, 50, 125, 50), DY_INK)
    # ---- the brick body, the eave's shade along its top, a stone plinth ----
    ka.bricks(px, 4, 47, 187, 115, DY_BRICK, DY_BRICK_HI, DY_BRICK_LO, DY_BRICK_LO)
    hl.fill(im, (4, 47, 66, 48), DY_BRICK_LO); hl.fill(im, (126, 47, 187, 48), DY_BRICK_LO)
    hl.fill(im, (67, 51, 125, 52), DY_BRICK_LO)
    for x in range(4, 188):
        if (x + 49) % 2 and not 67 <= x <= 125:
            px[x, 49] = DY_BRICK_LO
    hl.fill(im, (4, 116, 187, 121), DY_STONE_LO); hl.fill(im, (4, 116, 187, 116), DY_STONE)
    hl.fill(im, (4, 121, 187, 121), DY_STONE_DK); hl.fill(im, (181, 117, 187, 121), DY_STONE_DK)
    # ---- arched windows with iron shutters folded back (cells 0, 1 and 5) ----
    for i, x in enumerate((16, 42, 164)):
        dy_arch(im, x - 2, 58, x + 13, 98, DY_STONE)
        hl.fill(im, (x - 2, 66, x - 2, 98), DY_STONE_HI); hl.fill(im, (x + 13, 66, x + 13, 98), DY_STONE_LO)
        dy_arch(im, x, 60, x + 11, 96, DY_GREEN_LO)
        dy_glazed(im, x + 1, 61, x + 10, 95, 7)
        if i == 1:                                                # a blind drawn in the second: the room in use
            for y in range(66, 86):
                hl.fill(im, (x + 1, y, x + 10, y), DY_STONE_LO if y % 3 else DY_STONE_DK)
            hl.fill(im, (x + 1, 86, x + 10, 86), DY_STONE_DK)
        hl.fill(im, (x + 5, 61, x + 6, 95), DY_GREEN_LO)
        for y in (75, 85):
            hl.fill(im, (x + 1, y, x + 10, y), DY_GREEN_LO)
        hl.fill(im, (x - 3, 97, x + 14, 98), DY_STONE_HI); hl.fill(im, (x - 3, 99, x + 14, 99), DY_BRICK_LO)
        for sx in (x - 8, x + 14):
            hl.fill(im, (sx, 66, sx + 5, 96), DY_GREEN)
            hl.fill(im, (sx, 66, sx, 96), DY_GREEN_HI); hl.fill(im, (sx + 5, 66, sx + 5, 96), DY_GREEN_LO)
            for y in range(69, 96, 3):
                hl.fill(im, (sx + 1, y, sx + 4, y), DY_GREEN_LO)
            hl.fill(im, (sx, 66, sx + 5, 66), DY_GREEN_HI)
    # ---- the still room's great arched window (cells 2-3): the pot still behind a rail ----
    dy_arch(im, 70, 53, 121, 112, DY_STONE)
    hl.fill(im, (70, 79, 70, 112), DY_STONE_HI); hl.fill(im, (121, 79, 121, 112), DY_STONE_LO)
    dy_arch(im, 73, 56, 118, 112, DY_STONE_LO)
    dy_arch(im, 74, 57, 117, 112, sa.P_GLASS)
    for y in range(60, 110, 6):                                   # the back wall's courses, in the dark
        for x in range(74, 118):
            if px[x, y] == sa.P_GLASS:
                px[x, y] = sa.P_GLASS_LO
    for x in range(74, 118):                                      # the glass: a glare here and there
        for y in range(57, 100):
            if px[x, y] in (sa.P_GLASS, sa.P_GLASS_LO) and (x + y) % 19 == 0 and sa.speck(x // 6, y // 6, 4) < 70:
                px[x, y] = sa.P_GLARE
    pot_still(im, 93, 109)
    hl.fill(im, (110, 70, 113, 109), DY_CU[3]); hl.fill(im, (110, 70, 110, 109), DY_CU[2])     # the condenser pipe
    hl.fill(im, (113, 70, 113, 109), DY_CU[4])
    hl.fill(im, (74, 99, 117, 99), DY_INK)                         # an iron rail across the opening
    for x in range(75, 118, 4):
        hl.fill(im, (x, 99, x, 109), DY_INK)
    hl.fill(im, (69, 110, 122, 112), DY_STONE_HI); hl.fill(im, (69, 112, 122, 112), DY_STONE_LO)   # its stone sill
    # ---- the door (cell 4): green double doors in a stone surround, a fanlight, a lamp ----
    dy_arch(im, 131, 63, 156, 115, DY_STONE)
    hl.fill(im, (131, 76, 131, 115), DY_STONE_HI); hl.fill(im, (156, 76, 156, 115), DY_STONE_LO)
    dy_glazed(im, 134, 66, 153, 76, 7)
    for x in (138, 143, 144, 149):
        hl.fill(im, (x, 66 + (3 if x in (138, 149) else 0), x, 76), DY_GREEN_LO)
    hl.fill(im, (134, 77, 153, 115), DY_GREEN_LO)
    for x0 in (135, 144):                                         # two panelled leaves
        hl.fill(im, (x0, 78, x0 + 8, 115), DY_GREEN)
        hl.fill(im, (x0, 78, x0, 115), DY_GREEN_HI)
        hl.fill(im, (x0 + 2, 81, x0 + 6, 93), DY_GREEN_LO); hl.fill(im, (x0 + 2, 97, x0 + 6, 112), DY_GREEN_LO)
        hl.fill(im, (x0 + 3, 82, x0 + 6, 93), DY_GREEN); hl.fill(im, (x0 + 3, 98, x0 + 6, 112), DY_GREEN)
    px[142, 96] = sa.P_LAMP; px[145, 96] = sa.P_LAMP
    hl.fill(im, (143, 54, 144, 57), DY_INK)                        # the lamp over it: dim gold, never lit yellow
    hl.fill(im, (140, 57, 147, 64), DY_INK)
    hl.fill(im, (141, 58, 146, 63), sa.P_LAMP); hl.fill(im, (142, 59, 144, 61), sa.P_LAMP_HI)
    hl.fill(im, (130, 116, 157, 121), DY_STONE); hl.fill(im, (130, 116, 157, 116), DY_STONE_HI)   # the step
    hl.fill(im, (130, 121, 157, 121), DY_STONE_LO)
    # ---- the board, two casks by the west window ----
    hl.fill(im, (64, 51, 127, 61), sa.P_LAMP); hl.fill(im, (65, 52, 126, 60), sa.P_GLASS)
    text(d, 'NIKKA', 96 - text_w('NIKKA') // 2, 53, DY_STONE)
    cask_end(im, 15, 107, 8, 0); cask_end(im, 33, 107, 8, 1)
    hl.outline(im)
    return im


def cask_rack():
    im, d = canvas(3, 2)                 # 96 x 64: five casks end-on, on chocks
    sa.ground_shade(d, 48, 57, 46)
    hl.fill(im, (3, 56, 92, 59), DY_OAK_LO); hl.fill(im, (3, 56, 92, 56), DY_OAK)
    hl.fill(im, (3, 59, 92, 59), DY_OAK_DK)
    for x in (4, 33, 63, 91):                                     # the chocks
        for k in range(5):
            hl.fill(im, (x - k, 51 + k, x + k, 51 + k), DY_OAK_LO if k else DY_OAK)
    for i, cx in enumerate((18, 48, 78)):
        cask_end(im, cx, 43, 13, i)
    for i, cx in enumerate((33, 63)):
        cask_end(im, cx, 20, 13, i + 1)
    px = im.load()
    for cx in (33, 63):                                           # the upper pair's shade on the three under them
        for dx in range(-9, 10):
            for y in range(31, 35):
                if px[cx + dx, y] in (DY_OAK, DY_OAK_HI):
                    px[cx + dx, y] = DY_OAK_LO
    hl.outline(im)
    return im


def red_maple():
    im, d = canvas(3, 4)                 # 96 x 128
    sa.ground_shade(d, 49, 119, 30)
    sa.stem(d, 44, 82, 123, 8)
    for k in range(3):                                            # the roots' flare
        hl.fill(im, (43 - k, 118 + k * 2, 43, 123), sa.P_BARK); hl.fill(im, (52, 118 + k * 2, 52 + k, 123), sa.P_BARK_LO)
    sa.limb(d, 45, 96, 26, 74, 4); sa.limb(d, 48, 92, 70, 70, 4); sa.limb(d, 46, 84, 47, 56, 5)
    sa.foliage(im, [(20, 62, 17, 13), (76, 62, 17, 13), (48, 68, 16, 10), (34, 50, 20, 14), (63, 50, 20, 14),
                 (14, 44, 12, 10), (82, 44, 12, 10), (26, 30, 18, 13), (70, 30, 18, 13), (48, 36, 18, 13),
                 (38, 17, 16, 11), (60, 16, 16, 11), (48, 11, 13, 9)], DY_FLAME, 21)
    hl.outline(im)
    return im


DY_CRAG = ((4, 176), (14, 150), (26, 118), (36, 96), (44, 80), (52, 68), (60, 68), (68, 82), (78, 94), (88, 98),
        (98, 90), (108, 70), (118, 58), (126, 54), (136, 56), (146, 72), (156, 94), (166, 118), (178, 150), (187, 176))


def dy_top(x):
    """The hill's skyline: two crags, by straight runs between whole-number points."""
    for (xa, ya), (xb, yb) in zip(DY_CRAG, DY_CRAG[1:]):
        if xa <= x <= xb:
            return ya + (yb - ya) * (x - xa) // (xb - xa) + sa.speck(x // 2, 0, 31) % 3 - 1
    return 186


def dy_hill_roof(im, x0, y0, x1, y1):
    """A small hipped roof seen from above: tile courses, a ridge along the top, a lip along the eave."""
    px = im.load()
    for y in range(y0, y1 + 1):
        inset = max(0, 3 - (y - y0))
        for x in range(x0 + inset, x1 - inset + 1):
            px[x, y] = sa.roof_tile(x - x0, y - y0, DY_HILL_ROOF)
    hl.fill(im, (x0 + 5, y0 - 3, x1 - 5, y0 - 1), DY_HILL_ROOF[2])
    hl.fill(im, (x0 + 5, y0 - 1, x1 - 5, y0 - 1), DY_INK)
    hl.fill(im, (x0, y1 + 1, x1, y1 + 1), DY_HILL_ROOF[2]); hl.fill(im, (x0, y1 + 2, x1, y1 + 2), DY_INK)


def yamadera():
    """The hill behind the distillery, a backdrop for the room's north edge: a wooded mountain in
    autumn colour, two pale crags above the trees, the red hall on the higher one and the lookout
    stage on stilts on the other, the stone stair climbing through the wood from a gate at the foot."""
    im, d = canvas(6, 6)                 # 192 x 192
    px = im.load()
    # ---- the rock: pale tuff, its west faces lit, its east faces and its clefts in shade ----
    for x in range(4, 188):
        t = dy_top(x)
        fall = dy_top(min(187, x + 3)) - dy_top(max(4, x - 3))
        for y in range(t, 186):
            cleft = (x + y // 3 + sa.speck(y // 6, 0, 3) % 3) % 13
            ledge = (y + sa.speck(x // 16, 0, 5) % 9) % 23 if sa.speck(x // 16, y // 23, 7) < 45 else 9
            if cleft == 0 or (ledge == 0 and y - t > 6):
                c = DY_STONE_DK
            elif y - t < 2 or ledge == 1 or cleft == 1:
                c = DY_STONE_HI
            elif fall > 2 or cleft > 9:
                c = DY_STONE_LO
            elif fall < -2 or cleft < 5:
                c = DY_STONE_HI if (x + y) % 2 and cleft == 2 else DY_STONE
            else:
                c = DY_STONE if (x + y) % 2 or cleft < 8 else DY_STONE_LO
            px[x, y] = c
    # ---- the lookout stage on the west crag: a timber hall on a stage on tall stilts ----
    lx, ly = 56, 70
    for x in (lx - 14, lx - 5, lx + 4, lx + 13):
        hl.fill(im, (x, ly - 12, x + 1, ly + 8 + abs(x - lx) // 4), DY_TIMBER)
        hl.fill(im, (x + 1, ly - 12, x + 1, ly + 8 + abs(x - lx) // 4), DY_TIMBER_LO)
    hl.fill(im, (lx - 14, ly - 2, lx + 14, ly - 2), DY_TIMBER_LO)
    hl.fill(im, (lx - 18, ly - 16, lx + 18, ly - 12), DY_TIMBER); hl.fill(im, (lx - 18, ly - 16, lx + 18, ly - 16), DY_GINKGO[2])
    hl.fill(im, (lx - 18, ly - 12, lx + 18, ly - 12), DY_TIMBER_LO)
    hl.fill(im, (lx - 15, ly - 28, lx + 15, ly - 17), DY_TIMBER_LO)            # the open hall: posts, a rail
    for x in range(lx - 15, lx + 16, 6):
        hl.fill(im, (x, ly - 28, x, ly - 17), DY_TIMBER)
    hl.fill(im, (lx - 17, ly - 21, lx + 17, ly - 21), DY_GINKGO[2])
    dy_hill_roof(im, lx - 19, ly - 40, lx + 19, ly - 31)
    # ---- the red hall on the east pinnacle ----
    hx, hy = 128, 58
    hl.fill(im, (hx - 19, hy - 4, hx + 19, hy), DY_STONE_LO); hl.fill(im, (hx - 19, hy - 4, hx + 19, hy - 4), DY_STONE_HI)
    hl.fill(im, (hx - 19, hy, hx + 19, hy), DY_STONE_DK)
    hl.fill(im, (hx - 16, hy - 22, hx + 16, hy - 5), DY_BRICK)
    hl.fill(im, (hx - 16, hy - 22, hx + 16, hy - 21), DY_BRICK_LO)             # the eave's shade
    hl.fill(im, (hx - 16, hy - 20, hx - 15, hy - 5), DY_BRICK_HI); hl.fill(im, (hx + 11, hy - 20, hx + 16, hy - 5), DY_BRICK_LO)
    hl.fill(im, (hx - 6, hy - 18, hx + 5, hy - 5), DY_TIMBER_LO)               # the doors
    hl.fill(im, (hx - 1, hy - 18, hx, hy - 5), DY_TIMBER)
    for x0 in (hx - 14, hx + 8):
        hl.fill(im, (x0, hy - 18, x0 + 5, hy - 10), DY_STONE if x0 < hx else DY_STONE_LO)
        hl.fill(im, (x0 + 3, hy - 18, x0 + 3, hy - 10), DY_BRICK_LO); hl.fill(im, (x0, hy - 14, x0 + 5, hy - 14), DY_BRICK_LO)
    dy_hill_roof(im, hx - 21, hy - 37, hx + 21, hy - 25)
    hl.fill(im, (hx - 1, hy - 45, hx + 1, hy - 41), DY_GINKGO[1]); px[hx - 1, hy - 45] = DY_GINKGO[0]
    # ---- the wood: a canopy of small clumps in drifts of colour, upper rows first ----
    ramps = (DY_MOMIJI, DY_ICHO, DY_FIR, DY_MOMIJI, DY_ICHO, DY_FIR, DY_MOMIJI)
    clumps = []
    for j in range(14):
        for i in range(-1, 25):
            x = 4 + i * 8 + (j % 2) * 4 + sa.speck(i, j, 3) % 3 - 1
            y = 102 + j * 6 + sa.speck(j, i, 5) % 3
            if not 9 <= x <= 183 or y < dy_top(x) + 22 - (10 if 84 < x < 100 else 0) + sa.speck(i // 2, 1, 9) % 14:
                continue
            drift = sa.speck((i + j % 2) // 3, j // 2, 11) % 7 if sa.speck(i, j, 29) > 30 else sa.speck(i, j, 13) % 7
            clumps.append((y, x, drift, i * 13 + j))
    for x, y in ((40, 104), (72, 104), (150, 96), (104, 92), (168, 122), (24, 136), (112, 98), (84, 108)):   # trees in the clefts
        clumps.append((y, x, (x + y) % 7, x))
    for y, x, drift, seed in sorted(clumps):
        sa.foliage(im, [(x, y, 7, 6)], ramps[drift], seed)
    for x, y in ((16, 156), (34, 134), (50, 150), (74, 130), (118, 128), (142, 142), (160, 126), (176, 156),
                 (130, 166), (62, 172), (22, 178), (154, 178)):                # cedars standing through it
        sa.foliage(im, [(x, y - 3 - k * 4, 6 - k, 3) for k in range(5)], DY_FIR, x)
    # ---- the stair: stone treads zig-zagging up from the gate ----
    path = [(96, 180), (96, 164), (74, 150), (108, 136), (86, 122), (104, 108), (92, 97), (112, 82), (118, 66)]
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        n = max(abs(xb - xa), abs(yb - ya))
        for i in range(n + 1):
            x, y = xa + (xb - xa) * i // n, ya + (yb - ya) * i // n
            hl.fill(im, (x - 2, y, x + 2, y), DY_STONE_HI if y % 2 == 0 else DY_STONE_LO)
            px[x - 3, y] = DY_TIMBER; px[x + 3, y] = DY_TIMBER
    for i, (x, y) in enumerate(((82, 160), (96, 146), (100, 128), (92, 115), (110, 142), (80, 136))):     # boughs over it
        sa.foliage(im, [(x, y, 6, 5)], ramps[(i * 2) % 7], i + 50)
    # ---- the gate at the foot: red posts under a little roof ----
    for x0 in (86, 103):
        hl.fill(im, (x0, 164, x0 + 3, 184), DY_BRICK); hl.fill(im, (x0, 164, x0, 184), DY_BRICK_HI)
        hl.fill(im, (x0 + 3, 164, x0 + 3, 184), DY_BRICK_LO)
    hl.fill(im, (84, 162, 108, 165), DY_BRICK_LO); hl.fill(im, (84, 162, 108, 162), DY_BRICK)
    dy_hill_roof(im, 80, 152, 112, 159)
    hl.fill(im, (91, 180, 101, 186), DY_STONE); hl.fill(im, (91, 180, 101, 180), DY_STONE_HI)
    hl.fill(im, (91, 183, 101, 183), DY_STONE_LO)
    # ---- its foot breaks into the ground: bushes and boulders, no straight edge ----
    for i, x in enumerate(range(6, 190, 9)):
        if not 82 < x < 110:
            sa.foliage(im, [(x, 182 + (i * 5) % 4, 7 + i % 2, 5)], ramps[(i * 3 + 1) % 7], i + 70)
    for x, w in ((30, 9), (66, 7), (120, 8), (164, 10)):
        for k, inset in enumerate((2, 1, 0, 0, 0, 0, 1)):
            hl.fill(im, (x + inset, 182 + k, x + w - inset, 182 + k), DY_STONE_HI if k < 1 else DY_STONE if k < 4 else DY_STONE_LO)
        hl.fill(im, (x + w - 1, 184, x + w, 187), DY_STONE_LO)
    hl.outline(im)
    return im


# ==============================================================================
# Matsushima bay, the land side
# ==============================================================================
TILE_P = (rgb('8a8684'), rgb('686466'), rgb('b6b0a8'), rgb('474650'))             # still the fish-cake shop's pent roof (#336)

# ---- the house look (#345): the bay pieces in the sheets' colours, rectangles and pixels only ----
MB_INK = hl.INK
MB_STONE = [rgb(c) for c in ('f2f2f2', 'e3e3e3', 'bebaba', '919191', '737373', '47485d')]     # the bay's rock, light to dark
MB_FOAM = rgb('8ec2fa')
MB_NEEDLE = [rgb(c) for c in ('83af6f', '508582', '4a6262', '2e4040')]
MB_VERM, MB_VERM_HI, MB_VERM_LO = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31')
MB_CAP, MB_GOLD, MB_GOLD_HI, MB_GOLD_LO = rgb('47485d'), rgb('c6a663'), rgb('f3d890'), rgb('a7843b')
MB_HALL, MB_HALL_HI, MB_HALL_LO, MB_HALL_DK = rgb('a68777'), rgb('be9e8c'), rgb('7c5d56'), rgb('594b45')
MB_ROOF_LIT = [rgb(c) for c in ('0a1627', '172459', '53596d', '395050', '434857')]            # a fall facing the light
MB_ROOF_SHADE = [rgb(c) for c in ('0a1627', '0a1627', '395050', '2e4040', '2e4040')]          # and one turned from it
MB_DECK = (rgb('b07c63'), rgb('aa775f'), rgb('bb8971'))                                         # the boardwalk's boards
MB_DECK_HI, MB_DECK_LO, MB_DECK_GAP = rgb('c18e75'), rgb('85553e'), rgb('5a3827')
MB_WHITE, MB_WHITE_LO, MB_GREY, MB_GREY_LO = rgb('fafcfd'), rgb('dae2e4'), rgb('a4b0b5'), rgb('848295')
MB_PAPER, MB_PAPER_LO = rgb('e4cecc'), rgb('be9e8c')
MB_BLUE, MB_BLUE_HI, MB_BLUE_LO, MB_SKY = rgb('314b8e'), rgb('4b6396'), rgb('172459'), rgb('5a86de')
MB_SKIN, MB_EMBER = rgb('f6a583'), rgb('ce6a42')
MB_TIN, MB_TIN_HI, MB_TIN_LO, MB_TIN_DK = rgb('508582'), rgb('6c8e7f'), rgb('4a6262'), rgb('2e4040')
MB_BOARD, MB_BOARD_HI, MB_BOARD_LO = rgb('967f79'), rgb('c69f96'), rgb('7c5d56')               # weathered boards
MB_DARK, MB_PILE = rgb('2a2636'), rgb('7f513b')


def mb_crag(im, x0, x1, y0, y1, seed=0):
    """The islet's rock, x0..x1 wide, its top at y0 and its foot in the water at y1: grey-white stone in
    upright facets, each with a lit west edge and a crevice on its east, the whole darker to the east and
    toward the water, broken strata across it, the notch the sea has cut under it."""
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
                    if e >= 2:
                        px[x, y] = MB_STONE[4 if (y == y1 - 2 and speck(x // 2, y, seed) < 60) else 5]
                    continue
                t = (a + b) // 2 - x0                             # the facet's place across the rock
                n = 0 if t * 100 < w * 18 else 1 if t * 100 < w * 45 else 2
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
                px[x, y] = MB_STONE[max(0, min(4, n))]


def mb_surf(im, x0, x1, y):
    """The pale rim where stone meets the water, laid after the outline on clear pixels only."""
    px = im.load()
    for x in range(x0, x1 + 1):
        if px[x, y][3] == 0 and (x + y) % 7 != 0:
            px[x, y] = MB_FOAM
        if y + 1 < im.height and px[x, y + 1][3] == 0 and x % 5 < 2:
            px[x, y + 1] = MB_FOAM


def mb_pine(im, d, x, y, seed=0, lean=1):
    """A wind-bent pine rooted at (x, y): a thin bent trunk and three pads of needles."""
    bough(d, [(x, y), (x + lean * 2, y - 9), (x - lean, y - 18)], 2, MB_HALL_LO, MB_HALL_LO, MB_HALL_DK)
    bough(d, [(x + lean * 2, y - 10), (x + lean * 6, y - 14)], 2, MB_HALL_LO, MB_HALL_LO, MB_HALL_DK)
    foliage(im, [(x - lean * 5, y - 15, 8, 4), (x + lean * 6, y - 19, 8, 4), (x - lean, y - 24, 7, 4)], MB_NEEDLE, seed)


def mb_ashlar(im, x0, y0, x1, y1, ch=6, bw=12, seed=0):
    """Cut stone in courses ch high, the blocks bw long and staggered: a lit row under each bed joint."""
    px = im.load()
    for y in range(y0, y1 + 1):
        r = y - y0
        for x in range(x0, x1 + 1):
            joint = r % ch == ch - 1 or (x - x0 + (bw // 2 if r // ch % 2 else 0)) % bw == bw - 1
            lit = r % ch == 0
            px[x, y] = MB_STONE[3] if joint else MB_STONE[1] if lit else \
                MB_STONE[1 if speck(x // bw, r // ch, seed) < 25 else 2]


def mb_post(d, x0, y0, x1, y1, jewel=False):
    """A vermilion post, lit down its west side: a black cap, a gilt dot on it (or a jewel on its face)."""
    d.rectangle([x0, y0, x1, y1], fill=MB_VERM)
    d.rectangle([x0, y0, x0, y1], fill=MB_VERM_HI); d.rectangle([x1, y0, x1, y1], fill=MB_VERM_LO)
    d.rectangle([x0, y1, x1, y1], fill=MB_VERM_LO)
    if jewel:
        d.rectangle([x0 - 1, y0, x1 + 1, y0 + 1], fill=MB_CAP)
        cx = (x0 + x1) // 2
        d.rectangle([cx - 1, y0 + 3, cx + 1, y0 + 5], fill=MB_GOLD)
    else:
        d.rectangle([x0, y0, x1, y0], fill=MB_CAP); d.point((x0 + 1, y0), fill=MB_GOLD)


def mb_rail(d, x0, x1, y):
    """A length of the vermilion rail, five rows from y: a lit top beam, balusters, a lower beam."""
    d.rectangle([x0, y, x1, y], fill=MB_VERM_HI); d.rectangle([x0, y + 1, x1, y + 1], fill=MB_VERM)
    d.rectangle([x0, y + 2, x1, y + 2], fill=MB_CAP)
    for x in range(x0 - x0 % 4 + 2, x1 + 1, 4):
        if x >= x0:
            d.point((x, y + 2), fill=MB_VERM)
    d.rectangle([x0, y + 3, x1, y + 3], fill=MB_VERM); d.rectangle([x0, y + 4, x1, y + 4], fill=MB_VERM_LO)


def mb_deck(d, x0, x1, y0, y1):
    """The bridge's deck: boards 8 wide laid across the walk, in the boardwalk's timber, nailed at each end."""
    for x in range(x0, x1 + 1):
        k, board = x % 8, x // 8
        for y in range(y0, y1 + 1):
            c = MB_DECK_GAP if k == 7 else MB_DECK_HI if k == 0 else MB_DECK_LO if k == 6 else MB_DECK[board * 5 % 3]
            if k in (2, 4) and y in (y0 + 2, y1 - 2):
                c = MB_CAP                                        # nails
            elif k == 3 and y == y0 + 5 + speck(board, 1, 5) % 6 and speck(board, 2, 5) < 50:
                c = MB_DECK_LO                                    # a knot
            d.point((x, y), fill=c)
    d.rectangle([x0, y0, x1, y0], fill=MB_DECK_LO)                # the north rail's shade


def mb_span(cells, head):
    """The bridge, `cells` long: the north rail, the deck, the south rail standing before it, the edge
    beam. `head` puts the stone sill and the two stout newels at its west end."""
    im, d = canvas(cells, 1)
    w = im.width
    mb_deck(d, 0, w - 1, 7, 26)
    d.rectangle([0, 27, w - 1, 27], fill=MB_DECK_LO); d.rectangle([0, 28, w - 1, 28], fill=MB_DECK_GAP)   # the edge beam
    if head:
        d.rectangle([0, 7, 3, 28], fill=MB_STONE[2]); d.rectangle([0, 7, 0, 28], fill=MB_STONE[0])    # the sill
        d.rectangle([3, 7, 3, 28], fill=MB_STONE[3]); d.rectangle([0, 28, 3, 28], fill=MB_STONE[5])
    for y in (2, 20):
        mb_rail(d, 0, w - 1, y)
        for x in range(22 if head else 6, w, 16):
            mb_post(d, x, y - 1, x + 3, y + 5)
        if head:
            mb_post(d, 1, y - 1, 7, y + 6, jewel=True)
    hl.outline(im)
    return im


def godaido():
    """Godaido on its islet, 4x4: the bay's grey-white rock with scrub, pines and a sea cave; a weathered
    timber hall with a railed veranda under a pyramid roof of the pack's tile seen from above (the west and
    north falls lit, the east one shaded) and a gilt jewel, on a cut-stone terrace; at the west edge of the
    bottom row the quay the bridge arrives at, two vermilion newels and the steps up."""
    im, d = canvas(4, 4)                 # 128 x 128
    px = im.load()
    mb_crag(im, 16, 120, 84, 122, 4)
    for y in range(106, 120):                                     # a sea cave
        for x in range(64, 73):
            if not (y < 108 and x in (64, 72)):
                px[x, y] = MB_STONE[5] if x > 65 and y > 107 else MB_STONE[4]
    foliage(im, [(x, 85 - speck(x, 0, 2) % 2, 5, 3) for x in range(21, 118, 7)], MB_NEEDLE, 2)   # scrub along the top
    mb_pine(im, d, 25, 85, 1, -1); mb_pine(im, d, 111, 86, 4, 1); mb_pine(im, d, 101, 82, 7, -1)
    # ---- the landing (row 3, west): a quay level with the bridge deck, two newels, steps up the rock ----
    mb_ashlar(im, 0, 103, 19, 122, ch=5, bw=10, seed=1)           # its top, walked on
    d.rectangle([0, 123, 19, 125], fill=MB_STONE[3]); d.rectangle([0, 125, 19, 125], fill=MB_STONE[4])
    for i in range(7):                                            # the steps up to the terrace
        x0, y0 = 19 + i * 3, 101 - i * 3
        d.rectangle([x0, y0, x0 + 3, y0 + 9], fill=MB_STONE[1])
        d.rectangle([x0, y0, x0 + 3, y0], fill=MB_STONE[0])
        d.rectangle([x0 + 3, y0 + 1, x0 + 3, y0 + 9], fill=MB_STONE[3])
        d.rectangle([x0, y0 + 10, x0 + 3, y0 + 10], fill=MB_STONE[4])
    mb_rail(d, 5, 16, 98)                                         # a rail to the steps
    mb_post(d, 14, 96, 16, 103)
    for y0 in (89, 110):                                          # the newels the bridge's rails end at
        mb_post(d, 1, y0, 5, y0 + 14, jewel=True)
    # ---- the terrace: a low wall of cut stone under the hall ----
    mb_ashlar(im, 32, 72, 95, 83, ch=6, bw=12, seed=2)
    d.rectangle([32, 72, 32, 83], fill=MB_STONE[0]); d.rectangle([92, 72, 95, 83], fill=MB_STONE[3])
    d.rectangle([34, 68, 93, 71], fill=MB_STONE[2]); d.rectangle([34, 68, 93, 68], fill=MB_STONE[0])    # the veranda's base
    d.rectangle([34, 71, 93, 71], fill=MB_STONE[4])
    # ---- the hall: weathered timber, lattice doors, barred windows, a railed veranda ----
    d.rectangle([40, 44, 87, 67], fill=MB_HALL)
    for x in range(41, 87):
        if (x - 40) % 6 == 5:
            d.rectangle([x, 47, x, 67], fill=MB_HALL_LO)          # the boards' joints
    d.rectangle([80, 44, 87, 67], fill=MB_HALL_LO)
    d.rectangle([40, 44, 87, 46], fill=MB_HALL_DK)                # the eave's shade
    for x in (40, 52, 75, 87):
        d.rectangle([x, 44, x, 67], fill=MB_HALL_DK)
    d.rectangle([41, 47, 41, 67], fill=MB_HALL_HI); d.rectangle([53, 47, 53, 67], fill=MB_HALL_HI)
    d.rectangle([54, 48, 73, 67], fill=MB_HALL_DK)                # the lattice doors
    for x in range(56, 73, 3):
        d.rectangle([x, 49, x, 66], fill=MB_HALL)
    for y in range(51, 66, 4):
        d.rectangle([55, y, 72, y], fill=MB_HALL)
    d.rectangle([63, 48, 64, 67], fill=MB_INK); d.point((62, 58), fill=MB_GOLD); d.point((65, 58), fill=MB_GOLD)
    for x0 in (43, 77):                                           # barred windows
        d.rectangle([x0, 50, x0 + 7, 60], fill=MB_INK)
        for x in range(x0 + 1, x0 + 7, 2):
            d.rectangle([x, 51, x, 59], fill=MB_HALL_HI if x0 == 43 else MB_HALL)
    d.rectangle([36, 62, 91, 62], fill=MB_HALL_HI); d.rectangle([36, 63, 91, 63], fill=MB_HALL)        # the veranda rail
    d.rectangle([36, 66, 91, 67], fill=MB_HALL_LO)
    for x in range(36, 92, 5):
        d.rectangle([x, 60, x, 67], fill=MB_HALL_DK)
    # ---- the roof, seen from above: four falls of tile to the eaves, hips to the jewel ----
    x0, x1, y0, y1, ay = 28, 99, 13, 42, 24
    hw, sd, nd = (x1 - x0 + 1) // 2, y1 - ay + 1, ay - y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            e = min(x - x0, x1 - x)                               # in from the nearer verge
            v, depth = (y1 - y, sd) if y >= ay else (y - y0, nd)  # in from the nearer eave
            if (e + 1) * depth > (v + 2) * hw:                    # the south fall, or the north one
                c = roof_tile(x, y - ay) if y >= ay else roof_tile(x, y - y0, MB_ROOF_LIT)
            elif (e + 1) * depth > v * hw:                        # a hip, two rows thick
                c = MB_INK if x >= 64 or (e + 1) * depth <= (v + 1) * hw else MB_ROOF_LIT[2]
            elif x < 64:
                c = roof_tile(y, x - x0, MB_ROOF_LIT)             # the west fall, its courses running north-south
            else:
                c = roof_tile(y, x1 - x, MB_ROOF_SHADE)
            px[x, y] = c
    for x in range(x0, x1 + 1):                                   # the eave: the tiles' round ends
        px[x, y1] = MB_INK if (x - x0) % 4 == 3 else MB_ROOF_LIT[4 if x < 90 else 3]
    d.rectangle([60, 21, 67, 25], fill=MB_HALL_DK); d.rectangle([60, 21, 67, 21], fill=MB_HALL_LO)     # the dew basin
    for y, a, b in ((14, 63, 64), (15, 62, 65), (16, 61, 66), (17, 61, 66), (18, 61, 66), (19, 62, 65), (20, 63, 64)):
        d.rectangle([a, y, b, y], fill=MB_GOLD)                   # the jewel
        d.point((b, y), fill=MB_HALL)
    d.rectangle([63, 19, 65, 19], fill=MB_HALL); d.rectangle([63, 12, 64, 13], fill=MB_GOLD)
    hl.outline(im)
    mb_surf(im, 0, 121, 126)
    return im


def red_bridge():
    """The bridge to Godaido, flat and walked on, tiling east-west: boards laid across in the boardwalk's
    timber between vermilion rails, black-capped posts every half cell."""
    return mb_span(2, False)


def red_bridge_head():
    """The bridge's first cell at the boardwalk: the same boards and rails between two stout newel posts
    (black caps, gilt jewels) on a stone sill."""
    return mb_span(1, True)


def mb_disc(px, cx, cy, r, fn):
    """A disc about the corner (cx, cy) of four pixels, r across its half: fn(dx, dy) is each pixel's colour."""
    for y in range(cy - r, cy + r):
        for x in range(cx - r, cx + r):
            dx, dy = 2 * (x - cx) + 1, 2 * (y - cy) + 1
            if dx * dx + dy * dy <= 4 * r * r:
                c = fn(dx, dy)
                if c:
                    px[x, y] = c


def mb_float(px, cx, cy, c=MB_TIN, hi=MB_TIN_HI, lo=MB_TIN_DK):
    """A glass fishing float in its net, 8 across."""
    mb_disc(px, cx, cy, 4, lambda dx, dy: hi if dx + dy < -5 else lo if dx + dy > 6 or dx == 1 or dy == 1 else c)
    px[cx - 3, cy - 2] = MB_WHITE


def mb_step(d, x0, x1, y):
    """The concrete step a kiosk stands on, four rows from y."""
    d.rectangle([x0, y, x1, y + 3], fill=MB_GREY); d.rectangle([x0, y, x1, y], fill=MB_WHITE_LO)
    d.rectangle([x0, y + 3, x1, y + 3], fill=MB_GREY_LO)


MB_WAVE = (0, 0, 1, 2, 2, 2, 1, 0)                                   # a wave's crest, 8 to the period


def cruise_booth():
    """The bay cruise ticket booth, 3x3: a blue ribbed hipped roof seen from above with a CRUISE board
    standing on it, white boards with a blue wave band, a hatch of dark glass with a clerk in a cap under a
    dim lamp, a timetable with a boat on it, a life ring."""
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    # ---- the roof, seen from above: ribbed blue sheet, a steel ridge, the two ends hipped ----
    for y in range(24, 41):
        for x in range(3, 93):
            e, v = min(x - 3, 92 - x), y - 24                      # in from the nearer end, down from the ridge
            if e > v:
                k = (x - 3) % 6
                c = MB_BLUE_LO if k == 5 else MB_BLUE_HI if k == 0 else MB_BLUE
            elif e == v:
                c = MB_SKY if x < 48 else MB_INK                  # a hip
            elif x < 48:
                c = MB_BLUE if (y - 24) % 6 == 5 else MB_BLUE_HI   # the west end, lit
            else:
                c = MB_INK if (y - 24) % 6 == 5 else MB_BLUE_LO   # the east end, in shade
            px[x, y] = c
    d.rectangle([3, 22, 92, 23], fill=MB_GREY); d.rectangle([3, 22, 92, 22], fill=MB_WHITE_LO)        # the ridge
    d.rectangle([3, 40, 92, 40], fill=MB_BLUE_LO)                 # the eave's lip
    d.rectangle([7, 41, 88, 41], fill=MB_INK)
    # ---- the board standing on the roof ----
    for x in (24, 70):
        d.rectangle([x, 19, x + 1, 26], fill=MB_GREY_LO); d.rectangle([x + 2, 24, x + 3, 27], fill=MB_BLUE_LO)
    d.rectangle([14, 2, 81, 18], fill=MB_BLUE_LO)
    d.rectangle([15, 3, 80, 17], fill=MB_WHITE); d.rectangle([15, 16, 80, 17], fill=MB_WHITE_LO)
    d.rectangle([79, 3, 80, 17], fill=MB_WHITE_LO)
    for n, ch in enumerate('CRUISE'):
        hl.text(im, 21 + n * 10 - (hl.text_size(ch)[0] - 6) // 2, 5, ch, MB_BLUE)
    # ---- the kiosk: white boards, a wave band, the hatch, the timetable ----
    d.rectangle([7, 42, 88, 90], fill=MB_WHITE)
    for y in range(48, 78, 6):
        d.rectangle([8, y, 87, y], fill=MB_WHITE_LO)
    d.rectangle([7, 42, 88, 43], fill=MB_GREY)                    # the eave's shade
    d.rectangle([83, 44, 88, 90], fill=MB_WHITE_LO)
    for y in range(48, 90, 6):
        d.rectangle([83, y, 88, y], fill=MB_GREY)
    d.rectangle([7, 78, 88, 85], fill=MB_BLUE); d.rectangle([83, 78, 88, 85], fill=MB_BLUE_LO)
    for x in range(7, 89):
        px[x, 79 + MB_WAVE[x % 8]] = MB_WHITE; px[x, 82 + MB_WAVE[(x + 4) % 8]] = MB_SKY
    d.rectangle([7, 86, 88, 90], fill=MB_WHITE_LO); d.rectangle([7, 86, 88, 86], fill=MB_WHITE)
    d.rectangle([10, 44, 51, 70], fill=MB_BLUE_LO)                # the hatch (cells 0-1)
    dark_pane(d, 12, 46, 49, 69, 15)
    d.rectangle([12, 46, 49, 46], fill=MB_GOLD)                   # its lamp
    d.rectangle([25, 50, 36, 53], fill=MB_BLUE_LO); d.rectangle([25, 53, 37, 53], fill=MB_BLUE)        # the clerk in a cap
    d.rectangle([30, 50, 31, 51], fill=MB_GOLD)
    d.rectangle([26, 54, 35, 61], fill=MB_SKIN); d.point((28, 57), fill=MB_INK); d.point((33, 57), fill=MB_INK)
    d.rectangle([22, 62, 39, 69], fill=MB_WHITE); d.rectangle([36, 62, 39, 69], fill=MB_WHITE_LO)
    d.rectangle([30, 62, 31, 69], fill=MB_BLUE)
    d.rectangle([41, 50, 47, 60], fill=MB_PAPER); d.rectangle([42, 53, 46, 53], fill=MB_VERM)          # a price card
    d.rectangle([42, 56, 46, 56], fill=MB_PAPER_LO)
    d.rectangle([9, 70, 52, 73], fill=MB_DECK[2]); d.rectangle([9, 70, 52, 70], fill=MB_DECK_HI)       # the sill
    d.rectangle([9, 73, 52, 73], fill=MB_DECK_LO)
    d.rectangle([58, 45, 84, 72], fill=MB_BLUE_LO)                # the timetable, a boat on it
    d.rectangle([59, 46, 83, 71], fill=MB_PAPER); d.rectangle([59, 46, 83, 46], fill=MB_WHITE)
    for y, a, b in ((53, 63, 78), (54, 64, 77), (55, 65, 76), (56, 66, 75)):                           # the hull
        d.rectangle([a, y, b, y], fill=MB_BLUE)
    d.rectangle([66, 50, 73, 52], fill=MB_BLUE); d.rectangle([68, 48, 70, 49], fill=MB_VERM)
    for x in (67, 69, 71):
        d.point((x, 51), fill=MB_WHITE)
    for x in range(63, 80, 4):
        d.rectangle([x, 58, x + 1, 58], fill=MB_SKY)
    for y in (62, 65, 68):
        d.rectangle([61, y, 70, y], fill=MB_PAPER_LO); d.rectangle([74, y, 81, y], fill=MB_BLUE_HI)
    mb_disc(px, 16, 81, 6, lambda dx, dy: None if dx * dx + dy * dy < 30 else                         # a life ring
            MB_WHITE if abs(dx) < 3 or abs(dy) < 3 else MB_VERM_LO if dx + dy > 6 else MB_VERM)
    mb_step(d, 5, 90, 90)
    hl.outline(im)
    return im


def oyster(d, x, y):
    """An oyster on the half shell."""
    d.rectangle([x, y + 1, x + 5, y + 2], fill=MB_GREY_LO); d.rectangle([x + 1, y, x + 4, y], fill=MB_GREY)
    d.rectangle([x + 2, y + 1, x + 3, y + 1], fill=MB_WHITE)


def oyster_shack():
    """A grilled-oyster shack, 4x3: a patched tin roof seen from above with a stovepipe and its smoke, a
    board reading kaki and a tab reading yaki, glass floats; grey weathered boards; an open counter in the
    dark under three dim lamps, a cook, oysters over the coals; crates of shells; a door of dark glass under
    a blue noren (east cell)."""
    im, d = canvas(4, 3)                 # 128 x 96
    px = im.load()
    # ---- the roof, seen from above: corrugated tin, patched and rusting ----
    for y in range(9, 29):
        for x in range(2, 126):
            k = (x - 2) % 4
            c = MB_TIN_HI if k == 0 else MB_TIN_LO if k == 3 else MB_TIN
            if k in (1, 2) and speck((x - 2) // 4, y // 4, 4) < 9 and speck(x, y, 3) < 80:
                c = MB_VERM_LO                                    # rust
            if 58 <= x < 82 and y < 19:
                c = MB_WHITE_LO if k == 0 else MB_GREY_LO if k == 3 else MB_GREY   # a newer sheet
            px[x, y] = c
    d.rectangle([2, 6, 125, 8], fill=MB_GREY); d.rectangle([2, 6, 125, 6], fill=MB_WHITE_LO)          # the ridge cap
    d.rectangle([2, 8, 125, 8], fill=MB_GREY_LO)
    d.rectangle([58, 19, 81, 19], fill=MB_TIN_DK); d.rectangle([82, 9, 82, 19], fill=MB_TIN_DK)        # the sheet's shade
    d.rectangle([2, 27, 125, 28], fill=MB_TIN_DK)                 # the eave
    d.rectangle([6, 29, 121, 29], fill=MB_INK)
    d.rectangle([104, 9, 107, 14], fill=MB_TIN_DK)                # the stovepipe's shade, the pipe, its smoke
    d.rectangle([96, 3, 103, 13], fill=MB_GREY); d.rectangle([96, 3, 96, 13], fill=MB_WHITE_LO)
    d.rectangle([102, 3, 103, 13], fill=MB_GREY_LO); d.rectangle([94, 2, 105, 3], fill=MB_GREY_LO)
    d.rectangle([94, 2, 105, 2], fill=MB_GREY)
    for x0, y0, x1, y1 in ((106, 2, 111, 4), (110, 0, 116, 2), (115, 2, 120, 3)):                    # opaque, stepped
        d.rectangle([x0, y0, x1, y1], fill=MB_WHITE); d.rectangle([x0, y1, x1, y1], fill=MB_WHITE_LO)
    # ---- the fascia: the oyster board, a tab, glass floats ----
    d.rectangle([6, 30, 121, 46], fill=MB_BOARD_LO); d.rectangle([6, 30, 121, 31], fill=MB_DARK)
    d.rectangle([9, 31, 51, 46], fill=MB_DARK)
    d.rectangle([10, 32, 50, 45], fill=MB_PAPER); d.rectangle([10, 32, 50, 32], fill=MB_WHITE)
    hl.text(im, 17, 33, 'カ', MB_VERM_LO); hl.text(im, 33, 33, 'キ', MB_VERM_LO)
    d.rectangle([56, 33, 90, 45], fill=MB_BLUE); d.rectangle([56, 33, 90, 33], fill=MB_BLUE_HI)
    hl.text(im, 62, 34, 'ヤ', MB_WHITE); hl.text(im, 75, 34, 'キ', MB_WHITE)
    for i, x in enumerate((100, 109, 118)):                       # floats in nets
        d.rectangle([x - 1, 32, x - 1, 35], fill=MB_PAPER)
        if i == 1:
            mb_float(px, x, 40, MB_EMBER, MB_SKIN, MB_VERM_LO)
        else:
            mb_float(px, x, 40)
    # ---- the body: grey weathered boards ----
    for x in range(6, 122):
        for y in range(47, 90):
            k = (x - 6) % 7
            c = MB_BOARD_HI if k == 0 else MB_BOARD_LO if k == 6 else MB_BOARD
            if k in (2, 3) and speck((x - 6) // 7, y // 5, 2) < 18:
                c = MB_BOARD_LO                                   # the grain, opened by the weather
            px[x, y] = c
    for x in range(115, 122):
        for y in range(47, 90):
            px[x, y] = MB_BOARD_LO if px[x, y] != MB_BOARD_LO else MB_DARK
    # the open counter (cells 0-2): three dim lamps, the cook, the grill, oysters over the coals
    d.rectangle([8, 48, 87, 74], fill=MB_INK)
    d.rectangle([9, 49, 86, 73], fill=MB_DARK)
    for x in (22, 46, 70):
        d.rectangle([x, 49, x, 52], fill=MB_INK)
        d.rectangle([x - 2, 53, x + 2, 54], fill=MB_GOLD); d.rectangle([x - 1, 55, x + 1, 55], fill=MB_GOLD)
        d.point((x, 54), fill=MB_GOLD_HI)
    d.rectangle([52, 54, 62, 56], fill=MB_WHITE)                  # the cook: a headband, an apron
    d.rectangle([52, 57, 62, 66], fill=MB_SKIN); d.point((55, 61), fill=MB_INK); d.point((59, 61), fill=MB_INK)
    d.rectangle([49, 66, 65, 72], fill=MB_BLUE); d.rectangle([49, 66, 49, 72], fill=MB_BLUE_HI)
    d.rectangle([66, 67, 69, 68], fill=MB_SKIN); d.rectangle([69, 69, 72, 70], fill=MB_SKIN)
    d.rectangle([12, 69, 44, 69], fill=MB_GREY_LO)                # the mesh
    for y in range(70, 74):                                       # the coal bed
        for x in range(12, 45):
            k = speck(x, y, 8)
            px[x, y] = MB_EMBER if k < 22 else MB_VERM_LO if k < 55 else MB_INK
    for x in (14, 22, 30, 38):
        oyster(d, x, 66)
    for x0, y0 in ((17, 61), (33, 59), (26, 56)):                 # their steam, opaque and stepped
        d.rectangle([x0, y0, x0 + 2, y0], fill=MB_GREY); d.rectangle([x0 + 2, y0 - 2, x0 + 3, y0 - 1], fill=MB_GREY)
    for x in (70, 78):                                            # plates of them, opened, at the east end
        d.rectangle([x - 1, 72, x + 6, 72], fill=MB_WHITE)
        oyster(d, x, 69)
    d.rectangle([7, 74, 88, 77], fill=MB_DECK[2]); d.rectangle([7, 74, 88, 74], fill=MB_BOARD_HI)      # the counter
    d.rectangle([7, 77, 88, 77], fill=MB_BOARD_LO)
    d.rectangle([12, 79, 40, 89], fill=MB_BLUE); d.rectangle([12, 79, 40, 79], fill=MB_BLUE_HI)        # a banner: a white fish
    for y, a, b in ((82, 21, 27), (83, 18, 30), (84, 17, 32), (85, 18, 30), (86, 21, 27)):
        d.rectangle([a, y, b, y], fill=MB_WHITE)
    for y, a in ((81, 35), (82, 34), (83, 33), (84, 32), (85, 33), (86, 34), (87, 35)):
        d.rectangle([a, y, 36, y], fill=MB_WHITE)
    d.point((20, 83), fill=MB_BLUE)
    for x0 in (46, 60, 74):                                       # crates of shells
        d.rectangle([x0, 81, x0 + 11, 89], fill=MB_BLUE); d.rectangle([x0, 81, x0 + 11, 81], fill=MB_BLUE_HI)
        d.rectangle([x0, 81, x0, 89], fill=MB_BLUE_HI); d.rectangle([x0 + 1, 85, x0 + 11, 85], fill=MB_INK)
        d.rectangle([x0 + 11, 82, x0 + 11, 89], fill=MB_INK)
        for x in range(x0 + 1, x0 + 10, 3):
            d.point((x, 80), fill=MB_GREY); d.point((x + 1, 79 + x % 2), fill=MB_WHITE)
    # the door (cell 3): timber leaves glazed dark, a short blue noren with a wave
    d.rectangle([94, 49, 117, 90], fill=MB_INK)
    for x0 in (95, 106):
        d.rectangle([x0, 51, x0 + 10, 90], fill=MB_DECK[2]); d.rectangle([x0, 51, x0, 90], fill=MB_BOARD_HI)
        d.rectangle([x0 + 10, 51, x0 + 10, 90], fill=MB_BOARD_LO)
        dark_pane(d, x0 + 2, 60, x0 + 8, 74, 6)
        d.rectangle([x0 + 2, 78, x0 + 8, 86], fill=MB_BOARD_LO)
    d.rectangle([93, 49, 118, 58], fill=MB_BLUE); d.rectangle([93, 49, 118, 49], fill=MB_BLUE_HI)
    for x in (101, 110):
        d.rectangle([x, 50, x, 59], fill=MB_INK)
    for x in range(94, 118):
        if x not in (101, 110):
            px[x, 53 + MB_WAVE[x % 8]] = MB_WHITE
    mb_step(d, 4, 123, 90)
    hl.outline(im)
    return im


# ==============================================================================
# Sendai's own street lamps (their keys hold `lamp-post`, so DayNight gives them a halo)
# ==============================================================================
def andon_lamp():
    """The samurai quarter's lamp: a slim black-lacquer post with gilt bands
    carrying a square paper lantern, its paper dim gold, under a little copper
    cap seen from above."""
    im, d = canvas(1, 2)                 # 32 x 64
    block(d, 10, 58, 21, 61, S_ST, S_ST_HI, S_ST_DK)
    lq_post(d, 14, 27, 17, 58, bands=False)
    gold_band(d, 14, 30, 17, 2); gold_band(d, 14, 52, 17, 2)
    d.rectangle([8, 25, 23, 26], fill=S_LQ); d.rectangle([8, 25, 23, 25], fill=S_GILT_LO)   # the lantern's shelf
    d.rectangle([9, 10, 22, 24], fill=S_LQ)                       # its frame
    d.rectangle([10, 11, 21, 23], fill=S_GILT)                    # the paper, lit dim
    d.rectangle([10, 21, 21, 23], fill=S_GILT_LO)
    d.rectangle([12, 13, 13, 15], fill=S_GILT_HI); d.rectangle([18, 13, 19, 15], fill=S_GILT_HI)
    d.rectangle([15, 11, 16, 23], fill=S_LQ); d.rectangle([10, 17, 21, 17], fill=S_LQ)
    d.rectangle([9, 10, 9, 24], fill=S_LQ_EDGE); d.rectangle([22, 10, 22, 24], fill=S_LQ_LO)
    for y in range(4, 10):                                        # the copper cap: its west face lit, its east in shade
        w = 3 + (y - 4) * 2 - (y - 4) // 3
        for x in range(15 - w, 17 + w):
            c = S_CU_DK if y == 9 else (S_CU_HI if x < 15 - (y - 4) else (S_CU_LO if x > 16 + (y - 4) else S_CU))
            d.point((x, y), fill=c)
    block(d, 15, 1, 16, 3, S_GILT, None, S_GILT_LO); d.point((15, 1), fill=S_GILT_HI)
    outline(im)
    return im


def bay_lamp():
    """The bay front's lamp, 1x2: a tarred timber pile with a rope whipping, a ship's lantern in dim gold hung
    from an iron bracket, a glass float at its foot; its shade on the ground."""
    im, d = canvas(1, 2)                 # 32 x 64
    px = im.load()
    d.rectangle([12, 12, 17, 60], fill=MB_HALL_DK)                # the pile
    d.rectangle([12, 12, 13, 60], fill=MB_PILE); d.rectangle([17, 12, 17, 60], fill=MB_DARK)
    for y in range(16, 58, 9):
        d.point((15, y), fill=MB_DARK); d.point((14, y + 4), fill=MB_PILE)   # the grain
    d.rectangle([11, 10, 18, 11], fill=MB_HALL_DK); d.rectangle([11, 10, 18, 10], fill=MB_PILE)
    for y in range(40, 45):                                       # a rope whipping
        d.rectangle([11, y, 18, y], fill=MB_PAPER if y % 2 == 0 else MB_PAPER_LO)
        d.point((18, y), fill=MB_PAPER_LO)
    d.rectangle([18, 15, 28, 16], fill=MB_DARK)                   # the bracket and its brace
    for k in range(6):
        d.point((18 + k, 22 - k), fill=MB_DARK); d.point((19 + k, 22 - k), fill=MB_DARK)
    d.rectangle([26, 17, 26, 19], fill=MB_DARK)
    d.rectangle([22, 20, 30, 21], fill=MB_HALL_DK); d.rectangle([22, 20, 30, 20], fill=MB_PILE)        # the lantern
    d.rectangle([23, 22, 29, 31], fill=MB_GOLD)
    d.rectangle([29, 22, 29, 31], fill=MB_GOLD_LO); d.rectangle([23, 31, 29, 31], fill=MB_GOLD_LO)
    d.rectangle([26, 22, 26, 31], fill=MB_HALL_DK); d.rectangle([23, 26, 29, 26], fill=MB_HALL_DK)
    d.rectangle([24, 23, 25, 25], fill=MB_GOLD_HI)                # its flame, behind the glass
    d.rectangle([22, 32, 30, 33], fill=MB_HALL_DK); d.rectangle([22, 32, 30, 32], fill=MB_PILE)
    d.point((26, 34), fill=MB_DARK)
    mb_float(px, 24, 57)                                          # a glass float at its foot
    return on_shade(im, 18, 58, 12)


# ==============================================================================
# More of Sendai's own fronts: the arcade's shops, an izakaya, a mid-rise
# ==============================================================================
KANA_SA = ['.#...#.', '#######', '.#...#.', '.#...#.', '.....#.', '....#..', '..##...']      # サ, hand-set


def kokeshi_shop():
    im, d = canvas(3, 3)                 # 96 x 96
    sa_shop_roof(d)                                               # the roof, seen from above
    sa_face(d, 5, 17, 90, 90, SA_TILE, SA_WHITE, SA_TILE_LO)      # plaster
    d.rectangle([88, 17, 90, 90], fill=SA_TILE_LO); d.rectangle([5, 17, 90, 17], fill=SA_TILE_LO)
    d.rectangle([6, 19, 89, 36], fill=SA_RED_LO)                  # the board
    d.rectangle([7, 20, 88, 35], fill=SA_RED)
    d.rectangle([7, 20, 88, 20], fill=SA_RED_HI); d.rectangle([7, 20, 7, 35], fill=SA_RED_HI)
    sa_label(d, 'KOKESHI', 7, 21, SA_WHITE, SA_RED_LO)
    d.rectangle([3, 38, 92, 41], fill=SA_WOOD_LO); d.rectangle([3, 38, 92, 38], fill=SA_WOOD)
    # the window (cells 0-1): two shelves of dolls behind dark glass
    d.rectangle([9, 44, 43, 85], fill=SA_WOOD_LO)
    pane(d, 10, 45, 42, 84)
    bands = (SA_RED, SA_MOSS_LO, SA_RED_HI)
    for row, y in enumerate((49, 69)):
        d.rectangle([10, y + 13, 42, y + 14], fill=SA_WOOD); d.rectangle([10, y + 15, 42, y + 15], fill=SA_WOOD_LO)
        for i in range(4):
            sa_doll(d, 12 + i * 8, y, bands[(i + row) % 3])
    # the shop's great doll standing out front, between window and door, on its stand
    sa_doll(d, 46, 51, SA_RED, 2, SA_WHITE, SA_STEEL_HI, ink=True)
    d.rectangle([44, 77, 59, 89], fill=SA_INK)
    d.rectangle([45, 78, 58, 88], fill=SA_WOOD); d.rectangle([45, 78, 58, 78], fill=SA_WOOD_HI)
    d.rectangle([57, 79, 58, 88], fill=SA_WOOD_LO)
    for y in (82, 85):
        d.rectangle([46, y, 56, y], fill=SA_WOOD_LO)
    # the door (cell 2): glass under a vermilion noren with a white ring
    d.rectangle([62, 44, 86, 90], fill=SA_WOOD_LO)
    sa_door_pair(d, 63, 54, 85, 90, SA_WOOD_LO)
    d.rectangle([62, 44, 86, 56], fill=SA_RED); d.rectangle([62, 44, 86, 44], fill=SA_RED_HI)
    d.rectangle([62, 56, 86, 56], fill=SA_RED_LO)
    for x in (70, 78):
        d.rectangle([x, 45, x, 57], fill=SA_RED_LO)
    sa_bitmap(d, SA_RING, 71, 46, SA_WHITE)
    sa_posts(d, (5, 59, 87), 42)                                  # timber posts
    d.rectangle([9, 86, 43, 90], fill=SA_TILE); d.rectangle([9, 86, 43, 86], fill=SA_TILE_LO)
    for x in range(12, 42, 5):
        d.point((x, 88), fill=SA_RED)
    sa_foot(d)
    outline(im)
    return im



INDIGO_S, INDIGO_S_HI, INDIGO_S_LO = rgb('2c3d6a'), rgb('4b6396'), rgb('1e2a4c')


def sasakama_shop():
    im, d = canvas(3, 3)                 # 96 x 96
    sa_shop_roof(d)                                               # the roof, seen from above
    for x in range(5, 91):                                        # the upper wall: indigo-stained boards
        k = (x - 5) % 6
        d.rectangle([x, 17, x, 37], fill=SA_IND_LO if k == 5 else (SA_IND_HI if k == 0 else SA_IND))
    d.rectangle([5, 17, 90, 17], fill=SA_IND_LO)
    d.rectangle([12, 19, 83, 36], fill=SA_IND_LO)                 # the board: sa-sa-ka-ma in kana
    d.rectangle([13, 20, 82, 35], fill=SA_TILE)
    d.rectangle([13, 20, 82, 20], fill=SA_WHITE); d.rectangle([13, 35, 82, 35], fill=SA_TILE_LO)
    glyph(d, KANA_SA, 17, 21, SA_IND, 2); glyph(d, KANA_SA, 33, 21, SA_IND, 2)
    kana(d, ['ka'], 49, 21, SA_IND, 2); kana(d, ['ma'], 65, 21, SA_IND, 2)
    sa_kawara(d, 4, 38, 91, 39); sa_kawara(d, 2, 40, 93, 47)     # a tiled pent over the front
    d.rectangle([4, 38, 91, 38], fill=SA_KAWARA_HI)
    d.rectangle([5, 48, 90, 90], fill=SA_WOOD_LO); d.rectangle([5, 48, 90, 48], fill=SA_INK)
    # the grill window (cells 0-1): cakes toasting on skewers over charcoal, a cook
    d.rectangle([9, 50, 57, 80], fill=SA_GLASS)
    d.rectangle([9, 50, 57, 51], fill=SA_GLASS_LO); d.rectangle([9, 52, 57, 52], fill=SA_GOLD)
    d.rectangle([36, 55, 45, 66], fill=SA_SKIN)                   # the cook: a white kerchief, an indigo apron
    d.rectangle([35, 53, 46, 56], fill=SA_WHITE); d.point((38, 60), fill=SA_INK); d.point((43, 60), fill=SA_INK)
    d.rectangle([33, 65, 48, 73], fill=SA_IND); d.rectangle([33, 65, 48, 65], fill=SA_IND_HI)
    for x, y in sa_seg(33, 68, 27, 71):
        d.rectangle([x, y, x, y + 1], fill=SA_SKIN)
    for y in range(75, 80):                                       # the charcoal
        for x in range(11, 56):
            k = h3(x, y, 8)
            d.point((x, y), fill=SA_RED if k < 30 else (SA_RED_HI if k < 48 else (SA_GOLD if k < 60 else SA_INK)))
    d.rectangle([11, 74, 55, 74], fill=SA_STEEL_LO)
    for i, x in enumerate((11, 24, 37)):
        sa_cake(d, x, 68 + i % 2)
    for x in (13, 22):                                            # a stack ready on a tray
        sa_cake(d, x, 58); sa_cake(d, x + 1, 61)
    d.rectangle([11, 64, 30, 65], fill=SA_WOOD)
    for k, dx in enumerate((0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 1, 0)):   # a wisp of smoke inside the hatch
        d.point((51 + dx, 72 - k), fill=SA_STEEL if k % 4 == 3 else SA_STEEL_LO)
    d.rectangle([7, 80, 59, 83], fill=SA_WOOD); d.rectangle([7, 80, 59, 80], fill=SA_WOOD_HI)
    d.rectangle([7, 83, 59, 83], fill=SA_INK)
    for x in range(8, 58):                                        # a bamboo-leaf frieze under the counter
        if x % 6 < 4:
            d.point((x, 86 + (x // 3) % 2), fill=SA_BAM_LO)
    # the door (cell 2): paper and lattice under an indigo noren with a bamboo leaf
    d.rectangle([63, 50, 86, 90], fill=SA_WOOD_LO)
    for x0, x1 in ((64, 74), (75, 85)):
        y0, y1 = 60, 89
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=SA_TILE)
        d.rectangle([x0 + 1, y1 - 9, x1 - 1, y1 - 1], fill=SA_TILE_LO)
        for x in range(x0 + 4, x1, 4):
            d.rectangle([x, y0 + 1, x, y1 - 1], fill=SA_WOOD)
        for y in range(y0 + 7, y1, 7):
            d.rectangle([x0 + 1, y, x1 - 1, y], fill=SA_WOOD)
    d.rectangle([62, 49, 87, 61], fill=SA_IND); d.rectangle([62, 49, 87, 49], fill=SA_IND_HI)
    d.rectangle([62, 61, 87, 61], fill=SA_IND_LO)
    for x in (70, 79):
        d.rectangle([x, 50, x, 62], fill=SA_IND_LO)
    sa_bitmap(d, SA_LEAF, 71, 52, SA_BAM_LO)
    d.rectangle([72, 55, 77, 55], fill=SA_IND_LO)
    sa_posts(d, (5, 60, 88), 48)
    sa_foot(d)
    outline(im)
    return im


def chochin(d, x, y, mark=D_RED):
    """A white paper lantern, unlit, a mark on it."""
    d.rectangle([x + 1, y, x + 5, y], fill=D_INK)
    d.rectangle([x, y + 1, x + 6, y + 9], fill=D_PAPER)
    d.rectangle([x, y + 1, x, y + 9], fill=D_PAPER_HI); d.rectangle([x + 6, y + 1, x + 6, y + 9], fill=D_GREY_HI)
    for yy in (y + 3, y + 7):
        d.rectangle([x + 1, yy, x + 5, yy], fill=D_GREY_HI)
    d.rectangle([x + 2, y + 4, x + 4, y + 6], fill=mark)
    d.rectangle([x + 1, y + 10, x + 5, y + 10], fill=D_INK)


def izakaya():
    """An alley izakaya, 3x4: a kawara roof seen from above, weathered boards
    and two dark windows upstairs, a row of unlit paper lanterns under the
    eave, a long indigo noren, a red lantern and crates."""
    im, d = canvas(3, 4)                 # 96 x 128
    kawara(im, 2, 6, 93, 25)                                      # the roof, seen from above
    d.rectangle([2, 3, 93, 5], fill=roof_tile(0, 0)); d.rectangle([2, 3, 93, 3], fill=D_GREEN)      # the ridge cap
    d.rectangle([2, 26, 93, 26], fill=D_INK)
    for x in range(6, 90):                                        # upstairs: grey weathered boards
        for y in range(27, 67):
            k = (x - 6) % 7
            d.point((x, y), fill=D_GREY_HI if k == 0 else (D_GREY_LO if k == 6 else D_GREY))
    d.rectangle([6, 27, 89, 28], fill=D_GREY_LO)                  # the eave's shadow
    for x0 in (9, 58):                                            # two windows, dark glass, a rail before them
        d.rectangle([x0 - 1, 32, x0 + 29, 55], fill=D_BRONZE_LO)
        dark_pane(d, x0, 33, x0 + 28, 54)
        for x in range(x0 + 7, x0 + 28, 7):
            d.rectangle([x, 33, x, 54], fill=D_BRONZE_LO)
        d.rectangle([x0 - 2, 56, x0 + 30, 57], fill=D_BRONZE); d.rectangle([x0 - 2, 56, x0 + 30, 56], fill=D_GREY_HI)
        for x in range(x0 - 1, x0 + 30, 4):
            d.rectangle([x, 58, x, 61], fill=D_BRONZE_LO)
        d.rectangle([x0 - 2, 62, x0 + 30, 63], fill=D_BRONZE_LO)
    d.rectangle([41, 30, 54, 59], fill=D_PAPER)                   # an upright board: sa-ke
    d.rectangle([41, 30, 54, 59], outline=D_BRONZE_LO)
    hl.text(im, 43, 33, 'サケ', D_RED, vertical=True)
    kawara(im, 1, 67, 94, 75)                                     # the pent roof over the door
    d.rectangle([1, 76, 94, 76], fill=D_INK)
    d.rectangle([6, 77, 89, 122], fill=D_CHAR)                    # the ground floor, open to the street
    for i, x in enumerate(range(9, 86, 10)):                      # the lanterns
        chochin(d, x, 78, D_RED if i % 2 == 0 else D_INDIGO)
    d.rectangle([8, 91, 35, 121], fill=D_INK)                     # the counter (cell 0): bottles, a cook
    for x, c in ((10, D_SAGE_DK), (15, D_BRONZE), (20, D_INDIGO)):
        d.rectangle([x, 96, x + 2, 104], fill=c); d.rectangle([x + 1, 94, x + 1, 95], fill=D_PAPER)
    d.rectangle([25, 96, 32, 104], fill=D_SKIN); d.rectangle([24, 94, 33, 96], fill=D_INDIGO)
    d.point((27, 100), fill=D_INK); d.point((30, 100), fill=D_INK)
    d.rectangle([8, 105, 35, 107], fill=D_BRONZE); d.rectangle([8, 105, 35, 105], fill=D_GREY_HI)
    hl.scanlines(im, (8, 108, 35, 121), D_BRONZE, D_BRONZE_LO)
    for x in range(10, 35, 5):
        d.rectangle([x, 108, x, 121], fill=D_BRONZE_LO)
    d.rectangle([38, 90, 61, 122], fill=D_BRONZE_LO)              # the door (cell 1): paper leaves, a long noren
    for x0 in (39, 50):
        d.rectangle([x0, 98, x0 + 10, 121], fill=D_PAPER)
        for x in range(x0 + 2, x0 + 10, 3):
            d.rectangle([x, 98, x, 121], fill=D_BRONZE_LO)
        for y in range(102, 122, 5):
            d.rectangle([x0, y, x0 + 10, y], fill=D_BRONZE_LO)
    d.rectangle([37, 89, 62, 104], fill=D_INDIGO); d.rectangle([37, 89, 62, 89], fill=D_INDIGO_HI)
    for x in (45, 54):
        d.rectangle([x, 89, x, 105], fill=D_INDIGO_LO)
    for x in range(38, 62):                                       # its white wave
        d.point((x, 97 + (0, 1, 1, 0, -1, -1)[x % 6]), fill=D_PAPER_HI)
    akachochin(d, 66, 89, 74, 107)                                # the red lantern by the door (cell 2)
    d.rectangle([69, 94, 71, 101], fill=D_PAPER)
    for y in (108, 115):                                          # crates, stacked
        d.rectangle([66, y, 86, y + 6], fill=D_GOLD); d.rectangle([66, y + 3, 86, y + 3], fill=D_GOLD_LO)
        d.rectangle([86, y, 86, y + 6], fill=D_GOLD_LO); d.rectangle([66, y + 6, 86, y + 6], fill=D_GOLD_LO)
        for x in range(69, 85, 5):
            d.rectangle([x, y + 1, x + 1, y + 2], fill=D_BRONZE_LO)
    for x in (6, 35, 62, 87):
        d.rectangle([x, 77, x + 2, 122], fill=D_GREY)
        d.rectangle([x, 77, x, 122], fill=D_GREY_HI); d.rectangle([x + 2, 77, x + 2, 122], fill=D_GREY_LO)
    d.rectangle([4, 123, 91, 126], fill=D_GREY); d.rectangle([4, 123, 91, 123], fill=D_GREY_HI)      # the step
    d.rectangle([4, 126, 91, 126], fill=D_GREY_LO)
    hl.outline(im)
    return im


def roundel(d, cx, y, rows, c, vein):
    """A stepped keyaki-leaf roundel: one row span a pixel row, a vein down the middle."""
    for k, hw in enumerate(rows):
        d.rectangle([cx - hw, y + k, cx + hw, y + k], fill=c)
    d.rectangle([cx, y + 1, cx, y + len(rows) - 2], fill=vein)


def midrise():
    """Sendai's mid-rise: a six-storey store in pale tile under a slate roof
    with its AOBA board, ribbon windows of dark glass in green frames, a red
    upright banner down its east pier, a green canopy, show windows and doors."""
    im, d = canvas(4, 6)                 # 128 x 192
    slab_roof(im, 4, 2, 123, 23)
    d.rectangle([24, 5, 103, 19], fill=D_GREEN)                   # the board on the roof
    d.rectangle([24, 5, 103, 5], fill=D_GREEN_HI); d.rectangle([24, 19, 103, 19], fill=D_GREEN_LO)
    d.rectangle([24, 5, 103, 19], outline=D_GOLD)
    for i, ch in enumerate('AOBA'):
        hl.text(im, 40 + i * 14, 8, ch, D_GOLD)
    for x in (30, 97):
        roundel(d, x, 9, (1, 2, 3, 3, 3, 2, 1), D_GOLD, D_GREEN)
    d.rectangle([4, 24, 123, 25], fill=D_PAPER_LO)                # the cornice
    for y in range(26, 151):                                      # the body: pale tile
        for x in range(6, 122):
            joint = (y - 26) % 6 == 5 or (x - 6) % 12 == 11
            d.point((x, y), fill=D_PAPER_JOINT if joint else D_PAPER)
    d.rectangle([6, 26, 6, 150], fill=D_PAPER_HI); d.rectangle([114, 26, 121, 150], fill=D_PAPER_JOINT)
    for f in range(5):                                            # five floors of ribbon window (cells 0-2)
        y = 30 + f * 24
        d.rectangle([10, y, 91, y + 14], fill=D_GREEN)
        for i, x in enumerate(range(11, 90, 10)):
            dark_pane(d, x, y + 1, x + 8, y + 13)
            if (i + f) % 3 == 0:                                  # a blind half down
                d.rectangle([x, y + 1, x + 8, y + 6], fill=D_PAPER); d.rectangle([x, y + 7, x + 8, y + 7], fill=D_PAPER_JOINT)
        d.rectangle([10, y + 15, 91, y + 15], fill=D_PAPER_HI); d.rectangle([10, y + 16, 91, y + 16], fill=D_PAPER_LO)
    d.rectangle([97, 30, 110, 134], fill=D_RED)                   # the upright banner down the east pier
    d.rectangle([97, 30, 97, 134], fill=D_RED_HI); d.rectangle([110, 30, 110, 134], fill=D_RED_LO)
    hl.text(im, 101, 38, 'AOBA', D_PAPER_HI, vertical=True, pitch=14)
    roundel(d, 103, 108, (2, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 2), D_GOLD, D_RED)
    dark_pane(d, 98, 138, 109, 148)
    d.rectangle([2, 150, 125, 157], fill=D_GREEN)                 # the canopy and the ground floor
    d.rectangle([2, 150, 125, 150], fill=D_GREEN_HI); d.rectangle([2, 156, 125, 157], fill=D_GREEN_LO)
    for x in range(5, 124, 6):
        d.point((x, 157), fill=D_GOLD)
    d.rectangle([6, 158, 121, 186], fill=rgb('2c2d51'))
    for i, x0 in enumerate((9, 98)):                              # show windows (cells 0 and 3)
        dark_pane(d, x0, 161, x0 + 21, 184)
        for k, x in enumerate((x0 + 3, x0 + 13)):                 # dressed figures
            d.rectangle([x + 1, 165, x + 3, 168], fill=D_SKIN)
            d.rectangle([x, 169, x + 4, 178], fill=(D_RED, D_GOLD, D_GREEN)[(k + i * 2) % 3])
            d.rectangle([x + 1, 179, x + 3, 183], fill=D_GLASS_LO)
    for x0, c in ((33, D_RED), (88, D_GOLD)):                     # autumn sale banners
        d.rectangle([x0, 160, x0 + 6, 182], fill=c)
        for y in (164, 170, 176):
            d.rectangle([x0 + 2, y, x0 + 4, y + 2], fill=D_PAPER_HI)
    for x0 in (42, 65):                                           # the doors (cells 1-2): steel frames, dark glass
        d.rectangle([x0, 162, x0 + 20, 186], fill=D_GREY); d.rectangle([x0, 162, x0, 186], fill=D_GREY_HI)
        dark_pane(d, x0 + 2, 164, x0 + 9, 185, 7); dark_pane(d, x0 + 11, 164, x0 + 18, 185, 7)
        d.point((x0 + 9, 175), fill=D_GREY_HI); d.point((x0 + 11, 175), fill=D_GREY_HI)
    d.rectangle([42, 158, 85, 160], fill=D_GOLD); d.rectangle([42, 161, 85, 161], fill=D_GOLD_LO)
    for x in (6, 30, 40, 86, 96, 119):
        d.rectangle([x, 158, x + 2, 186], fill=D_PAPER)
        d.rectangle([x, 158, x, 186], fill=D_PAPER_HI); d.rectangle([x + 2, 158, x + 2, 186], fill=D_PAPER_JOINT)
    d.rectangle([4, 186, 123, 189], fill=D_GREY); d.rectangle([4, 186, 123, 186], fill=D_GREY_HI)   # the step
    d.rectangle([4, 189, 123, 189], fill=D_SLATE_LO)
    hl.outline(im)
    return im


LOG = ['.hhh.', 'hhooo', 'hoxol', 'hoool', '.lll.']


def samurai_store():
    """A thatched outbuilding for a house court, 3x3: black boards, wide plank
    doors with iron straps, firewood stacked under the eave, a straw raincoat."""
    im, d = canvas(3, 3)                 # 96 x 96
    thatch_roof(d, 3, 92, 14, 40, 25, 12)
    d.rectangle([7, 46, 88, 88], fill=S_LQ_LO)
    lacquer_boards(d, 8, 47, 87, 83, studs=True)
    cut_stone(d, 7, 84, 88, 89, ch=6, bw=16)
    d.rectangle([33, 50, 62, 88], fill=S_LQ)                      # the doors (cell 1)
    for x0 in (34, 48):
        d.rectangle([x0, 52, x0 + 13, 88], fill=S_WD)
        d.rectangle([x0, 52, x0, 88], fill=S_WD_HI); d.rectangle([x0 + 13, 52, x0 + 13, 88], fill=S_WD_LO)
        for x in range(x0 + 3, x0 + 13, 4):
            d.rectangle([x, 52, x, 88], fill=S_WD_LO)
        for y in (58, 80):                                        # iron straps, gilt nails
            d.rectangle([x0, y, x0 + 13, y + 1], fill=S_LQ_HI); d.rectangle([x0, y, x0 + 13, y], fill=S_LQ_EDGE)
            d.point((x0 + 2, y), fill=S_GILT); d.point((x0 + 11, y), fill=S_GILT)
    block(d, 46, 68, 49, 72, S_GILT, None, S_GILT_LO); d.point((46, 68), fill=S_GILT_HI)   # the lock
    d.rectangle([33, 50, 62, 51], fill=S_LQ_HI); d.rectangle([33, 50, 62, 50], fill=S_GILT_LO)
    for row in range(3):                                          # firewood, stacked end-on (cell 0)
        for i in range(5 - row % 2):
            pix(d, LOG, 9 + i * 5 + (row % 2) * 2, 83 - row * 5, {'o': S_WD, 'h': S_WD_HI, 'l': S_WD_LO, 'x': S_WD_LO})
    taper(d, 56, 76, (70, 80), (66, 84), S_TH)                    # a straw raincoat on a peg (cell 2)
    for x in range(67, 84, 2):
        d.rectangle([x, 62 + x % 4, x, 76 + x % 3], fill=S_TH_LO)
    taper(d, 56, 76, (70, 70), (66, 66), S_TH_HI)
    d.rectangle([73, 53, 77, 56], fill=S_TH_DK)
    for y, x0, x1, c in ((49, 73, 77, S_TH_HI), (50, 71, 79, S_TH_HI), (51, 69, 81, S_TH), (52, 68, 82, S_TH),
                         (53, 68, 82, S_TH_LO), (54, 70, 80, S_TH_DK)):               # and its hat
        d.rectangle([x0, y, x1, y], fill=c)
    for x in (7, 31, 62, 86):
        lq_post(d, x, 46, x + 2, 88, bands=False)
    shoe_stone(d, 36, 59, 88)
    block(d, 5, 90, 90, 92, S_ST_LO, S_ST, S_ST_DK)
    outline(im)
    return im


# ==============================================================================
# Ground families (opaque, 9 autotile roles)
# ==============================================================================
def _edge(role, x, y):
    """Distance in from the sides the role names, and the coordinate along the
    nearer one."""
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


# The six grounds in the house look (docs/generators-and-checks.md, "House look: GuttyKreum"): every
# colour is one the GuttyKreum sheets use, each slab, paver, tile, brick and plank is lit from the upper
# left, no face is one colour from edge to edge, and each kerb ends in one dithered row of its shadow.
GRANITE_HI, GRANITE, GRANITE_LO, GRANITE_JOINT = rgb('dae2e4'), rgb('bcc7cc'), rgb('a4b0b5'), rgb('949bb2')


def _lit(gap, x, y, face, hi, lo):
    """Light from the upper left on a jointed floor: a piece's top row and left column (the pixels
    just below or right of a joint) take `hi`, its bottom row and right column `lo`."""
    if gap(x + 1, y) or gap(x, y + 1):
        return lo
    if gap(x - 1, y) or gap(x, y - 1):
        return hi
    return face


def _stone_kerb(m, along, shadow):
    """A pale granite kerb, 4 wide: a lit lip, a face jointed every 16, its far edge, then one
    dithered row of shadow (`shadow` is the two tones of the floor it falls on)."""
    if m == 3:
        return shadow[along % 2]
    if m == 0:
        return GRANITE_HI
    if along % 16 == 15:
        return GRANITE_JOINT
    return GRANITE if m == 1 else GRANITE_LO


PAVERS = (rgb('c2ac9e'), rgb('b3aaa0'), rgb('c2ac9e'), rgb('be9e8c'))
PAVER_HI, PAVER_LO, PAVER_JOINT = rgb('d2bab0'), rgb('a68777'), rgb('8e7366')
LEAF, LEAF_HI, LEAF_RUS, LEAF_LO = rgb('c6a663'), rgb('f3d890'), rgb('ce6a42'), rgb('a7843b')


def _paver_gap(x, y):
    return y % 4 == 3 or (x + (y // 4 % 2) * 4) % 8 == 7


def jozenji_tex(x, y):
    """Warm stone pavers in running bond (8 x 4, period 32), each lit on its top row and left
    column, with keyaki leaves fallen on them in gilt and russet."""
    if _paver_gap(x, y):
        return PAVER_JOINT
    if h3(x, y, 31) < 5 or h3(x - 1, y, 31) < 5:
        return LEAF if h3(x, y, 2) % 3 else LEAF_HI               # keyaki leaves, fallen
    if h3(x, y, 47) < 4:
        return LEAF_RUS
    if h3(x, y, 53) < 2:
        return LEAF_LO
    j = y // 4
    u = x + (j % 2) * 4
    return _lit(_paver_gap, x, y, PAVERS[(u // 8 * 3 + j * 5) % 4], PAVER_HI, PAVER_LO)


def jozenji_kerb(m, along):
    return _stone_kerb(m, along, (PAVER_JOINT, PAVER_LO))


RAKE_HI, RAKE_LO = rgb('b0b5d7'), rgb('868da9')
GRAVEL, GRIT_HI, GRIT_LO = rgb('a2a3bd'), rgb('adb2c2'), rgb('949bb2')


def lane_tex(x, y):
    """Plain raked gravel: fine cool-grey grit, the rake's lines running with the lane in a slow
    wave (period 32, so cells join): a lit ridge, the face, its shadow, the trough."""
    k = h3(x, y, 17)
    rake = (y + round(1.5 * math.sin(x * math.pi / 16))) % 4
    if rake == 0:
        return GRIT_HI if k > 200 else RAKE_HI                    # the ridge, lit
    if rake == 2:
        return GRAVEL if k > 200 else RAKE_LO                     # its shadow
    if rake == 3:
        return GRIT_LO if k > 215 else GRIT_HI                    # the trough
    return GRIT_HI if k < 20 else (GRIT_LO if k > 232 else GRAVEL)


# each stepping stone: its top row, then (x0, x1) a row
STEPPING = {'a': [(5, [(12, 19), (10, 22), (8, 24), (7, 25), (6, 26), (6, 26), (5, 27), (5, 27), (5, 27), (5, 27),
                       (6, 27), (6, 27), (6, 26), (7, 26), (7, 25), (8, 25), (9, 24), (10, 22), (12, 20)])],
            'b': [(4, [(8, 12), (6, 13), (4, 14), (3, 15), (3, 15), (3, 16), (4, 16), (4, 15), (5, 15), (6, 14),
                       (7, 12)]),
                  (16, [(20, 24), (18, 26), (17, 27), (16, 28), (16, 28), (16, 29), (16, 29), (17, 28), (17, 28),
                        (18, 27), (19, 26), (21, 24)])],
            'c': [(9, [(4, 27)] * 13)]}


def stepping_stone(variant):
    """Stepping stones to lay ON the gravel (flat, see-through round them, so
    no ink line): -a one broad stone, -b two smaller ones, -c a cut slab. Each
    is lit along its north and west arris, shaded along its south and east,
    worn pale in the middle, with its shadow on the gravel."""
    im, d = canvas(1, 1)                 # 32 x 32
    stones = [{(x, y0 + i) for i, (a, b) in enumerate(rows) for x in range(a, b + 1)}
              for y0, rows in STEPPING[variant]]
    for stone in stones:
        for x, y in sorted(stone):
            d.point((x + 1, y + 2), fill=S_ST_DK)
    for stone in stones:
        for x, y in sorted(stone):
            if (x, y - 1) not in stone or (x - 1, y) not in stone:
                c = S_ST_HI
            elif (x, y + 1) not in stone or (x + 1, y) not in stone:
                c = S_ST_LO
            elif all((x + dx, y + dy) in stone for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4))):
                c = S_WORN
            else:
                c = S_ST
            d.point((x, y), fill=c)
    return im


KERB_DK = (rgb('848295'), rgb('5f6177'), rgb('47485d'))


def lane_kerb(m, along):
    """Dark kerb stones of uneven length: a lit top, a face, and one dithered row of shadow."""
    if m == 2:
        return KERB_DK[2] if along % 2 else RAKE_LO
    if along % 11 == 10:
        return KERB_DK[2]
    return KERB_DK[m]


YARD = (rgb('aa4d31'), rgb('904a37'), rgb('aa4d31'), rgb('8a3a22'))
YARD_HI, YARD_LO, YARD_JOINT = rgb('d16b56'), rgb('8a3a22'), rgb('5a3827')
SOOT_BRICK, SOOT_HI, MOSS = rgb('594b45'), rgb('6d574e'), rgb('506b6b')


def yard_tex(x, y):
    """Worn brick laid lengthwise north-south (4 x 8, columns staggered), the top of each brick lit."""
    col = x // 4
    v = y + (col % 2) * 4
    if x % 4 == 3 or v % 8 == 7:
        return MOSS if h3(x, y, 9) < 16 else YARD_JOINT           # moss in the joints
    if h3(col * 7 + 3, (v // 8) * 5 + col * 3, 12) < 7:
        return SOOT_HI if v % 8 == 0 else SOOT_BRICK              # a brick blackened by soot
    c = YARD[(col * 3 + (v // 8) * 5) % 4]
    if v % 8 == 0:
        return YARD_HI if c != YARD_LO else YARD[0]
    return c


def yard_kerb(m, along):
    return _stone_kerb(m, along, (YARD_JOINT, YARD_LO))


PLANK = (rgb('b08a68'), rgb('a57f5f'), rgb('ba9572'), rgb('ad8766'))
BOARD = (rgb('b07c63'), rgb('aa775f'), rgb('bb8971'), rgb('b07c63'))
BOARD_HI, BOARD_LO, BOARD_GAP, BOARD_BUTT = rgb('c18e75'), rgb('85553e'), rgb('5a3827'), rgb('68422d')
BOARD_GRAIN, NAIL = rgb('86624f'), rgb('2a2636')


def board_tex(x, y):
    """Planks 8 wide running north-south, butt joints staggered by column, nailed at each end."""
    col = x // 8
    v = y + col * 13
    if x % 8 == 7:
        return BOARD_GAP
    if v % 32 == 31:
        return BOARD_BUTT
    if v % 32 in (2, 28) and x % 8 in (1, 5):
        return NAIL                                               # nail heads
    if x % 8 == 0 or v % 32 == 0:
        return BOARD_HI
    if x % 8 == 6:
        return BOARD_LO
    if h3(x, y // 3, 21) < 20:
        return BOARD_GRAIN                                        # the grain
    return BOARD[(col * 3 + v // 32) % 4]


def board_kerb(m, along):
    """The edge beam: a lit top, a face bolted every 8, one dithered row of its shadow."""
    if m == 1 and along % 8 == 4:
        return NAIL
    if m == 2:
        return BOARD_GAP if along % 2 else BOARD_BUTT
    return (BOARD[2], BOARD_LO)[m]


SLAB = (rgb('e6d6cd'), rgb('d2bab0'))
SLAB_HI, SLAB_LO, SLAB_JOINT = rgb('fafcfd'), rgb('c2ac9e'), rgb('ac9f96')
BAND = (rgb('c69f96'), rgb('bb8971'))
BAND_JOINT = rgb('a68777')


def plaza_tex(x, y):
    """The station plaza: big pale stone slabs (14 x 14, two tones) set in a grid of terracotta
    brick bands (a band down the west and along the north of every cell)."""
    x, y = x % 32, y % 32
    bx, by = x < 4, y < 4
    if bx or by:
        if bx and by:
            return BAND_JOINT if (x in (0, 3) or y in (0, 3)) else BAND[1]
        along, across = (y, x) if bx else (x, y)
        if across in (0, 3):
            return SLAB_JOINT
        if along % 8 == 7:
            return BAND_JOINT
        return BAND[0] if across == 1 else BAND[1]
    sx, sy = (x - 4) % 14, (y - 4) % 14
    if sx == 13 or sy == 13:
        return SLAB_JOINT
    if sx == 12 or sy == 12:
        return SLAB_LO
    if sx == 0 or sy == 0:
        return SLAB_HI
    k = h3(x, y, 23)
    return SLAB_LO if k < 8 else (SLAB_HI if k > 244 else SLAB[((x - 4) // 14 + (y - 4) // 14) % 2])


def plaza_kerb(m, along):
    if m == 2:
        return GRANITE_JOINT if along % 2 else SLAB_JOINT
    if m == 0:
        return GRANITE_HI
    return GRANITE_LO if along % 16 == 15 else GRANITE


TILE = (rgb('e4cecc'), rgb('e6d6cd'))
TILE_HI, TILE_JOINT = rgb('fafcfd'), rgb('d7b6ab')
RUSSET_HI, RUSSET, RUSSET_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')


def arcade_tex(x, y):
    """The arcade's floor: polished cream tiles (8 x 8) with a russet diamond at every second
    crossing and a long reflection of the roof's light."""
    tx, ty = x % 8, y % 8
    dx, dy = min(x % 16, 16 - x % 16), min(y % 16, 16 - y % 16)
    if dx + dy <= 2:
        if dx + dy < 2:
            return RUSSET
        return RUSSET_HI if (x + 8) % 16 + (y + 8) % 16 <= 16 else RUSSET_LO
    if tx == 0 or ty == 0:
        return TILE_JOINT
    if tx == 1 or ty == 1:
        return TILE_HI
    if (x % 32) in (12, 13) and ty not in (2, 7):
        return TILE_HI                                            # the skylight, mirrored in the polish
    return TILE[(x // 8 + y // 8) % 2]


def arcade_kerb(m, along):
    if m == 2:
        return RUSSET_LO if along % 2 else TILE_JOINT
    if along % 8 == 7:
        return RUSSET_LO
    return (RUSSET_HI, RUSSET)[m]


def ground(fam):
    tex, kerb, kw = {'sendai-jozenji-autotile': (jozenji_tex, jozenji_kerb, 4),
                     'sendai-samurai-lane-autotile': (lane_tex, lane_kerb, 3),
                     'sendai-brick-yard-autotile': (yard_tex, yard_kerb, 4),
                     'sendai-boardwalk-autotile': (board_tex, board_kerb, 3),
                     'sendai-plaza-autotile': (plaza_tex, plaza_kerb, 3),
                     'sendai-arcade-floor-autotile': (arcade_tex, arcade_kerb, 3)}[fam]
    return lambda role: family(role, tex, kerb, kw)


# ==============================================================================
def rows(w, r0, r1):
    return [[c, r] for r in range(r0, r1 + 1) for c in range(w)]


FENCE = 'sendai-board-fence'
DECK = 'sendai-deck'
ST, DT, SQ, NK, MB = 'Station front', 'Downtown / Jozenji-dori', 'Samurai quarter', 'Distillery yard', 'Matsushima bay'
AR = 'Downtown (the arcade)'
PINK_HEX, BLUE_HEX, LEAF_HEX, GILT_HEX, COOL_HEX = '#ff8fc0', '#8fc4ff', '#9fe6a0', '#f0d98c', '#bfd4ff'

# key, builder, size in cells, district, what the map needs to know, description
#   door: the cell(s) an interior can open ([col,row] from the top-left cell)
#   solid: the cells it stands on; walk: cells you walk THROUGH or UNDER (gates, the deck)
#   lit: its lit parts, [col, row, colour(, radius in cells(, strength))] from the
#        top-left (fractions allowed): the glow spots src/utils/Glows.js would draw at night
#   layer: 'standing' = Y-sorted art on a Collidables-type layer, 'ground' = a floor
#          tile, 'flat' = lies on the ground and is walked ON (Non-Collidables +
#          a negative depthBias, as matsushima-pier is)
PIECES = [
    ('sendai-station-front_0_0', station_front, (9, 5), ST, dict(
        door=[[3, 4], [4, 4], [5, 4]], solid=rows(9, 2, 4),
        lit=[[0.7, 4.2, WARM_HEX, 0.8], [1.65, 4.2, WARM_HEX, 0.8], [2.6, 4.2, WARM_HEX, 0.8], [6.5, 4.2, WARM_HEX, 0.8],
             [7.45, 4.2, WARM_HEX, 0.8], [8.4, 4.2, WARM_HEX, 0.8], [4.5, 3.7, '#f9c22e', 1.3, 0.6],
             [4.5, 2.15, '#fff0c0', 2.0, 0.9], [3.6, 2.2, '#7fa6ff', 1.0, 0.5], [5.4, 2.2, '#ffb040', 1.0, 0.5]]),
     "Sendai Station's long front: pale tile under flat slate roofs seen from above (steel copings, roof "
     'plant), tall arched windows of dark glass down both wings, a raised centre with SENDAI on a navy board, '
     'and under it the stained-glass window (the meeting spot): a sun in its ring over a sky, hills and a '
     'river, in a few big fields of dark glass leaded in ink; its glow spot makes it the brightest thing on '
     "the building at night. The pedestrian deck meets it at first-floor height (the deck pieces' own glass "
     'rail and slab right across), with shops behind dark glass and three pairs of glass doors between the '
     'deck columns below. Doors are the three middle cells.'),
    (f'{DECK}-span_0_0', deck_span, (3, 3), ST, dict(
        solid=[[1, 2]], walk=[[0, 2], [2, 2]], lit=[[0.45, 1.6, WARM_HEX, 0.7], [2.55, 1.6, WARM_HEX, 0.7]]),
     'A length of the elevated pedestrian deck, running east-west: the far rail, paving with a tactile '
     'strip seen from above, the near glass rail and the slab edge - drawn at the height of the station '
     "front's own rail and slab, so a run stood on the station's base row joins the building - and under "
     'it the dark: a soffit with lamps, a pier of two concrete columns in the middle cell, the deck\'s '
     'shadow on the ground. Tiles left-right; you walk UNDER it in the two outer cells of its bottom row '
     '(the middle one is the pier). The deck itself is scenery: nothing in the game climbs it.'),
    (f'{DECK}-span-v_0_0', deck_span_v, (1, 3), ST, dict(walk=[[0, 2]]),
     'The deck running north-south (a spur from the east-west run, or a footbridge over the road): paving '
     'between its two rails seen from above, the slab edge and shadow under its south end. Stack it down '
     'the map from the row below an east-west span; each piece covers the end of the one north of it. No '
     'columns: you (and the traffic) pass under it. Finish the run with sendai-deck-end-s.'),
    (f'{DECK}-end-e_0_0', lambda: deck_end(True), (1, 3), ST, dict(solid=[[0, 2]]),
     'The east end of an east-west deck run: the rail returns across the end over a last pier.'),
    (f'{DECK}-end-w_0_0', lambda: deck_end(False), (1, 3), ST, dict(solid=[[0, 2]]),
     'The west end of an east-west deck run.'),
    (f'{DECK}-end-s_0_0', deck_end_s, (1, 3), ST, dict(solid=[[0, 2]]),
     'The south end of a north-south deck run: the rail across it, a pier under it.'),
    (f'{DECK}-stair-e_0_0', lambda: deck_stair(True), (3, 3), ST, dict(solid=rows(3, 2, 2)),
     'The stair from the deck down to the street, seen from its side and falling away EAST: a landing '
     'level with the deck over a pier (west cell, joins a span to its west), thirteen treads with gold-ended '
     'nosings between two glass balustrades on sloping stringers, a prop under the flight, newel posts '
     'and a tactile mat at the foot. Stands on the same base row as the spans. Scenery: solid, not climbed.'),
    (f'{DECK}-stair-w_0_0', lambda: deck_stair(False), (3, 3), ST, dict(solid=rows(3, 2, 2)),
     'The same stair falling away WEST (its landing is the east cell, joining a span to its east).'),
    ('sendai-tanabata-a_0_0', lambda: tanabata('a'), (1, 3), 'any (Station front, the arcade)', dict(
        solid=[[0, 2]], lit=[[0.56, 0.5, PINK_HEX, 0.7, 0.4]]),
     "The city's signature street prop: a bamboo pole bent over by one great tanabata kusudama (a pink paper "
     'flower ball, in the pack\'s pinks) and its long fall of pink, gold, pale and red paper streamers. The festival is in '
     'August: in late October keep these to the station and the arcade, where they hang all year.'),
    ('sendai-tanabata-b_0_0', lambda: tanabata('b'), (3, 3), 'any (Station front, the arcade)', dict(
        solid=[[1, 2]], lit=[[0.69, 0.62, BLUE_HEX, 0.7, 0.4], [2.31, 0.66, LEAF_HEX, 0.7, 0.4]]),
     'A pair of kusudama (blue and moss green, in the pack\'s colours) on a bamboo cross pole, paper wish strips tied to it. Three cells '
     'wide; the pole stands in the middle one and the streamers hang over the cells either side.'),
    ('sendai-zelkova-a_0_0', lambda: zelkova('a'), (3, 4), DT, dict(
        solid=[[1, 3]]),
     "Jozenji-dori's keyaki (zelkova) in autumn gold: a smooth grey trunk forking low into a vase of rising "
     'limbs, a broad dome of gold and russet, fallen leaves in its shadow. The avenue tree: plant in rows '
     'on the median walk.'),
    ('sendai-zelkova-b_0_0', lambda: zelkova('b'), (3, 4), DT, dict(
        solid=[[1, 3]]),
     'A narrower keyaki turned russet, to alternate with -a. Also three cells wide, the trunk in the middle one.'),
    ('sendai-jozenji-statue_0_0', jozenji_statue, (2, 3), DT, dict(
        solid=rows(2, 2, 2)),
     "A bronze for the avenue's median (the street is lined with them): a dancer in dark bronze on a granite "
     'block, striding, the left arm flung up and a bird on the outstretched right hand. Invented, not a '
     'copy of a real work.'),
    ('sendai-gyutan_0_0', gyutan, (4, 4), DT, dict(
        door=[[2, 3]], solid=rows(4, 2, 3),
        lit=[[1.1, 3.45, COAL_HEX, 1.0, 0.6], [2.45, 3.3, WARM_HEX, 0.7], [3.2, 2.95, RED_HEX, 0.6, 0.6],
             [1.6, 1.45, GILT_HEX, 1.0, 0.3]]),
     'A gyutan (charcoal-grilled beef tongue) restaurant: charred-cedar boards, a black board lettered in '
     'gold with the character for beef and "tan" in kana, a vermilion tab, a black-tiled pent roof with '
     'gilt eave tiles, a steel flue with smoke; below, the grill window (a cook in whites, slices on the '
     'mesh, glowing charcoal), lamplit lattice doors under a dark red noren, a red lantern, the menu.'),
    ('sendai-zunda_0_0', zunda, (3, 3), DT, dict(
        door=[[2, 2]], solid=rows(3, 1, 2), lit=[[1.0, 2.1, WARM_HEX, 1.0]]),
     'A zunda (sweet edamame paste) shop in soft sage green: a ZUNDA board with pods, a green and white '
     'scalloped awning, a lit window with a clerk, zunda shakes and plates of zunda mochi, a glass door '
     'under a short green noren.'),
    ('sendai-izakaya_0_0', izakaya, (3, 4), DT, dict(
        door=[[1, 3]], solid=rows(3, 2, 3),
        lit=[[0.8, 1.35, WARM_HEX, 0.9], [2.1, 1.35, WARM_HEX, 0.9], [1.5, 2.6, '#ffd9a0', 1.5, 0.45],
             [0.7, 3.2, WARM_HEX, 0.8], [2.2, 3.05, RED_HEX, 0.6, 0.6]]),
     'An alley izakaya: grey weathered boards and two lit paper windows upstairs behind a rail, an upright '
     'board reading sa-ke in kana, a tiled pent, a row of white paper lanterns with red and indigo marks, '
     'a counter window with bottles and a cook, lamplit lattice doors under a long indigo noren with a '
     'white wave (middle cell), a red lantern and yellow beer crates.'),
    ('sendai-midrise_0_0', midrise, (4, 6), DT, dict(
        door=[[1, 5], [2, 5]], solid=rows(4, 4, 5),
        lit=[[2.0, 0.3, '#ffd24a', 1.4, 0.5], [0.6, 5.4, WARM_HEX, 0.9], [3.4, 5.4, WARM_HEX, 0.9],
             [2.0, 5.0, '#f9c22e', 1.2, 0.5], [3.25, 2.5, '#ff6a5a', 1.0, 0.3]]),
     "Sendai's mid-rise, to stand where the shared high-rises do: a six-storey store in pale tile, five "
     'floors of green-glass ribbon window (some lit, some with blinds), a green rooftop board lettered '
     'AOBA in gold (the ward\'s name, not a brand), a red upright AOBA banner with a keyaki-leaf roundel '
     'down the east pier, a deep green canopy, lit show windows with dressed figures, autumn banners and '
     'two pairs of glass doors (the two middle cells).'),
    ('sendai-arcade-gate_0_0', arcade_gate, (4, 5), AR, dict(
        solid=[[0, 4], [3, 4]], walk=[[1, 4], [2, 4]],
        lit=[[2.0, 1.85, '#ffd24a', 1.6, 0.7], [2.0, 2.75, PINK_HEX, 0.7, 0.4], [2.0, 0.8, COOL_HEX, 1.4, 0.35]]),
     "The mouth of the covered shopping street: a tall RECTANGULAR portal - two clad pylons with gold "
     'bands and poster cases carrying the gable end of a pitched roof of dark glass - with an indigo board '
     "lettered クリスロード in gold (Clis Road, the real tanabata arcade by the station, #529) right across, autumn banners and one kusudama in the head "
     "of the opening. Not Sapporo's arch. Walk through the two middle cells."),
    ('sendai-arcade-roof_0_0', arcade_roof, (4, 4), AR, dict(
        solid=[[0, 3], [3, 3]], walk=[[1, 3], [2, 3]],
        lit=[[1.0, 2.5, WARM_HEX, 1.0, 0.35], [3.0, 2.5, WARM_HEX, 1.0, 0.35]]),
     "A length of the arcade's pitched glass roof on a short steel post each side: the two falls seen "
     'from above (the west one lit), a ridge and rafters in pale steel, a slanted glare on the glass, lamps under it. The panes are '
     'nearly CLEAR (alpha 70 west, 95 east), so the floor and the player show under them. It is drawn two '
     "cells above the ground (the deck's height; lower than the gate, whose portal you see it through) "
     'and roofs its own row and the row south of it: stand one on the row behind the gate and then on '
     'every second row north, and they make one continuous roof up the map.'),
    ('sendai-kokeshi-shop_0_0', kokeshi_shop, (3, 3), AR, dict(
        door=[[2, 2]], solid=rows(3, 1, 2), lit=[[0.8, 2.0, WARM_HEX, 1.0], [1.5, 0.75, '#ff8a6a', 1.2, 0.3]]),
     'A kokeshi doll shop for the arcade under a tiled roof seen from above: pale plaster and dark timber, a '
     'vermilion board lettered KOKESHI, a dark-glass window with two shelves of dolls, a doll as tall as the '
     'door standing out front on its stand, and glass doors under a vermilion noren with a white ring.'),
    ('sendai-sasakama-shop_0_0', sasakama_shop, (3, 3), AR, dict(
        door=[[2, 2]], solid=rows(3, 1, 2), lit=[[1.0, 2.4, COAL_HEX, 0.9, 0.55], [2.35, 2.3, WARM_HEX, 0.7]]),
     'A sasa-kamaboko (bamboo-leaf fish cake) shop for the arcade: indigo-stained boards, a cream board '
     'reading sa-sa-ka-ma in kana, a tiled roof seen from above and a tiled pent, a dark grill window where '
     'a cook toasts the leaf-shaped cakes on skewers over charcoal, a bamboo-leaf frieze, paper lattice doors '
     'under an indigo noren with a leaf.'),
    ('sendai-samurai-gate_0_0', samurai_gate, (4, 3), SQ, dict(
        solid=[[0, 2], [3, 2]], walk=[[1, 2], [2, 2]]),
     "A samurai residence's gate in the Date colours: a verdigris copper hip roof seen from above with gilt ridge ends, a "
     'black-lacquer lintel with gilt nail covers, gilt-banded lacquer posts, studded leaves folded back, '
     'short boarded wing walls on cut stone. On the lintel the quarter\'s INVENTED mon: a crescent in a '
     'gold ring (not a real crest). Walk through the two middle cells; the board fence joins either end.'),
    (f'{FENCE}_0_0', lambda: fence('h'), (1, 2), SQ, dict(solid=[[0, 1]]),
     "The quarter's fence, east-west: black shitami-ita (lapped boards under thin battens, gilt nails), a "
     'board cap with a copper ridge, on two courses of cut grey stone. Tiles left-right. To replace '
     'sendai-earthen-wall in the samurai quarter.'),
    (f'{FENCE}-corner-e_0_0', lambda: fence('corner-e'), (1, 3), SQ, dict(solid=[[0, 2]]),
     'The east end of an east-west run where the fence turns north (1x3): the face stops at a gilt-banded '
     f'corner post and the copper cap turns up the map over a mitre. {FENCE}-v goes in the cells above it.'),
    (f'{FENCE}-corner-w_0_0', lambda: fence('corner-w'), (1, 3), SQ, dict(solid=[[0, 2]]),
     'The west end where the fence turns north (1x3).'),
    (f'{FENCE}-v_0_0', lambda: fence('v'), (1, 3), SQ, dict(solid=[[0, 2]]),
     'The fence running north-south, seen end-on (1x3): all that shows is its cap from above - a narrow '
     'copper strip between two board edges with a seam every 8px - a cell and a half up the map from the '
     'cell it stands on, because the fence is as tall as the east-west run. Its bottom cell is the solid '
     'one. Stack down the map; finish with -end.'),
    (f'{FENCE}-end_0_0', lambda: fence('end'), (1, 3), SQ, dict(solid=[[0, 2]]),
     'The south end of a north-south run (1x3): the cap strip, then the fence end-on at the east-west '
     "run's own heights - copper cap, board cap, a gilt-banded lacquer post, the cut-stone footing."),
    (f'{FENCE}-wicket_0_0', lambda: fence('wicket'), (1, 2), SQ, dict(walk=[[0, 1]]),
     'A side gate in the fence: lacquer posts, a little copper roof, the mon on its lintel, the leaf '
     'folded back. One cell, walked through.'),
    ('sendai-samurai-house-a_0_0', lambda: samurai_house('a'), (5, 4), SQ, dict(
        door=[[2, 3]], solid=rows(5, 2, 3), lit=[[0.6, 2.9, WARM_HEX, 0.9], [2.25, 2.75, WARM_HEX, 0.5]]),
     'A samurai house under a great thatched hip roof (bark ridge, straddling poles, a thick trimmed '
     'eave): an engawa with paper screens, one slid back on an alcove with a scroll; the way '
     'in under the mon - one lattice leaf slid back on the dark entry, a dim gold lamp inside, a pale shoe stone '
     'before it; a black-boarded bay with a gilt-framed barred window and a rain tub. Door is the middle cell.'),
    ('sendai-samurai-house-b_0_0', lambda: samurai_house('b'), (4, 4), SQ, dict(
        door=[[1, 3]], solid=rows(4, 2, 3), lit=[[1.35, 2.85, WARM_HEX, 0.5], [2.75, 3.0, WARM_HEX, 0.9]]),
     'A smaller thatched house with a weathered shingle pent roof over its front: a black-boarded bay '
     'with a round paper window in a gilt rim, the dark half-open door on its shoe stone (second cell), '
     'an engawa of paper screens.'),
    ('sendai-samurai-store_0_0', samurai_store, (3, 3), SQ, dict(
        door=[[1, 2]], solid=rows(3, 1, 2)),
     "A thatched outbuilding for a house court (the quarter's third building): black boards on cut stone, "
     'wide plank doors with iron straps and a gilt lock (middle cell), firewood stacked end-on under the '
     'eave, a straw raincoat and hat on a peg.'),
    ('sendai-well_0_0', well, (1, 2), SQ, dict(solid=[[0, 1]]),
     'A well for a house court: a square curb of cut stone, lacquer posts, a little copper roof, a pulley, '
     'rope and bucket.'),
    ('sendai-propped-pine_0_0', propped_pine, (3, 3), SQ, dict(solid=[[0, 2], [2, 2]], walk=[[1, 2]]),
     'An old garden pine leaning east, one long limb run out level and carried on two timber props with '
     'straw padding (not yukitsuri ropes: that is Kanazawa). The trunk stands in the west cell and both '
     'props in the east one; you walk under the limb in the middle.'),
    ('sendai-kabuto-stand_0_0', kabuto_stand, (2, 3), SQ, dict(
        solid=rows(2, 2, 2), lit=[[1.0, 1.6, GILT_HEX, 1.1, 0.4]]),
     "The quarter's hero prop: a suit of black armour laced in gold on its chest, on a lacquer dais before "
     'a gold-leaf folding screen - a dark iron half-mask under the helmet and over it the great thin gold '
     'crescent moon. An invented display; the crescent is the silhouette, no crest is copied.'),
    ('sendai-andon-lamp-post_0_0', andon_lamp, (1, 2), SQ, dict(solid=[[0, 1]]),
     "The samurai quarter's street lamp: a slim black-lacquer post with gilt bands carrying a square "
     'paper lantern in dim gold under a little copper cap. Its key holds `lamp-post`, so DayNight gives it the lamp halo.'),
    ('sendai-stepping-stone-a_0_0', lambda: stepping_stone('a'), (1, 1), SQ, dict(layer='flat', walk=[[0, 0]]),
     'A stepping stone to lay ON the raked gravel of the lane or a court (flat, see-through round it): one '
     'broad irregular stone. Lay a few along a path; leave most of the gravel bare.'),
    ('sendai-stepping-stone-b_0_0', lambda: stepping_stone('b'), (1, 1), SQ, dict(layer='flat', walk=[[0, 0]]),
     'Two smaller stepping stones, set askew.'),
    ('sendai-stepping-stone-c_0_0', lambda: stepping_stone('c'), (1, 1), SQ, dict(layer='flat', walk=[[0, 0]]),
     'A long cut slab, for a threshold or a gate.'),
    ('sendai-distillery-warehouse_0_0', distillery_warehouse, (6, 4), NK, dict(
        door=[[4, 3]], solid=rows(6, 2, 3),
        lit=[[3.0, 2.9, CU_HEX, 1.1, 0.55], [1.5, 2.45, WARM_HEX, 0.7], [4.5, 2.3, WARM_HEX, 0.6, 0.6]]),
     'The distillery\'s still house: red brick under a tile roof seen from above (a cross roof over the '
     'still room, two brick stacks), arched windows of dark glass with green iron shutters (a blind drawn '
     'in the second), a NIKKA board over a great stone-arched WINDOW (an iron rail and a stone sill '
     'across it) through which the copper pot still shows - pot, neck, lyne arm, an ember under it. The '
     'DOOR is its own: green panelled double doors under a dark fanlight and a dim lamp, on a pale step, in '
     'the fifth cell. Two casks by the west window. The board reads NIKKA, the distillery\'s real name '
     '(#529); the key keeps its plain word.'),
    ('sendai-cask-rack_0_0', cask_rack, (3, 2), NK, dict(solid=rows(3, 1, 1)),
     'Five whisky casks stacked end-on (three and two) on a timber rail with chocks, stencilled heads. '
     'Bigger than sendai-barrels; for the yard.'),
    ('sendai-red-maple_0_0', red_maple, (3, 4), NK, dict(solid=[[1, 3]]),
     'A big spreading maple in deep red with orange lights. (sendai-maple is the small 2x3 orange one.)'),
    ('sendai-yamadera_0_0', yamadera, (6, 6), NK + ' (the hill behind: a backdrop for the north edge)', dict(
        solid=rows(6, 1, 5)),
     'Yamadera as a sealed landmark and BACKDROP: a wooded mountain in autumn colour (a canopy of small '
     'ragged clumps in maple red, ochre and fir green with cedars standing through it), two pale crags '
     'above the trees, the red hall on the higher one and the timber lookout stage on stilts on the other, the stone stair '
     'zig-zagging up through the wood from a red gate at the foot. Its foot is bushes and boulders, not a '
     'straight edge. Stand it on the north edge of the room: every row but the top is solid.'),
    ('sendai-godaido_0_0', godaido, (4, 4), MB, dict(solid=rows(4, 2, 3)),
     "Godaido hall on its islet: the bay's grey-white rock in upright facets, scrub, pines and a sea cave; a "
     'weathered timber hall with a railed veranda under a pyramid roof of dark tile seen from above and a gilt '
     'jewel, on a low cut-stone terrace. Stands in the WATER. At the west edge of its bottom row a cut-stone quay '
     'level with the bridge deck, two tall vermilion newel posts with black caps, and stone steps up the '
     'rock to the terrace: sendai-red-bridge arrives there. Scenery: the islet is solid.'),
    ('sendai-red-bridge_0_0', red_bridge, (2, 1), MB, dict(layer='flat', walk=[[0, 0], [1, 0]]),
     "Godaido's vermilion bridge, flat and walked on, tiling east-west over water: boards laid across in the "
     "boardwalk's timber between two vermilion rails with black-capped posts."),
    ('sendai-red-bridge-head_0_0', red_bridge_head, (1, 1), MB, dict(layer='flat', walk=[[0, 0]]),
     "The bridge's first cell, at the boardwalk (its west end): the same boards and rails between two "
     'stout newel posts with black caps and gilt jewels, on a stone sill.'),
    ('sendai-cruise-booth_0_0', cruise_booth, (3, 3), MB, dict(
        solid=rows(3, 1, 2), lit=[[1.0, 1.8, WARM_HEX, 1.0], [1.5, 0.3, COOL_HEX, 1.2, 0.3]]),
     'The bay cruise ticket booth: white boards with a blue wave band, a blue ribbed hipped roof seen from '
     'above and a CRUISE board, a hatch of dark glass with a clerk in a cap under a dim lamp, a timetable '
     'with a boat on it, a life ring. A booth: talk at the window from the south, no door.'),
    ('sendai-oyster-shack_0_0', oyster_shack, (4, 3), MB, dict(
        door=[[3, 2]], solid=rows(4, 1, 2),
        lit=[[1.5, 1.9, WARM_HEX, 1.2], [0.9, 2.25, COAL_HEX, 0.8, 0.6], [3.3, 2.0, WARM_HEX, 0.5]]),
     'A grilled-oyster shack: grey weathered boards under a patched tin roof seen from above, a board reading '
     'kaki (oyster) in kana and a tab reading yaki (grilled), glass floats; an open counter in the dark under '
     'three dim lamps, a cook, oysters steaming over charcoal and plates of opened ones; crates of shells; a '
     'door of dark glass under a blue noren (east cell).'),
    ('sendai-bay-lamp-post_0_0', bay_lamp, (1, 2), MB, dict(solid=[[0, 1]]),
     "The bay front's lamp: a tarred timber pile with a rope whipping, a ship's lantern in dim gold hung from "
     'an iron bracket, a glass float at its foot. Its key holds `lamp-post`, so DayNight gives it the lamp halo.'),
]
FAMILIES = [
    ('sendai-plaza-autotile', ST,
     "The station plaza's paving, so the station front is not the downtown's grey pavement: big pale "
     'stone slabs set in a grid of terracotta brick bands, a pale granite kerb.'),
    ('sendai-jozenji-autotile', DT,
     "Jozenji-dori's median walk: warm stone pavers in running bond scattered with fallen keyaki leaves, "
     'a pale granite kerb. Lay it two or three cells wide down the middle of the avenue.'),
    ('sendai-arcade-floor-autotile', AR,
     "The covered street's floor: polished cream tiles with a russet diamond at every second crossing and "
     'the skylight mirrored down the middle of each cell, a russet border. Lay it under the arcade roof.'),
    ('sendai-samurai-lane-autotile', SQ,
     'The samurai quarter\'s lane: plain cool blue-grey gravel, raked in slow waves, with dark kerb stones '
     'along the edges; no stones in it (lay sendai-stepping-stone-a/-b/-c on it where a path wants them). '
     'In place of dirt-outside-autotile there.'),
    ('sendai-brick-yard-autotile', NK,
     "The distillery yard: worn dark-red brick laid lengthwise north-south (not Sapporo's basket weave), "
     'a few sooty bricks, moss in the joints, a solid kerb of grey stone.'),
    ('sendai-boardwalk-autotile', MB,
     "The bay front's timber boardwalk: long planks running north-south with staggered butt joints and "
     'nail heads, a bolted edge beam. In place of the concrete promenade.'),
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


def glow_spots(m):
    """A piece's lit parts as the spots src/utils/Glows.js reads; `color` is a
    number, as it is in config.json (0xRRGGBB written in decimal)."""
    out = []
    for x, y, c, *rest in m.get('lit', []):
        out.append({'x': x, 'y': y, 'r': rest[0] if rest else 0.9, 'color': int(c[1:], 16),
                    'a': rest[1] if len(rest) > 1 else 0.5})
    return out


def manifest(built, out):
    """What the rebuild needs to place these, as JSON (nothing here is registered
    in config.json)."""
    sprites = []
    for key, _fn, (w, h), district, m, desc in PIECES:
        im = built[key]
        assert im.size == (w * 64, h * 64), key
        doors = m.get('door') or []
        solid = m.get('solid', [])
        assert all(dc in solid for dc in doors), key
        assert all(0 <= c < w and 0 <= r < h for c, r in solid + m.get('walk', [])), key
        sprites.append({
            'key': key, 'file': f'gamev2/{SPR}/{key}.png', 'size': [w, h], 'px': list(im.size),
            'anchor': [round(32 / im.width, 6), round(32 / im.height, 6)],
            'door': doors[0] if doors else None, 'doors': doors,
            'solid': solid, 'walk_through': m.get('walk', []),
            'night_halo': halo(key),
            'glow': glow_spots(m),
            'layer': m.get('layer', 'standing'),
            'district': district, 'description': desc,
        })
    doc = {
        'tool': 'gamev2/tools/generate_sendai_town_art.py',
        'run': 'cd gamev2 && python3 tools/generate_sendai_town_art.py [--sheet out.png] [--scenes dir] [--manifest out.json]'
               '   (a python3 with Pillow; imports generate_hokkaido, generate_sendai_art, generate_sapporo_art, '
               'generate_kanazawa_art from tools/)',
        'notes': [
            "Files are in gamev2/assets/sprites/<key>.png. A cell is 64x64px in the file (art is drawn at 32px per "
            "cell and pixel-doubled, as generate_sapporo_art.py does); 'size' is in cells.",
            'Nothing is registered: config.json, tilePalette, spriteMetadata, tileNames, prefabs, generators, '
            'check_generators.py and docs are untouched, and the tool does not write config.json. To register a '
            'multi-cell sprite follow generate_sapporo_art.register: spriteMetadata {frameCount:1, anchorX: '
            "32/widthPx, anchorY: 32/heightPx} (centre of the top-left cell; that is 'anchor'); 1x1 tiles use "
            '0.5/0.5. The map change should also add the tool to check_generators.py.',
            "'doors' (every door cell; 'door' is the first), 'solid' and 'walk_through' are [col,row] from the "
            "sprite's top-left cell. 'solid' is the suggested footprint (rows above it are roof or sky the player "
            "walks behind). 'walk_through' lists cells of the sprite's own rows that stay walkable: the cells you "
            'walk through under a gate, UNDER the deck (beside its pier) or under the propped pine\'s limb, and '
            "the cells of a 'flat' piece. layer 'flat' (the bridge pieces, the stepping stones) lies on the ground "
            'and is walked ON, as matsushima-pier_0_0 is (Non-Collidables with a negative depthBias).',
            "Night: 'night_halo' is true for the two keys that match DayNight's /lamp-post|-lanterns/ rule "
            '(sendai-andon-lamp-post for the samurai quarter, sendai-bay-lamp-post for the bay front): they get '
            "the lamp halo with no further data. 'glow' is each other sprite's lit parts as glow spots in the "
            "shape src/utils/Glows.js reads ({x, y, r, color, a}: centre in cells from the sprite's top-left, "
            "radius in cells; 'color' is a NUMBER, 0xRRGGBB in decimal): copy the list into the sprite's "
            'spriteMetadata `glow` when it is registered. Radii and strengths differ by what is lit: the station\'s '
            'stained glass is the strongest (r 2.0, a 0.9), then the arcade board, shop windows, coals, lanterns, '
            'and faint colour on the kusudama and the gold screen. All of it was checked only in the Pillow night '
            'previews (previews.night), NOT in the running game.',
            'Season: late October (the posts are 27-30 Oct 2025): keyaki in gold, maples in red, no snow anywhere. '
            'Tanabata is an August festival: the kusudama are for the station and the arcade, where decorations '
            'hang all year, not for the avenue.',
            "Sendai's look is the Date clan's black lacquer and gold: black boards, gilt fittings, verdigris "
            "copper roofs, thatch, cut grey stone. Kept clear of Kanazawa's kit (white plaster and lead tiles, "
            'ochre earthen walls with straw mats, dark-red lattice fronts, black glazed tiles on houses).',
            'Names on signs (docs/generators-and-checks.md, #529): a sign that copies a real place reads its '
            'real name: クリスロード on the arcade gate (Clis Road) and NIKKA on the still house (Miyagikyo). The '
            "rest are generic words: SENDAI (the station), AOBA (the ward's name, on the mid-rise), ZUNDA, "
            'KOKESHI, CRUISE, the character for beef + "tan" in kana, sa-sa-ka-ma, sa-ke, ka-ki and ya-ki in '
            'kana. Keys keep plain words (the still house is sendai-distillery-warehouse). The mon (a crescent '
            'in a gold ring) is invented and is not the Date crest; the bronze is not a copy of a real statue: '
            'neither is a name.',
            'New keys only, all prefixed sendai-; generate_sendai_art.py and its sprites are untouched. NOT '
            'redrawn: the pub (sendai-pub_0_0 is already its own red-fascia pub front), the pine islets, ferry '
            'and pier. Superseded for the samurai quarter: sendai-gate (use sendai-samurai-gate), '
            'sendai-earthen-wall (use the sendai-board-fence family); sendai-maple stays as the small maple; '
            'sendai-stone-lantern stays (the new lamp posts are the ones that light a street).',
            'Fence: an east-west run is sendai-board-fence tiles (1x2, foot cell solid; -wicket is walked '
            'through). The pieces of a north-south run are 1x3 with the BOTTOM cell solid, because a fence seen '
            'end-on shows only its cap, drawn a cell and a half up the map from where it stands: where an '
            'east-west run turns north use -corner-e / -corner-w on the run\'s own row and stack -v in the rows '
            'above; a run going south from an east-west fence is -v from the next row down, ended with -end.',
            'Pedestrian deck: every deck piece is 3 cells tall and stands on ONE base row; the deck surface is '
            "drawn in its top two rows, at the height of the station front's own rail and slab. Put "
            "sendai-deck-span on the station's base row beside the station and the rails line up. A run is "
            'spans, ended by -end-e / -end-w or by -stair-e / -stair-w (the stair\'s landing cell joins the '
            'span). A north-south spur is -span-v stacked from the row BELOW a span, ended by -end-s. You walk '
            'under a span beside its pier and under -span-v; nothing climbs the deck (the game has one level).',
            'Arcade: sendai-arcade-gate at the mouth, sendai-arcade-roof on the row behind it and then every '
            'second row north (see its description), sendai-arcade-floor-autotile under them, and the kokeshi '
            'and sasakama shops (or any front) along it. Keep the floor under the whole roof: the glass is '
            'nearly clear, and it is the floor showing through that makes it read as a roof.',
            'Godaido: sendai-godaido stands in water; from the boardwalk run sendai-red-bridge-head, then '
            'sendai-red-bridge, east to the west edge of its BOTTOM row (the stone quay with two red newels).',
            'Yamadera is a side elevation by nature (a mountain): use it only as a backdrop on the north edge '
            'of the room, with nothing walkable north of its second row.',
        ],
        'sprites': sprites,
        'tile_families': [
            {'family': fam, 'roles': list(ROLES), 'files': f'gamev2/{SPR}/{fam}_<role>.png', 'size': [1, 1],
             'px': [64, 64], 'layer': 'ground', 'district': district, 'description': desc}
            for fam, district, desc in FAMILIES],
        'previews': {
            'sheet': '.agent-queue/shots/sendai_art_sheet.png',
            'scenes': [f'.agent-queue/shots/sendai_art_{n}.png' for n in SCENES],
            'night': [f'.agent-queue/shots/sendai_art_{n}_night.png' for n in SCENES],
        },
    }
    with open(out, 'w') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print('manifest ->', out, f'({len(sprites)} sprites, {len(FAMILIES)} families)')


# ---- previews (not part of the game) --------------------------------------------
SCENES = ('station', 'downtown', 'samurai', 'distillery', 'bay')
GRID = ('corner-nw', 'edge-n', 'corner-ne', 'edge-w', 'center', 'edge-e', 'corner-sw', 'edge-s', 'corner-se')


def spr(name):
    return Image.open(f'{SPR}/{name}.png').convert('RGBA')


class Scene:
    def __init__(self, built, w, h, ground_='grass-autotile_center'):
        self.b, self.w, self.h = built, w, h
        self.im = Image.new('RGBA', (w * 64, h * 64), CLEAR)
        if ground_:
            g = self.get(ground_)
            for y in range(h):
                for x in range(w):
                    self.im.alpha_composite(g, (x * 64, y * 64))
        self.things = []

    def get(self, name):
        return self.b[name] if name in self.b else spr(name)

    def floor(self, fam, *rects):
        """An autotile family over the union of (x0, y0, x1, y1) rectangles; a
        cell's role comes from which neighbours are missing."""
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
        """A flat piece with its top-left cell at (x, y), under everything standing."""
        self.im.alpha_composite(self.get(name), (x * 64, y * 64))

    def road(self, y, x0, x1):
        for x in range(x0, x1 + 1):
            self.flat('road-edge-top_0_0', x, y)
            self.flat('road-div-horizontal_0_0', x, y + 1)
            self.flat('road-edge-bottom_0_0', x, y + 2)

    def put(self, name, x, base):
        """Stand a sprite with its left edge on cell x and its feet on row `base`."""
        self.things.append((base, x, name))

    def render(self):
        halos = []
        for base, x, name in sorted(self.things):
            im = self.get(name)
            top = (base + 1) * 64 - im.height
            self.im.alpha_composite(im, (x * 64, top))
            for spot in glow_spots(META.get(name, {})):
                halos.append((x * 64 + spot['x'] * 64, top + spot['y'] * 64, spot['r'] * 64, spot['color'], spot['a']))
            if halo(name):                                        # DayNight's own lamp halo, on the top cell
                halos.append((x * 64 + 32, top + 32 - 64 * 0.15, 64 * 1.6, 0xffb366, 1.0))
        self.things = []
        return halos

    def save(self, out):
        halos = self.render()
        self.im.save(out)
        print('scene ->', out, self.im.size)
        night(self.im, halos).save(out[:-4] + '_night.png')


def sheet(built, out):
    """Everything on one sheet at the file's size, doubled: the single pieces
    in rows, then each ground family as a 3x3 patch, then the families that
    only make sense assembled - the fence, the deck, the bridge, the stones."""
    F, D = FENCE, DECK
    keys = [k for k, *_ in PIECES if F not in k and D not in k and 'bridge' not in k and 'stepping' not in k]
    lines, line, w = [], [], 0
    for k in keys:
        if w + built[k].width + 24 > 1720 and line:
            lines.append(line); line, w = [], 0
        line.append(k); w += built[k].width + 24
    lines.append(line)
    H = sum(max(built[k].height for k in r) + 40 for r in lines) + 64 * 4 + 64 * 8 + 80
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
    for fam, *_ in FAMILIES:                                      # each family as a 3x3 patch
        for i, r in enumerate(GRID):
            im.alpha_composite(built[f'{fam}_{r}'], (x + (i % 3) * 64, y + (i // 3) * 64))
        x += 3 * 64 + 24
    y += 64 * 4
    # the fence: a court's south side with both corners, a wicket, runs going north; a free run and its end
    s = Scene(built, 9, 7, None)
    s.put(f'{F}-corner-w_0_0', 0, 6); s.put(f'{F}-corner-e_0_0', 6, 6)
    for x_, n in ((1, ''), (2, ''), (3, '-wicket'), (4, ''), (5, '')):
        s.put(f'{F}{n}_0_0', x_, 6)
    for b in (5, 4, 3):
        s.put(f'{F}-v_0_0', 0, b); s.put(f'{F}-v_0_0', 6, b)
    s.put(f'{F}-v_0_0', 8, 4); s.put(f'{F}-v_0_0', 8, 5); s.put(f'{F}-end_0_0', 8, 6)
    s.render()
    im.alpha_composite(s.im, (20, y))
    # the deck: a stair, two spans, an end; a spur south from the second span and its end
    s = Scene(built, 11, 7, None)
    s.put(f'{D}-stair-w_0_0', 0, 3); s.put(f'{D}-span_0_0', 3, 3); s.put(f'{D}-span_0_0', 6, 3)
    s.put(f'{D}-end-e_0_0', 9, 3)
    s.put(f'{D}-span-v_0_0', 8, 4); s.put(f'{D}-span-v_0_0', 8, 5); s.put(f'{D}-end-s_0_0', 8, 6)
    s.put(f'{D}-stair-e_0_0', 0, 6); s.put(f'{D}-end-w_0_0', 5, 6)
    s.render()
    im.alpha_composite(s.im, (20 + 9 * 64 + 40, y))
    # the bridge over water, the stones on the lane's gravel
    x = 20 + 20 * 64 + 100
    water = spr('pond-autotile_center')
    for i in range(5):
        im.alpha_composite(water, (x + i * 64, y + 64))
    im.alpha_composite(built['sendai-red-bridge-head_0_0'], (x, y + 64))
    im.alpha_composite(built['sendai-red-bridge_0_0'], (x + 64, y + 64))
    im.alpha_composite(built['sendai-red-bridge_0_0'], (x + 192, y + 64))
    for i, v in enumerate('abc'):
        im.alpha_composite(built['sendai-samurai-lane-autotile_center'], (x + i * 64, y + 192))
        im.alpha_composite(built[f'sendai-stepping-stone-{v}_0_0'], (x + i * 64, y + 192))
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(out)
    print('sheet ->', out, im.size)


def scenes(built, outdir):
    os.makedirs(outdir, exist_ok=True)
    me = 'james_front_frame_0'
    F, D = FENCE, DECK
    # Station front: the station on its plaza paving, the deck running off both ways at the height of
    # the station's own rail (a stair down at the west end, an end cap and a spur south at the east),
    # tanabata poles by the doors, the road
    s = Scene(built, 25, 14)
    s.floor('sendai-plaza-autotile', (0, 3, 24, 10))
    s.road(11, 0, 24)
    s.put('sendai-station-front_0_0', 8, 5)
    s.put(f'{D}-stair-w_0_0', 2, 5); s.put(f'{D}-span_0_0', 5, 5)
    s.put(f'{D}-span_0_0', 17, 5); s.put(f'{D}-span_0_0', 20, 5); s.put(f'{D}-end-e_0_0', 23, 5)
    for b in (6, 7, 8):
        s.put(f'{D}-span-v_0_0', 21, b)
    s.put(f'{D}-end-s_0_0', 21, 9)
    s.put('sendai-tanabata-a_0_0', 10, 7); s.put('sendai-tanabata-b_0_0', 13, 7)
    s.put('blue-lamp-post_0_0', 9, 10); s.put('blue-lamp-post_0_0', 16, 10)
    s.put('sendai-zelkova-b_0_0', 0, 10)
    s.put(me, 12, 6); s.put(me, 11, 8); s.put(me, 5, 5); s.put(me, 7, 7); s.put(me, 17, 5); s.put(me, 19, 8)
    s.put(me, 22, 8); s.put(me, 3, 8); s.put(me, 12, 13)
    s.save(f'{outdir}/sendai_art_station.png')
    # Downtown: the avenue with its median walk under keyaki and the bronze; on the north pavement the
    # mid-rise, the gyutan grill, the arcade's mouth, the zunda shop, the izakaya and the pub that is
    # already there; behind the gate the arcade's floor under three lengths of glass roof, its two shops
    s = Scene(built, 26, 20)
    s.floor('light-concrete-autotile', (0, 10, 25, 11))
    s.floor('light-concrete-autotile', (4, 2, 15, 3))               # the street at the arcade's far end
    s.floor('sendai-arcade-floor-autotile', (8, 4, 11, 9), (5, 7, 7, 7), (12, 7, 14, 7))
    s.road(12, 0, 25)
    s.floor('sendai-jozenji-autotile', (0, 15, 25, 16))
    s.road(17, 0, 25)
    s.put('sendai-sasakama-shop_0_0', 5, 6); s.put('sendai-kokeshi-shop_0_0', 12, 6)
    for b in (8, 6, 4):
        s.put('sendai-arcade-roof_0_0', 8, b)
    s.put('sendai-midrise_0_0', 0, 9)
    s.put('sendai-gyutan_0_0', 4, 9)
    s.put('sendai-arcade-gate_0_0', 8, 9)
    s.put('sendai-zunda_0_0', 12, 9)
    s.put('sendai-izakaya_0_0', 16, 9)
    s.put('sendai-pub_0_0', 20, 9)
    s.put('sendai-tanabata-a_0_0', 7, 10)
    for i, x in enumerate((0, 5, 10, 16, 21)):
        s.put('sendai-zelkova-a_0_0' if i % 2 == 0 else 'sendai-zelkova-b_0_0', x, 15)
    s.put('sendai-jozenji-statue_0_0', 13, 16); s.put('sendai-jozenji-statue_0_0', 3, 16)
    s.put(me, 5, 10); s.put(me, 9, 9); s.put(me, 10, 7); s.put(me, 9, 5); s.put(me, 13, 10); s.put(me, 17, 10)
    s.put(me, 22, 10); s.put(me, 8, 16); s.put(me, 15, 15); s.put(me, 19, 16); s.put(me, 2, 10); s.put(me, 13, 7)
    s.put(me, 6, 7); s.put(me, 10, 3)
    s.save(f'{outdir}/sendai_art_downtown.png')
    # Samurai quarter: the raked gravel lane between black fences (stepping stones laid on it), the
    # gate into a court with the thatched house, the storehouse, the armour stand, a well and the
    # propped pine; a second house to the east; the quarter's own lamps
    s = Scene(built, 24, 17)
    s.floor('sendai-samurai-lane-autotile', (0, 8, 23, 9), (5, 4, 6, 7), (17, 10, 18, 16))
    s.floor('gravel-autotile', (1, 4, 4, 6), (7, 4, 12, 6))
    for x, y, v in ((5, 7, 'c'), (5, 6, 'a'), (6, 5, 'b'), (5, 4, 'a'), (2, 8, 'a'), (3, 8, 'b'), (9, 9, 'a'),
                    (10, 8, 'b'), (17, 10, 'a'), (18, 11, 'b'), (17, 13, 'a'), (17, 9, 'c'), (20, 8, 'a')):
        s.flat(f'sendai-stepping-stone-{v}_0_0', x, y)
    s.put('sendai-samurai-house-a_0_0', 4, 3); s.put('sendai-samurai-store_0_0', 10, 3)
    s.put('sendai-kabuto-stand_0_0', 1, 5); s.put('sendai-well_0_0', 12, 5)
    s.put('sendai-propped-pine_0_0', 8, 6)
    s.put(f'{F}-corner-w_0_0', 0, 7)
    for x in range(1, 4):
        s.put(f'{F}_0_0', x, 7)
    s.put('sendai-samurai-gate_0_0', 4, 7)
    for x in range(8, 13):
        s.put(f'{F}-wicket_0_0' if x == 10 else f'{F}_0_0', x, 7)
    s.put(f'{F}-corner-e_0_0', 13, 7)
    for y in range(2, 7):
        s.put(f'{F}-v_0_0', 0, y); s.put(f'{F}-v_0_0', 13, y)
    s.put('sendai-samurai-house-b_0_0', 16, 6)
    s.put('sendai-red-maple_0_0', 20, 6); s.put('sendai-andon-lamp-post_0_0', 15, 7)
    s.put('sendai-andon-lamp-post_0_0', 3, 10); s.put('sendai-andon-lamp-post_0_0', 19, 12)
    for x in list(range(0, 17)) + list(range(19, 24)):
        s.put(f'{F}_0_0', x, 11)
    for y in (12, 13, 14):
        s.put(f'{F}-v_0_0', 8, y)
    s.put(f'{F}-end_0_0', 8, 15)
    s.put('sendai-pine_0_0', 3, 15); s.put('sendai-zelkova-b_0_0', 11, 15); s.put('sendai-well_0_0', 21, 14)
    s.put(me, 5, 8); s.put(me, 6, 6); s.put(me, 3, 5); s.put(me, 10, 8); s.put(me, 14, 9); s.put(me, 17, 12)
    s.put(me, 17, 7); s.put(me, 21, 9); s.put(me, 3, 6); s.put(me, 9, 6); s.put(me, 9, 13); s.put(me, 6, 13)
    s.save(f'{outdir}/sendai_art_samurai.png')
    # The distillery: the brick yard, the still house beside the kiln that is already there, casks,
    # red maples, and Yamadera as the backdrop on the north edge
    s = Scene(built, 24, 15)
    s.floor('sendai-brick-yard-autotile', (6, 9, 21, 12), (11, 13, 12, 14))
    s.put('sendai-yamadera_0_0', 0, 6)
    s.put('sendai-kiln_0_0', 7, 8); s.put('sendai-distillery-warehouse_0_0', 13, 8)
    s.put('sendai-cask-rack_0_0', 7, 11); s.put('sendai-cask-rack_0_0', 18, 11); s.put('sendai-barrels_0_0', 10, 11)
    s.put('sendai-red-maple_0_0', 20, 8); s.put('sendai-red-maple_0_0', 21, 14); s.put('sendai-maple_0_0', 3, 12)
    s.put('sendai-cedar_0_0', 22, 5); s.put('sendai-zelkova-b_0_0', 0, 13); s.put('sendai-cedar_0_0', 6, 4)
    s.put('blue-lamp-post_0_0', 12, 9)
    s.put(me, 17, 9); s.put(me, 15, 9); s.put(me, 11, 10); s.put(me, 11, 13); s.put(me, 20, 10); s.put(me, 3, 7)
    s.put(me, 1, 9)
    s.save(f'{outdir}/sendai_art_distillery.png')
    # Matsushima bay: the boardwalk along the shore with its lamps, the cruise booth and the oyster
    # shack, the pier and ferry that are already there, Godaido on its islet at the end of the red
    # bridge (its head at the boardwalk), the islets
    s = Scene(built, 24, 14)
    s.fill('pond-autotile_center', 11, 0, 23, 13)
    s.fill('pond-autotile_edge-w', 11, 0, 11, 13)
    s.floor('sendai-boardwalk-autotile', (7, 0, 10, 13))
    s.floor('light-concrete-autotile', (0, 5, 6, 6))
    s.flat('sendai-red-bridge-head_0_0', 11, 4); s.flat('sendai-red-bridge_0_0', 12, 4)
    s.flat('matsushima-pier_0_0', 11, 10)
    s.put('sendai-godaido_0_0', 14, 4)
    s.put('matsushima-ferry_0_0', 16, 10)
    s.put('matsushima-islet_0_0', 20, 2); s.put('matsushima-islet-small_0_0', 21, 7); s.put('matsushima-islet_0_0', 14, 13)
    s.put('matsushima-ball-rock_0_0', 20, 12)
    s.put('sendai-oyster-shack_0_0', 2, 4); s.put('sendai-cruise-booth_0_0', 3, 10)
    s.put('sendai-pine_0_0', 0, 3); s.put('sendai-pine_0_0', 0, 12)
    s.put('sendai-bay-lamp-post_0_0', 10, 2); s.put('sendai-bay-lamp-post_0_0', 10, 8); s.put('sendai-bay-lamp-post_0_0', 7, 13)
    s.put(me, 8, 4); s.put(me, 12, 4); s.put(me, 5, 5); s.put(me, 9, 8); s.put(me, 4, 11); s.put(me, 12, 10)
    s.put(me, 8, 12)
    s.save(f'{outdir}/sendai_art_bay.png')


def main():
    built = build()
    for key, im in built.items():
        save_png(im, f'{SPR}/{key}.png')
        if 'autotile' not in key:
            print(f'{key}: {im.width}x{im.height}px ({im.width // 64}x{im.height // 64} cells)')
    print(', '.join(f[0] for f in FAMILIES) + f': {len(ROLES)} roles each')
    for flag, fn in (('--sheet', sheet), ('--scenes', scenes), ('--manifest', manifest)):
        if flag in sys.argv:
            fn(built, sys.argv[sys.argv.index(flag) + 1])


if __name__ == '__main__':
    main()
