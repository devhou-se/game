# Sapporo: Susukino's night pieces in the house look (#366, part 3 of 4 of #305, under #289)

## Context

Six sprites drawn by `gamev2/tools/generate_sapporo_art.py` make Susukino: the neon corner building
(`neon_corner`, with `fox_board`), the ramen gate, the two ramen counters (`ramen_stall('a' | 'b')`), the
karaoke bar and the pole of neon signs. They predate the house look ("House look: GuttyKreum" in
`gamev2/docs/generators-and-checks.md`, `tools/house_look.py`): 32 of their colours are in no GuttyKreum
sheet, every window is lit yellow / pink / cyan, the buildings have no roof (a flat band of wall), the
kana are hand-set glyphs drawn at twice the pixel size of the rest, the outline is `0a1627`.

Outcome: the same six keys at the same sizes and anchors, with the same `door` / `solid` / `walk` / `glow`
cells, redrawn so that every colour is the pack's; windows are dark glass with a slanted glare; the neon
and the lit boards keep their colour as the signs' own light; lamps are the pack's dim gold; roofs are seen
from above (flat roofs on the two buildings, kawara on the gate and the counters), lit from the upper left;
the ink is the pack's. Nothing on the map moves and `Glows.js` is not edited.

Not in this ticket: `lantern_post` / `ramen-alley-lanterns_0_0` (already redrawn in #302: untouched),
`generate_hokkaido.py`, the shared snow tiles, pack art, every other builder of this tool (#364, #365, #368).

A prototype of this design was drawn and looked at in the game by day and at night. It is with the ticket's
media and may not be on the implementer's disk: `366-direction-prototype.png` (the six sprites, committed
above, prototype below), `366-night-corner-before-after.png`, `366-night-alley-before-after.png`,
`366-day-corner-before-after.png` (in-game, committed above, prototype below). Everything needed to rebuild
it is below.

## Approach

Keep every silhouette, the fox, and the position of every board, window, door, lantern and counter
(the geometry already in the five builders); redraw what fills them.

1. **Finish as Odori does.** Each of the five builders ends `return odori_finish(im)` (already in this file,
   #302) in place of `outline(im); return im`: the snow that `snow_cap` / `drift` still draw is shaded onto
   `O_SNOW`, a stray helper colour (the `lantern()` whites, `ffffff`) is swapped by `O_SWAP`, and the ink is
   `P_INK` `080d16`, the same as the lantern post that stands between these pieces. `odori_finish` also turns
   `0a1627` into `080d16`, so write `080d16` wherever a dark line or the dark scanline is meant.
2. **Draw in pack colours directly** (constants below), with rectangles, points, `hl.pixmap` pictures and
   `hl.text`. Only the fox keeps Pillow shapes (its polygons, the disc, the mug's foam and handle, the rays),
   as #302 kept its ellipses; `check_generators.py` pins Pillow 11.3.0.
3. **Windows are dark glass**: Sendai's `pane` (glass `2c2d51`, glare `4b6396`, shaded head) in an ink frame
   with an ink mullion. A window that was lit in a colour gets a 1px neon tube of that colour under its head
   instead (the karaoke rooms all, the corner's upper windows four in seven); the rooms keep their singer as a
   `191c2a` silhouette. Shop windows show two shelves of goods through the glass.
4. **Neon and lit boards** are built as the ad pool's boards are: ink, a 1px steel housing (`dae2e4` lip,
   `a4b0b5` left, `575f79` right, `47485d` foot), a face in scanlines of `191c2a` / `080d16`, the lip's shadow
   row, an optional tube round the face, the lettering in the neon colour over its dark tone. Painted boards
   (the gate's, ラーメン, the karaoke's BAR) are gold `f3d890` with the lip's shadow and a foot of `c6a663`, the
   lettering `8a3a22` with no shadow.
5. **Lettering is the game's PixelMplus12 at 12px** (`hl.text`), never scaled, so no sprite mixes pixel
   sizes. Name boards are set one glyph at a time on a wide pitch and stamped twice (x and x + 1) for a 2px
   stroke (`spaced`). The side wall's three uprights become カラオケ / すし / スナック (was カラオケ / SNACK /
   SUSHI: Latin letters at 12px do not fit an 18px-wide upright); they are reordered and unequal in height so
   each still sits under its glow spot (pink at y 1.6 cells, green 2.9, cyan 4.6).
6. **Roofs.** The corner and the karaoke get a flat roof seen from above in the rows that were a parapet:
   a steel coping lit along the top and left, slate `5b6c79` with joints, two plant boxes, snow lying on it
   (7-Eleven's idiom, without its off-pack `2b373c`, #378). The gate and the counters get the pack's kawara,
   `roof_tile(x, y, ROOF_LIT)` from Sendai, with a `53596d` ridge row, in place of `tiles(...)` in `3b4a66`.
   The karaoke's awning is seen from above: its stripes draw in toward the wall, the upper rows lit, a
   scalloped valance in the dark tones with an ink shade under it.
7. **Lamps in dim gold**: a strip over the corner's doors, the strip on each counter's back wall and the
   counter top it lights, the strip over the karaoke's menus: `f3d890` over `c6a663`. Nothing else is "lit".
8. **Light from the upper left** everywhere else: posts, cloths, planks, cladding ribs, stools and steps get
   a `hi` left / top and a `lo` right / foot, and one row of shade under each lip (coping, fascia, board,
   counter, awning). No face is one colour: walls are courses, cladding is ribbed, boards are scanlines.

`Glows.SPRITES` is not changed: every lit thing stays where its spot is (checked in the night screenshots).

## Changes

### `gamev2/tools/generate_sapporo_art.py`

Move the `from generate_sendai_art import repaint, P_INK` line (now above the `O_*` block) up to just under
the `# Susukino` banner and widen it; `generate_sendai_art` does not import this module. This file has its
own `pane`, so alias Sendai's:

```python
import house_look as hl                                   # noqa: E402
from generate_sendai_art import (repaint, P_INK, roof_tile, ROOF_LIT,   # noqa: E402  (draws nothing on import)
                                 pane as dark_pane)

K_INK = P_INK                                             # 080d16
K_NIGHT = rgb('191c2a')                                   # a board's unlit ground, in scanlines with K_INK
K_GLASS_HI = rgb('8689a6')                                # a shelf seen through glass
K_PINK, K_PINK_HI, K_PINK_LO, K_PINK_DK = rgb('d78bc1'), rgb('ffe2e0'), rgb('bb6479'), rgb('83374f')
K_CYAN, K_CYAN_HI, K_CYAN_LO, K_CYAN_DK = rgb('76cae3'), rgb('bbe9ff'), rgb('425faa'), rgb('314b8e')
K_GOLD, K_GOLD_HI, K_GOLD_LO, K_GOLD_DK = rgb('c6a663'), rgb('f3d890'), rgb('a7843b'), rgb('7f513b')
K_LEAF, K_LEAF_HI, K_LEAF_LO, K_LEAF_DK = rgb('6c8e7f'), rgb('93c297'), rgb('506b6b'), rgb('2e4040')
K_FOX, K_FOX_HI, K_FOX_LO = rgb('ce6a42'), rgb('f6a583'), rgb('aa4d31')
K_WALL, K_WALL_HI, K_WALL_LO, K_WALL_DK = rgb('47485d'), rgb('575f79'), rgb('2a2636'), rgb('191c2a')
K_CLAD, K_CLAD_HI, K_CLAD_LO, K_CLAD_DK = rgb('5c527d'), rgb('8f72b6'), rgb('444679'), rgb('3c396d')
K_SLATE, K_SLATE_HI, K_SLATE_JOINT, K_SLATE_LO = rgb('5b6c79'), rgb('698592'), rgb('444f5e'), rgb('434857')
K_STEEL, K_STEEL_HI, K_STEEL_LO, K_STEEL_DK = rgb('a4b0b5'), rgb('dae2e4'), rgb('575f79'), rgb('47485d')
K_WOOD, K_WOOD_HI, K_WOOD_LO, K_WOOD_DK = rgb('bb8971'), rgb('be9e8c'), rgb('86624f'), rgb('594b45')
K_CREAM, K_CREAM_LO, K_PAPER, K_DARK = rgb('e4cecc'), rgb('be9e8c'), rgb('fafcfd'), rgb('1b1e2a')
K_BROWN, K_TEXT = rgb('5a3827'), rgb('8a3a22')            # a back wall; lettering on gold or cream
```

`RED` `d16b56`, `RED_HI` `e78d7b`, `RED_LO` `aa4d31`, `RED_DK` `904a37`, `NAVY` `172459`, stone `848295` /
`bcc7cc` / `47485d` are already pack colours: use them as they are. Helpers, in the same block (`R` is
`d.rectangle([x0, y0, x1, y1], fill=c)`; all boxes inclusive, half-size pixels; the calls further down
leave out the leading `im, d`):

| helper | draws |
|---|---|
| `flat_roof(d, x0, y0, x1, y1)` | box `K_STEEL`; top row and left column `K_STEEL_HI`; right column and the two foot rows `K_STEEL_LO`; `NAVY` box inset 2 (foot inset 3); slate `K_SLATE` inset 3 (foot inset 4), its top row and its two right columns `K_SLATE_LO`; a `K_SLATE_JOINT` column every 9px from the slate's left + 8, with 7px of `K_SLATE_HI` on the slate's second row right of each |
| `roof_box(d, x0, y0, x1, y1)` | `NAVY` box, `K_STEEL` inside, top row `K_STEEL_HI`, right column `K_STEEL_LO`, `K_STEEL_DK` louvre rows every 2px inset 3, one `K_SLATE_LO` row under it from `x0 + 2` to `x1 + 1` (its shade) |
| `board(im, d, x0, y0, x1, y1, a=K_NIGHT, b=K_INK, tube=None)` | `K_INK` box; housing 1px inside (left `K_STEEL`, right `K_STEEL_LO`, top `K_STEEL_HI`, foot `K_STEEL_DK`); `hl.scanlines` of `a`, `b` inset 2, its top row `b`; `tube`: a 1px rectangle outline inset 4 |
| `gold_face(im, d, x0, y0, x1, y1)` | `K_GOLD_HI`; top row and the two foot rows `K_GOLD` |
| `spaced(im, x, y, s, colour, shadow, pitch)` | each glyph of `s` by `hl.text`, centred in a 12px cell at `x + i * pitch` (`ー` 5 rows lower); `shadow` at (+2, +1) first, then `colour` at +1 and +0 |
| `bowl(d, x, y, band=RED)` | 11x8: `K_PAPER` rows 0-2 full width, rows 3-4 inset 1; `K_CREAM` rows 5-6 inset 2; `K_CREAM_LO` row 7 inset 3; `band` on row 2; `K_GOLD_HI` broth on row 0 inset 1 |
| `kawara(d, rows, tones)` | for each `(y, x0, x1)`: `d.point((x, y), fill=roof_tile(x, y, tones))` |
| `STAR`, `MIC` | `hl.pixmap`: a 7x7 five-pointed star in `K_PAPER`; a 12x13 microphone, head `848295` / `bcc7cc` / `575f79` mesh, handle `76cae3` running down to the right |

The builders. Coordinates are the ones already in each function unless given; "pane" is `dark_pane`.

**`fox_board(im, d, x0, y0, x1, y1)`** (gains `im`; `neon_corner` is its only caller). Same shapes, new
colours: frame `K_INK`, ground `hl.scanlines(K_NIGHT, K_INK)` inset 2; rays by turns `K_PINK` / `K_GOLD_HI`,
every third pixel of a ray with a `K_PINK_DK` / `K_GOLD_LO` pixel under it; disc `K_CYAN_DK`, its lower
chord `NAVY`, rim `K_CYAN`; fox `K_FOX`, the right ear and the right of the head `K_FOX_LO` (a polygon over
the head's right side), `K_FOX_HI` along the head's top and upper-left edges and the arm's top; inner ears
`K_DARK`; left cheek `K_PAPER`, right cheek `b7c3e3`; nose, wink and eye `K_INK`; mug `K_GOLD`, its left 5
columns `K_GOLD_HI`, right 4 `K_GOLD_LO`, foam `K_PAPER` with a `b7c3e3` arc under it, base `K_GOLD_LO`;
paw `K_DARK` / `47485d`; the frame's bulbs every 6px, `K_GOLD` and `K_GOLD_HI` by turns.

**`neon_corner()`** 160x224.

| part | drawn |
|---|---|
| roof, rows 3-23 | `flat_roof(d, 10, 3, 153, 23)`; `roof_box` at (20, 7, 44, 15) and (98, 8, 116, 15); `snow_cap` patches on the coping and one box |
| front wall x 12-125, rows 24-219 | courses: one row `K_WALL`, three `K_WALL_LO`, every 4; rows 24-25 `K_WALL_DK` (the coping's shade); column 12 `K_WALL_HI` |
| side wall x 126-151 | `K_WALL_DK`, an ink course every 4 rows down to the fascia |
| fox board | `fox_board(im, d, 15, 27, 123, 103)` |
| name board | `board(15, 106, 123, 124, tube=K_PINK_LO)`; `spaced(im, 29, 110, 'ススキノ', K_PINK, K_PINK_DK, 21)` (see Risks: try `K_PINK_HI`) |
| ラーメン | `board(15, 127, 66, 142)`, `gold_face(17, 129, 64, 140)`, `spaced(im, 17, 130, 'ラーメン', K_TEXT, None, 12)` |
| BAR | `board(69, 127, 123, 142, K_CYAN_DK, NAVY)`; `hl.text(im, 74, 131, 'BAR', K_CYAN, NAVY)`; `STAR` at (104, 130) over its `NAVY` shadow at (+1, +1) |
| rail rows 144-146 | `K_WALL_DK`, top row `K_STEEL_LO` |
| windows, rows 148 and 160, x 18 step 15, 12x10 | ink box; pane inset 1 (`step=7`); ink mullion at x + 5; tube row at y + 3 in `(None, K_PINK, None, K_CYAN, None, K_GOLD, K_PINK)[(i + 3 * row) % 7]`; a `K_STEEL_LO` sill row under it |
| side signs x 130-147 | `board` with face (`a`, `b`) = the sign's `LO`, `DK`; a 1px strip of its colour down x 132; the word by `hl.text(vertical=True)` centred, in the `HI` tone (`K_PAPER` on green) with shadow `DK`: カラオケ pink rows 26-78, すし green (`K_LEAF_HI` / `_LO` / `_DK`) rows 82-117, スナック cyan rows 121-173 |
| fascia rows 176-180 | `RED`; top row `RED_HI`; foot row `RED_LO`; on the side wall `RED_DK`; the snow cap on it as now |
| street floor rows 181-214 | `K_DARK`; rows 181-182 `K_INK` (the fascia's shade) |
| shop windows x 16-60 and 100-123, rows 184-212 | pane (`step=11`), ink mullions every 11; two rows of 2px-wide goods every 3px in `RED`, `K_LEAF`, `K_PINK`, `K_CYAN_LO`, `K_GOLD`, `K_PAPER`: rows 195-198 on a `K_GLASS_HI` shelf line (row 199), rows 204-206 on the riser; riser rows 207-212 `K_STEEL_LO`, its top row `K_STEEL` |
| side window x 129-148 | pane (`step=13`), ink mullion at 138 |
| door lamp | x 64-95 rows 182-183 `K_GOLD`; x 66-93 row 182 `K_GOLD_HI` |
| doors x 66-79, 80-93, rows 184-214 | ink box; two leaves of blue glass `K_CYAN_LO`, left column `588cc6`, head (2 rows) and foot (7 rows) `K_CYAN_DK`; `K_PAPER` handles |
| step rows 214-219 | `848295`, top row `bcc7cc`, foot 2 rows `47485d`; the two `drift`s as now |

**`ramen_gate()`** 96x96. Posts `RED`, 2 columns `RED_HI` on the left, 3 `RED_LO` on the right, rows 36-37
`RED_DK` (the rail's shade), feet `47485d` with an `848295` top row. Roof: `kawara` rows 5-12, widening 1px a
row from x 4-91, `ROOF_LIT`; ridge row 4 `53596d`; row 13 `K_INK`; the three `snow_cap`s. Board x 3-92 rows
14-33 `RED`, top row `RED_HI`, foot 2 rows and right 2 columns `RED_LO`; `gold_face(5, 16, 90, 31)`;
`spaced(im, 21, 18, 'ラーメン', K_TEXT, None, 14)`; a `bowl` at (9, 21) and (76, 21) with two `K_PAPER` wisps of
steam. Rail rows 34-35 `K_WOOD_DK`. The five `lantern()` calls and the drifts as now.

**`ramen_stall(variant)`** 96x96. Cloth `RED` / `RED_HI` / `RED_LO`, word ミソ (a); `314b8e` / `425faa` /
`NAVY`, word シオ (b).

| part | drawn |
|---|---|
| inside | x 4-91 rows 30-91 `K_DARK`; back wall x 6-89 rows 44-61 scanlines `K_BROWN` / `K_WOOD_DK`; lamp x 20-76: rows 46-47 `K_GOLD_HI`, 48-49 `K_GOLD` |
| posts x 4, 86 (6 wide) | `K_WOOD`, left column `K_WOOD_HI`, right 2 `K_WOOD_LO` |
| roof | `kawara` rows 6-14 from x 5-90 widening 1px a row, `ROOF_LIT`; ridge row 5 `53596d`; row 15 `K_INK`; the `snow_cap`s as now |
| board rows 16-29 | `K_WOOD_LO`; rows 16-17 `K_WOOD_DK` (the eave's shade); a `K_WOOD_DK` plank line every 9px; plate: ink box (23, 17, 72, 29), `K_CREAM` inside, top row `K_PAPER`, foot row `K_CREAM_LO`; `spaced(im, 34, 18, word, K_TEXT (a) or NAVY (b), None, 16)`; the two lanterns as now |
| noren, 5 cloths | a `K_WOOD_HI` rail on row 30; cloth; its top 2 rows, right column and hem `cloth_lo`; left column `cloth_hi`; the mark in `K_PAPER` (a bowl in three rectangles on the middle cloth, a bar on the others) |
| pot, bowls | pot `848295`, left 3 columns `bcc7cc`, right 3 `47485d`, rim `47485d` / `848295`; four bowls at x 40 step 10: `K_PAPER`, `K_CREAM`, `K_CREAM_LO`, a band of the cloth or `RED`, `K_GOLD_HI` broth |
| counter rows 62-66 | `K_GOLD`, top row `K_GOLD_HI`, foot 2 rows `K_GOLD_LO` |
| front x 10-85 rows 67-90 | `K_WOOD`; rows 67-69 `K_WOOD_DK` (under the lip); planks every 9px: a `K_WOOD_LO` column and a `K_WOOD_HI` column beside it; rows 84-90 `K_WOOD_LO` with `K_WOOD_DK` joints |
| stools | seat the cloth colour, top row `cloth_hi`, foot row `cloth_lo`; an ink row under the seat; legs `47485d` |
| step, drifts | `848295`, top row `bcc7cc`; drifts as now |

**`neon_lanterns()`** 32x64. Pole x 15-16 `K_STEEL_LO`, column 15 `K_STEEL`; foot `K_STEEL_DK`, top row
`K_STEEL_LO`. The three 12x12 boards at (4, 8) pink, (16, 21) cyan, (4, 34) gold: ink box; inside the `DK`
tone; a 1px tube outline inset 1 in the colour, its top row `HI`, its foot row and right column `LO`; a 4x6
lit block at (+4, +3) in the colour, left column `HI`, right column `LO`. Snow caps and drift as now.

**`karaoke()`** 128x160.

| part | drawn |
|---|---|
| roof, rows 3-25 | `flat_roof(d, 4, 3, 123, 25)`; `roof_box` at (14, 8, 34, 16) and (84, 9, 100, 16); `snow_cap` patches |
| cladding x 6-121 rows 26-155 | `K_CLAD`; a rib every 6 rows from 30 to 108: a `K_CLAD_LO` row with a `K_CLAD_HI` row under it; rows 26-27 `K_CLAD_DK`; column 6 `K_CLAD_HI`; the right end x 112-121 `K_CLAD_LO` with `K_CLAD_DK` ribs |
| sign | `board(10, 29, 105, 51, tube=K_PINK_LO)`; `spaced(im, 17, 34, 'カラオケ', K_PINK_HI, K_PINK_DK, 16)`; `MIC` at (82, 33); two notes in `K_GOLD_HI` |
| rooms, rows 57 and 81, x 11 step 24, 20x18 | ink box; pane inset 1 (`step=10`); a tube row at y + 3 in `(K_PINK, K_CYAN, K_GOLD, K_LEAF_HI, K_PINK, K_GOLD, K_CYAN, K_PINK)[(i + 5 * row) % 8]`; ink mullion at x + 10; a singer (head 4x3, body 4x7, an arm and a mic point) in `K_NIGHT`; sill: a `K_STEEL_LO` row over a `K_CLAD_DK` row |
| BAR upright | `board(108, 54, 120, 104)`, `gold_face(110, 56, 118, 102)`; B, A, R one glyph every 11 rows from y 60 at x 112 and 113, `K_TEXT`; `STAR` at (111, 93) in `K_TEXT` |
| awning rows 104-113 | seen from above: 1px wider every 2 rows; stripes 6px wide at the foot drawing in toward the top (`((x - 64) * 20 // (20 + y - 104)) // 6 % 2`); rows 104-107 `K_PINK` / `K_PAPER`, rows 108-113 `K_PINK_LO` / `d1e2eb`; row 104 `K_PINK_HI`; the snow cap on it as now |
| valance rows 114-116 | scallops 6px wide in `K_PINK_DK` / `b7c3e3`, following the stripes; rows 116-118 under it `K_INK` (its shade) |
| street floor rows 117-155 | `K_DARK` |
| door x 38-57 | frame `K_WOOD_DK`; leaf `K_WOOD_LO`, left column `K_WOOD`, right 2 `K_WOOD_DK`; a small pane (44, 129, 51, 135) in a `K_WOOD_DK` frame; a lower panel `K_WOOD_LO` with a `K_WOOD` top row in a `K_WOOD_DK` frame; knob `K_GOLD` with a `K_GOLD_HI` point |
| bottle window x 10-32 rows 122-150 | ink box; pane (`step=9`); shelves `K_GLASS_HI` at rows 133 and 144; 2x6 bottles in `K_LEAF`, `RED`, `K_GOLD`, `K_CYAN`, `K_CLAD_HI` with a `K_STEEL` cap |
| menus x 64-116 rows 122-150 | `K_BROWN`; ink top row; lamp x 66-114: row 123 `K_GOLD_HI`, row 124 `K_GOLD`; three sheets 14x21 at x 67 step 17: `K_PAPER` (the middle one `K_GOLD_HI`), right column and foot 2 rows `d1e2eb` (`K_GOLD`); text lines `848295`, the first `RED_DK` |
| lantern, step, drifts | as now; step `848295`, top row `bcc7cc`, foot 2 rows `47485d`, the door's sill `K_WOOD_DK` across it |

Also in this file: the module docstring's Susukino lines, the six `PIECES` descriptions and the manifest
note that lists the sign words say what is now drawn (dark windows with neon tubes, flat roofs, kawara,
カラオケ / すし / スナック uprights, dim gold lamps). `PIECES` keys, sizes and `door` / `solid` / `walk` / `glow`
do not change. Do not edit or remove any shared helper or constant (`glyphs`, `kana`, `text`, `pane`,
`glass_door`, `star`, `lantern`, `drift`, `tiles`, `KANA`, `PINK`, `CYAN`, `AMBER`, `LIME`, `WARM`, ...):
other builders here and seven other tools import them.

### Generated files

- `gamev2/assets/sprites/susukino-neon-corner_0_0.png`, `susukino-karaoke_0_0.png`,
  `susukino-ramen-gate_0_0.png`, `susukino-ramen-stall-a_0_0.png`, `susukino-ramen-stall-b_0_0.png`,
  `susukino-neon-lanterns_0_0.png`. The tool rewrites its other PNGs with different bytes and the same
  pixels: `git checkout` those, so the commit holds six.
- `gamev2/assets/map/world-map.png` (and its `.json` if it changes): `python3 tools/make_worldmap.py --pil`,
  in its own commit after the art. `check_generators.py` fails on a stale map.
- `gamev2/config.json`, `gamev2/tiled/`, `devhouse.world`: must come out unchanged (`git status`). Rooms
  touched: none.

### Docs

`gamev2/docs/landmarks-and-towns.md`, "Sapporo's own art": add Susukino's six to the sentence about
`odori_finish`, and say what they are now (dark glass, neon as the signs' own light, flat roofs and kawara
seen from above, PixelMplus12 lettering through `house_look`).

### `gamev2/tools/tests/sapporo.test.js`

One new test beside the Odori one, "Susukino: its night pieces are in the pack's colours - dark glass, neon
that keeps its colour, dim gold lamps - at the sizes the map places them by (#289)". Decode the six PNGs
(`png.decode`, as the Odori test does) and assert:

- size is cells × 64: corner 5x7, karaoke 4x5, gate and both stalls 3x3, neon lanterns 1x2;
- every opaque colour is a colour of the sheets (walk `art-source/GuttyKreum` as `sheets()` in
  `house-look.test.js` does; copy that helper), and none is `0a1627` or `ffffff`;
- each has `080d16`, and `b7c3e3` with at least three of the six `O_SNOW` tones;
- corner and karaoke: `2c2d51` and `4b6396` (glass and glare), each of `d78bc1`, `76cae3`, `f3d890`, and
  `2c2d51` outnumbers `f3d890` (the windows are dark, not lit);
- neon lanterns: `d78bc1`, `76cae3` and `c6a663`; gate and stalls: `c6a663`, `f3d890` and `53596d` (the
  ridge);
- colour counts no higher than the prototype's: corner 47, karaoke 44, stalls 28, gate 22, lanterns 21
  (lower each ceiling to what is reached, see Risks).

The existing "(#219)" Susukino test and `glows-trams.test.js` must pass unchanged.

## Data and interfaces

None. Sprite keys, sizes, anchors (`spriteMetadata`), `tileNames`, prefabs, colliders, doors,
`Glows.SPRITES`, `Interactions`, `Shop` and the blog spots are unchanged. `fox_board` gains a leading `im`
argument. The tool now imports `house_look`, whose font path is relative to `gamev2/`: that is already where
the tool is run from, and where `check_generators.py` runs it.

## Tests

From `gamev2/`; take the before render and screenshots before editing:

```bash
node tools/play.js render Sapporo /tmp/before.png
python3 tools/generate_sapporo_art.py --sheet /tmp/sap.png   # the same keys and sizes printed as before
node tools/play.js render Sapporo /tmp/after.png             # Susukino is rows 40-50 of the render
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py        # after make_worldmap.py --pil: no DRIFT
python3 tools/sync_cities.py --check
```

- Compare the six against the sheets on a contact sheet (`python3 tools/house_look.py --sheet`), kept
  outside the repository and `/work/media/` (the packs may not be redistributed).
- In a browser, `?notitle=1&nointro=1&tod=night` and `tod=day`, at desktop and a phone size: stand on the
  tram street in front of the corner (the prototype's shots had the player at Sapporo (36, 48)) and at the
  alley's mouth ((23, 48)); each glow spot must lie on a lit board, sign or lamp; walk through
  the gate, into both doors, bump a counter. Before / after screenshots to `/work/media/`.
- `PORT=8000 node tools/browser/regress.js` (`tools/browser/README.md`; `REGRESS_TIME_SCALE=2` in a Workshop
  container). Say so if it could not be run.
- The summary names any sprite that still reads flat, the final colour counts, and "rooms touched: none".
- Commits: `gamev2: <what changed> (#289)`, the art (with the test and docs) and the world map.

## Risks and open questions

- **The approved look (#278's comment) could not be read from here.** The look is taken from the ticket,
  the recipe and the merged redraws (7-Eleven, Sendai's pub, the ad pool, #302).
- **Colour counts are over the recipe's guide** (8-16 for one or two cells, up to 24 above): the prototype
  has 47 on the corner, 44 on the karaoke, 28 on the stalls, 22 on the gate, 21 on the pole. The corner
  carries three neon families, the fox, a roof, glass and snow; merged house-look buildings run to 30-60
  (Sendai). Trim where it costs nothing and report what is left. Untested candidates: `1b1e2a` -> `191c2a`,
  `588cc6` -> `76cae3`, `8689a6` -> `848295`, `698592` and `444f5e` -> the slate's other tones, `bcc7cc` ->
  `dae2e4`, `f6a583` -> `ffe2e0`, `904a37` -> `8a3a22`, the pole's three `LO` tones dropped.
- **The name boards are thinner at night than the old double-size kana.** ススキノ in `d78bc1` reads weaker
  under its pink spot than before; カラオケ in `ffe2e0` reads well. Try `K_PINK_HI` for ススキノ and compare
  with the before shot; if it is still weak, say so rather than scaling the font.
- **The street is darker at night**: lit windows were most of the old sprites' light. That is the ticket's
  look; the spots in `Glows.SPRITES` that sat on windows (the corner's shop floor, the karaoke's rooms) now
  fall on dark glass with a tube or a lamp in it. If one reads as light from nowhere, report it; changing
  `Glows.js` is outside this ticket.
- **Ink is `080d16`**, the recipe's second ink, to match the pieces #302 finished in the same street; the
  ticket says "navy". One argument to `outline` if the owner wants `0a1627` (then drop it from `O_SWAP`'s
  reach for these six and from the test).
- **The side signs' words changed** (SNACK, SUSHI -> スナック, すし) and their order; the descriptions and the
  manifest note are updated to match. The fox stays the invented mascot.
- **The fox keeps Pillow polygons, ellipses and arcs**; another Pillow could move an edge pixel. The check
  pins 11.3.0, as for the rest of this tool.
- **Siblings #364, #365 and #368 edit the same file and `world-map.png`.** This block touches only the
  Susukino section and one import line; rebase, re-run the tool and rebuild the world map last.
- **Snow**: these six get `O_SNOW` shading while the shared snow tiles and `generate_hokkaido.py` pieces
  beside them keep the old whites until #355 / #357, as with Odori.
