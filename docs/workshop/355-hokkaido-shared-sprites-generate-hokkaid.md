# Hokkaido shared sprites redrawn in the house look (#355, part 1 of 3 of #285)

## Context

`gamev2/tools/generate_hokkaido.py` writes 23 pictures. The count, which the triage comment asked to settle:
5 in its `SPRITES` table (`sapporo-clock-tower_0_0` 5x8, `sapporo-tv-tower_0_0` 6x13, `asahikawa-bridge_0_0`
2x5, `ramen-banner_0_0` 1x2, `road-plain_0_0` 1x1) and 18 snow-fringe recolours its `snow_fringe()` writes
(`dirt-snow-autotile_*` and `gravel-snow-autotile_*`, 9 roles each). `make_snow_tiles.py` (#357) does not
write those 18; `SNOW_FAMILIES` lives here.

They predate the house look (#279; "House look: GuttyKreum" in `gamev2/docs/generators-and-checks.md`).
Measured against the 11 sheets in `art-source/GuttyKreum`:

| Picture | Now | Off the recipe |
|---|---|---|
| Clock Tower | 20 colours | snow `f2f5fb`/`c9d6ea` (in no sheet); bright flat glass `4b6396`; brick-bond "tiles" on a sheet-metal roof; `d.ellipse`/`d.polygon`/`math.sin` in the output path |
| TV Tower | 19 colours | `f9c22e`, `1c1c22`, `f2f5fb`, `c9d6ea` (in no sheet); bright glass; flat green deck and flat grey base; `ImageDraw.line` with widths and a float `**` in the output path; the base's last window runs into its right edge |
| bridge | 12 colours, one covers 46% | `d2a58c`, `f2f5fb`, `c9d6ea`; flat deck |
| banner | 9 colours, one covers 46% | `f2f5fb`, `c9d6ea`; flat cloth; hand-set 9px glyphs instead of PixelMplus12 |
| 16 fringe tiles (every role but `center`) | | the bank is three tones in no sheet: `e8f0f9`, `c4d0e0`, `a0b0c8` |
| `road-plain`, the two `center` tiles | pack pixels only | nothing: they stay as they are |

Where a player sees them: the Clock Tower at Sapporo (37,11) and the TV Tower at Sapporo (47,17);
`gravel-snow` along the rail corridors of Sapporo (168 cells) and Asahikawa (126); `dirt-snow` on
Asahikawa's paths (82). The bridge and the banner are placed in no room today (prefabs only;
`generate_houses.SHOP_SIGNS` names the banner). `road-plain` is in eleven rooms and does not change.

Constraints from the ticket: keys, sizes and anchors stay, so no map, config or placement change; the
colour constants and helpers of this file are imported by 16 other tools and must keep their names and
signatures; DRIFT in `check_generators.py` only for what this part redraws; the snow, road and bridge tile
tools and the Sapporo/Asahikawa art tools (#357, #359, #302, #305, #310) are not touched.

## Approach

A design-stage prototype was drawn, measured and rendered in a scratch copy (images on the ticket:
`355-sprites-before-prototype.png`, `355-sapporo-towers-before-prototype.png`,
`355-asahikawa-snow-fringe-before-prototype.png`). Its code is the appendix: start from it.

1. **Nothing another tool imports changes.** Every existing module-level name keeps its value and
   behaviour: `C`, `CLEAR`, `rgb`, all the colour constants (including `SNOW`, `SNOW_LO` and `AMBER`, whose
   values are in no sheet: other tools still draw with them, and changing them would redraw sprites that
   belong to other tickets), `canvas`, `outline`, `snow_cap`, `tiles`, `window`, `GLYPHS`, `FLAT`. The
   redrawn builders use new names beside them and `house_look` (a leaf, so no cycle). Only `clapboard`,
   which nothing imports, goes. With the prototype in place `check_generators.py` reported 74 tools `ok`,
   its usual one `skip` (`extract_city`, no Japanese system font here) and one DRIFT, `make_worldmap`;
   after `make_worldmap.py --pil` only `assets/map/world-map.png` differed.
2. **The four drawn sprites keep their composition and footprint** (the colliders in `make_prefabs.py`, the
   door at Clock Tower cell (2,7), the TV Tower's entrance at half-size x 80..111, and `blog_to_npc`'s
   anchors in front of both depend on them) and are redrawn inside it by the recipe: sheet colours only;
   red sheet-metal roofs with fanned seams, lit on the left and turned from the light on the right; dark
   glass `2c2d51` with a slanted glare `4b6396` and a shaded head `2a3151` (the 7-Eleven's and the pub's
   pane); the clock's figures in dim gold `f3d890` on a night panel; lying snow `fafcfd` / `e1e9ec` /
   `bfd2db`; a lip's one-row shadow under every eave, canopy and rail; rectangles, points and 1-bit text
   only, integer maths only.
3. **The silhouette stays ink `0a1627`**, as `outline(im)` draws it now and as the recipe measures it. The
   7-Eleven, the pub and the yatai are edged in navy `172459`, but the buildings these two towers stand
   between in Sapporo (the pack's `highrise-apartment`, and `sapporo-akarenga`) are edged in ink, and the
   recipe's test (`house-look.test.js`) holds ink.
4. **The fringe's snow is the snow field's own pixels.** A grass pixel `83af6f` of the source tile becomes
   the pixel at the same (x, y) of `assets/sprites/snow-autotile_center.png`; the two edge tones become
   sheet colours (`508582` -> `bfd2db`, `425faa` -> `adb2c2`). The plain swap to a sheet colour was tried
   first (`e1e9ec`, the nearest): against today's field (`e8f0f9` with noise) it shows as a grey band
   along every path and rail bed. Taking the field's pixels has no seam now and none after #357 redraws
   the field, and `check_generators.py` then reports `generate_hokkaido` as DRIFT until this tool is run
   again, so the two cannot fall out of step silently. Until #357 lands the bank's body therefore still
   holds the field's off-sheet tones; that is #357's to fix, in one place.
5. **`road-plain` is not redrawn**: it is pack road pixels with the lane line painted out, all sheet
   colours, and follows the road tiles by itself.
6. **A run that changes nothing writes nothing.** `main()` saves a PNG only when its pixels differ from the
   file's (today a re-run rewrites all 23 files with other bytes), and says which were redrawn: that list
   is the "which sprites changed" of the ticket's Done-when.

Prototype measurements (the test below holds these):

| Sprite | Colours | Largest colour | Alpha vs today (half-size px) |
|---|---|---|---|
| Clock Tower | 24 (the cap) | `e4cecc` 25% | 57 differ, at the roof's hips |
| TV Tower | 22 | ink 27% | 1070 differ: the lattice is plotted by integers, same profile |
| bridge | 15 | `a68777` 33% | none |
| banner | 12 | `d16b56` 43% | cloth 3px wider and 5px longer, for PixelMplus12 |

## Changes

### `gamev2/tools/generate_hokkaido.py`

- **Imports**: add `math` (for `math.isqrt` only), `os`, and `import house_look as hl`. Remove the
  `import math` inside `clock_tower`.
- **Keep unchanged**, with one comment line saying they stay for the tools that import them: everything
  listed in Approach 1. Delete `clapboard`.
- **Add** (appendix, verbatim unless a render asks for a pixel): the new tone constants; `lying_snow`
  (`snow_cap`'s lumps in sheet tones), `seg` (integer Bresenham), `disc`, `pane`, `sash`, `boards`,
  `sheet_roof`, `STAR`, `TICKS`, `SHAFT`, `LEGS`; and the four builders `clock_tower`, `tv_tower`, `bridge`,
  `ramen_banner` rewritten. No `d.line`, `d.ellipse`, `d.polygon`, float or `ImageDraw` text in them.
- **`SPRITES`, `FLAT`, `DIRT_ROLES`, `SNOW_FAMILIES`, `road_plain`**: unchanged.
- **Fringe**:
  ```python
  SNOW_FIELD = (131, 175, 111)      # the fringe's grass: becomes the snow field's own pixels
  SNOW_FRINGE = {(80, 133, 130): rgb('bfd2db')[:3], (66, 95, 170): rgb('adb2c2')[:3]}
  ```
  `snow_fringe()` opens `assets/sprites/snow-autotile_center.png` once (`.convert('RGBA').load()`) and, per
  pixel: `SNOW_FIELD` -> `field[x, y][:3] + (a,)`; a key of `SNOW_FRINGE` -> its value; anything else kept.
- **Saving**: a module function used by `main()` and `snow_fringe()` in place of `im.save(...)`:
  ```python
  def save(im, key):
      """Write assets/sprites/<key>.png unless it holds these pixels already. True if it changed."""
      path = f'assets/sprites/{key}.png'
      if os.path.exists(path):
          old = Image.open(path).convert('RGBA')
          if old.size == im.size and old.tobytes() == im.tobytes():
              return False
      im.save(path)
      return True
  ```
  `main()` appends `, redrawn` to a sprite's line when it changed; `snow_fringe` prints
  `{dst_fam}: 9 roles, {n} redrawn`. The `config.json` writing is unchanged.
- **Docstring**: the sprites are in the house look (#355), not "shaded pixel art in the GuttyKreum
  palette"; the banner's text is PixelMplus12 (`fonts/`, as `house_look.text` reads it), no longer "no font
  needed"; the fringe takes the snow field's pixels, so run after `make_snow_tiles.py` and again whenever
  the snow field changes.

### Generated files (from `gamev2/`, after rendering the "before" pictures, see Tests)

1. `python3 tools/generate_hokkaido.py`. Expected `redrawn`: the Clock Tower, the TV Tower, the bridge, the
   banner, 8 `dirt-snow` and 8 `gravel-snow` roles. Not `road-plain`, not the two `center` tiles.
   `git status` must show exactly those 20 PNGs under `assets/sprites/` and **no** change to `config.json`
   (the prototype's was byte-identical) or `tiled/`.
2. `python3 tools/make_worldmap.py --pil` (the picture of Sapporo and Asahikawa changed): it rewrites
   `assets/map/world-map.png` only; commit it.
3. Do not run any other generator, `make_prefabs.py` or `config_to_tiled.py`: nothing they read changed.

### `gamev2/tools/tests/hokkaido-art.test.js` (new; found by name)

In the shape of `house-look.test.js` (`module.exports = ({ test, assert, fs, path, GV2 }) => ...`, `tools/png`,
and that file's `sheets()` copied: every opaque colour of the non-`preview*` PNGs under
`art-source/GuttyKreum`). Two tests:

1. *the Clock Tower, the TV Tower, the bridge and the banner are in the house look, at the sizes and anchors
   the maps place them by (#355)*. For each of the four:
   - size `[320,512]`, `[384,832]`, `[128,320]`, `[64,128]`; `spriteMetadata` deep-equals
     `{ frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }`, plus `depthBias: -200` for the bridge;
   - every pixel's alpha is 0 or 255, and every 2x2 block from even coordinates is one colour;
   - every opaque pixel with a clear 4-neighbour **inside the picture** is `0a1627` (the eaves touch the
     picture's edge, so a pixel on the edge is not judged by what is beyond it);
   - opaque colours: 17 to 24 for the towers, 8 to 16 for the bridge and the banner; none covers half of the
     opaque pixels; every one is in `sheets()`;
   - both towers: more `2c2d51` than `4b6396` (dark glass, the glare on it); the Clock Tower's door cell
     (2,7) holds `86624f` (the doors) and the TV Tower's cells (2,12) and (3,12) hold `2c2d51` (the entrance
     the posts are anchored in front of); the TV Tower holds `f3d890` (the clock's figures).
2. *the snow bank beside the dirt and gravel paths is the snow field's own pixels, edged in two sheet tones
   (#355)*. For each family in `{ 'dirt-outside-autotile': 'dirt-snow-autotile', 'gravel-autotile':
   'gravel-snow-autotile' }` and each of the 9 roles, with `src`, `dst` and `snow-autotile_center` decoded:
   `spriteMetadata[dst]` deep-equals `spriteMetadata[src]`; for every pixel, `dst` is the field's pixel
   where `src` is `83af6f`, `bfd2db` where `508582`, `adb2c2` where `425faa`, and `src`'s pixel otherwise
   (alpha always `src`'s). And every opaque colour of `dst` that is not one of the field's is in `sheets()`.

### Docs

- `gamev2/docs/landmarks-and-towns.md`: the two table rows (lines 20-21) say "drawn in the house look by
  `tools/generate_hokkaido.py`"; the **Art** bullet of the Hokkaido section (line 745 on) says the same,
  that the banner's text is PixelMplus12, that the fringe takes `snow-autotile_center`'s pixels and its two
  edge tones from the sheets (so the tool runs after `make_snow_tiles.py` and again when the field
  changes), and that a re-run writes only what changed. Put `make_snow_tiles.py` before
  `generate_hokkaido.py` in the **Build order** bullet (line 806).
- `gamev2/docs/generators-and-checks.md`, "House look": add `generate_hokkaido.py` to the tools drawn by
  the recipe, in one clause. Nothing else: the recipe does not change.

## Data and interfaces

None change. Sprite keys, sizes, `spriteMetadata`, `tileNames`, prefabs, `tilePalette` and every room are
as committed; `config.json` comes out byte-identical. No name another tool imports changes value or
signature. One new input: `generate_hokkaido.py` reads `assets/sprites/snow-autotile_center.png`
(`make_snow_tiles.py`'s output; committed, and `check_generators.py` copies `assets/sprites` to its scratch
project already), as it reads the road tiles for `road-plain`.

Rooms whose picture changes: **Sapporo, Asahikawa** (art only; no map data is edited). The world map
(`assets/map/`) is rebuilt.

## Tests

From `gamev2/`:

```bash
node tools/test_game.js                 # includes the new hokkaido-art.test.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # no DRIFT (extract_city is `skip` here: it needs a system font)
python3 tools/sync_cities.py --check
```

- Between steps 1 and 2 of "Generated files", `check_generators.py` must report exactly one DRIFT,
  `make_worldmap`. Any other DRIFT means a name another tool imports changed: undo that, do not re-run
  the other tool.
- Run the tool twice: the second run prints no `redrawn`, and `git status` is unchanged.
- **Before / after**, into `/work/media/` with captions (no subfolders). Before touching the tool:
  `node tools/play.js render Sapporo /tmp/sapporo-before.png` and the same for Asahikawa; again after.
  Compare by crop, side by side: the towers, crop `(2176, 576, 3584, 1984)` of the Sapporo render; a path,
  crop `(1408, 1728, 1728, 1952)` of the Asahikawa render at 2x, and a stretch of each town's rail bed
  (rows 2 to 6). Also a contact sheet of the four sprites before and after
  (`python3 tools/house_look.py --sheet OUT.png --scale 2 PNG...`) and one beside pack neighbours
  (`highrise-apartment_0_0`, `sapporo-akarenga_0_0`). Look at them: the snow bank must not show as a band.
- **Browser** (a player sees this): `tools/browser/regress.js` per `tools/browser/README.md`; no assertion
  is expected to change. Then play it: walk to the Clock Tower's porch (Sapporo (39,19)) and the TV Tower's
  entrance ((50,30)) and along an Asahikawa path, on desktop and at a phone size, by day and with
  `?tod=night`, and look at the screenshots (both towers still hide the player only where they did: the
  Clock Tower's top row, the TV Tower's mast). Say in the summary what could not be run.
- Commit as `gamev2: ... (#285)` per the ticket; the summary lists the 20 changed sprites, the rooms
  (Sapporo, Asahikawa) and the rebuilt world map.

## Risks and open questions

- **Ink or navy silhouette.** Approach 3 keeps ink. If the owner wants the 7-Eleven's navy edge on the two
  towers, it is `outline(im, NAVY)` in two builders and the test's `0a1627`; nothing else moves.
- **#357 (snow tiles) is coupled, on purpose.** When it changes `snow-autotile_center`, it must re-run
  `generate_hokkaido.py` and commit the 16 fringe tiles (`check_generators.py` says so). If #357 lands
  first, this part just runs against the new field. #357's ticket text speaks of "the `SNOW_FAMILIES`
  mapping" as if `make_snow_tiles.py` held it; it is here and stays here. If #357 chooses a field whose
  shadow tones differ from `bfd2db` / `adb2c2`, the two entries of `SNOW_FRINGE` are where to follow it.
- **The Clock Tower is at the 24-colour cap.** Adding a tone means dropping one (`a68777` on the doors'
  lit edge and `2a3151` are the cheapest to lose).
- **The banner's silhouette grows** (cloth to half-size x 26, y 59) so that ラーメン fits at 12px. It is
  placed nowhere and its prefab's collider (cell (0,1)) is unchanged. `GLYPHS` stays for
  `generate_fukuoka_art` and `generate_hokuriku_art`.
- **`assets/map/world-map.png` is one binary file** every outdoor art change rewrites: if the branch is
  rebased over another art change, rebuild it again rather than merge it.
- **Off-sheet values stay in the exported constants** (`SNOW`, `SNOW_LO`, `AMBER`) until the tools that
  import them are redrawn by their own tickets; this file no longer draws with them.

## Appendix: the prototype's drawing code

Replaces `clapboard` and the four builders; `GLYPHS` stays in the file, unused by it. Half-size
coordinates; the geometry is today's. It ran as written (Pillow 11.3.0): the numbers in Approach are its.

```python
# ---- the house look (docs/generators-and-checks.md): tones the four drawn sprites add ------
# (every one a colour of the sheets; the constants above stay as they are for the tools that import them)
SNOW_LIT, SNOW_BODY, SNOW_EDGE = rgb('fafcfd'), rgb('e1e9ec'), rgb('bfd2db')
RED_INK = rgb('8a3a22')                  # the red ramp's darkest: lines inside red
GLASS_SH = rgb('2a3151')                 # a pane's shaded head
GREEN_LIT, GREEN_DK = rgb('6c8e7f'), rgb('2e4040')
STEEL_HI, STEEL = rgb('dae2e4'), rgb('a4b0b5')
PLANK = rgb('a68777')
LAMP = rgb('f3d890')                     # dim gold: a lit figure by day
NIGHT = rgb('191c2a')


def lying_snow(d, x0, x1, y, depth=3, seed=0):
    """snow_cap's lumps in the sheets' tones: lit, its lowest row in the body tone, the under-edge blue."""
    for x in range(x0, x1 + 1):
        h = depth + ((x * 7 + seed * 13) % 5 in (0, 1)) - ((x * 3 + seed) % 7 == 0)
        d.rectangle([x, y, x, y + h - 1], fill=SNOW_LIT)
        if h > 2:
            d.point((x, y + h - 1), fill=SNOW_BODY)
        d.point((x, y + h), fill=SNOW_EDGE)


def seg(put, x0, y0, x1, y1):
    """put(x, y) along the segment, by integer steps (Bresenham): no ImageDraw.line."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        put(x0, y0)
        if (x0, y0) == (x1, y1):
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def disc(d, x0, y0, n, fill):
    """A filled circle in the n x n box at (x0, y0), n even, row by row."""
    for j in range(n):
        t = 2 * j + 1 - n
        half = (math.isqrt(n * n - t * t) + 1) // 2
        d.rectangle([x0 + n // 2 - half, y0 + j, x0 + n // 2 + half - 1, y0 + j], fill=fill)


def pane(d, x0, y0, x1, y1, step=9):
    """The pack's window: dark glass, a slanted glare, a shaded head (generate_sendai_art.pane)."""
    d.rectangle([x0, y0, x1, y1], fill=GLASS_DK)
    for k in range(-(y1 - y0), x1 - x0, step):
        for t in range(y1 - y0 + 1):
            x, y = x0 + k + t, y1 - t
            if x0 <= x <= x1:
                d.point((x, y), fill=GLASS)
    d.rectangle([x0, y0, x1, y0], fill=GLASS_SH)


def sash(d, x0, y0, x1, y1):
    """A sash window in a green frame: the frame lit on its top and left, a pane, a cross of
    glazing bars, a white sill and its shadow on the boards."""
    d.rectangle([x0, y0, x1, y1], fill=GREEN_LO)
    d.rectangle([x0, y0, x1, y0], fill=GREEN); d.rectangle([x0, y0, x0, y1], fill=GREEN)
    pane(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle([mx, y0 + 1, mx, y1 - 1], fill=GREEN_LO)
    d.rectangle([x0 + 1, my, x1 - 1, my], fill=GREEN_LO)
    d.rectangle([x0 - 1, y1 + 1, x1 + 1, y1 + 1], fill=SNOW_LIT)
    d.rectangle([x0 - 1, y1 + 2, x1 + 1, y1 + 2], fill=CREAM_LO)


def boards(d, x0, y0, x1, y1):
    """Clapboard: cream boards, the shadow under each lap every third row, a lit corner board on
    the left, the right-hand end turned from the light."""
    d.rectangle([x0, y0, x1, y1], fill=CREAM)
    for y in range(y0 + 2, y1 + 1, 3):
        d.rectangle([x0, y, x1, y], fill=CREAM_LO)
    d.rectangle([x0, y0, x0 + 1, y1], fill=SNOW_LIT)
    d.rectangle([x1 - 5, y0, x1 - 1, y1], fill=CREAM_LO)
    for y in range(y0 + 2, y1 + 1, 3):
        d.rectangle([x1 - 5, y, x1 - 1, y], fill=CREAM_DK)
    d.rectangle([x1, y0, x1, y1], fill=CREAM_DK)


def sheet_roof(d, rows, ribs, lit=None):
    """A red standing-seam roof over (y, x0, x1) scanlines: `ribs` seams fanned across each row,
    a highlight beside each; right of `lit(y)` the face is turned from the light."""
    for y, x0, x1 in rows:
        w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            k = (x - x0) * ribs // w
            first = x == x0 or (x - 1 - x0) * ribs // w != k
            second = not first and (x - 2 - x0) * ribs // w != k
            if lit is not None and x > lit(y):
                c = RED_INK if first else RED_LO
            else:
                c = RED_LO if first else RED_HI if second else RED
            d.point((x, y), fill=c)


STAR = ['........#........', '........#........', '.......###.......', '.......###.......',
        '......#####......', '#################', '.###############.', '..#############..',
        '...###########...', '....#########....', '....#########....', '...###########...',
        '...#####.#####...', '..####.....####..', '..###.......###..', '.##...........##.',
        '.#.............#.']
TICKS = ((0, -12), (6, -10), (10, -6), (12, 0), (10, 6), (6, 10),
         (0, 12), (-6, 10), (-10, 6), (-12, 0), (-10, -6), (-6, -10))


# ------------------------------------------------------------------------------
def clock_tower():
    im, d = canvas(5, 8)                 # 160 x 256
    cx = 80

    # ---- the hall: two clapboard storeys on a stone plinth --------------------
    boards(d, 6, 152, 153, 247)
    d.rectangle([6, 155, 153, 156], fill=CREAM_LO)              # the eaves' shadow on the boards
    d.rectangle([6, 198, 153, 200], fill=CREAM_DK)              # the storey band
    d.rectangle([6, 197, 153, 197], fill=SNOW_LIT)
    d.rectangle([4, 246, 155, 253], fill=STONE_LO)
    d.rectangle([4, 246, 155, 246], fill=STONE)
    d.rectangle([4, 253, 155, 253], fill=STONE_DK)
    for x in range(10, 154, 12):
        d.rectangle([x, 248, x, 253], fill=STONE_DK)
    for wx in (14, 38, 108, 132):                               # upper + lower windows
        sash(d, wx, 162, wx + 13, 186)
        sash(d, wx, 208, wx + 13, 234)
    # the porch: double doors under a small red pent roof
    d.rectangle([62, 206, 97, 245], fill=CREAM_LO)
    d.rectangle([62, 206, 62, 245], fill=CREAM); d.rectangle([97, 206, 97, 245], fill=CREAM_DK)
    d.rectangle([66, 214, 93, 245], fill=WOOD_DK)
    d.rectangle([67, 215, 79, 245], fill=WOOD_LO); d.rectangle([81, 215, 92, 245], fill=WOOD_LO)
    d.rectangle([67, 215, 67, 245], fill=PLANK); d.rectangle([81, 215, 81, 245], fill=PLANK)
    pane(d, 69, 218, 77, 228, 6); pane(d, 83, 218, 90, 228, 6)
    d.rectangle([69, 232, 77, 241], fill=WOOD_DK); d.rectangle([83, 232, 90, 241], fill=WOOD_DK)
    d.rectangle([70, 233, 77, 241], fill=WOOD_LO); d.rectangle([84, 233, 90, 241], fill=WOOD_LO)
    d.point((78, 232), fill=GOLD); d.point((82, 232), fill=GOLD)
    sheet_roof(d, [(y, 58 - (y - 202), 101 + (y - 202)) for y in range(202, 210)], 8)
    d.rectangle([52, 210, 107, 210], fill=RED_INK)
    d.rectangle([62, 211, 97, 211], fill=CREAM_DK)              # its shadow on the porch
    lying_snow(d, 58, 101, 201, 2, seed=3)

    # ---- the main roof: red sheet, hipped, eaves wider than the walls ---------
    rows = [(y, 22 - 22 * (y - 112) // 40, 137 + 22 * (y - 112) // 40) for y in range(112, 153)]
    sheet_roof(d, rows, 20)
    for y, x0, x1 in rows:                                      # lit left hip, shaded right hip
        d.rectangle([x0, y, x0 + 1, y], fill=RED_HI)
        d.rectangle([x1 - 1, y, x1, y], fill=RED_INK)
    d.rectangle([0, 152, 159, 152], fill=RED_LO)                # the eaves' edge and underside
    d.rectangle([0, 153, 159, 154], fill=RED_INK)
    lying_snow(d, 22, 137, 110, 4, seed=1)                      # snow along the ridge...
    for x0, x1 in ((2, 30), (44, 58), (100, 118), (130, 157)):  # ...and drifts on the eaves
        lying_snow(d, x0, x1, 147, 3, seed=x0)

    # ---- the clock tower, rising out of the front of the roof -----------------
    boards(d, 50, 58, 109, 138)
    d.rectangle([50, 62, 109, 63], fill=CREAM_LO)               # the roof's shadow
    d.rectangle([50, 104, 109, 106], fill=CREAM_DK)             # belt under the clock
    d.rectangle([50, 103, 109, 103], fill=SNOW_LIT)
    # the gable at its foot, with the red five-pointed star of the Kaitakushi
    for y in range(126, 153):
        w = (y - 126)
        d.rectangle([cx - 14 - w, y, cx + 13 + w, y], fill=CREAM if (y % 3) else CREAM_LO)
    for y in range(124, 153):                                   # its red bargeboards
        w = (y - 124)
        d.rectangle([cx - 16 - w, y, cx - 13 - w, y], fill=RED_HI if y % 4 else RED)
        d.rectangle([cx + 12 + w, y, cx + 15 + w, y], fill=RED_LO if y % 4 else RED_INK)
    star = hl.pixmap(STAR, {'#': RED})
    hl.stamp(im, star, cx - 8, 133, RED_INK)
    hl.stamp(im, star, cx - 9, 132)
    sash(d, 72, 110, 87, 121)                                   # the belfry window
    # the clock: a white dial in a dark ring, twelve ticks, hands at ten past ten
    disc(d, cx - 19, 62, 38, INK)
    disc(d, cx - 17, 64, 34, WOOD_DK)
    disc(d, cx - 15, 66, 30, SNOW_EDGE)
    disc(d, cx - 15, 66, 28, SNOW_LIT)
    for i, (tx, ty) in enumerate(TICKS):
        d.point((cx - (tx <= 0) + tx, 80 + (ty > 0) + ty), fill=INK if i % 3 == 0 else STONE_LO)
    put = lambda x, y: d.point((x, y), fill=INK)
    seg(put, cx, 80, cx - 7, 75)                                # hour hand
    seg(put, cx, 80, cx + 5, 70)                                # minute hand
    d.point((cx, 80), fill=RED)
    # the tower's pyramid roof and its finial
    rows = [(y, cx - 2 - 38 * (y - 22) // 37, cx + 1 + 38 * (y - 22) // 37) for y in range(22, 60)]
    sheet_roof(d, rows, 8, lit=lambda y: cx + (y - 22) // 3)
    for y, x0, x1 in rows:
        d.point((x0, y), fill=RED_HI); d.point((x1, y), fill=RED_INK)
    d.rectangle([40, 59, 119, 59], fill=RED_LO)
    d.rectangle([40, 60, 119, 61], fill=RED_INK)
    lying_snow(d, cx - 12, cx + 4, 24, 5, seed=5)               # snow on the windward face
    for x0, x1 in ((42, 62), (92, 117)):
        lying_snow(d, x0, x1, 54, 3, seed=x0)
    d.rectangle([cx - 1, 8, cx, 22], fill=STONE_LO)             # finial
    d.rectangle([cx - 1, 8, cx - 1, 22], fill=STONE)
    d.rectangle([cx - 3, 12, cx + 2, 14], fill=GOLD)
    d.rectangle([cx - 3, 12, cx + 1, 12], fill=LAMP)
    d.point((cx - 1, 6), fill=LAMP); d.point((cx, 6), fill=GOLD)

    outline(im)
    return im


# ------------------------------------------------------------------------------
# the tower's half-width at the top of each tier of steel: a slim shaft that flares
# out towards the feet, the Eiffel profile of the real tower (integers: no pow())
SHAFT = ((60, 9), (82, 12), (104, 15), (127, 19), (150, 22))
LEGS = ((180, 25), (204, 26), (232, 30), (264, 37), (300, 47), (336, 60), (372, 75))


def tv_tower():
    im, d = canvas(6, 13)                # 192 x 416
    cx = 96

    lat = Image.new('L', im.size, 0)     # the steelwork, as a mask
    mk = lat.load()

    def bar(x0, y0, x1, y1, w):
        """A member w pixels thick."""
        def put(x, y):
            for j in range(w):
                for i in range(w):
                    if 0 <= x + i < im.width and 0 <= y + j < im.height:
                        mk[x + i, y + j] = 255
        seg(put, x0 - w // 2, y0 - w // 2, x1 - w // 2, y1 - w // 2)

    def tier(top, foot, bays):
        """One tier of lattice: two legs, a girder at the top, crossed braces."""
        (y0, w0), (y1, w1) = top, foot
        bar(cx - w0, y0, cx - w1, y1, 4); bar(cx + w0, y0, cx + w1, y1, 4)
        bar(cx - w0, y0, cx + w0, y0, 3)
        for b in range(bays):
            a0, a1 = cx - w0 + 2 * w0 * b // bays, cx - w0 + 2 * w0 * (b + 1) // bays
            b0, b1 = cx - w1 + 2 * w1 * b // bays, cx - w1 + 2 * w1 * (b + 1) // bays
            bar(a0, y0, b1, y1, 2); bar(a1, y0, b0, y1, 2)

    for top, foot in zip(SHAFT, SHAFT[1:]):
        tier(top, foot, 1)
    for top, foot in zip(LEGS, LEGS[1:]):
        tier(top, foot, 2)
    bar(cx - LEGS[-1][1], 372, cx + LEGS[-1][1], 372, 3)

    # paint the steel: red, lit from the left, with the right-hand side in shade
    steel = Image.new('RGBA', im.size, CLEAR)
    px = steel.load()
    for y in range(im.height):
        for x in range(im.width):
            if not mk[x, y]:
                continue
            lit = x > 0 and not mk[x - 1, y]
            dark = x < im.width - 1 and not mk[x + 1, y]
            px[x, y] = RED_HI if lit else (RED_INK if dark else (RED if x < cx + 4 else RED_LO))
    outline(steel)
    im.alpha_composite(steel)

    # ---- the mast: red and white bands ----------------------------------------
    for y in range(6, 60):
        red = ((y - 6) // 9) % 2 == 0
        d.rectangle([cx - 2, y, cx + 1, y], fill=RED if red else SNOW_BODY)
        d.point((cx - 2, y), fill=RED_HI if red else SNOW_LIT)
        d.point((cx + 1, y), fill=RED_LO if red else SNOW_EDGE)
    d.rectangle([cx - 5, 54, cx + 4, 60], fill=STONE_LO)
    d.rectangle([cx - 5, 54, cx + 4, 54], fill=STONE)
    d.rectangle([cx + 3, 55, cx + 4, 60], fill=STONE_DK)

    # ---- the observation deck: a green box with a band of windows -------------
    d.rectangle([cx - 30, 150, cx + 29, 181], fill=GREEN)
    d.rectangle([cx - 30, 150, cx + 29, 153], fill=GREEN_LIT)
    d.rectangle([cx - 30, 150, cx - 30, 175], fill=GREEN_LIT)
    d.rectangle([cx - 30, 176, cx + 29, 181], fill=GREEN_LO)
    d.rectangle([cx + 25, 154, cx + 29, 181], fill=GREEN_LO)
    d.rectangle([cx + 29, 150, cx + 29, 181], fill=GREEN_DK)
    d.rectangle([cx - 30, 181, cx + 29, 181], fill=GREEN_DK)
    d.rectangle([cx - 27, 157, cx + 26, 170], fill=GREEN_DK)
    for x in range(cx - 26, cx + 26, 7):
        pane(d, x, 158, x + 4, 169, 7)
    d.rectangle([cx - 33, 172, cx + 32, 174], fill=STONE)       # the gallery rail
    d.rectangle([cx - 33, 172, cx + 32, 172], fill=STEEL_HI)
    d.rectangle([cx - 33, 174, cx + 32, 174], fill=STONE_LO)
    d.rectangle([cx - 30, 175, cx + 29, 175], fill=GREEN_DK)    # its shadow
    lying_snow(d, cx - 30, cx + 29, 147, 3, seed=2)

    # ---- the digital clock, hung on the lattice below the deck ----------------
    d.rectangle([cx - 27, 196, cx + 26, 222], fill=INK)
    for y in range(198, 221):
        d.rectangle([cx - 25, y, cx + 24, y], fill=NIGHT if y % 2 == 0 else GLASS_DK)
    d.rectangle([cx - 25, 198, cx + 24, 198], fill=STONE_DK)    # the housing's lit lip
    seg7 = {'1': 'bc', '0': 'abcdef', '5': 'afgcd', '4': 'fgbc'}

    def digit(ch, x, y, w=8, h=16):
        m = h // 2
        boxes = {'a': [x + 1, y, x + w - 2, y + 1], 'g': [x + 1, y + m, x + w - 2, y + m + 1],
                 'd': [x + 1, y + h, x + w - 2, y + h + 1],
                 'f': [x, y + 1, x + 1, y + m], 'e': [x, y + m + 1, x + 1, y + h],
                 'b': [x + w - 2, y + 1, x + w - 1, y + m], 'c': [x + w - 2, y + m + 1, x + w - 1, y + h]}
        for s in seg7[ch]:
            d.rectangle(boxes[s], fill=LAMP)

    for ch, x in zip('1504', (cx - 22, cx - 11, cx + 3, cx + 14)):
        digit(ch, x, 201)
    d.rectangle([cx - 1, 205, cx, 206], fill=LAMP); d.rectangle([cx - 1, 212, cx, 213], fill=LAMP)

    # ---- the base building the legs stand in ----------------------------------
    d.rectangle([14, 360, 177, 411], fill=STONE)
    for y in range(366, 404, 6):                                # courses of facing panels
        d.rectangle([14, y, 177, y], fill=STEEL)
    d.rectangle([14, 360, 177, 363], fill=STEEL_HI)             # the parapet, lit
    d.rectangle([14, 364, 177, 364], fill=STONE_LO)             # ... and its shadow
    d.rectangle([14, 404, 177, 411], fill=STONE_LO)
    d.rectangle([14, 411, 177, 411], fill=STONE_DK)
    d.rectangle([14, 360, 14, 403], fill=STEEL_HI)
    d.rectangle([172, 365, 177, 403], fill=STEEL)
    d.rectangle([177, 360, 177, 411], fill=STONE_LO)
    for x in (22, 40, 58, 122, 140, 158):                       # three windows each side of the entrance
        d.rectangle([x, 372, x + 11, 388], fill=STONE_DK)
        pane(d, x + 1, 373, x + 10, 387)
        d.rectangle([x + 5, 373, x + 5, 387], fill=STONE_DK)
        d.rectangle([x, 389, x + 11, 389], fill=STEEL_HI)       # the sill
    d.rectangle([80, 370, 111, 411], fill=STONE_DK)             # the entrance
    pane(d, 82, 376, 95, 411, 11); pane(d, 97, 376, 109, 411, 11)
    d.rectangle([76, 366, 115, 371], fill=RED)                  # its red canopy
    d.rectangle([76, 366, 115, 366], fill=RED_HI)
    d.rectangle([76, 371, 115, 371], fill=RED_INK)
    d.rectangle([80, 372, 111, 373], fill=GLASS_SH)             # ... and its shadow on the doors
    lying_snow(d, 14, 177, 357, 4, seed=4)

    outline(im)
    return im


# ------------------------------------------------------------------------------
def bridge():
    im, d = canvas(2, 5)                 # 64 x 160
    for y in range(2, 158):                                      # boards across the walk
        d.rectangle([4, y, 59, y], fill=WOOD_LO if y % 6 == 1 else WOOD if y % 6 in (2, 3) else PLANK)
    for y in range(8, 158, 12):                                  # a few nail heads / knots
        d.point((14 + (y * 5) % 9, y), fill=WOOD_DK); d.point((44 + (y * 3) % 7, y + 3), fill=WOOD_DK)
    for x0 in (2, 56):                                           # green steel rails
        d.rectangle([x0, 4, x0 + 5, 155], fill=GREEN)
        d.rectangle([x0 + 1, 4, x0 + 1, 155], fill=GREEN_LIT)
        d.rectangle([x0 + 4, 4, x0 + 5, 155], fill=GREEN_LO)
        for y in range(4, 156, 19):                              # posts, capped with snow
            d.rectangle([x0 - 1, y, x0 + 6, y + 5], fill=GREEN_LO)
            d.rectangle([x0 - 1, y + 5, x0 + 6, y + 5], fill=GREEN_DK)
            d.rectangle([x0 - 1, y, x0 + 6, y + 2], fill=SNOW_LIT)
            d.rectangle([x0 - 1, y + 2, x0 + 6, y + 2], fill=SNOW_BODY)
            d.rectangle([x0 - 1, y + 3, x0 + 6, y + 3], fill=SNOW_EDGE)
    d.rectangle([8, 6, 9, 153], fill=WOOD_LO)                    # the left rail's shadow on the boards
    for y0 in (0, 154):                                          # stone abutments at each bank
        d.rectangle([1, y0, 62, y0 + 5], fill=STONE_LO)
        d.rectangle([1, y0, 62, y0], fill=STONE)
        d.rectangle([1, y0 + 5, 62, y0 + 5], fill=STONE_DK)
        for x in range(7, 62, 11):
            d.rectangle([x, y0 + 1, x, y0 + 4], fill=STONE_DK)
    outline(im)
    return im


# ------------------------------------------------------------------------------
def ramen_banner():
    im, d = canvas(1, 2)                 # 32 x 64
    d.rectangle([5, 2, 6, 61], fill=WOOD_LO)                     # the pole
    d.rectangle([5, 2, 5, 61], fill=PLANK)
    d.rectangle([3, 60, 8, 62], fill=STONE_DK); d.rectangle([3, 60, 8, 60], fill=STONE_LO)
    d.rectangle([5, 4, 26, 5], fill=WOOD_LO)                     # the cross arm
    d.rectangle([5, 4, 26, 4], fill=PLANK)
    d.rectangle([9, 6, 26, 59], fill=RED)
    d.rectangle([9, 6, 26, 6], fill=RED_LO)                      # the arm's shadow on the cloth
    d.rectangle([9, 7, 9, 59], fill=RED_HI)
    d.rectangle([25, 7, 26, 59], fill=RED_LO)
    d.rectangle([9, 58, 26, 59], fill=RED_LO)
    for x in range(10, 25):                                      # one dithered row above the hem
        if x % 2:
            d.point((x, 57), fill=RED_LO)
    hl.text(im, 12, 9, 'ラーメン', SNOW_LIT, shadow=RED_INK, vertical=True, pitch=12)
    lying_snow(d, 5, 26, 2, 2, seed=6)
    outline(im)
    return im
```
