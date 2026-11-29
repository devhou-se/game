# Design: the station with the clocks redrawn from pictures of Flinders Street Station (#483)

## Context

San Franbourne's station is one sprite, `sfb-clocks-station_0_0` (12x7 cells), drawn by `clocks_station()` in
`gamev2/tools/generate_sanfranbourne_art.py`. The owner: "conceptually, sure. but like, it's not accurate in
any real sense. maybe look at real pictures of flinders st".

Compared with the photos (in `/work/media`: `483-ref-entrance-2025.jpg`, `483-ref-corner-wing-tower.jpg`,
`483-ref-clock-tower.png`; today's sprite: `483-before-sprite.png`, `483-before-town.png`), today's sprite has
the right parts in the right places (a domed entrance in the middle, a range either side, a clock tower at the
east end) and almost none of the real building's features:

| | today | the real station |
|---|---|---|
| walls | all mustard, coursed like stone, thin maroon lines | **red brick** fields between yellow **render** piers, bands and window surrounds; the entrance pavilion all render, banded in horizontal channels |
| dome | small, on a flat-roofed box with a drum of square windows | huge (four fifths of the pavilion's width), ribbed copper, a round oculus on its front, a dark ornamented ring at its foot, a lantern and a flagpole |
| under the dome | nothing | a **triangular pediment with a small clock**, a little render cupola on the pier either side, then a row of five windows between dark stone columns |
| the arch | tall and narrow, maroon, a sunburst fanlight, three timber doors | **wide half-round arch** of render voussoirs; a fanlight of upright mullions; across its foot the name in gold on dark green, then the row of clocks over yellow plates; under that an **open, dark entrance** up a flight of steps |
| either side | the range starts at once | a brick bay with a big arched window in a render surround, a balustrade and a **small copper dome** behind it |
| range | two rows of arched windows, a slate roof | arched windows on top, square ones below, a **street verandah** over shopfronts, a parapet |
| clock tower | plain mustard shaft, pyramid roof, the dial under the eave | **red and yellow stripes**, the dial in a render stage, a belfry with an arched opening and corner turrets, a **dark dome** and a spire |

Outcome: the same key, size, anchor, doors and place on the map, redrawn so that somebody from Melbourne
recognises it. Only the PNG (and the world map picture) changes.

## Approach

Rewrite `clocks_station()` in place, in the house look the file already uses for this block (#322: sheet
colours, integer drawing, ink silhouette, light from the upper left, dark glass by `pane`, gold only unlit).

**Keep the composition, which is the photographers' view**: from the corner of Flinders and Swanston Streets
the domed entrance is in the middle, the Flinders Street range runs off to the right to the clock tower, and
a short range is on the left. So the footprint stays 12x7 and the entrance stays on cells (5,6) and (6,6):
`roomgen.FLINDERS_DOORS`, `generate_sanfranbourne.py`, `generate_flinders.py`, the interior, `config.json`,
`tiled/` and `devhouse.world` are not touched. (The true Flinders Street elevation has the dome at one end; it
would move the doors and the town's paving, and at 12 cells the dome would be a quarter of the size. Not chosen.)

**Colour: the yellow everybody knows**, not the pale stone of the 2018 repaint: the game calls it "the yellow
station", and the concourse inside (`generate_flinders_art.py`) is mustard render banded in maroon. Render is
the `T_MUSTARD` ramp, brick the `T_MAROON` ramp (base `aa4d31`, joints `904a37`, shadow `5b283b`).

Not prototyped. Coordinates below are half-size pixels (384x224 canvas, inclusive) and are starting points,
except those under "Must hold". The builder is done when the tests pass and it reads as the photos on a
contact sheet and in the room render.

### Palette (at most 24 colours; this is 23)

render `f3d890 e3c587 c6a663 a7843b 86624f` (lit face / base / joint and unlit gold / shade / under a cornice);
brick `aa4d31 904a37 5b283b`; copper `93c297 508582 4a6262 395050` (+ `b1dfdc` for a glint); granite, steps,
verandah, dials `fafcfd dae2e4 a4b0b5 848295 575f79`; glass `2c2d51 2a3151 4b6396`; the entrance's dark
`2a2636`; ink `0a1627`. One spare for the wings' slate (`5b6c79`). All are in the #322 test's `SHEET`.

### Layout

Symmetric about x = 191/192 except the tower. Kerb band y 214..221 across x 4..379 and `outline(im)` then
`cast(im, [(3, 223, 380, 223)])`, as now. Draw back to front: wings, tower, flank bays, big dome and ring,
pier cupolas, pediment, pavilion wall, arch, steps.

**Entrance pavilion, x 132..251**

| y | what |
|---|---|
| 0..7 | flagpole x 191..192 (`c6a663`, top point `f3d890`); a 6x4 flag to its east is optional |
| 8..21 | lantern x 185..198: copper, stepped cap, a dark opening, a flange row at its foot |
| 22..63 | **the dome**: half ellipse, centre x 191.5, rx 46, ry 42, by the existing `arc_w` row loop; about a dozen `395050` ribs converging on the top, lit `93c297` on the west third through `508582` to `4a6262` / `395050` on the east; an **oculus** at (192, 46): r 5 `395050` frame, r 3 dark glass with one glare point |
| 64..69 | the dome's ring, x 142..241: `395050`, a lit `508582` top row, a `93c297` stud every 4 px |
| 70..97 | **pediment**: apex (191/192, 72), base y 97 at x 132..251, stepped rows; raking cornice 3 rows thick, `f3d890` on the west slope, `e3c587` over an `a7843b` row on the east, dentil points under it; tympanum `e3c587`; **clock** at (191.5, 87): ring r 8 `c6a663`, dial r 5 `fafcfd`, four ink ticks and two ink hands. Behind its lower corners, on each pier (x 132..149, 234..251): a render block y 82..96 under a small render half-dome (r 7, top y 75) with a `c6a663` point on top |
| 98..103 | main cornice, x 94..289 (2 px prouder over the pavilion: 130..253): `f3d890` top row, `e3c587`, dentils, `a7843b` foot row; the row under it on everything is that thing's shade tone |
| 104..121 | the loggia, x 150..233: six columns 4 px wide (`575f79`, west pixel column `848295`, cap and base rows `a4b0b5`) and between them five windows `pane(d, x, 106, x + 11, 119, 7)`; render sill rows 120..121 |
| 122..127 | plain render frieze with one `c6a663` string row |
| 128..171 | **the arch**, springing at y 171: archivolt outer rx 40, ry 43 (crown y 128), opening rx 32, ry 35 (crown y 136); the archivolt render (`f3d890` west of the crown, `e3c587` east), voussoir joints in `c6a663` radiating from (192, 171) (`seg`, then repaint the opening), a keystone 6 px wide |
| 137..162 | fanlight inside the opening: dark glass by the existing point loop (`T_GLARE` where `(x + y) % 7 == 0`, `T_GLASS_LO` on the first row under the arch), upright `e3c587` mullions every 8 px (two px at the centre), one transom row at y 150. No sunburst |
| 163..170 | name band x 160..223: `395050`, top row `508582`, bottom row ink; **`FLINDERS ST`** in `c6a663`, 3x5 letters a pixel apart (43 px wide, centred, rows 164..168) |
| 171..181 | **the clocks**, x 160..223: rows 171..177 `395050` with the nine dials exactly as now (`cx = 165 + i * 6 + (i // 3) * 2`, `orb` r 2 `fafcfd`, ink centre, the hand at `((cx + 1, cy), (cx, cy - 1), (cx - 1, cy))[i % 3]`) at cy = 174; rows 178..180 a yellow plate 3 px wide under each dial (`f3d890` on `c6a663`); row 181 ink |
| 182..213 | **the entrance, open**: x 163..220 `2a2636`, its top two rows ink; no leaves, no glass. Two `2c2d51` posts and, in rows 208..213, two `575f79` step rows may show inside. Jambs x 158..162 and 221..225 in render, the east one's inner column shaded |
| 104..205 | the rest of the wall, piers included (x 132..149, 234..251): **banded render**, `e3c587` with a `c6a663` channel row every 6 rows and an `f3d890` row under each channel (horizontal lines only, no perpends: it is render, not stone); west edge column `f3d890`, east two columns `a7843b` |
| 206..213 | granite plinth under piers and jambs: `a4b0b5`, top row `dae2e4`, joints `848295`, foot `575f79` |
| 214..221 | two steps as now, x 154..229 and 150..233 |

**Flank bays, x 96..131 and 252..287** (mirror images; lit and shaded edges do not mirror)

- small copper dome behind the parapet: centre x 113.5 / 269.5, rx 15, base y 89, top y 74, five ribs,
  a `c6a663` finial to y 68;
- balustrade y 90..97: `f3d890` rail row, balusters as alternating `e3c587` / `a7843b` columns, a pedestal with
  a 2 px ball at each end;
- under the cornice: render quoins 4 px wide at both edges (banded as above), brick between
  (`courses(d, ..., MA[0], MA[1], ch=4, cw=8)`);
- y 108..142 a big arched window: render surround 3 px (`f3d890` west and top, `c6a663` east), keystone,
  `arch_pane` 14 wide inside, sill; y 144..149 render string band with its shadow row; y 153..176 a square
  window of three lights 4 px wide between render mullions, lintel and sill; y 178..183 band;
- y 184..205 banded render ground storey with an arched dark window (`arch_pane`, x 107..120 / 263..276): a
  window, not a doorway, since only the middle two cells are doors; plinth y 206..213.

**Ranges: west x 4..95, east x 288..329, a stub x 370..379 beyond the tower**

| y | what |
|---|---|
| 96..107 | the roof seen from above, as now: `5b6c79` with a rib every 6 px, a steel ridge cap, hipped at the west end |
| 108..113 | render parapet (`f3d890` top row), a 2 px ball over each pier |
| 114..118 | cornice and its shadow row |
| 119..147 | top storey: brick; one **arched** window a bay (`arch_pane` 12 wide, y 122..144) in a render surround with a sill |
| 148..152 | render string band |
| 153..175 | middle storey: brick; one square window a bay (`pane`, 12 wide, y 155..172), render lintel and sill |
| 176..189 | **the street verandah seen from above**: `a4b0b5` sheet, a `848295` rib every 4 px, `dae2e4` back row; fascia rows 187..189 `e3c587` / `c6a663` |
| 190..209 | shopfronts in its shade: `pane` 16 wide a bay, first row `T_GLASS_LO`, between render piers; a `575f79` riser under each |
| 210..213 | granite plinth |

Bays at pitch 22 with a 4 px banded render pier between (west piers at x 4, 26, 48, 70, 92; east at 288, 308,
326). The pavilion's shade on the east range and the tower's on the stub: three columns one tone down, as now.
The verandah stops at the flank bays and at the tower.

**Clock tower, x 330..369, centre 349.5**

| y | what |
|---|---|
| 2..9 | spire x 349..350, `c6a663`, a ball at its foot |
| 10..26 | **dark dome**: half ellipse rx 12, ry 15; `395050`, west third `4a6262`, east edge `2a2636`; flange row 26 at x 335..364 |
| 27..50 | belfry x 337..362: render, an arched opening x 346..353, y 31..45 in `2a2636`, a pilaster either side, cornice rows 27..28 |
| 46..57 | a small render half-dome (r 4) on a block at each corner, x 330..337 and 362..369 |
| 51..66 | balcony stage x 332..367: a small pediment, three dark windows y 58..64, a balustrade row |
| 67..71 | cornice x 328..371, lit top row, shadow foot row |
| 72..104 | clock stage in render; **the dial** by today's code moved to (349, 88): `orb` r 13 `a7843b`, r 12 ink, r 11 `fafcfd`, the `dae2e4` crescent, twelve ink ticks, two hands |
| 105..181 | **the stripes**: period 10, six rows brick (`aa4d31`, last row `904a37`) then four render (`f3d890` first row, then `e3c587`); west column lit, east three columns one tone down; four arched slits 3 px wide at y 110..117 (x 338, 345, 352, 359); one slit x 348..351, y 150..160 |
| 182..205 | banded render base with an arched `arch_pane` window x 343..356, y 186..205; plinth below |

### Must hold (the new test pins these)

1. Canvas `canvas(12, 7)`; every drawn pixel in x 4..379, y 0..221; `outline` then the same `cast` row. A run
   leaves `config.json` byte-identical.
2. The entrance is open on both door cells: in x 166..217, y 186..205 at least 80% of pixels are
   `2a2636` / `0a1627` / `2c2d51` / `2a3151` and none is `4b6396`.
3. Nine dials with today's hands, so the board inside (`flinders-in-clocks`, "the same order of hands") still
   copies them: some row in y 165..185 has exactly nine separate runs of `fafcfd` within x 158..225.
4. x 230..250, y 0..33 stays clear: the street lamp at `SanFranbourne` (20,39) stands behind the station there.
5. Brick and render both: brick (`aa4d31 904a37 5b283b`) at least 8% of the opaque pixels, render
   (`f3d890 e3c587 c6a663 a7843b`) at least 25%, no colour over half.
6. The dome: on row y 56 the opaque run through x 192 is at least 76 px wide and at least 80% copper
   (`b1dfdc 93c297 508582 4a6262 395050`).
7. The tower: down column x 343, y 106..180, the colour changes between the brick and the render family at
   least 10 times; x 343..355, y 82..94 holds at least 60 `fafcfd` pixels.
8. The name: at least 60 `c6a663` pixels in x 162..221, y 163..170.
9. The #322 test's rules unchanged, thresholds included: sheet colours, alpha 255 except `2a3151` at 90, at
   most 24 colours, `2c2d51` >= 20000 and `4b6396` >= 3000 (full-size counts; the layout above has about
   30000 and 5000), some `c6a663`.

If the art has to move off a pinned coordinate, move the pin with it in the same commit; do not drop a pin.

## Changes

- `gamev2/tools/generate_sanfranbourne_art.py`
  - `clocks_station()` rewritten as above. Reuse `R`, `seg`, `arc_w`, `orb`, `cast`, `courses`, `arch_pane`,
    `pane`, `outline`, the `T_` ramps. Delete `band` if nothing else uses it (only the station does today).
  - New, beside `courses`: `render(d, x0, y0, x1, y1, ch=6)` (the banded render: base, channel row every
    `ch`, lit row under it) and `tiny(d, x, y, word, fill)` with a 3x5 `TINY` table for `F L I N D E R S T`
    (the way `generate_devhouse_art.letters` does it; do not import that tool). Suggested glyphs, rows top to
    bottom: F `111 100 110 100 100`, L `100 100 100 100 111`, I `111 010 010 010 111`, N `110 101 101 101 101`,
    D `110 101 101 101 110`, E `111 100 110 100 111`, R `110 101 110 101 101`, S `111 100 111 001 111`,
    T `111 010 010 010 010`.
  - Docstring: the `sfb-clocks-station_0_0` line becomes "Flinders Street Station from its corner: the copper
    dome over the arch and the clocks, red brick and yellow render, the striped clock tower (#483)".
  - `SPRITES`, `main()`, every other builder: untouched. No other PNG may change.
- `gamev2/assets/sprites/sfb-clocks-station_0_0.png`: regenerated (768x448 as before).
- `gamev2/assets/map/world-map.png` (and `world-map.json` only if it changes): `python3 tools/make_worldmap.py --pil`.
- `gamev2/tools/tests/airports.test.js`: a new test after the #322 one, "the station with the clocks is drawn
  as Flinders Street Station: brick and render, the dome over the open arch, nine dials, the striped tower
  (#483)", holding Must hold 2 to 8. It decodes the PNG with `tools/png.js` as the #322 test does and reads
  half-size pixel (x, y) at full-size (2x, 2y). The #322 test is not edited.
- Docs: `gamev2/docs/landmarks-and-towns.md`, the two sentences that describe the building (the San
  Franbourne paragraph near "the yellow **station with the clocks**" and "What the station is on the map"):
  say what it now shows (Flinders Street Station seen from its corner, yellow render and red brick, the dome,
  the name and the nine clocks over an open arch, the striped tower) and that the art keeps the lamp box
  clear and the nine dials the interior copies.

Not changed: `roomgen.py`, `generate_sanfranbourne.py`, `generate_flinders.py`, `generate_flinders_art.py`,
`Interactions.js` (the bump line and its footprint), `config.json`, `tiled/`, `devhouse.world`,
`tools/browser/regress.js` (its `station-concourse` check goes by cells, not pixels).

## Data and interfaces

None. Same sprite key, size, anchor (`32 / width`, `32 / height`), collision block (`rg.block(12, 7, 2)`: the
top two rows are still walked behind), door cells and transporters. `git diff --stat` must show nothing under
`config.json`, `tiled/` or `devhouse.world`. Rooms touched: none (San Franbourne's picture changes, its map
does not).

## Tests

From `gamev2/`:

1. Build: `python3 tools/generate_sanfranbourne_art.py`, then `git status` (only the station's PNG),
   `python3 tools/make_worldmap.py --pil`.
2. Look, each time the builder changes: `python3 tools/house_look.py --sheet /tmp/s.png --scale 2
   assets/sprites/sfb-clocks-station_0_0.png assets/sprites/sfb-lady-a_0_0.png assets/sprites/sfb-bridge-tower_0_0.png`
   beside the three reference photos, and `node tools/play.js render SanFranbourne /tmp/sfb.png` cropped to
   cells 8..30 x 34..49 (the lamp behind the dome, the kerb, the neighbours).
3. While working: `node tools/test_game.js airports flinders`.
4. Once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
   `node tools/play.js check`, `python3 tools/check_generators.py` (must not report a stale world map or a
   changed `config.json`), `python3 tools/sync_cities.py --check`.
5. Browser, as a player: `node tools/browser/regress.js` (`REGRESS_TIME_SCALE=3` in the container;
   `tools/browser/README.md`). Then with `node tools/browser/serve.js start` and a script on `./browser`
   (place the player as `regress.js`' `station-concourse` check does): screenshots of the station from the
   street on desktop and on a phone size, by day and with `?tod=night`; walk north into each door cell
   (`SanFranbourne` 18,45 and 19,45) and back out; bump the wall beside the door for the line; walk along row
   40 behind the dome and see the station fade and return. `node tools/browser/serve.js stop` afterwards.
   Save before / after pictures of the sprite and of the street to `/work/media/`.

## Risks and open questions

- **Colour budget**: 23 of 24 colours are spoken for; an extra tone (a flag, slate) must replace one. The
  test fails at 25.
- **Small things at 2x**: the 3x5 name (6x10 screen pixels a letter) and the pediment clock are at the limit
  of legible. If the name reads as noise in the browser, keep the gold band and widen the letter gap before
  dropping letters; `FLINDERS STREET STATION` in full does not fit the arch (91 px against 64).
- **Proportions are bent on purpose**: the entrance is one cell tall so a player fits through it, which makes
  the arch taller against the pavilion than the real one; the tower stands closer and shorter than it is.
- **House look against a front elevation**: the dome, pediment and tower cap are drawn in elevation (as the
  dome is today, and Kanazawa's station dome); only the ranges' roof and the verandah are seen from above.
- **More art in the walked-behind rows** (dome x 146..237 against 158..226 today): a player on row 39 or 40
  behind it is covered sooner; `Occlusion` fades the whole sprite as it does now. Check it in the browser.
- **The owner may prefer the repainted pale stone** to mustard. It would be a swap of the render ramp to
  `T_CREAM` tones and would part company with the mustard concourse inside; not done unless asked.
- `check_distinct.py` already fails on master for San Franbourne (#512, open); this change places no tile and
  does not affect it.

Reference photos (Wikimedia Commons): `File:20250319-Q1011600.jpg`, `File:Flinders_Station_and_trams.jpg`,
`File:Flinders_Street_railway_station_from_Fleet_Rooftop_Bar.jpg` (cropped to the tower),
`File:Flinders_Street_Station_Melbourne_March_2021_with_trams.jpg`.
