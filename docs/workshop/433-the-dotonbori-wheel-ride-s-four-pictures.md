# 433: the Dotonbori wheel ride's four pictures in sheet colours

All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the tool's half-size pixels
(the pictures are saved doubled), y from the top. Written against `origin/master` at `5ab5ceb8`.

## Context

`tools/generate_wheel_art.py` draws the wheel ride's pictures: `view-gondola`, `view-dotonbori-near`,
`-far` and `-lights` (`assets/sprites/<key>.png`). Its sky, clouds, water, buildings, trees, lamps and
people come from `generate_tower_deck_art.py`'s helpers, which #321 brought to GuttyKreum sheet colours.
What is left is the wheel tool's own drawing. Measured on the committed pictures against the 516 colours of
`art-source/GuttyKreum`: 7, 200, 133 and 8 colours in no sheet.

| Picture | Where the off-sheet colours come from |
|---|---|
| `view-gondola` (7) | `SHELL_DK` `a04e42`, the floor `34364a` and its dots `545870`, the notice `f6f0e2`, `SEAT_HI` `b07a58`, two `mix(SHELL_DK, INK, ..)` |
| `-near` (200) | two per-row `mix()` gradients (the ground under the town, the street: about 130 colours), Tsutenkaku's six `mix()` tones, `BOARDS` and the boards' grounds and inks, the roof plants' `mix(wall, INK, 0.3)`, the river walk, the boats, the rocks, the bridges |
| `-far` (133) | the plain's per-row `mix()` gradient, the hills, the tall slab |
| `-lights` (8) | the boards' paint: `f6f0e2 fac846 f46054 5a96e6 60be96 3c3e5a fafaf6 ec82b4` |

Outcome: the same four keys at the same sizes, every pixel with alpha > 0 a sheet colour, the layout where
it is, and `view-dotonbori-lights` lit in exactly the pixels (and alphas) it is lit in now. No config, map or
game-code change. `/work/media/433-before-wheel-ride.png` is the ride today (foot, half way, top; day over
night), made from the committed pictures with the tool's own `framed` / `night`.

## Approach

As #321 did for the lift, in place, in `generate_wheel_art.py` only (`generate_tower_deck_art.py` is not
edited, so the lift's pictures cannot move):

- **Colours by construction.** Every colour literal becomes a sheet hex under a name. Every `mix(a, b, t)`
  becomes `tint(a, b, t)` (the tower tool's: `mix` settled to the nearest of its closed sheet list
  `SETTLE`). A per-row gradient becomes a ladder of sheet tones, each step joined to the one before by one
  dithered row (the house look: dither is an edge, never a gradient; `water()` is the model).
- **Shapes by whole numbers.** No `ellipse`, `polygon`, `arc`, `rounded_rectangle`, no slanted `line`, no
  `cos`: rectangles, level and upright lines, points, and the tower tool's `oval()` and `slant()`.
- **The random stream and the lights picture are frozen.** Every `rnd.*` call stays, in order, with
  sequences of the same length (`WALLS` 7, `BOARDS` 6, `(2, 3, 3, 4)`, `(1, 2, 2)`, the grass triple).
  Every statement that draws on `dl` keeps its geometry and its alpha; only its colour changes. Each motif
  on a board lies inside the board's rectangle, which `board()` fills on `dl` first, so redrawing the motifs'
  shapes does not move a lit pixel.
- **Not touched**: `boarding()` and the `W_*` constants above the view (#300 is redrawing
  `wheel-boarding`, and edits those lines), `VW`, `NEAR_H`, `FAR_H`, `WIN` and every geometry constant,
  `main()`, the preview.

Boards stay painted by day in the colours the lights picture lights them in at night (one `for t in (d,
dl)` as now). Their six colours become the paint and tube tones the sheets have; gold (`c6a663` /
`f3d890`) stays the lamps'.

## Changes

### `tools/generate_wheel_art.py`

1. **Docstring**: say the four pictures are sheet colours only (#433; `docs/generators-and-checks.md`):
   named sheet hexes, `tint()` for anything worked out, ladders for distance; rectangles, level and upright
   lines and points only; the `rnd` calls and everything drawn on the lights picture keep their number,
   order and place (`views.test.js` holds the lit pixels).
2. **Imports**: from `generate_pub_art` drop `mix`, add `rgb`. From `generate_tower_deck_art` add `RED_DK,
   PATH, PATH_DK, SURF, PAINT, RUBBER, STUD, tint, oval, slant`; drop names no longer used. `math` stays
   (the hills' `sin`, `isqrt`).
3. **The view's palette**, under the `# ---- the view south from the wheel` banner (keep that banner's text:
   the test cuts the file at it). Ladders are module-level lists: `settle()` caches by `id(among)`, so
   never pass `tint()` a list built in the call.

   ```python
   YELLOW, CORAL, BLUE, MINT, PAPER, PINK = PAINT['yellow'], PAINT['red'], PAINT['blue'], rgb('93c297'), WHITE, rgb('ff9b92')
   BOARDS = [YELLOW, CORAL, BLUE, MINT, PAPER, PINK]     # f3da98 e77f6a 5a86de 93c297 fafcfd ff9b92; six: rnd.choice(BOARDS) is layout
   DARK_BOARD = GLASS_DK                                  # 2c2d51: the one dark board, and a mark on a pale one
   GROUND = [rgb(h) for h in '94a2a8 868da9 78768a 646e86 53596d'.split()]         # under the town, far to near
   PAVING = [rgb(h) for h in 'bfd2db b7c3e3 b0b5d7'.split()]                       # the street from the bridge
   PLAIN = [rgb(h) for h in 'bfd2db bcc7cc adb2c2 a4b0b5 949bb2 868da9'.split()]   # far's plain
   CANAL_FAR, CANAL_SHADE = rgb('4e75b6'), rgb('314b8e')
   BRIDGES = ((74, 98, rgb('bfd2db'), rgb('9599bb')), (238, 260, rgb('bcc7cc'), rgb('506b6b')))
   ```

4. **Helpers** (new, beside the palette):

   ```python
   def fade(d, y0, y1, ladder, span=lambda y: (0, VW - 1)):
       """Rows y0..y1 stepping down `ladder`, each step joined to the one before by one dithered row."""
       last = None
       for y in range(y0, y1 + 1):
           tone = tint(ladder[0], ladder[-1], (y - y0) / (y1 - y0), ladder)
           x0, x1 = span(y)
           d.line([x0, y, x1, y], fill=tone)
           if last not in (None, tone):
               for x in range(x0 + y % 2, x1 + 1, 2):
                   d.point((x, y), fill=last)
           last = tone

   def pixmap(t, x, y, rows, fill):          # a hand-set shape, '#' a pixel, top-left at (x, y)
   def hull(d, x0, x1, y0, y1, aft, fore, fill):
       """A boat side on, in rows y0..y1: its ends drawn in by `aft` (at x0) and `fore` (at x1) px at the keel; INK all round."""
       # row r of n = y1 - y0: from x0 + aft * r // n to x1 - fore * r // n; INK on rows 0 and n and at both ends
   ```

   With these ladders the steps are monotonic (checked): `GROUND` 27/40/53/47/33 rows, `PAVING` 66/61/73,
   `PLAIN` 16/27/33/19/36/16.

5. **`far_layer()`** (same statements in the same order; `rnd` is used only by `block()`):

   | Part | Becomes |
   |---|---|
   | hills | each column `b7c3e3`, its top pixel `bbe9ff` (the lift's far hills) |
   | plain | `fade(d, HORIZON + 1, FAR_H - 1, PLAIN)` |
   | tall slab | the four `mix()` become `tint()`: expect `acd4ff`, edges `ecfaff` / `99a1ca`, bands `b0b5d7` |

6. **`tsutenkaku()`**: the six tones through `tint()` (expect steel `bfd2db`, `949bb2`, `fafcfd`, edge
   `556a96`, sign `e77f6a`, glass `6883a2`). The legs in rows instead of two polygons and two slanted
   lines: for `i` in 0..17 on row `foot - i`, outer half-width `8 - i * 5 // 17`; for `i < 11` the gap
   between the legs is left clear inside half-width `4 - i * 3 // 11`; steel between, `edge` at each end.
   Every `dl` call unchanged.
7. **`motif()`** (same on `d` and `dl`; each stays inside its board: within `cy ± 6`, and `cx ± 9` for
   the sun, `cx ± 8` for the rest):
   sun: `oval(t, cx - 3, cy - 3, cx + 3, cy + 3, PAPER)` and eight rays in `ink` (level `cx ± 5..9`,
   upright `cy ± 5..6`, four `slant()`s of 3 points); fish: `oval(t, cx - 6, cy - 3, cx + 4, cy + 3, ink)`,
   the tail as upright lines growing from 1 to 7 px over columns `cx + 5 .. cx + 8`, eye `DARK_BOARD`;
   octopus: `oval(t, cx - 5, cy - 5, cx + 5, cy + 2, ink)`, each leg two points down and one outward, eyes
   `PAPER`; star: `pixmap(t, cx - 6, cy - 5, STAR, ink)` with

   ```
   ......#......   .....###.....   .....###.....   #############   .###########.   ..#########..
   ...#######...   ..#########..   ..####.####..   .###.....###.   .##.......##.
   ```

   (11 rows of 13, top to bottom); rings: three nested `oval(t, .., fill=ground, outline=ink)` (boxes
   `cx ± 7, cy ± 5`; `cx ± 4, cy ± 3`; then a 3 px level run), so `motif` is handed the ground too;
   stripes and bars as now.
8. **`near_layers()`**:

   | Part | Becomes |
   |---|---|
   | ground under the town | `fade(d, SKYLINE, FRONT, GROUND)` |
   | street | `fade(d, SKYLINE, FRONT, PAVING, span=lambda y: (STREET - street_half(y), STREET + street_half(y)))`, then its dashes in `LINE` |
   | boards | `grounds = [PAPER, PAPER, CORAL, BLUE, DARK_BOARD, YELLOW, MINT]`, `inks = [INK, CORAL, YELLOW, PAPER, YELLOW, CORAL, DARK_BOARD]`; the reflections' test becomes `!= DARK_BOARD` |
   | side signs, awnings, corner signs | `BOARDS` as now (new values) |
   | roof plant | `tint(wall, INK, 0.3)` |
   | river walk | `PATH_DK`, top row `PATH`, joints `c2ac9e` |
   | people | shirts `PAINT['red']`, `WHITE`, `PAINT['blue']`, `PAINT['yellow']` in the same order |
   | canal | `water(..., far=CANAL_FAR, near=SEA_DEEP, glints=0.02)`; the wall's shade row and the bridges' shade `CANAL_SHADE` |
   | boats | `hull(d, bx, bx + 52, by + 3, by + 9, 4, 6, YELLOW)`, cabin `WHITE` with a `CORAL` line, wake `SURF`; `hull(d, sx, sx + 20, sy, sy + 5, 3, 2, WHITE)`, cabin `BLUE`; `dl` calls unchanged |
   | rocks | `oval(d, x, CANAL[1] - 1, x + 7, CANAL[1] + 5, WHITE or LINE, outline=INK)` by turns |
   | bridges | deck and parapet from `BRIDGES`; the three `mix()` become `tint()` (expect shade `a2a3bd` / `94a2a8`, joints `bcc7cc` / `adb2c2`, studs `bfd2db` / `a4b0b5`) |

9. **`gondola_frame()`**: `SHELL_DK = RED_DK` (`aa4d31`); new `SHELL_LINE = rgb('8a3a22')` for the ribs and
   the shaded shoulder (both were `mix(SHELL_DK, INK, ..)`); `SEAT_HI = rgb('b07c63')`; floor `RUBBER`
   with `STUD` dots (the lift's cabin floor); notice `rgb('e4cecc')`; the glare `WHITE + (46,)`. The
   notice's wheel: `oval(d, 70, 73, 88, 91, notice, outline=RED)` and its eight `GLASS` points from the
   table `(±9, 0), (0, ±9), (±6, ±6)` round (79, 82). The hanger's pivots: `oval(.., STEEL_DK,
   outline=INK)`. The round shell without `rounded_rectangle` / `arc`: `inset(i) = R -
   math.isqrt(R * R - (R - i) ** 2)` for `i < R = 44`, else 0; row `y` of the shell (28..319) runs from
   `2 + c` to `317 - c` with `c = inset(min(y - 28, 319 - y))`; build the paste mask from those level runs;
   the outline is `INK` on every shell pixel with a 4-neighbour outside it; the shoulders' light is one
   level run a row at `4 + inset(i)` on row `30 + i` (`SHELL_HI`, left) and mirrored at `315 - inset(i)`
   (`SHELL_LINE`, right), each run reaching to one short of the row above's.

Tune by eye within sheet colours (`python3 tools/house_look.py --sheet OUT.png PNG...` beside the sheets);
the values above are a working whole, not sacred, as long as the tests hold. A changed board colour changes
the test's list with it.

### Regenerate

`python3 tools/generate_wheel_art.py --preview /tmp/wheel.png`. Expected to change, and nothing else: the
four pictures. `wheel-boarding_0_0.png`, `config.json`, `tiled/` and `assets/map` do not change.

### `tools/tests/views.test.js`

The tests under "Tests". Pull the #321 test's per-picture loop into a shared `offSheet(key, known)` so both
use it; that test keeps its name and its 24 keys.

### `docs/landmarks-and-towns.md`

The wheel's **Art** bullet ("A turn on the Dotonbori wheel"): replace "the wheel tool's own colours are
#296's" with: the four pictures are sheet colours throughout (#433, `views.test.js`), the boards are painted
in six paint and tube tones and lit in the same ones, and a redraw keeps the `rnd` calls and everything
drawn on the lights picture where they are.

## Data and interfaces

None. Keys, sizes (640x640, 576x800, 576x480, 576x800), `spriteMetadata`, `ViewRide.RIDES.wheel` and `WIN`
are unchanged. No room is touched.

## Tests

In `tools/tests/views.test.js`, in the wheel section, with `sheetColours` / `hex` (skip with the same
message when `art-source/GuttyKreum` is absent):

1. **Sheet colours** (#433): for `view-gondola`, `view-dotonbori-near`, `-far`, `-lights`, no pixel with
   alpha > 0 has a colour outside the sheets.
2. **Lights**: `view-dotonbori-lights` uses only `c6a663 f3d890 d1e2eb d16b56` (lamps, windows) and
   `f3da98 e77f6a 5a86de 93c297 fafcfd ff9b92 2c2d51` (the boards); 35540 pixels have alpha > 0; and the
   sha256 of its alpha channel (one byte a pixel, row by row, from `png.decode`) is
   `cb04e9a7b0f8e3033032ef434849f364eb646f06fe9f63de9f284d19c3e482cd` (the committed picture's today): the
   lit pixels did not move.
3. **Source**: the tool's text from `# ---- the view south from the wheel` on (the index is > 0) has no
   `ellipse(`, `polygon(`, `arc(`, `chord(`, `pieslice(`, `rounded_rectangle(` and no `mix(`, and the tool
   imports `tint` from `generate_tower_deck_art`. (`boarding()`, above the banner, is #300's.)

Once, by hand, before committing: against `git show HEAD:gamev2/assets/sprites/<key>.png`, the alpha of
`view-dotonbori-near` differs only inside the doubled box (376, 210)-(409, 245) (Tsutenkaku's legs), `-far`
stays opaque, and `view-gondola`'s differs only within 88 px of the shell's four corners.

Run: `node tools/test_game.js views` while working; then once each `node tools/test_game.js`,
`python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py`,
`python3 tools/sync_cities.py --check`, and `node tools/browser/regress.js` (its `wheel-ride` step rides
the wheel and saves `regress_wheel.png`).

Look, and say what was seen: the `--preview` sheet beside `/work/media/433-before-wheel-ride.png` and the
pack sheets; in a browser (`node tools/browser/serve.js start` / `stop`), the ride in Osaka by day and with
`?tod=night`, on a desktop and a phone size, at the foot, half way and the top. Save the screenshots to
`/work/media/`. Commit tool, pictures, test and doc together as `gamev2: ... (#433)`.

## Risks and open questions

- **#300 edits the same file** (`boarding()`, perhaps the imports). Whoever lands second keeps both
  changes and reruns the tool; PNG conflicts are resolved by rerunning, never by merging. `wheel-boarding`
  has one off-sheet colour of its own (`ffde96`, the lamp inside, 32 px); it is left to #300 and named in
  the summary.
- **Boards by day** stay painted in their lit colours. The stricter reading of the look (a light box dark by
  day, as #426 draws the street's) would change the day view's read and is not this ticket; say so in the
  summary.
- **Nearest-colour picks can read odd** (Tsutenkaku's steel `bfd2db` is bluer than it was; `MINT` under
  dark bars). Fix by naming another sheet colour, never by drawing an unsettled one.
- **Flat areas remain**: the gondola's shell is one red and the far plain's ladder is mostly hidden by
  roofs. Neither is held by a test; list what still reads flat in the summary.
- The integer shapes are not Pillow's pixel for pixel (rocks, hulls, motifs, the shell's corners); the
  by-hand alpha check above bounds where that shows.
