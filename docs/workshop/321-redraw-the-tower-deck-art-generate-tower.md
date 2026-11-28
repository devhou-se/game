# Design: the tower deck art redrawn in the house look (#321, part 2 of 3 of #294)

## Context

`gamev2/tools/generate_tower_deck_art.py` draws Fukuoka Tower's observation deck (20 `deck-in-*` sprites,
placed only in `DeckFukuoka1`) and the lift's ride (`view-lift`, `view-fukuoka-near`, `-far`, `-lights`).
The panorama is one view drawn once; the six panes and the ride's pictures are cut from it. Today none of
its colours is a GuttyKreum colour (raw RGB literals, `mix()` everywhere), its buildings are flat front
elevations with yellow windows, its trees are three ellipses, and it draws with `ellipse`, `polygon`,
`arc` and `rounded_rectangle`. `tools/generate_wheel_art.py` draws the Dotonbori wheel's view with this
file's helpers and colours.

Outcome: the same 24 keys at the same sizes, anchors and depth bias, every pixel a colour of the sheets
in `art-source/GuttyKreum`, in the house look (`gamev2/docs/generators-and-checks.md`, "House look:
GuttyKreum"): every building in the view shows its roof from above, glass is dark with a slanted glare,
trees are ragged clumps shaded green to teal to blue, the outline is the pack's navy, a lamp is `c6a663`.
The view's layout does not move: the same towns, the same lit windows in the same places at night. No
map, config or placement change; `generate_tower_deck.py` is not touched.

A design-stage prototype drew all of it (images on the ticket: `321-deck-room-before-after.png`,
`321-panes-day-night-before-after.png`, `321-deck-props-before-after.png`,
`321-lift-ride-before-after.png`, `321-panorama-canvases-before-after.png`,
`321-tower-foot-before-after.png`, `321-wheel-view-before-after.png`). It is not in the repository; the
appendix holds its palette and helpers word for word, and the tables below are what the rest of it drew.
Measured with it: 24 outputs at the same sizes; every pixel with alpha > 0 a sheet colour (89 colours over
the 24 files); `view-fukuoka-lights` lit in exactly the same pixels as today; `config.json` byte-identical;
`generate_wheel_art.py` runs; `check_generators.py` reproduces after both tools are rerun;
`views.test.js` passes.

## Approach

**Rewrite the drawing in place; keep the layout and the interface.** Every exported name keeps its name,
signature and meaning (the wheel tool's import list is in "Data and interfaces"). Every geometry constant
and every literal `views.test.js` reads stays as it is.

**Pack colours by construction.** The palette block becomes sheet hexes under the same names. A helper
never draws a colour it computed: `tint(a, b, t)` is `mix()` moved to the nearest colour of a closed list
of sheet colours (`SETTLE`; open water settles within `WATER`, a ladder of the pack's blues, so no band
goes lavender), and `car()` and `person()` settle the colour they are handed. So haze, lit and shaded
edges and water bands are sheet colours, and so is everything the wheel tool draws through these helpers
whatever it passes in.

**The random stream is part of the interface.** The towns, the lit windows, the sand and the lawns come
from `random.Random(242)` / `(2421)` / `(11)` / `(7 + alt)`. `rnd.choice(seq)` consumes a number of draws
that depends on `len(seq)`. So: keep every `rnd.*` call, in order, with sequences of the same length
(listed in the appendix's rules), and make every new texture from the integer hash `speck(x, y, seed)`,
never from `rnd`. This is what keeps `view-fukuoka-lights` and the six `deck-in-window-*` glow rows in
`src/utils/Glows.js` (lines 274-303) lined up with the picture.

**Shapes are redrawn, not recoloured.** Rectangles, level and upright lines and single points only (the
house rule: every Pillow paints them alike); curves are built in rows or by the integer `oval()`.

**Shared helpers.** #279 has merged, but `tools/house_look.py` holds none of the six helpers the ticket
names and works on RGBA images, while this file draws RGB tuples through `ImageDraw` on the pub tool's
`new()` (`views.test.js` requires the pub import). Import nothing new except `rgb` from
`generate_pub_art`; copy `speck` (one line, from `generate_sendai_art.py`) and apply the Sendai `foliage`
formula inside `tree()`. Do not import `generate_fukuoka_art.flat_roof`: it paints `2b373c`, which is not
a sheet colour (#375). Importing `generate_sendai_art` would also pull a town tool into two view tools
for one line.

**Lit windows.** By day no window is lit anywhere. `view-fukuoka-lights` is only drawn over the view at
night (`ViewRide`, `DayNight.GRADES.night.lights`); its windows become `c6a663` with `f3d890`, `d1e2eb`
and `d16b56` for the few bright, cool and red ones. That is the closest reading of "never lit yellow"
that still leaves a town at night (see Risks).

## Changes

### `gamev2/tools/generate_tower_deck_art.py`

1. **Docstring**: after the first paragraph add that the art is in the house look: sheet colours only
   (`tint()`/`settle()`), roofs seen from above, dark glass, navy outline, rectangles and points only,
   and that the `rnd` calls are the view's layout and must not change in number or order.
2. **Import**: add `rgb` to the `from generate_pub_art import (...)` list. Nothing else changes there
   (`INK` is already the pack's navy `172459`, `GLOW`/`GLOW_HI` `c6a663`/`f3d890`, since #334).
3. **Lines 69-219** (palette, `sky` to `person`): replace with the appendix. `cut`, `picture`,
   `register_pictures`, `night`, `framed`, `sheet`, `NIGHT` and lines 279-299 (the panorama's constants
   and `shore()`) are unchanged.
4. **`far_layer()`**: same statements in the same order, so `rnd` is used only by `water()`:

   | Part | Drawn as |
   |---|---|
   | hills | each column `b7c3e3` from its top to `HORIZON`, its top pixel `bbe9ff` |
   | the spit and Shikanoshima | spit `e4cecc`, wood `6c8e7f`, crest pixels `93c297` where `speck(x // 2, 0, 3) < 45` (spit) and one or two rows deep by `speck(x // 2, 1, 5) // 50` (island, `x < 310`); `bbe9ff` waterline |
   | Nokonoshima | no polygon: for each column the same top as today (`HORIZON + 6 - round(21 * sin(t*pi) ** 0.7 + 2 * sin(x / 9))`), each pixel `LEAF[2]`, `GRASS`, `LEAF[3]`, `LEAF[4]` as `k = (y - top) * 100 // height + (x - 62) * 30 // 134 + (speck(x // 2, y // 2, 9) - 50) // 2` passes 22, 55, 88; top pixel `LEAF[1]` or `LEAF[2]` by speck; `e4cecc` beach row, `bbe9ff` surf row |
   | ferry | `WHITE` hull and cabin outlined `INK`, cabin glass a `GLASS_DK` line with one `GLASS` point, `RED` band over a `HAZE` one, `RED` funnel, wake in `SURF` |
   | freighter | hull `c69f96`, waterline `8e96d3`, bridge `dae2e4` |
   | yachts | new `sail(d, x, y, s)`: rows that narrow upward, the lee sail `HAZE`, the lit one `WHITE` to its left, an `INK` hull line; same six places and sizes |

5. **`near_layers()`**: same geometry, same loops, same `rnd` calls. What changes:

   | Part | Drawn as |
   |---|---|
   | beach | `SAND`; surf two rows `SURF`, a broken third (`SURF`/`WET`), four rows `WET`, one dithered `SAND_DK`/`WET`; grain `rnd.choice((SAND_HI, SAND_HI, SAND_DK))` |
   | sea wall (west, east) | three rows `WALK`, top pixel `WHITE`, an `INK` row under; ground behind `PAVE_DK` |
   | parasols | rectangles: a 7x3 canopy in a `PAINT` colour outlined `INK`, a 5px `INK` cap, left half `tint(col, WHITE, .5)`, one `tint(col, INK, .3)` pixel, two `SAND_DK` shade rows |
   | beach houses | `block(..., roof=4, lit=1.0, lamps=(LIT, LIT_HI))` then `tiled(d, x - 1, PROM - 17, x + 22, PROM - 11)` over it |
   | promenade, park, road, plaza | `WALK` with a `WHITE` top row and `KERB`/`PAVE_DK` foot; lawn `GRASS` with `(GRASS_HI, GRASS_HI, GRASS_DK)` blades; path `PATH`/`PATH_DK` with a `GRASS_DK` row under; road `ROAD`, kerbs `KERB` topped `WALK`, `ROAD_DK` gutters, centre dashes `SAND`, crossing `LINE`; plaza `PAVE` gridded `PAVE_DK`, flags `rnd.choice((PAVE_HI, PAVE_HI, rgb('a8afde')))` |
   | towns | `town()` unchanged: `block()` now draws the roofs |
   | dome | drum `adb2c2` over a `949bb2` band, pillars `STEEL_DK`, ring lights on `dl` in `LIT_COOL` where they are; shell `oval(d, dx - 36, dy - 25, dx + 36, dy + 15, rgb('bcc7cc'), outline=INK, top=True, hi=rgb('dae2e4'), dk=rgb('a4b0b5'))`; five ribs in `949bb2` drawn as points inside the shell; a `WHITE` row of points across the shoulder |
   | hotel | a slab of dark glass: `425faa` outlined `INK`, slanted sky bands `5a86de` where `(x + y) % 14 < 4`, left edge `GLASS_HI`, right edge `314b8e`, rounded head by `oval(..., rgb('5a86de'), outline=INK, top=True, hi=GLASS_HI)`, window dots `GLASS_DK`; the `rnd.random() < 0.55` / `rnd.choice((LIT, LIT_HI))` loop and the red beacon as today |
   | Marizon | boardwalk `d7b6ab` planked `WET`; the deck built in rows of `PATH` with cut corners (`inset = max(0, 106 - y, y - 124) * 5 // 6`), `INK` rim, `WHITE` lit row, `PATH_DK` near edge, piles `646e86`; hall and chapel `block(..., rgb('e4cecc'), roof=6 / roof=4, lit=0.9, lamps=(LIT, LIT_HI))` with `tiled(d, mx - 25, 103, mx + 6, 111)` and `tiled(d, mx + 8, 107, mx + 25, 113)`; the spire in rows, `TILE_HI` left of the ridge and `TILE` right, `INK` edge and cross |
   | palms, lamps, trees, people, cars | same places through the new helpers; shirts and car bodies from `PAINT` and `WHITE` |
   | bus | `PAINT['green']` outlined `INK`, `WHITE` roof with a `HAZE` row, `GLASS_DK` windscreen |
   | tower's foot | the four `block()` calls unchanged (`roof=24`/`26`: slate, coping, joints, two plant boxes); benches `box(..., BARK)` with a `WET` slat and `INK` legs |

6. **`lift_frame()`**: `CAB, CAB_HI, CAB_MID, CAB_DK = 565c7a 8085b1 636b8e 3a3b54`; `CEILING 2f3551`,
   `RUBBER 39374c`, `STUD 565c7a`; `PANEL = rgb('080d16')` (one flat colour, R+G+B < 120, as
   `views.test.js` asks). Same layout. Brushed walls: upright lines every 3px, `CAB_HI` every fourth and
   `CAB_MID` otherwise, a `CAB_DK` band down the right joined by a dithered column, two seams (`CAB_DK`
   over `CAB_HI`). Ceiling lamps `GLOW` with a 6x2 `GLOW_HI` core. Buttons by a new `knob(d, x, y, fill)`
   (7x7, built from three rectangles, `INK` rim, one `WHITE` point), the first `GLOW`, the rest `STEEL`.
   Notice `e4cecc` with the tower in `GLASS`/`GLASS_HI` rows. Glare on the glass: points of
   `WHITE + (46,)` going down one column every two rows. The rounded corners: no `rounded_rectangle`;
   cut each of the top and bottom five rows back by `ROUND = (5, 3, 2, 1, 1)` px at both ends and put an
   `INK` point at the cut (stays inside the 16px corners the test allows).
7. **Deck pieces** (same sizes and footprints; `shadow()`, `box`, `bar`, `post` are the pub's):

   | Sprite | Drawn as |
   |---|---|
   | `floor-a`, `floor-b` | `CARPET 3a3b54` / `CARPET_ALT 39374c`, flecks `rnd.choice((CARPET_HI, CARPET_DK, CARPET_DK))` with `CARPET_HI 50577a`, `CARPET_DK 2c2d51`, seams `CARPET_DK` |
   | `side-w/-e`, `wall-front` | the pub's frame with `DECK = {head 50577a, head_hi 8085b1, head_dk 3a3b54, face 656e92, face_hi 868da9, face_dk 50577a, trim STEEL, post STEEL, post_hi STEEL_HI, post_dk STEEL_DK, sill STEEL_DK}` |
   | `lift-w`, `lift-e` | the cabin's floor in three flat steps `STEEL_HI`, `ecfaff`, `WHITE` (rows 0, 18, 27) joined by dithered rows, `STEEL` studs; the sill and post as today; the light curtain `GLOW` with a 2px `GLOW_HI` core |
   | `doorlight` | the pub's, unchanged |
   | `window-1..6` | the view; glare by `tint(pixel, WHITE, 0.3)` along the same slanted runs (no `mix`); head `DECK['head']` with a `head_hi` row; sill `STEEL_DK` with `GRILLE 47485d` slots; mullions and rail as today |
   | `binoculars` | a round foot built in rows (`foot_plate`: insets `3, 1, 0, 0, 0, 1, 3`, `STEEL_DK`, `INK` rim, a `STEEL` lit row); head `VIEWER 4e75b6` with cut corners, `VIEWER_HI 8ec2fa` along top and left, `VIEWER_DK 314b8e` under a dithered row and down the right; eyepieces `knob(..., BLACK)`; coin box `BRASS` |
   | `compass` | plinth `PLINTH 636b8e`, its top a slab seen from above in rows of `PLINTH_HI 99a1ca` narrowing upward, front shaded `PLINTH_DK 47485d` under a dithered row; the brass map `oval(d, 13, 4, 50, 15, BRASS, outline=INK, hi=BRASS_HI, dk=BRASS_DK)`, `RED` north |
   | `locks` | mesh `MESH 47485d` lined `MESH_HI 646e86`; `heart = [RED, RED, e78d7b, bb6479]`, `rest = [BRASS, BRASS_HI, STEEL_HI, BRASS_DK]` (four each, as today); each lock 2x2 with its lower-right pixel and its shackle in its own dark tone (`RED 8a3a22`, `e78d7b aa4d31`, `bb6479 83374f`, `BRASS BRASS_DK`, `BRASS_HI BRASS`, `STEEL_HI STEEL_DK`, `BRASS_DK 86624f`) |
   | `bench` | cushion top in rows of `CUSHION 3f827f` narrowing upward, `CUSHION_HI 6c8e7f` lit row, `CUSHION_DK 395050` front and near edge under a dithered row, seams `2e4040`; steel legs. The seat pose in `src/utils/Seats.js` (`cover: [0, 30, 128, 34]`) still fits: the cushion's front stays on rows 15-22 as drawn, as today |
   | `lift-sign` | board `SIGN 2e2f54` lit `SIGN_HI 444679`; arrows in rows, up `BRASS`, down `WHITE`; the tower `GLASS_HI` with a `RED` mast; foot by `foot_plate` |
   | `downlight` | cord `BLACK`/`CAN_HI 47485d`, can `CAN 2a2636`, rim `STEEL_DK`, the light under it `GLOW` with a 4x2 `GLOW_HI` core (the glow itself is `Glows.js`'s) |

   `sprites()`, `DEPTH_BIAS`, `panorama()` and `main()` are unchanged.
8. Nothing in the file may call `ellipse(`, `polygon(`, `arc(`, `chord(`, `pieslice(` or
   `rounded_rectangle(`, or draw a line that is neither level nor upright.

Tune by eye against the sheets (`python3 tools/house_look.py --sheet OUT.png PNG...`): the values above
are a working whole, not sacred, as long as the tests below hold.

### Regenerate (from `gamev2/`, in this order, same commit)

```bash
python3 tools/generate_tower_deck_art.py --preview /tmp/deck.png
python3 tools/generate_wheel_art.py --preview /tmp/wheel.png
```

Expected to change, and nothing else: 19 `assets/sprites/deck-in-*_0_0.png` (all but `doorlight`),
`view-lift.png`, `view-fukuoka-near/-far/-lights.png`, and the wheel's `view-dotonbori-near/-far/-lights.png`
(their shapes do not move: alpha identical; the helpers' share of them becomes pack colours).
`view-gondola.png`, `wheel-boarding_0_0.png`, `config.json`, `tiled/` and `assets/map` do not change.
Do not edit `generate_wheel_art.py`: its own colours are #296's.

### `gamev2/tools/tests/views.test.js`

Add the tests under "Tests". Existing tests stay as they are.

### `gamev2/docs/landmarks-and-towns.md`

In the deck's **Art** bullet (line 1701) add: the art is in the house look, every pixel a sheet colour
(`views.test.js`); helpers make colours only through `tint()`/`settle()`; the `rnd` calls are the view's
layout, so a redraw keeps their number and order or the lit windows and the pane glows move. In the
wheel's **Art** bullet (line 1748) add that what those helpers draw is in sheet colours and the wheel's
own are #296's.

## Data and interfaces

No schema, config or API change. Sprite keys, sizes, anchors, `DEPTH_BIAS` and door cells are unchanged.

Names `generate_wheel_art.py` imports, all kept with the same meaning: `HAZE, SEA, SEA_DEEP, GRASS,
GRASS_HI, GRASS_DK, PAVE, PAVE_HI, PAVE_DK, ROAD, ROAD_DK, LINE, GLASS, GLASS_HI, GLASS_DK, WALLS` (7
entries, indexed 0-6), `RED, RED_HI, LIT, LIT_HI, LIT_COOL, LIT_RED, sky, cloud, water, block, tree,
lamp, person, picture, register_pictures, night, framed, sheet`. Signatures it relies on:
`block(d, dl|None, rnd, x, foot, w, h, wall, roof=, pitch=, pane=, lit=, haze=, ink=)` returning the roof's
top row, `tree(d, x, foot, r, ink=)` (the third positional was `leaf=GRASS`, now `ramp=LEAF`; nobody
passes it), `lamp(d, dl, x, foot, h)`, `person(d, x, foot, shirt, s=)`, `water(d, rnd, w, y0, y1, far=,
near=, glints=)`, `cloud(d, x, y, w)`, `sky(d, w, y0, y1)`.

New module names: `LEAF, SLATE*, TILE*, KERB, WALK, PATH, PATH_DK, BARK, SKIN, HAIR, LEGS, SHADOW, PAINT,
SETTLE, WATER, settle, tint, speck, oval, slant, tiled, sail, knob, foot_plate, ROUND, CAB_MID, CEILING,
RUBBER, STUD` and the piece palettes in the table.

## Tests

In `tools/tests/views.test.js` (model: the sheet-colour set in `house-look.test.js`; skip the pixel test
with a message when `art-source/GuttyKreum` is absent, as that file's pattern does):

1. **Pack colours**: for the 20 `deck-in-*_0_0.png` and `view-lift`, `view-fukuoka-near`, `-far`,
   `-lights`: every pixel with alpha > 0 has an RGB that is an opaque colour of a sheet (PNGs under
   `art-source/GuttyKreum` not named `preview*`).
2. **Lights**: `view-fukuoka-lights.png` uses only `c6a663`, `f3d890`, `d1e2eb`, `d16b56`, and has
   exactly 7760 pixels with alpha > 0 (today's count: a different number means the `rnd` stream moved,
   and with it the windows that `Glows.js` lights on the panes).
3. **Source**: the tool has no `ellipse(`, `polygon(`, `arc(`, `chord(`, `pieslice(`,
   `rounded_rectangle(` and no `2b373c`. (A name the wheel tool imports going missing already fails
   `check_generators.py`, which runs it.)

Before committing, once, by hand: compare the alpha of the new `view-fukuoka-lights.png` and the three
`view-dotonbori-*.png` with `git show HEAD:gamev2/assets/sprites/<key>.png` (must be identical), and the
new `view-fukuoka-near.png`'s (differs only inside the doubled box `(78, 186, 204, 264)`: Marizon's roofs
and spire).

Run, from `gamev2/`: `node tools/test_game.js`; `python3 tools/test_blog_to_npc.py`;
`node tools/play.js check`; `python3 tools/check_generators.py` (no DRIFT after both tools are rerun);
`python3 tools/sync_cities.py --check`; the browser regression `tools/browser/regress.js`
(`tools/browser/README.md`; it rides the lift and the wheel).

Look, and say what was seen: `node tools/play.js render DeckFukuoka1 out.png` before and after (the only
room that places these sprites; `Fukuoka` itself places none); both `--preview` sheets beside the pack
sheets; in a browser, the deck and the lift ride up and down by day and with `?tod=night`, and the wheel's
ride in Osaka by day and night, on desktop and at a phone size. The summary names `DeckFukuoka1` (art
only) and lists what still reads flat. From the prototype that is: `floor-a/-b` (a carpet), `doorlight`
and the frame (`side-w/-e`, `wall-front`: the pub's), the lift's cabin walls, and the back rows of the
towns, whose roofs are one to three rows of slate. The panes hold 35 to 49 colours each, over the
24-colour guide, because they are a picture of a view.

Commit as `gamev2: ... (#294)` (the ticket's wording), art and tool together.

## Risks and open questions

- **Night lights are a taste call.** Dim-gold windows on the night overlay follow the rule as written;
  the alternative is to light only lamps, cars and the dome's ring and leave the windows dark, which
  empties the night view. Not blocking: the design keeps the windows; say so in the summary.
- **Nearest-colour settling can pick an odd hue** for a wall the wheel passes in or a haze step (the
  prototype needed `WATER` for the sea, and a `dk` row instead of a shaded band on tan walls). Fix by
  adding or removing a sheet colour in `SETTLE` and looking again, never by drawing an unsettled colour.
- **The wheel's three pictures change here**, though its redraw is #296: unavoidable if the imported
  names keep their meaning and become pack colours. Its own `mix()` colours (streets, Tsutenkaku, neon)
  stay non-pack until #296; whoever lands second reruns `generate_wheel_art.py`.
- **PNG conflicts with sibling branches** (#315 mall, #296) are resolved by rerunning the tools, not by
  merging PNGs.
- **By eye**: the padlock heart is small and reads dusky, the lift sign's up arrow is quieter in `c6a663`
  than it was in yellow, and `floor-b`'s `39374c` makes the carpet's chequer a little stronger. Adjust
  within sheet colours if the browser shows them wrong.

## Appendix: the palette and the helpers, as prototyped

Replaces lines 69-219 of the tool; the `NIGHT` comment and constant (lines 82-84) stay, between `tint` and the helpers. Rules that go with it:

- Sequence lengths `rnd.choice` sees must stay: `block`'s default `lamps` 4, call-site `lamps` 2,
  `WALLS` 7, the sand and lawn triples 3, the plaza flags 3, `roof=rnd.choice((1, 2, 2, 3))`, the locks'
  `heart` and `rest` 4 each, the carpet's flecks 3.
- `block` draws on `dl` exactly when and where it does today: one `rnd.random()` per window when `dl` is
  given, then one `rnd.choice(lamps)` if lit.

```python
# ---- the palette of a view: GuttyKreum sheet colours only (docs/generators-and-checks.md) -------
SKY = [rgb(h) for h in '5a86de 7db9fa 8ec2fa 9fcbff acd4ff bbe9ff ecfaff'.split()]
HAZE = rgb('d1e2eb')                                               # what distance fades to
SEA_FAR, SEA, SEA_DEEP, GLINT = rgb('8ec2fa'), rgb('5a86de'), rgb('425faa'), rgb('ecfaff')
SAND, SAND_HI, SAND_DK, WET, SURF = rgb('e3c587'), rgb('f3da98'), rgb('c6aa71'), rgb('be9e8c'), rgb('ecfaff')
GRASS, GRASS_HI, GRASS_DK = rgb('678e57'), rgb('83af6f'), rgb('508582')
PAVE, PAVE_HI, PAVE_DK = rgb('b0b5d7'), rgb('c9cbff'), rgb('99a1ca')
ROAD, ROAD_DK, LINE = rgb('53596d'), rgb('47485d'), rgb('dae2e4')
GLASS, GLASS_HI, GLASS_DK = rgb('4b6396'), rgb('7db9fa'), rgb('2c2d51')
WALLS = [rgb(h) for h in 'bcc7cc e4cecc a2a3bd c6aa71 d7b6ab 94a2a8 c69f96'.split()]
RED, RED_HI, RED_DK = rgb('d16b56'), rgb('f6a583'), rgb('aa4d31')
LIT, LIT_HI, LIT_COOL, LIT_RED = rgb('c6a663'), rgb('f3d890'), rgb('d1e2eb'), rgb('d16b56')
LEAF = [rgb(h) for h in 'b1dfdc 93c297 83af6f 508582 425faa 3c396d'.split()]    # a crown, lit to shaded
SLATE, SLATE_HI, SLATE_DK = rgb('698592'), rgb('94a2a8'), rgb('5b6c79')           # a flat roof seen from above
TILE, TILE_HI, TILE_DK = rgb('d16b56'), rgb('f6a583'), rgb('aa4d31')              # a tiled one
KERB, WALK, PATH, PATH_DK = rgb('bcc7cc'), rgb('dae2e4'), rgb('e4cecc'), rgb('d7b6ab')
BARK, SKIN, HAIR, LEGS = rgb('86624f'), rgb('f6a583'), rgb('4d3326'), rgb('3c396d')
SHADOW = rgb('395050')                                             # a tree's shade on the ground
PAINT = {'red': rgb('e77f6a'), 'blue': rgb('5a86de'), 'yellow': rgb('f3da98'), 'green': rgb('6c8e7f'), 'white': WHITE, 'grey': rgb('a2a3bd')}

# Everything a helper works out (a wall in haze, a wall's lit edge, a band of water) is moved
# to the nearest colour of this closed list, so a view is sheet colours whatever it is asked for.
SETTLE = sorted(set(SKY + WALLS + LEAF + [
    HAZE, SEA_FAR, SEA, SEA_DEEP, GLINT, SAND, SAND_HI, SAND_DK, WET, SURF, GRASS, GRASS_HI, GRASS_DK, PAVE, PAVE_HI, PAVE_DK,
    ROAD, ROAD_DK, LINE, GLASS, GLASS_HI, GLASS_DK, RED, RED_HI, RED_DK, SLATE, SLATE_HI, SLATE_DK, KERB, WALK, PATH, PATH_DK,
    INK, WHITE, STEEL, STEEL_HI, STEEL_DK, BARK, SKIN, HAIR, LEGS, SHADOW] + list(PAINT.values()) + [rgb(h) for h in (
        'b7c3e3 a8afde 8e96d3 adb2c2 949bb2 868da9 8689a6 646e86 656e92 556a96 6883a2 4e75b6 588cc6 539ad7 314b8e 2a3151 '
        'bfd2db a0bbc2 a4b0b5 7994b3 9599bb 8085b1 78768a 3c3f79 444679 d2bab0 c2ac9e b2ad73 e78d7b 904a37 8a3a22 '
        '93c297 6c8e7f 7f9488 506b6b 3f827f 2e4040 a7843b 1f1f3b 0a1627').split()]))
_SETTLED = {}


WATER = [rgb(h) for h in 'ecfaff bbe9ff acd4ff 9fcbff 8ec2fa 7db9fa 588cc6 5a86de 4e75b6 425faa 314b8e 172459'.split()]   # what open water is


def settle(c, among=SETTLE):
    """The colour of `among` nearest to c (the first of the list, on a tie)."""
    key = (tuple(c[:3]), id(among))
    if key not in _SETTLED:
        c = key[0]
        _SETTLED[key] = min(among, key=lambda s: (s[0] - c[0]) ** 2 + (s[1] - c[1]) ** 2 + (s[2] - c[2]) ** 2)
    return _SETTLED[key]


def tint(a, b, t, among=SETTLE):
    """a mixed towards b, settled: the only way a view makes a colour it was not given."""
    return settle(mix(a, b, t), among)


# ---- helpers a view is drawn with -----------------------------------------------------------
# Rectangles, level and upright lines and single points only: no ellipse, arc, polygon or
# slanted line, which one Pillow does not paint as the next does.

def speck(x, y, seed=0):
    """0..99, the same for the same cell on any machine (generate_sendai_art.speck)."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n ^ (n >> 13)) * 1274126177 % 100 if n >= 0 else (-n ^ (-n >> 13)) * 1274126177 % 100


def oval(d, x0, y0, x1, y1, fill, outline=None, top=False, hi=None, dk=None):
    """The pixels of the ellipse in a box (its upper half only: `top`), by whole numbers;
    `hi` its upper-left rim, `dk` its lower-right third."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    inside = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)
              if (2 * x - x0 - x1) ** 2 * h * h + (2 * y - y0 - y1) ** 2 * w * w <= w * w * h * h
              and not (top and 2 * y > y0 + y1)}
    for x, y in sorted(inside):
        rim = any(n not in inside for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        u, v = (2 * x - x0 - x1) * 100 // w, (2 * y - y0 - y1) * 100 // h
        c = fill
        if dk is not None and u + 2 * v > 70:
            c = dk
        if hi is not None and u + 2 * v < -110:
            c = hi
        d.point((x, y), fill=outline if rim and outline is not None else c)
    return inside


def slant(d, x, y, n, fill, dx=1):
    """`n` points from (x, y) going up, one column across (dx) for every row."""
    for i in range(n):
        d.point((x + dx * i, y - i), fill=fill)


def sky(d, w, y0, y1, bands=SKY):
    """The day sky from row y0 down to y1 (the horizon): flat bands, the last the palest,
    each a little shallower than the one above it and joined to it by one dithered row."""
    n = len(bands)
    weights = [n - i * 0.6 for i in range(n)]
    total, y = sum(weights), float(y0)
    for i, (band, wt) in enumerate(zip(bands, weights)):
        nxt = y + (y1 - y0 + 1) * wt / total
        d.rectangle([0, round(y), w - 1, max(round(y), round(nxt) - 1)], fill=band)
        if i:
            for x in range(round(y) % 2, w, 2):
                d.point((x, round(y)), fill=bands[i - 1])
        y = nxt
    d.rectangle([0, round(y) - 1, w - 1, y1], fill=bands[-1])


def cloud(d, x, y, w, fill=WHITE, under=HAZE):
    """A flat-bottomed cloud `w` long with its foot on row y: lit on top, shaded underneath."""
    h = max(3, w // 6)
    d.rectangle([x, y - 1, x + w - 1, y], fill=under)
    for a, b, up in ((0.08, 0.92, 1), (0.2, 0.55, 2), (0.48, 0.84, 2), (0.3, 0.7, 3)):
        top = y - 1 - round(h * up / 3)
        d.rectangle([x + round(w * a), top, x + round(w * b), y - 2], fill=fill)
    for i in range(x + 2, x + w - 2, 2):                             # the underside, broken into the body
        d.point((i, y - 2), fill=under)


def water(d, rnd, w, y0, y1, far=SEA_FAR, near=SEA_DEEP, glints=0.012, x0=0):
    """Open water from the horizon (row y0, pale) down to row y1 (deep): bands, each joined to
    the next by one dithered row, and short glints of light that get longer and fewer as the
    water gets nearer."""
    bands, last = 9, None
    for i in range(bands):
        a, b = y0 + (y1 - y0 + 1) * (i / bands) ** 1.6, y0 + (y1 - y0 + 1) * ((i + 1) / bands) ** 1.6
        tone = tint(far, near, (i / (bands - 1)) ** 0.8, WATER)
        d.rectangle([x0, round(a), x0 + w - 1, max(round(a), round(b) - 1)], fill=tone)
        if last is not None and last != tone:
            for x in range(x0 + round(a) % 2, x0 + w, 2):
                d.point((x, round(a)), fill=last)
        last = tone
    for y in range(y0 + 1, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x0 + w):
            if rnd.random() < glints * (1 - 0.6 * t):
                d.line([x, y, x + 1 + round(t * 5), y], fill=tint(GLINT, far, 0.35 * (1 - t), WATER))


def block(d, dl, rnd, x, foot, w, h, wall, roof=3, pitch=(4, 4), pane=(2, 2), lit=0.45, haze=0.0, ink=True,
          glass=GLASS_DK, lamps=(LIT, LIT, LIT_HI, LIT_COOL)):
    """A building as the town's maps draw one: its front `w` x `h` standing on row
    `foot`, its flat roof seen from above, `roof` rows deep, over that. Windows every
    `pitch`, each `pane` big: dark glass with a glare; `lit` of them are also drawn on
    `dl`, the lights picture (None: no lights). `haze` fades it into the distance.
    Returns the row of its roof's top."""
    wall, glass, glare = tint(wall, HAZE, haze), tint(glass, HAZE, haze), tint(GLASS, HAZE, haze)
    hi, dk, edge = tint(wall, WHITE, 0.45), tint(wall, INK, 0.3), tint(INK, HAZE, haze)
    slate, slate_dk = tint(SLATE, HAZE, haze), tint(SLATE_DK, HAZE, haze)
    top = foot - h + 1
    # the roof: slate inside a coping the colour of the wall's lit edge
    d.rectangle([x, top - roof, x + w - 1, top - 1], fill=slate)
    d.line([x, top - roof, x + w - 1, top - roof], fill=hi)
    if roof >= 3:
        d.line([x, top - 1, x + w - 1, top - 1], fill=hi)
        d.line([x, top - roof, x, top - 1], fill=hi)
        d.line([x + w - 1, top - roof, x + w - 1, top - 1], fill=wall)
    if roof >= 5:                                                    # one you look down on: joints, shade, plant
        d.rectangle([x + 1, top - roof + 1, x + w - 2, top - roof + 1], fill=slate_dk)   # the far parapet's shade
        for jx in range(x + 9, x + w - 3, 9):
            d.line([jx, top - roof + 2, jx, top - 2], fill=slate_dk)
        for i, (px0, pw, ph) in enumerate(((x + 4, max(3, w // 6), max(2, roof // 4)), (x + w - 6 - w // 5, max(3, w // 5), max(2, roof // 3)))):
            py0 = top - roof + 3 + i * max(1, roof // 5)
            d.rectangle([px0 + 1, py0 + 1, px0 + pw, py0 + ph], fill=slate_dk)           # its shade, down and right
            d.rectangle([px0, py0, px0 + pw - 1, py0 + ph - 1], fill=tint(STEEL, HAZE, haze), outline=edge if ink else None)
            d.line([px0 + 1, py0 + 1, px0 + pw - 2, py0 + 1], fill=tint(STEEL_HI, HAZE, haze))
    # the front: lit along its top and its left, shaded down its right and towards the ground
    d.rectangle([x, top, x + w - 1, foot], fill=wall)
    d.line([x, top, x + w - 1, top], fill=dk)                        # the coping's shade
    d.line([x, top + 1, x, foot], fill=hi)
    d.line([x + w - 1, top, x + w - 1, foot], fill=dk)
    if h >= 12:                                                      # where it meets the ground: one dithered row
        for i in range(x + 1 + foot % 2, x + w - 1, 2):
            d.point((i, foot - 1), fill=dk)
        d.line([x + 1, foot, x + w - 2, foot], fill=dk)
    if ink:
        d.rectangle([x, top - roof, x + w - 1, foot], outline=edge)
    px, py = pitch
    pw, ph = pane
    cols = max(1, (w - 3) // px)
    left = x + (w - (cols * px - (px - pw))) // 2
    for wy in range(top + 2, foot - ph, py):
        for i in range(cols):
            wx = left + i * px
            d.rectangle([wx, wy, wx + pw - 1, wy + ph - 1], fill=glass)
            if pw >= 2 and ph >= 2:                                  # the glare, slanted
                slant(d, wx + max(0, pw - ph), wy + ph - 1, min(pw, ph), glare)
            if ph >= 5:
                d.line([wx, wy, wx + pw - 1, wy], fill=tint(INK, HAZE, haze))     # the head's shade
            if dl is not None and rnd.random() < lit:
                dl.rectangle([wx, wy, wx + pw - 1, wy + ph - 1], fill=rnd.choice(lamps))
    return top - roof


def tiled(d, x0, y0, x1, y1, ink=True):
    """A tiled roof seen from above: courses of the pack's terracotta, lit along the
    ridge at its top, shaded at the eave."""
    d.rectangle([x0, y0, x1, y1], fill=TILE)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x - x0 + 2 * (y - y0)) % 4 == 0:
                d.point((x, y), fill=TILE_DK)
    d.line([x0, y0 + 1, x1, y0 + 1], fill=TILE_HI)
    d.line([x0, y1 - 1, x1, y1 - 1], fill=TILE_DK)
    if ink:
        d.rectangle([x0, y0, x1, y1], outline=INK)


def tree(d, x, foot, r, ramp=LEAF, ink=True):
    """A tree with its trunk's foot on (x, foot), `r` the radius of its crown: ragged
    clumps of leaf lit from the upper left and going blue, then purple, underneath."""
    cy = foot - r - max(1, r // 3)
    if r >= 4:
        for row, inset in enumerate((2, 0, 0, 2)[:max(2, r // 3)]):  # its shade
            d.line([x - r + 1 + inset, foot - 1 + row, x + r - 1 - inset, foot - 1 + row], fill=SHADOW)
        t = max(0, r // 6)
        d.rectangle([x - t, cy, x + t, foot], fill=BARK)
    clumps = [(x, cy, r, r)] if r < 6 else [(x - r // 3, cy + r // 4, r * 3 // 4, r * 2 // 3), (x + r // 3, cy + r // 5, r * 3 // 4, r * 2 // 3),
                                           (x, cy - r // 4, r * 3 // 4, r * 3 // 4)]
    crown = {}
    for n, (cx, ccy, rx, ry) in enumerate(clumps):
        for yy in range(ccy - ry - 1, ccy + ry + 2):
            for xx in range(cx - rx - 1, cx + rx + 2):
                dx, dy = (xx - cx) * 1000 // rx, (yy - ccy) * 1000 // ry
                if dx * dx + dy * dy > 1000 * (820 + speck(xx // 2, yy // 2, n) * 3):
                    continue
                t = 500 + dy * 55 // 100 + dx * 30 // 100 + (speck(xx, yy // 2, n + 7) - 50) * 3
                crown[xx, yy] = ramp[max(0, min(len(ramp) - 1, t * len(ramp) // 1000))]
    for (xx, yy), c in sorted(crown.items()):
        rim = ink and any(n not in crown for n in ((xx + 1, yy), (xx - 1, yy), (xx, yy + 1), (xx, yy - 1)))
        d.point((xx, yy), fill=INK if rim else c)


def palm(d, x, foot, h):
    """A palm `h` tall: a leaning trunk and a star of fronds."""
    lean = 1 if h < 12 else 2
    for i in range(h + 1):
        d.point((x + lean * i // h, foot - i), fill=BARK)
    cx, cy = x + lean, foot - h
    for dx, dy, c in ((-1, -1, LEAF[3]), (-2, -1, LEAF[3]), (-3, 0, LEAF[3]), (-4, 1, LEAF[4]), (1, -1, LEAF[2]), (2, -1, LEAF[2]), (3, 0, LEAF[3]),
                      (4, 1, LEAF[4]), (0, -1, LEAF[2]), (0, -2, LEAF[1]), (-1, -3, LEAF[2]), (1, -3, LEAF[2]), (-2, 1, LEAF[4]), (2, 1, LEAF[4]),
                      (-1, 0, LEAF[3]), (1, 0, LEAF[3])):
        d.point((cx + dx, cy + dy), fill=c)
    d.point((cx, cy), fill=LEAF[1])


def lamp(d, dl, x, foot, h, glow=LIT_HI):
    """A street lamp `h` tall; on `dl` its head is lit: the pack's dim gold round a small core."""
    d.line([x, foot, x, foot - h], fill=STEEL_DK)
    d.rectangle([x - 1, foot - h - 1, x + 1, foot - h], fill=STEEL_HI, outline=None)
    if h >= 12:
        d.rectangle([x - 2, foot - h - 3, x + 2, foot - h], fill=STEEL_HI, outline=INK)
        d.point((x, foot), fill=INK)
    if dl is not None:
        r = 1 if h < 12 else 2
        dl.rectangle([x - r, foot - h - r - 1, x + r, foot - h], fill=LIT)
        dl.rectangle([x - r + 1, foot - h - r, x + r - 1, foot - h - 1], fill=glow)
        for dx, dy, a in ((0, -r - 2, 110), (0, 1, 150), (-r - 1, -1, 110), (r + 1, -1, 110), (0, 2, 90), (0, 3, 50)):
            dl.point((x + dx, foot - h + dy), fill=LIT + (a,))


def car(d, dl, x, y, w, body, east=True):
    """A car `w` long seen from above, its roof on row y; headlights (and tail lights) on `dl`."""
    h = max(3, w // 2)
    body = settle(body)
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=body, outline=INK)
    d.rectangle([x + w // 4, y + 1, x + w - 1 - w // 4, y + h - 2], fill=tint(body, WHITE, 0.45))
    d.line([x + w // 4, y + h - 2, x + w - 1 - w // 4, y + h - 2], fill=tint(body, INK, 0.3))
    glass_x = x + w - 1 - w // 4 if east else x + w // 4
    d.line([glass_x, y + 1, glass_x, y + h - 2], fill=GLASS_DK)
    d.point((glass_x, y + 1), fill=GLASS)
    if dl is not None:
        front, back = (x + w, x - 1) if east else (x - 1, x + w)
        for yy in (y + 1, y + h - 2):
            dl.point((front, yy), fill=LIT_HI)
            dl.point((front + (1 if east else -1), yy), fill=LIT + (120,))
            dl.point((back + (1 if east else -1), yy), fill=LIT_RED)


def person(d, x, foot, shirt, s=1):
    """Somebody standing on (x, foot), `s` px to the unit."""
    shirt = settle(shirt)
    d.rectangle([x, foot - 3 * s + 1, x + s, foot], fill=LEGS)
    d.rectangle([x - (s > 1), foot - 6 * s + 1, x + s + (s > 1), foot - 3 * s], fill=shirt)
    if s > 1:
        d.line([x + s + 1, foot - 6 * s + 1, x + s + 1, foot - 3 * s], fill=tint(shirt, INK, 0.3))
    d.rectangle([x, foot - 8 * s + 1, x + s, foot - 6 * s], fill=SKIN)
    d.line([x, foot - 8 * s + 1, x + s, foot - 8 * s + 1], fill=HAIR)
```
