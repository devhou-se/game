# Fukuoka town art: the beach set in the house look (#318, part 4 of 5 of #291)

## Context

`gamev2/tools/generate_fukuoka_town_art.py` draws Momochi's beach set: a cafe, two parasols, a lifeguard's
chair, and the surf tiles that carry the sand into the sea. They were drawn before the house look and do not
match it: the cafe's roof is a side view, its windows are flat blue, the parasol is a side-view dome, the
outline is `INK`, the shadow is `(30, 50, 70)`, and almost every colour is the file's own (28 of the cafe's 33
colours are not in the GuttyKreum pack; 10 or 11 of each prop's 12 or 13; 9 of the 11 in a shallows tile).

The outcome is the same 28 sprites (4 props, 24 surf tiles) redrawn in the house look, with the same keys,
sizes and anchors, and the nine `fukuoka-beach-autotile_*` sand tiles untouched.

Facts the implementer needs:

- **None of these sprites is in the game yet.** No `fukuoka-*` town-art key is in `config.json` or any room
  (they were drawn ahead of #219's rebuild; the Fukuoka room's beach is `sand-autotile` and
  `beach-shore-*` from `generate_fukuoka_art.py`). Nothing a player sees changes, the world map does not
  change, and no map data is touched. "Renders of the beach rooms" are the tool's own previews (Tests).
- The tool is not in `check_generators.py` and every run rewrites all 112 of its PNGs with the same pixels
  in a different encoding (open ticket #379). Commit only the PNGs whose pixels changed (Tests).
- Eight sibling tickets edit the same file (#348, #349, #351, #353, #354, #356, #358, #360). Keep the diff
  inside the Momochi section, the four beach rows of `PIECES`, `_shore_desc`, the docstring's Momochi lines
  and the `Beach:` note. Do not edit shared helpers (`person`, `bulbs`, `timber_posts`, `bar`, `text`,
  `grounded`, `h3`) or the file's top-level imports and colours.

## Approach

The house look, as the pieces already on master have it (`generate_fukuoka_art.py`'s yatai, #303;
`generate_sendai_art.py`'s `pub`; `generate_seven_eleven_art.py`):

- **Pack colours only**: every colour is one found in a sheet under `art-source/GuttyKreum`. No `ffffff`,
  no `000000`, and not `2b373c` (#378: it is not in the pack).
- Roofs and canopies are **seen from above**; walls from the front; lit from the upper left.
- Glass is the pack's dark pane with a slanted glare: `pane()` from `generate_sendai_art`.
- `outline(im, NAVY)`, then a shadow on the ground in `rgb('2a3151', 90)` painted only into pixels that
  are still transparent, in rows with stepped insets, the way the yatai do it. No `grounded(...)`.
- **Rectangles and points only.** No `ellipse`, `pieslice`, `polygon` or slanted `d.line`: they move a pixel
  between Pillow versions. Ovals and slants are computed a pixel at a time with integer arithmetic.
- Ragged foliage does not apply: the beach set has no plants.

Scope decisions:

- **Props** (`beach_house`, `umbrella`, `lifeguard_chair`, `surfboard`) are redrawn from scratch.
- **Surf tiles** keep their form exactly: `_wave`, `SHORE_SHAPES`, every distance band and every dither in
  `surf()` stay as written. Only the nine water and foam colours are swapped for the pack's (table below),
  so the change to all 24 tiles is a pure colour swap. The sand colours in them (dry, wet, sheen, sand under
  the water) stay, because the pack has no beach colour, and so the tiles still join
  `fukuoka-beach-autotile` on one side and `pond-autotile_center` (`425faa`) on the other.
- `sand_tex`, `sand_kerb` and the `fukuoka-beach-autotile` family are not touched: they make ground tiles,
  not sprites.
- "`umegae_stall`'s neighbours that are beach props": there are none beyond the four props. `umegae_stall`
  is #348's.

## Changes

### `gamev2/tools/generate_fukuoka_town_art.py`

All coordinates are drawn pixels (32 per cell; `build()` doubles them). Rows and columns are a guide to
within 2 px except where a cell is named.

**Palette, at the top of the Momochi section** (after the section banner; with `# noqa: E402` on the
import). If a sibling ticket has landed the same names at file level by then, use those instead.

```python
from generate_sendai_art import pane                                    # noqa: E402
B_SHADE = rgb('2a3151', 90)
B_WHITE, B_WHITE_LO, B_GREY, B_GREY_LO = rgb('fafcfd'), rgb('d1e2eb'), rgb('a4b0b5'), rgb('848295')
B_TEAL_HI, B_TEAL, B_TEAL_LO, B_TEAL_DK, B_TEAL_INK = (rgb(c) for c in ('6c8e7f', '508582', '4a6262', '395050', '2e4040'))
B_RED_HI, B_RED, B_RED_LO = rgb('e78d7b'), rgb('d16b56'), rgb('aa4d31')
B_GOLD_HI, B_GOLD, B_GOLD_LO = rgb('f3da98'), rgb('c6a663'), rgb('a7843b')
B_BLUE_HI, B_BLUE, B_BLUE_LO = rgb('7db9fa'), rgb('588cc6'), rgb('425faa')
B_AQUA = rgb('b1dfdc')
B_WOOD_HI, B_WOOD, B_WOOD_LO = rgb('bb8971'), rgb('86624f'), rgb('594b45')
B_STEEL, B_STEEL_HI = rgb('94a2a8'), rgb('d1e2eb')
B_LAMP, B_LAMP_HI = rgb('c6a663'), rgb('f3d890')
B_SKIN, B_SKIN_LO = rgb('d7b6ab'), rgb('c69f96')
```

Other pack colours may be used where needed (the test checks against the sheets, not this list).
Three-tone ramps are `(lit, base, shade)`.

Two small helpers in the section: `_slant(d, x0, y0, x1, y1, w, c, lo)` (a slanted member a point at a time,
`generate_sendai_art.limb` with colours passed in) and `_ground_shadow(px, x0, x1, y0, insets)` (the yatai's
loop: for each row, fill `x0 + inset .. x1 - inset` with `B_SHADE` where `px[x, y][3] == 0`).

**`surfboard(d, x, y0, y1, ramp, stripe)`**: rows of rectangles from a width table (2, 4, 6 px wide, widest
in the middle third), left column `ramp[0]`, right column `ramp[2]`, a 2 px `stripe` down the middle. Called
twice by `beach_house`: `(B_RED_HI, B_RED, B_RED_LO)` with a white stripe, `(B_BLUE_HI, B_BLUE, B_BLUE_LO)`
with a `B_GOLD_HI` stripe.

**`beach_house()`**, `canvas(4, 3)` = 128 x 96, door still cell `[2, 2]`:

| Rows | What |
|---|---|
| 0-27 | The roof seen from above, the full width, as `pub()`'s: `NAVY` edge; teal sheet `B_TEAL`; a rib every 6 px in `B_TEAL_LO` with `B_TEAL_HI` on its right; steel ridge cap rows 1-3 (`B_STEEL`, top row `B_STEEL_HI`); the last 3 rows `B_TEAL_DK` then `B_TEAL_INK`; the right-hand 6 columns one tone darker; five or six rust flecks in `904a37`. |
| 28-38 | The fascia: a white board (`B_WHITE`, bottom row `B_WHITE_LO`) with `BEACH` in `B_TEAL` and `CAFE` in `B_RED_LO` via `text()`, and a sun built from rectangles (`B_GOLD_HI`, lower right `B_GOLD`). |
| 39-86 | The wall: weatherboard `B_WHITE` with a `B_WHITE_LO` line every 4 rows, rows 39-40 `B_GREY` (the fascia's shade); teal posts at x 6, 62, 92, 118, 3 px wide, lit left, dark right. |
| 40-49, x 4-60 | The awning over the hatch seen from above, as the yatai's: gold and white stripes drawing in toward the wall, lit tone at the left, shade tone at the right, a scalloped valance one tone darker on rows 48-49, and 2 rows of `B_GREY` shade on the wall under it. |
| 50-70, x 10-58 | The hatch: a lamp-lit interior (`B_WOOD_LO` back wall, a `B_LAMP` band under the lintel), the keeper drawn inline (`B_SKIN`, dark hair `1b1e2a`, a `B_RED` apron; do not call `person()`), three shaved-ice cups (`B_WHITE` with `B_RED`, `B_BLUE`, `B_GOLD_HI` tops). Counter rows 70-73 in `B_WOOD_HI` over `B_WOOD`. |
| 75-85 | Under the counter: the chalk menu (`2a3151` board, `B_WHITE_LO` marks) and the life ring (`B_RED` and `B_WHITE` quarters, built from rectangles). |
| 44-86, x 67-90 | The door: `pane()` in a `B_TEAL` frame, a `B_GOLD` handle. A string of bulbs on rows 41-43 between the posts at x 62 and 92, alternating `B_LAMP` and `B_LAMP_HI` (points; not `bulbs(..., GOLD_BULBS)`). |
| 44-60, x 97-114 | The window: `pane()` in a `B_TEAL` frame, a `B_WHITE_LO` sill. The two surfboards lean on the wall below and beside it, where they are now. |
| 86-92 | The deck: `B_WOOD_HI` boards with `B_WOOD` joints, front edge `B_WOOD_LO`. |

Then `outline(im, NAVY)` and `_ground_shadow` on rows 93-95.

**`umbrella(variant)`**, `canvas(2, 2)` = 64 x 64, modelled on the pack's own parasol
(`art-source/GuttyKreum/UrbanAccessoriesv2/Tilemap.png`, about (192, 60)-(224, 130)): a canopy seen from above
and the front, not a side-view dome.

- Canopy: the oval `(x - 32)^2 * 15^2 + (y - 20)^2 * 23^2 <= 23^2 * 15^2` (x 9-55, y 5-35), tested per pixel.
- Hub at (31, 16), toward the back: a 2 x 2 `B_WHITE` square with a `0a1627` pixel either side.
- Eight gores about the hub, alternating the two ramps. The gore of a pixel comes from the signs of four
  integer expressions in `dx = x - 31`, `dy = y - 16` (`dx`, `dy`, `dx - dy`, `dx + dy` scaled so the gores
  look even on the oval); no `atan2`.
- Tone: `ramp[0]` where `dx + dy < -8`, `ramp[2]` where `dx + dy > 14` or the pixel is within 2 px of the front
  rim, else `ramp[1]`. One pixel of the darker neighbour tone along each gore seam.
- Front rim (y > 24): eight scallops 2 px deep, in `ramp[2]`.
- `a`: red `(B_RED_HI, B_RED, B_RED_LO)` and white `(B_WHITE, B_WHITE_LO, B_GREY)`. `b`: blue
  `(B_BLUE_HI, B_BLUE, B_BLUE_LO)` and yellow `(B_GOLD_HI, B_GOLD, B_GOLD_LO)`.
- Pole: straight, 2 px wide at x 31-32 from the rim to row 57, `e4cecc` with `bb8971` on the right.
- Beside it, where they are now and built from rectangles: `a` a white lounger (`B_WHITE`, `B_WHITE_LO`,
  legs `B_GREY`) with a towel in `B_AQUA` and `B_TEAL`; `b` a towel in `B_RED_HI` with `B_RED` stripes and a
  beach ball (a 9 px disc tested per pixel; `B_WHITE`, `B_RED`, `B_BLUE` segments).
- `outline(im, NAVY)`, then `_ground_shadow` under the canopy's reach: rows 56-62, x 5-59,
  insets `(12, 6, 3, 1, 3, 6, 12)`.

**`lifeguard_chair()`**, `canvas(2, 3)` = 64 x 96, the same silhouette as now:

- Frame in white timber: members facing the light `B_WHITE`, the others `B_WHITE_LO`, the far legs and the
  braces `B_GREY` with `B_GREY_LO` under the seat. Legs splay from the seat (row 44) to the ground (row 90)
  with `_slant`; ladder rungs and seat slats are rectangles.
- Seat rows 40-44, slatted back rows 24-40, arms `B_RED` with `B_RED_LO` below.
- Canopy rows 6-21 seen from above: four red and gold stripes drawing in toward the back, lit at the left,
  shaded at the right, a scalloped valance one tone darker on the last 2 rows.
- Flag on its mast at (46, 0)-(58, 6) in `B_RED` with a `B_GOLD_HI` field; the rescue float at x 48-53,
  y 44-64 in `B_RED_HI` and `B_RED` with a `B_WHITE` band.
- `outline(im, NAVY)`, then `_ground_shadow` on rows 88-95, x 6-58.

**`surf()` and `DEEPS`**: change colour literals only, exactly this swap (prototyped: 11,752 drawn pixels
change across the 24 tiles and every one follows the table):

| Was | Becomes | Where |
|---|---|---|
| `4a6fb6` | `4e75b6` | `DEEPS[1]` |
| `5584c2` | `588cc6` | `DEEPS[2]` |
| `5f97c8` (`SEA_SH`) | `539ad7` | `DEEPS[3]`; write the literal, leave the file-level `SEA_SH` alone |
| `74aed6` | `7db9fa` | `DEEPS[4]` |
| `8cc4e0` | `8ec2fa` | `DEEPS[5]` |
| `a8d4e6` | `bbe9ff` | `DEEPS[6]` and the swash |
| `c6e6f0` | `d1e2eb` | the swash's speck |
| `ffffff` (`WHITE`) | `fafcfd` | the foam line |
| `e4f2f6` | `e1e9ec` | the foam's speck and the near wave lines |

`425faa`, `8ec2fa` (`SEA_HI`) and the sand tones `bcae94`, `d3c5a4`, `c8b996`, `e6dcc2`, `c9b48a` and
`sand_tex` stay. Add a line to `surf()`'s docstring: the water and foam are the pack's blues and whites,
the sand is the sand set's.

**`PIECES`**: keys, sizes, `door`, `solid` unchanged. Rewrite the four descriptions to say what is now drawn
(roof seen from above, fascia sign, dark glass; a parasol seen from above). Move the cafe's four `lit` spots
to where the hatch lamp, the bulbs, the door and the window now are (drawn px / 32); colours and radii stay.

**`_shore_desc`**: in the shallows text, "pale by the foam" becomes "the pack's pale blue by the foam";
nothing else.

**Docstring (lines 45-46) and the `Beach:` note in `NOTES`**: both still say the shore pieces are
`-e/-n/-s` only with no corners. Say what exists: twelve shapes each (`e`, `w`, `n`, `s`, `outer-*`,
`inner-*`), so a spit or a cove can be laid; keep the note's seaward order and its autotile advice.

### `gamev2/assets/sprites/`

28 PNGs change: `fukuoka-beach-house_0_0`, `fukuoka-beach-umbrella-a_0_0`, `fukuoka-beach-umbrella-b_0_0`,
`fukuoka-lifeguard-chair_0_0`, `fukuoka-wet-sand-<shape>_0_0` (12) and `fukuoka-shallows-<shape>_0_0` (12).
Every other PNG the tool rewrites is restored with `git checkout`.

### `gamev2/tools/tests/fukuoka-beach-art.test.js` (new)

Its own file, so sibling tickets' tests do not conflict. See Tests.

## Data and interfaces

None. No `config.json`, `tiled/`, `devhouse.world`, world map or source file changes; no rooms are touched.
The tool's `--manifest` output changes only in the four descriptions, the cafe's `lit` positions, the
shallows description and the beach note. `surfboard`'s signature changes; it has no caller outside
`beach_house`.

## Tests

New unit test file, modelled on the 7-Eleven test in `tools/tests/konbini.test.js` (`require('./png')`,
`png.decode`). The pack's colour set is built in the test by decoding the 14 PNGs under
`art-source/GuttyKreum` (608 colours, about 250 ms):

1. Sizes: the cafe is 256 x 192 px, the parasols 128 x 128, the chair 128 x 192, each of the 24 surf tiles
   64 x 64.
2. The four props: every pixel with alpha > 0 has a pack colour; none is `ffffff` or `000000`; each has
   `172459` (the outline) and pixels of `2a3151` with alpha 90 (the shadow); the cafe has more than 400 px of
   `2c2d51` (dark glass) inside cell `[2, 2]` (the door has not moved).
3. The surf tiles: fully opaque; every colour is a pack colour, one of the five sand tones above, or a
   colour of `fukuoka-beach-autotile_center`; none of the nine "Was" colours remains.

Run, from `gamev2/`:

```bash
python3 tools/generate_fukuoka_town_art.py                      # rewrites all 112 PNGs (#379)
python3 tools/generate_fukuoka_town_art.py --scenes /tmp/fk --sheet /tmp/fk/sheet.png
node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check
python3 tools/check_generators.py; python3 tools/sync_cities.py --check
```

- **Pixel comparison before committing**: for each PNG `git status` lists under `assets/sprites`, compare
  its RGBA bytes with `git show HEAD:gamev2/<path>` (Pillow, `convert('RGBA').tobytes()`). Exactly the 28
  keys above may differ; `git checkout` every other one. For the 24 surf tiles also check that each changed
  pixel's old and new colour is a row of the swap table (that is the proof the form is unchanged).
- **Look at the renders**: `fukuoka_art_momochi.png` and `fukuoka_art_momochi_night.png` (the beach laid
  out with the cafe, chair, parasols, a spit and a cove) and the `--sheet` (every piece, and the assembled
  shore panel). Check at full size and doubled: the roof reads as seen from above, the parasols match the
  pack's, the glow spots sit on the lamps at night, the surf joins the sand and the sea with no seam. Save
  them to `/work/media/`. `/work/media/318-before-momochi-scene.png` is the scene before.
- `check_generators.py` must show no DRIFT (the tool is not in it, so this confirms nothing else moved).
- **Browser**: nothing in the game uses these sprites, so the browser regression has nothing new to assert.
  Boot the game once at Fukuoka's beach on desktop and a phone size and confirm it is unchanged and the
  console is clean; say in the summary that the sprites are not yet placed.

Commit: `gamev2: <what changed, in plain words> (#291)`, one commit, no rooms touched.

## Risks and open questions

- **Surf tiles: recolour or leave?** The ticket says both "leave the shore tiles as they are" and "redraw ...
  the surf sprites". This design reads it as: form and sand colours unchanged, water and foam moved to the
  pack's colours. If the owner wants the 24 tiles untouched, revert the nine literals and drop test 3's last
  clause; nothing else depends on it. `/work/media/318-surf-water-before-after-prototype.png` shows the swap.
- **The sand stays off-pack** by the ticket's own rule, so the surf tiles and `fukuoka-beach-autotile` are
  the one place in the set where test 3 allows named non-pack colours.
- **Merge conflicts** with the eight sibling tickets in the same file: kept low by the local palette and
  helpers and by not touching shared code. If one lands first and has added file-level house-look names
  (`SHADE`, `pane`, pack ramps), rebase onto it and reuse them.
- **Encoding churn (#379)**: committing all 112 rewritten PNGs would bury the change and conflict with every
  sibling; the pixel comparison is what prevents it.
- **Cross-platform pixels**: `surf()` already uses `math.sin` and `math.hypot`, unchanged here. The new
  drawing is integer-only.
- The cafe's `lit` spots are only used by the tool's night preview until #219 registers the sprites; they
  still need to be right, because the manifest hands them to whoever places the cafe.
