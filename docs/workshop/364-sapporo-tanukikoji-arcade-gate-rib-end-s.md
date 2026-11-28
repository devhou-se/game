# Sapporo: Tanukikoji's gate, rib, end sign, roof and brick floor in the house look (#364, part of #305 / #289)

## Context

`gamev2/tools/generate_sapporo_art.py` draws the covered arcade: `tanuki_gate()` (`tanukikoji-gate_0_0`, 4x4),
`tanuki_rib()` (`tanukikoji-rib_0_0`, 4x3, drawn and not placed), `arcade_end()` (`tanukikoji-end-sign_0_0`,
1x4), the shared `arcade_roof()` and the `arcade_brick` autotile (`arcade-brick-autotile_*`, 9 roles). They
predate the house look: the roof is light blue glass in off-pack blues (`6f9fe0 a9d3fb 6583bd`), the bulbs are
`f9c22e`, the snow is two off-pack whites, the brick floor is six colours none of which is in a GuttyKreum
sheet, and every face is a flat fill.

Outcome: the same keys, sizes, anchors and `PIECES` / `FAMILIES` entries, redrawn so that every colour is one
the sheets use, the glass is dark with a slanted glare, the roof is lit at the crown and dark at the eaves,
steel, boards and banners are lit from the upper left, bulbs are dim gold, snow is the pack's blue ramp. The
medallion, the TANUKI KOJI board, the arch and every position stay. Nothing on the map moves.

Not in this ticket: the shop and south-row bodies (#365, #298), Susukino (#366), the station pieces (#368),
`generate_hokkaido.py`, the shared snow helpers and constants, pack art, Odori (#302, done).

The design was prototyped; the code below is what produced `364-design-prototype-sprites.png` and
`364-design-prototype-scene.png` in the ticket's media (before: `364-before-tanukikoji.png`).

## Approach

Replace four functions with the code below and swap four tokens in the fifth. This keeps their geometry
(curves, post and bulb positions, snow profiles, kerb and weave) and changes the tones, adding the shading
the recipe asks for.

- **Glass is the pack's dark window** (`2c2d51`, glare `4b6396` on every ninth diagonal, as
  `generate_sendai_art.pane` and Fukuoka's `glaze`), in three bands down the vault (`444679` at the crown,
  `2a3151` by the eaves) joined by one dithered row each. The pack's blue skylight glass (`5a86de`) was
  prototyped too (`364-design-alternative-blue-glass.png`); dark is chosen because the ticket says glass is
  dark with a slanted glare, and it matches Sendai, Fukuoka and the 7-Eleven beside the arcade.
- **New drawing is self-contained**: its own `T_*` tones, three small helpers (`glass`, `bulb`, `post`), and
  #302's `O_SNOW`, `O_GOLD` and `form()` reused from the same file. `generate_hokkaido.py`, `snow_cap`,
  `tanuki_face` and the shared colour constants are not edited (other tools and sprites use them).
- **Ink stays `0a1627`** (`outline(im)` as now): it is `house_look.INK`, the recipe's silhouette colour, and
  the shop modules that share the roof are outlined in it.
- **`arcade_roof()` is shared** by `shop_souvenir`, `shop_crab`, `shop_drug` and `arcade_south`. It is redrawn
  in place, so those five sprites change in their roof band only (file rows 6-87); its posts and step lines
  are kept byte for byte, so nothing below the roof changes in them. Their bodies are #365's.
- Rectangles, points and straight lines with integer maths, except the medallion's four ellipses and
  `tanuki_face` (kept; the check pins Pillow).

## Changes

### `gamev2/tools/generate_sapporo_art.py`

**1. A new block directly above the `# Tanukikoji` banner (line ~402).** `O_SNOW`, `O_GOLD` and `form` are
defined further down the module and are only used inside function bodies, so the order is fine.

```python
# The house look for the arcade (#364): the pack's colours
T_STEEL = [rgb(c) for c in ('fafcfd', 'd1e2eb', 'bcc7cc', '94a2a8', '848295', '47485d', '2a2636')]   # light to dark
T_RED = [rgb(c) for c in ('e78d7b', 'd16b56', 'aa4d31', '8a3a22')]
T_NAVY = [rgb(c) for c in ('425faa', '314b8e', '172459')]
T_GLASS = [rgb(c) for c in ('444679', '2c2d51', '2a3151')]      # dark glass: at the crown, the body, by the eaves
T_GLARE, T_DEEP = rgb('4b6396'), rgb('191c2a')                   # the slanted glare; a shadow lying on glass
T_BRICK = [rgb(c) for c in ('d16b56', 'c66347', 'aa4d31', '904a37', '8a3a22')]   # lead edge, three bricks, joint


def glass(x, y, band=1):
    """Dark glass at (x, y): a glare line on every ninth diagonal."""
    return T_GLARE if (x + y) % 9 == 0 else T_GLASS[band]


def bulb(d, x, y):
    """A 2x2 bulb in the pack's dim gold (Glows lights the gate's at night)."""
    d.rectangle([x, y, x + 1, y + 1], fill=O_GOLD[1])
    d.point((x, y), fill=O_GOLD[0]); d.point((x + 1, y + 1), fill=O_GOLD[2])


def post(d, x, y0, y1, w, foot, bands=()):
    """A steel post lit from the left, red bands round it, a dark foot (x0, y0, x1, y1)."""
    for i in range(w):
        k = 0 if i == 0 else 1 if i == 1 else 4 if i == w - 1 else 3 if i >= w - 3 else 2
        d.line([(x + i, y0), (x + i, y1)], fill=T_STEEL[k])
        for b in bands:
            d.line([(x + i, b), (x + i, b + 1)], fill=T_RED[0 if i == 0 else 2 if i >= w - 3 else 1])
    fx0, fy0, fx1, fy1 = foot
    d.rectangle([fx0, fy0, fx1, fy1], fill=T_STEEL[5])
    d.rectangle([fx1 - 2, fy0, fx1, fy1], fill=T_STEEL[6]); d.line([(fx0, fy1), (fx1, fy1)], fill=T_STEEL[6])
    d.line([(fx0, fy0), (fx1, fy0)], fill=T_STEEL[4])
```

**2. Replace `arcade_roof` whole** (signature unchanged; the last five lines are today's posts and step):

```python
def arcade_roof(d, posts=True, w=96):
    """One module's length of the arcade: the glass vault seen from the street
    side, dark glass lit at the crown, white steel ribs, snow lying on the crown,
    the eaves beam, a post at each end (so neighbours meet post to post)."""
    ribs = list(range(0, w, 12)) + [w - 1]
    for y in range(6, 34):
        band = 0 if y < 15 else 1 if y < 26 else 2
        for x in range(w):                                        # one dithered row where a band ends
            d.point((x, y), fill=glass(x, y, band - 1 if y in (15, 26) and (x + y) % 2 else band))
    for x in ribs:                                                # ribs, their shadow on the glass to the right
        d.line([(x, 6), (x, 25)], fill=T_STEEL[0]); d.line([(x, 26), (x, 33)], fill=T_STEEL[2])
        if x < w - 1:
            d.line([(x + 1, 8), (x + 1, 33)], fill=T_DEEP)
    for x in range(w):
        if x not in ribs:                                         # a purlin and its shadow
            d.point((x, 20), fill=T_STEEL[2])
            d.point((x, 21), fill=T_DEEP if x - 1 in ribs else T_GLASS[2])
        # snow on the crown, sliding off in places, shaded underneath, its shadow on the glass
        h = 5 + ((x * 5) % 7 in (0, 3)) + (4 if (x // 12) % 3 == 1 and x % 12 not in (0, 11) else 0)
        d.line([(x, 3), (x, 2 + h)], fill=O_SNOW[1]); d.point((x, 3), fill=O_SNOW[0])
        d.point((x, 3 + h), fill=O_SNOW[2]); d.point((x, 4 + h), fill=O_SNOW[3])
        d.point((x, 5 + h), fill=T_STEEL[3] if x in ribs else T_DEEP)
    d.line([(0, 34), (w - 1, 34)], fill=T_STEEL[0])               # the eaves beam, a red stripe
    d.rectangle([0, 35, w - 1, 36], fill=T_STEEL[2])
    d.line([(0, 37), (w - 1, 37)], fill=T_RED[1]); d.line([(0, 38), (w - 1, 38)], fill=T_RED[2])
    d.line([(0, 39), (w - 1, 39)], fill=T_STEEL[5])
    d.rectangle([0, 40, w - 1, 41], fill=T_STEEL[6])              # the shadow under the roof, dithered out
    d.rectangle([0, 42, w - 1, 43], fill=T_STEEL[5])
    for x in range(0, w, 2):
        d.point((x, 42), fill=T_STEEL[6])
    if not posts:
        return
    for x in (0, 92):                                             # the posts
        d.rectangle([x, 40, x + 3, 123], fill=STONE)
        d.line([(x + 3, 40), (x + 3, 123)], fill=STONE_LO)
    d.rectangle([0, 124, 95, 127], fill=STONE_LO)                 # the shop's step
    d.line([(0, 124), (95, 124)], fill=STONE)
```

**3. Replace `tanuki_gate` whole.** Posts, curve, bulbs (`x % 7 == 3`), lettering and medallion stay where
`Glows.SPRITES` expects them. New: shaded board and posts, a shadow under the letters, an ink ring and a lit
rim on the medallion, snow through `form()`.

```python
def tanuki_gate():
    im, d = canvas(4, 4)                 # 128 x 128
    cx = 64
    curve = lambda x: int(round(24 + 22 * ((x - 63.5) / 61) ** 2))
    for x in (5, 113):                   # two steel posts, banded red
        post(d, x, 44, 122, 10, (x - 2, 118, x + 11, 125), bands=(58, 62, 100))
    for x in range(3, 125):              # red board following the curve, cream edged, lit from above
        top = curve(x)
        d.line([(x, top + 2), (x, top + 21)], fill=T_RED[2] if x >= 122 else T_RED[1])
        d.line([(x, top + 17), (x, top + 21)], fill=T_RED[2])
        if (x + top) % 2:
            d.point((x, top + 16), fill=T_RED[2])
        d.point((x, top + 2), fill=T_RED[0]); d.point((x, top + 21), fill=T_RED[3])
        d.point((x, top), fill=T_STEEL[0]); d.point((x, top + 1), fill=CREAM)
        d.point((x, top + 22), fill=CREAM); d.point((x, top + 23), fill=CREAM_LO)
        if 5 <= x <= 14 or 113 <= x <= 122:                       # its shadow on the posts
            d.line([(x, top + 24), (x, top + 25)], fill=T_STEEL[4])
    for x in range(3, 125, 7):           # bulbs under the arch
        bulb(d, x, curve(x) + 25)
    for word, x0 in (('TANUKI', 9), ('KOJI', 87)):   # lettering along the curve, a shadow under it
        for i, ch in enumerate(word):
            gx = x0 + i * 6
            y = curve(gx + 2) + 8
            text(d, ch, gx + 1, y + 1, T_RED[3]); text(d, ch, gx, y, T_STEEL[0])
    # ---- the tanuki medallion on the crown, snow on it and along the arch --------
    d.ellipse([cx - 20, 1, cx + 19, 40], fill=INK)                # inked off the board
    d.ellipse([cx - 19, 2, cx + 18, 39], fill=GOLD)
    d.ellipse([cx - 18, 3, cx + 17, 38], fill=CREAM)
    d.ellipse([cx - 17, 4, cx + 16, 37], outline=RED)
    px = im.load()
    for y in range(1, 41):               # the rim and the disc lit from the upper left
        for x in range(cx - 20, cx + 20):
            c, dx, dy = px[x, y], x - cx, y - 20
            if c == GOLD and abs(dx + dy) > 8:
                px[x, y] = O_GOLD[0] if dx + dy < 0 else O_GOLD[2]
            elif c == RED and dx + dy > 8:
                px[x, y] = T_RED[2]
            elif c == CREAM and dx + dy > 14 and dx * dx + dy * dy > 169:
                px[x, y] = CREAM_LO
    tanuki_face(d, cx, 22, 12)
    for x in range(3, 125):              # snow along the arch
        if abs(x - 63.5) < 21:
            continue
        top = curve(x)
        h = 2 + ((x * 7) % 5 in (0, 1))
        d.line([(x, top - h), (x, top - 1)], fill=SNOW)
        d.point((x, top), fill=SNOW_LO)
    for x in range(cx - 13, cx + 13):    # snow on the medallion
        tt = (x - cx) / 19
        top = int(round(20.5 - 18.5 * math.sqrt(max(0, 1 - tt * tt)))) - 1
        h = 2 + (x % 4 == 0)
        d.line([(x, top), (x, top + h)], fill=SNOW)
        d.point((x, top + h + 1), fill=SNOW_LO)
    form(im, O_SNOW, O_SNOW_OLD)
    outline(im)
    return im
```

**4. Replace `tanuki_rib` whole:**

```python
def tanuki_rib():
    """One rib of the arcade's roof: the gate's arch without its board - white
    steel, dark glass between the chords, bulbs, three hanging banners. Under the
    roof, so no snow. Walk through the two middle cells."""
    im, d = canvas(4, 3)                 # 128 x 96
    for x in (5, 113):
        post(d, x, 34, 90, 10, (x - 2, 86, x + 11, 93), bands=(48, 52))
    top = lambda x: int(round(6 + 28 * ((x - 63.5) / 59) ** 2))
    for x in range(5, 123):
        y = top(x)
        for i in range(4, 11):                                    # glass between the chords
            d.point((x, y + i), fill=T_DEEP if x % 8 == 1 else glass(x, y + i, 1 if i < 8 else 2))
        for i, k in ((0, 0), (1, 1), (2, 3), (11, 1), (12, 2), (13, 4)):   # the chords, the lower one in shade
            d.point((x, y + i), fill=T_STEEL[k])
        d.point((x, y + 3), fill=T_DEEP)                          # the upper chord's shadow
        if x % 8 == 0:
            d.line([(x, y + 3), (x, y + 10)], fill=T_STEEL[0])    # struts
        if 5 <= x <= 14 or 113 <= x <= 122:
            d.point((x, y + 14), fill=T_STEEL[4])
    for x in range(10, 123, 7):                                   # bulbs under the arch
        bulb(d, x, top(x) + 15)
    for bx, ramp in ((30, T_RED), (58, T_NAVY), (86, T_RED)):     # banners: lit left, shaded right and low
        y = top(bx + 5) + 14
        d.line([(bx + 5, y), (bx + 5, y + 3)], fill=T_STEEL[5])
        d.rectangle([bx, y + 4, bx + 10, y + 26], fill=ramp[1])
        d.rectangle([bx, y + 22, bx + 10, y + 26], fill=ramp[2])
        for i in range(1, 8):
            if (bx + i + y + 21) % 2:
                d.point((bx + i, y + 21), fill=ramp[2])
        d.line([(bx, y + 6), (bx, y + 26)], fill=ramp[0]); d.rectangle([bx + 8, y + 6, bx + 10, y + 26], fill=ramp[2])
        d.line([(bx, y + 4), (bx + 10, y + 4)], fill=WOOD_LO); d.line([(bx, y + 5), (bx + 10, y + 5)], fill=WOOD_DK)
        d.rectangle([bx + 3, y + 11, bx + 7, y + 13], fill=T_STEEL[0])   # a paw print
        d.line([(bx + 4, y + 10), (bx + 6, y + 10)], fill=T_STEEL[0])
        d.line([(bx + 4, y + 14), (bx + 6, y + 14)], fill=T_STEEL[0])
        for px_, py_ in ((2, 8), (5, 7), (8, 8)):
            d.point((bx + px_, y + py_), fill=T_STEEL[0])
        for yy in (17, 19):
            d.line([(bx + 3, y + yy), (bx + 7, y + yy)], fill=T_STEEL[0])
    outline(im)
    return im
```

**5. Replace `arcade_end` whole** (the upper bulbs move up one row, to sit clear of the frame):

```python
def arcade_end():
    """Where the arcade's roof stops at an east or west end: one more bay of
    the glass, a post, and the upright sign (タヌキ) the E-W entrances carry."""
    im, d = canvas(1, 4)                 # 32 x 128
    arcade_roof(d, posts=False, w=32)
    post(d, 13, 44, 123, 6, (10, 118, 21, 125))
    d.rectangle([5, 46, 26, 104], fill=CREAM)                     # the sign: a cream frame lit from the upper left
    d.line([(5, 46), (26, 46)], fill=T_STEEL[0]); d.line([(5, 46), (5, 104)], fill=T_STEEL[0])
    d.line([(26, 46), (26, 104)], fill=CREAM_LO); d.line([(5, 104), (26, 104)], fill=CREAM_LO)
    d.rectangle([7, 48, 24, 102], fill=T_RED[1])                  # its red face, shaded low and on the right
    d.rectangle([7, 85, 24, 102], fill=T_RED[2]); d.rectangle([23, 48, 24, 102], fill=T_RED[2])
    for x in range(8, 23):
        if (x + 84) % 2:
            d.point((x, 84), fill=T_RED[2])
    d.line([(7, 48), (24, 48)], fill=T_RED[0]); d.line([(7, 48), (7, 102)], fill=T_RED[0])
    d.line([(7, 102), (24, 102)], fill=T_RED[3])
    d.rectangle([13, 105, 18, 106], fill=T_STEEL[4])              # the sign's shadow on the post
    kana(d, ('ta', 'nu', 'ki'), 10, 52, T_RED[3], scale=2, vertical=True)
    kana(d, ('ta', 'nu', 'ki'), 9, 51, T_STEEL[0], scale=2, vertical=True)
    for y in (44, 105):                                           # bulbs above and below
        for x in (8, 15, 22):
            bulb(d, x, y)
    outline(im)
    return im
```

**6. `arcade_brick`: four token swaps, the weave and the kerb untouched.** `tones` becomes
`(T_BRICK[1], T_BRICK[1], T_BRICK[2], T_BRICK[3], T_BRICK[2])`; `BRICK_DK` (the joint) becomes `T_BRICK[4]`;
`BRICK_HI` (the lead edge) becomes `T_BRICK[0]`; the kerb's two `WHITE` become `T_STEEL[0]` (its `STONE*`
tones are the pack's already).

Nothing else in the file changes: no import, no shared constant (`BRICK*`, `AMBER`, `DARK` stay, others use
them), no `PIECES` / `FAMILIES` / `ROLES` entry, no description, no docstring line.

### Generated files

- `gamev2/assets/sprites/`: 17 PNGs change. This ticket's 12 (`tanukikoji-gate_0_0`, `tanukikoji-rib_0_0`,
  `tanukikoji-end-sign_0_0`, the nine `arcade-brick-autotile_*`) and the roof band of five more
  (`tanukikoji-shop-souvenir|crab|drug_0_0`, `tanukikoji-south-row-a|b_0_0`). The tool saves all 63 of its
  PNGs: `git checkout` any of the other 46 that show as modified (same pixels, different bytes, as #302 saw)
  so the commit holds 17.
- `gamev2/assets/map/world-map.png` (and `.json` if it changes): `python3 tools/make_worldmap.py --pil`, in
  its own commit after the art. `check_generators.py` fails on a stale map.
- `gamev2/config.json`, `gamev2/tiled/`, `devhouse.world`: must come out unchanged (`git status`).

### `gamev2/docs/landmarks-and-towns.md`

"Sapporo's own art", after the Odori sentence: one sentence that the arcade's gate, rib, end sign, roof
(`arcade_roof`, so the roof band of the shop and south-row modules too) and `arcade-brick-autotile` are in the
house look (#364): dark glass with a slanted glare, the `T_*` tones, dim gold bulbs, `0a1627` ink.

### `gamev2/tools/tests/sapporo.test.js`

One new test, "Tanukikoji: the gate, the rib, the end sign and the brick floor are in the pack's colours -
dark glass, dim gold bulbs, shaded snow - at the sizes the map places them by (#289)". Decode the 12 PNGs as
the Odori test above it does and assert:

- sizes: gate 256x256, rib 256x192, end sign 64x256, each tile 64x64;
- every pixel's alpha is 0 or 255, every 2x2 block is one colour (pixel-doubled), and every opaque colour is
  one of these 34: `0a1627 172459 191c2a 2a2636 2a3151 2c2d51 314b8e 425faa 444679 47485d 4b6396 594b45
  848295 86624f 8a3a22 904a37 94a2a8 99a1ca a7843b aa4d31 b7c3e3 bb8971 bcc7cc be9e8c c66347 c6a663 d16b56
  d1e2eb e4cecc e78d7b ecfaff f3d890 fafcfd ffffff`;
- no colour covers half of any of the 12; the three sprites have at most 24 colours each (prototype: 24, 23,
  24) and contain `0a1627` and `c6a663`;
- the rib and the end sign contain `2c2d51` and `4b6396` (glass and glare); the gate and the end sign contain
  `ecfaff` and `b7c3e3` (shaded snow);
- `arcade-brick-autotile_center` has exactly `d16b56 c66347 aa4d31 904a37 8a3a22`.

## Data and interfaces

None. Sprite keys, sizes, anchors (`spriteMetadata`), `tileNames`, autotile roles, prefabs, `solid` / `walk`,
`Glows.SPRITES` and the blog spot are unchanged. `T_STEEL`, `T_RED`, `T_NAVY`, `T_GLASS`, `T_GLARE`, `T_DEEP`,
`T_BRICK`, `glass`, `bulb` and `post` are new module-level names in `generate_sapporo_art.py`; nothing imports
them.

## Tests

From `gamev2/` (take `node tools/play.js render Sapporo /tmp/before.png` before editing):

```bash
python3 tools/generate_sapporo_art.py --scenes /tmp/sap      # the same 63 keys and sizes printed as before
node tools/play.js render Sapporo /tmp/after.png             # the arcade is rows 32-43
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py        # after make_worldmap.py --pil; no DRIFT
python3 tools/sync_cities.py --check
```

- Look at before and after, and at `/tmp/sap/sapporo_art_tanukikoji.png` (the only place the rib shows), and
  name in the summary any sprite that still reads as flat. Expected to be named: the shop and south-row bodies
  under the new roof (lit yellow windows, old snow), which are #365's.
- Browser: `tools/browser/regress.js` (`tools/browser/README.md`), then walk Tanukikoji on a Hokkaido trip
  date at desktop and phone size, by day and with `?tod=night` (the gate's glow sits on its bulbs and
  medallion), through the gate's two middle cells and along the brick; screenshots to `/work/media/`. Say so
  if it could not be run.
- Commits: `gamev2: <what changed> (#289)`, the art (tool, 17 PNGs, test, doc), then the world map.

## Risks and open questions

- **The approved look (#278's comment) could not be read from here.** The look is taken from the ticket's
  words, the recipe and the worked examples on master. The close call is the roof's glass. For the blue
  alternative (close to the media picture) change three constants: `T_GLASS` to `5a86de 425faa 314b8e`,
  `T_GLARE` to `7db9fa`, `T_DEEP` to `172459`, then the test's palette and glass colours, and re-count the
  end sign's colours.
- **The roof is ahead of what stands under it.** Until #365 / #298 the shop and south-row bodies keep lit
  yellow windows and old-white `snow_cap` snow under a dark roof with pack-blue snow. It read acceptably in
  the prototype scene.
- **Siblings edit the same file** (#365, #366, #368, #298). The conflict surface here is the new block and
  five functions; `arcade_roof` is the one #365 / #298 may also touch, and whoever lands second re-runs
  the tool after rebasing. `world-map.png` conflicts with every redraw: rebuild it after rebasing, do not
  merge it.
- **Ink.** Odori's nine use `080d16` (#302) and its test lists `0a1627` as old for those nine only. If the
  owner wants one ink across Sapporo it is the `outline(im)` call in three builders here.
- **Colour budget.** The gate and the end sign sit at the recipe's 24; a new tone needs another dropped. The
  floor's centre tile is five colours, the joint `8a3a22` a third of it: calm on purpose, as the pack's
  paving is, so the test does not ask 8 colours of a tile.
- **Pillow.** The medallion's ellipses and `tanuki_face` are pixel-stable only on the pinned Pillow, as today.
