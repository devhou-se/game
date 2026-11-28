# Fukuoka station front and Christmas market in the house look (#353)

Part 1 of 2 of #306, for #291. Sibling tickets redraw other functions of the same file (#348, #349, #351,
#354, #356, #358, #360); #318, #350, #352 and #361 have landed.

## Context

`gamev2/tools/generate_fukuoka_town_art.py` draws six sprites for the station forecourt in colours that are
not in the GuttyKreum sheets (16 to 62 off-pack colours each), with lit yellow windows and bulbs (`fff2b0`,
`ffd24a`, `ffd84a`), `ffffff`, an ink outline (`0a1627`) and `ellipse`/`polygon`/`line` calls:

| key | cells | function |
|---|---|---|
| `fukuoka-hakata-station_0_0` | 9x6 | `hakata_station()` |
| `fukuoka-xmas-hut-wine_0_0`, `-wurst_0_0`, `-gifts_0_0` | 3x3 | `hut(kind)` |
| `fukuoka-xmas-tree_0_0` | 3x5 | `xmas_tree()` |
| `fukuoka-illumination-arch_0_0` | 3x3 | `illumination_arch()` |

The ticket asks for them in the house look (`gamev2/docs/generators-and-checks.md`, "House look:
GuttyKreum"), keeping the station's charcoal tile and its illumination curtain. Keys, sizes, anchors, door,
solid and walk cells do not change. (The ticket says seven sprites; it lists these six keys.)

Facts the implementer needs:

- **This design is written against `origin/master` at `1bfac631`.** The branch was cut at `553def0c`, where
  the tool has no `house_look` imports and is not in `check_generators.py`. If
  `git merge-base --is-ancestor origin/master HEAD` fails, run `git merge origin/master` first (locally, on this
  branch). Line numbers below are master's.
- **None of the six is placed anywhere**: no room, `.tmj`, prefab, `config.json` entry or test names them.
  Only the tool's preview (`--scenes`, `fukuoka_art_station.png` and `_night.png`) shows them. So the
  ticket's forecourt render at `?tod=night` has no room to render: the tool's scene, day and night, stands
  in. Nothing a player sees changes; no map, config or world-map file changes. Rooms touched: none.
- `check_generators.py` runs this tool and compares pixels. The tool still re-saves every PNG it draws, so a
  run touches about 65 files whose pixels are the same (#379, open): commit only the six that changed.
- Before: `/work/media/353-before-sprites.png`, `353-before-station-scene.png`,
  `353-before-station-scene-night.png`. A prototype of this design (the code below, spliced into a scratch
  copy of master's tool): `353-prototype-sprites.png`, `353-prototype-station-scene.png`,
  `353-prototype-station-scene-night.png`.

## Approach

Replace the function bodies with the code under "Changes". It was run in a scratch copy of master: the tool
changes the pixels of exactly these six PNGs, `check_generators.py` and the test described below pass, every
opaque pixel is a pack colour except the station's kept charcoal, and the sprites use 39 (station), 23, 24,
26 (huts), 23 (tree) and 16 (arch) colours, none over 20% of its sprite.

- **Station**: `tile_wall()` and `CH`, `CH_HI`, `CH_LO`, `CH_DK` are used as they are (the ticket keeps the
  charcoal skin; `dept_store()` and `office_block()` call them too until #351). Everything else turns to pack
  colours: the fins' lamplight and floor strings and the clock's ring in the gold ramp (`86624f` to
  `f3d890`), the name in `f3d890`, the roof garden as `foliage()` clumps (`LEAF`, and two turned ramps), the
  shrine's copper roof seen from above, steel parapet and footing. The canopy stays a glass roof seen from
  above and in front, in the blue ramp with a slanted glare. Under it the shop windows and the three door
  pairs are `pane()` dark glass (`2c2d51`, glare `4b6396`); each window has a `c6a663` lamp strip and its
  goods drawn over the glass; the door header is `c6a663`. The illumination curtain keeps its geometry
  (strings every 2 px, swags between columns, short over the doors) in `fafcfd`, `c6a663`, `f3d890`.
- **Huts**: the roof is seen from above and in front, gable to the street: two shingled slopes off a ridge
  that runs front to back, the west slope lit, the east in shade, in the red, green or blue ramp. The
  serving window is the hut's "dark glass window": a `pane()` with the keeper and the goods drawn over it and
  a `c6a663` lamp row at its head. Fir garland and the string of lights under the verge stay.
- **Tree**: `foliage()` clumps in `NEEDLE`, in rows that draw in tier by tier; bead garlands and fairy
  lights in `c6a663`/`f3d890`, painted only onto foliage.
- **Arch**: `foliage()` clumps up both legs and round the bow, the wound string and scattered bulbs painted
  only onto fir, the middle cell left clear to the ground. The bow at the crown is dropped (the star is there).
- **Finish**, all six: stars are hand-set pixmaps stamped before the outline; `outline(im, NAVY)`; then
  `2a3151` at alpha 90 on the paving, painted only into clear pixels.
- **Rectangles, points and pixel access only** in the new code: no `ellipse`, `polygon`, `arc`, `line`,
  `star()`, `glass_door()`, `bulbs()`, `footing()`, `person()`, `bar()`, `grounded()`. `math.sin`/`cos` with
  `round()` stays where the old code had it (the sags, the arch).
- **Names local to this section**, prefixed `X_`/`x_` (the market, shared by both) and `ST_` (the station),
  so siblings do not conflict. No shared helper with another caller, file-level import or file-level colour
  is edited. Helpers whose only callers are these functions are rewritten or deleted (below).

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

1. Delete `XMAS_BULBS` (line 196) and `garland()` (lines 200 to 214): after step 2 nothing uses them. First
   `grep -n "garland(\|XMAS_BULBS" tools/generate_fukuoka_town_art.py`; if a sibling that landed meanwhile
   uses either, leave both.
2. Replace everything from `def clock(d, cx, cy, r):` to `illumination_arch()`'s `return im` (lines 278 to
   697: `clock`, `roof_garden` (already uncalled), `shop_goods`, `louvre_skin`, `garden_tree`,
   `hakata_station`, `hut`, `xmas_tree`, `illumination_arch`) with the block below. `tile_wall()` above it
   and `bowl()` below it stay.

```python
from generate_sendai_art import pane, NEEDLE, LEAF                  # noqa: E402  (dark glass and its glare; fir; a tree)

# The station front and the Christmas market (#353): the pack's colours only, the station's charcoal tile apart.
X_SHADE = rgb('2a3151', 90)                                       # a shadow on the paving
X_GOLD_DK, X_GOLD_LO, X_LAMP, X_LAMP_HI = (tone('gold', i) for i in range(4))      # 86624f a7843b c6a663 f3d890
X_WHITE, X_PAPER, X_PAPER_LO = rgb('fafcfd'), rgb('e4cecc'), rgb('be9e8c')
X_STEEL = [tone('steel', i) for i in range(6)]                    # 2a2636 47485d 575f79 848295 a4b0b5 dae2e4
X_REDS = [tone('red', i) for i in range(4)]                       # 8a3a22 aa4d31 d16b56 e78d7b
X_GREENS = [tone('green', i) for i in range(5)]                   # 2e4040 395050 506b6b 6c8e7f 93c297
X_BLUES = [tone('blue', i) for i in range(6)]                     # 172459 314b8e 425faa 5a86de 7db9fa bbe9ff
X_TIMBER, X_TIMBER_HI, X_TIMBER_LO, X_TIMBER_DK = rgb('bb8971'), rgb('d7af9e'), rgb('aa775f'), rgb('7f513b')
X_BARK, X_BARK_LO = rgb('7f513b'), rgb('594b45')
X_SKIN, X_HAIR, X_PINK = rgb('d7b6ab'), rgb('1b1e2a'), rgb('ff9b92')
X_BULBS = (X_LAMP_HI, X_REDS[2], X_LAMP_HI, X_LAMP)                 # a string of lights

X_STAR = {'big': ['......o......', '......o......', '.....oHo.....', '.....HHo.....', 'oooooHHooooo.', '.oHHHHHHooL..',
                  '..oHHHooooL..', '...oHoooLL...', '...oooooLL...', '..oooLLoooL..', '..ooL...LoL..', '.oL.......LL.',
                  '.L.........L.'],
          'mid': ['....o....', '....o....', '...oHo...', 'oooHHoooL', '.oHHooLL.', '..oooLL..', '..ooLoL..', '.oL...LL.',
                  '.L.....L.'],
          'small': ['...o...', '...H...', 'ooHHooL', '.oHoLL.', '..ooL..', '.oL.LL.', '.L...L.']}


def x_star(im, cx, cy, size):
    """A hand-set gold star, its centre at (cx, cy): lit on the upper left."""
    pic = hl.pixmap(X_STAR[size], {'o': X_LAMP, 'H': X_LAMP_HI, 'L': X_GOLD_LO})
    hl.stamp(im, pic, cx - pic.width // 2, cy - pic.height // 2)


def x_shadow(px, x0, x1, y0, insets):
    """The piece's shadow on the paving, a row per inset, only where nothing is drawn."""
    for y, inset in enumerate(insets, y0):
        for x in range(x0 + inset, x1 - inset + 1):
            if not px[x, y][3]:
                px[x, y] = X_SHADE


def x_slant(d, x0, y0, x1, y1, w, c):
    """A slanted stroke, a point at a time."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for n in range(steps + 1):
        x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
        d.rectangle([x, y, x + w - 1, y], fill=c)


def x_bauble(d, x, y, ramp):
    """A 5px glass ball: (lit, base, shade)."""
    d.rectangle([x - 1, y - 2, x + 1, y + 2], fill=ramp[1]); d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=ramp[1])
    d.rectangle([x + 1, y + 1, x + 2, y + 1], fill=ramp[2]); d.rectangle([x, y + 2, x + 1, y + 2], fill=ramp[2])
    d.point((x - 1, y - 1), fill=ramp[0])


X_BALLS = ((X_REDS[3], X_REDS[2], X_REDS[1]), (X_BLUES[4], X_BLUES[3], X_BLUES[2]), (X_LAMP_HI, X_LAMP, X_GOLD_LO),
           (X_WHITE, X_PAPER, X_PAPER_LO), (X_WHITE, X_PINK, X_REDS[3]))


def x_bow(d, x, y):
    """A red bow, 11 x 7, its knot at (x, y)."""
    d.rectangle([x - 5, y - 2, x - 2, y + 2], fill=X_REDS[2]); d.rectangle([x - 5, y - 2, x - 2, y - 2], fill=X_REDS[3])
    d.rectangle([x + 2, y - 2, x + 5, y + 2], fill=X_REDS[1]); d.rectangle([x + 2, y + 2, x + 5, y + 2], fill=X_REDS[0])
    d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=X_REDS[2])
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=X_REDS[3]); d.point((x + 1, y + 1), fill=X_REDS[1])
    d.rectangle([x - 2, y + 2, x - 2, y + 4], fill=X_REDS[1]); d.rectangle([x + 2, y + 2, x + 2, y + 4], fill=X_REDS[0])


def x_garland(d, x0, x1, y, depth=3, seed=0):
    """A swag of fir along an eave: ragged, lit along its top, lights in it, a red bow where it is tied."""
    for x in range(x0, x1 + 1):
        t = (x - x0) % 16
        sag = round(depth * math.sin(math.pi * t / 16))
        for k in range(3):
            c = X_GREENS[4] if k == 0 and h3(x, k, seed) < 110 else (X_GREENS[1] if k == 2 else X_GREENS[3 if k == 0 else 2])
            d.point((x, y + sag + k), fill=c)
        if h3(x, 3, seed) < 60:
            d.point((x, y + sag + 3), fill=X_GREENS[1])
        if (x - x0) % 4 == 1:
            d.point((x, y + sag + 1), fill=X_BULBS[((x - x0) // 4) % 4])
    for x in range(x0, x1 + 1, 16):
        d.rectangle([x - 1, y, x + 1, y + 2], fill=X_REDS[2]); d.point((x - 1, y), fill=X_REDS[3])
        d.point((x + 1, y + 2), fill=X_REDS[1])


def x_keeper(d, x, y, coat, hat, trim=None):
    """A keeper behind the counter: head and shoulders, 9px wide, at (x, y). coat and hat are (base, shade)."""
    d.rectangle([x + 1, y + 9, x + 9, y + 18], fill=coat[0]); d.rectangle([x + 8, y + 9, x + 9, y + 18], fill=coat[1])
    d.rectangle([x + 2, y + 2, x + 8, y + 9], fill=X_SKIN)
    d.rectangle([x + 2, y, x + 8, y + 2], fill=hat[0]); d.rectangle([x + 7, y, x + 8, y + 2], fill=hat[1])
    if trim:
        d.rectangle([x + 1, y + 3, x + 9, y + 3], fill=trim)
    d.point((x + 4, y + 6), fill=X_HAIR); d.point((x + 7, y + 6), fill=X_HAIR)


def louvre_skin(d, x0, y0, x1, y1):
    """The fins in the charcoal tile's own tones; the string at each floor and the lamplight between the fins
    in the pack's dim gold."""
    for y in range(y0, y1 + 1):
        v = (y - y0) % 18
        for x in range(x0, x1 + 1):
            u = (x - x0) % 4
            bay, flo = (x - x0) // 24, (y - y0) // 18
            if v == 17:
                c = CH_DK
            elif v == 0:
                c = X_GOLD_DK if (x - x0) % 24 < 23 else CH_DK
            elif u == 0:
                c = CH_HI if v < 9 else CH
            elif u == 1:
                c = CH if v < 9 else CH_LO
            else:
                lit = h3(bay, flo, 21) < 50
                c = (X_GOLD_LO if u == 2 else X_GOLD_DK) if lit and 2 < v < 16 else CH_DK
            d.point((x, y), fill=c)


CLOCK_MARKS = ((0, -18), (9, -16), (16, -9), (18, 0), (16, 9), (9, 16), (0, 18), (-9, 16), (-16, 9), (-18, 0),
               (-16, -9), (-9, -16))


def clock(d, px, cx, cy, r):
    """The big clock, a pixel at a time: a dim gold ring lit on the upper left, a white face shaded on the lower right."""
    for y in range(cy - r - 6, cy + r + 7):
        for x in range(cx - r - 6, cx + r + 7):
            dx, dy = x - cx, y - cy
            q = dx * dx + dy * dy
            if q > (r + 6) * (r + 6):
                continue
            if q > (r + 3) * (r + 3) + 3:
                c = CH_DK                                         # the recess it sits in
            elif q > (r + 2) * (r + 2):
                c = X_GOLD_DK
            elif q > r * r:
                c = X_LAMP_HI if dx + dy < -24 else (X_LAMP if dx + dy < 0 else X_GOLD_LO)
            elif q > (r - 1) * (r - 1) and dx + dy < 0:
                c = X_PAPER_LO                                    # the ring's shadow on the face
            elif dx + dy > 12 or (dx + dy == 12 and (x + y) % 2) or (dx + dy == 11 and x % 2):
                c = X_PAPER
            else:
                c = X_WHITE
            px[x, y] = c
    for k, (dx, dy) in enumerate(CLOCK_MARKS):
        if k % 3 == 0:
            d.rectangle([cx + dx - 1, cy + dy - 1, cx + dx, cy + dy], fill=X_STEEL[0])
        else:
            d.point((cx + dx, cy + dy), fill=X_STEEL[2])
    x_slant(d, cx - 10, cy - 7, cx, cy, 2, X_STEEL[0])           # ten past ten
    x_slant(d, cx, cy, cx + 11, cy - 11, 1, X_STEEL[0])
    x_slant(d, cx, cy, cx + 1, cy + 12, 1, X_REDS[1])
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=X_GOLD_DK); d.point((cx, cy), fill=X_LAMP)


ST_GINKGO = [rgb(c) for c in ('f3d890', 'c6a663', 'a7843b', '83af6f', '508582', '3c396d')]        # a tree turned gold
ST_MAPLE = [rgb(c) for c in ('e78d7b', 'd16b56', 'aa4d31', '8a3a22', '508582', '3c396d')]         # turned red
ST_BACK = ((12, 6), (40, 7), (66, 6), (90, 7), (116, 6), (168, 6), (192, 7), (262, 6), (280, 5))  # (x, radius)
ST_FRONT = ((25, 9, LEAF), (54, 8, ST_GINKGO), (79, 9, LEAF), (104, 8, ST_MAPLE), (180, 9, LEAF), (204, 8, ST_GINKGO),
            (272, 8, ST_MAPLE))
ST_COLUMNS = (2, 48, 94, 190, 236, 282)
ST_GOODS = (X_REDS[2], X_BLUES[3], X_GREENS[3], X_LAMP, X_REDS[3], X_PAPER)


def hakata_station():
    im, d = canvas(9, 6)                 # 288 x 192
    px = im.load()
    # ---- the roof garden: clipped trees in ragged clumps, a pergola, the rooftop shrine and its torii ----
    for i, (x, r) in enumerate(ST_BACK):
        d.rectangle([x - 1, 23, x, 27], fill=X_BARK)
        foliage(im, [(x, 24 - r, r, r)], LEAF, 20 + i)
    for i, (x, r, ramp) in enumerate(ST_FRONT):
        d.rectangle([x - 1, 26, x, 30], fill=X_BARK)
        foliage(im, [(x + 3, 26 - r, r - 2, r - 2), (x - 2, 27 - r, r, r - 1)], ramp, i)
    for x in (130, 143, 156):                                     # a pergola over the middle, wisteria gone gold
        d.rectangle([x, 14, x + 1, 30], fill=X_PAPER); d.rectangle([x + 1, 14, x + 1, 30], fill=X_PAPER_LO)
    d.rectangle([126, 12, 161, 14], fill=X_PAPER); d.rectangle([126, 12, 161, 12], fill=X_WHITE)
    d.rectangle([126, 14, 161, 14], fill=X_PAPER_LO)
    for x in range(127, 161, 2):
        d.point((x, 15 + h3(x, 1, 5) % 3), fill=X_LAMP if x % 4 else X_GREENS[3])
        d.point((x, 11), fill=X_GREENS[3] if x % 6 else X_LAMP)
    # the shrine: a small cypress hall under a copper roof seen from above, the vermilion torii before it
    d.rectangle([243, 17, 255, 30], fill=X_PAPER_LO); d.rectangle([243, 17, 243, 30], fill=X_PAPER)
    d.rectangle([254, 17, 255, 30], fill=X_GOLD_DK); d.rectangle([247, 21, 251, 30], fill=X_STEEL[0])
    for y in range(7, 18):
        half = 4 + (y - 7)
        for x in range(249 - half, 249 + half + 1):
            c = X_GREENS[3] if x < 249 else X_GREENS[2]
            if (y - 7) % 3 == 2:
                c = X_GREENS[2] if x < 249 else X_GREENS[1]
            if y == 17:
                c = X_GREENS[1]
            px[x, y] = c
        px[249 - half, y] = X_GREENS[4]
    d.rectangle([246, 5, 252, 6], fill=X_GREENS[1]); d.rectangle([246, 5, 252, 5], fill=X_GREENS[4])
    d.point((249, 4), fill=X_LAMP)
    tx = 226
    d.rectangle([tx - 12, 6, tx + 12, 8], fill=X_STEEL[0]); d.rectangle([tx - 12, 6, tx + 12, 6], fill=X_STEEL[2])
    d.rectangle([tx - 11, 9, tx + 11, 11], fill=X_REDS[1]); d.rectangle([tx - 11, 9, tx + 11, 9], fill=X_REDS[2])
    d.rectangle([tx - 9, 16, tx + 9, 17], fill=X_REDS[1]); d.rectangle([tx - 1, 12, tx + 1, 15], fill=X_STEEL[0])
    for x0 in (tx - 8, tx + 6):
        d.rectangle([x0, 12, x0 + 2, 30], fill=X_REDS[1]); d.rectangle([x0, 12, x0, 30], fill=X_REDS[2])
        d.rectangle([x0 + 2, 12, x0 + 2, 30], fill=X_REDS[0])
    # the parapet, a low hedge behind its rail
    d.rectangle([4, 26, 283, 28], fill=X_GREENS[2])
    for x in range(4, 284):
        if h3(x, 2, 7) < 90:
            d.point((x, 26), fill=X_GREENS[3])
        if h3(x, 5, 7) < 60:
            d.point((x, 28), fill=X_GREENS[1])
    d.rectangle([2, 29, 285, 35], fill=X_STEEL[4]); d.rectangle([2, 29, 285, 29], fill=X_STEEL[5])
    d.rectangle([2, 33, 285, 34], fill=X_STEEL[3]); d.rectangle([2, 35, 285, 35], fill=X_STEEL[2])
    for x in range(2, 286):
        if x % 2:
            px[x, 32] = X_STEEL[3]
    for x in range(4, 285, 6):
        d.rectangle([x, 24, x, 28], fill=X_STEEL[3])
    d.rectangle([4, 24, 283, 24], fill=X_STEEL[4])
    # ---- the front: a plain attic band of charcoal tile, the louvred skin under it -------------
    tile_wall(d, 4, 36, 283, 57)
    louvre_skin(d, 4, 58, 283, 113)
    d.rectangle([4, 36, 4, 113], fill=CH_HI); d.rectangle([281, 36, 283, 113], fill=CH_LO)
    d.rectangle([4, 57, 283, 57], fill=CH_DK)
    text(d, 'HAKATA', 23, 41, CH_DK, 2); text(d, 'HAKATA', 22, 40, X_LAMP_HI, 2)
    kana(d, ['ha', 'ka', 'ta'], 207, 41, CH_DK, 2); kana(d, ['ha', 'ka', 'ta'], 206, 40, X_LAMP_HI, 2)
    clock(d, px, 144, 69, 21)
    # ---- the glass canopy: a real roof, a cell deep, seen from above and in front ----------------
    for y in range(114, 141):
        e = 7 * (y - 114) // 26
        xa, xb = 8 - e, 279 + e
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                c = X_WHITE
            elif y in (114, 123, 132):
                c = X_STEEL[5]
            else:
                c = X_BLUES[2] if y < 118 else (X_BLUES[3] if y < 127 else X_BLUES[4])
                if y in (118, 127) and (x + y) % 2:
                    c = X_BLUES[2] if y == 118 else X_BLUES[3]
                if (x + 2 * (140 - y)) % 46 < 7 and y > 115:
                    c = X_BLUES[5] if y >= 127 else X_BLUES[4]    # the sky's glare, slanting up to the right
            px[x, y] = c
    for i in range(-11, 12):                                      # the glazing bars fan out toward the eave
        for y in range(114, 141):
            off = (abs(i) * (135 * 26 + 7 * (y - 114)) + 156) // 312
            px[144 + (off if i > 0 else -off), y] = X_WHITE
    d.rectangle([0, 141, 287, 143], fill=X_WHITE); d.rectangle([0, 143, 287, 143], fill=X_STEEL[5])
    d.rectangle([0, 144, 287, 144], fill=X_STEEL[4]); d.rectangle([0, 145, 287, 145], fill=X_STEEL[1])
    # ---- under the canopy, in its shade: shops, three pairs of doors ---------------------------
    d.rectangle([4, 146, 283, 185], fill=CH_DK)
    d.rectangle([4, 146, 283, 149], fill=X_STEEL[0])
    for k, (x0, x1) in enumerate(((10, 44), (56, 90), (198, 232), (244, 278))):
        d.rectangle([x0 - 1, 153, x1 + 1, 180], fill=X_STEEL[1])
        pane(d, x0, 154, x1, 179)
        d.rectangle([x0, 156, x1, 157], fill=X_LAMP); d.rectangle([x0 + 2, 156, x1 - 2, 156], fill=X_LAMP_HI)   # its lamp
        for j, y in enumerate((167, 177)):                        # two shelves of goods behind the glass
            d.rectangle([x0, y, x1, y], fill=X_STEEL[2])
            for i, x in enumerate(range(x0 + 2, x1 - 3, 5)):
                hgt = 3 + h3(i, j, k) % 3
                d.rectangle([x, y - hgt, x + 2, y - 1], fill=ST_GOODS[(i * 3 + j * 2 + k) % 6])
        d.rectangle([x0, 180, x1, 185], fill=CH); d.rectangle([x0, 180, x1, 180], fill=CH_HI)
    d.rectangle([100, 150, 187, 156], fill=X_LAMP); d.rectangle([100, 150, 187, 150], fill=X_LAMP_HI)   # the door header
    d.rectangle([100, 155, 187, 155], fill=X_GOLD_LO); d.rectangle([100, 156, 187, 156], fill=X_GOLD_DK)
    for k in range(7):                                            # a departures strip
        d.rectangle([108 + k * 11, 152, 113 + k * 11, 153], fill=rgb('2c2d51'))
    for x0 in (101, 130, 159):                                    # a pair of sliding doors: dark glass, a steel frame
        d.rectangle([x0, 158, x0 + 27, 185], fill=X_STEEL[1])
        pane(d, x0 + 1, 159, x0 + 12, 185, 14); pane(d, x0 + 15, 159, x0 + 26, 185, 14)
        d.rectangle([x0 + 13, 159, x0 + 13, 185], fill=X_STEEL[2])
        d.point((x0 + 11, 172), fill=X_STEEL[5]); d.point((x0 + 16, 172), fill=X_STEEL[5])
    for x in ST_COLUMNS:                                          # the columns at the canopy's edge
        d.rectangle([x, 146, x + 3, 185], fill=X_WHITE); d.rectangle([x + 2, 146, x + 3, 185], fill=X_STEEL[4])
        d.rectangle([x + 3, 148, x + 3, 185], fill=X_STEEL[3])
        d.rectangle([x - 2, 146, x + 5, 146], fill=X_WHITE); d.rectangle([x - 1, 147, x + 4, 147], fill=X_STEEL[4])
    # the illumination curtain: strings of lights hanging from the canopy's edge, in swags
    for x in range(8, 282, 2):
        if any(abs(x - c - 1) < 4 for c in ST_COLUMNS):
            continue
        ln = 5 + round(4 * (1 + math.cos((x - 25) * math.pi / 23)))
        if 98 < x < 190:
            ln = 4 + (x // 2) % 2                                 # kept short over the doors
        for k in range(ln):
            if (k + x // 2) % 2 == 0 or k == ln - 1:
                px[x, 146 + k] = (X_WHITE, X_LAMP, X_LAMP_HI)[(x // 2 + k) % 3]
    d.rectangle([0, 186, 287, 189], fill=X_STEEL[3]); d.rectangle([0, 186, 287, 186], fill=X_STEEL[5])
    d.rectangle([0, 189, 287, 189], fill=X_STEEL[2])
    for x in range(98, 190, 4):                                   # a tactile strip to the doors
        d.point((x, 188), fill=X_LAMP)
    outline(im, NAVY)
    x_shadow(px, 2, 287, 191, (0,))
    return im


# ==============================================================================
# The Christmas market
# ==============================================================================
HUT_ROOF = {'wine': X_REDS, 'wurst': X_GREENS[:4], 'gifts': X_BLUES[:4]}
HUT_LABEL = {'wine': 'WINE', 'wurst': 'WURST', 'gifts': 'XMAS'}


def hut(kind):
    """A Christmas-market hut: a timber cabin, its gable to the street. The roof is seen from above and in
    front: two shingled slopes off a ridge, the west one lit."""
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    roof = HUT_ROOF[kind]                # dark .. light
    # ---- the roof: rows 4 to 40, an inverted V 18 deep; the gable wall under its verge ------------
    for x in range(2, 94):
        drop = abs(2 * x - 95) * 18 // 91
        west = x < 48
        for y in range(4 + drop, 22 + drop):
            v, u = y - 4 - drop, (47 - x if west else x - 48)
            course, across = u // 6, u % 6
            if x in (46, 47):
                c = roof[3]                                       # the ridge cap
            elif x in (48, 49):
                c = roof[2]
            elif across == 5:
                c = roof[1] if west else roof[0]                  # a course's lap
            elif (v + course * 3) % 7 == 6:
                c = roof[1] if west else roof[0]                  # the butts of its shingles, staggered
            elif across == 0 and west:
                c = roof[3]
            else:
                c = roof[2] if west else roof[1]
            if v >= 16:
                c = roof[0] if not west or v == 17 else roof[1]   # the verge board, in shade
            px[x, y] = c
        for y in range(22 + drop, 44):                            # the gable wall: boards, the verge's shadow on them
            k = (x - 2) % 6
            c = X_TIMBER_DK if k == 5 else (X_TIMBER_HI if k == 0 else (X_TIMBER if x < 64 else X_TIMBER_LO))
            if y < 24 + drop:
                c = X_TIMBER_DK if k == 5 else X_TIMBER_LO
            if 8 <= x <= 87:
                px[x, y] = c
    for n in range(2, 44, 3):                                     # the string of lights under the verge
        for x in (47 - n, 48 + n):
            px[x, 23 + abs(2 * x - 95) * 18 // 91] = X_BULBS[(n // 3) % 4]
    # ---- the body: boards, the east end turned away -------------------------------------------
    for y in range(44, 90):
        for x in range(8, 88):
            k = (x - 2) % 6
            c = X_TIMBER_DK if k == 5 else (X_TIMBER_HI if k == 0 else X_TIMBER)
            if k not in (0, 5) and h3(x // 6, y // 3, 10) < 14:
                c = X_TIMBER_LO
            if x >= 82:
                c = X_TIMBER_LO if k != 5 else X_TIMBER_DK
            px[x, y] = c
    for x0 in (8, 84):
        d.rectangle([x0, 44, x0 + 3, 90], fill=X_TIMBER_LO); d.rectangle([x0, 44, x0, 90], fill=X_TIMBER)
        d.rectangle([x0 + 3, 44, x0 + 3, 90], fill=X_TIMBER_DK)
    # the gable's board, the star on the peak
    label = HUT_LABEL[kind]
    w = text_w(label) + 8
    d.rectangle([48 - w // 2, 30, 48 + w // 2, 42], fill=roof[0])
    d.rectangle([49 - w // 2, 31, 47 + w // 2, 41], fill=X_PAPER)
    d.rectangle([49 - w // 2, 31, 47 + w // 2, 31], fill=X_WHITE); d.rectangle([49 - w // 2, 41, 47 + w // 2, 41], fill=X_PAPER_LO)
    ctext(d, label, 48, 33, roof[0])
    x_star(im, 48, 20, 'mid')
    # ---- the serving window: dark glass with its glare behind the keeper and the goods, a lamp row ----
    d.rectangle([13, 49, 82, 73], fill=X_TIMBER_DK)
    pane(d, 14, 50, 81, 72, 13)
    d.rectangle([14, 50, 81, 51], fill=X_LAMP); d.rectangle([16, 50, 79, 50], fill=X_LAMP_HI)
    d.rectangle([14, 52, 81, 52], fill=X_GOLD_LO)
    if kind == 'wine':
        x_keeper(d, 54, 54, (X_REDS[2], X_REDS[1]), (X_REDS[2], X_REDS[1]), X_WHITE)
        d.rectangle([20, 58, 34, 72], fill=X_LAMP); d.rectangle([22, 55, 32, 57], fill=X_GOLD_LO)    # the brass urn
        d.rectangle([20, 58, 21, 72], fill=X_LAMP_HI); d.rectangle([32, 58, 34, 72], fill=X_GOLD_LO)
        d.rectangle([35, 64, 37, 65], fill=X_GOLD_LO)
        d.rectangle([25, 62, 29, 66], fill=X_LAMP_HI); d.rectangle([28, 65, 29, 66], fill=X_LAMP)
        for k, x in enumerate((40, 46, 68, 74)):                  # mugs
            c = (X_REDS[2], X_REDS[1]) if k % 2 == 0 else (X_WHITE, X_PAPER)
            d.rectangle([x, 66, x + 3, 71], fill=c[0]); d.rectangle([x + 3, 67, x + 3, 71], fill=c[1])
            d.point((x + 4, 68), fill=c[1]); d.rectangle([x, 66, x + 3, 66], fill=X_REDS[0])
        for x in (16, 78):                                        # bottles on the back shelf
            d.rectangle([x, 56, x + 2, 64], fill=X_GREENS[2]); d.point((x + 1, 55), fill=X_GREENS[2])
            d.rectangle([x, 56, x, 64], fill=X_GREENS[3]); d.rectangle([x, 60, x + 2, 61], fill=X_PAPER)
    elif kind == 'wurst':
        x_keeper(d, 22, 54, (X_WHITE, X_PAPER), (X_WHITE, X_PAPER))
        d.rectangle([38, 66, 78, 72], fill=X_HAIR)                # the grill
        for x in range(39, 78, 2):
            d.point((x, 71), fill=X_LAMP if (x // 2) % 3 else X_REDS[2])
        d.rectangle([38, 66, 78, 66], fill=rgb('4b6396'))
        for x in (41, 49, 57, 65, 72):                            # sausages on it
            d.rectangle([x, 64, x + 5, 65], fill=X_REDS[1]); d.point((x + 1, 64), fill=X_REDS[3])
        for x in range(40, 80, 7):                                # strings of them hung above
            d.rectangle([x, 53, x, 59], fill=X_REDS[0]); d.rectangle([x + 1, 53, x + 1, 59], fill=X_REDS[2])
            d.point((x, 60), fill=X_REDS[0])
    else:
        x_keeper(d, 62, 54, (X_GREENS[2], X_GREENS[1]), (X_BLUES[3], X_BLUES[2]), X_WHITE)
        for i, x in enumerate(range(17, 58, 6)):                  # baubles on strings
            ln = 4 + (i * 3) % 6
            d.rectangle([x + 1, 53, x + 1, 53 + ln], fill=X_PAPER_LO)
            x_bauble(d, x + 1, 55 + ln, X_BALLS[i % 3])
        for i, x in enumerate((18, 28, 38, 48)):                  # nutcrackers on the counter
            c = (X_REDS[2], X_BLUES[3], X_LAMP, X_GREENS[3])[i]
            d.rectangle([x, 66, x + 3, 71], fill=c); d.rectangle([x + 1, 63, x + 2, 65], fill=X_SKIN)
            d.rectangle([x, 62, x + 3, 62], fill=X_HAIR)
        x_star(im, 76, 60, 'small'); x_star(im, 76, 68, 'small')
    d.rectangle([10, 73, 85, 77], fill=X_TIMBER_HI); d.rectangle([10, 73, 85, 73], fill=X_PAPER)   # the counter shelf
    d.rectangle([10, 77, 85, 77], fill=X_TIMBER_LO); d.rectangle([85, 73, 85, 77], fill=X_TIMBER_LO)
    d.rectangle([10, 78, 85, 78], fill=X_TIMBER_DK)
    x_garland(d, 13, 82, 45, 3, seed={'wine': 1, 'wurst': 2, 'gifts': 3}[kind])
    # the apron: a wreath, a price card either side
    for y in range(80, 90):
        for x in range(40, 56):
            q = (2 * x - 95) ** 2 * 25 + (2 * y - 169) ** 2 * 64  # an oval ring, 16 x 10
            if 1500 < q <= 6400 + 1200:
                px[x, y] = X_GREENS[4] if x + y < 128 and h3(x, y, 3) < 150 else (X_GREENS[1] if x + y > 136 else X_GREENS[2])
    for x, y in ((42, 82), (53, 84), (47, 88)):
        d.point((x, y), fill=X_REDS[2])
    d.rectangle([46, 79, 49, 80], fill=X_REDS[2])
    for x0 in (16, 64):
        d.rectangle([x0, 81, x0 + 14, 88], fill=X_PAPER); d.rectangle([x0, 81, x0, 88], fill=X_WHITE)
        d.rectangle([x0 + 14, 81, x0 + 14, 88], fill=X_PAPER_LO)
        d.rectangle([x0 + 2, 83, x0 + 11, 83], fill=X_TIMBER_DK); d.rectangle([x0 + 2, 86, x0 + 8, 86], fill=X_REDS[1])
    d.rectangle([6, 90, 89, 93], fill=X_TIMBER_DK); d.rectangle([6, 90, 89, 90], fill=X_TIMBER_LO)
    outline(im, NAVY)
    x_shadow(px, 6, 93, 95, (0,))
    return im


TREE_TIERS = ((100, 138, 22, 46), (78, 116, 18, 41), (56, 92, 14, 35), (34, 68, 10, 28), (14, 44, 6, 20))   # bottom first


def tree_clumps():
    """Boughs in rows, the lowest first: each tier a hem of clumps and shorter rows above it, drawing in."""
    out = []
    for ti, (y0, y1, w0, w1) in enumerate(TREE_TIERS):
        for row, y in enumerate(range(y1 - 5, y0 + 3, -8)):
            half = w0 + (w1 - w0) * (y - y0) // (y1 - y0)
            n = max(1, (2 * half - 6) // 11 + 1)
            for k in range(n):
                cx = 48 if n == 1 else 48 - half + 6 + (2 * half - 12) * k // (n - 1)
                out.append((cx + (row + k) % 2 - (ti % 2), y + (1 if k in (0, n - 1) and n > 1 else 0), 8, 5))
    out.append((48, 17, 5, 5))
    return out


def xmas_tree():
    im, d = canvas(3, 5)                 # 96 x 160
    px = im.load()
    # the trunk and the planter
    d.rectangle([44, 130, 51, 142], fill=X_BARK); d.rectangle([50, 130, 51, 142], fill=X_BARK_LO)
    d.rectangle([30, 140, 65, 154], fill=X_REDS[1]); d.rectangle([30, 140, 65, 142], fill=X_REDS[2])
    d.rectangle([30, 140, 30, 154], fill=X_REDS[2]); d.rectangle([64, 143, 65, 154], fill=X_REDS[0])
    d.rectangle([30, 154, 65, 154], fill=X_REDS[0])
    d.rectangle([46, 140, 49, 154], fill=X_LAMP); d.rectangle([46, 140, 46, 154], fill=X_LAMP_HI)
    d.rectangle([30, 147, 65, 147], fill=X_LAMP); d.rectangle([49, 140, 49, 154], fill=X_GOLD_LO)
    # five tiers of boughs in ragged clumps, the upper over the lower
    foliage(im, tree_clumps(), NEEDLE, 5)
    # garlands of gold beads, baubles, lights
    for ya, yb, half in ((36, 42, 16), (60, 68, 26), (84, 92, 33), (108, 116, 40), (126, 134, 44)):
        for x in range(48 - half, 48 + half + 1, 2):
            t = (x - (48 - half)) / (2 * half)
            y = round(ya + (yb - ya) * t + 3 * math.sin(math.pi * t))
            if px[x, y][3]:
                px[x, y] = X_LAMP_HI if (x // 2) % 2 else X_LAMP
    for i, (x, y) in enumerate(((44, 28), (55, 40), (38, 52), (60, 58), (48, 72), (30, 80), (66, 82), (40, 98),
                                (58, 102), (24, 106), (74, 110), (34, 122), (52, 126), (68, 128), (16, 130), (80, 132))):
        x_bauble(d, x, y, X_BALLS[i % 5])
    for i in range(46):                                           # fairy lights all through, dim gold
        x = 14 + h3(i, 3, 21) % 68
        y = 22 + h3(i, 9, 22) % 112
        if px[x, y] in NEEDLE:
            px[x, y] = X_LAMP_HI
    # gifts round the planter
    for x, y, w, h, c, lo, rib in ((16, 146, 12, 9, X_BLUES[3], X_BLUES[2], X_WHITE), (68, 144, 13, 11, NEEDLE[1], NEEDLE[2], X_REDS[2]),
                                   (8, 150, 8, 5, X_LAMP, X_GOLD_LO, X_REDS[1]), (80, 150, 9, 5, X_PINK, X_REDS[3], X_WHITE)):
        d.rectangle([x, y, x + w, y + h], fill=c)
        d.rectangle([x + w // 2, y, x + w // 2, y + h], fill=rib); d.rectangle([x, y + h // 2, x + w, y + h // 2], fill=rib)
        d.rectangle([x + w, y, x + w, y + h], fill=lo); d.rectangle([x, y + h, x + w, y + h], fill=lo)
    x_star(im, 48, 9, 'big')
    outline(im, NAVY)
    x_shadow(px, 4, 92, 153, (14, 8, 4, 2, 4, 8, 14))
    return im


def arch_clumps():
    out = []
    for y in range(84, 49, -6):                                   # the legs, from the tubs up
        out += [(9, y, 6, 5), (86, y, 6, 5)]
    for k in range(1, 9):                                         # the bow, from both springings to the crown
        a = math.pi * k / 17
        dx, dy = round(38.5 * math.cos(a)), round(38.5 * math.sin(a))
        out += [(48 - dx, 50 - dy, 6, 6), (48 + dx, 50 - dy, 6, 6)]
    return out


def illumination_arch():
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    cx, cy, ro, ri = 48, 50, 43, 34
    foliage(im, arch_clumps(), NEEDLE, 13)

    def on_fir(x, y):
        return 0 <= x < 96 and 0 <= y < 96 and px[x, y] in NEEDLE

    # a string of lights wound round it
    for i in range(0, 200):
        a = math.pi * i / 199
        rr = ri + 2 + (i % 12) * 0.6
        x, y = round(cx - rr * math.cos(a)), round(cy - rr * math.sin(a))
        if i % 3 == 0 and on_fir(x, y):
            px[x, y] = X_LAMP_HI if i % 6 else X_LAMP
    for y in range(52, 90):
        k = (y - 52) % 10
        for x0 in (cx - ro, cx + ri):
            x = x0 + 1 + round(k * 0.7)
            if y % 2 == 0 and on_fir(x, y):
                px[x, y] = X_LAMP_HI if y % 4 else X_LAMP
    for i in range(40):
        a = math.pi * (i + 0.5) / 40
        rr = ri + 1 + h3(i, 1, 4) % (ro - ri - 1)
        x, y = round(cx - rr * math.cos(a)), round(cy - rr * math.sin(a))
        if on_fir(x, y):
            px[x, y] = (X_REDS[2], X_BLUES[4], X_WHITE)[i % 3]
    for bx, by in ((17, 26), (79, 26)):                           # bows
        x_bow(d, bx, by)
    # hanging stars inside the arch
    for x, ln, size, r in ((30, 10, 'small', 3), (48, 14, 'mid', 4), (66, 10, 'small', 3)):
        top = cy - round(math.sqrt(max(0, ri * ri - (x - cx) ** 2))) + 2
        d.rectangle([x, top, x, top + ln], fill=X_GOLD_LO)
        x_star(im, x, top + ln + r, size)
    # tubs at the feet
    for x0 in (3, 80):
        d.rectangle([x0, 86, x0 + 12, 93], fill=X_REDS[1]); d.rectangle([x0, 86, x0 + 12, 86], fill=X_REDS[3])
        d.rectangle([x0, 86, x0, 93], fill=X_REDS[2]); d.rectangle([x0 + 11, 87, x0 + 12, 93], fill=X_REDS[0])
        d.rectangle([x0, 89, x0 + 12, 89], fill=X_LAMP)
    x_star(im, 48, 7, 'big')
    outline(im, NAVY)
    for x0 in (3, 80):
        x_shadow(px, x0 - 1, x0 + 14, 95, (0,))
    return im
```

3. In `PIECES`, change only the description strings of the six rows so they say what is drawn (the
   `--manifest` text; nothing reads it in the game): station "name in bronze letters" to dim gold letters,
   "banded in bronze" to banded in dim gold, "lit shops" to shop windows of dark glass under a lamp, "amber
   header" to dim gold header; huts "gable to the street under a red roof" to a red shingled roof seen from
   above, "the lit counter" to the serving window of dark glass under a lamp row, "a copper urn" to a brass
   urn; tree "white fairy lights" to dim gold fairy lights; arch "wound with a gold ribbon" to wound with a
   string of dim gold lights. Keys, sizes, `door`, `solid`, `walk` and `lit` stay exactly as they are: every
   `lit` spot still sits on its source (clock, names, door header, the four shop lamps, the curtain, the five
   lit fin bays, the torii; each hut's lamp row and star and the sausage hut's grill; the tree's star and
   tiers; the arch's star, hanging stars, shoulders and legs).
4. Do not touch file-level colours or imports that this leaves unused (`FIR*`, `XRED*`, `star`, ...): other
   sections still use most of them, and siblings are editing the file.

### `gamev2/assets/sprites/`

Run the tool; commit the six PNGs in the table above and no other (see Tests).

### `gamev2/tools/tests/fukuoka-station-art.test.js` (new)

On the pattern of `fukuoka-beach-art.test.js` (same `png` reader, same walk of `art-source/GuttyKreum` for
the pack's colours). Two tests:

- For each of the six keys: the size (576x384; 192x192; 192x320; 192x192); every drawn pixel's colour is in
  the pack, or, for the station only, one of `5a5662 7c7886 423f4a 2b2932 64606e`; none is `fff2b0`,
  `ffd24a`, `ffd84a`, `ffffff`, `000000` or `0a1627` (the old art has all but `000000`); alpha is 255, or
  90 on `2a3151` (and there is some); `172459` and `c6a663` are present; at most 40 colours (station), 26
  (huts), 24 (tree), 16 (arch); more than 1500 px of `2c2d51` in the station's door cells (x 192 to 383,
  y 320 to 383) and in each hut's serving window (x 28 to 163, y 100 to 145).
- The station keeps its tile (more than a fifth of its pixels are the five charcoal tones), and the arch's
  cell [1, 2] (x 64 to 127, y 128 to 191) is wholly clear.

## Data and interfaces

None. No key, size, anchor, `PIECES` cell or `lit` spot changes; `config.json`, `tiled/`, prefabs,
`devhouse.world`, `assets/map` and the docs are untouched.

## Tests

From `gamev2/`:

```bash
python3 tools/generate_fukuoka_town_art.py --scenes /tmp/353      # rewrites the PNGs, draws the scenes
```

Then keep only the PNGs whose pixels changed: for each PNG `git status` lists, compare its pixels with
`git show HEAD:<path>` (Pillow, `convert('RGBA').tobytes()`) and `git checkout` the ones that are equal.
Exactly the six keys must remain. Then:

```bash
node tools/test_game.js                 # includes the new test file
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # generate_fukuoka_town_art.py and make_worldmap.py: ok, no DRIFT
python3 tools/sync_cities.py --check
```

Look at `/tmp/353/fukuoka_art_station.png` and `fukuoka_art_station_night.png` beside the before pictures
in `/work/media/`, and a `tools/house_look.py --sheet` of the six beside a GuttyKreum sheet; save the
after pictures to `/work/media/`. Check at night that each glow sits on a lamp, a star or the curtain.

Browser regression (`tools/browser/regress.js`): run it once and report it; it has nothing new to assert,
because no room shows these sprites. Say so in the summary, with "rooms touched: none".

Commit: `gamev2: Fukuoka's station front and Christmas market are redrawn in the house look ... (#291)`.

## Risks and open questions

- **The charcoal is not a pack colour.** The ticket says to keep `CH*` and the tile wall, so five off-pack
  tones stay in the station and the test allows them there only. #351 moves the store and office to the
  pack's steel; if the owner wants the station to match, it is `tile_wall()` and four constants.
- **Colour counts** are over the recipe's "up to 24" on the station (39: a 9x6 building with a garden, a
  glass roof, shops and a kept off-pack skin) and the ornament hut (26). The caps in the test are set just
  above what the code draws.
- **The huts' "dark glass windows"** are read as the serving window. If the owner wants an open lit counter
  and separate small windows instead, only the `pane()` call and the lamp row in `hut()` change.
- **Merge conflicts**: siblings edit the same file. This change is one contiguous block plus two deletions
  in the helper block; `tile_wall()`, `person()`, `bulbs()` and `GOLD_BULBS` are untouched. If #351 lands
  first and adds its own `from generate_sendai_art import pane`, keep both import lines.
- **PNG churn** (#379): a careless `git add assets/sprites` commits about 60 re-encoded files. Compare pixels.
