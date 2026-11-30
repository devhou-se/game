#!/usr/bin/env python3
"""generate_kansai_art.py — draw the Kansai sprites (issues #255, #267, #268):
Himeji, Okayama, Nara, and the fingerposts where the districts meet.

No asset pack has them, so they are drawn here in the house look (#425, part
of #296; docs/generators-and-checks.md, "House look: GuttyKreum"): only the
GuttyKreum sheets' colours, light from the upper left, a 1px ink silhouette,
at half size and pixel-doubled, rectangles and pixels only. Roofs are seen
from above, hipped, after Kanazawa's castle (tools/generate_kanazawa_art.py's
lead_hip, plaster, musha), in three palettes that keep the towns apart:
Himeji's grey tiles pointed in white, Okayama's dark kawara (the pack's tile,
Sendai's roof_tile), Todaiji's grey-green. Openings are dark and barred, never
lit; gold is the pack's dim c6a663. tools/tests/kansai-art.test.js holds them
to it.

Himeji
  himeji-keep_0_0          10x8  the castle: the white main keep, five roofs of
                                 grey tiles pointed with white plaster over a
                                 battered stone base, the west small keep joined
                                 to it by a corridor, a timber gate in the base
                                 under the main keep (its doors: columns 5 and 6 of row
                                 7, issue #520). Exactly its footprint: it
                                 stands on the district's top row, so nothing
                                 may overhang
  himeji-turret_0_0        3x4   a white corner turret on its stone base
  himeji-gate_0_0          6x4   the gatehouse at the bridgehead: a white storey
                                 on two stone piers; the gateway is columns 2-3
  himeji-bridge_0_0        2x4   a timber bridge with capped posts, walked
                                 north-south (flat: Non-Collidables + depthBias,
                                 walked ON). The moat's, and Koko-en's pond's
  himeji-kokoen-gate_0_0   4x3   Koko-en's roofed gate in the garden's earthen
                                 wall; the gateway is columns 1-2
  himeji-wall_0_0          1x2   one column of the castle's white wall: a tiled
                                 coping, loopholes, a stone footing. Tiles side
                                 by side into a run of any length and fills
                                 both its cells
  himeji-kokoen-wall-v_0_0       1x1  Koko-en's earthen wall running north-south,
  himeji-kokoen-wall-v-top_0_0   1x1  seen from above: its tiled coping down the
  himeji-kokoen-wall-v-end_0_0   1x2  middle of the cell. 'v' tiles into a run,
                                      'top' is a run's north end, 'end' its south
                                      end, where the wall's end face shows
Okayama
  okayama-keep_0_0         8x7   the "crow castle": black weatherboards under a
                                 band of white plaster at each storey, darker
                                 tiles, gold shachi on the ridge, a low stone
                                 base with steps cut in it to its door (#521).
                                 Broader and lower than Himeji's, and exactly
                                 its footprint
  okayama-bridge_0_0       2x4   the Tsukimi bridge: a grey steel footbridge
                                 walked north-south (flat, as himeji-bridge),
                                 its north cell open to the west (the quay)
  okayama-landing_0_0      5x1   the keep's quay under its door (#521): fitted
                                 flags and a kerb, flat, walked on
  okayama-landing-steps_0_0  2x1  boat steps down from the quay into the river,
                                 the pond's flat water painted under them (flat;
                                 its cells are solid and carry no Water tile)
  okayama-bank-rock_0_0    2x2   a heap of the pond rim's white stones, centred
                                 where its four cells meet (flat): the rim has
                                 no inner-corner piece, and this covers the
                                 notch at the inner corner of a river's bend.
                                 The pond rim's own stone, left as it is drawn
  okayama-crane_0_0        1x2   a red-crowned crane
  okayama-mound_0_0        5x4   Yuishinzan, Korakuen's hill: a bell of turf,
                                 clipped azaleas and rocks, stone steps up the
                                 south face to a stone on top
  okayama-momotaro_0_0     2x3   the bronze Momotaro on a stone plinth, the
                                 pheasant on his hand, the dog and the monkey
                                 at his feet
  okayama-bizen-stall_0_0  3x3   an open stall of Bizen ware: an awning, a
                                 counter, rows of brown unglazed pots
Nara
  nara-daibutsuden_0_0     12x8  Todaiji's Great Buddha Hall: two broad hipped
                                 roofs of dark tiles, the gold horns (shibi) on
                                 the ridge, white plaster between dark posts,
                                 the curved gable over the middle doors and the
                                 window under it, a low stone platform. Exactly
                                 its footprint
  nara-nandaimon_0_0       6x4   the Great South Gate: two tiers of roof on bare
                                 timber, a guardian in the dark of each side
                                 bay; columns 2-3 are the gateway, open below
                                 the roof
  nara-kasuga-torii_0_0    4x4   Kasuga Taisha's vermilion torii: a black cap on
                                 the lintel, black feet on the posts (columns 0
                                 and 3); nothing below the top row between
  nara-deer-bow_0_0        1x1   a standing deer, its head down in a bow, in the
                                 colours of the sheet's resting deer
                                 (tools/extract_street.py cuts those two)
  nara-senbei-stall_0_0    2x2   a handcart of deer crackers under a red parasol
  nara-stone-lantern_0_0   1x2   a tall mossy stone lantern, a hexagonal cap,
                                 unlit
Kansai
  kansai-fingerpost_0_0    1x2   a wooden fingerpost, one arm west, one east
  okayama-fingerpost_0_0   1x2   the same post, where Himeji and Okayama meet
                                 (its own key: a bump's line goes by the key)
  nara-fingerpost_0_0      1x2   ...and where Osaka and Nara meet

Deterministic and idempotent: rewrites the PNGs in assets/sprites/, registers
them in config.json spriteMetadata + tileNames, and asks the camera to look up
at the two keeps and the hall (game.lookUp.sprites). Needs Pillow. It imports
the helpers of generate_sendai_art.py and generate_kanazawa_art.py, so a
change to those shows as DRIFT here: re-run this and make_worldmap.py --pil.

Run from gamev2/ BEFORE make_prefabs.py and the generators:
    python3 tools/generate_kansai_art.py [--preview out.png]
"""
import json
import math
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from generate_hokkaido import CLEAR, rgb, canvas
import generate_sendai_art as se
import generate_kanazawa_art as ka
import house_look as hl

INK = hl.INK
rect = ka.rect


def tones(s):
    return [rgb(c) for c in s.split()]


# ---- the three roofs, in ka.LEAD_PAL's order: (tile, lit fall, shaded fall, ridge, ridge_hi, eave, eave_dk);
# a fall is roof_tile's (course line, joint, lit lip, shade, base)
HIMEJI = (tones('575f79 dae2e4 a4b0b5 646e86 848295'), tones('646e86 fafcfd bcc7cc 848295 949bb2'),
          tones('47485d a4b0b5 848295 575f79 646e86'), rgb('848295'), rgb('dae2e4'), rgb('575f79'), rgb('47485d'))
CROW = (se.ROOF_TILE, se.ROOF_LIT, se.H_ROOF_SH, se.H_RIDGE, se.H_RIDGE_HI, rgb('2e4040'), rgb('0a1627'))
NARA = (tones('2e4040 395050 668382 4a6262 506b6b'), tones('395050 4a6262 7f9488 506b6b 5b7975'),
        tones('21272d 2e4040 506b6b 395050 4a6262'), rgb('506b6b'), rgb('7f9488'), rgb('395050'), rgb('21272d'))

PL, PL_LO, PL_SH = ka.C_PL, ka.C_PL_LO, ka.C_PL_SH                 # white plaster, its shade, an eave's shadow
DARK, DARK_LO = ka.C_DARK, ka.C_DARK_LO                           # an opening: never lit
TB, TB_HI, TB_LO, TB_DK = ka.C_TB, ka.C_TB_HI, ka.C_TB_LO, ka.C_TB_DK     # castle timber
PALE, PALE_HI, PALE_LO, PALE_DK = rgb('aa775f'), rgb('bb8971'), rgb('86624f'), rgb('71412a')   # pale timber
IRON, IRON_HI = ka.C_IRON, ka.C_IRON_HI
GILT, GILT_LO, GILT_HI = rgb('c6a663'), rgb('a7843b'), rgb('f3d890')
BOARD, BOARD_HI, BOARD_LO = rgb('2a2636'), rgb('47485d'), rgb('191c2a')    # Okayama's black weatherboards
VERM, VERM_HI, VERM_LO, VERM_DK = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31'), rgb('8a3a22')
BRONZE, BRONZE_HI, BRONZE_LO, BRONZE_DK = rgb('506b6b'), rgb('6c8e7f'), rgb('395050'), rgb('2e4040')
STEEL = [hl.tone('steel', i) for i in range(6)]                  # 2a2636 47485d 575f79 848295 a4b0b5 dae2e4
MOSS, MOSS_HI, MOSS_LO = rgb('678e57'), rgb('83af6f'), rgb('506b6b')
SHADE = se.P_SHADE                                                # 2a3151 at alpha 90: a prop's shadow on the ground
# fitted grey stone, as ka.stonework but greys only (no Tomuro pink)
ST = tones('bcc7cc a4b0b5 d1e2eb bcc7cc a4b0b5 d1e2eb bcc7cc')
ST_HI, ST_LO, ST_JOINT, ST_DK = rgb('fafcfd'), rgb('949bb2'), rgb('848295'), rgb('646e86')
PEBBLE = (rgb('ffffff'), rgb('e3e3e3'), rgb('bdbdbd'), rgb('919191'), rgb('737373'), rgb('585575'))   # the pond rim's stones


def stonework(im, x0, y0, x1, y1, seed=0, ch=8):
    """Fitted grey stone in courses of `ch`: each block lit along its top, its
    joints below and to the east. Period 32 in x, so runs tile."""
    px = im.load()
    for y in range(y0, y1 + 1):
        j, yy = (y - y0) // ch, (y - y0) % ch
        off = (j * 13 + seed * 7) % 32
        for x in range(x0, x1 + 1):
            u = (x - off) % 32
            seg = 2 if u >= 21 else (1 if u >= 11 else 0)
            if u in (0, 11, 21) or yy == ch - 1:
                c = ST_JOINT
            elif yy == 0:
                c = ST_HI
            elif u in (10, 20, 31):
                c = ST_LO
            else:
                c = ST[(seg * 3 + j * 5 + ((x - off) // 32) * 2 + seed) % 7]
            px[x, y] = c


def batter(im, x0, y0, x1, y1, lean):
    """Clear the two wedges of a battered base `lean` narrower each side at the
    top; light its west arris and turn its east one from the light."""
    px = im.load()
    for y in range(y0, y1 + 1):
        inset = lean * (y1 - y) // max(1, y1 - y0)
        for x in list(range(x0, x0 + inset)) + list(range(x1 - inset + 1, x1 + 1)):
            px[x, y] = CLEAR
        px[x0 + inset, y] = ST_HI
        for x in range(x1 - inset - 4, x1 - inset + 1):
            if px[x, y] != ST_JOINT:
                px[x, y] = ST[1] if px[x, y] == ST_HI else ST_LO


def white(im, x0, y0, x1, y1, east=6):
    """A storey of white plaster (ka.plaster: the eave's shadow along the top,
    the east end turned from the light), its lowest rows in shade."""
    ka.plaster(im, x0, y0, x1, y1, east)
    low = max(1, (y1 - y0 + 1) // 4)
    rect(im, x0, y1 - low + 1, x1, y1, PL_LO)
    px = im.load()
    for x in range(x0, x1 + 1):
        if (x + y1 - low) % 2 and y1 - low > y0 + 2:
            px[x, y1 - low] = PL_LO


def windows(im, x0, x1, y0, y1, n, w=8):
    """`n` barred openings evenly spaced between x0 and x1."""
    gap = (x1 - x0 + 1 - n * w) // (n + 1)
    spare = x1 - x0 + 1 - n * w - gap * (n + 1)
    for i in range(n):
        x = x0 + gap * (i + 1) + w * i + spare // 2
        ka.musha(im, x, y0, x + w - 1, y1)


def tier(im, cx, y0, y1, top, out, pal, caps=False, side=4):
    """One roof of a keep, seen from above: its fall from y0 + 4 to the eave lip
    ending on y1, `top` half wide under the ridge and `out` at the eave. A skirt
    (caps=False) has its ridge hidden by the storey drawn over it next."""
    ka.lead_hip(im, cx - out, cx + out - 1, y0 + 4, y1 - 3, out - top, side, caps, pal)


def gable(im, cx, y, n, half, pal, face=(PL, PL_SH, PL_LO), boards=False):
    """A triangular gable stepped into a front fall: `n` rows from its apex on y
    to `half` either side, the west verge lit and the east one in shade, a face
    of plaster (or of black boards), a dim-gold boss at its point."""
    tile, lit, sh = pal[0], pal[1], pal[2]
    body, edge, east = face
    for i in range(n):
        w = 2 + i * (half - 2) // max(1, n - 1)
        yy = y + i
        rect(im, cx - w, yy, cx + w - 1, yy, tile[0] if i < 2 else body)
        if i >= 2:
            rect(im, cx, yy, cx + w - 3, yy, east)
            if boards and i % 4 == 3:
                rect(im, cx - w + 2, yy, cx + w - 3, yy, BOARD_HI)
            rect(im, cx - w + 2, yy, cx - w + 2, yy, edge)
        rect(im, cx - w, yy, cx - w + 1, yy, lit[2])
        rect(im, cx + w - 2, yy, cx + w - 1, yy, sh[0])
    rect(im, cx - half, y + n, cx + half - 1, y + n, tile[0])
    rect(im, cx - 1, y + 2, cx, y + 2, GILT)


def cusp(im, cx, y, n, half, pal, face=(PL, PL_SH, PL_LO)):
    """A cusped gable (kara-hafu): a bell of tiles `n` rows deep rising over its
    face, a row table of whole numbers, lit west and shaded east."""
    tile, lit, sh = pal[0], pal[1], pal[2]
    body, edge, east = face
    for i in range(n):
        t = i + 1
        w = max(2, half * t * t * (3 * n - 2 * t) // (n ** 3))
        yy = y + i
        rect(im, cx - w, yy, cx + w - 1, yy, tile[4])
        if w > 5 and i >= 3:
            rect(im, cx - w + 3, yy, cx + w - 4, yy, body)
            rect(im, cx, yy, cx + w - 4, yy, east)
            rect(im, cx - w + 3, yy, cx - w + 3, yy, edge)
        rect(im, cx - w, yy, cx - w + 1, yy, lit[2])
        rect(im, cx + w - 2, yy, cx + w - 1, yy, sh[0])
    rect(im, cx - half, y + n, cx + half - 1, y + n, tile[0])
    rect(im, cx - 1, y + 1, cx, y + 1, GILT)


def shachi(im, x, y, sx):
    """A dim-gold roof fish standing on (x, y), its tail curled up, facing in (`sx` -1 west end, 1 east)."""
    for i, (a, b) in enumerate(((0, 1), (-1, 1), (-1, 2), (0, 2), (0, 3), (1, 3))):
        xa, xb = (x + a, x + b) if sx > 0 else (x - b, x - a)
        rect(im, xa, y - i, xb, y - i, GILT_LO if i == 0 else GILT)
    rect(im, x + (3 if sx > 0 else -3), y - 6, x + (3 if sx > 0 else -3), y - 6, GILT_HI)




# ---------------------------------------------------------------- Himeji
def keep_tiers(im, cx, tiers, base, pal=HIMEJI, storey=None):
    """A keep drawn from the ground up: its battered stone `base` (y0, y1, half,
    lean, seed), then each tier from the lowest: (roof y0, y1, top half, eave
    half, wall half, windows). Each storey's wall runs down over the ridge of
    the skirt under it; the top roof is hipped with its ridge capped."""
    by0, by1, foot, lean, seed = base
    stonework(im, cx - foot, by0, cx + foot - 1, by1, seed)
    batter(im, cx - foot, by0, cx + foot - 1, by1, lean)
    rect(im, cx - foot + lean, by0, cx + foot - 1 - lean, by0, ST_DK)
    floor = by0 - 1
    storey = storey or (lambda x0, y0, x1, y1, n: (white(im, x0, y0, x1, y1),
                                                  windows(im, x0 + 3, x1 - 6, y0 + 5, min(y1 - 4, y0 + 12), n)))
    for i, (y0, y1, top, out, half, n) in enumerate(reversed(tiers)):
        storey(cx - half, y1 + 1, cx + half - 1, floor, n)
        last = i == len(tiers) - 1
        tier(im, cx, y0, y1, top, out, pal, caps=last, side=8 if last else 4)
        floor = y0 + 3


def keep():
    im, d = canvas(10, 8)                # 320 x 256: nothing above y 1, the castle fills its footprint
    # ---- the stone terrace everything stands on, and the corridors between the keeps
    stonework(im, 1, 216, 318, 254, 5)
    rect(im, 1, 216, 318, 216, ST_DK)
    white(im, 58, 166, 92, 215)                                   # the corridor from the small keep
    windows(im, 60, 86, 174, 181, 2)
    windows(im, 60, 86, 196, 203, 2)
    ka.lead_band(im, 54, 152, 96, 165, pal=HIMEJI)
    white(im, 272, 186, 314, 215)                                 # and the one running off east
    windows(im, 274, 308, 193, 200, 2)
    ka.lead_band(im, 268, 172, 318, 185, pal=HIMEJI)
    for x in (286, 302):
        rect(im, x, 208, x + 1, 209, DARK)                        # loopholes
    # ---- the west small keep: three storeys on its own tall base
    keep_tiers(im, 36, [(86, 101, 12, 25, 17, 2), (116, 131, 19, 30, 22, 3), (150, 165, 24, 34, 27, 3)],
               (186, 254, 34, 6, 2))
    shachi(im, 24, 83, 1); shachi(im, 47, 83, -1)
    cusp(im, 36, 123, 8, 9, HIMEJI)
    # ---- the main keep: five roofs, the gables every picture of it has
    cx = 178
    keep_tiers(im, cx, [(13, 30, 22, 44, 30, 4), (47, 64, 34, 58, 46, 6), (83, 102, 50, 74, 62, 8),
                        (123, 144, 66, 88, 76, 9), (167, 186, 80, 98, 88, 10)], (206, 254, 100, 10, 1))
    shachi(im, cx - 24, 10, 1); shachi(im, cx + 23, 10, -1)
    cusp(im, cx, 54, 10, 15, HIMEJI)                              # the cusped gable under the top storey
    gable(im, cx - 30, 86, 14, 15, HIMEJI); gable(im, cx + 30, 86, 14, 15, HIMEJI)    # the pair of dormers
    gable(im, cx, 116, 25, 32, HIMEJI)                            # the great gable
    rect(im, cx - 2, 132, cx + 1, 137, DARK); rect(im, cx - 2, 132, cx + 1, 132, DARK_LO)
    cusp(im, cx, 177, 9, 17, HIMEJI)
    ka.musha(im, cx - 5, 190, cx + 4, 199)                        # the bell-shaped window under it
    # ---- the gate in the base (issue #520): one opening across columns 5 and 6, independent of the roof centre.
    # The gatehouse's timber (gate()): a studded lintel, iron-bound posts, the leaves folded back, a stone sill
    rect(im, 160, 216, 223, 221, TB)
    rect(im, 160, 216, 223, 216, TB_DK); rect(im, 160, 217, 223, 217, TB_HI)
    rect(im, 160, 221, 223, 221, TB_LO)
    for x in range(164, 220, 6):
        rect(im, x, 218, x + 1, 219, IRON); rect(im, x, 218, x, 218, IRON_HI)
    for x0 in (162, 218):
        ka.iron_post(im, x0, 222, x0 + 3, 254, (230, 244))
    rect(im, 166, 222, 217, 250, DARK); rect(im, 166, 222, 217, 222, DARK_LO)
    for x0 in (166, 214):
        rect(im, x0, 224, x0 + 3, 250, TB_DK)
        rect(im, x0 + 1, 224, x0 + 1, 250, TB_LO)
        for y in range(228, 250, 8):
            rect(im, x0 + 2, y, x0 + 2, y, IRON_HI)
    rect(im, 166, 251, 217, 251, ST_HI)
    rect(im, 166, 252, 217, 253, ST[1])
    rect(im, 166, 254, 217, 254, ST_JOINT)
    hl.outline(im)
    return im


def turret():
    im, d = canvas(3, 4)                 # 96 x 128
    keep_tiers(im, 48, [(16, 35, 16, 40, 27, 3), (50, 63, 30, 44, 35, 4)], (94, 126, 43, 6, 4))
    shachi(im, 30, 13, 1); shachi(im, 65, 13, -1)
    gable(im, 48, 46, 16, 14, HIMEJI)
    rect(im, 46, 54, 49, 58, DARK); rect(im, 46, 54, 49, 54, DARK_LO)
    for x in (22, 46, 70):                                        # loopholes under the windows
        rect(im, x, 82, x + 3, 86, DARK); rect(im, x, 82, x + 3, 82, DARK_LO)
        rect(im, x - 1, 87, x + 4, 87, PL)
    hl.outline(im)
    return im


def gate():
    im, d = canvas(6, 4)                 # 192 x 128; the gateway is columns 2-3 (x 64-127)
    # ---- the stone piers either side, flush to the canvas so the wall runs on from them
    stonework(im, 0, 58, 63, 127, 6)
    stonework(im, 128, 58, 191, 127, 3)
    rect(im, 0, 58, 191, 59, ST_DK)                               # the storey's shadow on them
    # ---- the storey over the gateway: white plaster, a row of barred windows, the castle's tiles
    white(im, 4, 30, 187, 57, east=8)
    windows(im, 8, 180, 36, 44, 9)
    ka.lead_hip(im, 1, 190, 12, 26, 20, 8, True, HIMEJI)
    shachi(im, 14, 5, 1); shachi(im, 177, 5, -1)
    # ---- the gate: a lintel studded with iron, iron-bound posts, the leaves folded back
    rect(im, 56, 52, 135, 63, TB)
    rect(im, 56, 52, 135, 52, TB_DK); rect(im, 56, 53, 135, 53, TB_HI); rect(im, 56, 62, 135, 63, TB_LO)
    for x in range(62, 134, 9):
        rect(im, x, 56, x + 1, 58, IRON); rect(im, x, 56, x, 56, IRON_HI)
    for x0 in (58, 126):
        ka.iron_post(im, x0, 64, x0 + 7, 127, (74, 98, 118))
    for x0, x1 in ((66, 71), (120, 125)):
        rect(im, x0, 66, x1, 125, TB_DK)
        rect(im, x0 + 2, 68, x0 + 2, 124, TB_LO)
        for y in range(72, 124, 8):
            rect(im, x0 + 4, y, x0 + 4, y, IRON_HI)
    hl.outline(im)
    return im


def bridge():
    im, d = canvas(2, 4)                 # 64 x 128, walked north-south: a timber deck in plan
    px = im.load()
    for y in range(2, 126):                                       # planks across the way, a joint each 5 rows
        r = (y - 2) % 5
        for x in range(5, 59):
            c = PALE_LO if r == 4 else (PALE_HI if r == 0 else (PALE if (r + x // 9) % 2 else PALE_HI))
            if r == 2 and se.speck(x // 3, y // 5, 4) < 6:
                c = PALE_DK                                       # a knot
            if r in (1, 3) and x in (12, 51):
                c = PALE_DK                                       # the nails into the beams under
            px[x, y] = c
    for x0 in (2, 56):                                            # the rails, a capped post every cell
        rect(im, x0, 1, x0 + 5, 126, se.P_BARK)
        rect(im, x0, 1, x0, 126, PALE_HI); rect(im, x0 + 4, 1, x0 + 5, 126, se.P_BARK_LO)
        rect(im, x0 + 6 if x0 == 2 else x0 - 1, 2, x0 + 6 if x0 == 2 else x0 - 1, 125, PALE_LO)   # its shade on the deck
        for y in range(4, 126, 32):
            rect(im, x0 - 1, y, x0 + 6, y + 6, BRONZE)
            rect(im, x0 - 1, y, x0 + 6, y, BRONZE_HI); rect(im, x0 - 1, y, x0 - 1, y + 6, BRONZE_HI)
            rect(im, x0 + 6, y + 1, x0 + 6, y + 6, BRONZE_LO); rect(im, x0 - 1, y + 6, x0 + 6, y + 6, BRONZE_LO)
            rect(im, x0 + 2, y + 2, x0 + 3, y + 3, GILT); rect(im, x0 + 3, y + 3, x0 + 3, y + 3, GILT_LO)
    hl.outline(im)
    return im


def kokoen_gate():
    im, d = canvas(4, 3)                 # 128 x 96; the gateway is columns 1-2 (x 32-95)
    # wing walls joining the earthen wall either side (sendai-earthen-wall's own courses)
    for x0, x1 in ((0, 27), (100, 127)):
        se.coping(d, x0, x1, 44)
        se.plaster(d, x0, x1, 58, 87)
        se.footing(d, x0, x1, 88, 95)
    # the posts, pale cypress, on stone feet; the lintel and a tie beam under it
    for x0 in (26, 94):
        rect(im, x0, 34, x0 + 7, 95, PALE)
        rect(im, x0, 34, x0 + 1, 95, PALE_HI); rect(im, x0 + 6, 34, x0 + 7, 95, PALE_LO)
        for y in range(44, 88, 7):
            rect(im, x0 + 3 + y % 2, y, x0 + 3 + y % 2, y + 2, PALE_LO)      # the grain
        rect(im, x0 - 1, 89, x0 + 8, 95, se.H_STONE)
        rect(im, x0 - 1, 89, x0 + 8, 89, se.H_STONE_HI); rect(im, x0 + 7, 90, x0 + 8, 95, se.H_STONE_LO)
        rect(im, x0 - 1, 95, x0 + 8, 95, se.H_STONE_DK)
    rect(im, 22, 34, 105, 41, PALE)
    rect(im, 22, 34, 105, 35, PALE_DK)                            # the eave's shadow
    rect(im, 22, 36, 105, 36, PALE_HI); rect(im, 22, 41, 105, 41, PALE_LO)
    rect(im, 34, 46, 93, 48, PALE); rect(im, 34, 46, 93, 46, PALE_HI); rect(im, 34, 48, 93, 48, PALE_DK)
    for x in range(40, 92, 8):                                    # the slats between the beams
        rect(im, x, 42, x, 45, PALE_DK); rect(im, x + 1, 42, x + 1, 45, PALE_LO)
    # the garden's name on a board over the way in: dark, three dim-gold characters
    rect(im, 52, 36, 75, 50, PALE_DK)
    rect(im, 53, 37, 74, 49, se.H_GREEN_LO); rect(im, 53, 37, 74, 37, se.H_RIDGE)
    for x in (56, 62, 68):
        rect(im, x, 40, x + 3, 40, GILT); rect(im, x + 1, 41, x + 2, 44, GILT)
        rect(im, x, 45, x + 3, 45, PALE_LO); rect(im, x + 3, 42, x + 3, 43, PALE_LO)
    # the roof, Himeji's tiles, hipped and seen from above, a tile at either end of the ridge
    ka.lead_hip(im, 3, 124, 12, 29, 16, 8, True, HIMEJI)
    hl.outline(im)
    return im


def wall():
    im, d = canvas(1, 2)                 # 32 x 64: full bleed side to side, so a run has no seams
    ka.lead_band(im, 0, 1, 31, 15, pal=HIMEJI)                    # the coping
    rect(im, 0, 14, 31, 14, HIMEJI[0][2])
    for x in range(1, 32, 4):
        rect(im, x, 14, x, 14, HIMEJI[1][1])                      # the round tile ends
    white(im, 0, 16, 31, 52, east=0)                              # the plaster, in the coping's shadow
    # loopholes, Himeji's mixed shapes: an oblong for an arrow, a stepped triangle for a gun
    rect(im, 6, 27, 8, 37, DARK); rect(im, 6, 27, 8, 27, DARK_LO); rect(im, 5, 38, 9, 38, PL)
    for i in range(8):
        w = i // 2
        rect(im, 22 - w, 29 + i, 22 + w, 29 + i, DARK_LO if i == 0 else DARK)
    rect(im, 17, 37, 27, 37, PL)
    rect(im, 0, 52, 31, 52, PL_SH)
    stonework(im, 0, 53, 31, 62, 2, ch=5)                          # the stone footing
    hl.outline(im)
    return im


def kokoen_coping(im, y0, y1):
    """Koko-en's earthen wall seen from above, x 8..23: the coping's two falls of
    the pack's tile, the west lit, the east in shade, a ridge down the middle.
    Its courses repeat every 4 rows, so a run of cells has no seam."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(9, 15):
            px[x, y] = se.roof_tile(y, 14 - x, se.ROOF_LIT)
        for x in range(17, 23):
            px[x, y] = se.roof_tile(y, x - 17, se.H_ROOF_SH)
    rect(im, 8, y0, 8, y1, se.H_RIDGE_HI)
    rect(im, 23, y0, 23, y1, se.H_GREEN_LO)
    rect(im, 15, y0, 15, y1, se.H_RIDGE_HI)
    rect(im, 16, y0, 16, y1, se.H_RIDGE)
    for y in range(y0, y1 + 1):
        if y % 8 == 7:
            rect(im, 15, y, 16, y, se.H_GREEN_LO)                 # the ridge tiles' joints


def kokoen_wall_v(part):
    """Koko-en's earthen wall running north-south, seen from above: its tiled
    coping, 16px wide down the middle of the cell. 'v' tiles into a run, 'top'
    is a run's north end, 'end' (1x2) its south end, where the wall's end face shows."""
    im, d = canvas(1, 2 if part == 'end' else 1)
    if part == 'end':
        kokoen_coping(im, 0, 11)
        se.coping(d, 8, 23, 12)
        se.plaster(d, 8, 23, 26, 55)
        se.footing(d, 8, 23, 56, 63)
    else:
        kokoen_coping(im, 2 if part == 'top' else 0, 31)
    if part == 'top':                                             # the north end, its lip lit
        rect(im, 8, 2, 23, 2, se.H_RIDGE_HI)
        rect(im, 9, 3, 22, 3, se.H_RIDGE)
    hl.outline(im)
    return im


def fingerpost():
    im, d = canvas(1, 2)                 # 32 x 64
    rect(im, 14, 8, 17, 59, TB)                                   # the post, a cap, a stone foot
    rect(im, 14, 8, 14, 59, TB_HI); rect(im, 17, 8, 17, 59, TB_LO)
    rect(im, 13, 5, 18, 7, TB_LO); rect(im, 13, 5, 18, 5, TB_HI); rect(im, 18, 6, 18, 7, TB_DK)
    rect(im, 11, 58, 20, 62, ST[1]); rect(im, 11, 58, 20, 58, ST_HI); rect(im, 19, 59, 20, 62, ST_LO)
    rect(im, 11, 62, 20, 62, ST_JOINT)
    # the arm west, and under it the arm east: boards stepped to a point
    for y, west, x0, x1 in ((12, True, 6, 22), (26, False, 9, 25)):
        rect(im, x0, y, x1, y + 8, PALE)
        rect(im, x0, y, x1, y, PALE_HI); rect(im, x0, y + 7, x1, y + 8, PALE_LO)
        for i in range(4):                                        # the point, a step a row
            for yy in (y + 4 - i, y + 4 + i):
                xa, xb = (x0 - 4 + i, x0 - 1) if west else (x1 + 1, x1 + 4 - i)
                rect(im, xa, yy, xb, yy, PALE_HI if yy == y + 4 - i and west else PALE_LO if yy > y + 4 else PALE)
        for x in range(x0 + 2, x1 - 1, 3):                        # the place's name, painted on
            rect(im, x, y + 3, x, y + 5, PL_LO)
        rect(im, (x0 + x1) // 2, y + 1, (x0 + x1) // 2, y + 1, PALE_DK)     # its nail
    rect(im, 14, 21, 17, 21, TB_DK); rect(im, 14, 35, 17, 35, TB_DK)        # the boards' shadow on the post
    hl.outline(im)
    return im


# ---------------------------------------------------------------- Okayama
def crow_storey(im):
    """A storey of Okayama's: a band of white plaster holding the `n` windows
    over black weatherboards, lapped, a lit lip every fourth row."""
    def storey(x0, y0, x1, y1, n):
        band = y0 + 11
        ka.plaster(im, x0, y0, x1, band, east=5)
        if n:
            windows(im, x0 + 3, x1 - 6, y0 + 4, band - 2, n, w=7)
        for y in range(band + 1, y1 + 1):
            rect(im, x0, y, x1, y, BOARD_HI if (y - band) % 4 == 1 else BOARD)
        rect(im, x0, band + 1, x0, y1, BOARD_HI)
        rect(im, x1 - 4, band + 1, x1, y1, BOARD_LO)
        rect(im, x0, band + 1, x1, band + 1, BOARD_LO)            # the plaster's lip casts a row of shadow
    return storey


def crow_keep():
    im, d = canvas(8, 7)                 # 256 x 224: the art fills its footprint, nothing above it
    cx = 128
    keep_tiers(im, cx, [(13, 30, 22, 46, 34, 3), (55, 74, 38, 68, 56, 5), (101, 122, 60, 92, 80, 7),
                        (151, 172, 84, 118, 104, 9)], (197, 222, 114, 5, 3), pal=CROW, storey=crow_storey(im))
    shachi(im, cx - 24, 10, 1); shachi(im, cx + 23, 10, -1)
    boards = (BOARD, BOARD_HI, BOARD_LO)
    gable(im, cx, 48, 26, 28, CROW, boards, boards=True)          # the great gable over the second roof
    for sx in (-1, 1):                                            # a dormer either side on the third
        gable(im, cx + sx * 44, 103, 18, 16, CROW, boards, boards=True)
    cusp(im, cx, 162, 10, 18, CROW, boards)                       # and the cusped one over the way in
    rect(im, cx - 7, 180, cx + 6, 196, BOARD_LO)                  # the door under it: iron-bound, shut
    rect(im, cx - 6, 181, cx + 5, 196, BOARD)
    rect(im, cx - 6, 181, cx - 6, 196, BOARD_HI); rect(im, cx, 181, cx, 196, BOARD_LO)
    for y in (185, 191):
        rect(im, cx - 6, y, cx + 5, y, GILT_LO)
    # steps cut in the base under the door (issue #521): the two door cells, climbed from the landing below
    rect(im, cx - 14, 197, cx - 13, 222, ST_JOINT); rect(im, cx + 12, 197, cx + 13, 222, ST_JOINT)   # the cheeks
    for i in range(6):                                            # six treads of four rows, a lit lip, a riser
        y = 197 + 4 * i
        rect(im, cx - 12, y, cx + 11, y, ST_HI)
        rect(im, cx - 12, y + 1, cx + 11, y + 2, ST[2])
        rect(im, cx - 12, y + 3, cx + 11, y + 3, ST_LO)
    rect(im, cx - 12, 221, cx + 11, 222, ST[1])                   # the slab at their foot
    rect(im, cx + 11, 197, cx + 11, 222, ST_LO)                   # the east cheek's shade
    # gold on the tile ends of the corners: the castle was "the golden crow"
    for y1, out in ((30, 46), (74, 68), (122, 92), (172, 118)):
        rect(im, cx - out, y1 - 2, cx - out + 1, y1 - 2, GILT)
        rect(im, cx + out - 2, y1 - 2, cx + out - 1, y1 - 2, GILT_LO)
    hl.outline(im)
    return im


def tsukimi_bridge():
    im, d = canvas(2, 4)                 # 64 x 128, walked north-south: a steel footbridge in plan
    px = im.load()
    for y in range(2, 126):                                       # the deck's plates, a joint between each
        r, plate = (y - 2) % 16, (y - 2) // 16
        for x in range(0 if y < 36 else 5, 59):                # the north-west corner open to the quay (#521)
            c = STEEL[4] if (plate + (x >= 32)) % 2 else ST[0]
            if r == 0:
                c = STEEL[3]
            elif r == 1:
                c = STEEL[5]
            elif r in (5, 9, 13) and (x - 9 - (r // 4) % 2 * 3) % 6 == 0:
                c = STEEL[3]                                      # the tread: rows of raised studs
            elif r in (6, 10, 14) and (x - 9 - (r // 4) % 2 * 3) % 6 == 0:
                c = STEEL[5]
            px[x, y] = c
    rect(im, 31, 2, 31, 125, STEEL[3]); rect(im, 32, 2, 32, 125, STEEL[5])   # the deck's spine
    for x0 in (2, 56):                                            # the rails: a girder, riveted, a post every cell
        top = 36 if x0 == 2 else 1                                # the west one starts a cell down: the quay joins its first
        rect(im, x0, top, x0 + 5, 126, STEEL[2])
        rect(im, x0, top, x0, 126, STEEL[4]); rect(im, x0 + 4, top, x0 + 5, 126, STEEL[1])
        for y in range(6, 126, 8):
            if y > top:
                rect(im, x0 + 2, y, x0 + 2, y, STEEL[5])
        for y in range(4 if top == 1 else top, 126, 32):
            rect(im, x0 - 1, y, x0 + 6, y + 5, STEEL[3])
            rect(im, x0 - 1, y, x0 + 6, y, STEEL[5]); rect(im, x0 + 6, y + 1, x0 + 6, y + 5, STEEL[1])
            rect(im, x0 + 1, y + 2, x0 + 4, y + 3, STEEL[1])
    hl.outline(im)
    return im


def landing():
    """The keep's quay (issue #521), 5x1 under its door: fitted flags seen from above, a kerb along the river,
    its face in shade. Fills its box; its west end inked against the bank's stones."""
    im, d = canvas(5, 1)                 # 160 x 32
    stonework(im, 1, 0, 159, 26, 4, ch=9)
    rect(im, 1, 27, 159, 27, ST_HI); rect(im, 1, 28, 159, 28, ST_LO)          # the kerb
    rect(im, 1, 29, 159, 29, ST_JOINT); rect(im, 1, 30, 159, 30, ST_DK)       # its face, in shade
    rect(im, 1, 31, 159, 31, STEEL[1])
    rect(im, 0, 0, 0, 31, INK)
    return im


def landing_steps():
    """Boat steps down from the quay into the river (issue #521), 2x1: three wet treads going down, the river's
    flat water (the pond's 425faa) under them. Fills its box."""
    im, d = canvas(2, 1)                 # 64 x 32
    px = im.load()
    for i, tread in enumerate((ST[0], ST[1], ST_LO)):
        y = 6 * i
        rect(im, 0, y, 63, y, ST_HI if i < 2 else ST[1])                     # the lit lip
        rect(im, 0, y + 1, 63, y + 4, tread)
        rect(im, 0, y + 5, 63, y + 5, ST_DK)                                  # the riser
        for x in range(5 + 7 * i, 63, 11):
            px[x, y + 2] = ST_JOINT                                            # wet: a dark fleck or two
    rect(im, 0, 0, 0, 17, INK); rect(im, 63, 0, 63, 17, INK)                  # the cheeks
    rect(im, 0, 18, 63, 31, rgb('425faa'))                                     # the river
    for x in range(0, 64):
        if (x // 3) % 3 != 2:
            px[x, 18] = rgb('8ec2fa')                                          # it laps at the last tread
    for x in range(4, 60, 9):
        rect(im, x, 19, x + 2, 19, STEEL[1])                                  # the tread's shadow in the water
    return im


def pebble(im, pts, tone=0):
    """One of the pond rim's stones, a polygon: white on top, grey down its near
    side and to the east, inked all round."""
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    less = lambda dx, dy: ImageChops.subtract(mask, ImageChops.offset(mask, dx, dy))    # the band `mask` has on that side
    im.paste(PEBBLE[1 + tone], (0, 0), mask)
    im.paste(PEBBLE[0], (0, 0), less(0, 2 - tone))
    im.paste(PEBBLE[2 + tone], (0, 0), less(-2, 0))
    im.paste(PEBBLE[3 + tone], (0, 0), less(0, -3))
    im.paste(PEBBLE[5], (0, 0), less(0, -1))
    edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(3)))
    im.paste(INK, (0, 0), edge)


def bank_rock():
    im, d = canvas(2, 2)                 # 64 x 64; the heap is centred on (32, 32), where the four cells meet
    for pts, tone in (([(19, 22), (25, 18), (31, 20), (32, 27), (25, 30), (19, 28)], 1),
                      ([(31, 19), (39, 17), (45, 21), (45, 28), (37, 30), (32, 27)], 0),
                      ([(17, 29), (23, 28), (27, 34), (25, 41), (18, 39)], 0),
                      ([(38, 29), (45, 28), (48, 34), (45, 41), (39, 39)], 1),
                      ([(20, 41), (26, 37), (32, 40), (32, 46), (24, 47)], 1),
                      ([(32, 40), (39, 38), (45, 41), (43, 47), (34, 47)], 0),
                      ([(25, 27), (33, 23), (40, 27), (41, 35), (34, 41), (27, 39), (23, 33)], 0)):
        pebble(im, pts, tone)
    return im




def mound():
    """Yuishinzan, the hill heaped up in Korakuen: a bell of turf lit from the upper left,
    clipped azaleas and rocks on its slope, and stone steps up the south face to the stone on top."""
    im, d = canvas(5, 4)                 # 160 x 128
    TURF, TURF_HI, TURF_LO, TURF_DK = rgb('83af6f'), rgb('93c297'), rgb('6c8e7f'), rgb('506b6b')
    top, base, cx, half = 20, 122, 80, 77
    span = {}
    for y in range(top, base + 1):
        t = (base - y) / (base - top)                             # 0 at the foot, 1 at the top
        w = half * (0.55 * math.acos(2 * t - 1) / math.pi + 0.45 * (1 - t ** 2) ** 0.5)
        span[y] = (cx - round(w), cx + round(w))
    for y, (x0, x1) in span.items():
        wide = x1 - x0
        for x in range(x0, x1 + 1):
            f = (x - x0) / max(1, wide)
            c = TURF
            if f > 0.72 + ((x + y) % 2) * 0.03:
                c = TURF_LO                                       # the flank turned from the light
            if f > 0.93 or y >= base - 2:
                c = TURF_DK
            elif y >= base - 5 and (x + y) % 2:
                c = TURF_DK if f > 0.72 else TURF_LO              # the foot, dithered into its shade
            d.point((x, y), fill=c)
        for x in range(x0, x0 + 2 + (y < top + 12) * 4):
            d.point((x, y), fill=TURF_HI)                         # the lit rim
    for i in range(110):                                          # tufts: short dashes, staggered
        y = top + 6 + (i * 37) % (base - top - 12)
        x0, x1 = span[y]
        x = x0 + 5 + (i * 53) % max(1, x1 - x0 - 12)
        f = (x - x0) / (x1 - x0)
        d.rectangle([x, y, x + 2, y], fill=TURF_DK if f > 0.72 else TURF_HI if i % 3 == 0 else TURF_LO)

    def rock(x, y, w, h):
        d.rectangle([x + 1, y, x + w - 2, y], fill=rgb('dae2e4'))
        d.rectangle([x, y + 1, x + w - 1, y + h - 1], fill=rgb('a4b0b5'))
        d.rectangle([x, y + 1, x + w * 2 // 3, y + 2], fill=rgb('dae2e4'))
        d.rectangle([x + w - 3, y + 2, x + w - 1, y + h - 1], fill=rgb('848295'))
        d.rectangle([x, y + h - 2, x + w - 1, y + h - 1], fill=rgb('575f79'))
        d.rectangle([x, y + h, x + w, y + h], fill=rgb('506b6b'))

    # the clipped azaleas: ragged clumps, pale green to purple, each on a dark foot in the turf
    shrubs = ((14, 104, 16, 9), (34, 108, 20, 10), (30, 84, 15, 8), (48, 66, 14, 8), (58, 92, 13, 7),
              (60, 44, 12, 7), (100, 58, 14, 8), (104, 84, 16, 9), (122, 104, 18, 9), (100, 108, 15, 8),
              (134, 110, 12, 7))
    for x, y, w, h in shrubs:
        d.rectangle([x + 2, y + h - 1, x + w - 2, y + h], fill=rgb('395050'))
    se.foliage(im, [(x + w // 2, y + h // 2, w // 2, h // 2) for x, y, w, h in shrubs], se.LEAF, 11)
    for x, y, w, h in ((22, 96, 8, 6), (118, 94, 9, 6), (92, 40, 7, 5)):
        rock(x, y, w, h)
    # the steps: slabs up the south face, turning once
    for i, (x, y) in enumerate(((75, 113), (76, 105), (78, 97), (81, 89), (84, 81), (86, 73), (85, 65), (82, 57),
                                (79, 49), (77, 41), (76, 34))):
        w = 10 - i // 3
        d.rectangle([x, y, x + w, y + 2], fill=rgb('dae2e4'))
        d.rectangle([x, y + 3, x + w, y + 3], fill=rgb('a4b0b5'))
        d.rectangle([x + w, y + 1, x + w, y + 3], fill=rgb('848295'))
        d.rectangle([x, y + 4, x + w, y + 4], fill=rgb('506b6b'))
    rock(72, 21, 16, 10)                                          # the stone on top
    hl.outline(im)
    return im


CRANE = ('...................RRR..........',
         '..................WRRRW.........',
         '..................WWKWWYYY......',
         '..................BBBBByyyy.....',
         '...................BBBB.........',
         '...................bBBB.........',
         '...................bBB..........',
         '...................bBB..........',
         '..................bBB...........',
         '..................bBB...........',
         '..................bBB...........',
         '..................bBB...........',
         '.................bBB............',
         '.................bBB............',
         '.................WWw............',
         '................WWWw............',
         '...............WWWWw............',
         '.............WWWWWWw............',
         '...........WWWWWWWWWw...........',
         '.........WWWWWWWWWWWWw..........',
         '.......WWWWWWWWWWWWWWww.........',
         '.....bBWWWWWWWWWWWWWWww.........',
         '....bBBBWWWWWWWWWWWWwww.........',
         '...bBBBBBWWWWWWWWWWwwwg.........',
         '...BBBBBBBWWWWWWWWwwwgg.........',
         '...BBBBBBBBwwwwwwwwggg..........',
         '....BBBBBBBBBwwwwggg............',
         '....BBBBBBBBBgggg...............',
         '.....BBBBBBB.l....l.............',
         '......BBBB...L....L.............',
         '.......BB....L....L.............',
         '.............L....L.............',
         '.............L....L.............',
         '.............L....L.............',
         '.............L....L.............',
         '.............LL...LL............',
         '..............L....L............',
         '..............L....L............',
         '..............L....L............',
         '..............L....L............',
         '..............L....L............',
         '..............L....L............',
         '..............L....L............',
         '............llLL.llLL...........')


def crane():
    im, d = canvas(1, 2)                 # 32 x 64: a red-crowned crane, facing east
    se.ground_shade(d, 17, 55, 9)
    hl.stamp(im, hl.pixmap(CRANE, {
        'R': VERM_LO, 'W': PL, 'w': hl.tone('steel', 5), 'g': hl.tone('steel', 4), 'K': INK, 'B': BOARD,
        'b': BOARD_HI, 'Y': GILT, 'y': GILT_LO, 'L': hl.tone('steel', 3), 'l': hl.tone('steel', 2)}), 0, 13)
    hl.outline(im)
    return im


def momotaro():
    im, d = canvas(2, 3)                 # 64 x 96
    # ---- the plinth: cut stone in running bond, a cap and a foot, a bronze plaque
    stonework(im, 13, 63, 50, 91, 1, ch=7)
    rect(im, 47, 63, 50, 91, ST_LO); rect(im, 13, 63, 13, 91, ST_HI)
    rect(im, 9, 57, 54, 62, ST[0]); rect(im, 9, 57, 54, 57, ST_HI)
    rect(im, 52, 58, 54, 62, ST_LO); rect(im, 9, 62, 54, 62, ST_DK)
    rect(im, 9, 63, 50, 63, ST_JOINT)                             # the cap's shadow
    rect(im, 7, 92, 56, 95, ST[1]); rect(im, 7, 92, 56, 92, ST_HI); rect(im, 53, 93, 56, 95, ST_LO)
    rect(im, 22, 74, 41, 83, BRONZE_DK); rect(im, 23, 75, 40, 82, BRONZE)
    rect(im, 23, 75, 40, 75, BRONZE_HI)
    for y in (77, 80):
        rect(im, 25, y, 38, y, BRONZE_LO)
    rect(im, 12, 53, 51, 56, BRONZE)                              # the bronze base
    # ---- Momotaro, cast in one tone: legs apart, a hand at his brow, looking out for the ogres' island
    B = BRONZE
    se.cast(d, [(28, 38), (25, 52)], 4, B); se.cast(d, [(35, 38), (38, 52)], 4, B)
    for y in range(22, 42):                                       # the jinbaori, flared
        w = 6 + (y - 22) * 5 // 19
        rect(im, 31 - w, y, 32 + w, y, B)
    se.cast(d, [(38, 24), (45, 19), (39, 14)], 3, B)              # an arm up, the hand at his brow
    se.cast(d, [(25, 24), (19, 30), (24, 34)], 3, B)              # the other on his hip
    se.cast(d, [(22, 36), (13, 31)], 2, B)                        # the sword
    se.oval(d, 31, 15, 5, 5, B)                                   # the head, the topknot
    rect(im, 30, 5, 33, 9, B)
    # ---- the pheasant on his shoulder, a long tail down behind
    se.oval(d, 19, 18, 4, 2, B); rect(im, 21, 12, 24, 16, B)
    se.cast(d, [(17, 20), (11, 25), (8, 31)], 2, B)
    # ---- the dog, sitting at his right foot, and the monkey, crouched at his left
    rect(im, 12, 45, 20, 52, B); rect(im, 11, 37, 18, 43, B); rect(im, 8, 40, 11, 43, B)
    rect(im, 11, 35, 12, 36, B); rect(im, 16, 35, 17, 36, B)
    se.cast(d, [(20, 50), (23, 46)], 2, B)
    se.oval(d, 47, 48, 5, 4, B); se.oval(d, 47, 41, 4, 4, B)
    se.cast(d, [(52, 51), (55, 47), (54, 43)], 1, B)
    se.modelled(im, (0, 0, 63, 56), BRONZE, BRONZE_HI, BRONZE_LO, BRONZE_DK)
    # ---- the few points the casting is read by
    rect(im, 29, 15, 34, 18, BRONZE_HI)                           # his face in the light
    rect(im, 30, 16, 30, 16, BRONZE_DK); rect(im, 33, 16, 33, 16, BRONZE_DK)
    rect(im, 26, 12, 36, 12, BRONZE_DK)                           # the headband
    rect(im, 25, 32, 38, 33, BRONZE_LO)                           # his sash
    rect(im, 34, 26, 35, 27, GILT_LO)                             # the peach crest, worn bright
    rect(im, 45, 40, 46, 40, BRONZE_DK); rect(im, 48, 40, 49, 40, BRONZE_DK)
    rect(im, 13, 39, 13, 39, BRONZE_DK); rect(im, 8, 40, 8, 40, BRONZE_DK)
    hl.outline(im)
    return im


POTS = {
    'jar': ('..ddd..', '..hos..', '.hooos.', 'hhoooss', 'hooooss', 'hooooss', 'ooooosd', '.ooosd.', '.ssssd.'),
    'flask': ('.dd..', '.hs..', '.hs..', '.hos.', 'hooss', 'hooss', 'hooos', 'ooosd', '.ssd.'),
    'bowl': ('dhhhhhsd', 'hooooosd', '.ooossd.', '..ssdd..'),
    'cup': ('hhos', 'hoss', 'hoss', 'ooss', '.sd.'),
}
BIZEN = {'h': rgb('ce6a42'), 'o': rgb('aa4d31'), 's': rgb('904a37'), 'd': rgb('5a3827')}


def pot(im, x, y, kind):
    """A piece of Bizen ware standing on (x, y), its foot's left end: unglazed
    red-brown, lit on the west, a scorch down the east."""
    pic = hl.pixmap(POTS[kind], BIZEN)
    hl.stamp(im, pic, x, y - pic.height + 1)


def bizen_stall():
    im, d = canvas(3, 3)                 # 96 x 96: open to the south, the potter's wares on two shelves and the counter
    se.ground_shade(d, 48, 89, 45)
    CL, CL_HI, CL_LO = rgb('314b8e'), rgb('425faa'), rgb('172459')     # the awning's indigo
    for x0 in (5, 86):                                            # the posts
        rect(im, x0, 30, x0 + 4, 93, PALE)
        rect(im, x0, 30, x0, 93, PALE_HI); rect(im, x0 + 3, 30, x0 + 4, 93, PALE_LO)
    rect(im, 10, 34, 85, 62, PALE_DK)                             # the back of the stall, in shade
    for x in range(16, 85, 9):
        rect(im, x, 34, x, 62, TB_LO)
    rect(im, 10, 34, 85, 37, TB_LO)                               # the awning's shadow on it
    for y in (46, 60):                                            # two shelves
        rect(im, 10, y, 85, y + 2, PALE); rect(im, 10, y, 85, y, PALE_HI); rect(im, 10, y + 2, 85, y + 2, PALE_LO)
    for x, kind in ((13, 'jar'), (25, 'flask'), (33, 'flask'), (42, 'jar'), (54, 'cup'), (61, 'cup'),
                    (68, 'jar'), (79, 'flask')):
        pot(im, x, 45, kind)
    for x, kind in ((12, 'bowl'), (24, 'cup'), (31, 'jar'), (43, 'bowl'), (55, 'flask'), (63, 'jar'), (75, 'bowl')):
        pot(im, x, 59, kind)
    rect(im, 3, 63, 92, 68, PALE); rect(im, 3, 63, 92, 63, PALE_HI)                   # the counter
    rect(im, 3, 68, 92, 68, PALE_LO)
    rect(im, 5, 69, 90, 93, PALE_LO); rect(im, 5, 69, 90, 70, PALE_DK)
    for x in range(14, 90, 10):
        rect(im, x, 71, x, 93, PALE_DK); rect(im, x + 1, 71, x + 1, 93, PALE)
    rect(im, 5, 92, 90, 93, PALE_DK)
    for x, kind in ((8, 'flask'), (17, 'bowl'), (30, 'jar'), (42, 'cup'), (49, 'cup'), (57, 'bowl'),
                    (70, 'jar'), (82, 'flask')):
        pot(im, x, 62, kind)
    rect(im, 34, 75, 61, 87, PALE_DK); rect(im, 35, 76, 60, 86, PL_LO)     # the price board
    rect(im, 35, 76, 60, 76, PL)
    for y in (79, 82, 85):
        rect(im, 37, y, 58 - (y % 2) * 6, y, TB_LO)
    # the awning, its roof: indigo cloth, pale stripes, lit along the pole, a darker hem, a scalloped edge
    for y in range(8, 31):
        w = 41 + (y - 8) * 6 // 22
        for x in range(48 - w, 48 + w):
            stripe = (x - 48) % 16 in (0, 1, 2, 3)
            lit, low = y < 11, y > 26
            c = (PL if lit else PL_SH if low else PL_LO) if stripe else (CL_HI if lit else CL_LO if low else CL)
            rect(im, x, y, x, y, c)
        rect(im, 48 - w, y, 48 - w, y, CL_HI if y < 27 else CL); rect(im, 47 + w, y, 47 + w, y, CL_LO)
    rect(im, 6, 6, 89, 7, PALE); rect(im, 6, 6, 89, 6, PALE_HI)  # its pole
    rect(im, 89, 6, 89, 7, PALE_LO)
    for x in range(1, 94, 8):                                     # the scalloped hem, stepped
        for i, (a, b) in enumerate(((0, 7), (1, 6), (2, 5))):
            rect(im, x + a, 31 + i, x + b, 31 + i, CL_LO)
    hl.outline(im)
    return im


# ---------------------------------------------------------------- Nara
# Todaiji's timber is the castles' (ka.C_TB*); its platform the pale granite of the steps
GR, GR_HI, GR_LO = rgb('a4b0b5'), rgb('dae2e4'), rgb('848295')
DEER, DEER_LO, DEER_DK, DEER_HI = rgb('aa775f'), rgb('7f513b'), rgb('4d3326'), rgb('bb8971')
DEER_PALE, DEER_SPOT, DEER_HOOF = rgb('e4cecc'), rgb('be9e8c'), rgb('827265')
CRACKER, CRACKER_HI, CRACKER_LO = rgb('e3c587'), rgb('fafcfd'), rgb('c6aa71')


def shibi(im, x, y, sx):
    """One of the two dim-gold horns on the hall's ridge (shibi), standing on (x, y)
    and curling outwards (`sx` -1 west, 1 east): stepped rows."""
    for i in range(16):
        w = 4 - i // 5
        c = x + sx * (i * i // 40)
        rect(im, c - w, y - i, c + w, y - i, GILT)
        rect(im, c - w, y - i, c - w, y - i, GILT_HI if i in (6, 7) else GILT)
        rect(im, c + w, y - i, c + w, y - i, GILT_LO)
    for i in range(3, 14, 4):                                     # the scales down its face
        rect(im, x + sx * (i * i // 40), y - i, x + sx * (i * i // 40), y - i, GILT_LO)


def daibutsuden():
    im, d = canvas(12, 8)                # 384 x 256: the hall fills its footprint, nothing above it
    cx = 192
    # ---- the stone platform it stands on, and the steps up to the middle doors
    rect(im, 2, 232, 381, 254, GR)
    for y in range(232, 255):
        r = (y - 232) % 6
        if r == 0:
            rect(im, 2, y, 381, y, GR_HI)
        elif r == 5:
            rect(im, 2, y, 381, y, GR_LO)
        else:
            for x in range(2 + ((y - 232) // 6 % 2) * 12, 382, 24):
                rect(im, x, y, x, y, GR_LO)
    rect(im, 374, 233, 381, 254, GR_LO)
    for i, y in enumerate(range(234, 254, 4)):                    # the steps
        rect(im, cx - 26, y, cx + 25, y + 3, GR)
        rect(im, cx - 26, y, cx + 25, y, GR_HI); rect(im, cx - 26, y + 3, cx + 25, y + 3, GR_LO)
        rect(im, cx + 23, y + 1, cx + 25, y + 2, GR_LO)
    # ---- the lower storey: eleven bays of white plaster between dark posts
    x0, x1, wy0, wy1 = 14, 369, 168, 231
    bays = 11
    edges = [x0 + (x1 - x0) * i // bays for i in range(bays + 1)]
    for i in range(bays):
        a, b = edges[i] + 3, edges[i + 1] - 3
        ka.plaster(im, a, wy0 + 4, b, wy1, east=3)
        rect(im, a, wy1 - 6, b, wy1, PL_LO)
        if i in (4, 5, 6):                                        # the doors: dark, a dim-gold point far inside
            rect(im, a + 2, wy0 + 10, b - 2, wy1, DARK)
            rect(im, a + 2, wy0 + 10, b - 2, wy0 + 11, DARK_LO)
            for gx in (a + 3, b - 5):                             # the two leaves, folded back
                rect(im, gx, wy0 + 12, gx + 2, wy1, TB_LO)
                rect(im, gx, wy0 + 12, gx, wy1, TB)
            rect(im, (a + b) // 2, wy0 + 30, (a + b) // 2, wy0 + 30, GILT)
            rect(im, (a + b) // 2 + 1, wy0 + 30, (a + b) // 2 + 1, wy0 + 31, GILT_LO)
        elif i in (1, 3, 7, 9):
            ka.musha(im, a + 5, wy0 + 14, b - 5, wy0 + 30)
    for x in edges:                                               # the posts
        rect(im, x - 3, wy0, x + 3, wy1, TB)
        rect(im, x - 3, wy0, x - 2, wy1, TB_HI); rect(im, x + 2, wy0, x + 3, wy1, TB_LO)
    rect(im, x0 - 3, wy0, x1 + 3, wy0 + 3, TB)                    # the tie beam
    rect(im, x0 - 3, wy0 + 3, x1 + 3, wy0 + 3, TB_DK)
    # ---- the bracket sets under the eave, in its shade
    rect(im, 8, 160, 375, 167, TB_DK)
    for x in range(10, 372, 8):
        rect(im, x, 162, x + 4, 166, TB_LO); rect(im, x, 162, x + 4, 162, TB)
    # ---- the lower roof, a skirt all round the hall
    ka.lead_hip(im, 4, 379, 116, 157, 56, 6, False, NARA)
    # ---- the upper storey: a short band of plaster and barred windows between posts
    ux0, ux1, uy0, uy1 = 70, 313, 80, 115
    white(im, ux0, uy0, ux1, uy1, east=5)
    for x in range(ux0 + 6, ux1 - 20, 27):
        ka.musha(im, x + 2, uy0 + 9, x + 14, uy0 + 20)
    for x in range(ux0, ux1 + 1, 27):
        rect(im, x - 2, uy0, x + 2, uy1, TB)
        rect(im, x - 2, uy0, x - 2, uy1, TB_HI); rect(im, x + 2, uy0, x + 2, uy1, TB_LO)
    rect(im, ux0, uy0, ux1, uy0 + 3, TB_DK)                       # the upper eave's brackets, in shade
    # ---- the curved gable over the middle doors (kara-hafu), and the window under it the Buddha looks out of
    cusp(im, cx, 136, 26, 46, NARA)
    ka.musha(im, cx - 16, 149, cx + 15, 157)
    # ---- the upper roof: hipped, the ridge long and straight, the two gold horns
    ka.lead_hip(im, 36, 347, 34, 75, 60, 10, True, NARA)
    shibi(im, 93, 28, -1); shibi(im, 290, 28, 1)
    hl.outline(im)
    return im


def nandaimon():
    im, d = canvas(6, 4)                 # 192 x 128; the gateway is columns 2-3 (x 64-127), open below the roof
    # ---- the bays either side: bare timber posts, a dark bay where a guardian stands
    for bx0, bx1 in ((6, 62), (130, 186)):
        rect(im, bx0, 64, bx1, 124, DARK)
        rect(im, bx0, 64, bx1, 66, DARK_LO)
        for gx in ((bx0 + (bx0 + bx1) // 2) // 2, ((bx0 + bx1) // 2 + bx1) // 2):
            rect(im, gx - 4, 84, gx + 4, 118, ka.C_SOFFIT)       # the guardians, darker in the dark
            rect(im, gx - 3, 76, gx + 3, 83, ka.C_SOFFIT); rect(im, gx - 6, 88, gx + 6, 92, ka.C_SOFFIT)
            rect(im, gx - 2, 79, gx - 2, 79, GILT); rect(im, gx + 2, 79, gx + 2, 79, GILT_LO)
        for x in (bx0, (bx0 + bx1) // 2, bx1):
            rect(im, x - 3, 64, x + 3, 126, TB)
            rect(im, x - 3, 64, x - 2, 126, TB_HI); rect(im, x + 2, 64, x + 3, 126, TB_LO)
        rect(im, bx0 - 2, 108, bx1 + 2, 111, TB)                  # the low rail before them
        rect(im, bx0 - 2, 108, bx1 + 2, 108, TB_HI); rect(im, bx0 - 2, 111, bx1 + 2, 111, TB_DK)
        rect(im, bx0 - 4, 122, bx1 + 4, 126, GR); rect(im, bx0 - 4, 122, bx1 + 4, 122, GR_HI)
        rect(im, bx0 - 4, 126, bx1 + 4, 126, GR_LO)
    for x in (66, 125):                                           # the gateway's own posts
        rect(im, x - 3, 60, x + 3, 126, TB)
        rect(im, x - 3, 60, x - 2, 126, TB_HI); rect(im, x + 2, 60, x + 3, 126, TB_LO)
        rect(im, x - 4, 121, x + 4, 126, GR); rect(im, x - 4, 121, x + 4, 121, GR_HI)
    # ---- the bracket sets and the beam the lower roof sits on, in its shade
    rect(im, 2, 56, 189, 63, TB_DK)
    for x in range(4, 188, 7):
        rect(im, x, 58, x + 3, 61, TB_LO); rect(im, x, 58, x + 3, 58, TB)
    rect(im, 63, 62, 128, 63, TB_LO)
    # ---- two tiers of roof seen from above: the lower a skirt, the upper over a short storey of timber
    ka.lead_hip(im, 1, 190, 44, 52, 16, 4, False, NARA)
    rect(im, 30, 26, 161, 43, TB_DK)
    for x in range(30, 162, 9):
        rect(im, x, 29, x + 4, 42, TB_LO); rect(im, x, 29, x, 42, TB)
    rect(im, 30, 26, 161, 28, ka.C_SOFFIT)
    ka.lead_hip(im, 14, 177, 12, 22, 22, 6, True, NARA)
    hl.outline(im)
    return im


def kasuga_torii():
    im, d = canvas(4, 4)                 # 128 x 128; the posts on columns 0 and 3, nothing below the top row between
    for x0 in (12, 104):                                          # the posts, a black foot each
        rect(im, x0, 14, x0 + 11, 126, VERM)
        rect(im, x0, 14, x0 + 1, 126, VERM_HI); rect(im, x0 + 9, 14, x0 + 11, 126, VERM_LO)
        rect(im, x0, 28, x0 + 11, 28, VERM_DK)                    # the tie beam's shadow
        rect(im, x0 - 1, 112, x0 + 12, 126, BOARD)
        rect(im, x0 - 1, 112, x0 + 12, 112, BOARD_HI); rect(im, x0 - 1, 113, x0, 126, BOARD_HI)
        rect(im, x0 + 10, 113, x0 + 12, 126, BOARD_LO)
    # the tie beam (nuki), through both posts and out past them
    rect(im, 4, 22, 123, 27, VERM); rect(im, 4, 22, 123, 22, VERM_HI)
    rect(im, 4, 26, 123, 27, VERM_LO); rect(im, 121, 23, 123, 27, VERM_DK)
    rect(im, 60, 14, 67, 21, VERM)                                # the strut between the beams
    rect(im, 60, 14, 61, 21, VERM_HI); rect(im, 65, 14, 67, 21, VERM_LO)
    # the top lintel: vermilion under a black cap, its ends swept up
    rect(im, 2, 10, 125, 13, VERM); rect(im, 2, 13, 125, 13, VERM_DK)
    rect(im, 2, 10, 125, 10, VERM_LO)                             # the cap's shadow
    rect(im, 1, 6, 126, 9, BOARD)
    rect(im, 1, 6, 126, 6, BOARD_HI); rect(im, 1, 9, 126, 9, BOARD_LO)
    for i, n in enumerate((9, 6, 3, 1)):                          # the swept-up ends, a step a row
        rect(im, 1, 5 - i, n, 5 - i, BOARD_HI if i else BOARD)
        rect(im, 126 - n + 1, 5 - i, 126, 5 - i, BOARD)
    hl.outline(im)
    return im


DEER_BOW = ('................................',
            '............HHHHHHHHHHHHH.......',
            '..........HHDDDDSDDDDSDDDDPPP...',
            '.........HDDDDDDDDSDDDDDDDDPPL..',
            '.........DDDDSDDDDDDDDDSDDDDPL..',
            '........HDDDDDDDDDDDDDDDDDDDDL..',
            '.......HDDDDDDDDDDDDDDDDDDDDDL..',
            '......HDDDLLDDDDDDDDDDDDDDDDLL..',
            '.....HDDDL..LLLLLLLLLLLLLLLLL...',
            '....HDDDL...LL.LL......LL.LL....',
            '...HDDDL....LL.LL......LL.LL....',
            '..HDDDDL....LL.LK......LL.LK....',
            '..DKDDL.....LL.LK......LL.LK....',
            '..DDDDL.....LL.LK......LL.LK....',
            '.KDDDL......LL.LK......LL.LK....',
            '..PPP.......LL.LK......LL.LK....',
            '............LL.LK......LL.LK....',
            '............LL.LK......LL.LK....',
            '............FF.FF......FF.FF....')


def deer_bow():
    im, d = canvas(1, 1)                 # 32 x 32: a standing deer facing west, its head down in a bow
    se.ground_shade(d, 20, 25, 11)
    hl.stamp(im, hl.pixmap(DEER_BOW, {'D': DEER, 'L': DEER_LO, 'K': DEER_DK, 'H': DEER_HI, 'P': DEER_PALE,
                                      'S': DEER_SPOT, 'F': DEER_HOOF}), 0, 10)
    hl.outline(im)
    return im


def senbei_stall():
    im, d = canvas(2, 2)                 # 64 x 64: a handcart of deer crackers under a red parasol
    se.ground_shade(d, 32, 56, 28)
    rect(im, 8, 36, 55, 52, PALE)                                 # the cart
    rect(im, 8, 36, 55, 36, PALE_HI); rect(im, 8, 50, 55, 52, PALE_LO); rect(im, 53, 37, 55, 52, PALE_LO)
    for x in range(14, 55, 8):
        rect(im, x, 38, x, 49, PALE_LO)
    for x in (13, 50):                                            # its wheels
        for dy, hw in enumerate(se.disc(5)):
            rect(im, x - hw, 49 + dy, x + hw, 49 + dy, BOARD)
        rect(im, x - 4, 50, x - 2, 50, BOARD_HI)
        rect(im, x - 1, 53, x + 1, 55, PALE_LO); rect(im, x - 1, 53, x - 1, 53, PALE)
    for i, x in enumerate((11, 21, 31, 41)):                      # stacks of crackers, each tied with a paper band
        h = 10 - (i % 2) * 2
        for j in range(h):
            y = 35 - j
            rect(im, x, y, x + 8, y, CRACKER_HI if j == h - 1 else (CRACKER if j % 2 else CRACKER_LO))
        rect(im, x, 35 - h, x + 8, 35 - h, CRACKER)
        rect(im, x, 35 - h // 2 - 1, x + 8, 35 - h // 2 + 1, PL)
        rect(im, x + 8, 35 - h // 2 - 1, x + 8, 35 - h // 2 + 1, PL_LO)
        rect(im, x + 4, 35 - h // 2, x + 4, 35 - h // 2, VERM_LO)
    rect(im, 32, 4, 33, 36, BOARD)                                # the parasol's pole
    for y in range(4, 18):                                        # the parasol, red, ribbed
        w = (y - 3) * 30 // 14
        for x in range(32 - w, 34 + w):
            c = VERM_HI if x < 33 - w // 3 else VERM_LO if x > 32 + w // 3 else VERM
            if w and (x - 33) * 14 % (w * 3 + 1) == 0 and y > 5:
                c = VERM_DK                                       # the ribs, a whole step a row
            rect(im, x, y, x, y, c)
    rect(im, 2, 18, 63, 18, VERM_DK)
    rect(im, 31, 1, 34, 3, BOARD); rect(im, 31, 1, 31, 3, BOARD_HI)
    hl.outline(im)
    return im


def nara_lantern():
    im, d = canvas(1, 2)                 # 32 x 64: a tall stone lantern of the Kasuga approach, moss on it
    rect(im, 7, 57, 24, 62, GR); rect(im, 7, 57, 24, 57, GR_HI); rect(im, 21, 58, 24, 62, GR_LO)    # the foot
    rect(im, 12, 34, 19, 56, GR); rect(im, 12, 34, 13, 56, GR_HI); rect(im, 18, 34, 19, 56, GR_LO)    # the shaft
    for y in (40, 50):                                            # its collars
        rect(im, 11, y, 20, y + 1, GR); rect(im, 11, y, 20, y, GR_HI); rect(im, 19, y, 20, y + 1, GR_LO)
        rect(im, 12, y + 2, 19, y + 2, ST_DK)
    rect(im, 8, 30, 23, 33, GR); rect(im, 8, 30, 23, 30, GR_HI); rect(im, 8, 33, 23, 33, GR_LO)     # the platform
    rect(im, 20, 31, 23, 32, GR_LO)
    rect(im, 10, 19, 21, 29, GR); rect(im, 10, 19, 10, 29, GR_HI); rect(im, 19, 19, 21, 29, GR_LO)   # the light box
    rect(im, 12, 21, 18, 28, DARK); rect(im, 12, 21, 18, 21, DARK_LO)                               # unlit
    rect(im, 15, 21, 15, 28, GR_LO)
    for i, (a, b) in enumerate(((11, 20), (9, 22), (7, 24), (5, 26), (3, 28), (2, 29))):     # the cap, stepped
        y = 12 + i
        rect(im, a, y, b, y, GR)
        rect(im, a, y, a + 2, y, GR_HI); rect(im, (a + b) // 2 + 2, y, b, y, GR_LO)
    rect(im, 2, 18, 29, 18, ST_DK)
    rect(im, 1, 16, 1, 17, GR_HI); rect(im, 30, 16, 30, 17, GR_LO)                                  # its corners curled up
    rect(im, 14, 7, 17, 11, GR); rect(im, 14, 7, 14, 11, GR_HI); rect(im, 17, 8, 17, 11, GR_LO)    # the jewel
    rect(im, 15, 4, 16, 6, GR); rect(im, 15, 4, 15, 4, GR_HI)
    for x, y, c in ((6, 15, MOSS), (8, 14, MOSS_HI), (10, 13, MOSS), (20, 13, MOSS_LO), (23, 15, MOSS_LO),
                    (8, 56, MOSS), (11, 55, MOSS_HI), (12, 45, MOSS), (18, 52, MOSS_LO), (9, 30, MOSS_HI),
                    (11, 31, MOSS)):
        rect(im, x, y, x + 1, y, c)
        rect(im, x, y + 1, x, y + 1, MOSS_LO)
    hl.outline(im)
    return im


SPRITES = {      # key: (builder, scale, tileNames label)
    'himeji-keep_0_0': (keep, 2, 'himeji-keep'),
    'himeji-turret_0_0': (turret, 2, 'himeji-turret'),
    'himeji-gate_0_0': (gate, 2, 'himeji-gate'),
    'himeji-bridge_0_0': (bridge, 2, 'himeji-bridge'),
    'himeji-kokoen-gate_0_0': (kokoen_gate, 2, 'himeji-kokoen-gate'),
    'himeji-wall_0_0': (wall, 2, 'himeji-wall'),
    'himeji-kokoen-wall-v_0_0': (lambda: kokoen_wall_v('v'), 2, 'himeji-kokoen-wall-v'),
    'himeji-kokoen-wall-v-top_0_0': (lambda: kokoen_wall_v('top'), 2, 'himeji-kokoen-wall-v-top'),
    'himeji-kokoen-wall-v-end_0_0': (lambda: kokoen_wall_v('end'), 2, 'himeji-kokoen-wall-v-end'),
    'kansai-fingerpost_0_0': (fingerpost, 2, 'kansai-fingerpost'),
    'okayama-keep_0_0': (crow_keep, 2, 'okayama-keep'),
    'okayama-bridge_0_0': (tsukimi_bridge, 2, 'okayama-bridge'),
    'okayama-landing_0_0': (landing, 2, 'okayama-landing'),
    'okayama-landing-steps_0_0': (landing_steps, 2, 'okayama-landing-steps'),
    'okayama-bank-rock_0_0': (bank_rock, 2, 'okayama-bank-rock'),
    'okayama-crane_0_0': (crane, 2, 'okayama-crane'),
    'okayama-momotaro_0_0': (momotaro, 2, 'okayama-momotaro'),
    'okayama-bizen-stall_0_0': (bizen_stall, 2, 'okayama-bizen-stall'),
    'okayama-mound_0_0': (mound, 2, 'okayama-mound'),
    'okayama-fingerpost_0_0': (fingerpost, 2, 'okayama-fingerpost'),
    'nara-daibutsuden_0_0': (daibutsuden, 2, 'nara-daibutsuden'),
    'nara-nandaimon_0_0': (nandaimon, 2, 'nara-nandaimon'),
    'nara-kasuga-torii_0_0': (kasuga_torii, 2, 'nara-kasuga-torii'),
    'nara-deer-bow_0_0': (deer_bow, 2, 'nara-deer-bow'),
    'nara-senbei-stall_0_0': (senbei_stall, 2, 'nara-senbei-stall'),
    'nara-stone-lantern_0_0': (nara_lantern, 2, 'nara-stone-lantern'),
    'nara-fingerpost_0_0': (fingerpost, 2, 'nara-fingerpost'),
}

# Flat decks you walk ON: Non-Collidables with a depth nudge that puts them over
# the Water layer and under everyone standing on them (the asahikawa-bridge
# recipe, see generate_hokkaido.FLAT).
FLAT = {'himeji-bridge_0_0': -200, 'okayama-bridge_0_0': -200, 'okayama-bank-rock_0_0': -200,
        'okayama-landing_0_0': -200, 'okayama-landing-steps_0_0': -200}
# Worth looking up at (config game.lookUp.sprites: family -> 0 for a one-sprite landmark)
LOOK_UP = {'himeji-keep': 0, 'okayama-keep': 0, 'nara-daibutsuden': 0}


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
        if key in FLAT:
            cfg['spriteMetadata'][key]['depthBias'] = FLAT[key]
        cfg.setdefault('tileNames', {})[key] = label
    cfg['game'].setdefault('lookUp', {}).setdefault('sprites', {}).update(LOOK_UP)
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
