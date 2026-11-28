# 354: Fukuoka's ramen shop, mentaiko shop, neon bar and motsunabe house in the house look

Part 2 of 2 of #306 (parent #291). All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are
the tool's half-size pixels (32 a cell), y from the top. Written against `origin/master` at `486e9832`.

## Context

`tools/generate_fukuoka_town_art.py` draws four shop fronts in the old look (lit yellow windows, alpha steam,
scale-2 kana, ellipses, colours no GuttyKreum sheet has). This ticket redraws them in place in the house look
("House look: GuttyKreum" in `docs/generators-and-checks.md`, helpers in `tools/house_look.py`):

| Key (`assets/sprites/<key>.png`) | Cells | Builder | Door | Now: colours (not the pack's) / half-clear pixels |
|---|---|---|---|---|
| `fukuoka-ramen-shop_0_0` | 3x4 | `ramen_shop` (helper `bowl`) | `[2, 3]` | 69 (47) / 1360 |
| `fukuoka-mentaiko-shop_0_0` | 3x3 | `mentaiko_shop` (helper `roe`) | `[2, 2]` | 27 (22) / 0 |
| `fukuoka-neon-bar_0_0` | 6x4 | `neon_bar` (helpers `cocktail`, `sign_box`, `billboard`) | `[1, 3]` | 84 (77) / 0 |
| `fukuoka-motsunabe-shop_0_0` | 4x4 | `motsunabe_shop` | `[2, 3]` | 65 (62) / 0 |

Keys, sizes, `door`, `solid` and districts stay as `PIECES` writes them.

Found while designing:

- **No room shows these sprites.** None of the four keys is in `config.json` or placed anywhere (they were
  drawn ahead of #219's rebuild), so no room render, world map, `play.js` output or in-game `?tod=night` can
  show them, and nothing a player sees changes. The "before / after renders of the Nakasu street, including
  night" are the tool's own `--scenes` pictures: `fukuoka_art_nakasu.png` and `fukuoka_art_nakasu_night.png`
  (bar, pub, gate, yatai, motsunabe) and `fukuoka_art_station.png` / `_night.png` (ramen, mentaiko). The night
  picture lights each sprite's `lit` spots from `PIECES`, the same data `Glows.js` will get when they are placed.
- **`check_generators.py` reruns this tool** (`ART_TOOLS`, compared by pixels), so the four committed PNGs must
  be the tool's output, and every other PNG must stay as it is.
- **A run rewrites every PNG the tool owns** (about 65 files, same pixels, another encoding; #379). Only the
  four are committed; restore the rest (command under Tests).
- **`neon()` and `dim()` are also `nakasu_gate()`'s** (#356), with the `NEON_*` colours. They are not edited,
  so `fukuoka-nakasu-gate_0_0` is not in the diff. `cocktail`, `sign_box` and `billboard` are called by nothing
  but `neon_bar` (the first two by nothing at all today), and `bowl` / `roe` only by their shops: free to rewrite.
- **The pack has no neon sign and no saturated pink or green**, so the neon look is designed here (below).
- #353 (station, Christmas market) and #356 (pub, rail, gate) edit other functions of the same file, in either
  order. The tool's docstring lists the neon bar as `4x6`; it is 6x4.

## Approach

The four builders and their five helpers are replaced by the code in the appendix, which was run through the
tool as a prototype (pictures on the ticket). It follows the landed Fukuoka redraws (#318, #350): a
section-local palette (`FN_`) and helpers (`fn_`), `rgb()` pack colours only, rectangles, points, pixel access
and `hl.text` only, integers only, alpha 0 or 255, `outline(im, NAVY)` last. No ground shadow: each front
stands on its own stone step, as `sendai-gyutan` and `katamachi-izakaya` do. Shared helpers, top-level imports
and the old colour constants are not touched.

What each becomes:

| Sprite | Picture |
|---|---|
| Ramen shop | A flat steel roof seen from above with a vent box; a steel flue up the east side, its shadow on the roof, opaque stepped steam; cream tile in courses; the big red board (steel housing, red scanlines, ラーメン in white with a dark red shadow); a black menu board of three bowls and a small dark window; a kawara pent (`roof_tile`); below, a `c6a663` lamp rail over the dark glass counter window with bowls on its sill, a red lantern with a gold heart, a menu, and glass doors under a red noren in cell `[2, 3]`. 23 colours. |
| Mentaiko shop | A low roof of dark red tile seen from above (`roof_tile` with a red tone list) under a red ridge cap; white plaster shaded down the far side; a white board in a red frame, メンタイコ in red; a red and white awning seen from above (`_canopy_rows`, the beach cafe's); a dark glass window with four boxes of roe on its sill over red and white tiles; glass doors under a red tab in cell `[2, 2]`. 20 colours. |
| Neon bar | Below. 24 colours. |
| Motsunabe house | A low rust-red ribbed tin roof seen from above under a steel ridge cap; black upright boards; a white board, モツナベ in near-black; an iron pot of red broth on a shelf with opaque steam; six small lanterns, red and cream; a tin pent; below, a dark glass window, glass doors under a white noren lettered モツ in cell `[2, 3]`, and the great red lantern lettered ナベ down it. 23 colours. |

### The neon look

- **A tube is a pack light tone inside its own ramp's dark tone**, drawn by the unchanged
  `neon(d, fn, col, dark)`: pink `ff9b92` in `83374f`, blue `7db9fa` in `314b8e`, green `93c297` in `395050`,
  orange `f6a583` in `904a37` (`FN_PINK`, `FN_BLUE`, `FN_GREEN`, `FN_ORANGE`, each `(tube, halo)`). The halo is
  the tube's glow on the board; it also thickens 12px letters into a tube's width.
- **Gold is never a tube.** `c6a663` / `f3d890` are lamps only (the ramen shop's rail, lantern hearts, door
  studs and pulls), and none is on the boards. That, and the dark face, is what keeps neon from reading as a
  lit yellow window.
- **A neon board** (`billboard`) is the sheets' sign board: a steel housing (lip `dae2e4`, bottom and right
  `575f79`, corner pixels left to the outline), the lip's row of shadow, a dark face in scanlines
  (`191c2a` / `2a2636`), two legs to the roof and their shadow. Tube pictures and lettering sit on it:
  `hl.text` in PixelMplus12 (full-width `ＳＡＫＥ`, `ＢＥＥＲ`; half-width `BAR`, `DARTS`). No scale-2 text.
- **A painted board** (ヤキトリ, the ramen and motsunabe boards) is the same housing with a scanlined colour face
  and shadowed text, unlit. **A light box** (`sign_box`, one per bar upstairs) is unlit by day: its face the
  tube's dark tone, one kana in the tube's light tone.
- **At night the colour comes from the glow spots**, not the pixels: each board and the door frame gets a spot
  in a saturated light colour of its tube (`PINK_C`, `CYAN_C`, `COAL_C`, `0x7cf08a`), and the only warm spots
  on the bar are the three paper lanterns. The old `GOLD_C` spots over SAKE and BEER and the `WARM_C` spots on
  the bar's windows go.

The bar, top to bottom (192 x 128): four boards on the roof, y3 to y59 (a pink cocktail glass over blue BAR;
orange SAKE, a pink rule and a blue flask over the painted ヤキトリ board; a green dartboard, pink bull and a
dart over green DARTS; an orange mug with a white head and pink stars over blue BEER); the flat roof seen
from above, y50 to y68; dark tile upstairs with the eight light boxes (コ マ ノ ミ リ ク タ オ, the old x
ranges), y69 to y88; a steel string course; and at the street, one bar to a 32px cell in the old order: a
lattice window in black boards; **the padded door (pink quilting, gold studs) in a pink neon frame, cell
`[1, 3]`**; an izakaya's lattice doors under an indigo noren lettered 酒; a window of bottles; a stair under a
blue arrow; a snack bar's green door with a round window and a board on the pavement. Red lanterns hang on
three party walls; a pink mat lies on the step.

## Changes

### `tools/generate_fukuoka_town_art.py`

1. Replace `bowl()`, `ramen_shop()`, `roe()` and `mentaiko_shop()` (from `def bowl(` to the `# ====` rule
   above `# Nakasu`) with **appendix part A**: the import, the `FN_` palette, the `fn_` helpers and the four
   functions.
2. Leave `neon()` and `dim()` exactly as they are.
3. Replace `cocktail()`, `sign_box()`, `billboard()`, `neon_bar()` and `motsunabe_shop()` (from
   `def cocktail(` to the blank lines above `def leaded(`) with **appendix part B**.
4. `PIECES`: for the four rows keep key, builder, size, district, `door` and `solid`; set `lit` and the
   description:

   ```python
   # fukuoka-ramen-shop_0_0
   lit=[[0.8, 3.2, WARM_C, 0.9], [2.4, 3.45, WARM_C, 0.7, 0.5], [1.7, 3.1, GOLD_C, 0.5, 0.6],
        [1.3, 1.6, RED_C, 1.2, 0.3]]
   # fukuoka-mentaiko-shop_0_0
   lit=[[1.0, 2.1, WARM_C, 1.1, 0.8], [2.4, 2.35, 0xd8f4ff, 0.6, 0.4], [1.5, 1.1, 0xffe8e0, 1.1, 0.3]]
   # fukuoka-neon-bar_0_0
   lit=[[0.7, 0.9, PINK_C, 0.8, 0.7], [0.7, 1.55, CYAN_C, 0.6, 0.6], [2.2, 0.65, COAL_C, 1.1, 0.7],
        [2.2, 1.6, RED_C, 0.9, 0.35], [3.7, 1.2, 0x7cf08a, 0.9, 0.7], [5.1, 0.65, COAL_C, 0.8, 0.6],
        [5.1, 1.45, CYAN_C, 1.1, 0.7], [1.5, 3.35, PINK_C, 0.8, 0.7], [4.45, 3.05, CYAN_C, 0.5, 0.6],
        [3.5, 3.3, 0xb98cff, 0.6, 0.5], [5.4, 3.3, 0x7cf08a, 0.4, 0.5],
        [0.97, 3.1, WARM_C, 0.4], [2.97, 3.1, WARM_C, 0.4], [3.97, 3.1, WARM_C, 0.4],
        [1.0, 2.47, PINK_C, 0.9, 0.3], [3.0, 2.47, 0x7cf08a, 0.9, 0.3], [5.2, 2.47, CYAN_C, 0.9, 0.3]]
   # fukuoka-motsunabe-shop_0_0
   lit=[[1.05, 3.25, WARM_C, 1.1, 0.75], [2.5, 3.45, WARM_C, 0.7, 0.75], [3.4, 3.3, RED_C, 0.8, 0.8],
        [1.5, 2.15, GOLD_C, 1.2, 0.3]]
   ```

   In order on the bar: the glass, BAR, SAKE, the yakitori board, DARTS, the mug, BEER, the door's frame, the
   arrow, the bottle window, the round window, the three lanterns, the light boxes. Rewrite each description
   from the table and the bar paragraph above (no cook, clerk, diners, lit window, floodlight arms, chaser
   bulbs or yellow tube; say which cell the door is).
5. Module docstring: the neon bar's size `4x6` becomes `6x4`.

Nothing else in the file changes: not `neon`, `dim`, `NEON_*`, `nakasu_gate`, `pub`, the shared helpers or
`scenes()`.

### `assets/sprites/`

Exactly four PNGs change, same sizes: `fukuoka-ramen-shop_0_0.png` (192x256),
`fukuoka-mentaiko-shop_0_0.png` (192x192), `fukuoka-neon-bar_0_0.png` (384x256),
`fukuoka-motsunabe-shop_0_0.png` (256x256).

### `tools/tests/fukuoka-food-night-art.test.js` (new)

Modelled on `fukuoka-beach-art.test.js` (its `read`, `hex`, `packColours`) and, for the `PIECES` test,
`sendai-town-art.test.js`' `py` / `PILLOW` (skips without Pillow). Tests are listed under Tests.

### `docs/generators-and-checks.md`

After the Sendai paragraphs of "House look: GuttyKreum", one paragraph: Fukuoka's ramen shop, mentaiko shop,
neon bar and motsunabe house in `tools/generate_fukuoka_town_art.py` (#354, part of #291) are drawn in the
look; a neon tube is a pack light tone inside its ramp's dark tone on a dark scanlined board, gold is lamps
only, and the night colour comes from the glow spots; held by `tools/tests/fukuoka-food-night-art.test.js`.

## Data and interfaces

None. No `config.json`, map, `devhouse.world` or `Glows.js` change; no room is touched. `PIECES` keeps every
key, size, `door` and `solid`; only `lit` (the tool's scenes and manifest) and the descriptions change.
`neon(d, fn, col, dark)` and `dim(c, f)` keep their signatures and bodies. `cocktail`, `sign_box` and
`billboard` change signature; nothing else calls them.

## Tests

New tests (names end `(#354)`), on the four committed PNGs unless said:

1. Sizes as above; every opaque pixel is a pack colour and not `ffffff`, `000000` or `2b373c`; every alpha
   is 0 or 255; at most 24 colours a sprite; no colour on half the opaque pixels.
2. Every opaque pixel with a clear 4-neighbour is navy `172459`.
3. Dark glass `2c2d51` in the door cell: more than 800 px in the ramen shop's `[2, 3]`, the mentaiko shop's
   `[2, 2]` and the motsunabe house's `[2, 3]` (a cell is 64 px; the prototype has 1184, 1664, 1156).
4. The neon is not gold: in the bar's top 128 rows there is no `c6a663` or `f3d890`, and more than 300 px
   each of `ff9b92`, `7db9fa`, `93c297` and `f6a583` (492, 852, 652, 712); its door cell `[1, 3]` has more
   than 200 px of `ff9b92` (296) and no `2c2d51`. The ramen shop has more than 300 px of `c6a663` (504).
5. Source: the tool's text from `# ---- the house look (#354)` to `def leaded(`, less `def neon(` up to
   `def cocktail(`, has no `.ellipse(`, `.polygon(`, `.arc(`, `.pieslice(`, `.chord(`, `.line(`, `puff(`,
   `kana(`, `round(` or `math.`.
6. `PIECES` (through python): the four rows' size, `door`, `solid` and `lit` are the values above.

The implementer runs, in order:

```bash
python3 tools/generate_fukuoka_town_art.py --scenes /tmp/354-before     # before the edit
git checkout -- assets/sprites                                          # the run rewrites every PNG (#379)
# ... edit ...
python3 tools/generate_fukuoka_town_art.py --scenes /tmp/354-after
git diff --name-only --relative -- assets/sprites \
  | grep -v -E 'fukuoka-(ramen-shop|mentaiko-shop|neon-bar|motsunabe-shop)_0_0\.png$' | xargs -r git checkout --
git status --short            # the tool, the docs, the new test, four PNGs; fukuoka-nakasu-gate_0_0.png is not there
python3 - <<'PY'                # transcription check: the appendix was copied exactly
import hashlib
from PIL import Image
for k, want in (('ramen-shop', '1f163c984302e279'), ('mentaiko-shop', 'b98de6da4a184dca'),
                ('neon-bar', '1ed52e708d321e47'), ('motsunabe-shop', 'bb479055bc1dbeff')):
    got = hashlib.sha256(Image.open(f'assets/sprites/fukuoka-{k}_0_0.png').convert('RGBA').tobytes()).hexdigest()[:16]
    print(k, got, 'ok' if got == want else 'DIFFERS')
PY
python3 tools/house_look.py --sheet /tmp/354-sheet.png --scale 2 assets/sprites/fukuoka-ramen-shop_0_0.png \
  assets/sprites/fukuoka-mentaiko-shop_0_0.png assets/sprites/fukuoka-neon-bar_0_0.png \
  assets/sprites/fukuoka-motsunabe-shop_0_0.png assets/sprites/sendai-gyutan_0_0.png assets/sprites/katamachi-izakaya_0_0.png
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # no DRIFT: the four PNGs are the tool's, the rest untouched
python3 tools/sync_cities.py --check
```

A hash that differs means a transcription slip (or a Pillow that sets text differently): compare with the
pictures on the ticket before going on. Look at `/tmp/354-before` and `/tmp/354-after`'s
`fukuoka_art_nakasu.png`, `fukuoka_art_nakasu_night.png`, `fukuoka_art_station.png` and
`fukuoka_art_station_night.png` side by side, and at the contact sheet beside a crop of the pack kept outside
the repository: at night the bar's boards must glow pink, orange, green and blue, with no yellow on them, and
the gate must look as it did. Save the before and after scene crops to `/work/media/` (not the pack crop).
Run the browser regression (`tools/browser/regress.js`, `tools/browser/README.md`) to confirm nothing a
player sees moved; the sprites are in no room, so it cannot show them.

Commit as `gamev2: ... (#291)` (the ticket asks for the parent's number); the tool, the four PNGs, the test
and the docs in one commit.

## Risks and open questions

- **The bar uses exactly 24 colours**, the look's cap for a large sprite. Any added colour fails test 1; reuse
  one of the 24.
- **The gate beside it stays in the old look** (saturated `ff5fa8` tubes) until #356, so the Nakasu scene is
  mixed until then. If #356 changes what `neon()` paints, the bar's PNG changes with it: #356 either keeps
  `neon()`'s behaviour or regenerates `fukuoka-neon-bar_0_0.png` and updates the hash it finds here.
- **#353 and #356 touch the same file.** The sections are disjoint; a conflict is textual. The second
  `from generate_sendai_art import pane` (Momochi has one) is harmless.
- **`_canopy_rows` is the Momochi section's helper**, defined later in the file and called at run time. If
  #318's section is ever moved out, the mentaiko awning needs it.
- **Text depends on PixelMplus12 through `hl.text`**, new to this tool but used by the tools
  `check_generators.py` already runs (run from `gamev2/`).
- Window glow spots stay warm on the three shops (as Sendai's redrawn fronts keep theirs): the glass is dark
  by day and the spot is the light at night. Only the bar's windows lost theirs, to keep its night colour neon.

## Appendix: the prototype's drawing code

Copy exactly; the hashes under Tests are of this code's output.

### Part A (replaces `bowl` to `mentaiko_shop`)

```python
# ---- the house look (#354): the food and night shops in the sheets' colours, rectangles and pixels only ----
from generate_sendai_art import pane, roof_tile                         # noqa: E402
FN_WHITE, FN_CREAM, FN_CREAM_LO = rgb('fafcfd'), rgb('e4cecc'), rgb('be9e8c')
FN_RED_HI, FN_RED, FN_RED_LO, FN_RED_DK = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22'), rgb('5b283b')
FN_RUST_HI, FN_RUST = rgb('ce6a42'), rgb('904a37')
FN_STEEL_TOP, FN_STEEL_HI, FN_STEEL, FN_STEEL_LO, FN_STEEL_DK = (rgb(c) for c in 'dae2e4 a4b0b5 848295 575f79 47485d'.split())
FN_CHAR_HI, FN_CHAR, FN_CHAR_LO = rgb('47485d'), rgb('2a2636'), rgb('191c2a')        # black boards, a sign's dark face
FN_GLASS, FN_GLARE = rgb('2c2d51'), rgb('4b6396')                                # pane()'s glass and its glare
FN_LAMP, FN_LAMP_HI = rgb('c6a663'), rgb('f3d890')                                   # the pack's dim gold: lamps only
FN_WOOD, FN_WOOD_LO = rgb('86624f'), rgb('5a3827')
FN_INK = hl.INK
# a neon tube is (tube, halo): a ramp's light tone inside its own dark one, never gold
FN_PINK, FN_BLUE, FN_GREEN, FN_ORANGE = ((rgb(a), rgb(b)) for a, b in (
    ('ff9b92', '83374f'), ('7db9fa', '314b8e'), ('93c297', '395050'), ('f6a583', '904a37')))
FN_PINK_MID, FN_ROE = rgb('bb6479'), rgb('e78d7b')
FN_TILE_RED = [FN_RED_DK, FN_RED_DK, FN_RED, FN_RED_LO, FN_RUST]                      # roof_tile's order, in dark red


def fn_tiles(d, x0, y0, x1, y1, base=None, hi=None, joint=None, w=8, h=4):
    """Glazed wall tile in courses: a lit top row to each, a joint under it, every other course shifted."""
    base, hi, joint = base or FN_CREAM, hi or FN_WHITE, joint or FN_CREAM_LO
    for y in range(y0, y1 + 1):
        r = (y - y0) % h
        for x in range(x0, x1 + 1):
            c = joint if r == h - 1 or (x - x0 + (w // 2 if (y - y0) // h % 2 else 0)) % w == w - 1 else (
                hi if r == 0 else base)
            d.point((x, y), fill=c)


def fn_boards(d, x0, y0, x1, y1, w=6):
    """Black upright boards: a lit edge and a dark joint to each, the grain a few darker pixels."""
    for x in range(x0, x1 + 1):
        k = (x - x0) % w
        for y in range(y0, y1 + 1):
            c = FN_CHAR_LO if k == w - 1 else (FN_CHAR_HI if k == 0 else FN_CHAR)
            if k not in (0, w - 1) and h3(x // w, y // 3, 6) % 9 == 0:
                c = FN_CHAR_LO
            d.point((x, y), fill=c)


def fn_sheet_roof(d, x0, y0, x1, y1, base, hi, lo, dk):
    """A ribbed tin roof seen from above: a steel ridge cap, a rib every 6, two dark rows at the eave."""
    d.rectangle([x0, y0, x1, y1], fill=base)
    for x in range(x0, x1 + 1, 6):
        d.rectangle([x, y0 + 3, x, y1], fill=lo)
        d.rectangle([x + 1, y0 + 3, min(x + 1, x1), y1 - 3], fill=hi)
    d.rectangle([x0, y0, x1, y0 + 2], fill=FN_STEEL_HI); d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_TOP)
    d.rectangle([x0, y0 + 2, x1, y0 + 2], fill=FN_STEEL_LO)
    d.rectangle([x0, y1 - 2, x1, y1 - 1], fill=lo); d.rectangle([x0, y1, x1, y1], fill=dk)


def fn_deck(d, x0, y0, x1, y1):
    """A flat roof seen from above: a steel coping lit at the top and left, a grey deck in panels."""
    d.rectangle([x0, y0, x1, y1], fill=FN_STEEL)
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if (x - x0) % 12 == 7 or (y - y0 + (x - x0) // 12 * 4) % 9 == 5:
                d.point((x, y), fill=FN_STEEL_LO)
    d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_TOP); d.rectangle([x0, y0 + 1, x1, y0 + 1], fill=FN_STEEL_HI)
    d.rectangle([x0, y0, x0, y1], fill=FN_STEEL_TOP); d.rectangle([x0 + 1, y0 + 1, x0 + 1, y1], fill=FN_STEEL_HI)
    d.rectangle([x1 - 1, y0 + 1, x1, y1], fill=FN_STEEL_LO)
    d.rectangle([x0, y1 - 1, x1, y1 - 1], fill=FN_STEEL_HI); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_LO)


def fn_housing(d, x0, y0, x1, y1, shadow):
    """A sign board's steel housing: the lip lightest, the bottom and right darkest, the corner
    pixels left out, and the lip's one row of shadow on the face."""
    d.rectangle([x0, y0, x1, y1], fill=FN_STEEL)
    d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_TOP); d.rectangle([x0, y0, x0, y1], fill=FN_STEEL_HI)
    d.rectangle([x1, y0, x1, y1], fill=FN_STEEL_LO); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_LO)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=shadow)


def fn_noren(d, x0, y0, x1, y1, cloth, hi, lo, n=3, rod=None):
    """A split curtain on a rod: n panels, each lit down its left edge and dark down its right, the
    hems a pixel uneven."""
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y0 - 1], fill=rod or FN_WOOD_LO)
    w = (x1 - x0 + 1) // n
    for k in range(n):
        a = x0 + k * w
        b = x1 if k == n - 1 else a + w - 2
        y = y1 - (k % 2)
        d.rectangle([a, y0, b, y], fill=cloth)
        d.rectangle([a, y0, a, y], fill=hi); d.rectangle([b, y0, b, y], fill=lo)


def fn_lantern(d, x, y, w, h, body, hi, lo):
    """A paper lantern: a ribbed drum between two dark caps, the lamp inside showing dim gold."""
    d.rectangle([x + 1, y, x + w - 2, y], fill=FN_CHAR); d.rectangle([x + 1, y + h - 1, x + w - 2, y + h - 1], fill=FN_CHAR)
    d.rectangle([x, y + 1, x + w - 1, y + h - 2], fill=body)
    d.rectangle([x, y + 1, x, y + h - 2], fill=hi); d.rectangle([x + w - 1, y + 1, x + w - 1, y + h - 2], fill=lo)
    d.rectangle([x + 2, y + 3, x + w - 3, y + h - 4], fill=FN_LAMP)
    d.point((x + 2, y + 3), fill=FN_LAMP_HI)
    for ry in range(y + 3, y + h - 2, 3):
        d.rectangle([x + 1, ry, x + w - 2, ry], fill=lo)


def fn_step(d, x0, y0, x1, y1):
    """The stone step under a front."""
    d.rectangle([x0, y0, x1, y1], fill=FN_STEEL)
    d.rectangle([x0, y0, x1, y0], fill=FN_STEEL_HI); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_LO)
    for x in range(x0 + 11, x1, 16):
        d.rectangle([x, y0 + 1, x, y1], fill=FN_STEEL_LO)


def fn_steam(d, x, y):
    """Steam off a flue or a pot: opaque, stepped, lit from above."""
    for x0, y0, x1, y1 in ((x, y + 5, x + 5, y + 8), (x + 3, y + 2, x + 9, y + 6), (x + 8, y, x + 14, y + 3),
                           (x + 13, y + 2, x + 17, y + 4)):
        d.rectangle([x0, y0, x1, y1], fill=FN_STEEL_TOP); d.rectangle([x0, y1, x1, y1], fill=FN_STEEL_HI)


def bowl(d, x, y, soup=None):
    """A bowl of ramen, 9 x 6: a white bowl lit on the left, the broth, a slice of pork."""
    soup = soup or FN_LAMP
    d.rectangle([x, y, x + 8, y + 1], fill=FN_WHITE); d.rectangle([x + 1, y, x + 7, y], fill=soup)
    d.rectangle([x + 4, y, x + 5, y], fill=FN_RED_HI)
    d.rectangle([x + 1, y + 2, x + 7, y + 3], fill=FN_WHITE); d.rectangle([x + 6, y + 1, x + 8, y + 1], fill=FN_CREAM)
    d.rectangle([x + 6, y + 2, x + 7, y + 3], fill=FN_CREAM)
    d.rectangle([x + 2, y + 4, x + 6, y + 4], fill=FN_CREAM); d.rectangle([x + 3, y + 5, x + 5, y + 5], fill=FN_CREAM_LO)


def ramen_shop():
    """A tonkotsu ramen shop, 3x4: a flat roof seen from above and a steel flue with its steam,
    cream tile upstairs under a big red board, a kawara pent roof, and below it a dark glass
    counter window, a red lantern and the door under a red noren."""
    im, d = canvas(3, 4)                 # 96 x 128
    fn_deck(d, 2, 18, 93, 37)                                     # the roof, seen from above
    d.rectangle([12, 23, 27, 31], fill=FN_STEEL_HI)               # a vent box on it, and its shadow
    d.rectangle([12, 23, 27, 23], fill=FN_STEEL_TOP); d.rectangle([12, 31, 27, 31], fill=FN_STEEL_LO)
    for x in range(15, 26, 3):
        d.rectangle([x, 25, x, 29], fill=FN_STEEL_LO)
    d.rectangle([28, 25, 29, 32], fill=FN_STEEL_LO); d.rectangle([14, 32, 29, 32], fill=FN_STEEL_LO)
    # ---- upstairs: cream tile, the board, a row of bowls and a window --------------
    fn_tiles(d, 4, 38, 91, 77)
    d.rectangle([4, 38, 91, 38], fill=FN_CREAM_LO)                # the coping's shadow
    d.rectangle([92, 38, 93, 77], fill=FN_CREAM_LO); d.rectangle([2, 38, 3, 77], fill=FN_WHITE)
    fn_housing(d, 6, 41, 77, 60, FN_RED_LO)
    hl.scanlines(im, (7, 43, 76, 59), FN_RED, FN_RED_HI)
    d.rectangle([7, 59, 76, 59], fill=FN_RED_LO)
    hl.text(im, 19, 46, 'ラーメン', FN_WHITE, shadow=FN_RED_LO)
    d.rectangle([6, 61, 77, 61], fill=FN_CREAM_LO)                # the board's shadow on the tile
    d.rectangle([8, 65, 44, 74], fill=FN_CHAR); d.rectangle([8, 65, 44, 65], fill=FN_STEEL_LO)   # the menu board
    d.rectangle([8, 74, 44, 74], fill=FN_INK)
    for x in (11, 22, 33):
        bowl(d, x, 67)
    d.rectangle([50, 64, 75, 75], fill=FN_STEEL_LO); d.rectangle([50, 64, 75, 64], fill=FN_STEEL_HI)
    pane(d, 52, 66, 62, 73); pane(d, 64, 66, 73, 73)
    # ---- the flue up the east side, and its steam -----------------------------------
    d.rectangle([81, 12, 88, 80], fill=FN_STEEL)
    d.rectangle([81, 12, 81, 80], fill=FN_STEEL_HI); d.rectangle([87, 12, 88, 80], fill=FN_STEEL_LO)
    for y in (24, 42, 60):
        d.rectangle([81, y, 88, y], fill=FN_STEEL_LO)
    d.rectangle([79, 10, 90, 13], fill=FN_STEEL); d.rectangle([79, 10, 90, 10], fill=FN_STEEL_TOP)
    d.rectangle([79, 13, 90, 13], fill=FN_STEEL_LO)
    d.rectangle([89, 19, 90, 37], fill=FN_STEEL_LO)               # its shadow across the roof
    fn_steam(d, 76, 1)
    # ---- the pent roof: two courses of kawara ------------------------------------------
    for y in range(78, 88):
        for x in range(1, 95):
            d.point((x, y), fill=roof_tile(x, y - 78))
    d.rectangle([1, 88, 94, 88], fill=FN_INK)
    # ---- the ground floor ----------------------------------------------------------------
    d.rectangle([4, 89, 91, 121], fill=FN_WOOD_LO)
    d.rectangle([4, 89, 91, 90], fill=FN_CHAR)                    # the eave's shadow
    for x in (4, 46, 61, 89):                                     # posts
        d.rectangle([x, 91, x + 2, 121], fill=FN_WOOD); d.rectangle([x, 91, x, 121], fill=FN_CREAM_LO)
    d.rectangle([8, 93, 44, 95], fill=FN_LAMP); d.rectangle([8, 95, 44, 95], fill=FN_WOOD)   # the counter's lamp rail
    for x in (14, 26, 38):
        d.point((x, 93), fill=FN_LAMP_HI)
    pane(d, 8, 96, 25, 111); pane(d, 27, 96, 44, 111)             # the counter window
    d.rectangle([26, 96, 26, 111], fill=FN_WOOD)
    d.rectangle([7, 112, 45, 113], fill=FN_CREAM_LO); d.rectangle([7, 113, 45, 113], fill=FN_WOOD)   # the sill
    for x in range(8, 45):                                        # planks under it
        d.rectangle([x, 114, x, 121], fill=FN_WOOD if (x - 8) % 6 else FN_WOOD_LO)
    d.rectangle([8, 114, 44, 114], fill=FN_WOOD_LO)
    for x in (12, 23, 34):                                        # bowls on the sill
        bowl(d, x, 106)
    fn_lantern(d, 50, 93, 9, 14, FN_RED, FN_RED_HI, FN_RED_LO)   # the lantern by the door
    d.rectangle([54, 91, 54, 92], fill=FN_CHAR)
    d.rectangle([50, 109, 58, 119], fill=FN_CREAM); d.rectangle([50, 109, 58, 109], fill=FN_WHITE)   # the menu
    for y in (112, 114, 116):
        d.rectangle([52, y, 56, y], fill=FN_CREAM_LO)
    # the door (cell 2): glass leaves under the noren
    d.rectangle([65, 92, 88, 121], fill=FN_WOOD)
    pane(d, 66, 100, 76, 120); pane(d, 78, 100, 87, 120)
    d.rectangle([66, 112, 87, 112], fill=FN_WOOD)
    fn_noren(d, 65, 92, 88, 104, FN_RED, FN_RED_HI, FN_RED_LO, n=4)
    fn_step(d, 2, 122, 93, 125)
    outline(im, NAVY)
    return im


def roe(d, x, y):
    """A box of mentaiko, 11 x 6: two sacs of roe side by side in a pale wooden box."""
    d.rectangle([x, y, x + 10, y + 5], fill=FN_CREAM); d.rectangle([x, y, x + 10, y], fill=FN_WHITE)
    d.rectangle([x, y + 5, x + 10, y + 5], fill=FN_CREAM_LO); d.rectangle([x + 10, y, x + 10, y + 5], fill=FN_CREAM_LO)
    for a in (x + 1, x + 6):
        d.rectangle([a, y + 1, a + 3, y + 4], fill=FN_RED_HI)
        d.rectangle([a, y + 1, a + 2, y + 1], fill=FN_ROE); d.rectangle([a + 3, y + 2, a + 3, y + 4], fill=FN_RED)


def mentaiko_shop():
    """A mentaiko shop, 3x3: a low dark red tile roof seen from above, white plaster, the name
    on a white board in red kana, a red and white awning over a dark glass window with boxes of
    roe on its sill, and a glass door under a red tab."""
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    for y in range(5, 22):                                        # the roof, seen from above
        for x in range(1, 95):
            d.point((x, y), fill=roof_tile(x, y - 5, FN_TILE_RED))
    d.rectangle([1, 2, 94, 4], fill=FN_RED); d.rectangle([1, 2, 94, 2], fill=FN_RED_HI)     # the ridge cap
    d.rectangle([1, 4, 94, 4], fill=FN_RED_DK)
    d.rectangle([1, 22, 94, 22], fill=FN_RED_DK)
    # ---- the wall: white plaster, shaded under the eave and down the far side -------
    d.rectangle([4, 23, 91, 89], fill=FN_WHITE)
    d.rectangle([4, 23, 91, 24], fill=FN_STEEL_HI)                # the eave's shadow
    for y in range(25, 90):
        d.rectangle([86, y, 91, y], fill=FN_STEEL_TOP)
        if y % 2:
            d.point((85, y), fill=FN_STEEL_TOP)
    for y in range(27, 90, 9):                                    # the trowel's courses, faint
        d.rectangle([4, y, 84, y], fill=FN_STEEL_TOP)
    # ---- the board: red kana on white, in a red frame ----------------------------------
    d.rectangle([8, 27, 87, 44], fill=FN_RED); d.rectangle([8, 27, 87, 27], fill=FN_RED_HI)
    d.rectangle([8, 27, 8, 44], fill=FN_RED_HI); d.rectangle([87, 27, 87, 44], fill=FN_RED_LO)
    d.rectangle([8, 44, 87, 44], fill=FN_RED_LO)
    hl.scanlines(im, (10, 29, 85, 42), FN_WHITE, FN_CREAM)
    d.rectangle([10, 29, 85, 29], fill=FN_CREAM_LO)               # the frame's shadow on the face
    hl.text(im, 20, 31, 'メンタイコ', FN_RED)
    d.rectangle([8, 45, 87, 45], fill=FN_STEEL_HI)
    # ---- the window (cells 0-1): dark glass, boxes of roe on the sill -----------------
    d.rectangle([7, 58, 58, 84], fill=FN_WOOD)
    d.rectangle([7, 58, 7, 84], fill=FN_CREAM_LO); d.rectangle([58, 58, 58, 84], fill=FN_WOOD_LO)
    pane(d, 9, 60, 32, 76); pane(d, 34, 60, 56, 76)
    for x in (10, 22, 34, 46):
        roe(d, x, 71)
    d.rectangle([6, 77, 59, 78], fill=FN_CREAM_LO); d.rectangle([6, 78, 59, 78], fill=FN_WOOD)       # the sill
    for x in range(9, 57):                                        # red and white tiles under it
        for y in range(79, 85):
            d.point((x, y), fill=FN_STEEL_TOP if y == 84 else ((FN_RED_HI, FN_WHITE)[((x - 9) // 4 + (y - 79) // 3) % 2]))
    # ---- the awning over it, seen from above --------------------------------------------
    _canopy_rows(px, 47, 54, 4, 61, 5, 7, ((FN_RED_HI, FN_RED, FN_RED_LO), (FN_WHITE, FN_CREAM, FN_CREAM_LO)))
    for x in range(8, 58):                                        # its shade on the glass
        for y in (57, 58, 59):
            if px[x, y] == FN_WHITE:
                px[x, y] = FN_STEEL_HI
    # ---- the door (cell 2): glass leaves, a red tab over them ---------------------------
    d.rectangle([64, 50, 88, 89], fill=FN_WOOD)
    d.rectangle([64, 50, 64, 89], fill=FN_CREAM_LO); d.rectangle([88, 50, 88, 89], fill=FN_WOOD_LO)
    d.rectangle([66, 52, 86, 60], fill=FN_RED); d.rectangle([66, 52, 86, 52], fill=FN_RED_HI)
    d.rectangle([66, 60, 86, 60], fill=FN_RED_LO)
    roe(d, 71, 54)
    pane(d, 66, 63, 75, 88); pane(d, 77, 63, 86, 88)
    d.rectangle([74, 74, 74, 79], fill=FN_LAMP); d.rectangle([78, 74, 78, 79], fill=FN_LAMP)       # the pulls
    fn_step(d, 2, 90, 93, 93)
    outline(im, NAVY)
    return im
```

### Part B (replaces `cocktail` to `motsunabe_shop`; `neon` and `dim` stay above it)

```python
def cocktail(d, x, y, col):
    """A cocktail glass as one tube, 13 x 16 from its rim's left end: the bowl, the stem, the foot."""
    d.rectangle([x, y, x + 12, y], fill=col)
    for k in range(1, 7):
        d.point((x + k, y + k), fill=col); d.point((x + 12 - k, y + k), fill=col)
    d.rectangle([x + 6, y + 6, x + 6, y + 14], fill=col)
    d.rectangle([x + 3, y + 15, x + 9, y + 15], fill=col)


def fn_mug(d, x, y, col):
    """A beer mug as one tube, 15 x 17: the glass, its handle, three ribs."""
    d.rectangle([x, y + 3, x, y + 16], fill=col); d.rectangle([x + 10, y + 3, x + 10, y + 16], fill=col)
    d.rectangle([x, y + 16, x + 10, y + 16], fill=col)
    d.rectangle([x + 11, y + 6, x + 14, y + 6], fill=col); d.rectangle([x + 11, y + 13, x + 14, y + 13], fill=col)
    d.rectangle([x + 14, y + 6, x + 14, y + 13], fill=col)
    for rx in (x + 3, x + 5, x + 7):
        d.rectangle([rx, y + 7, rx, y + 13], fill=col)


def fn_foam(d, x, y, col):
    """The mug's head of foam, a second tube over its rim."""
    d.rectangle([x - 1, y + 2, x + 11, y + 3], fill=col)
    d.rectangle([x + 1, y + 1, x + 4, y + 1], fill=col); d.rectangle([x + 6, y, x + 9, y + 1], fill=col)


def fn_ring(d, cx, cy, r, col):
    """A ring a pixel thick, by the integer circle test."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            q = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if r * r - r < q <= r * r + r:
                d.point((x, y), fill=col)


def sign_box(im, d, x0, y0, x1, y1, tube, mark):
    """A bar's light box over its door, unlit by day: a steel housing, a face in the tube's own
    dark tone, one kana on it in the tube's light one."""
    fn_housing(d, x0, y0, x1, y1, FN_CHAR_LO)
    d.rectangle([x0 + 1, y0 + 2, x1 - 1, y1 - 1], fill=tube[1])
    d.rectangle([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=FN_CHAR_LO)
    hl.text(im, x0 + (x1 - x0 - 10) // 2, y0 + 3, mark, tube[0], shadow=FN_CHAR_LO)


def billboard(im, d, x0, y0, x1, y1, legs):
    """A neon board on the roof: a steel housing, a dark face in scanlines, two legs down to
    the roof and their shadow on it."""
    for x in (x0 + 4, x1 - 5):
        d.rectangle([x, y1 + 1, x + 1, legs], fill=FN_STEEL_HI); d.point((x + 1, legs), fill=FN_STEEL_LO)
        d.rectangle([x + 2, y1 + 1, x + 2, legs], fill=FN_STEEL_LO)
        d.rectangle([x + 1, legs + 1, x + 4, legs + 1], fill=FN_STEEL_LO)
    fn_housing(d, x0, y0, x1, y1, FN_INK)
    hl.scanlines(im, (x0 + 1, y0 + 2, x1 - 1, y1 - 1), FN_CHAR_LO, FN_CHAR)


def neon_bar():
    """A block of six bars under four neon boards, 6x4: on the flat roof, seen from above, a
    cocktail glass over BAR, SAKE and a flask over a painted yakitori board, a dartboard over
    DARTS and a mug over BEER; a light box to each bar on the dark tile upstairs; and at the
    street a lattice window, a padded door in a pink neon frame, an izakaya's door under an
    indigo noren, a window of bottles, a stair under a blue arrow and a snack bar's door with a
    round window. Every tube is a pack colour inside its own dark tone; nothing is gold but
    the lamps."""
    im, d = canvas(6, 4)                 # 192 x 128
    px = im.load()
    fn_deck(d, 2, 50, 189, 68)                                    # the roof, seen from above
    # ---- the boards --------------------------------------------------------------------
    billboard(im, d, 5, 16, 38, 59, 63)                           # BAR, under a cocktail glass
    neon(d, lambda dx, dy, c: cocktail(d, 15 + dx, 21 + dy, c), *FN_PINK)
    d.point((26, 19), fill=FN_GREEN[0]); d.rectangle([24, 20, 25, 20], fill=FN_GREEN[0])   # an olive on a stick
    d.point((23, 21), fill=FN_GREEN[0])
    neon(d, lambda dx, dy, c: hl.text(im, 13 + dx, 45 + dy, 'BAR', c), *FN_BLUE)
    billboard(im, d, 42, 5, 99, 40, 63)                           # SAKE and a flask
    neon(d, lambda dx, dy, c: hl.text(im, 47 + dx, 11 + dy, 'ＳＡＫＥ', c), *FN_ORANGE)
    neon(d, lambda dx, dy, c: d.rectangle([47 + dx, 27 + dy, 80 + dx, 27 + dy], fill=c), *FN_PINK)
    neon(d, lambda dx, dy, c: (d.rectangle([87 + dx, 24 + dy, 89 + dx, 27 + dy], outline=c),
                               d.rectangle([85 + dx, 28 + dy, 91 + dx, 35 + dy], outline=c)), *FN_BLUE)
    fn_housing(d, 42, 43, 99, 59, FN_PINK[1])                     # the painted board under it: yakitori
    hl.scanlines(im, (43, 45, 98, 58), FN_RED, FN_RUST)
    hl.text(im, 49, 46, 'ヤキトリ', FN_STEEL_TOP, shadow=FN_PINK[1])
    billboard(im, d, 102, 19, 135, 59, 63)                        # DARTS, under a board and a dart
    neon(d, lambda dx, dy, c: fn_ring(d, 118 + dx, 32 + dy, 9, c), *FN_GREEN)
    fn_ring(d, 118, 32, 5, FN_PINK[1]); fn_ring(d, 118, 32, 4, FN_PINK[0])
    d.rectangle([117, 31, 119, 33], fill=FN_ORANGE[0]); d.point((118, 32), fill=FN_STEEL_TOP)
    for k in range(6):                                            # the dart, in from the upper right
        d.point((120 + k, 30 - k), fill=FN_STEEL_TOP)
    d.rectangle([125, 23, 127, 24], fill=FN_ORANGE[0])
    neon(d, lambda dx, dy, c: hl.text(im, 104 + dx, 46 + dy, 'DARTS', c), *FN_GREEN)
    billboard(im, d, 138, 3, 187, 59, 63)                         # BEER, under a mug
    neon(d, lambda dx, dy, c: fn_mug(d, 155 + dx, 12 + dy, c), *FN_ORANGE)
    neon(d, lambda dx, dy, c: fn_foam(d, 155 + dx, 11 + dy, c), FN_STEEL_TOP, FN_STEEL_LO)
    for x, y in ((145, 12), (178, 16), (147, 30), (180, 33)):     # stars
        d.rectangle([x - 1, y, x + 1, y], fill=FN_PINK[0]); d.rectangle([x, y - 1, x, y + 1], fill=FN_PINK[0])
    neon(d, lambda dx, dy, c: hl.text(im, 141 + dx, 42 + dy, 'ＢＥＥＲ', c), *FN_BLUE)
    # ---- upstairs: dark tile, a light box to each bar -------------------------------
    fn_tiles(d, 4, 69, 187, 88, FN_STEEL_DK, FN_STEEL_LO, FN_GLASS)
    d.rectangle([4, 69, 187, 69], fill=FN_CHAR)                   # the coping's shadow
    boxes = ((8, 26, FN_PINK, 'コ'), (30, 50, FN_ORANGE, 'マ'), (58, 72, FN_BLUE, 'ノ'), (76, 98, FN_GREEN, 'ミ'),
             (104, 120, FN_ORANGE, 'リ'), (124, 146, FN_GREEN, 'ク'), (152, 166, FN_PINK, 'タ'), (170, 184, FN_BLUE, 'オ'))
    for x0, x1, tube, mark in boxes:
        sign_box(im, d, x0, 72, x1, 86, tube, mark)
        d.rectangle([x0 + 1, 87, x1, 87], fill=FN_GLASS)          # its shadow on the tile
    d.rectangle([2, 89, 189, 91], fill=FN_STEEL_LO)               # the string course
    d.rectangle([2, 89, 189, 89], fill=FN_STEEL_HI); d.rectangle([2, 91, 189, 91], fill=FN_CHAR)
    # ---- the street: six bars, one to a cell -----------------------------------------
    d.rectangle([4, 92, 187, 121], fill=FN_CHAR)
    for x in (31, 63, 95, 127, 159):                              # the party walls
        d.rectangle([x, 92, x + 1, 121], fill=FN_STEEL_DK); d.rectangle([x, 92, x, 121], fill=FN_STEEL_LO)
    d.rectangle([2, 92, 3, 121], fill=FN_STEEL_LO); d.rectangle([188, 92, 189, 121], fill=FN_STEEL_DK)
    # cell 0: black boards, a lattice window
    fn_boards(d, 4, 92, 30, 121)
    d.rectangle([7, 95, 28, 116], fill=FN_RUST); d.rectangle([7, 95, 28, 95], fill=FN_ORANGE[0])
    pane(d, 9, 97, 26, 114)
    for x in range(11, 26, 3):
        d.rectangle([x, 97, x, 114], fill=FN_RUST)
    d.rectangle([9, 105, 26, 105], fill=FN_RUST)
    d.rectangle([6, 117, 29, 117], fill=FN_STEEL_LO)
    # cell 1: the padded door in its pink neon frame
    d.rectangle([33, 92, 62, 121], fill=FN_CHAR_LO)
    neon(d, lambda dx, dy, c: (d.rectangle([37 + dx, 95 + dy, 58 + dx, 95 + dy], fill=c),
                               d.rectangle([37 + dx, 95 + dy, 37 + dx, 120 + dy], fill=c),
                               d.rectangle([58 + dx, 95 + dy, 58 + dx, 120 + dy], fill=c)), *FN_PINK)
    d.rectangle([36, 121, 59, 121], fill=FN_CHAR_LO)
    d.rectangle([40, 98, 55, 121], fill=FN_PINK_MID)
    for y in range(98, 122):                                      # quilted, a stud at each crossing
        for x in range(40, 56):
            if (x - 40 + y - 98) % 8 == 0 or (x - 40 - y + 98) % 8 == 0:
                px[x, y] = FN_PINK[1]
            if (x - 40) % 8 == 4 and (y - 98) % 8 == 4:
                px[x, y] = FN_LAMP
    d.rectangle([40, 98, 40, 121], fill=FN_PINK[0]); d.rectangle([55, 98, 55, 121], fill=FN_PINK[1])
    d.rectangle([52, 109, 53, 113], fill=FN_LAMP); d.point((52, 109), fill=FN_LAMP_HI)
    # cell 2: the izakaya's door under an indigo noren, a lantern beside it
    fn_boards(d, 65, 92, 94, 121)
    d.rectangle([68, 94, 91, 121], fill=FN_RUST)
    pane(d, 70, 106, 79, 120); pane(d, 81, 106, 89, 120)
    for x in (72, 75, 78, 83, 86):
        d.rectangle([x, 106, x, 120], fill=FN_RUST)
    fn_noren(d, 68, 94, 91, 107, FN_BLUE[1], FN_GLARE, NAVY, n=2, rod=FN_STEEL_LO)
    hl.text(im, 74, 95, '酒', FN_STEEL_TOP, shadow=NAVY)
    # cell 3: a window of bottles
    d.rectangle([99, 94, 124, 117], fill=FN_STEEL_LO); d.rectangle([99, 94, 124, 94], fill=FN_STEEL_HI)
    d.rectangle([124, 94, 124, 117], fill=FN_STEEL_DK)
    pane(d, 101, 96, 122, 115)
    for row, y in enumerate((100, 109)):
        for k, x in enumerate(range(103, 121, 3)):
            c = (FN_GREEN[0], FN_PINK[0], FN_ORANGE[0], FN_BLUE[0], FN_LAMP)[(k + row * 2) % 5]
            d.rectangle([x, y + 2, x + 1, y + 5], fill=c); d.point((x, y), fill=c); d.point((x, y + 1), fill=c)
        d.rectangle([101, y + 6, 122, y + 6], fill=FN_STEEL_LO)
    # cell 4: a stair down under a blue arrow
    d.rectangle([131, 93, 154, 121], fill=FN_CHAR_LO)
    neon(d, lambda dx, dy, c: (d.rectangle([135 + dx, 97 + dy, 149 + dx, 97 + dy], fill=c),
                               d.point((148 + dx, 96 + dy), fill=c), d.point((147 + dx, 95 + dy), fill=c),
                               d.point((148 + dx, 98 + dy), fill=c), d.point((147 + dx, 99 + dy), fill=c)), *FN_BLUE)
    for i in range(5):
        y = 118 - i * 4
        d.rectangle([133 + i * 2, y, 152 - i, y + 3], fill=FN_CHAR)
        d.rectangle([133 + i * 2, y, 152 - i, y], fill=FN_STEEL_LO if i else FN_STEEL_HI)
    # cell 5: the snack bar: a green door with a round window, a board on the pavement
    d.rectangle([164, 95, 181, 121], fill=FN_GREEN[1])
    d.rectangle([164, 95, 164, 121], fill=FN_GREEN[0]); d.rectangle([181, 95, 181, 121], fill=FN_CHAR_LO)
    neon(d, lambda dx, dy, c: fn_ring(d, 172 + dx, 105 + dy, 5, c), FN_STEEL_HI, FN_CHAR_LO)
    for y, a, b in ((101, 171, 173), (102, 169, 175), (103, 168, 176), (104, 168, 176), (105, 168, 176),
                    (106, 168, 176), (107, 168, 176), (108, 169, 175), (109, 171, 173)):
        d.rectangle([a, y, b, y], fill=FN_GLASS)
    d.point((170, 106), fill=FN_GLARE); d.point((171, 105), fill=FN_GLARE); d.point((172, 104), fill=FN_GLARE)
    d.rectangle([178, 110, 179, 114], fill=FN_LAMP)
    for x in (30, 94, 126):                                       # lanterns on the party walls
        d.rectangle([x + 1, 92, x + 1, 93], fill=FN_CHAR_LO)
        fn_lantern(d, x - 2, 94, 7, 11, FN_RED, FN_ORANGE[0], FN_RUST)
    d.rectangle([155, 108, 160, 120], fill=FN_STEEL_TOP); d.rectangle([160, 108, 160, 120], fill=FN_STEEL_HI)   # the board
    for y in (111, 113, 115):
        d.rectangle([156, y, 158, y], fill=FN_STEEL_LO)
    d.rectangle([155, 121, 160, 121], fill=FN_CHAR_LO)
    fn_step(d, 2, 122, 189, 125)
    d.rectangle([39, 123, 57, 125], fill=FN_PINK_MID); d.rectangle([39, 125, 57, 125], fill=FN_PINK[1])   # the mat
    outline(im, NAVY)
    return im


def motsunabe_shop():
    """A motsunabe house, 4x4: a low rust-red tin roof seen from above, black boards, the name
    on a white board, an iron pot on a shelf with its steam, a row of small lanterns, a tin
    pent roof, and below it a dark glass window, the door under a white noren and a great red
    lantern."""
    im, d = canvas(4, 4)                 # 128 x 128
    fn_sheet_roof(d, 1, 14, 126, 35, FN_RED, FN_RUST_HI, FN_RUST, FN_RED_LO)
    for x, y in ((9, 21), (10, 22), (33, 28), (57, 19), (58, 19), (76, 26), (77, 27), (101, 22), (115, 30)):
        d.point((x, y), fill=FN_RED_LO)                           # rust
    d.rectangle([1, 36, 126, 36], fill=FN_INK)
    # ---- upstairs: black boards, the name board, the pot, the lantern rail ------------
    fn_boards(d, 4, 37, 123, 76)
    d.rectangle([4, 37, 123, 38], fill=FN_CHAR_LO)                # the eave's shadow
    fn_housing(d, 10, 41, 87, 60, FN_CREAM_LO)
    hl.scanlines(im, (11, 43, 86, 59), FN_WHITE, FN_CREAM)
    d.rectangle([11, 59, 86, 59], fill=FN_CREAM_LO)
    hl.text(im, 25, 46, 'モツナベ', FN_CHAR)
    d.rectangle([10, 61, 87, 61], fill=FN_CHAR_LO)
    d.rectangle([93, 58, 119, 60], fill=FN_WOOD); d.rectangle([93, 58, 119, 58], fill=FN_CREAM_LO)   # the shelf
    d.rectangle([93, 61, 119, 61], fill=FN_CHAR_LO)
    for y, x0, x1 in ((49, 96, 116), (50, 96, 116), (51, 97, 115), (52, 97, 115), (53, 98, 114), (54, 98, 114),
                      (55, 99, 113), (56, 101, 111), (57, 103, 109)):  # the pot
        d.rectangle([x0, y, x1, y], fill=FN_STEEL_DK)
        d.point((x0, y), fill=FN_STEEL_LO); d.point((x1, y), fill=FN_CHAR)
    d.rectangle([94, 47, 118, 48], fill=FN_STEEL_LO); d.rectangle([94, 47, 118, 47], fill=FN_STEEL_HI)   # its rim
    d.rectangle([97, 48, 115, 48], fill=FN_RED_HI)                # the broth
    for x in (99, 104, 110):
        d.rectangle([x, 48, x + 1, 48], fill=FN_LAMP)             # leeks in it
    d.rectangle([92, 49, 93, 50], fill=FN_STEEL_LO); d.rectangle([119, 49, 120, 50], fill=FN_STEEL_LO)   # the lugs
    fn_steam(d, 98, 36)
    for i, x in enumerate(range(12, 84, 12)):                     # six small lanterns on a rail
        red = i % 2 == 0
        fn_lantern(d, x, 65, 8, 10, FN_RED if red else FN_CREAM, FN_RED_HI if red else FN_WHITE,
                   FN_RED_LO if red else FN_CREAM_LO)
    d.rectangle([10, 64, 85, 64], fill=FN_WOOD)
    # ---- the pent roof: tin again --------------------------------------------------------
    d.rectangle([1, 77, 126, 86], fill=FN_RED)
    for x in range(1, 127, 6):
        d.rectangle([x, 78, x, 86], fill=FN_RUST); d.rectangle([x + 1, 78, x + 1, 84], fill=FN_RUST_HI)
    d.rectangle([1, 77, 126, 77], fill=FN_RUST_HI)
    d.rectangle([1, 85, 126, 85], fill=FN_RUST); d.rectangle([1, 86, 126, 86], fill=FN_RED_LO)
    d.rectangle([1, 87, 126, 87], fill=FN_INK)
    # ---- the ground floor ----------------------------------------------------------------
    fn_boards(d, 4, 88, 123, 121)
    d.rectangle([4, 88, 123, 89], fill=FN_CHAR_LO)
    d.rectangle([10, 92, 56, 115], fill=FN_WOOD)                  # the window (cells 0-1)
    d.rectangle([10, 92, 10, 115], fill=FN_CREAM_LO); d.rectangle([56, 92, 56, 115], fill=FN_WOOD_LO)
    pane(d, 12, 94, 32, 113); pane(d, 34, 94, 54, 113)
    d.rectangle([12, 104, 54, 104], fill=FN_WOOD)
    d.rectangle([9, 116, 57, 117], fill=FN_CREAM_LO); d.rectangle([9, 117, 57, 117], fill=FN_WOOD)
    d.rectangle([66, 91, 93, 121], fill=FN_WOOD)                  # the door (cell 2)
    d.rectangle([66, 91, 66, 121], fill=FN_CREAM_LO); d.rectangle([93, 91, 93, 121], fill=FN_WOOD_LO)
    pane(d, 68, 104, 79, 120); pane(d, 81, 104, 91, 120)
    fn_noren(d, 67, 92, 92, 106, FN_WHITE, FN_WHITE, FN_CREAM_LO, n=2)
    d.rectangle([67, 105, 92, 106], fill=FN_CREAM)
    hl.text(im, 68, 94, 'モツ', FN_CHAR)
    for y in range(93, 119):                                      # the great red lantern (cell 3)
        k = min(y - 93, 118 - y)
        inset = (3, 2, 1, 1)[k] if k < 4 else 0
        d.rectangle([99 + inset, y, 117 - inset, y], fill=FN_RED)
        d.rectangle([99 + inset, y, 100 + inset, y], fill=FN_RED_HI)
        d.rectangle([116 - inset, y, 117 - inset, y], fill=FN_RED_LO)
        if (y - 93) % 4 == 3 and k >= 2:
            d.rectangle([101 + inset, y, 115 - inset, y], fill=FN_RED_LO)
    d.rectangle([103, 91, 113, 92], fill=FN_CHAR); d.rectangle([103, 119, 113, 120], fill=FN_CHAR)
    d.rectangle([103, 91, 113, 91], fill=FN_LAMP); d.rectangle([103, 120, 113, 120], fill=FN_LAMP)
    hl.text(im, 103, 95, 'ナベ', FN_WHITE, shadow=FN_RED_LO, vertical=True)
    fn_step(d, 2, 122, 125, 125)
    outline(im, NAVY)
    return im
```
