# 429: Osaka's station front and wheel mall in the house look

The part of #296 that #426, #427, #428 and #300 leave out. All paths are under `gamev2/`; commands run from
`gamev2/`. Coordinates are the tool's half-size pixels (32 a cell, y from the top, boxes inclusive) unless a
cell `[col, row]` is named. Written against `origin/master` at `a4081fc8`; line numbers are that commit's.

## Context

`tools/generate_osaka_art.py` draws two sprites under "Station front" that are still in the old look:

| Key (`assets/sprites/<key>.png`) | Cells | Builder (lines) | Colours now (not the pack's) |
|---|---|---|---|
| `osaka-station-front_0_0` | 10x6 | `station_front` (968-1135) | 71 (59) |
| `osaka-wheel-mall_0_0` | 5x7 | `wheel_mall` (1138-1213) | 36 (30) |

Both have lit yellow windows, `ffffff`, 5x7 capitals scaled twice, Pillow `ellipse` / `line` and float `sin` /
`cos`, and opaque pixels on the canvas edge that no outline closes (780 and 308 px). This ticket redraws both
in the house look ("House look: GuttyKreum" in `docs/generators-and-checks.md`, helpers in
`tools/house_look.py`) with the same keys, sizes, anchors, door cells, solid cells and lit spots. Dropping
them from the tool was the ticket's other option; the sizing comment chose the redraw.

Facts the design rests on:

- **Neither sprite is placed or registered**: no room, `.tmj`, prefab or `config.json` entry names them
  (they are not in `PLACED`). Only the tool's `--sheet` and `--scenes` (`osaka_art_station.png` and
  `_night.png`) show them. So no player sees this change, `config.json` and `assets/map/` do not change, and
  it is judged by the tests and by pictures, not in a browser. Rooms touched: none.
- `check_generators.py` reruns the tool (`ART_TOOLS`, by pixels) and `kansai.test.js`' #411 test reruns it on
  a copy of the committed sprites; `save_png` leaves an unchanged PNG alone. A run after this change must
  rewrite exactly these two PNGs.
- `lit` in `PIECES` is not written anywhere for these two, so nothing but a test would notice it changing.
  It is frozen, and every lit thing stays under its spot (tables below).
- #426, #427 and #428 edit the same file at the same time, in other functions. The shared helpers and
  colours at the top of the file, the "second pass" ones (`walker`, `doorway`, `outline_hull`, `burst`),
  Sapporo's `glass_door` / `star` and the 5x7 `text` / `ctext` are theirs too: none is edited or deleted here.
- Before pictures are in `/work/media/`: `429-before-sprites.png`, `429-before-station-scene.png`,
  `429-before-station-scene-night.png` (the tool's scene, which lights the `lit` spots).

## Approach

Redraw both builders under their own names, in place, in one section of new code between two marker
comments, with a section-local palette (`SF_`) and helpers (`sf_`), as #426 (`DT_` / `dt_`) and #427 (`SK_` /
`sk_`) do. Each sprite keeps its composition: every board, window, door, lamp and the wheel stay where the
builder has them now (a pixel or two of give), so the cells and glow spots still fit; what fills them changes
to the recipe. The pictures to compare with are `sendai-station-front_0_0` and `fukuoka-hakata-station_0_0`
(a station in the look), `fukuoka-ramen-shop_0_0` (a shopfront) and the pack's `dotonbori-wheel_0_0`.

Rules for both:

1. **`PIECES` data is frozen**: key, builder name, size, district, `door`, `solid`, `lit`. Only the two
   description strings are rewritten to say what is drawn.
2. **Colours**: GuttyKreum sheet colours only, as `rgb()` constants or `hl.tone()`. Starting palette (every
   tone checked against the sheets): steel `dae2e4 a4b0b5 848295 575f79 47485d`; dark `2a2636 191c2a`; white
   `fafcfd`; cream stone `e4cecc be9e8c 8e7366`; dark glass `2c2d51`, glare `4b6396`, head `2a3151` (what
   `generate_sendai_art.pane` paints); roof glass `425faa 5a86de 7db9fa bbe9ff`; far wall `3c396d 444679`;
   gold `86624f a7843b c6a663 f3d890`; red `8a3a22 aa4d31 d16b56 e78d7b`; orange `ce6a42 f6a583`; green
   `506b6b 6c8e7f 93c297`; navy `314b8e`; wood `7f513b 594b45`; skin `d7b6ab`; slate `444f5e 5b6c79 698592`;
   pink `ff9b92`. Never `ffffff`, `000000` or the lit yellows `f6dc8c f2c66a f9c22e`. Alpha is 0 or 255.
3. **Shapes**: `d.rectangle`, `d.point`, pixel access, `hl.fill` / `hl.shade` / `hl.scanlines` / `hl.pixmap` /
   `hl.stamp` / `hl.text`, integers only. No `ellipse`, `polygon`, `arc`, `pieslice`, `chord`, `line`, no
   `math.sin` / `cos` / `radians` / `hypot`, and none of the old helpers (`bar`, `ball`, `walker`, `person`,
   `facade_tile`, `glass_door`, `lit_window`, `bulbs`, `board`, the 5x7 `text` / `ctext`). A slanted stroke is
   `generate_hokkaido.seg`; a round thing is an integer test on `dx*dx + dy*dy`; `math.isqrt` is allowed.
4. **Light from the upper left, no flat face**: a wall is courses, a painted face is `hl.shade` or
   `hl.scanlines`, a lip (slab, fascia, canopy, coping) casts one row of shade; dither only as a single row.
   Lines inside the silhouette take the dark tone of the family they cross.
5. **Glass** is `pane()`: dark with a slanted glare. No window, bay or doorway is lit by day; what is seen
   through a window (goods, a counter, `191c2a` head-and-shoulder silhouettes) is drawn over the glass.
   The night light is the unchanged glow spots.
6. **Lamps** are `c6a663` with an `f3d890` pixel or two: the strip at the head of each bay and shop window
   (where a warm spot sits), the dots under the door canopy, the wheel's bulbs. `f3d890` stays under 3% of a
   sprite. The departures board's rows are LED tones (`93c297`, `f6a583`, `e78d7b`, `7db9fa`), not gold.
7. **Lettering** is `hl.text` (PixelMplus12, 12px, 1-bit), never scaled: lighter than its ground with a
   (+1, +1) shadow in the ground's dark tone, or darker with none. The two names are full-width capitals
   stamped at x and x + 1 for a 2px stroke (`generate_sapporo_art.spaced` is the pattern). Measured ink:
   `ＯＳＡＫＡ` 56x10, `ＷＨＥＥＬ　ＰＬＡＺＡ` 129x10 (fits the 140px band), `BAKERY` 35x9, `TICKETS` 41x9,
   `CAFE` 23x9, `BENTO` 29x9 (each fits its 11-row fascia). The words stay the ones the manifest notes list.
8. **Ink**: the outline is `0a1627`, last: `outline(im)` on the station, the existing `outline_hull(im, hull)`
   on the mall (it edges the outer silhouette only, so the wheel stays see-through). **Nothing is drawn in
   the outermost pixel ring of the canvas**, so the ink closes all round: the roof and the deck slab run
   x 1 to 318, the station's footing ends at y 190 and the mall's at y 222. Ink is the recipe's colour, what
   this tool's `outline` paints, what #426 keeps and what Sendai's station has; #427 and Fukuoka use navy
   (see Risks).
9. **Colour count**: at most 40 on the station, 32 on the mall (Fukuoka's station is held to 40), no colour
   on half a sprite's opaque pixels. Share tones between materials before adding one.

### Station front, 320x192

`sf_top(x) = 3 + (20 * x + 159) // 319` is the roof's top row, as now (high in the west). Solid rows are 3 to
5 (y 96 up); the roof and deck above are walked behind.

| Part | Where (kept) | Drawn as | Glow spot on it (half px) |
|---|---|---|---|
| Glass roof | x 1-318, rows `top` to `top + 20` | Seen from above and in front, as Hakata's canopy: three 7-row bands `425faa`, `5a86de`, `7db9fa` (lighter toward the eave), one dithered row between bands, `fafcfd` bars every 10px and at the band joins, the old slanted glare rule `((x + 2 * k) // 14) % 5 == 0` in `bbe9ff`, a two-row `fafcfd` ridge | (160, 24), wide |
| Truss | `top + 21` to `top + 27` | `dae2e4` top chord, `848295` bottom chord, the zigzag web in `a4b0b5` on a `575f79` backing for the whole length (no clear holes at the two overhangs) | |
| Far building | x 12-307, `top + 28` to y 97 | In shade: `3c396d`, rows of window dashes every 7 rows (`2c2d51` under a `444679` row); none lit | |
| Train | x 14-305, y 71-91 | Roof `848295`; body cream (`fafcfd` top row, `e4cecc`, `be9e8c` foot), stripe `ce6a42` at y 84-85; on the old 9px module: windows `2c2d51` under a `4b6396` row, steel doors, `2a2636` between cars; underframe `47485d` | (83, 78), (237, 78) |
| Steel trees | trunks at x 52, 124, 196, 268 (y 64-95), three branches each to the truss at x - 22, x, x + 22 | Trunk `dae2e4`, west column `fafcfd`, east `a4b0b5`; branches by `seg` in `fafcfd` with an `a4b0b5` pixel under | |
| Pylons | x 8-21 and 298-311, `top + 28` to y 97 | Cream stone in 5-row courses (`e4cecc`, `be9e8c` joints, `fafcfd` west column, `be9e8c` east strip, `8e7366` east edge), a `pane` slit | |
| Crowd | 11 walkers, feet at y 95, at the old x | `sf_walker`, 7x17: shirts in tones the sprite already has (red, green, navy, gold, cream), each with its shade on the east column; `191c2a` or `594b45` hair, `d7b6ab` skin, `2c2d51` / `47485d` legs | |
| Clock | centre (88, 53), ring r 11-14; post x 86-89 to y 95, a base | By integer test, on the pattern of `generate_fukuoka_town_art.clock` (no recess): gold ring `f3d890` / `c6a663` / `a7843b` by `dx + dy`, `86624f` rim, face `fafcfd` with `e4cecc` on the lower right, twelve `575f79` / `2a2636` marks from a table, `2a2636` hands by `seg`, a red centre; post in the gold ramp | (88, 50) |
| Deck rail, slab | rail y 91-96, x 8-311; slab y 96-99, x 1-318 | Rail `fafcfd` over `a4b0b5`, `848295` posts every 12px; slab `dae2e4` / `a4b0b5` / `848295` | |
| Name band | x 4-315, y 100-119 | Cream, `hl.shade`; its shade row `8e7366` at y 120 | |
| `ＯＳＡＫＡ` | centred on x 250, in the band | `8a3a22`, 2px stroke, no shadow | (250, 109) |
| Departures board | x 22-114, y 102-117 | A steel housing (lip `dae2e4`, left `a4b0b5`, right and foot `575f79`), face in `191c2a` / `2a2636` scanlines, four rows of LED dashes | (67, 109) |
| Four bays | bakery x 9-57, tickets x 65-117, cafe x 203-251, bento x 261-311; fascia y 123-133, window y 136-182, sill y 183-187 | Fascia painted in `aa4d31`, `506b6b`, `314b8e`, `d16b56` with its word; the window a `pane` in a `575f79` frame with a `c6a663` strip at its head. Bakery: three wooden shelves of loaves in gold and orange tones. Tickets: two silhouettes over a steel sill, a green counter front with two cream cards. Cafe: two silhouettes at a table, a hanging lamp, a boarded dado. Bento: shelves of red and dark boxes, a red counter front | (34, 158), (91, 157), (227, 158), (286, 158) |
| Piers | x 4, 59, 119, 197, 253, 312, 4 wide, y 122-187 | Cream stone, lit west column, shaded east | |
| Doors | canopy x 121-198, y 112-123; fascia y 124-126; leaves x 129-158 and 161-190, y 128-187 (cells `[4, 5]`, `[5, 5]`) | Canopy as the roof (one band, bars every 11px); steel fascia with `c6a663` dots every 6px under it; two pairs of `pane` leaves in a steel frame with handles (`sa_door_pair` in `generate_sendai_town_art.py` is the pattern) | (160, 157) |
| Footing | x 2-317, y 188-190 | Stone `a4b0b5`, `dae2e4` top row, `848295` foot | |

### Wheel mall, 160x224

Drawn in this order: the wheel (spokes, rims, bulbs, gondolas), the block over it, so the wheel rises out
of the roof as now, then the legs and the hub. Solid rows are 4 to 6 (y 128 up).

| Part | Where (kept) | Drawn as | Glow spot on it |
|---|---|---|---|
| Wheel | centre (80, 68), R 62 | Red ramp. Sixteen far spokes (odd directions, 1px, `8a3a22`), then sixteen near spokes (even directions, 2px: one pixel of `e78d7b` in the west half or `d16b56` in the east, and one of `aa4d31` east of it), all by `seg` from the hub to `sf_at(80, 68, 60, k)`. Two rims by integer ring test: outer r 59-62, inner r 45-46, each `e78d7b` / `d16b56` where `dx + dy < 0` and `aa4d31` / `8a3a22` elsewhere. A `c6a663` bulb where each of the 32 directions meets the outer rim | (80, 67), wide red and a small core |
| Gondolas | sixteen, 9x9, hung level from `sf_at(80, 68, 62, k)` for even k, as now | Alternately cream (`e4cecc`, `fafcfd` west column, `be9e8c` east) and gold (`c6a663`, `f3d890`, `a7843b`); a `2c2d51` window with one `4b6396` pixel, an `aa4d31` roof row, a `575f79` hanger pixel | |
| Hub and legs | hub r 8 with a cream boss r 4; two legs, 3 wide, from the hub along the old lines (toward (54, 126) and (106, 126)) to plinths on the roof at about (59, 116) and (101, 116) | Legs by `seg` with a 3px brush: `fafcfd` west, `a4b0b5`, `848295` east. Hub over them: drawn in one colour on a scratch canvas, lit with `generate_sendai_art.modelled` (red ramp), stamped | |
| Roof | x 3-156, y 110-121 | New: a flat roof seen from above (slate `5b6c79`, joints `444f5e`, lit row `698592`, in a steel coping, as `sa_flat_roof` / `roof_plan`), a `2a2636` slot where the rim goes in (about x 37 and 123), a steel plinth under each leg, the wheel's shade in `444f5e` | |
| Name band | x 10-149, y 122-140 | Cream, `hl.shade`; `ＷＨＥＥＬ　ＰＬＡＺＡ` in `8a3a22`, 2px stroke | (80, 131) |
| Wall | x 6-153, y 122-221 | Red brick courses 4 high, 8 wide: `aa4d31`, `8a3a22` joints, a `d16b56` lit row, the east strip darker | |
| Atrium | x 58-101, y 144-186 | A `pane` in a steel frame, `dae2e4` mullions at x 70, 80, 90, two `a4b0b5` floors (y 158, 172), three escalators as `848295` strokes with a `c6a663` rail, four `191c2a` figures | (80, 165) |
| Display windows | 12x11 at x 12, 28, 44, 106, 122, 138 by y 146, 160, 174 | A `pane` each in an `8a3a22` frame, a 6x7 poster in one of `ff9b92`, `93c297`, `c6a663`, `7db9fa`, `e78d7b` in three of every four | (35, 163), (125, 163) |
| Canopy | x 2-157, y 188-193 | Cream lip (`fafcfd` top row, `be9e8c` foot), one row of shade under it | |
| Shop windows | x 10-60 and 100-149, y 196-218 | A `pane` each with a `c6a663` strip at its head; four mannequins over the glass (`sf_walker`, poster tones); a cream sill | (35, 206), (125, 206) |
| Door | x 66-93, y 196-221 (cell `[2, 6]`) | A pair of `pane` leaves in a steel frame | (80, 208) |
| Base | x 4-155, y 222 | Stone `848295` | |

The hull passed to `outline_hull` is the disc `dx*dx + dy*dy <= R*R + R` filled a row at a time
(`math.isqrt`), the same test as the outer rim's edge, so the ink ring sits on the rim.

Directions without floats (starting code, not run; `k` counts 11.25 degree steps clockwise from east):

```python
SF_COS = (1000, 981, 924, 831, 707, 556, 383, 195, 0)             # cos(k x 11.25 degrees) x 1000, k = 0..8


def sf_at(cx, cy, r, k):
    """The point r from (cx, cy) in direction k of 32, rounded the same way on both sides."""
    q, i = divmod(k % 32, 8)
    c, s = SF_COS[i], SF_COS[8 - i]
    c, s = ((c, s), (-s, c), (-c, -s), (s, -c))[q]
    near = lambda v: (abs(v) + 500) // 1000 * (1 if v >= 0 else -1)
    return cx + near(r * c), cy + near(r * s)
```

The implementer draws, looks at the result beside the model sprites and in the night scene, and tunes. The
rules and the tests are the contract; the tones and "about" positions inside a part are not.

## Changes

### `tools/generate_osaka_art.py`

1. Replace `station_front()` and `wheel_mall()` (lines 968-1213, under the `# Station front` banner) with
   the new section, opened by
   `# ---- the house look (#429): the station front and the wheel mall in the sheets' colours, rectangles and pixels only ----`
   and closed by `# ---- end of the house look (#429) ----`. It holds, in order: its imports
   (`import house_look as hl`, `from generate_hokkaido import seg`,
   `from generate_sendai_art import pane, modelled`, each `# noqa: E402`; all three modules are already
   loaded through `generate_sapporo_art` and `generate_kanazawa_art`, so there is no cycle), the `SF_`
   palette, the `sf_` helpers, then `station_front` and `wheel_mall`. The imports sit in the section, not at
   the top of the file, so they do not conflict with the siblings' import lines; if a sibling has landed and
   the name is already imported above, drop the duplicate.
2. Helpers to write (models named; copy the idea with `SF_` colours, do not import the Fukuoka or Sendai
   town tools): `sf_top`; `sf_courses` (stone and brick: `fn_tiles`); `sf_glass` (the roof and the door
   canopy); `sf_housing` (`fn_housing`); `sf_doors` (`sa_door_pair`); `sf_flat_roof` (`sa_flat_roof`);
   `sf_walker`; `sf_clock`; `sf_at`, `sf_ring`, `sf_stroke` (a `seg` with a brush), `sf_gondola`; `sf_name`
   (the 2px full-width lettering).
3. `PIECES` (lines 2426-2449): the two description strings only (dark glass in place of lit bays, the
   silhouettes, the roof strip under the wheel). `manifest()`'s notes stay true as written.
4. Module docstring: correct lines 15-20 if the picture's words changed and add one sentence that the
   station front and the wheel mall are in the house look (#429, part of #296). Leave the lines about the
   other sections to their tickets.

Not touched: any shared helper or colour (even one this leaves without a caller), any other builder,
`PLACED`, `LOOK_UP`, `FAMILIES`, `manifest`, `sheet`, `scenes`, `main`.

### `assets/sprites/`

`osaka-station-front_0_0.png` and `osaka-wheel-mall_0_0.png`, as the tool writes them, at 640x384 and
320x448. No other PNG.

### `tools/tests/osaka-station-art.test.js` (new)

See Tests. On the pattern of `fukuoka-food-night-art.test.js` (`read`, `hex`, `packColours`, `count`, and
its last test's Python child).

### `docs/generators-and-checks.md`

One paragraph in "House look: GuttyKreum", after the Fukuoka food shops' one (beside the siblings' Osaka
paragraphs if they have landed): the station front and the wheel mall of `tools/generate_osaka_art.py`
(#429, part of #296) are drawn in the look; the station's roof is glass seen from above, the bays and doors
dark glass under `c6a663` lamps, the wheel an open lattice edged in ink round its rim only
(`outline_hull`), the night light from the glow spots; neither is placed in a room; held by
`tools/tests/osaka-station-art.test.js`.

## Data and interfaces

None. No `config.json`, `tiled/`, prefab, palette, `assets/map` or `devhouse.world` change; keys, sizes,
anchors and every `--manifest` field but the two descriptions are as before. A diff in `config.json` or
`assets/map/` after running the tool means something else was touched: undo it.

## Tests

New tests in `tools/tests/osaka-station-art.test.js`, names ending `(#429)`, on the two committed PNGs
(file pixels: a cell is 64):

1. Sizes are 640x384 and 320x448; every 2x2 block is one colour; alpha is 0 or 255.
2. Every opaque colour is on a GuttyKreum sheet; none is `ffffff`, `000000`, `f6dc8c`, `f2c66a` or `f9c22e`;
   `f3d890` is on under 3% of the opaque pixels; at most 40 colours (station) and 32 (mall); none on half.
3. Ink all round: flood the clear pixels 4-connected from the canvas border (off the canvas counts as
   outside); every opaque pixel with an outside 4-neighbour is `0a1627`. So nothing else touches the canvas edge.
4. The wheel is open: within 80 px of (160, 136) in the mall's file, more than a third of the pixels are
   clear and none is `0a1627`.
5. Dark glass: more than 800 px of `2c2d51` in each of the station's door cells `[4, 5]` and `[5, 5]` and the
   mall's `[2, 6]`; each sprite has `4b6396`.
6. Source: the tool's text between the two #429 markers has no `.ellipse(`, `.polygon(`, `.arc(`,
   `.pieslice(`, `.chord(`, `.line(`, `math.sin`, `math.cos`, `math.radians`, `math.hypot`, and no call by
   whole name (regex `(?<![\w.])name\(`) of `bar`, `ball`, `tube`, `bulbs`, `board`, `lit_window`,
   `facade_tile`, `person`, `walker`, `doorway`, `glass_door`, `star`, `text`, `ctext`.
7. `PIECES` is as it was: a Python child imports the tool and prints `size`, `door`, `solid` and `lit` of the
   two rows; they equal the values at lines 2426-2444 today, copied into the test (returns early without
   Pillow, as the Fukuoka test does).

The committed art fails 2, 3 and 5 today, so the tests bite. `kansai.test.js`' #411 test and `osaka.test.js`
must pass unchanged.

The implementer runs:

```bash
# while drawing
python3 tools/generate_osaka_art.py --scenes /tmp/429-after
python3 tools/house_look.py --sheet /tmp/429-sheet.png --width 1400 assets/sprites/osaka-station-front_0_0.png \
  assets/sprites/osaka-wheel-mall_0_0.png assets/sprites/sendai-station-front_0_0.png \
  assets/sprites/fukuoka-hakata-station_0_0.png assets/sprites/dotonbori-wheel_0_0.png
node tools/test_game.js osaka-station "Osaka art"
# when done
python3 tools/generate_osaka_art.py && git status --short   # a second run adds nothing: the tool, 2 PNGs, the test, the docs
node tools/test_game.js                 # once
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # no DRIFT for generate_osaka_art or make_worldmap
python3 tools/sync_cities.py --check
```

Look at `/tmp/429-after/osaka_art_station.png` and `osaka_art_station_night.png` beside the before pictures
in `/work/media/`, and at the contact sheet beside the model sprites (a crop of the pack itself stays out
of the repository and out of `/work/media/`). At night every glow must sit on its thing: the clock, the
roof, the train, the board, the name, the four bays, the doors; the hub, the name band, the atrium, the
display and shop windows, the door. Save the after sheet and the two after scenes to `/work/media/`.

No browser regression: no room shows these sprites, so there is nothing for it to see. Say so in the
summary, with "rooms touched: none", each sprite's colour count, and anything that still reads flat.
One commit: `gamev2: <what changed> (#429)`, with the tool, the two PNGs, the test and the docs.

## Risks and open questions

- **Ink or navy.** The ticket accepts either. This design takes ink (`0a1627`): the recipe's colour, what
  this tool paints now and what #426 keeps for Dotonbori; #427 takes navy for Shinsekai. To change it, pass
  `NAVY` to `outline`, give `outline_hull` an `ink` argument, and change the colour in tests 3 and 4.
- **Nothing was prototyped.** The positions are the old builders'; the palette was checked against the
  sheets and the lettering measured; the test thresholds (800 px, a third clear, the colour caps) are
  estimates. If a threshold proves wrong for a good picture, set it from the picture and say so; do not
  bend the picture to it.
- **Colour counts** are over the recipe's "up to 24", as Hakata station's 39 is: a 10x6 station with a
  roof, a train, a crowd and four shops needs about 38. If the cap cannot hold, the crowd's shirts and the
  bays' goods are where to share tones.
- **A crowd on the deck** is unusual in the look (Sendai's and Hakata's stations have nobody). It is kept
  because the deck under the clock is the picture; if it reads as noise, thin it and say so.
- **The wheel's spokes are 1 and 2px** and are not edged, unlike the pack's own wheel, whose members are
  thick enough to ink. Inking them would close the lattice. If the wheel reads too thin beside
  `dotonbori-wheel_0_0`, fewer and thicker spokes is the change; the tests allow it.
- **Hue**: the sheets have no saturated vermilion or yellow, so the wheel and the mall turn brick red and
  the clock dim gold. That is the look.
- **Siblings edit the same file** (#426, #427, #428) in other functions; expect only textual conflicts in
  the module docstring and the docs paragraph. Old helpers this leaves unused stay until the last of the
  four lands.
- **#296 lists the whole tool.** Once this and the four parts land its Osaka work is done; the owner should
  see that it is not built twice.
