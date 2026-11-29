# 426: Osaka's Dotonbori sprites in the house look (part 2 of 4 of #296)

All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the tool's half-size pixels
(32 a cell), y from the top, boxes inclusive. Written against `origin/master` at `a4081fc8`.

## Context

`tools/generate_osaka_art.py` draws Osaka's fronts and props in the old look: 6 to 50 colours a sprite that no
GuttyKreum sheet has, lit yellow windows and doorways (`f6dc8c` / `f2c66a`), flat walls with no roof,
hand-set 5x7 letters scaled 2 and 3 times, Pillow ellipses, polygons, arcs and float `sin` curves. This
ticket redraws its Dotonbori pieces in place in the house look ("House look: GuttyKreum" in
`docs/generators-and-checks.md`, helpers in `tools/house_look.py`).

In scope, 22 sprites (`assets/sprites/<key>_0_0.png`), in the order to draw them:

| | Keys (`osaka-…`) | Builders |
|---|---|---|
| Placed in room `Osaka` (the only room that places any) | `crab-restaurant` 4x5, `okonomiyaki-front` 3x4, `gyoza-izakaya` 4x5, `dragon-ramen` 4x5, `boat-pier` 3x3, `neon-lanterns` 1x3, `canal-rail` and `canal-rail-post` 1x1, `queue-rope` 1x1, `menu-board` 1x1, `fugu-sign` 2x2, `fugu-lantern` 2x3, `gacha-row` 2x2, `gacha-single` 1x2 | `crab_restaurant` (`mech_crab`), `okonomiyaki_front`, `gyoza_izakaya` (`gyoza`), `dragon_ramen` (`scales`, `dragon_head`, `claw`), `boat_pier`, `neon_pole`, `canal_rail`, `queue_rope`, `menu_board`, `fugu_sign` / `fugu_lantern` (`fugu`), `gacha_row` / `gacha_single` (`gacha_machine`) |
| Drawn, in no room (seen only in the tool's `--scenes`) | `takoyaki-stand` 4x4, `sprinter-billboard` 6x6, `sign-tower-a` 3x7, `sign-tower-b` 4x6, `boat-landing` 3x2, `river-boat` 4x2, `quay-wall` and `quay-wall-drain` 1x1 | `takoyaki_stand` (`octopus`), `sprinter_billboard` (`shoe`, `hand`, `hurdler`), `sign_tower` (`blade`, `TOWERS`), `boat_landing`, `river_boat`, `quay_wall` |

That is every `PIECES` row whose district is `DB`, `osaka-menu-board` (district `any`, drawn in the Dotonbori
section), and the two pairs the ticket names from the Shinsekai sections: the fugu sign and the gacha row.
Each of those shares its drawing function with a sibling (`fugu()`, `gacha_machine()`), so the fugu lantern
and the single gacha machine are redrawn here too.

Not in scope: every other builder of the file. #427 has the Shinsekai fronts, `osaka-lucky-idol`,
`osaka-shinsekai-lanterns`, `osaka-beer-crates`, the two station-front pieces and the ground families
(`osaka-boardwalk-autotile`, `osaka-retro-paving-autotile`); #428 has `osaka-tsutenkaku`; #300 has
`osaka-shinsekai-arch` and `wheel-boarding`. Pack art is not touched.

Facts the design rests on:

- **`lit` goes into `config.json`.** `main()` registers the placed keys through `art_register.register`,
  which writes each sprite's `PIECES` `lit` list as `spriteMetadata.<key>.glow`. "No config change" therefore
  means `lit` is not edited, and every lit thing must stay under its glow spot. The night read comes from
  those spots (`Glows.js`), not from yellow pixels.
- `game.lookUp.sprites` has no key of these 22 (`LOOK_UP` is `osaka-tsutenkaku` only).
- `check_generators.py` reruns this tool (`ART_TOOLS`) and `kansai.test.js`' #411 test reruns it on a copy of
  the committed sprites: the committed PNGs must be exactly what the tool draws. `save_png` already leaves
  an unchanged PNG alone, and a run on `master` changes nothing.
- `play.js render` has no night. Night is seen in the tool's `--scenes DIR` pictures
  (`osaka_art_dotonbori_night.png`, which lights the `lit` spots and shows the unplaced pieces too) and in
  the browser with `?tod=night`.
- The helpers at the top of the file (`bar`, `ball`, `tube`, `bulbs`, `board`, `stripes`, `lit_window`,
  `facade_tile`, `pent_roof`, `steam`, `chochin`, `person`), the "second pass" ones (`walker`, `doorway`,
  `outline_hull`, `burst`), `skewer`, `text` / `kana`, Sapporo's `glass_door` / `star` and the old colour
  constants are also called by #427's and #428's builders.
- Before pictures are with the ticket's media: `426-before-sprites.png` (the 22),
  `426-before-dotonbori-scene-day.png` and `426-before-dotonbori-scene-night.png` (the tool's scene).

## Approach

Keep each sprite's composition and redraw what fills it, as #366 did for Susukino and #354 for Fukuoka's
night shops: the mascot, every board, window, door, lantern and lamp stay in the boxes the builder has now
(a few pixels of give), so the cells, doors and glow spots still fit; the rendering changes to the recipe.
New drawing code is section-local (constants `DT_…`, helpers `dt_…`), because the old helpers still serve
the other tickets' builders.

Rules for all 22:

1. **`PIECES` data is frozen.** Key, builder name, size, district, `door`, `solid`, `walk`, `lit`, `layer`
   stay byte for byte; only the description strings are rewritten to say what is drawn now.
2. **Colours**: only GuttyKreum colours, taken from `hl.RAMPS` (`hl.tone` / `hl.material`), plus glass
   `2c2d51` / glare `4b6396` / shaded head `2a3151` (Sendai's `pane`), wood `3f210f 5a3827 71412a 86624f
   aa775f bb8971`, slate `2e4040 444f5e 5b6c79 698592`. No `ffffff`, no `000000`, none of the lit yellows
   `f6dc8c f2c66a f9c22e`. Alpha is 0 or 255 (steam is opaque, stepped puffs `dae2e4` over `a4b0b5`).
3. **Shapes**: rectangles, points, pixel access, `hl.pixmap` / `hl.stamp`, `hl.text`; integer coordinates.
   No `ImageDraw` `line`, `polygon`, `ellipse`, `arc`, `pieslice`, no `math.sin` / `cos` / `hypot` /
   `radians`. Slanted strokes are `generate_hokkaido.seg` (Bresenham) with a square brush; round things are
   `generate_sendai_art.oval`; a sag or a wave is a small table of row offsets.
4. **Light from the upper left, no flat face.** A wall is courses, boards or tile; a board's face is
   `hl.scanlines`; a lip (coping, fascia, board, awning, counter) casts one row of shade. A mascot is built
   from parts, each drawn in one colour on a scratch canvas, lit with `generate_sendai_art.modelled(im, box,
   base, hi, lo, dk)` and stamped back to front; lines inside it are its ramp's darkest tone. If a part
   will not read that way, hand-set it with `hl.pixmap`; never go back to Pillow curves.
5. **Roofs** are seen from above, in the walk-behind rows above the wall: `roof_plan` (flat, slate in a
   steel coping), `kawara` (the pack's tile) or a ribbed sheet. The mascot stands on the roof and shades it.
6. **Windows** are dark glass with a slanted glare (`pane`), behind `bars` where there was a lattice. Nothing
   is lit yellow by day. People behind glass become `191c2a` head-and-shoulder silhouettes or go; a cook at
   an open hatch (takoyaki, the ramen kitchen) stays, in front of a dark interior (`2a2636` / `191c2a`), as
   `sendai-gyutan` has one.
7. **Doors** stay in their door cell: `lattice_doors` or two `pane` leaves, a `noren_h` over the upper third
   in the old noren's colour family, a stone step. No lit room behind.
8. **Lamps** are `c6a663` with an `f3d890` core of a pixel or two: lamp heads, the strip over a hatch or
   window that a warm glow spot sits on, lantern hoops, a board's bulbs (every 6px, the two golds by turns).
   `f3d890` stays under 3% of a sprite.
9. **Neon** (the billboard, the towers' roof signs and blades, the pole): a tube is a ramp's light tone
   inside its own dark tone, drawn halo first (Fukuoka's `neon` idiom): pink `ff9b92` in `83374f`, blue
   `7db9fa` in `314b8e`, green `93c297` in `395050`, orange `f6a583` in `904a37`, red `e78d7b` in `8a3a22`.
   Gold is never a tube. A neon board is a steel housing (lip `dae2e4`, left `a4b0b5`, right and foot
   `575f79`, corners left to the outline) round a face in scanlines of `191c2a` / `2a2636`. A light box is
   unlit by day: its face the tube's dark tone, its glyph the light one.
10. **Lettering** is `hl.text` (PixelMplus12 at 12px, 1-bit), never scaled: lighter than its ground with a
    (+1, +1) shadow in the ground's dark tone, or darker with none. A name board may be set one glyph at a
    time on a wide pitch and stamped at x and x + 1 for a 2px stroke (Susukino's `spaced`). Half-width
    capitals are 9px high, kana 11, kanji 12; a vertical glyph is up to 11px wide. Every word stays generic
    or invented, and the mascots stay the invented ones the manifest notes describe.
11. **Ink**: `outline(im)` last, as now (`0a1627`), on every standing piece. The ground pieces keep what they
    have (`quay_wall` none, `boat_landing` its outline), and `canal_rail` still draws its wire and bulb
    string after the outline so they stay a pixel thick.
12. **Colour counts**: at most 16 for the rails, quay walls, rope, menu board, neon pole and single gacha;
    24 for the two fugu, the gacha row, the landing, the boat and the pier; 32 for the four mascot fronts
    and the takoyaki stand; 40 for the billboard and the two towers. No colour on half of a sprite's
    opaque pixels.

What each becomes (what is not mentioned keeps its place and is redrawn by the rules):

| Sprite | Picture |
|---|---|
| `crab-restaurant` | A flat roof seen from above (`roof_plan`, about y40-58) with the crab on it and its shadow. Wall of cream glazed tile in courses. The crab in the red ramp: shell, eight legs and two raised claws as lit parts, steel discs at the joints, `c6a663` rivets, white eyes on stalks. The wave board a painted board: blue scanlines, a crest row of `7db9fa` / `bbe9ff`, カニ and SEAFOOD in `fafcfd`. Three `pane` windows behind `bars`, two white `lantern_h`. The awning seen from above, red and cream stripes, a scalloped valance and its shade. An indigo noren over lattice doors in cell `[1, 4]`. The tank: `425faa` water under a `7db9fa` line, three small crabs. A cream menu case. |
| `okonomiyaki-front` | A copper roof strip seen from above (ribbed, orange ramp, `6c8e7f` verdigris specks, about y34-44). On it the iron plate (`47485d` / `2a2636`, a `575f79` rim), the pancake in the orange ramp under brown sauce, a cream lattice of mayonnaise and `6c8e7f` flecks, two steel turners with wooden handles, steam. Charred upright boards. A green painted board, OKONOMI in `e4cecc`. Cream plaques, one red. The hood a copper sheet pent seen from above. Two `pane` windows with a `c6a663` strip at the head (silhouettes or nobody), a green noren over lattice doors in `[1, 3]`. |
| `gyoza-izakaya` | The main roof a `kawara` band (about y38-53) under the plate. Plate `fafcfd` / `dae2e4` / `a4b0b5` with a `425faa` rim line; dumplings in the cream ramp, browned bases in the orange ramp, pleats `be9e8c`; red chopsticks by `seg`; steam. Cream plaster in trowel courses between dark posts, three `pane` windows behind `bars`. The board red scanlines, ＧＹＯＺＡ in `fafcfd`, between two white `lantern_h`. The lower pent a `kawara` band. Dark boards below, an indigo noren over lattice doors in `[1, 4]`, a `pane` window behind `bars` with `bottles`, a chalk menu. |
| `dragon-ramen` | A red tile roof strip seen from above (`roof_tile` with a red tone list, as Fukuoka's mentaiko shop; about y34-46), the tail's and the coil's jagged holes broken in the roof. Red lacquer boards. The board a gold-ramp face (`c6a663` / `a7843b` scanlines), ラーメン and RAMEN in `8a3a22` on its west half, the head's hole in its east half. Dragon: body in the blue ramp, belly in the gold ramp, mane, fins and beard pink, horns cream, `f3d890` eyes with an ink slit, white teeth, a red mouth, scales as short `314b8e` marks on a 4px lattice. Red `lantern_h`. A steel ticket machine with a small `pane`. A red noren over lattice doors in `[1, 4]`. The kitchen hatch open on a dark interior: the cook, a steel pot, bowls on the pass, a `c6a663` strip along its head. |
| `boat-pier` | The roof a ribbed sheet seen from above in the gold ramp (`c6a663`, `a7843b` ribs, one lit row). BOAT spaced in `fafcfd` on a blue painted board with bulbs. Cream boards. The ticket window a `pane` with a silhouette, a `c6a663` strip at its head, a steel sill. A gold ring porthole with glass and glare, a red and white lifebuoy, the blue skirt with a wave row from a table. Gate posts in gold and `191c2a` bands with `c6a663` lamp heads, a green way-down board, pennants by rows. |
| `neon-lanterns` | A steel pole lit on its left, a `c6a663` lamp head. Five light boxes, unlit by day, one glyph each: 酒 pink, 大 orange, タ blue, コ green, ヤ red; the boxes grow to hold a 12px glyph. |
| `canal-rail`, `-post` | Two steel rails (lit top row, dark foot row) and a stanchion; the post a steel standard with a `c6a663` head. Wire `575f79`; bulbs 2x2 in the four tube light tones and `c6a663` by turns. The rails, wire and string meet at both cell edges, span to span and span to post. |
| `queue-rope` | Posts in the gold ramp (`f3d890` one pixel on the ball), `86624f` bases, a red rope sagging by a table, meeting the next tile. |
| `menu-board` | An A-frame in wood, lit left; a `191c2a` slate, a `c6a663` header, cream lines, a red mark. |
| `fugu-sign`, `fugu-lantern` | One `fugu()`: body rows by `oval`; belly in the cream ramp, lit upper left, one dithered row to the shade; the back brown (`aa775f` / `86624f`) with `5a3827` spots; paper ribs; 2px spikes; fins; white eyes, red lips, a red tassel; `c6a663` hoops top and bottom. The lantern's post in wood on a stone foot; the sign's bracket in iron (`47485d` / `575f79`). |
| `gacha-row`, `gacha-single` | One `gacha_machine()`: a body in one ramp tone lit on its left, its capsule window dark glass with a glare and 2x2 capsules, a cream card, a steel knob, a `191c2a` chute. Four body colours a row, shifted on the lower row. GACHA in `fafcfd` on a red painted board; the single keeps its gold strip and red star (`hl.pixmap`). A stone base. |
| `takoyaki-stand` | The awning seen from above, red and cream. The octopus in the pink ramp, a white headband with a red dot, a takoyaki on a pick, steam. タコヤキ spaced on a red painted board. The hatch open on a dark interior: the cook, a `c6a663` strip at its head, a steel griddle with rows of takoyaki in the orange ramp, paper boats. Plank front with paper banners. The rope as `queue-rope`. |
| `sprinter-billboard` | The board a neon board with bulbs: a dusk sky in bands of two neighbouring tones each (night, then purple, then pink ramp toward the horizon), one dithered row between bands; a `191c2a` skyline with a few `c6a663` dots; track lanes as pink tubes, speed lines as blue tubes; the hurdler in the same pose, parts lit (skin `f6a583` with `ffe2e0` / `ce6a42` / `904a37`, a green-ramp singlet, gold-ramp shorts, white shoes, `191c2a` hair, a pink headband); NANIWA a blue tube, ＤＡＳＨ！ an orange tube with a 2px stroke. A steel truss gantry by `seg`, floodlights with `c6a663` lamps, its feet on a flat roof strip. The diner in dark tile courses (`2a2636` / `47485d`): NANIWA DINER in `f6a583` on a dark band, `pane` windows with silhouettes and a `c6a663` strip, two `pane` door leaves in `[2, 5]`. |
| `sign-tower-a`, `-b` | The roof sign a neon board on a flat roof strip seen from above (y19-26): MINAMI a pink tube, NAMBA an orange tube between two tube stars. Wall in tile courses: A in the steel ramp, B in the green ramp. Each floor a painted fascia (scanlines, its name in half-width capitals) over a `pane` band with a 1px tube of the floor's colour under its head and `191c2a` figures; slat blinds on every third floor. Blades are light boxes with vertical glyphs; they may widen to 13px with the wall inset to x 15. A dark tenants' board, two `pane` door leaves in the door cell, a `pane` shop window with two shelves of goods. |
| `boat-landing` | The same plan: a steel gangway with cleat rows, lit at the quay; grey planks with a lit top row, a gold and `191c2a` edge, `2a2636` tyre fenders, modelled bollards, a cream line. Its shade on the water `314b8e`, ripples `7db9fa` (the canal is `425faa`). |
| `river-boat` | Hull in the gold ramp (sheer line from a table), a `314b8e` waterline, NANIWA MARU in `172459`; a cream canopy with a red stripe, small lanterns, red benches, passengers, a cream wheelhouse with a `pane`, a red flag; shade and ripples as the landing. |
| `quay-wall`, `-drain` | A light stone coping (`dae2e4` over `a4b0b5`, `848295` foot), three courses of `848295` / `575f79` blocks with `47485d` joints and a lit top row each, the lowest darker; weed in `6c8e7f` / `506b6b` / `395050` by `h3`; shade `314b8e`, ripples `7db9fa`; the lowest strip clear as now. The drain: a `191c2a` outfall with a steel lip, a `7db9fa` / `5a86de` trickle, an iron ring. |

## Changes

### `tools/generate_osaka_art.py`

- Imports, under the existing ones (all three modules are already loaded through `generate_kanazawa_art`):
  `import house_look as hl`; `from generate_hokkaido import seg`; `from generate_sendai_art import pane,
  roof_tile, oval, modelled`; `from generate_hokuriku_art import kawara, bars`; `from generate_kanazawa_art
  import roof_plan, lantern_h, noren_h, lattice_doors, stone_foot, bottles`.
- A block `# ---- the house look (#296): Dotonbori` above the `# Dotonbori` banner: the `DT_…` colours (from
  `hl.RAMPS` and rule 2) and the `dt_…` helpers the rules need and the imports do not give: the sign housing
  and board, the neon halo, `spaced`, bulbs, the mascot part (scratch canvas, `modelled`, stamp), a tapered
  limb by `seg`, opaque steam, tile courses, upright boards, a ribbed sheet roof, an awning seen from above,
  a door (rule 7). Model them on `fn_housing`, `neon`, `fn_tiles`, `fn_boards`, `fn_sheet_roof`, `fn_steam` in
  `generate_fukuoka_town_art.py` and `spaced` in `generate_sapporo_art.py`; do not import those tools.
- Rewrite the builders and their own helpers listed in Context, in the "Dotonbori" and "Dotonbori, redrawn"
  sections, and `fugu`, `fugu_lantern`, `fugu_sign`, `gacha_machine`, `gacha_row`, `gacha_single` where they
  stand. Function names and what they return stay (`PIECES` and its lambdas call them). `TOWERS` keeps its
  tenants; its colours become tube names and ramp tones.
- Do not edit or delete: `skewer`, the shared helpers and constants listed in Context, `P_IRON`, `P_HORN`
  (#427's builders read them), any Shinsekai, station, tower or ground builder, `PLACED`, `LOOK_UP`, `main`,
  `sheet`, `scenes`. The redrawn builders call none of the old helpers. `DEEP`, `RIP`, `GACHA` and the
  helpers only these builders call are this ticket's to rewrite.
- `PIECES`: the 22 descriptions. `manifest()`'s notes: the sign-word list and the door sentence, if a word or
  a door's look changed. Module docstring: say the Dotonbori pieces are in the house look, and correct any
  of its lines the redraw makes untrue (a lit floor per bar, lit from the left).

### `assets/sprites/`, `assets/map/`

Exactly the 22 PNGs change, at their sizes. Then `python3 tools/make_worldmap.py --pil` and commit
`assets/map/world-map.png` (and `.json` if it changes). `config.json`, `tiled/` and `devhouse.world` must
come out unchanged. Rooms touched: none (Osaka's art only).

### `tools/tests/osaka-dotonbori-art.test.js` (new)

Modelled on `kanazawa-art.test.js`' #307 tests (its `load`, `hex`, `sheets`). Tests are under Tests.

### `docs/generators-and-checks.md`

One paragraph in "House look: GuttyKreum", after the Fukuoka one: the 22 Dotonbori pieces of
`tools/generate_osaka_art.py` (#426, part of #296) are drawn in the look; roofs seen from above under the
mascots, dark glass, neon as tubes on dark boards, gold for lamps only, the night colour from the glow
spots; held by `tools/tests/osaka-dotonbori-art.test.js`.

## Data and interfaces

None. Sprite keys, sizes, anchors, `spriteMetadata` (with `glow`), `tileNames`, palette slots, prefabs,
colliders, door cells, `game.lookUp.sprites`, `Glows.js` and the landmark labels are unchanged. The tool
gains imports of `house_look` (its font path is relative to `gamev2/`, where the tool is already run) and
of names from three tools it already loads.

## Tests

New tests (names end `(#296)`), on the 22 committed PNGs:

1. Size is cells x 64, every 2x2 block is one colour, alpha is 0 or 255.
2. Every opaque colour is a colour of the sheets; none is `ffffff`, `000000`, `f6dc8c`, `f2c66a` or
   `f9c22e`; `f3d890` is on under 3% of the opaque pixels; colour counts within rule 12 (lower each ceiling
   to what is reached if it is well under); no colour on half the opaque pixels.
3. Ink: on the standing pieces other than the two rails, every opaque pixel with a clear 4-neighbour inside
   the canvas is `0a1627`.
4. Dark glass: the four mascot fronts, the takoyaki stand, the billboard, the two towers and the pier each have
   `2c2d51` and `4b6396`, with more `2c2d51` than `f3d890`; each door cell (`[1, 4]` crab, gyoza, dragon;
   `[1, 3]` okonomiyaki; `[2, 5]` billboard; `[1, 6]` tower A; `[1, 5]` tower B) holds `2c2d51`.
5. Neon is not gold: in the billboard's board rows (file y 6-246) and on the neon pole, at least two of
   `ff9b92`, `7db9fa`, `93c297`, `f6a583` are present and each outnumbers `f3d890`.
6. Joins: in `canal-rail`, `canal-rail-post` and `queue-rope` the same rows are opaque in the first and the
   last column, and the rail's are the post's.
7. Source: the tool's text from the `# Dotonbori` banner to `# Ground families` (less `def skewer(` to the
   next `def`), from `# Dotonbori, redrawn` to `# Shinsekai, redrawn`, and the six fugu and gacha functions,
   has no `.polygon(`, `.ellipse(`, `.arc(`, `.pieslice(`, `.chord(`, `.line(`, `math.sin`, `math.cos`,
   `math.hypot`, `math.radians`, and no call by whole name of `ball`, `tube`, `steam`, `chochin`, `person`,
   `doorway`, `lit_window`, `facade_tile`, `pent_roof`, `stripes`, `bulbs`, `board`, `burst`, `walker`,
   `glass_door`, `star`, `glyphs`, `text`, `kana`, `ctext`, `ckana` (`dt_steam(`, `hl.text(` do not count).

`lit`, sizes and doors need no new test: a changed `lit` or size changes `config.json`, which
`check_generators.py` reports, and `osaka.test.js`, `glows-trams.test.js` and `kansai.test.js` (#411) must
pass unchanged.

The implementer runs:

```bash
# before editing
python3 tools/generate_osaka_art.py --scenes /tmp/426-before
node tools/play.js render Osaka /tmp/426-before/osaka.png
# while drawing, per sprite
python3 tools/generate_osaka_art.py --scenes /tmp/426-after
python3 tools/house_look.py --sheet /tmp/426-sheet.png --scale 2 assets/sprites/osaka-<key>_0_0.png \
  assets/sprites/katamachi-izakaya_0_0.png assets/sprites/fukuoka-neon-bar_0_0.png assets/sprites/susukino-neon-corner_0_0.png
node tools/test_game.js dotonbori osaka kansai glows
# when done
node tools/play.js render Osaka /tmp/426-after/osaka.png
python3 tools/make_worldmap.py --pil
python3 tools/generate_osaka_art.py && git status --short   # a second run adds nothing; no config, tiled or world change
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # no DRIFT
python3 tools/sync_cities.py --check
node tools/browser/regress.js           # or say it was not run
```

- Look at before and after side by side: the Osaka render by day (north bank rows 12-19, Shinsekai rows
  33-41) and the tool's `osaka_art_dotonbori.png` / `_night.png` and `osaka_art_shinsekai.png` / `_night.png`.
  Compare the contact sheet with a crop of the pack kept outside the repository and outside `/work/media/`.
- In a browser (`node tools/browser/serve.js start`, a script on `tools/browser/browser.js`, `serve.js stop`
  after), `?notitle=1&nointro=1` by day and with `&tod=night`, at 1280x960 and 844x390, with the player at
  Osaka (15, 18), (24, 18), (16, 39) and (41, 39), taken before editing and after: every glow spot lies on a
  board, lamp, lantern, window or door; walk behind the pier's sign row, into the crab house and the ramen
  shop. Save before and after pairs to `/work/media/`.
- The summary says which sprites still read as flat, the colour count of each, what was not checked, and
  "rooms touched: none".
- One commit, `gamev2: <what changed> (#296)`: the tool, the 22 PNGs, the world map, the test, the docs.

## Risks and open questions

- **Split with #427.** This ticket takes `fugu()` and `gacha_machine()` and so all four of their sprites;
  #427 should leave them. If #427 has landed and already redrew them, keep its versions and drop them here
  (and from the test). Both tickets, and #428, edit this file in disjoint functions and all regenerate
  `world-map.png`: whoever lands later reruns the tool and `make_worldmap.py --pil`.
- **22 sprites is a lot for one run.** They are listed placed first, so anything that comes out weak is most
  likely an unplaced piece; name it in the summary instead of leaving a sprite half in the old look.
- **The mascots are the hard part** under rule 3 (the hurdler, the dragon, the crab's legs). `modelled` lights
  one colour at a time, so overlapping parts are lit on their own canvases and stamped; `hl.pixmap` is the
  fallback.
- **12px lettering is slighter** than the old scale-2 and scale-3 letters (DASH!, GYOZA, タコヤキ). Use the
  2px stroke; if a name still reads weak at night, say so; do not scale the font.
- **The street is darker at night**: lit windows and doorways were most of the old light. The spots stay,
  now on dark glass with a lamp strip, on boards and on lanterns. If a spot reads as light from nowhere,
  report it; moving a spot is a `config.json` change and outside this ticket.
- **Colour counts** of the fronts, the billboard and the towers are above the recipe's guide of 24, as
  Susukino's corner (47) and the pack's own Dotonbori store (46) are. Trim where it costs nothing.
- **The approved look (#278's comment) could not be read from here.** The look is taken from the ticket, the
  recipe and the merged redraws (Kanazawa's fronts, Fukuoka's night shops, Susukino).
- **Borrowed helpers** (`modelled`, `oval`, `pane`, `kawara`, Kanazawa's shopfront kit): a later change to one
  changes these PNGs and shows as DRIFT, the coupling the Kanazawa and Fukuoka tools already have.
- **Old helpers stay** until #427 and #428 stop calling them; whichever lands last can delete the unused ones.
- The eight unplaced sprites can only be judged in the tool's scenes.
