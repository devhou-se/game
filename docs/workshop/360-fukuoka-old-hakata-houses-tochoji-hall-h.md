# Fukuoka Old Hakata houses in the house look (#360)

Part 3 of 4 of #311, under #291. Design only; the prototype it describes was drawn and rendered at design
stage (source in the appendix, pictures on the ticket).

## Context

Three sprites of the Old Hakata section of `gamev2/tools/generate_fukuoka_town_art.py` are still in the old
style: `tochoji_hall()` (`fukuoka-tochoji-hall_0_0`, 5x4), `ori_shop()` (`fukuoka-hakata-ori-shop_0_0`, 4x4)
and `senbei_shop()` (`fukuoka-senbei-shop_0_0`, 3x4), with their helpers `kato_mado`, `mushiko`, `kenjo`,
`cedar_lattice`, `cracker`. Today each is a flat front elevation under `roof()`'s trapezoid, with lit yellow
windows, 50 / 41 / 70 colours that are mostly not the pack's, a `0a1627` outline, ellipses, polygons and arcs,
and alpha-blended `puff` smoke.

Outcome: the three are redrawn in place in the house look (`docs/generators-and-checks.md`, "House look:
GuttyKreum"), as the yatai (#303), the Sendai pub and the Kanazawa teahouses were. Keys, sizes, and the
`door` / `solid` / `lit` data in `PIECES` do not change.

Found while exploring, and shaping the design:

- **Nothing a player sees changes.** The three keys appear only in this tool: not in `config.json`, any
  `.tmj`, prefab, `src/` or test. There is no Old Hakata room yet (#219 places them later). So no map, world
  map or config change, and **no rooms touched**. The ticket's "render of Old Hakata" is the tool's own
  `--scenes` preview (`fukuoka_art_oldhakata.png` and `_night.png`).
- **`check_generators.py` does not run this tool** (#379, open): it cannot show DRIFT for it, and a run of the
  tool re-encodes all ~112 of its PNGs with identical pixels. Pixel comparison against `HEAD` stands in.
- `timber_posts` has five callers outside this group (`motsunabe_shop`, `beach_house`, `umegae_stall`,
  `kushida_hall` twice); `kato_mado`, `mushiko`, `kenjo`, `cedar_lattice`, `cracker` have none.

## Approach

Rewrite the bodies only, in the file's own idiom, following the worked examples (`chaya` and `kawara` in
`generate_hokuriku_art.py`, `pub` in `generate_sendai_art.py`, `yatai` in `generate_fukuoka_art.py`):

- **Layout kept.** Every part stays where it is (bays, door cell, plaque, lanterns, windows, griddle), so each
  `lit` spot of `PIECES` still lies on something that glows. Only the roofs are rebuilt and the materials
  repainted.
- **Roofs seen from above**: `oh_roof`, a slope of the pack's kawara (`roof_tile` from `generate_sendai_art`)
  in courses, widening from the ridge to the eave, a ridge course on top, the west hip lit, the east edge and
  the eave dark. The hall keeps its ridge bar, end tiles and the plaster gable in the roof's face; the shops
  take the lighter `ROOF_LIT` tones (silver-grey tile) and have a second slope as the pent. Not the pack's
  temple-roof crop Zuihoden uses: this tool must not depend on `art-source/`.
- **The pack's colours only**, 24 a sprite (the prototype has exactly 24 each), never `ffffff`, `000000` or
  `2b373c`. Rectangles, points and pixel access only (`timber_posts`' `bar` adds two upright 1px lines, as
  it always has); ovals are filled a row at a time in whole numbers (`oh_oval`), and `kato_mado`'s bell is an
  integer parabola, so no float decides a pixel.
- **Glass and lamps**: windows are dark glass `2c2d51` with a slanted glare `4b6396` and a shaded head
  (`pane` for the show window); everything lit is the dim gold `c6a663` with `f3d890` at its heart and
  `a7843b` in shade: the buddha, the plaque's letters, the inner pair of kato-mado, the bronze lanterns'
  windows, the shops' lamps and paper lantern, the door lattices' paper, the crackers.
- **Outline and shadow**: `outline(im, NAVY)` (`172459`) last, then `oh_ground` paints `2a3151` at alpha 90
  into the still-clear pixels under and (the hall) east of the base. Smoke and steam become a few opaque
  points drawn before the outline.
- **`timber_posts` is not edited at all** (code, signature, default palette): the three sprites call it with a
  pack palette (`OH_TIMBER`, `OH_CEDAR`), so its five outside callers draw the same pixels as before.
- **Names are local** (`OH_` colours, `oh_` helpers, one section-local import), placed in the Old Hakata
  section, so the sibling tickets editing this file (#348, #349, #351, #353, #354, #356, #358) do not meet
  them. File-level colours, imports and helpers (`noren`, `person`, `footing`, `puff`, `roof`, `IBUSHI_P`,
  `TOCHO_P`, ...) stay as they are; others still use them.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

Replace lines 1432–1702 (from `def timber_posts` up to, not including, `# ---- the Hakata-bei wall`) with the
appendix. Its first four lines are `timber_posts` exactly as it is now, shown so the new section header and
import are placed right after it; the Hakata-bei family below stays byte-for-byte. The appendix is the
source to start from: it is what the pictures show. The implementer may refine a part by eye (the buddha's
face is the weakest), within the rules above and the tests below.

What it holds:

| Name | Change |
|---|---|
| `OH_*` palette, `oh_roof`, `oh_oval`, `oh_frame`, `oh_planks`, `oh_ground`, `oh_noren` | new, local to the section |
| `kato_mado(d, cx, y0, y1, w=13, lit=False)` | same signature; red rim (`aa4d31` lit side, `8a3a22` shaded), bars every 3px, dark glass with glare, or lamp gold when `lit` |
| `tochoji_hall()` | roof `oh_roof(10..54, (30,129) -> (3,156))`, ridge bar and end tiles, gable y 18–40; bracket band 55–63; plaster bays, dado, six posts, four kato-mado (inner two lit); centre bay x 58–101 with the buddha on its dais; plaque (62,44)–(97,62); lanterns at x 36 and 120; stone base 110–122 with four steps; urn at x 18–34; shadow rows 124–126 and columns 157–159 |
| `mushiko`, `kenjo` | same signatures; pack plaster and dark slits; `kenjo` keeps its pattern, rectangles instead of lines |
| `cedar_lattice(d, x0, y0, x1, y1, lit=False, pal=OH_CEDAR)` | one optional keyword added (the senbei doors pass `OH_TIMBER` to stay within 24 colours); bars over dark glass, or over lamp-gold paper when `lit` |
| `ori_shop()` | roof 4..36, pent 62..76 (inset 1px so the outline fits the canvas); plaster 37–61 with two `mushiko` and the name board; cedar ground floor; show window (11,80)–(58,112) = navy frame, `pane`, a lamp at (32,84)–(37,86), six obi bolts and the unrolled band; the door (third cell) with lit lattice leaves under the indigo noren and crest; the fourth cell a lattice over dark glass with a paper lantern (105,94)–(113,107) hung before it, the spool tub; stone foot 122–123; shadow rows 125–127 |
| `cracker(d, x, y, r=3, nori=True)` | same signature; two integer ovals, two lit points, the nori row |
| `senbei_shop()` | roof 4..35, pent 64..77; slatted timber 36–63 with the great cracker (centre (46,50), r 13), its nori strip and `se-n`, the two paper boards; open front with a lamp at (31,81)–(35,83), the keeper, three jars, griddle (22,99)–(54,104) with coals on row 103 and four crackers, counter and price list; the door (east cell) with lit lattice leaves (timber bars) under a red noren with a cracker crest; stone foot; steam; shadow rows 125–127 |

`PIECES` (lines 2905–2936): keys, functions, sizes, `door`, `solid`, `lit` untouched. Only the three
description strings change, to say what is drawn:

- hall: `... under a broad roof of dark tile seen from above with a plaster gable and gilt boss in its face,
  dark unpainted timber and white plaster with bell-shaped windows in vermilion rims (dark glass in the outer
  pair, the hall's lamp in the inner), bronze lanterns under the eave, and over the open centre bay a dark
  plaque lettered dai-butsu (great buddha) in gold; through the doors the gilded seated buddha in dim gold
  lamplight on a lotus dais. Stone steps, an incense urn with smoke. The door is the middle cell.`
- ori shop: `... silver-grey smoked tile seen from above, white plaster upstairs with slit windows and a cedar
  board lettered ha-ka-ta o-ri, a tiled pent, and below unpainted cedar - a show window of dark glass with a
  lamp over obi bolts in the striped kenjo pattern, lamplit lattice doors under a long indigo noren with the
  kenjo band (third cell), a lattice bay with a paper lantern hung before it and spools of thread.`
- senbei shop: `... silver-grey tile seen from above, dark slatted timber upstairs carrying a great glazed
  cracker with a nori strip lettered se-n and paper boards reading se-n / be-i, a tiled pent, and an open
  front where the keeper toasts crackers on a charcoal griddle under a lamp, before jars of them; lamplit
  lattice doors under a red noren (east cell).`

The header docstring's three Old Hakata lines and `NOTES` stay true as written: do not edit them.

### `gamev2/assets/sprites/`

Exactly three PNGs change: `fukuoka-tochoji-hall_0_0.png` (320x256), `fukuoka-hakata-ori-shop_0_0.png`
(256x256), `fukuoka-senbei-shop_0_0.png` (192x256). Every other PNG the tool rewrites is restored with
`git checkout` (see Tests), because of #379.

### `gamev2/tools/tests/fukuoka-oldhakata-art.test.js` (new)

Two tests over the three committed PNGs, with `require(path.join(GV2, 'tools', 'png'))` and the sheets' colour
set built as `house-look.test.js` builds it (a local copy of that walk; the file is found by name):

1. `Old Hakata houses: sizes kept, pixel-doubled, a navy silhouette, a shadow of 2a3151 at alpha 90 (#360)`:
   size is cells x 64; every pixel equals the top-left of its 2x2 block; alpha is 0, 255, or 90 on `2a3151`,
   with at least one shadow pixel; every opaque pixel 4-adjacent to a non-opaque pixel or the canvas edge is
   `172459`.
2. `Old Hakata houses: the sheets' colours, 24 at most, none on half the sprite, kawara, dark glass, a lamp at
   every glow spot (#360)`: every opaque colour is in the sheets and is not `ffffff` / `000000`; at most 24;
   none covers half the opaque pixels; `395050`, `2c2d51`, `c6a663`, `f3d890` all present; in the top row of
   cells more than a quarter of the pixels are tile (`395050`, `434857`, `53596d`); for each `lit` spot of
   `PIECES` (copied into the test: hall `[2.5,2.7] [1.3,2.55] [3.65,2.55] [1.2,2.15] [3.8,2.15] [2.5,1.65]`,
   ori `[1.05,3.0] [2.4,3.4] [3.4,3.2]`, senbei `[1.0,2.9] [1.2,3.2] [2.35,3.35]`) a pixel of `c6a663`,
   `f3d890` or (the coals) `d16b56` lies within 24 file pixels of `(x*64, y*64)`.

Both pass on the prototype (run at design stage in a scratch copy).

## Data and interfaces

None: no `config.json`, `tiled/`, `devhouse.world`, `src/` or docs change; no key, size, anchor, door, solid
or glow change. In the tool, `cedar_lattice` gains an optional `pal` keyword; `timber_posts` and `kato_mado`
keep their signatures and defaults.

## Tests

From `gamev2/`:

1. `python3 tools/generate_fukuoka_town_art.py --scenes /tmp/oh --sheet /tmp/oh/sheet.png` (previews go
   outside the repo). Run it twice: the three PNGs must be byte-identical between runs.
2. **Pixel comparison in place of DRIFT (#379).** For every `assets/sprites/*.png` that `git status` lists,
   compare RGBA pixels with `git show HEAD:gamev2/assets/sprites/<file>` (Pillow, `convert('RGBA').tobytes()`).
   Exactly the three keys may differ. In particular the outside `timber_posts` callers must be identical:
   `fukuoka-motsunabe-shop_0_0`, `fukuoka-beach-house_0_0`, `fukuoka-umegae-stall_0_0`,
   `fukuoka-kushida-hall_0_0`. Then `git checkout -- ` every PNG but the three, so the commit holds three
   images. (At design stage: 3 of 113 differed by pixels, the rest only by encoding.)
3. Look at the result, as the house-look section asks: `python3 tools/house_look.py --sheet /tmp/oh/cmp.png
   --scale 2` of the three sprites beside `sendai-pub_0_0`, `kanazawa-chaya-a_0_0`, `yatai-ramen_0_0`
   and a private crop of the pack's machiya (never committed or attached); and `/tmp/oh/fukuoka_art_oldhakata.png`
   and `_night.png` at 100% and reduced to a phone's width. Attach the sprites and both scenes to the ticket
   (`/work/media/`).
4. The five checks: `node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check;
   python3 tools/check_generators.py; python3 tools/sync_cities.py --check`.
5. Browser: the sprites are not placed, so there is nothing new to see in the game. Serve `gamev2/`, run
   `tools/browser/regress.js` (`REGRESS_TIME_SCALE=2` in a Workshop container) and boot Fukuoka at a desktop
   and a phone size to confirm the town and the console are unchanged; say so in the summary rather than
   claiming the houses were seen in a room.

Commit: `gamev2: <what changed, in plain words> (#291)`, no attribution lines.

## Risks and open questions

- **Other tickets edit the same file.** Each rewrites its own function bodies and `PIECES` strings, so merges
  should be clean; a second section-local `from generate_sendai_art import roof_tile, pane, ...` from a
  sibling is harmless. If #354 or the Kushida and beach parts later change `timber_posts`' default palette,
  these three are unaffected (they pass their own).
- **Glow strength is untested in the game** (as `NOTES` already says): the spots were only seen in the Pillow
  night preview, where each sits on a lamp. The lamps are small, so the show-window spot may want a lower `a`
  when the sprites are registered; that belongs to the ticket that places them.
- **The shadow is semi-transparent pixels in a building sprite**, as the yatai's is. If the placing ticket
  finds it doubles with a neighbour's, `oh_ground` is the one place to change.
- **The plaster reads slightly pink** (`e4cecc` is the pack's plaster; `fafcfd` is kept for lit edges). It
  matches the pub and the teahouses; a whiter wall would leave the pack's ramp.
- No owner decision is open.

## Appendix A: the prototype source

Lines 1432–1702 of `gamev2/tools/generate_fukuoka_town_art.py` become (`timber_posts` unchanged):

```python
def timber_posts(d, xs, y0, y1, pal=None, w=3):
    base, hi, lo, dk = pal or (DWOOD, DWOOD_HI, DWOOD_LO, DWOOD_DK)
    for x in xs:
        bar(d, x, y0, x + w, y1, base, hi, dk)


# ---- the Old Hakata houses, in the house look (#360) -------------------------------------
# The pack's colours only (art-source/GuttyKreum), rectangles and points only: kawara in
# courses on a roof seen from above, dark glass with a slanted glare, lamps and lit paper
# in the pack's dim gold, a navy silhouette and its shadow on the ground. The names are
# this group's own (OH_), so the other Fukuoka groups' redraws do not meet them.
from generate_sendai_art import roof_tile, pane, ROOF_LIT   # noqa: E402

OH_SHADE = rgb('2a3151', 90)
OH_EAVE, OH_RIDGE, OH_RIDGE_HI = rgb('191c2a'), rgb('434857'), rgb('53596d')
OH_TIMBER = (rgb('71412a'), rgb('aa775f'), rgb('5a3827'), rgb('3f210f'))      # base, hi, lo, dk
OH_CEDAR = (rgb('a68777'), rgb('be9e8c'), rgb('8e7366'), rgb('7c5d56'))
OH_PLASTER, OH_PLASTER_HI, OH_PLASTER_LO = rgb('e4cecc'), rgb('fafcfd'), rgb('be9e8c')
OH_GLASS, OH_GLASS_LO, OH_GLARE = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396')
OH_LAMP, OH_LAMP_HI, OH_LAMP_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b')
OH_RED, OH_RED_HI, OH_RED_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
OH_BLUE, OH_BLUE_HI = rgb('314b8e'), rgb('425faa')
OH_STONE, OH_STONE_HI, OH_STONE_LO = rgb('848295'), rgb('a4b0b5'), rgb('53596d')
OH_BRONZE, OH_BRONZE_LO = rgb('395050'), rgb('2e4040')


def oh_roof(im, y0, y1, top, bottom, tones=None):
    """A slope of the pack's kawara seen from above, from `top` (x0, x1) at y0
    out to `bottom` at y1: a ridge course, the lit west hip, the east one in
    shade, a dark eave."""
    px, n = im.load(), y1 - y0
    for y in range(y0, y1 + 1):
        k = y - y0
        x0 = top[0] + (bottom[0] - top[0]) * k // n
        x1 = top[1] + (bottom[1] - top[1]) * k // n
        for x in range(x0, x1 + 1):
            if k < 3:
                c = OH_RIDGE_HI if k == 0 else OH_RIDGE
            elif k >= n - 1 or x > x1 - 2:
                c = OH_EAVE
            elif x < x0 + 2:
                c = OH_RIDGE_HI
            else:
                c = roof_tile(x, k, tones)
            px[x, y] = c


def oh_oval(d, cx, cy, rx, ry, c):
    """A filled oval, a row at a time, in whole numbers."""
    for dy in range(-ry, ry + 1):
        w = 0
        while (w + 1) * (w + 1) * ry * ry + dy * dy * rx * rx <= rx * rx * ry * ry + rx * ry:
            w += 1
        d.rectangle([cx - w, cy + dy, cx + w, cy + dy], fill=c)


def oh_frame(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y0], fill=c); d.rectangle([x0, y1, x1, y1], fill=c)
    d.rectangle([x0, y0, x0, y1], fill=c); d.rectangle([x1, y0, x1, y1], fill=c)


def oh_planks(d, x0, y0, x1, y1, pal, step=4):
    """Upright boards: a lit top edge, a joint every `step`, the foot in shade."""
    base, hi, lo, dk = pal
    d.rectangle([x0, y0, x1, y1], fill=base)
    for x in range(x0 + step - 1, x1 + 1, step):
        d.rectangle([x, y0, x, y1], fill=lo)
    d.rectangle([x0, y0, x1, y0], fill=hi)
    d.rectangle([x0, y1 - 1, x1, y1], fill=dk)


def oh_ground(im, x0, y0, x1, y1):
    """The house's shadow on the pavement, in the pixels still clear."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not px[x, y][3]:
                px[x, y] = OH_SHADE


def oh_noren(d, x0, y0, x1, y1, cloth, hi, lo, slits):
    """A split curtain: lit along the rod, its hem and the slits in shade."""
    d.rectangle([x0, y0, x1, y1], fill=cloth)
    d.rectangle([x0, y0, x1, y0], fill=hi)
    d.rectangle([x0, y1, x1, y1], fill=lo)
    for x in slits:
        d.rectangle([x, (y0 + y1) // 2 + 2, x, y1], fill=OH_GLASS)


def kato_mado(d, cx, y0, y1, w=13, lit=False):
    """A bell-shaped temple window in a vermilion rim: dark glass behind its
    lattice, or the hall's lamp in dim gold when `lit`."""
    half_w, rise = w // 2, max(1, (y1 - y0) * 2 // 5)
    for y in range(y0, y1 + 1):
        k = y - y0
        half = half_w if k >= rise else half_w - (half_w - 1) * (rise - k) * (rise - k) // (rise * rise)
        for x in range(cx - half, cx + half + 1):
            if x == cx - half or y == y0:
                c = OH_RED
            elif x == cx + half or y == y1:
                c = OH_RED_LO
            elif (x - cx) % 3 == 0:
                c = OH_TIMBER[2] if lit else OH_TIMBER[3]
            elif lit:
                c = OH_LAMP_LO if y >= y1 - 3 else (OH_LAMP_HI if abs(x - cx) < 3 and k < (y1 - y0) * 2 // 3 else OH_LAMP)
            else:
                c = OH_GLASS_LO if k < 4 else (OH_GLARE if (x - cx + y1 - y) % 9 == 4 else OH_GLASS)
            d.point((x, y), fill=c)
    d.point((cx, y0 - 1), fill=OH_RED)


def tochoji_hall():
    """Tochoji's low wooden hall: a broad roof of old tile seen from above, a
    plaster gable in its face, dark timber and white plaster under it, the
    great-buddha plaque over open doors."""
    im, d = canvas(5, 4)                 # 160 x 128
    wood, wood_hi, wood_lo, wood_dk = OH_TIMBER
    # ---- the roof --------------------------------------------------------------------
    oh_roof(im, 10, 54, (30, 129), (3, 156))
    d.rectangle([26, 5, 133, 9], fill=OH_RIDGE); d.rectangle([26, 5, 133, 5], fill=OH_RIDGE_HI)   # the ridge bar
    d.rectangle([26, 9, 133, 9], fill=OH_EAVE)
    for x in range(30, 132, 5):
        d.point((x, 7), fill=OH_RIDGE_HI)
    for x0 in (20, 134):                                          # its end tiles
        d.rectangle([x0, 2, x0 + 5, 10], fill=OH_RIDGE); d.rectangle([x0, 2, x0, 10], fill=OH_RIDGE_HI)
        d.rectangle([x0 + 5, 3, x0 + 5, 10], fill=OH_EAVE)
    # the gable in the roof's face: plaster, its struts and tie beam, a gilt boss
    for y in range(18, 39):
        half = y - 16
        d.rectangle([80 - half, y, 80 + half, y], fill=OH_PLASTER if y > 22 else OH_RIDGE)
        d.rectangle([80 - half, y, 80 - half + 1, y], fill=OH_RIDGE_HI)
        d.rectangle([80 + half - 1, y, 80 + half, y], fill=OH_EAVE)
    d.rectangle([71, 23, 89, 23], fill=OH_PLASTER_LO)
    d.rectangle([58, 39, 102, 40], fill=OH_EAVE)
    for x in (70, 80, 90):
        d.rectangle([x, 26 + abs(80 - x), x + 1, 38], fill=wood)
    d.rectangle([66, 33, 94, 33], fill=wood); d.rectangle([66, 34, 94, 34], fill=wood_lo)
    oh_oval(d, 80, 28, 3, 3, OH_LAMP_LO); oh_oval(d, 80, 28, 2, 2, OH_LAMP); d.point((79, 27), fill=OH_LAMP_HI)
    # ---- the bracket band under the eave ---------------------------------------------------
    d.rectangle([8, 55, 151, 60], fill=wood_dk)
    for x in range(10, 151, 6):
        d.rectangle([x, 57, x + 2, 59], fill=OH_PLASTER_LO); d.point((x, 57), fill=OH_PLASTER)
    d.rectangle([8, 61, 151, 63], fill=wood); d.rectangle([8, 61, 151, 61], fill=wood_hi)
    d.rectangle([8, 63, 151, 63], fill=wood_lo)
    # ---- the wall: bays of plaster between dark posts, a boarded dado ------------------------
    d.rectangle([10, 64, 149, 97], fill=OH_PLASTER)
    d.rectangle([10, 64, 149, 65], fill=OH_PLASTER_LO)            # the beam's shade
    for x in (12, 34, 106, 130):                                  # and each post's
        d.rectangle([x, 66, x, 97], fill=OH_PLASTER_LO)
    for x in (29, 53, 125, 147):
        d.rectangle([x, 66, x, 97], fill=OH_PLASTER_HI)
    oh_planks(d, 10, 98, 149, 108, OH_TIMBER)
    timber_posts(d, (8, 30, 54, 102, 126, 148), 64, 110, OH_TIMBER)
    kato_mado(d, 20, 72, 92); kato_mado(d, 42, 72, 92, lit=True)
    kato_mado(d, 116, 72, 92, lit=True); kato_mado(d, 138, 72, 92)
    # ---- the open centre bay: the gilded buddha in the hall's lamplight ----------------------
    d.rectangle([58, 64, 101, 110], fill=OH_GLASS)
    d.rectangle([58, 64, 101, 66], fill=OH_EAVE)
    oh_oval(d, 80, 81, 13, 13, OH_LAMP_LO); oh_oval(d, 80, 81, 12, 12, wood_lo)   # the halo
    oh_oval(d, 80, 81, 8, 8, wood)
    d.rectangle([78, 71, 82, 73], fill=OH_LAMP_LO); d.point((79, 71), fill=OH_LAMP)   # the topknot
    oh_oval(d, 80, 79, 4, 5, OH_LAMP)                             # the head: its hair, ears, eyes and mouth
    d.rectangle([77, 74, 83, 75], fill=OH_LAMP_LO); d.rectangle([77, 76, 78, 78], fill=OH_LAMP_HI)
    d.rectangle([75, 78, 75, 82], fill=OH_LAMP_LO); d.rectangle([85, 78, 85, 82], fill=OH_LAMP_LO)
    d.point((78, 80), fill=OH_LAMP_LO); d.point((82, 80), fill=OH_LAMP_LO); d.rectangle([79, 82, 81, 82], fill=OH_LAMP_LO)
    d.rectangle([78, 85, 82, 85], fill=OH_LAMP_LO)                # the neck's shade
    for y in range(86, 98):                                       # the shoulders
        half = 9 + (y - 86) // 4
        d.rectangle([80 - half, y, 80 + half, y], fill=OH_LAMP)
        d.rectangle([80 - half, y, 80 - half + 2, y], fill=OH_LAMP_HI)
        d.rectangle([80 + half - 1, y, 80 + half, y], fill=OH_LAMP_LO)
        d.point((80 + (y - 86) // 2, y), fill=OH_LAMP_LO)         # the robe's fold
    oh_oval(d, 81, 99, 16, 5, OH_LAMP_LO); oh_oval(d, 80, 98, 16, 5, OH_LAMP)     # the folded knees
    d.rectangle([68, 94, 78, 94], fill=OH_LAMP_HI)
    d.rectangle([76, 93, 84, 96], fill=OH_LAMP_HI); d.rectangle([76, 97, 84, 97], fill=OH_LAMP_LO)   # hands in the lap
    d.rectangle([62, 104, 98, 108], fill=OH_RED_LO); d.rectangle([62, 104, 98, 104], fill=OH_RED)    # the lotus dais
    for x in range(64, 98, 5):
        d.point((x, 106), fill=OH_LAMP)
    for x0 in (58, 97):                                           # the doors folded back
        d.rectangle([x0, 67, x0 + 4, 110], fill=wood); d.rectangle([x0, 67, x0, 110], fill=wood_hi)
        d.rectangle([x0 + 4, 67, x0 + 4, 110], fill=wood_dk)
        for y in range(71, 108, 8):
            d.point((x0 + 2, y), fill=OH_LAMP)
    # ---- the plaque: gold on a dark board, DAI-BUTSU -----------------------------------------
    d.rectangle([62, 44, 97, 62], fill=OH_EAVE)
    oh_frame(d, 62, 44, 97, 62, OH_LAMP); oh_frame(d, 64, 46, 95, 60, OH_LAMP_LO)
    glyph(d, DAI, 66, 47, OH_LAMP_HI, 2); glyph(d, BUTSU, 81, 47, OH_LAMP_HI, 2)
    d.rectangle([62, 61, 97, 62], fill=OH_LAMP_LO)
    for x in (36, 120):                                           # bronze lanterns under the eave
        d.rectangle([x + 2, 61, x + 2, 63], fill=OH_EAVE)
        d.rectangle([x - 1, 64, x + 5, 64], fill=OH_BRONZE_LO)
        d.rectangle([x, 65, x + 4, 72], fill=OH_BRONZE); d.rectangle([x, 65, x, 72], fill=OH_RIDGE_HI)
        d.rectangle([x + 1, 67, x + 3, 70], fill=OH_LAMP); d.point((x + 2, 68), fill=OH_LAMP_HI)
        d.point((x + 2, 73), fill=OH_BRONZE_LO)
    # ---- the stone base and the steps, an incense urn ----------------------------------------
    d.rectangle([4, 110, 155, 122], fill=OH_STONE); d.rectangle([4, 110, 155, 110], fill=OH_STONE_HI)
    for x in range(4, 156, 19):
        d.rectangle([x, 111, x, 118], fill=OH_STONE_LO)
    for x in range(4, 156):
        if x % 2:
            d.point((x, 118), fill=OH_STONE_LO)
    d.rectangle([4, 119, 155, 122], fill=OH_STONE_LO)
    for k in range(4):
        y = 110 + k * 3
        d.rectangle([56 - k * 2, y, 103 + k * 2, y + 2], fill=OH_STONE_HI if k % 2 == 0 else OH_STONE)
        d.rectangle([56 - k * 2, y + 2, 103 + k * 2, y + 2], fill=OH_STONE_LO)
    d.rectangle([20, 104, 32, 108], fill=OH_BRONZE_LO); d.rectangle([18, 100, 34, 104], fill=OH_BRONZE)
    d.rectangle([18, 100, 34, 100], fill=OH_RIDGE_HI); d.rectangle([33, 101, 34, 104], fill=OH_BRONZE_LO)
    d.rectangle([22, 108, 23, 112], fill=OH_BRONZE_LO); d.rectangle([29, 108, 30, 112], fill=OH_BRONZE_LO)
    d.rectangle([20, 99, 32, 99], fill=OH_STONE_HI)
    for n, (x, y) in enumerate(((26, 97), (26, 96), (27, 95), (27, 94), (26, 93))):                   # its smoke
        d.point((x, y), fill=OH_STONE_HI if n % 2 else OH_PLASTER_HI)
    outline(im, NAVY)
    oh_ground(im, 7, 124, 159, 126); oh_ground(im, 157, 112, 159, 123)
    return im


def mushiko(d, x0, y0, x1, y1):
    """A mushiko-mado: slits cut in an upstairs plaster wall, dark behind."""
    d.rectangle([x0, y0, x1, y1], fill=OH_PLASTER_LO)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=OH_PLASTER)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=OH_PLASTER_HI)
    for x in range(x0 + 3, x1 - 1, 4):
        d.rectangle([x, y0 + 2, x + 1, y1 - 2], fill=OH_GLASS)
        d.rectangle([x, y0 + 2, x + 1, y0 + 2], fill=OH_EAVE)


def kenjo(d, x0, y0, x1, y1, ground, mark, fine):
    """Hakata-ori's kenjo pattern: bands of small motifs between stripes."""
    d.rectangle([x0, y0, x1, y1], fill=ground)
    for x in range(x0, x1 + 1):
        u = (x - x0) % 8
        if u in (0, 7):
            d.rectangle([x, y0, x, y1], fill=fine)
        elif u == 3 or u == 4:
            for y in range(y0, y1 + 1):
                if (y - y0) % 4 in ((0, 1) if u == 3 else (2, 3)):
                    d.point((x, y), fill=mark)


def cedar_lattice(d, x0, y0, x1, y1, lit=False, pal=OH_CEDAR):
    """Fine bars (cedar, or `pal`) over dark glass, or over paper in the lamp's dim gold."""
    base, hi, lo, dk = pal
    d.rectangle([x0, y0, x1, y1], fill=OH_LAMP if lit else OH_GLASS)
    if lit:
        d.rectangle([x0, y1 - (y1 - y0) // 3, x1, y1], fill=OH_LAMP_LO)
    else:
        d.rectangle([x0, y0, x1, y0 + 2], fill=OH_GLASS_LO)
    for x in range(x0, x1 + 1, 2):
        d.rectangle([x, y0, x, y1], fill=base if (x // 2) % 4 else hi)
    d.rectangle([x0, y0, x1, y0], fill=lo); d.rectangle([x0, (y0 + y1) // 2, x1, (y0 + y1) // 2], fill=lo)
    d.rectangle([x0, y1, x1, y1], fill=dk)


def ori_shop():
    """A Hakata-ori merchant's front: silver-grey tile seen from above, white
    plaster with mushiko slits upstairs, unpainted cedar lattice below, bolts
    of obi cloth behind the show window's dark glass."""
    im, d = canvas(4, 4)                 # 128 x 128
    cedar, cedar_hi, cedar_lo, cedar_dk = OH_CEDAR
    oh_roof(im, 4, 36, (7, 120), (2, 125), ROOF_LIT)
    d.rectangle([6, 37, 121, 61], fill=OH_PLASTER)
    d.rectangle([6, 37, 121, 38], fill=OH_PLASTER_LO)             # the eave's shade
    d.rectangle([6, 39, 6, 61], fill=OH_PLASTER_HI); d.rectangle([118, 39, 121, 61], fill=OH_PLASTER_LO)
    mushiko(d, 12, 44, 44, 58); mushiko(d, 84, 44, 116, 58)
    # the shop board: cedar, the name in indigo kana
    d.rectangle([48, 42, 80, 60], fill=cedar_hi)
    d.rectangle([49, 43, 79, 43], fill=OH_PLASTER); d.rectangle([49, 59, 79, 59], fill=cedar)
    oh_frame(d, 48, 42, 80, 60, cedar_dk)
    kana(d, ['ha', 'ka', 'ta'], 53, 44, OH_BLUE); kana(d, ['o', 'ri'], 57, 52, OH_RED_LO)
    oh_roof(im, 62, 76, (5, 122), (1, 126), ROOF_LIT)             # the pent roof
    # ---- the ground floor ------------------------------------------------------------------
    d.rectangle([6, 77, 121, 122], fill=cedar_dk)
    d.rectangle([6, 77, 121, 78], fill=OH_TIMBER[2])              # the pent's shade
    timber_posts(d, (6, 60, 92, 118), 79, 122, OH_CEDAR)
    # the show window (cells 0-1): bolts of obi in kenjo stripes behind the glass, one unrolled
    d.rectangle([11, 80, 58, 112], fill=NAVY)
    pane(d, 12, 81, 57, 111, 13)
    d.rectangle([31, 83, 38, 83], fill=OH_EAVE); d.rectangle([32, 84, 37, 86], fill=OH_LAMP)   # the window's lamp
    d.rectangle([33, 85, 36, 85], fill=OH_LAMP_HI)
    obis = ((OH_BLUE, OH_PLASTER_HI, OH_BLUE_HI), (OH_RED_LO, OH_LAMP_HI, OH_RED), (OH_PLASTER, OH_RED, OH_PLASTER_LO),
            (OH_BRONZE, OH_PLASTER, OH_RIDGE), (OH_LAMP, cedar_dk, OH_LAMP_HI), (NAVY, OH_LAMP_HI, OH_BLUE))
    for i, (g, m, f) in enumerate(obis):
        x = 14 + i * 7
        kenjo(d, x, 89 + (i % 2) * 2, x + 5, 106, g, m, f)
        d.rectangle([x, 106, x + 5, 108], fill=cedar_lo)
    kenjo(d, 12, 104, 57, 110, OH_PLASTER, OH_BLUE, OH_RED)
    d.rectangle([12, 111, 57, 111], fill=OH_GLASS_LO)
    oh_planks(d, 10, 113, 59, 122, OH_CEDAR, 3)
    # the door (cell 2): a long indigo noren with the kenjo band
    d.rectangle([64, 79, 91, 122], fill=OH_GLASS)
    cedar_lattice(d, 65, 98, 77, 121, True); cedar_lattice(d, 79, 98, 90, 121, True)
    oh_noren(d, 64, 80, 91, 100, OH_BLUE, OH_BLUE_HI, NAVY, (71, 78, 85))
    d.rectangle([65, 94, 90, 94], fill=OH_BLUE_HI)
    for x in range(65, 91, 2):
        d.point((x, 96), fill=OH_PLASTER_HI)
    oh_oval(d, 78, 87, 4, 4, OH_PLASTER_HI); oh_oval(d, 78, 87, 3, 3, OH_BLUE)    # the house's crest
    d.rectangle([76, 87, 80, 87], fill=OH_PLASTER_HI); d.rectangle([78, 85, 78, 89], fill=OH_PLASTER_HI)
    # cell 3: cedar lattice, a paper lantern hung before it, a tub of thread spools
    cedar_lattice(d, 97, 80, 116, 108)
    d.rectangle([109, 79, 109, 93], fill=OH_EAVE)
    d.rectangle([105, 94, 113, 107], fill=OH_EAVE)
    d.rectangle([106, 96, 112, 105], fill=OH_LAMP); d.rectangle([106, 96, 106, 105], fill=OH_LAMP_HI)
    d.rectangle([108, 98, 110, 103], fill=OH_LAMP_HI); d.rectangle([112, 96, 112, 105], fill=OH_LAMP_LO)
    d.rectangle([96, 109, 117, 122], fill=cedar); d.rectangle([96, 109, 117, 109], fill=cedar_hi)
    d.rectangle([96, 121, 117, 122], fill=cedar_lo)
    for i, x in enumerate((98, 104, 110)):
        d.rectangle([x, 112, x + 4, 119], fill=(OH_RED, OH_BLUE_HI, OH_LAMP)[i])
        d.rectangle([x, 112, x + 4, 112], fill=OH_PLASTER_HI); d.rectangle([x, 119, x + 4, 119], fill=cedar_dk)
    d.rectangle([4, 122, 123, 123], fill=OH_STONE_LO); d.rectangle([4, 122, 123, 122], fill=OH_STONE)
    outline(im, NAVY)
    oh_ground(im, 4, 125, 127, 127)
    return im


def cracker(d, x, y, r=3, nori=True):
    """A rice cracker: glazed gold, lit from the upper left, a strip of nori."""
    oh_oval(d, x, y, r, r, OH_LAMP_LO)
    oh_oval(d, x, y, r - 1, r - 1, OH_LAMP)
    d.point((x - 1, y - r + 1), fill=OH_LAMP_HI); d.point((x - r + 1, y - 1), fill=OH_LAMP_HI)
    if nori:
        d.rectangle([x - r + 1, y, x + r - 1, y], fill=OH_BRONZE_LO)


def senbei_shop():
    """A rice-cracker shop: silver-grey tile seen from above, dark slatted
    timber upstairs with a great cracker for a sign, the toasting griddle open
    to the street."""
    im, d = canvas(3, 4)                 # 96 x 128
    wood, wood_hi, wood_lo, wood_dk = OH_TIMBER
    oh_roof(im, 4, 35, (6, 89), (2, 93), ROOF_LIT)
    for x in range(5, 91):
        d.rectangle([x, 36, x, 63], fill=(wood, wood_lo, wood_dk)[(x - 5) % 3])
    d.rectangle([5, 36, 90, 37], fill=wood_dk)                    # the eave's shade
    d.rectangle([5, 38, 5, 63], fill=wood_hi)
    # the sign: a cracker a yard across, glazed, with its strip of nori
    oh_oval(d, 47, 51, 14, 14, OH_LAMP_LO); oh_oval(d, 46, 50, 13, 13, OH_LAMP)
    d.rectangle([40, 39, 46, 39], fill=OH_LAMP_HI); d.rectangle([36, 41, 39, 41], fill=OH_LAMP_HI)
    d.rectangle([34, 44, 34, 46], fill=OH_LAMP_HI)
    for i in range(16):
        x, y = 38 + h3(i, 2, 5) % 19, 42 + h3(i, 7, 6) % 19
        d.point((x, y), fill=OH_LAMP_LO if i % 2 else OH_LAMP_HI)
    d.rectangle([33, 47, 61, 55], fill=OH_BRONZE_LO); d.rectangle([33, 47, 61, 47], fill=OH_BRONZE)
    kana(d, ['se', 'n'], 37, 48, OH_PLASTER_HI)
    # upright boards either side: se-n / be-i
    for x0, names in ((11, ['se', 'n']), (70, ['be', 'i'])):
        d.rectangle([x0, 40, x0 + 12, 62], fill=OH_PLASTER)
        oh_frame(d, x0, 40, x0 + 12, 62, wood_dk)
        d.rectangle([x0 + 1, 41, x0 + 1, 61], fill=OH_PLASTER_HI); d.rectangle([x0 + 11, 41, x0 + 11, 61], fill=OH_PLASTER_LO)
        kana(d, names, x0 + 3, 43, OH_RED_LO, 1, True)
    oh_roof(im, 64, 77, (4, 91), (1, 94), ROOF_LIT)               # the pent roof
    # ---- the open front (cells 0-1): the griddle, jars, the keeper ---------------------------
    d.rectangle([5, 78, 90, 122], fill=wood_dk)
    timber_posts(d, (5, 58, 87), 78, 122, OH_TIMBER)
    d.rectangle([9, 80, 57, 104], fill=OH_GLASS); d.rectangle([9, 80, 57, 81], fill=OH_EAVE)
    d.rectangle([30, 80, 36, 80], fill=OH_EAVE); d.rectangle([31, 81, 35, 83], fill=OH_LAMP)       # the shop's lamp
    d.rectangle([32, 82, 34, 82], fill=OH_LAMP_HI)
    d.rectangle([14, 85, 19, 90], fill=OH_PLASTER); d.rectangle([14, 84, 19, 85], fill=OH_EAVE)    # the keeper
    d.rectangle([14, 85, 14, 86], fill=OH_EAVE); d.rectangle([19, 86, 19, 90], fill=OH_PLASTER_LO)
    d.point((15, 87), fill=OH_EAVE); d.point((18, 87), fill=OH_EAVE)
    d.rectangle([12, 91, 21, 103], fill=OH_BLUE)
    d.rectangle([15, 91, 18, 97], fill=OH_PLASTER_HI); d.rectangle([21, 92, 21, 103], fill=NAVY)
    for i, x in enumerate((28, 38, 48)):                          # glass jars of crackers on the back shelf
        d.rectangle([x, 86, x + 7, 96], fill=OH_STONE); d.rectangle([x + 1, 87, x + 6, 95], fill=OH_EAVE)
        d.rectangle([x, 86, x, 96], fill=OH_STONE_HI)
        d.rectangle([x + 1, 85, x + 6, 86], fill=(OH_RED, OH_BRONZE, OH_BLUE)[i])
        cracker(d, x + 3, 90, 2, False); cracker(d, x + 4, 94, 2, i % 2 == 0)
    d.rectangle([26, 97, 57, 97], fill=wood)
    # the charcoal griddle on the counter
    d.rectangle([9, 104, 57, 108], fill=wood); d.rectangle([9, 104, 57, 104], fill=wood_hi)
    d.rectangle([22, 99, 54, 104], fill=OH_EAVE); d.rectangle([22, 99, 54, 99], fill=OH_STONE_LO)
    for x in range(23, 54, 2):
        d.point((x, 103), fill=OH_RED_HI if (x // 2) % 3 else OH_LAMP_HI)
    for x in (26, 34, 42, 50):
        cracker(d, x, 99, 3)
    oh_planks(d, 9, 109, 57, 122, OH_TIMBER)
    d.rectangle([9, 109, 57, 109], fill=wood_dk)                  # the counter's shade
    d.rectangle([14, 111, 34, 120], fill=OH_PLASTER)              # a paper price list
    d.rectangle([14, 111, 14, 120], fill=OH_PLASTER_HI); d.rectangle([34, 111, 34, 120], fill=OH_PLASTER_LO)
    for y in (113, 116, 118):
        d.rectangle([16, y, 31, y], fill=wood_lo)
    # the door (cell 2): a persimmon noren over cedar doors
    d.rectangle([63, 80, 86, 122], fill=OH_GLASS)
    cedar_lattice(d, 64, 97, 74, 121, True, OH_TIMBER); cedar_lattice(d, 76, 97, 85, 121, True, OH_TIMBER)
    oh_noren(d, 63, 81, 86, 97, OH_RED, OH_RED_HI, OH_RED_LO, (71, 79))
    cracker(d, 75, 87, 3)
    d.rectangle([3, 122, 92, 123], fill=OH_STONE_LO); d.rectangle([3, 122, 92, 122], fill=OH_STONE)
    for n, (x, y) in enumerate(((30, 96), (30, 95), (31, 94), (31, 93), (44, 95), (44, 94), (45, 93), (45, 92))):   # the griddle's steam
        d.point((x, y), fill=OH_STONE_HI if n % 2 else OH_PLASTER_HI)
    outline(im, NAVY)
    oh_ground(im, 3, 125, 95, 127)
    return im
```

## Appendix B: `gamev2/tools/tests/fukuoka-oldhakata-art.test.js`

```js
// Issue #360 (part of #291): Old Hakata's Tochoji hall, Hakata-ori shop and rice-cracker shop are drawn in the
// GuttyKreum house look (docs/generators-and-checks.md): pixel-doubled, the sheets' colours only, a navy
// silhouette with its shadow on the ground, dark glass, lamps in dim gold where PIECES says they glow.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    // key: [cols, rows, the glow spots of PIECES (x, y in cells from the sprite's top-left)]
    const HOUSES = {
        'fukuoka-tochoji-hall_0_0': [5, 4, [[2.5, 2.7], [1.3, 2.55], [3.65, 2.55], [1.2, 2.15], [3.8, 2.15], [2.5, 1.65]]],
        'fukuoka-hakata-ori-shop_0_0': [4, 4, [[1.05, 3.0], [2.4, 3.4], [3.4, 3.2]]],
        'fukuoka-senbei-shop_0_0': [3, 4, [[1.0, 2.9], [1.2, 3.2], [2.35, 3.35]]],
    };
    const load = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `${key}.png`)));
    const sheets = () => {
        const colours = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) colours.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        return colours;
    };

    test('Old Hakata houses: sizes kept, pixel-doubled, a navy silhouette, a shadow of 2a3151 at alpha 90 (#360)', () => {
        for (const [key, [cols, rows]] of Object.entries(HOUSES)) {
            const { width: w, height: h, data } = load(key);
            assert.deepStrictEqual([w, h], [cols * 64, rows * 64], key);
            const at = (x, y) => (y * w + x) * 4;
            const solid = (x, y) => x >= 0 && y >= 0 && x < w && y < h && data[at(x, y) + 3] === 255;
            let shadow = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                const i = at(x, y), a = data[i + 3];
                assert.strictEqual(data.readUInt32BE(i), data.readUInt32BE(at(x - x % 2, y - y % 2)), `${key}: (${x},${y}) is not in a 2x2 block`);
                assert.ok(a === 0 || a === 255 || (a === 90 && hex(data, i) === '2a3151'), `${key}: (${x},${y}) alpha ${a}`);
                if (a === 90) shadow++;
                if (a === 255 && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => !solid(x + dx, y + dy))) {
                    assert.strictEqual(hex(data, i), '172459', `${key}: (${x},${y}) is on the silhouette and not navy`);
                }
            }
            assert.ok(shadow > 0, `${key}: no shadow on the ground`);
        }
    });

    test('Old Hakata houses: the sheets\' colours, 24 at most, none on half the sprite, kawara, dark glass, a lamp at every glow spot (#360)', () => {
        const pack = sheets();
        for (const [key, [, , spots]] of Object.entries(HOUSES)) {
            const { width: w, height: h, data } = load(key);
            const counts = new Map();
            let opaque = 0;
            for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) { opaque++; counts.set(hex(data, i), (counts.get(hex(data, i)) || 0) + 1); }
            assert.deepStrictEqual([...counts.keys()].filter((c) => !pack.has(c) || c === 'ffffff' || c === '000000'), [], `${key}: colours not the sheets'`);
            assert.ok(counts.size <= 24, `${key}: ${counts.size} colours`);
            for (const [c, n] of counts) assert.ok(n * 2 < opaque, `${key}: ${c} covers half the sprite`);
            for (const c of ['395050', '2c2d51', 'c6a663', 'f3d890']) assert.ok(counts.has(c), `${key}: no ${c}`);
            // the roof is kawara, not a front elevation: the tile colour fills the top cell row more than any wall colour
            let tile = 0;
            for (let y = 0; y < 64; y++) for (let x = 0; x < w; x++) if (data[(y * w + x) * 4 + 3] === 255 && ['395050', '434857', '53596d'].includes(hex(data, (y * w + x) * 4))) tile++;
            assert.ok(tile > w * 64 / 4, `${key}: the top row of cells is not tiled (${tile})`);
            for (const [sx, sy] of spots) {
                let lamp = false;
                for (let y = Math.max(0, sy * 64 - 24 | 0); y < Math.min(h, sy * 64 + 24) && !lamp; y++) {
                    for (let x = Math.max(0, sx * 64 - 24 | 0); x < Math.min(w, sx * 64 + 24); x++) {
                        if (['c6a663', 'f3d890', 'd16b56'].includes(hex(data, (y * w + x) * 4))) { lamp = true; break; }
                    }
                }
                assert.ok(lamp, `${key}: no lamp at the glow spot (${sx}, ${sy})`);
            }
        }
    });
};
```
