# Karuizawa: redraw its generated sprites in the house look (#317, part 4 of #289)

## Context

`gamev2/tools/generate_karuizawa_art.py` writes **eight** sprites, not one (the owner's comment): the
fingerpost, two larches, Shiraito Falls, the corn stall and the Ginza's three shopfronts. They are shaded
pixel art, but not in the GuttyKreum house look (`gamev2/docs/generators-and-checks.md`, "House look:
GuttyKreum"). Measured against the 516 colours of the sheets in `art-source/GuttyKreum`:

| sprite (cells) | colours | not in any sheet | of its pixels |
|---|---|---|---|
| `karuizawa-fingerpost_0_0` (1x2) | 10 | 0 | 0% |
| `karuizawa-larch_0_0` (2x3) / `_0_1` (2x4) | 8 / 8 | 7 / 7 | 76% / 75% |
| `karuizawa-falls_0_0` (8x3) | 15 | 10 | 52% |
| `karuizawa-corn-stall_0_0` (3x2) | 31 | 17 | 36% |
| `karuizawa-shop-bakery_0_0` / `-jam` / `-lounge` (3x4) | 34 / 25 / 36 | 21 / 14 / 24 | 67% / 80% / 67% |

Beyond the colours: the larches are smooth saturated-orange tiers shaded toward brown; the falls' moss is a
flat green band; every window and door glass is lit yellow by day (`f6dc8c`, amber in the lounge); the corn
and the price card are bright amber `f9c22e`; the tree shadow is an inked teal ellipse.

Outcome: all eight in the house look, drawn in place by the same tool. **Every key, size, anchor and `GLOW`
list stays**, so `config.json` and every map are untouched; only seven PNGs and the world map picture change.
The larches fill the wood (hundreds of them), so they are most of what a player sees change.

A prototype of exactly this design was built on `origin/master` and rendered: see `/work/media/317-*.png`
(the before/after room render, crops, and the eight sprites old and new). With it `check_generators.py`,
`test_game.js` (with the new test file below) and the existing `karuizawa.test.js` pass.

## Approach

1. **The tool owns its palette.** Today it imports 25 colour constants from `generate_hokkaido.py`, which
   #355 is redrawing: a change there would silently repaint Karuizawa. Import only functions from it
   (`C, rgb, canvas, outline`) and hold every colour locally, each one a sheet colour, under the names the
   builders already use. Most builders then need no edit beyond their inline `rgb('...')` literals.
2. **Foliage is `generate_sendai_art.foliage`** (ragged clumps lit from the upper left, a later clump over an
   earlier one). The larch is gold, as a November larch is (the precedent is #343's keyaki ramp): the pack's
   dim golds on top, then pale green, teal, blue and purple underneath each tier. The falls' moss uses the
   helper's own `LEAF` ramp (pale green to teal to blue to purple).
3. **Nothing is lit by day.** Every lit pane becomes `generate_sendai_art.pane` (dark glass `2c2d51`, slanted
   glare `4b6396`, shaded head); goods, shelves and glazing bars are drawn over it as now. Bread, corn, the
   lantern and brass are the pack's dim gold (`c6a663`, `f3d890` hi, `a7843b` lo). `GLOW` is not touched: at
   night the same spots light the same windows.
4. **Ground shade** is the pack's (`2a3151` at alpha 90, `ground_shade`), composited under the sprite after
   the outline so it gets no ink (`on_shade`, the pattern of `generate_sendai_town_art.py`).
5. **Ink** stays `0a1627`, passed explicitly (`outline(im, INK)`).
6. **Geometry stays** for the falls, the stall and the fronts: the falls' arms, seam, threads and clear
   bottom rows over the pool, each front's door at cell (1, 3) and its windows under their glow spots. The
   fronts stay street elevations, as the pack's own shopfronts are; only the jam shop's big roof plane takes
   the pack's tile (`roof_tile`, in green).
7. **The fingerpost is already all sheet colours and shaded: its PNG must come out pixel-identical.**

## Changes

### `gamev2/tools/generate_karuizawa_art.py`

Replace the two `from generate_...` imports and the whole colour block (down to `SHADOW = ...`) with:

```python
from generate_hokkaido import C, rgb, canvas, outline
from generate_sendai_art import foliage, ground_shade, pane, roof_tile, speck, stem, LEAF

# The house look (docs/generators-and-checks.md, "House look: GuttyKreum"): every colour here is one of the
# GuttyKreum sheets' (tools/tests/karuizawa-art.test.js holds the sprites to them). The names are this file's
# own, so a redraw of another town's tool does not move Karuizawa.
INK = rgb('0a1627')
WHITE, PAPER, PAPER_LO, PAPER_DK = rgb('ffffff'), rgb('fafcfd'), rgb('dae2e4'), rgb('a4b0b5')    # paint, clapboard
CREAM, CREAM_LO, CREAM_DK = rgb('e4cecc'), rgb('be9e8c'), rgb('8e7366')
WOOD, WOOD_HI, WOOD_LO, WOOD_DK = rgb('bb8971'), rgb('d7b6ab'), rgb('86624f'), rgb('594b45')
STONE, STONE_LO, STONE_DK = rgb('bcc7cc'), rgb('848295'), rgb('47485d')
RED, RED_HI, RED_LO, RED_DK = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31'), rgb('8a3a22')
GOLD, GOLD_HI, GOLD_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b')         # the pack's dim gold: lamps, brass, corn, bread
NAVY, GLASS = rgb('172459'), rgb('2c2d51')
GREEN_HI, GREEN, GREEN_LO = rgb('93c297'), rgb('6c8e7f'), rgb('506b6b')      # husks, stalks
# the Ginza's own colours
PLASTER, PLASTER_LO = rgb('e4cecc'), rgb('d7b6ab')
TIMBER, TIMBER_HI, TIMBER_LO = rgb('6d483b'), rgb('86624f'), rgb('4d3326')   # half-timbering, frames
BRICK, BRICK_LO = rgb('aa4d31'), rgb('8a3a22')
CRUST, CRUST_HI, CRUST_LO = GOLD, GOLD_HI, GOLD_LO                           # bread
MOSS, MOSS_HI, MOSS_LO = rgb('506b6b'), rgb('6c8e7f'), rgb('395050')         # the jam shop's roof and paint
MOSS_ROOF = [rgb(c) for c in ('2e4040', '395050', '6c8e7f', '4a6262', '506b6b')]   # roof_tile's five tones, in green
JAMS = (rgb('d16b56'), rgb('8f72b6'), rgb('ce6a42'))                         # strawberry, blueberry, apricot
DUSK, DUSK_LO, DUSK_HI = rgb('493938'), rgb('2a2636'), rgb('6d574e')         # the lounge's dark boards
OXBLOOD, OXBLOOD_LO, OXBLOOD_HI = rgb('8a3a22'), rgb('5b283b'), rgb('aa4d31')
SLATE, SLATE_HI, SLATE_LO = rgb('53596d'), rgb('78768a'), rgb('39374c')
LEAVES = (rgb('ce6a42'), rgb('aa4d31'), rgb('c6a663'))                       # fallen maple and larch
# the falls', the larches' and the stall's own colours
LARCH = [rgb(c) for c in 'f3d890 c6a663 c6a663 c6a663 c6a663 a7843b a7843b a7843b 93c297 508582 425faa 3c396d'.split()]
WATER, WATER_LO, WATER_HI = WHITE, rgb('d1e2eb'), rgb('8ec2fa')              # WATER_HI is pond-autotile's own highlight
BARK, BARK_LO = rgb('7f513b'), rgb('594b45')
ROCK, ROCK_HI, ROCK_LO, ROCK_DK, ROCK_WET = rgb('848295'), rgb('a4b0b5'), rgb('5f6177'), rgb('47485d'), rgb('2a3151')
INDIGO, INDIGO_HI, INDIGO_LO = rgb('314b8e'), rgb('425faa'), rgb('172459')
BOOTH, BOOTH_LO = rgb('322b38'), rgb('21272d')                               # the stall's back cloth, in shadow
EMBER, HUSK_HI, ICE = rgb('ce6a42'), rgb('b1dfdc'), rgb('bbe9ff')            # a coal; a husk's lit edge; the cocktail glass
CRUST_PALE, CHALK, GLARE = rgb('e3c587'), rgb('21272d'), rgb('4b6396')       # a pale loaf; a blackboard; the glare on dark glass
SHADE = rgb('2a3151', 90)                                                    # the pack's ground shade


def on_shade(im, cx, y, w):
    """The sprite, outlined, over the pack's ground shade (2a3151 at alpha 90): the shade gets no ink."""
    outline(im, INK)
    out, d = canvas(im.width // C, im.height // C)
    ground_shade(d, cx, y, w)
    out.alpha_composite(im)
    return out
```

Gone with the old block: `tiles`, `blob`, `AMBER`, `SNOW_LO`, `GLASS_DK`, `LIT*`, `BOARD*`, `AMBERS`,
`LARCH_HI/LO/DK`, `RMOSS*`, `SHADOW`. After the edits below **no `rgb('...')` literal is left inside a
builder** and every `outline(im)` reads `outline(im, INK)`.

**`fingerpost`**: only `outline(im, INK)`. Its PNG must not show in `git status`.

**`larch(rows)`**: replace the body of `build()` (canvas 2 x `rows`, unchanged):

```python
im, d = canvas(2, rows)
h = rows * C
stem(d, 30, 10, h - 7, 4)
d.rectangle([28, h - 7, 35, h - 6], fill=BARK_LO); d.rectangle([28, h - 7, 29, h - 7], fill=BARK)   # the root flare
tiers = 3 * rows - 2                                              # 7 or 10
clumps = []
for i in reversed(range(tiers)):                                  # the lowest first: each tier hangs over the one below
    y = 12 + i * (h - 48) // (tiers - 1)
    w = 6 + i * (18 if rows == 3 else 20) // (tiers - 1) + (i * 5 % 3 - 1)   # how far the bough reaches
    lean = i % 2                                                  # no two tiers end alike
    if w > 12:                                                    # the ends droop, and hang lowest at the tips
        clumps += [(33 - w + lean, y + 4, 4, 3), (30 + w - lean, y + 4, 4, 3)]
    if w > 8:
        clumps += [(32 - w // 2, y + 2, w // 3 + 2, 4), (31 + w // 2, y + 2, w // 3 + 2, 4)]
    clumps.append((32, y, max(4, w // 2), 4))
foliage(im, clumps + [(32, 6, 2, 6)], LARCH, 3 * rows)            # and the leader
im = on_shade(im, 32, h - 10, 16)
px = im.load()
for y in range(h - 10, h - 4):                                    # fallen needles in the shade
    for x in range(14, 51):
        if px[x, y][3] == 90 and speck(x, y, rows) < 8:
            px[x, y] = (GOLD, GOLD_LO)[speck(x, y, 1) % 2]
return im
```

**`falls`** (rock, seam, threads and foam as drawn; the palette swap recolours the rock):
- the shoulder moss: `blob(d, m(15), 46, 11, 5, RMOSS, ...)` becomes `foliage(im, [(m(15), 46, 11, 5)], LEAF, 3 + side)`;
- the moss band loop (`for x in range(2, W - 2): hang = ...`) becomes hanging ferns, then cushions over them:

  ```python
  for n, x in enumerate(range(7, W - 4, 11)):
      if n % 3 != 1:
          foliage(im, [(x + 4, top(x) + 6 + n % 2, 4, 4 + n % 3)], LEAF, 40 + n)
  foliage(im, [(x, top(x) + 1 - (n % 3 == 0), 8 + n % 2, 4 + n % 2) for n, x in enumerate(range(8, W - 6, 10))], LEAF, 262)
  ```
- blown needles `LARCH` / `LARCH_HI` become `GOLD` / `GOLD_HI`; in the threads, spray and foam (still drawn
  after the outline) `WHITE` becomes `WATER` and `SNOW_LO` becomes `WATER_LO`. Do not add or remove a
  `rnd` call: the threads must fall where they do now.

**`corn_stall`, the three fronts**: geometry untouched; swap each name or literal:

| where | was | now |
|---|---|---|
| stall: back cloth | `3b2f33`, `2b2228` | `BOOTH`, `BOOTH_LO` |
| stall: awning ridge | `(WHITE, rgb('4b6396'))` | `(PAPER, INDIGO_HI)` |
| stall: counter top, basket rim; bakery door, lounge barrel top and log ends: the lit tone | `d7a88c`, `d8b07a`, `d3a48c` | `WOOD_HI` |
| stall: shadow under the counter | `SHADOW` | `SHADE` |
| stall: cobs, price card, husked tips | `AMBER`, `fde38a`, `c98f1c` / `e0a526` | `GOLD`, `GOLD_HI`, `GOLD_LO` |
| stall: soy caught on the cob | `8a5a1e` | `BARK` |
| stall: coals | `rgb('e78d7b')` / `AMBER` | `RED_HI` / `EMBER` |
| stall: basket | `b98a55`, `8e6537` | `WOOD`, `WOOD_LO` |
| stall: husks, card stalks | `RMOSS_HI`, `a9cc8e` | `GREEN`, `HUSK_HI` |
| stall: soy pot | `5a3b34`, `2b2228` | `WOOD_DK`, `BOOTH_LO` |
| bakery: gable's foot | `6f3527` | `RED_DK` |
| bakery: vent in the peak | `GLASS_DK` | `GLASS` |
| bakery: pale loaf, pie, the board's loaf | `dba862` | `CRUST_PALE` |
| bakery, lounge: blackboards | `2f3b36`, `25302c` | `CHALK` |
| bakery: chalk lines | `c9d6c8` | `PAPER_LO` |
| jam: clapboard | `BOARD`, `BOARD_LO` | `PAPER`, `PAPER_LO` |
| jam: sign board | `f3e6c8` | `CREAM` |
| jam: every third apple | `c5423c` | `RED_LO` |
| jam, lounge: glint on a jar or bottle | `LIT_HI`, `AMBERS[1]` | `WHITE` |
| lounge: porthole glass and its glint | `AMBERS[2]`, `AMBERS[1]` | `GLASS`, `GLARE` |
| lounge: lettering's soft tone | `8a7440` | `GOLD_LO` |
| lounge: bottles | `2f4a3a`, `5a2f22`, `1f2a3a` | `GREEN_LO`, `RED_LO`, `INDIGO_HI` (they must show on dark glass) |
| lounge: door's top edge | `a67c62` | `WOOD` |
| lounge: lantern | `AMBERS[1]` body, `LIT_HI` core, `GOLD` sides | `GOLD`, `GOLD_HI`, `GOLD_LO` |
| lounge: cocktail glass | `c8f2f6` | `ICE` |

Every lit pane (a `d.rectangle([...], fill=LIT)` or `AMBERS[0]` and the `LIT_HI` / `AMBERS[1]` line along
its top) becomes one `pane(d, x0, y0, x1, y1)` call on the same rectangle, before whatever is drawn over it:

- bakery: attic `(42, 43, 53, 52)`, shop window `(17, 81, 31, 106)`, door `(43, 83, 52, 97)`, east window `(65, 81, 77, 94)`;
- jam: `jam_shelves`' `(x0 + 2, y0 + 2, x1 - 2, y1 - 2)`, dormer `(43, 26, 52, 39)`, door `(43, 82, 52, 99)`;
- lounge: window `(13, 70, 29, 92)`, then its sill `d.rectangle([13, 89, 29, 92], fill=TIMBER_LO)` with
  `d.line([(13, 88), (29, 88)], fill=TIMBER_HI)` (the shelf the bottles stand on, in place of the dim amber
  band); door light `pane(d, 44, 73, 51, 81, step=6)`.

The jam shop's roof: `tiles(...)` and the `MOSS_HI` loop after it become

```python
for y in range(22, 54):                                               # the pack's tile, in green
    x0 = 2 + (53 - y) * 14 // 31
    for x in range(x0, 96 - x0):
        d.point((x, y), fill=roof_tile(x, y - 22, MOSS_ROOF))
    d.point((x0, y), fill=MOSS_HI)
```

Docstrings: the module's says "in the house look (docs/generators-and-checks.md)" in place of "in the
GuttyKreum palette", the larch is "ragged gold clumps shading through green and teal into blue and purple",
and the fronts' windows are no longer "lit" by day (dark glass; `GLOW` lights them at night); `larch` and
`jam_shelves` likewise. `SPRITES`, `GLOW`, `main()` and `--preview` are not touched.

### Other files

- `gamev2/assets/sprites/karuizawa-{larch_0_0,larch_0_1,falls_0_0,corn-stall_0_0,shop-bakery_0_0,shop-jam_0_0,shop-lounge_0_0}.png`:
  rewritten by `python3 tools/generate_karuizawa_art.py`. After the run `git status` must show these seven,
  the tool, and nothing else (not `config.json`, not the fingerpost).
- `gamev2/tools/tests/karuizawa-art.test.js` (new): see Tests.
- `gamev2/docs/landmarks-and-towns.md`, Karuizawa section: one bullet, "**The house look** (#317)": sheet
  colours only held in the tool itself, larches and the falls' moss by `foliage`, dark panes with `GLOW`
  unchanged, the test file's name. In the Ginza bullet, "Each front's lit window and door are glow spots"
  becomes "Each front's window and door are dark glass by day and glow spots ... at night".
- `gamev2/assets/map/world-map.png`: `python3 tools/make_worldmap.py --pil` after the sprites (the overworld
  picture is drawn from them; only this one file changed in the prototype). **Its own commit.**

Commits, as the ticket asks: `gamev2: <what changed> (#289)`, the art (tool, PNGs, test, doc) as one and the
world map as another.

## Data and interfaces

None. No key, size, anchor, `glow`, tile name, prefab, room or config value changes.

## Tests

New `gamev2/tools/tests/karuizawa-art.test.js`, on the pattern of `asahikawa-art.test.js` (same `sheets()`
walk of `art-source/GuttyKreum`, skipping `preview*`), over the eight keys:

1. size is cells x 64, `spriteMetadata` is `anchorX 1/(2w)`, `anchorY 1/(2h)`, `frameCount 1`, and every
   pixel is a 2x2 block;
2. every opaque colour is a sheet colour; the only other alpha is 90, only `2a3151`, only in the two larches
   and the stall, and each of those three has some;
3. at most 32 colours a sprite, none covering half its opaque pixels; `0a1627` present, `000000` absent;
4. none of `f6dc8c fff4d6 f9c22e f0a843 ffd27a` anywhere; each front has more than 200 pixels of `2c2d51`,
   some `4b6396`, and at least two `glow` spots;
5. each larch holds `f3d890 c6a663 a7843b 93c297 508582 425faa 3c396d` in at most 16 colours; the falls
   hold all six of `LEAF`;
6. the tool's source: the two import lines exactly as above, and every `rgb('xxxxxx'` literal and every hex
   in its ramp lists is a sheet colour.

Prototype figures to expect (colours; largest share): fingerpost 10; 29%. Larches 12; 19%. Falls 17; 17%.
Stall 27; 22%. Bakery 26; 26%. Jam 25; 16%. Lounge 32; 24%.

Run, from `gamev2/`:

```bash
node tools/play.js render Karuizawa /work/media/317-before.png     # before touching anything
python3 tools/generate_karuizawa_art.py && git status --short       # seven PNGs and the tool only
python3 tools/make_worldmap.py --pil
node tools/play.js render Karuizawa /work/media/317-after.png      # look at both
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py                                   # no DRIFT
python3 tools/sync_cities.py --check
```

Then the browser regression (`tools/browser/README.md`), and play it: walk in by Tokyo's west gate to the
Ginza and up to the falls, by day and with `?tod=night` (the fronts' windows must glow as before over the
dark glass), on desktop and a phone size, with screenshots. The summary must say, per sprite, whether it
still reads as flat. The prototype's answer: the larches and the falls no longer do; the fronts and the
stall keep their shapes (street elevations, already shaded) and change in glass and colour only.

## Risks and open questions

- The approved look (#278's comment) could not be read from here; this follows the recipe in
  `generators-and-checks.md` and the worked examples on master (`pine`, `maple`, `pub`, #343's keyaki). The
  hexes and clump numbers are the prototype's and may be tuned; the tests hold the rule.
- The larch is paler than the old orange (the pack has no saturated gold) and the wood reads gold over blue.
  If the owner wants it warmer, change only the `LARCH` ramp.
- At night the glow spots now fall on dark glass, not yellow, so the Ginza is dimmer than it was
  (`/work/media/317-play-ginza-night.png`), as in the other redrawn towns. Brightening it is `GLOW`'s alphas
  or `Glows.js`, and is not part of this ticket.
- **This branch is 65 commits behind master.** `tools/house_look.py`, `foliage`, `pane`, `roof_tile`,
  `ground_shade`, `stem` and `speck` exist only there: the work must be done on a tree that has
  `origin/master`. The design was written and prototyped against it.
- The lounge sits at the 32-colour cap (the recipe says up to 24 for a large sprite; #310 set 32 for fronts
  with goods behind glass). A further colour there must replace one.
- `foliage` and `pane` are imported from `generate_sendai_art.py`: a change to them repaints Karuizawa, and
  `check_generators.py` will say so (DRIFT), as it does for the other tools that import them.
- The builders keep Pillow ellipses, chords and polygons: stable on the pinned Pillow only, as today.
- `assets/map/world-map.png` conflicts with any other redraw that lands first: rebuild it after rebasing,
  never merge it.
- Art only: no room is rebuilt. The room that shows the change: Karuizawa (in `TokyoCity`), and the world map.
