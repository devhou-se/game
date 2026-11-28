# Design: Canal City's atrium art in the house look (#315, part 1 of 3 of #294)

## Context

`gamev2/tools/generate_mall_art.py` draws the 23 `mall-in-*` sprites of Canal City's atrium (room
`MallFukuoka1`, the only room that places them). They predate the house look ("House look: GuttyKreum" in
`gamev2/docs/generators-and-checks.md`): 116 of their 129 opaque colours are in no GuttyKreum sheet, colours
are blended at run time (`mix()`), every shop window and gallery unit is lit yellow, the pier lamps are lit
globes, the palm's fronds are polygons, the fountain is stacked ellipses, and the ripples come from `random`.
(The outline is already the pack's navy, through the pub's `INK`.) The canal in the street outside was redrawn for #358
(`fukuoka-canal*` in `generate_fukuoka_town_art.py`), so the canal no longer matches itself across the door.

Outcome: the same 23 keys at the same sizes, anchors and depth biases, redrawn (shape and shading, not a
recolour) in pack colours with a navy outline, dark glass with a slanted glare, unlit dim-gold lamps and
lanterns, a canal that is the street's canal, and tops shown where the piece has one. No map, config or
placement change; `generate_mall.py` is not touched.

A prototype of the whole tool was drawn and run at this stage on `aa5e2bad` (Pillow 11.3.0). It is **not
committed**: it is Appendix A, to be pasted in. Its renders are on the ticket (`315-*.png`), not in the repo.
With it, on a scratch copy: the five checks pass (`test_game.js` 637 with the new test), `check_generators.py`
shows no DRIFT, and `config.json` comes out byte-identical.

## Approach

Rewrite the tool in place, keeping its structure (`paving`, `_canal`/`canal`, `bridge`, `fountain`, `palm`,
`_level`, `wall_pier`, the window displays, the `FRONTS` table, one `front()`, `sprites()` in the same key
order, `DEPTH_BIAS`, `LOOK_UP`, `__main__`) so `mall.test.js`'s source assertions still hold.

- **Shared helpers, not copies**: the frame, canvas, font and `register()` stay
  `generate_pub_art`'s (`C, new, text, latin, wall_side, wall_front, threshold, doorlight, register`; the
  test requires it); `pane` and `speck` from `generate_sendai_art`; `rgb` and `outline` from `house_look`
  (#279). The pub's colour constants, `mix`, `box`, `bar`, `post` and `shadow`, and `random`, are no longer
  imported. Local helpers follow `generate_flinders_art.py`: `R` (rectangle), `block` (outlined, lit top/left,
  shaded bottom/right), `cast` with a `DOWN` table (a shade is the next colour down the ramp), `half`/`oval`/
  `ball` (ovals by rows with `math.isqrt`).
- **Drawing rules**: rectangles and points only; no `ellipse`, `polygon`, `line`, `arc`; no `mix()`, `round()`
  or `random`. The balcony's bow is an integer formula giving the old 0..3 curve.
- **Outline** `172459` (the pack's navy, as the pub's and the concourse's interiors), passed to `outline()` for
  the palm; ground pieces (floors, canal cells) have none.
- **Nothing lit**: windows are `pane()` (`2c2d51`, glare `4b6396`, head `2a3151`) with the displays redrawn in
  front; the open doorways are dark; pier lamps and lanterns are `c6a663` with a small `f3d890` core. The room
  has no `Glows` rows and is not darkened at night, so day and `?tod=night` look the same (checked).
- **The canal is #358's**: the same hexes and the same brick and ripple rules as `canal_wall_px` / `water_px`,
  written locally (the street tool must not know the room, and this tool does not import it). The ripples are
  indexed by the canal's own row, so cells and the fountain's backdrop line up.
- **Tops shown**: the galleries' walkway floors, the awnings' tops over a shaded valance, tiled pent roofs
  over the two noren shops, the quay's kerb and coping, the basin's and bowl's rims over their walls, the
  tub's rim. The back wall itself stays an elevation, as every interior's back wall is.
- **Exported names** are kept (`TEAL*`, `TERRA*`, `COPING*`, `QUAY_LINE`, `WATER_SHADE`, `PAVE*`, `DECK*`,
  `LEAF*`, `TRUNK*`, `PANE*`, `ATRIUM`, `GALLERY`, `SOFFIT`, `PLINTH`, `BACK*`, `UNITS`); values change. No
  other tool imports any of them (checked by grep), so there is no importer to rerun.

Palette (55 opaque colours over the 23 sprites, every one in the sheets):

| Use | Hexes |
|---|---|
| outline; frame void (pub's) | `172459`; `080d16` |
| stone, paving, kerb | `fafcfd` `e4cecc` `e6d6cd` `d7b6ab` `be9e8c` `8e7366` |
| terracotta, brick, coping | `e78d7b` `d16b56` `aa4d31` `8a3a22` |
| water, jets | `b1dfdc` `4a9488` `3f827f` `334b53`; `fafcfd` `bbe9ff` |
| timber, trunk, wood | `d7b6ab` `bb8971` `aa775f` `86624f`; `a68777` `7f513b` `594b45` `5a3827` |
| fronds | `b1dfdc` `93c297` `83af6f` `508582` `425faa` `3c396d` |
| dark glass; rail glass | `2c2d51` `4b6396` `2a3151`; `fafcfd` `bfd2db` `a0bbc2` |
| lamp gold | `f3d890` `c6a663` `a7843b` |
| steel, white | `d1e2eb` `a4b0b5` `656e92`; `dae2e4` |
| doorway, pent roof | `2a2636` `47485d` `1b1e2a`; `646e86` `434857` `2e4040` |
| signs and displays | `314b8e` `588cc6` `395050` `d78bc1` `ffe2e0` `bb6479` `7db9fa` `e3c587` |
| translucent | `2a3151` at alpha 90 (the palm's shade only); doorlight `e4cecc` at 28/56/84/112 (pub's, unchanged) |

## Changes

### `gamev2/tools/generate_mall_art.py`

Replace the file with Appendix A. What each piece becomes (half-size pixels, 32 a cell):

- **floor-a / floor-b**: four 16px slabs, checkered `e6d6cd`/`e4cecc`, a `d7b6ab` joint along each slab's top
  and left, a lit row and column inside it, a few `speck()` grains; `a` has the diamond (rows, half-width
  `5 - |dy|`) in terracotta, lit upper edges, shaded lower, a 4px shade on the stone.
- **side-w/-e, wall-front, threshold-w/-e, doorlight**: still the pub's functions; only `ATRIUM` changes (pack
  cream `e4cecc`/`fafcfd`/`d7b6ab`, terracotta `d16b56`/`e78d7b`/`aa4d31`). `doorlight` does not change.
- **canal-n**: row 0 joint, rows 1-4 cream kerb (joints every 16), 5-8 red coping, 9 its shade, 10-21 three
  brick courses (the lowest a tone down), 22-23 `334b53`, 24-31 water. **canal**: water. **canal-s**: water to
  row 19, row 20 a broken `b1dfdc` waterline, 21-24 coping, 25-31 kerb. `-b` shifts the ripples 8px.
- **bridge**: 4-row boards (lit top, patchy body by `speck`, dark gap, nail heads) between navy-edged
  terracotta rails with cream caps at y 0, 30, 62, 90; cream steps at both banks; a 2px `334b53` shade east.
- **fountain**: the three canal rows behind; a basin by integer ovals centred (64,49), 52x24: its shade on the
  water, a navy ring, four rows of terracotta wall under a cream rim with joints, the pool (`3f827f` under the
  rim's shade, `4a9488` beyond, `b1dfdc` ripples), the raised bowl built the same way, seven jets at rest
  (2px column, falling head, a ring at the foot) where they stood.
- **palm**: seven tapering blades from the crown (far ones first, down the ramp; the lower left ones palest),
  a ringed trunk, a tapered tub with a lit rim, `outline()`, then the floor shade on clear pixels only.
- **wall-pier**: flat gallery levels behind; the pier x5..26 in cream with two lit columns left and two shaded
  right, stone joints, the balconies' bands round it, capital and foot as `block`s, an unlit lamp (bracket,
  gold `ball`, 2x2 core) casting a shade on the stone; `_cornice`, `_plinth`.
- **front-\***: per level (`_level`, rows from its top): 0-2 ceiling shade, 3-10 small fronts (2 rows of
  sign in a pack pair, dark `pane`), 11..14+bow the walkway floor with slab joints, a steel handrail, 5 rows of
  pale glass rail with a glint and posts, the 8-row balcony (navy, terracotta, cream stripe, terracotta, navy),
  shade. Ground floor: sign `block` in the shop's colours with the name in `latin(8)` and a 1px drop shadow
  (MODE navy, TOYS red, OKONOMI wood, CAFE green, RAMEN dark red with `c6a663` letters); windows at the same
  x (5..49, 78..122) as dark panes with the same displays redrawn (coats on mannequins; capsule machines with
  dark globes; the bear and three plushies; cook, griddle, stools and menu strips; pastry case, espresso
  machine, an unlit hanging lamp over a table for two; bowls, steam and a red lantern; the escalator and a
  `5F` card), so the bump texts in `Interactions.js` still describe them; an open dark doorway x54..73 with a
  dark transom, down through the plinth; fashion, toys and cafe keep striped scalloped awnings (lit top row,
  valance in shade, 3 rows of cast shade); okonomiyaki and ramen get a ribbed dark-tile pent roof with three
  noren panels and two paper lanterns (gold, red); the cafe keeps its rope between gold posts.

`sprites()`, `DEPTH_BIAS`, `LOOK_UP` and `__main__` are as they were (canal variants now take a ripple shift
instead of a seed).

### `gamev2/assets/sprites/mall-in-*_0_0.png`

Rerun from `gamev2/`: `python3 tools/generate_mall_art.py`. 22 PNGs change (all but `doorlight`).
`config.json` must come out byte-identical: if `git diff` shows it, something moved; fix the tool, do not
commit the diff. Do not run `generate_mall.py`, `config_to_tiled.py` or `make_worldmap.py` (interiors are not
on the world map; `check_generators.py` confirms nothing is stale).

RGBA hashes of the prototype's output, to check a paste against
(`hashlib.sha256(Image.open(p).convert('RGBA').tobytes()).hexdigest()[:12]`):

| Piece | Size | Hash | Piece | Size | Hash |
|---|---|---|---|---|---|
| `bridge` | 128x192 | `94caa2fbe841` | `front-okonomiyaki` | 256x320 | `032f78e562d1` |
| `canal-a` | 64x64 | `0b3c1e4b0455` | `front-ramen` | 256x320 | `ce87b85cde58` |
| `canal-b` | 64x64 | `25c680e08573` | `front-toys` | 256x320 | `fc9eb916a683` |
| `canal-n-a` | 64x64 | `a39fa11109d6` | `palm` | 64x128 | `47222ffb8333` |
| `canal-n-b` | 64x64 | `e104413e1f39` | `side-e` | 64x64 | `7d06b93ba3a9` |
| `canal-s-a` | 64x64 | `41c518f1a2eb` | `side-w` | 64x64 | `b86c0e31d135` |
| `canal-s-b` | 64x64 | `0a126295c823` | `threshold-e` | 64x64 | `0d50e87e2348` |
| `doorlight` | 128x192 | `5185a246088b` | `threshold-w` | 64x64 | `e7c036d9d346` |
| `floor-a` | 64x64 | `e6c0267e206f` | `wall-front` | 64x64 | `8974c796e859` |
| `floor-b` | 64x64 | `35ee592fa7f4` | `wall-pier` | 64x320 | `833734de2dc9` |
| `fountain` | 256x192 | `26ffedb6bbd8` | `front-cafe` | 256x320 | `99c7939335b2` |
| `front-fashion` | 256x320 | `98193e4c4239` | | | |

A hash that differs after a sibling changed `pane`, `speck`, `outline` or the pub's frame is not an error:
look at the render instead.

### `gamev2/tools/tests/mall.test.js`

Add the test in Appendix B before the closing `};` (written and run on the prototype; it fails on today's
art at `wall-pier: #fff6e0`). It holds the 23 sizes, the palette, the alpha rules, the navy outline on every
piece that stands up, dark glass and dim gold on each shopfront and the pier, the canal's three key hexes,
and that the source has no `ellipse`/`polygon`/`line`/`arc`/`mix(`/`round(`/`random`. Existing tests are not
edited.

### `gamev2/docs/landmarks-and-towns.md`

- The canal bullet ("teal water, cream coping with a terracotta band and brick quay, as the street canal …
  drew for #219 before its house-look redraw (#358; the mall's own redraw is #315)"): say instead that it is
  teal water under a red coping, a brick quay wall and a cream kerb, in the colours and pixel rules of the
  street canal (`fukuoka-canal*`, #358), whose sprites are still not registered or placed here.
- The mall's **Art** bullet: add that the sprites are in the house look (#315): GuttyKreum colours only, a
  navy `172459` outline, dark glass in every window, lamps and lanterns unlit in `c6a663`, `pane`/`speck`
  from `generate_sendai_art.py` and `rgb`/`outline` from `house_look.py`, held by `mall.test.js`.

## Data and interfaces

None. No key, size, anchor, `depthBias`, `tileNames`, `lookUp` entry, room, layer or bump rule changes.
Rooms touched: none (`MallFukuoka1` only shows the new art).

## Tests

From `gamev2/`:

- `node tools/test_game.js` (637 with the new test), `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py` (no DRIFT; `generate_mall_art.py reproduces
  the sprites`), `python3 tools/sync_cities.py --check`.
- `git diff --stat`: the tool, the test, the doc and 22 PNGs; not `config.json`, not `tiled/`.
- Look: `node tools/play.js render MallFukuoka1 out.png` before and after, and
  `python3 tools/generate_mall_art.py --preview sheet.png`.
- Browser, desktop and a phone size, day and `?tod=night` (the shop windows were lit, so night must be looked
  at: nothing should glow). `tools/browser/regress.js` (its `phone-landscape-atrium-wall` step walks this
  wall), or say it was not run. It was not run at design stage; the prototype was only opened in Chromium at
  1280x800 and 844x390, day and night, with no page errors.
- In the summary, say what still reads flat. On the prototype: the back wall is still an elevation (gallery
  levels, shop faces, piers), as an interior's back wall is; only its walkways, awnings and pent roofs show a
  top. The side walls and front wall are the pub's frame, unchanged in shape.

Commit: `gamev2: … (#294)`, as the ticket asks.

## Risks and open questions

- **The floor turns from yellow-cream to the pack's pink-cream** (`e4cecc`), the outside quay's stone. The
  `station-bench*` and `station-planter-*` pieces the room also places are the station kit's and are not part
  of this ticket; they will look older than the room until their own redraw.
- **The galleries' rails are pale glass** (`bfd2db`), not dark: a rail you see the walkway through, not a
  window. If the owner wants every pane dark, set `PANE_HI, PANE, PANE_LO` to `4b6396`, `2c2d51`, `2a3151`
  and add them to `DOWN`; nothing else depends on it.
- **Borrowed helpers**: a later change to `pane`, `speck`, `outline` or the pub's frame changes these sprites;
  `check_generators.py` reports it as DRIFT for this tool, which is the signal to rerun it.
- **Rare sheet colours**: `4a9488` (the street canal's ripple tone too) and `e6d6cd` (the paving's second
  slab tone) are in the sheets but uncommon. If the paving's checker reads wrong, `PAVE_ALT` is the one value
  to change.
- The sign text is still `PressStart2P` through the pub's `text()`, as before; nothing new depends on a font.

## Appendix A: `gamev2/tools/generate_mall_art.py`, complete

The prototyped file, as run. Paste it over the existing one.

```python
#!/usr/bin/env python3
"""generate_mall_art.py — everything inside Canal City's atrium in Fukuoka
(issue #217), in the house look (#294, #315).

Drawn the way tools/generate_seven_eleven_art.py, the pub of
tools/generate_sendai_art.py and tools/generate_flinders_art.py are: every
colour is one the GuttyKreum sheets use (art-source/GuttyKreum), the outline is
the pack's navy, not black, glass is the pack's dark window with a slanted
glare, and nothing is lit: a lamp or a lantern is the pack's dim gold. Light
comes from the upper left; a piece is lit along its top and left, shaded along
its bottom and right, and casts its shade down and to the right in the next
colour down the ramp of what it falls on. Drawn at half size (32px a cell) and
pixel-doubled, with rectangles and points only (no Pillow ellipse, polygon,
arc or slanted line, which move by a pixel between Pillow versions), and no
colour is worked out at run time. Nothing is random and the only text (the
shops' signs) is set in the game's own font, so a re-run draws the same pixels.

The frame (the side walls, the front wall, the doorway, the light through it),
the canvas, the font and register() are tools/generate_pub_art.py's; `pane`
and `speck` are tools/generate_sendai_art.py's; `rgb` and `outline` are
tools/house_look.py's.

The room is the inside of `canal-city`: cream stone and terracotta, the canal
through the middle of the floor, the galleries stacked over the shops. The
canal is the one tools/generate_fukuoka_town_art.py draws for the street
outside (`fukuoka-canal*`, #358): its teal water, its red coping and brick
wall, its cream quay, in the same colours. All sprites are `mall-in-<piece>`:
  floor-a / floor-b       pale stone paving (a: a terracotta diamond set in it)
  side-w / side-e         the side walls seen along their length
  wall-front              the front wall's head from inside
  threshold-w / -e        the doorway's two cells; doorlight: daylight through it (2x3, flat)
  wall-pier               1x5 a pier of the back wall, banded where the galleries meet it,
                          a lamp (not lit) at head height
  front-fashion / -toys / -okonomiyaki / -cafe / -ramen
                          4x5 a shopfront under two gallery levels, each seen from a little
                          above: small dark-glass fronts at the back, the walkway's floor,
                          a glass rail, the terracotta balcony bowing out; under them the
                          sign, an awning (or a tiled pent roof and a noren), a dark window
                          either side of an open doorway (bump the shop)
  canal-n-a / -n-b        the north quay: kerb, coping, the brick wall under it, water
  canal-a / -b            water
  canal-s-a / -s-b        water, the south quay's coping and kerb
  bridge                  2x3 a timber deck between terracotta rails, lying flat over the
                          canal (walked on: depthBias -200, as dazaifu-bridge)
  fountain                4x3 the canal with the fountain's basin in it, the jets at rest
                          (bump it)
  palm                    1x2 a palm in a terracotta tub

Run from gamev2/:  python3 tools/generate_mall_art.py [--preview out.png]
Needs Pillow. Registers the sprites in config.json spriteMetadata + tileNames,
and the back wall's pieces in game.lookUp.sprites (issue #258).
"""
import json
import math
import sys

from generate_pub_art import C, new, text, latin, wall_side, wall_front, threshold, doorlight, register
from generate_sendai_art import pane, speck
from house_look import rgb, outline

# the GuttyKreum colours the room is drawn in
EDGE = rgb('172459')                                                         # the outline: the pack's navy
# the canal's are tools/generate_fukuoka_town_art.py's (CW_*, K_*, Q_*, DECK_*, JET_*): the water inside is the water outside
TEAL_HI, TEAL_LT, TEAL, TEAL_LO = rgb('b1dfdc'), rgb('4a9488'), rgb('3f827f'), rgb('334b53')
TERRA_HI, TERRA, TERRA_LO, TERRA_DK = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')
COPING_HI, COPING, COPING_SH, COPING_DK = rgb('fafcfd'), rgb('e4cecc'), rgb('d7b6ab'), rgb('be9e8c')
STONE_DK = rgb('8e7366')
QUAY_LINE, WATER_SHADE = TERRA_DK, TEAL_LO
PAVE, PAVE_ALT, PAVE_HI, PAVE_DK = COPING, rgb('e6d6cd'), COPING_HI, COPING_SH
DECK_HI, DECK, DECK_LO, DECK_DK = rgb('d7b6ab'), rgb('bb8971'), rgb('aa775f'), rgb('86624f')
JET_HI, JET = rgb('fafcfd'), rgb('bbe9ff')
LEAF_PALE, LEAF_HI, LEAF_MID, LEAF, LEAF_BLUE, LEAF_DK = (rgb(h) for h in ('b1dfdc', '93c297', '83af6f', '508582', '425faa', '3c396d'))
TRUNK_HI, TRUNK, TRUNK_DK = rgb('a68777'), rgb('7f513b'), rgb('594b45')
GLASS, GLARE = rgb('2c2d51'), rgb('4b6396')                                # a window: tools/generate_sendai_art.py's pane()
PANE_HI, PANE, PANE_LO = rgb('fafcfd'), rgb('bfd2db'), rgb('a0bbc2')         # the galleries' glass rails, the floor seen through them
STEEL_HI, STEEL, STEEL_LO = rgb('d1e2eb'), rgb('a4b0b5'), rgb('656e92')
LAMP_HI, LAMP, LAMP_LO = rgb('f3d890'), rgb('c6a663'), rgb('a7843b')         # not lit: the pack's dim gold
DARK, DARK_HI, BLACK = rgb('2a2636'), rgb('47485d'), rgb('1b1e2a')           # through an open door
ROOF_HI, ROOF, ROOF_LO = rgb('646e86'), rgb('434857'), rgb('2e4040')         # a pent roof's tiles, seen from above
SHADE = rgb('2a3151')[:3] + (90,)                                            # shade on the floor

# (base, lit, shaded): what the shops and their windows are made of
RED, CAMEL, BLUE = (TERRA_LO, TERRA, TERRA_DK), (DECK, DECK_HI, DECK_DK), (rgb('425faa'), rgb('588cc6'), rgb('314b8e'))
NAVY, GREEN, GOLD = (rgb('314b8e'), rgb('425faa'), EDGE), (rgb('508582'), rgb('93c297'), rgb('395050')), (LAMP, LAMP_HI, LAMP_LO)
WOOD, STONE, WHITE = (TRUNK, TRUNK_HI, TRUNK_DK), (COPING, COPING_HI, COPING_SH), (rgb('dae2e4'), rgb('fafcfd'), rgb('a4b0b5'))
METAL, IRON, PINK = (STEEL, STEEL_HI, STEEL_LO), (STEEL_LO, STEEL, DARK_HI), (rgb('d78bc1'), rgb('ffe2e0'), rgb('bb6479'))
SKY, BREAD, BROWN = (rgb('7db9fa'), rgb('bbe9ff'), rgb('588cc6')), (rgb('e3c587'), COPING_HI, DECK), (rgb('5a3827'), TRUNK, DARK)

# what a shade turns each colour into: the next one down its ramp
DOWN = {}
for ramp in ((COPING_HI, COPING, COPING_SH, COPING_DK, STONE_DK), (PAVE_ALT, COPING_SH), (TERRA_HI, TERRA, TERRA_LO, TERRA_DK),
             (DECK, DECK_LO, DECK_DK), (STEEL_HI, STEEL, STEEL_LO), (PANE, PANE_LO), (TEAL_HI, TEAL_LT, TEAL, TEAL_LO)):
    for a, b in zip(ramp, ramp[1:]):
        DOWN.setdefault(a, b)

# the frame, in cream stone and terracotta: tools/generate_pub_art.py draws it
ATRIUM = {'head': COPING, 'head_hi': COPING_HI, 'head_dk': COPING_SH, 'face': TERRA, 'face_hi': TERRA_HI, 'face_dk': TERRA_LO,
          'trim': COPING_HI, 'post': COPING, 'post_hi': COPING_HI, 'post_dk': COPING_SH, 'sill': COPING_SH}


def R(d, x0, y0, x1, y1, fill):
    if x0 <= x1 and y0 <= y1:
        d.rectangle([x0, y0, x1, y1], fill=fill)


def block(d, x0, y0, x1, y1, mat, edge=EDGE):
    """A block of (base, lit, shaded): outlined, lit along its top and left, shaded along its bottom and right."""
    base, hi, lo = mat
    R(d, x0, y0, x1, y1, edge)
    R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, base)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, hi)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1 - 1, hi)
    R(d, x0 + 1, y1 - 1, x1 - 1, y1 - 1, lo)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1 - 1, lo)


def cast(im, x0, y0, x1, y1):
    """A shade over what is already drawn: each pixel the next colour down its ramp, clear floor `SHADE`."""
    px = im.load()
    for y in range(max(0, y0), min(im.height - 1, y1) + 1):
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            p = px[x, y]
            if p[3] == 0:
                px[x, y] = SHADE
            elif p in DOWN:
                px[x, y] = DOWN[p]


def half(rx, ry, dy):
    """Half the width of an oval rx by ry, dy rows from its middle."""
    return math.isqrt(rx * rx * (ry * ry + ry - dy * dy) // (ry * ry + ry))


def oval(d, cx, cy, rx, ry, fill):
    for dy in range(-ry, ry + 1):
        w = half(rx, ry, dy)
        R(d, cx - w, cy + dy, cx + w, cy + dy, fill)


def ball(d, cx, cy, rx, ry, mat, edge=EDGE):
    """A round thing of (base, lit, shaded): outlined, its lower right in shade, a glint upper left."""
    base, hi, lo = mat
    oval(d, cx, cy, rx + 1, ry + 1, edge)
    oval(d, cx, cy, rx, ry, lo)
    oval(d, cx - 1, cy - 1, rx - 1, ry - 1, base)
    R(d, cx - rx // 2, cy - ry // 2 - 1, cx - rx // 2 + (1 if rx > 4 else 0), cy - ry // 2 - 1, hi)


def label(d, x, y, s, fill, under):
    """`s` in the game's face with its top-left ink pixel at (x, y), a shadow under it to the lower right."""
    text(d, x + 1, y + 1, s, latin(8), under)
    text(d, x, y, s, latin(8), fill)


def steam(d, x, y):
    for k in range(3):
        d.point((x + (k % 2), y - k * 2), fill=WHITE[1])
        d.point((x + 1 - (k % 2), y - k * 2 - 1), fill=STEEL_HI)


# ---- the floor ----------------------------------------------------------------------------

def paving(inlay):
    """Pale stone, four slabs a cell, each lit along its top and left; `inlay`
    sets a terracotta diamond where they meet."""
    def draw():
        im, d = new(C, C)
        for sx in (0, 16):
            for sy in (0, 16):
                R(d, sx, sy, sx + 15, sy + 15, PAVE_DK)                             # the joint: its top row and left column
                R(d, sx + 1, sy + 1, sx + 15, sy + 15, PAVE_ALT if sx == sy else PAVE)
                R(d, sx + 1, sy + 1, sx + 14, sy + 1, PAVE_HI)
                R(d, sx + 1, sy + 1, sx + 1, sy + 14, PAVE_HI)
        for y in range(32):                                                         # the stone's grain
            for x in range(32):
                if x % 16 > 2 and y % 16 > 2 and speck(x, y, 315) < 3:
                    d.point((x, y), fill=PAVE_DK)
        if inlay:
            for dy in range(-5, 6):
                w = 5 - abs(dy)
                R(d, 16 - w, 16 + dy, 16 + w, 16 + dy, TERRA)
                d.point((16 - w, 16 + dy), fill=TERRA_HI if dy <= 0 else TERRA_LO)
                d.point((16 + w, 16 + dy), fill=TERRA_LO if dy >= 0 else TERRA_HI if w == 0 else TERRA)
            for k in range(1, 5):                                                   # its shade on the stone
                d.point((16 + 6 - k, 16 + k + 1), fill=PAVE_DK)
        return im
    return draw


# ---- the canal ----------------------------------------------------------------------------
#
# Three rows of cells: the north quay (a stone kerb, the red coping, then the
# brick wall you look down on, then water), a row of water, and the south quay
# (water, then the coping and the kerb: its wall faces away). Drawn into any
# image at any x, so the fountain, which stands in the canal, carries the same
# quays and water behind it. The colours and the rules for the brick and the
# ripples are those of the canal in the street outside.

def _kerb(d, x0, x1, y, rows, foot):
    """A row of kerb stones `rows` deep from y, a joint every half cell; `foot`: its last row."""
    R(d, x0, y, x1, y + rows - 1, COPING)
    R(d, x0, y, x1, y, COPING_HI)
    R(d, x0, y + rows - 1, x1, y + rows - 1, foot)
    for x in range(x0, x1 + 1):
        if x % 16 == 0:
            R(d, x, y, x, y + rows - 1, COPING_SH)


def _coping(d, x0, x1, y):
    """The red coping, 4px deep from y, seen from above."""
    R(d, x0, y, x1, y, TERRA_HI)
    R(d, x0, y + 1, x1, y + 2, TERRA)
    R(d, x0, y + 3, x1, y + 3, TERRA_LO)
    for x in range(x0, x1 + 1):
        if x % 16 == 8:                                             # a joint between two stones
            R(d, x, y, x, y + 2, TERRA_LO)
            d.point((x, y + 3), fill=TERRA_DK)


def _water(d, x0, x1, y0, y1, shift, at=0):
    """Teal water with a few short ripples; `shift` moves them along, `at` is how far down the canal image row 0 is."""
    R(d, x0, y0, x1, y1, TEAL)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            k, r = (x + shift + ((y + at) // 12) * 7) % 16, (y + at) % 12
            if r == 3 and k < 6:
                d.point((x, y), fill=TEAL_HI if k in (1, 2) else TEAL_LT)
            elif r == 9 and 8 <= k < 13:
                d.point((x, y), fill=TEAL_LT)


def _canal(d, x0, w, row, shift):
    """One row of the canal, `w` px wide from `x0`: 'n', 'mid' or 's'."""
    x1, y = x0 + w - 1, {'n': 0, 'mid': C, 's': 2 * C}[row] if w > C else 0
    at = {'n': 0, 'mid': C, 's': 2 * C}[row] - y                    # the ripples run on from one row of cells to the next
    if row == 'n':
        R(d, x0, y, x1, y, COPING_SH)                               # the paving's last joint
        _kerb(d, x0, x1, y + 1, 4, COPING_SH)
        _coping(d, x0, x1, y + 5)
        R(d, x0, y + 9, x1, y + 9, QUAY_LINE)                       # the coping's shade on the wall
        for v in range(12):                                         # the quay wall: brick, three courses, the lowest in shade
            course, u = v // 4, v % 4
            for x in range(x0, x1 + 1):
                joint = u == 3 or (x + course * 4) % 8 == 7
                d.point((x, y + 10 + v), fill=(TERRA_DK if joint else TERRA_LO) if course == 2 else (TERRA_LO if joint else TERRA))
        R(d, x0, y + 22, x1, y + 23, WATER_SHADE)                   # the wall's shade on the water
        _water(d, x0, x1, y + 24, y + 31, shift, at)
    elif row == 'mid':
        _water(d, x0, x1, y, y + 31, shift, at)
    else:
        _water(d, x0, x1, y, y + 19, shift, at)
        for x in range(x0, x1 + 1):                                 # the waterline along the near coping
            d.point((x, y + 20), fill=TEAL_HI if x % 8 < 6 else TEAL)
        _coping(d, x0, x1, y + 21)
        _kerb(d, x0, x1, y + 25, 7, COPING)


def canal(row, shift):
    def draw():
        im, d = new(C, C)
        _canal(d, 0, C, row, shift)
        return im
    return draw


def bridge():
    """A footbridge over the canal, 2x3, lying flat: boards laid across between
    terracotta rails with cream caps, a stone step at each bank."""
    W, H = 2 * C, 3 * C
    im, d = new(W, H)
    R(d, 62, 22, 63, 84, WATER_SHADE)                               # its shade on the water, to the east
    R(d, 4, 0, 59, H - 1, DECK)
    for y in range(4, H - 4):                                       # the boards, four rows each
        v = (y - 4) % 4
        for x in range(8, 56):
            if v == 3:
                c = DECK_DK
            elif x < 10:
                c = DECK_LO                                         # the west rail's shade
            elif v == 0:
                c = DECK_HI
            else:
                c = DECK_LO if speck(x // 6, y // 4, 3) < 30 else DECK
            d.point((x, y), fill=c)
    for n, y in enumerate(range(4, H - 4, 4)):                      # nail heads
        for x in (12 + (n % 3) * 9, 44 - (n % 2) * 11):
            d.point((x, y + 1), fill=DECK_DK)
    for y0 in (0, H - 4):                                           # the steps onto it
        R(d, 4, y0, 59, y0 + 3, COPING)
        R(d, 4, y0, 59, y0, COPING_HI)
        R(d, 4, y0 + 3, 59, y0 + 3, COPING_SH)
    for x0 in (2, 56):                                              # the rails
        R(d, x0, 0, x0 + 5, H - 1, EDGE)
        R(d, x0 + 1, 0, x0 + 1, H - 1, TERRA_HI)
        R(d, x0 + 2, 0, x0 + 3, H - 1, TERRA)
        R(d, x0 + 4, 0, x0 + 4, H - 1, TERRA_LO)
        for y in (0, 30, 62, H - 6):                                # their posts' caps
            block(d, x0 - 1, y, x0 + 6, y + 5, STONE)
    return im


def _jet(d, x, foot, h):
    """A jet at rest: a short white column lit on its left, its head falling back, a ring round its foot."""
    for dx, dy in ((-4, 0), (-3, -1), (-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (3, -2), (4, -1), (5, 0),
                   (4, 1), (3, 2), (2, 2), (1, 2), (0, 2), (-1, 2), (-2, 2), (-3, 1)):
        d.point((x + dx, foot + dy), fill=TEAL_HI if dy <= 0 else TEAL)
    R(d, x, foot - h, x, foot, JET_HI)
    R(d, x + 1, foot - h + 1, x + 1, foot, JET)
    for k in (1, 2):
        d.point((x - k, foot - h + 1 + k), fill=JET_HI)
        d.point((x + 1 + k, foot - h + 1 + k), fill=JET)
    d.point((x - 2, foot - h + 5), fill=JET)
    d.point((x + 3, foot - h + 5), fill=JET_HI)


def fountain():
    """The fountain, 4x3, standing in the canal: the quays and the water run
    on behind it; a round stone basin seen from above with its red wall below
    its rim, a raised bowl in its middle, the jets resting between shows."""
    W, H = 4 * C, 3 * C
    im, d = new(W, H)
    for row in ('n', 'mid', 's'):
        _canal(d, 0, W, row, 0)
    cx, cy = 64, 49
    for k in range(3, 9):                                           # the basin's shade on the canal
        oval(d, cx + 3, cy + k, 52, 24, WATER_SHADE)
    for k in range(5):
        oval(d, cx, cy + k, 53, 25, EDGE)
    for k, c in ((4, TERRA_DK), (3, TERRA_LO), (2, TERRA), (1, TERRA_HI)):      # its wall, under the rim
        oval(d, cx, cy + k, 52, 24, c)
    oval(d, cx, cy, 52, 24, COPING_HI)                              # the rim: a stone ring, lit on the upper left
    oval(d, cx + 1, cy + 1, 51, 23, COPING_SH)
    oval(d, cx, cy, 50, 23, COPING)
    for x in range(cx - 39, cx + 40, 13):                           # its joints
        h = half(24, 52, x - cx)
        R(d, x, cy - h + 1, x, cy + h - 1, COPING_SH)
    oval(d, cx, cy, 46, 20, EDGE)
    oval(d, cx, cy, 45, 19, COPING_DK)                              # the far side of the wall, inside
    oval(d, cx, cy + 2, 45, 18, TEAL)                               # the pool, the rim's shade on it
    oval(d, cx + 2, cy + 4, 42, 15, TEAL_LT)                        # shallow and bright
    for x, y, n in ((30, 44, 4), (84, 40, 5), (40, 58, 5), (92, 56, 4), (58, 64, 5), (26, 52, 3), (100, 47, 3), (72, 37, 4)):
        R(d, x, y, x + n, y, TEAL_HI)
    oval(d, cx + 2, 54, 18, 9, TEAL)                                # the bowl in the middle: its shade, its wall, its rim
    for k in range(4):
        oval(d, cx, 50 + k, 18, 9, EDGE)
    oval(d, cx, 52, 17, 8, TERRA_LO)
    oval(d, cx, 51, 17, 8, TERRA)
    oval(d, cx, 50, 17, 8, COPING_SH)
    oval(d, cx - 1, 49, 16, 7, COPING)
    oval(d, cx, 50, 13, 5, EDGE)
    oval(d, cx, 50, 12, 4, TEAL_LT)
    oval(d, cx + 1, 51, 10, 3, TEAL_HI)
    R(d, cx - 12, 44, cx - 6, 44, COPING_HI)
    _jet(d, cx, 50, 18)
    for x, foot, h in ((33, 50, 8), (95, 50, 8), (45, 61, 7), (83, 61, 7), (41, 41, 6), (88, 41, 6)):
        _jet(d, x, foot, h)
    return im


# the palm's fronds, the far ones first: (where its tip is, how far it arches over, its (base, lit, shaded))
FRONDS = (
    ((16, 2), 0, (LEAF, LEAF_MID, LEAF_BLUE)), ((8, 3), 2, (LEAF, LEAF_MID, LEAF_BLUE)), ((24, 3), 2, (LEAF, LEAF_MID, LEAF_DK)),
    ((1, 11), 5, (LEAF_MID, LEAF_HI, LEAF)), ((30, 11), 5, (LEAF, LEAF_MID, LEAF_BLUE)),
    ((2, 24), 8, (LEAF_HI, LEAF_PALE, LEAF_MID)), ((29, 24), 8, (LEAF_MID, LEAF_HI, LEAF)),
)


def _frond(d, tip, arch, mat):
    """One frond from the crown to `tip`: a blade that widens, then tapers, its edge ragged, lit along its upper side."""
    base, hi, lo = mat
    x0, y0 = 16, 19
    n = max(abs(tip[0] - x0), abs(tip[1] - y0))
    flat = abs(tip[0] - x0) >= abs(tip[1] - y0)
    for i in range(1, n + 1):
        x = x0 + (tip[0] - x0) * i // n
        y = y0 + (tip[1] - y0) * i // n + arch * i * i // (n * n) - arch * i // n
        w = min(2, (n - i) // 2 + (i % 2), i)
        if flat:
            R(d, x, y - w, x, y + w, base)
            d.point((x, y - w), fill=hi)
            if w:
                d.point((x, y + w), fill=lo)
        else:
            R(d, x - w, y, x + w, y, base)
            d.point((x - w, y), fill=hi)
            if w:
                d.point((x + w, y), fill=lo)


def palm():
    """A palm in a terracotta tub, 1x2: the tub is in the way, the fronds are walked behind."""
    im, d = new(C, 2 * C)
    for y in range(21, 46):                                         # the trunk, ringed
        ring = (y - 21) % 4 == 3
        R(d, 14, y, 17, y, TRUNK_DK if ring else TRUNK)
        d.point((14, y), fill=TRUNK if ring else TRUNK_HI)
        d.point((17, y), fill=TRUNK_DK)
    for tip, arch, mat in FRONDS:
        _frond(d, tip, arch, mat)
    R(d, 14, 18, 17, 21, TRUNK_DK)                                  # the crown
    R(d, 14, 18, 16, 19, TRUNK)
    R(d, 5, 44, 26, 47, TERRA)                                      # the tub: its rim
    R(d, 5, 44, 26, 44, TERRA_HI)
    R(d, 5, 47, 26, 47, TERRA_LO)
    R(d, 25, 45, 26, 47, TERRA_LO)
    for y in range(48, 62):                                         # its side, narrowing to the foot
        inset = 7 + (y - 48) // 6
        R(d, inset, y, 31 - inset, y, TERRA if y > 48 else TERRA_LO)
        R(d, inset, y, inset + 1, y, TERRA_HI if y > 48 else TERRA)
        R(d, 29 - inset, y, 31 - inset, y, TERRA_LO)
    R(d, 9, 61, 22, 61, TERRA_DK)
    R(d, 11, 54, 20, 54, TERRA_LO)                                  # a band round it
    outline(im, EDGE)
    px = im.load()
    for y in range(56, 64):                                         # its shade on the floor, to the lower right
        step = (3, 1, 0, 0, 0, 0, 1, 3)[y - 56]
        for x in range(6 + step, 31 - step):
            if px[x, y][3] == 0:
                px[x, y] = SHADE
    return im


# ---- the back wall: shops under two gallery levels ------------------------------------------
#
# Every piece is five cells tall. The top two are the galleries, one above the
# other, each a cell tall and seen from a little above: small dark-glass fronts
# at the back of it, the walkway's floor, the glass rail, the terracotta
# balcony with its cream stripe. In a shopfront's bay the balcony bows out
# towards you (down the screen); at a pier it is flat, so they join.
# The bottom three are the ground floor.

GALLERY = (1, 33)                 # where each gallery level starts, from the piece's top
SOFFIT, PLINTH = 64, 150          # the ground floor: from under the lower balcony to the paving
BACK, BACK_SH = COPING_SH, COPING_DK                              # the back of a gallery, and the shade under its ceiling
UNITS = (BLUE, RED, GREEN, GOLD)                                  # the little shops' signs up there


def _level(d, w, y0, bow, shift=0):
    """One gallery level `w` px wide from y0; bow(x): how far the balcony bows out at column x."""
    R(d, 0, y0, w - 1, y0 + 31, BACK)
    R(d, 0, y0, w - 1, y0 + 2, BACK_SH)                             # under the ceiling
    for x in range(w):
        if x % 2:
            d.point((x, y0 + 3), fill=BACK_SH)
    for n, x in enumerate(range(3, w - 12, 16)):                    # the little shops up there: a sign, dark glass
        base, hi, lo = UNITS[(n + shift) % len(UNITS)]
        R(d, x, y0 + 3, x + 11, y0 + 10, EDGE)
        R(d, x + 1, y0 + 4, x + 10, y0 + 5, base)
        R(d, x + 1, y0 + 4, x + 10, y0 + 4, hi)
        pane(d, x + 1, y0 + 6, x + 10, y0 + 10, 7)
        R(d, x + 6, y0 + 6, x + 6, y0 + 10, EDGE)
    for x in range(w):
        b = bow(x)
        R(d, x, y0 + 11, x, y0 + 14 + b, COPING)                    # the walkway, seen from above
        d.point((x, y0 + 11), fill=COPING_DK if 3 <= x % 16 < 15 and x < w - 1 else COPING_SH)    # the shops' shade on it
        if x % 8 == 5:
            R(d, x, y0 + 12, x, y0 + 14 + b, COPING_SH)             # its slabs
        d.point((x, y0 + 15 + b), fill=STEEL_HI)                    # the handrail
        R(d, x, y0 + 16 + b, x, y0 + 20 + b, PANE)                  # the glass rail
        d.point((x, y0 + 20 + b), fill=PANE_LO)
        k = (x + 2 * b) % 12
        if k < 5:                                                   # a glint across each pane
            d.point((x, y0 + 20 + b - k), fill=PANE_HI)
        if x % 16 == 0:
            R(d, x, y0 + 16 + b, x, y0 + 20 + b, STEEL_LO)          # a post
        d.point((x, y0 + 21 + b), fill=EDGE)                        # the balcony
        d.point((x, y0 + 22 + b), fill=TERRA_HI)
        d.point((x, y0 + 23 + b), fill=TERRA)
        d.point((x, y0 + 24 + b), fill=COPING)                      # its stripe
        d.point((x, y0 + 25 + b), fill=COPING_SH)
        d.point((x, y0 + 26 + b), fill=TERRA)
        d.point((x, y0 + 27 + b), fill=TERRA_LO)
        d.point((x, y0 + 28 + b), fill=EDGE)
        R(d, x, y0 + 29 + b, x, y0 + 31, BACK_SH)                   # the shade under it


def _cornice(d, w):
    R(d, 0, 0, w - 1, 0, EDGE)
    R(d, 0, 1, w - 1, 1, COPING_HI)
    R(d, 0, 2, w - 1, 2, COPING)
    R(d, 0, 3, w - 1, 3, TERRA)
    R(d, 0, 4, w - 1, 4, EDGE)


def _plinth(d, w):
    R(d, 0, PLINTH, w - 1, 159, EDGE)
    R(d, 0, PLINTH + 1, w - 1, 158, COPING_SH)
    R(d, 0, PLINTH + 1, w - 1, PLINTH + 1, COPING_HI)
    R(d, 0, PLINTH + 2, w - 1, PLINTH + 2, COPING)
    R(d, 0, 157, w - 1, 158, COPING_DK)
    for x in range(15, w, 16):
        R(d, x, PLINTH + 3, x, 158, COPING_DK)


def _lamp(d, x, y):
    """A wall lamp, not lit: a bracket, a globe of the pack's dim gold, 12x17 from (x, y)."""
    block(d, x + 2, y, x + 9, y + 3, (LAMP_LO, LAMP, DECK_DK))
    ball(d, x + 6, y + 9, 5, 6, GOLD)
    R(d, x + 4, y + 6, x + 5, y + 7, LAMP_HI)
    R(d, x + 4, y + 16, x + 8, y + 16, LAMP_LO)


def wall_pier():
    """A pier between two shops, the full height of the wall: cream stone,
    banded in terracotta where each balcony meets it, a lamp at head height."""
    im, d = new(C, 5 * C)
    flat = lambda x: 0
    for n, y0 in enumerate(GALLERY):
        _level(d, C, y0, flat, n)
    R(d, 0, SOFFIT, C - 1, PLINTH, BACK)                            # the shops' flanks
    R(d, 27, SOFFIT, C - 1, PLINTH, BACK_SH)                        # the one in its shade
    R(d, 0, SOFFIT, C - 1, SOFFIT, EDGE)
    R(d, 0, SOFFIT + 1, C - 1, SOFFIT + 2, BACK_SH)
    R(d, 5, 5, 26, PLINTH, EDGE)                                    # the pier itself, in front of the galleries
    R(d, 6, 5, 25, PLINTH - 1, COPING)
    R(d, 6, 5, 7, PLINTH - 1, COPING_HI)
    R(d, 22, 5, 23, PLINTH - 1, COPING_SH)
    R(d, 24, 5, 25, PLINTH - 1, COPING_DK)
    for y in range(80, PLINTH - 4, 12):                             # the stone's joints
        R(d, 8, y, 23, y, COPING_SH)
        R(d, 24, y, 25, y, STONE_DK)
    for y0 in GALLERY:                                              # the balconies' bands run round it
        R(d, 5, y0 + 21, 26, y0 + 28, EDGE)
        for k, c in enumerate((TERRA_HI, TERRA, COPING, COPING_SH, TERRA, TERRA_LO)):
            R(d, 6, y0 + 22 + k, 25, y0 + 22 + k, c)
            R(d, 24, y0 + 22 + k, 25, y0 + 22 + k, DOWN[c])
        cast(im, 6, y0 + 29, 25, y0 + 29)
    block(d, 3, SOFFIT, 28, SOFFIT + 5, STONE)                      # its capital
    cast(im, 6, SOFFIT + 6, 25, SOFFIT + 6)
    cast(im, 12, 95, 23, 111)                                       # the lamp's shade on the stone
    _lamp(d, 10, 92)
    _cornice(d, C)
    _plinth(d, C)
    block(d, 3, PLINTH - 4, 28, PLINTH, STONE)                      # its foot
    return im


# ---- what is in each shop's windows: (d, x0, y0, x1, y1) is the glass ------------------------

def _mannequin(d, cx, foot, mat, hat=None):
    base, hi, lo = mat
    R(d, cx, foot - 8, cx, foot - 1, STEEL_LO)                      # the stand
    R(d, cx - 4, foot, cx + 4, foot, STEEL_LO)
    for x, c in ((cx - 11, base), (cx + 8, lo)):                    # the sleeves
        R(d, x - 1, foot - 32, x + 4, foot - 13, EDGE)
        R(d, x, foot - 31, x + 3, foot - 14, c)
    R(d, cx - 11, foot - 31, cx - 11, foot - 14, hi)
    R(d, cx - 7, foot - 35, cx + 7, foot - 35, EDGE)
    for n, y in enumerate(range(foot - 34, foot - 8)):              # the coat, wider at its hem
        w = 6 + n * 3 // 25
        R(d, cx - w - 1, y, cx + w + 1, y, EDGE)
        R(d, cx - w, y, cx + w, y, base)
        d.point((cx - w, y), fill=hi)
        R(d, cx + w - 1, y, cx + w, y, lo)
    R(d, cx - 10, foot - 8, cx + 10, foot - 8, EDGE)
    R(d, cx - 8, foot - 9, cx + 9, foot - 9, lo)
    R(d, cx, foot - 30, cx, foot - 10, lo)                          # where it buttons
    for y in (foot - 27, foot - 21, foot - 15):
        d.point((cx + 2, y), fill=LAMP_HI)
    for k in range(5):                                              # the collar
        R(d, cx - 4 + k, foot - 34 + k, cx + 4 - k, foot - 34 + k, lo)
    ball(d, cx, foot - 39, 3, 3, STONE)                             # a head with no face
    if hat:
        block(d, cx - 4, foot - 45, cx + 4, foot - 41, hat)


def _floor(d, x0, x1, y1):
    R(d, x0, y1 - 2, x1, y1, STONE_DK)                              # the window's floor
    R(d, x0, y1 - 2, x1, y1 - 2, COPING_DK)


def _coats(d, x0, y0, x1, y1, side):
    foot = y1 - 3
    _floor(d, x0, x1, y1)
    if side == 'w':
        _mannequin(d, x0 + 11, foot, CAMEL)
        _mannequin(d, x0 + 31, foot, RED, hat=NAVY)
    else:
        _mannequin(d, x0 + 13, foot, BLUE, hat=RED)
        for n, mat in enumerate((GOLD, GREEN, RED, STONE)):         # scarves, folded
            block(d, x0 + 27, foot - 8 - n * 6, x0 + 40, foot - 2 - n * 6, mat)
        block(d, x0 + 26, y0 + 5, x0 + 41, y0 + 13, RED)            # a card: so much off
        R(d, x0 + 29, y0 + 8, x0 + 38, y0 + 8, COPING_HI)
        R(d, x0 + 29, y0 + 10, x0 + 35, y0 + 10, COPING_HI)


def _toys(d, x0, y0, x1, y1, side):
    foot = y1 - 1
    if side == 'w':                                                 # capsule machines, two high
        for row in range(2):
            for n in range(4):
                x, y = x0 + 2 + n * 10, foot - 22 - row * 24
                block(d, x, y, x + 8, y + 22, WHITE)
                R(d, x + 1, y + 1, x + 7, y + 10, GLASS)            # the globe: dark glass, the capsules in it
                d.point((x + 2, y + 3), fill=GLARE)
                d.point((x + 3, y + 2), fill=GLARE)
                for k, (cx, cy) in enumerate(((2, 5), (5, 4), (3, 8), (6, 8))):
                    R(d, x + cx, y + cy, x + cx + 1, y + cy + 1, (RED, GOLD, SKY, GREEN)[(k + n) % 4][1 if k % 2 else 0])
                base, hi, lo = (RED, BLUE, GOLD, GREEN)[(n + row) % 4]
                R(d, x + 1, y + 12, x + 7, y + 20, base)
                R(d, x + 1, y + 12, x + 7, y + 12, hi)
                R(d, x + 1, y + 20, x + 7, y + 20, lo)
                R(d, x + 3, y + 14, x + 5, y + 16, STEEL_HI)        # the crank
                d.point((x + 4, y + 15), fill=STEEL_LO)
                R(d, x + 2, y + 18, x + 6, y + 18, BLACK)
    else:                                                           # the big one, and the ones that are for sale
        _floor(d, x0, x1, y1)
        cx, pale = x0 + 15, (DECK_HI, COPING, DECK)
        for ex in (cx - 9, cx + 9):                                 # its ears, its body, its feet, its head
            ball(d, ex, foot - 43, 3, 3, CAMEL)
        ball(d, cx, foot - 13, 13, 12, CAMEL)
        oval(d, cx, foot - 11, 7, 7, pale[0])
        for fx in (cx - 11, cx + 11):
            ball(d, fx, foot - 4, 4, 3, (DECK_LO, DECK, DECK_DK))
        ball(d, cx, foot - 33, 11, 9, CAMEL)
        oval(d, cx, foot - 30, 4, 3, pale[0])
        d.point((cx - 4, foot - 35), fill=EDGE)
        d.point((cx + 4, foot - 35), fill=EDGE)
        R(d, cx - 1, foot - 31, cx + 1, foot - 31, EDGE)
        R(d, cx - 5, foot - 24, cx + 5, foot - 22, TERRA_LO)        # a ribbon
        R(d, cx - 5, foot - 24, cx + 5, foot - 24, TERRA)
        for n, mat in enumerate((PINK, GOLD, SKY)):                 # small ones on a shelf
            x, y = x0 + 31, foot - 12 - n * 15
            R(d, x - 1, y + 11, x1 - 1, y + 11, TRUNK)
            for ex in (x + 2, x + 7):
                R(d, ex - 1, y - 2, ex + 2, y + 2, EDGE)
                R(d, ex, y - 1, ex + 1, y + 2, mat[0])
            ball(d, x + 5, y + 6, 4, 4, mat)
            d.point((x + 4, y + 5), fill=EDGE)
            d.point((x + 7, y + 5), fill=EDGE)


def _okonomi(d, x, y):
    """An okonomiyaki on the plate: sauce, a lattice of mayonnaise, green laver."""
    oval(d, x + 6, y + 3, 7, 4, EDGE)
    oval(d, x + 6, y + 3, 6, 3, DECK_DK)
    oval(d, x + 6, y + 3, 4, 2, BROWN[0])
    for k in range(3):
        d.point((x + 3 + k * 3, y + 2), fill=COPING)
        d.point((x + 4 + k * 3, y + 4), fill=COPING)
    d.point((x + 4, y + 3), fill=LEAF_MID)
    d.point((x + 9, y + 2), fill=LEAF_MID)


def _griddle(d, x0, y0, x1, y1, side):
    R(d, x0, y1 - 20, x1, y1, BROWN[0])                             # the counter's front
    for x in range(x0 + 3, x1, 6):
        R(d, x, y1 - 12, x, y1 - 1, DARK)
    if side == 'w':                                                 # the plate, and what is on it
        block(d, x0 + 1, y1 - 24, x1 - 1, y1 - 12, IRON)
        R(d, x0 + 3, y1 - 21, x1 - 3, y1 - 14, DARK_HI)
        for x in (x0 + 4, x0 + 24):
            _okonomi(d, x, y1 - 22)
            steam(d, x + 6, y1 - 27)
        block(d, x0 + 18, y1 - 33, x0 + 22, y1 - 22, METAL)         # a spatula
        R(d, x0 + 19, y1 - 41, x0 + 21, y1 - 33, TRUNK)
        block(d, x0 + 9, y0 + 22, x0 + 25, y1 - 25, WHITE)          # whoever is cooking: an apron, a head, a cap
        ball(d, x0 + 17, y0 + 17, 5, 5, STONE)
        block(d, x0 + 11, y0 + 7, x0 + 23, y0 + 13, WHITE)
        R(d, x0 + 14, y0 + 17, x0 + 15, y0 + 17, EDGE)
        R(d, x0 + 19, y0 + 17, x0 + 20, y0 + 17, EDGE)
    else:                                                           # the queue's stools, the list on the wall
        block(d, x0 - 1, y1 - 24, x1 + 1, y1 - 20, WOOD)
        for x in (x0 + 5, x0 + 19, x0 + 33):
            R(d, x + 4, y1 - 9, x + 5, y1 - 1, STEEL_LO)
            R(d, x + 2, y1 - 1, x + 7, y1 - 1, STEEL_LO)
            block(d, x, y1 - 14, x + 9, y1 - 9, RED)
        for n, x in enumerate(range(x0 + 3, x1 - 6, 8)):
            block(d, x, y0 + 5, x + 5, y0 + 24, STONE, TERRA_DK)
            for y in range(y0 + 8, y0 + 22, 3 + n % 2):
                R(d, x + 2, y, x + 3, y, EDGE)


def _pastries(d, x0, y0, x1, y1, side):
    if side == 'w':                                                 # the case, and the machine behind it
        R(d, x0, y1 - 27, x1, y1, STEEL)
        R(d, x0, y1 - 27, x1, y1 - 27, STEEL_HI)
        pane(d, x0 + 1, y1 - 25, x1 - 1, y1 - 1, 13)
        for n, y in enumerate((y1 - 14, y1 - 2)):
            R(d, x0 + 1, y, x1 - 1, y, STEEL)
            for k, x in enumerate(range(x0 + 3, x1 - 7, 8)):
                if (k + n) % 2:                                     # a slice of cake
                    for i in range(5):
                        R(d, x + 5 - i, y - 1 - i, x + 5, y - 1 - i, WHITE[1] if i % 2 else PINK[1])
                    d.point((x + 5, y - 6), fill=TERRA)
                else:                                               # a croissant
                    R(d, x + 1, y - 5, x + 5, y - 5, BREAD[0])
                    R(d, x, y - 4, x + 6, y - 2, BREAD[2])
                    R(d, x + 1, y - 4, x + 5, y - 3, BREAD[0])
                    R(d, x, y - 1, x + 6, y - 1, DECK_DK)
        block(d, x0 + 4, y0 + 8, x0 + 22, y1 - 28, METAL)           # the espresso machine
        R(d, x0 + 7, y0 + 11, x0 + 19, y0 + 14, DARK_HI)
        for x in (x0 + 9, x0 + 16):
            R(d, x, y0 + 17, x, y0 + 21, BLACK)
        block(d, x0 + 28, y1 - 35, x0 + 36, y1 - 28, WHITE)         # cups, stacked
        block(d, x0 + 29, y1 - 41, x0 + 35, y1 - 35, WHITE)
    else:                                                           # a table for two; nobody has got to it yet
        _floor(d, x0, x1, y1)
        R(d, x0 + 21, y0 + 2, x0 + 21, y0 + 8, BLACK)               # a lamp over it, not lit
        for k, w in enumerate((2, 4, 6, 7, 7)):
            R(d, x0 + 20 - w, y0 + 8 + k, x0 + 22 + w, y0 + 8 + k, EDGE)
        for k, w in enumerate((1, 3, 5, 6)):
            R(d, x0 + 21 - w, y0 + 9 + k, x0 + 21 + w, y0 + 9 + k, GREEN[0])
            d.point((x0 + 21 - w, y0 + 9 + k), fill=GREEN[1])
            d.point((x0 + 21 + w, y0 + 9 + k), fill=GREEN[2])
        R(d, x0 + 19, y0 + 13, x0 + 23, y0 + 14, LAMP)
        d.point((x0 + 20, y0 + 13), fill=LAMP_HI)
        oval(d, x0 + 21, y1 - 18, 13, 4, EDGE)                      # the table
        oval(d, x0 + 21, y1 - 18, 12, 3, COPING_SH)
        oval(d, x0 + 20, y1 - 19, 11, 2, COPING)
        R(d, x0 + 20, y1 - 13, x0 + 21, y1 - 3, STEEL_LO)
        R(d, x0 + 15, y1 - 3, x0 + 27, y1 - 3, STEEL_LO)
        for x in (x0 + 13, x0 + 25):
            block(d, x, y1 - 25, x + 4, y1 - 20, WHITE)
            steam(d, x + 2, y1 - 28)
        for x, back in ((x0 + 1, x0 + 1), (x1 - 8, x1 - 2)):        # the chairs
            block(d, back - 1, y1 - 29, back + 2, y1 - 10, WOOD)
            block(d, x - 1, y1 - 15, x + 8, y1 - 10, WOOD)
            R(d, x, y1 - 9, x, y1 - 3, EDGE)
            R(d, x + 7, y1 - 9, x + 7, y1 - 3, EDGE)


def _lantern(d, x, y, mat):
    """A paper lantern, 8x11 from (x, y), not lit: ribbed, capped in black."""
    base, hi, lo = mat
    R(d, x + 1, y, x + 6, y + 10, EDGE)
    R(d, x, y + 2, x + 7, y + 8, EDGE)
    R(d, x + 2, y + 1, x + 5, y + 9, base)
    R(d, x + 1, y + 3, x + 6, y + 7, base)
    R(d, x + 1, y + 3, x + 1, y + 7, hi)
    R(d, x + 2, y + 2, x + 2, y + 2, hi)
    R(d, x + 6, y + 3, x + 6, y + 7, lo)
    for yy in (y + 4, y + 7):
        R(d, x + 2, yy, x + 6, yy, lo)
    R(d, x + 2, y, x + 5, y, BLACK)
    R(d, x + 2, y + 10, x + 5, y + 10, BLACK)


def _bowls(d, x0, y0, x1, y1, side):
    if side == 'w':                                                 # the counter: bowls, steam, a lantern
        R(d, x0, y1 - 18, x1, y1, BROWN[0])
        for x in range(x0 + 3, x1, 6):
            R(d, x, y1 - 12, x, y1 - 1, DARK)
        block(d, x0 - 1, y1 - 21, x1 + 1, y1 - 17, WOOD)
        for x in (x0 + 3, x0 + 17, x0 + 31):
            for k, w in enumerate((6, 6, 6, 5, 5, 4, 3)):
                R(d, x + 5 - w, y1 - 28 + k, x + 6 + w, y1 - 28 + k, EDGE)
            for k, w in enumerate((5, 5, 4, 4, 3)):
                R(d, x + 5 - w, y1 - 27 + k, x + 6 + w, y1 - 27 + k, NAVY[0])
                d.point((x + 5 - w, y1 - 27 + k), fill=NAVY[1])
            R(d, x + 1, y1 - 28, x + 10, y1 - 28, BREAD[0])         # the broth, what floats in it
            d.point((x + 3, y1 - 28), fill=LEAF_MID)
            d.point((x + 7, y1 - 28), fill=PINK[0])
            steam(d, x + 5, y1 - 31)
        R(d, x0 + 8, y0 + 2, x0 + 8, y0 + 5, BLACK)
        R(d, x0 + 3, y0 + 5, x0 + 13, y0 + 21, EDGE)                # the lantern
        R(d, x0 + 2, y0 + 8, x0 + 14, y0 + 18, EDGE)
        R(d, x0 + 4, y0 + 6, x0 + 12, y0 + 20, RED[0])
        R(d, x0 + 3, y0 + 9, x0 + 13, y0 + 17, RED[0])
        R(d, x0 + 3, y0 + 9, x0 + 3, y0 + 17, RED[1])
        R(d, x0 + 4, y0 + 6, x0 + 4, y0 + 8, RED[1])
        for y in range(y0 + 8, y0 + 20, 3):
            R(d, x0 + 4, y, x0 + 13, y, RED[2])
        R(d, x0 + 8, y0 + 9, x0 + 8, y0 + 17, COPING_HI)
        R(d, x0 + 6, y0 + 12, x0 + 10, y0 + 12, COPING_HI)
    else:                                                           # the escalator up to the stadium: part of the wall
        R(d, x0, y0, x1, y1, STEEL)
        R(d, x0, y0, x1, y0 + 1, STEEL_LO)
        for y in range(y0 + 2, y1 + 1):                             # a band rising to the east, a row at a time
            n = y1 - y
            left = x0 + 2 + (x1 - 10 - x0) * n // (y1 - y0 - 1)
            right = min(x1, x0 + 16 + (x1 - x0 - 16) * n // (y1 - y0 - 12))
            R(d, left, y, right, y, EDGE)
            R(d, left + 2, y, right - 1, y, STEEL_HI)
            R(d, left + 5, y, right - 4, y, DARK_HI if n % 5 else STEEL)      # its steps
            R(d, left, y, left + 1, y, BLACK)                       # the handrail
        block(d, x0 + 2, y0 + 3, x0 + 20, y0 + 14, (TERRA_DK, TERRA_LO, TERRA_DK))   # which way, how far
        text(d, x0 + 5, y0 + 6, '5F', latin(8), COPING)


# name -> (the sign, its ground, its letters, the two awning colours (None: a tiled pent roof, and a noren and
# lanterns in the last two materials), the windows)
FRONTS = {
    'fashion':     ('MODE',    NAVY,  COPING,  (NAVY, WHITE),           _coats),
    'toys':        ('TOYS',    RED,   COPING_HI, (GOLD, WHITE),         _toys),
    'okonomiyaki': ('OKONOMI', WOOD,  COPING,  None,                    _griddle),
    'cafe':        ('CAFE',    GREEN, COPING_HI, (GREEN, STONE),        _pastries),
    'ramen':       ('RAMEN',   (TERRA_DK, TERRA_LO, TERRA_DK), LAMP, None, _bowls),
}
NOREN = {'okonomiyaki': (WOOD, GOLD), 'ramen': (RED, RED)}        # the cloth over the door, the lanterns beside it


def front(name):
    """A shopfront, 4x5: two gallery levels, their balconies bowing out over
    it; under them the sign, an awning or a pent roof and a noren, a dark
    window either side of an open doorway, the plinth."""
    sign, ground, letters, awning, window = FRONTS[name]

    def draw():
        W = 4 * C
        im, d = new(W, 5 * C)
        bow = lambda x: max(0, (3 * (16384 - (2 * x - 127) * (2 * x - 127)) + 8192) // 16384)
        for n, y0 in enumerate(GALLERY):
            _level(d, W, y0, bow, n + len(name))
        _cornice(d, W)
        R(d, 0, SOFFIT, W - 1, PLINTH, COPING)                      # the shop's face
        R(d, 0, SOFFIT, W - 1, SOFFIT, EDGE)
        R(d, 0, SOFFIT + 1, W - 1, SOFFIT + 2, COPING_DK)           # the shade under the balcony
        block(d, 2, SOFFIT + 3, W - 3, SOFFIT + 19, ground)         # the sign
        R(d, 3, SOFFIT + 17, W - 4, SOFFIT + 17, ground[2])
        label(d, (W - len(sign) * 8) // 2, SOFFIT + 8, sign, letters, ground[2])
        top = SOFFIT + 20
        for x0, x1, side in ((5, 49, 'w'), (78, 122, 'e')):         # the windows: dark glass, what is behind it
            R(d, x0, top + 9, x1, PLINTH - 1, EDGE)
            pane(d, x0 + 1, top + 10, x1 - 1, PLINTH - 2, 13)
            window(d, x0 + 1, top + 10, x1 - 1, PLINTH - 2, side)
            for k in range(9):                                      # the glare, over it
                d.point((x0 + 3 + k, top + 26 - k), fill=GLARE)
        R(d, 54, top + 9, 73, 159, EDGE)                            # the doorway, open: the shop beyond
        R(d, 55, top + 10, 72, PLINTH - 14, DARK)
        for x in range(55, 73):
            d.point((x, PLINTH - 13), fill=DARK if x % 2 else DARK_HI)
        R(d, 55, PLINTH - 12, 72, PLINTH - 1, DARK_HI)
        pane(d, 56, top + 11, 71, top + 20, 7)                      # the light over the door
        R(d, 56, top + 21, 71, top + 21, EDGE)
        if name == 'cafe':                                          # the queue for the queue: rope between brass posts
            for x in range(54, 75):
                d.point((x, PLINTH - 10 + 3 - 3 * (x - 64) * (x - 64) // 100), fill=TERRA_LO)
            for x in (52, 75):
                R(d, x, PLINTH - 12, x + 1, PLINTH - 1, LAMP)
                R(d, x + 1, PLINTH - 12, x + 1, PLINTH - 1, LAMP_LO)
                block(d, x - 1, PLINTH - 15, x + 2, PLINTH - 12, GOLD)
        _plinth(d, W)
        R(d, 54, PLINTH, 73, 159, EDGE)                             # the doorway comes down to the paving
        R(d, 55, PLINTH, 72, 158, STONE_DK)
        R(d, 55, 157, 72, 158, COPING_DK)
        if awning:                                                  # an awning, striped, scalloped, seen from above
            cast(im, 3, top + 8, W - 2, top + 10)                   # its shade on the shop
            R(d, 2, top, W - 3, top + 7, EDGE)
            for x in range(3, W - 3):
                base, hi, lo = awning[(x // 8) % 2]
                drop = 1 if x % 8 in (2, 3, 4, 5) else 0
                R(d, x, top + 1, x, top + 5, base)
                d.point((x, top + 1), fill=hi)
                R(d, x, top + 6, x, top + 6 + drop, lo)             # the valance, in its own shade
                d.point((x, top + 7 + drop), fill=EDGE)
        else:                                                       # a tiled pent roof, a noren over the door, a lantern either side
            cloth, lantern = NOREN[name]
            cast(im, 3, top + 8, W - 2, top + 9)                    # its shade on the shop
            R(d, 2, top, W - 3, top + 7, EDGE)
            R(d, 3, top + 1, W - 4, top + 1, ROOF_HI)               # where it meets the wall
            R(d, 3, top + 2, W - 4, top + 5, ROOF)
            R(d, 3, top + 6, W - 4, top + 6, ROOF_LO)               # the eave
            for x in range(4, W - 4, 4):                            # the tiles' ribs
                R(d, x, top + 2, x, top + 6, ROOF_LO)
                R(d, x + 1, top + 2, x + 1, top + 4, ROOF_HI)
            for x in (55, 61, 67):
                R(d, x - 1, top + 8, x + 6, top + 21, EDGE)
                R(d, x, top + 8, x + 5, top + 20, cloth[0])
                R(d, x, top + 8, x, top + 20, cloth[1])
                R(d, x, top + 20, x + 5, top + 20, cloth[2])
                R(d, x + 2, top + 12, x + 3, top + 13, letters)
            for x in (45, 75):
                _lantern(d, x, top + 8, lantern)
        return im
    return draw


def sprites():
    p = 'mall-in-'
    return {
        p + 'floor-a': paving(True), p + 'floor-b': paving(False),
        p + 'side-w': wall_side(ATRIUM, 'w'), p + 'side-e': wall_side(ATRIUM, 'e'),
        p + 'wall-front': wall_front(ATRIUM),
        p + 'threshold-w': threshold(ATRIUM, 'w'), p + 'threshold-e': threshold(ATRIUM, 'e'),
        p + 'doorlight': doorlight,
        p + 'wall-pier': wall_pier,
        **{p + f'front-{name}': front(name) for name in FRONTS},
        p + 'canal-n-a': canal('n', 0), p + 'canal-n-b': canal('n', 8),
        p + 'canal-a': canal('mid', 0), p + 'canal-b': canal('mid', 8),
        p + 'canal-s-a': canal('s', 0), p + 'canal-s-b': canal('s', 8),
        p + 'bridge': bridge, p + 'fountain': fountain,
        p + 'palm': palm,
    }


# The bridge lies flat under whoever crosses it, as tools/generate_fukuoka_art.py's
# taiko bridge does (FLAT); the light through the door lies on the floor, as the pub's.
DEPTH_BIAS = {'mall-in-bridge': -200, 'mall-in-doorlight': -40}

# Worth looking up at from the north bank (issue #258): sprite family -> rows of
# building below the sprite (config game.lookUp.sprites, see "Looking up at
# landmarks" in hud-input-touch.md). The back wall is five rows tall and stands
# on the floor (0), and a landscape phone shows seven and a half rows: its
# ordinary camera showed a row and a half of the wall to somebody standing
# against it, and neither gallery. The whole wall is marked, piers and
# shopfronts, so the view is the same from one end of it to the other; the
# reach has faded out by the canal.
LOOK_UP = {'mall-in-wall-pier': 0, **{f'mall-in-front-{name}': 0 for name in FRONTS}}


if __name__ == '__main__':
    register(sprites(), DEPTH_BIAS, sys.argv)
    cfg = json.load(open('config.json'))
    cfg['game']['lookUp']['sprites'].update(LOOK_UP)
    json.dump(cfg, open('config.json', 'w'), indent=2, sort_keys=True)
```

## Appendix B: the test for `gamev2/tools/tests/mall.test.js`

```js
    test('the atrium is drawn in the house look: pack colours only, navy outlines, dark glass in every shop window, nothing lit, at the sizes the room places it by (#315)', () => {
        const { fs, path, GV2 } = helpers, png = helpers.require('./png');
        const SIZES = { doorlight: [128, 192], 'wall-pier': [64, 320], bridge: [128, 192], fountain: [256, 192], palm: [64, 128] };
        const FLAT = ['floor-a', 'floor-b', 'canal-n-a', 'canal-n-b', 'canal-a', 'canal-b', 'canal-s-a', 'canal-s-b'];     // ground: no outline
        for (const piece of [...FLAT, 'side-w', 'side-e', 'wall-front', 'threshold-w', 'threshold-e']) SIZES[piece] = [64, 64];
        for (const name of FRONTS) SIZES[`front-${name}`] = [256, 320];
        const PALETTE = new Set(('080d16 172459 1b1e2a 2a2636 2a3151 2c2d51 2e4040 314b8e 334b53 395050 3c396d 3f827f 425faa 434857 '
            + '47485d 4a9488 4b6396 508582 588cc6 594b45 5a3827 646e86 656e92 7db9fa 7f513b 83af6f 86624f 8a3a22 8e7366 93c297 a0bbc2 '
            + 'a4b0b5 a68777 a7843b aa4d31 aa775f b1dfdc bb6479 bb8971 bbe9ff be9e8c bfd2db c6a663 d16b56 d1e2eb d78bc1 d7b6ab dae2e4 '
            + 'e3c587 e4cecc e6d6cd e78d7b f3d890 fafcfd ffe2e0').split(' '));
        assert.strictEqual(Object.keys(SIZES).length, 23);
        const counts = {};
        for (const [piece, size] of Object.entries(SIZES)) {
            const { width, height, data } = png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', `mall-in-${piece}_0_0.png`)));
            assert.deepStrictEqual([width, height], size, `${piece}: the room places it by its size`);
            const n = counts[piece] = {};
            for (let p = 0; p < data.length; p += 4) {
                const a = data[p + 3];
                if (!a) continue;
                const hex = data.toString('hex', p, p + 3);
                assert.ok(PALETTE.has(hex), `${piece}: #${hex} is not one of the pack's colours`);
                n[hex] = (n[hex] || 0) + 1;
                if (piece === 'doorlight') {
                    assert.ok(hex === 'e4cecc' && [28, 56, 84, 112].includes(a), `doorlight: #${hex} at ${a} is not a step of cream daylight`);
                } else if (a < 255) {
                    assert.ok(piece === 'palm' && hex === '2a3151' && a === 90, `${piece}: #${hex} at ${a} is not a navy shadow under the palm`);
                }
            }
            if (!FLAT.includes(piece) && piece !== 'doorlight') assert.ok(n['172459'], `${piece}: outlined in the pack's navy`);
        }
        // every shop window is dark glass with a glare; a lamp, a lantern or a sign's gold is the dim gold, its bright core smaller than it
        for (const name of FRONTS) {
            const n = counts[`front-${name}`];
            assert.ok(n['2c2d51'] > 4000 && n['4b6396'], `${name}: ${JSON.stringify(n)}`);
            assert.ok(n.c6a663 && (n.f3d890 || 0) < n.c6a663, `${name}: ${JSON.stringify(n)}`);
        }
        const lamp = counts['wall-pier'];
        assert.ok(lamp.c6a663 && (lamp.f3d890 || 0) < lamp.c6a663, JSON.stringify(lamp));
        // the canal inside is the canal outside: the same water, coping and quay as fukuoka-canal (#358)
        for (const hex of ['3f827f', 'd16b56', 'e4cecc']) assert.ok(counts['canal-n-a'][hex] && counts.fountain[hex], `the canal has no #${hex}`);
        // drawn with rectangles and points, in fixed colours, with no chance in it
        const art = I.tool('generate_mall_art.py').replace(/"""[\s\S]*?"""/g, '');
        assert.ok(!/\.(ellipse|polygon|line|arc|pieslice|chord|rounded_rectangle)\(|\bmix\(|\bround\(|\brandom\b/.test(art), 'the tool draws a shape or a colour that moves between Pillow versions');
    });
```
