# 556: every castle keep is one room, the lookout up a stair you walk

All paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as `gamev2: ... (#556)`.
Written against `origin/master` at `aefd3b7d`. Line numbers are hints: find each place by the name given.

Read from the code. Run for facts only: `play.js render` of the six rooms and of a pagoda, and
`interiors.outline` on the planned cells (the boundaries below). Nothing was built. Pictures:
`/work/media/556-before-himeji-hall.png` and `556-before-himeji-lookout.png` (the two rooms today),
`556-reference-pagoda-fukuoka.png` (the design to follow).

## Context

The three keeps are two rooms each: a hall behind the street door and a lookout behind a transporter in the
hall's back wall, with a fade between them.

| Keep | Hall | Lookout (goes) | Builder today |
|---|---|---|---|
| Himeji | `ShopHimeji_13_7`, `Castle · Himeji` | `ShopHimeji_13_7Up`, `Lookout · Himeji` | `build_himeji_keep` |
| Okayama | `ShopOkayama_17_18`, `Castle · Okayama` | `ShopOkayama_17_18Up`, `Lookout · Okayama` | `build_okayama_keep` |
| Hikone | `ShopLakeBiwa_35_11`, `Hikone keep · Lake Biwa` | `LookoutLakeBiwa_35_11`, `Lookout · Lake Biwa` | `build_hikone_keep` |

The owner wants them built as the pagodas are (`tools/generate_pagodas.py`, #214): one logical room, the
upper floor drawn above the lower one, and a stair you walk up yourself. Outcome: each keep is one room with
its hall's key and name; the lookout's floor stands over the hall's back wall; you walk up the stair through
the floor and out of a hatch, with no fade; the three lookout rooms and their maps are gone.

Not in scope: Toyama's port tower, Tsutenkaku and Tokyo Tower (lifts, not keeps) keep their separate rooms.
No roof or eaves are drawn round the keep: it stays a floor floating in the void, as its rooms are today.

## Approach

**The pagoda's geometry on the keeps' own shell.** One `Interior` per keep, 20 x 18, whose shell floor is the
hall. Everything of the hall keeps its column and its layout; its rows move down by 6. Rows of the room:

| Rows | What | Layer / walk |
|---|---|---|
| 0-2 | void | |
| 3-4 | the lookout's wall: the window panes, and one plain bay | `Collidables` props, solid, in `it.view` |
| 5-7 | the lookout's boards (the hall's floor tile) | `Floor`, in `it.walk` |
| 8 | the lookout floor's cut edge, the hall's whole width | `Floor`, flat, not walked (outside the outline) |
| 9-10 | the hall's back wall, as today, the stair's column left out | `back_wall(..., 2, view=True)` |
| 11-15 | the hall's boards and stands, as today | the shell's floor |
| 16 | the mat at (9,16), out to the street | `doorway` + `lobby-mat` |
| 17 | void | |

The stair is ONE flat sprite, 1x3, on `Over Floor` at (stair column, 8): its cells (rows 8, 9, 10) join
`it.walk` and carry no collider, both wall rows included. The hatch is the existing `stair-down` sprite on
`Over Floor` on the lookout's last board row, (stair column, 7). This is the pagoda's stair and hatch exactly:
walking north from the hall's first board row you cross rows 10, 9, 8 and step onto the hatch. Beside the
stair the wall's colliders hold you on rows 9-10; on row 8 the room's `boundary` does (the edge row is not in
`walk` or `view`, so the outline has a notch either side of the stair, as a pagoda's has).

**The lookout is as wide as the hall** (it is one cell narrower today, flush east, which would read lopsided
stacked on the hall). The spare column takes the keep's plain `wall` piece (1x2, same height as a pane):

| Keep | Room columns | Stair col | Lookout wall, rows 3-4 | Hatch | Stair sprite at |
|---|---|---|---|---|---|
| Himeji | 5..13 | 8 | `window-1` x5, `window-2` x7, `wall` x9, `window-3` x10, `window-4` x12 | (8,7) | (8,8) |
| Okayama | 5..13 | 11 | the same columns | (11,7) | (11,8) |
| Hikone | 6..12 | 11 | `wall` x6, `window-1` x7, `window-2` x9, `window-3` x11 | (11,7) | (11,8) |

Himeji, as a picture (`.` boards, `e` edge, `S` stair, `H` hatch, `m` mat):

```
      x: 5  6  7  8  9 10 11 12 13
 3-4     W1 W1 W2 W2 w  W3 W3 W4 W4
 5       .  .  .  .  .  .  .  .  .
 6       .  .  .  .  .  .  .  .  .
 7       .  .  .  H  .  .  .  .  .
 8       e  e  e  S  e  e  e  e  e
 9-10    R  r  w  S  w  w  w  R  r
11       .  .  .  .  .  .  .  .  .
12       .  A  .  .  M  .  .  A  .
13-15    .  .  .  .  .  .  .  .  .
16                   m
```

**Light.** The room carries no light flag: lit at every hour, as the halls are today. The lookouts were
`daylight` (graded as the street); a room's grade is one camera-wide rectangle, so it is all or nothing, and
`daylight` is for "a room that is all window" (`DayNight.js`). The windows therefore show the day at night,
as a pagoda's top window does. See Risks.

**One builder.** The three builders are the same function with different tables; replace them with one
`build_keep` and a `KEEPS` table keyed by the keep's interior key, the one `SHOP_BUILDERS` and the `shop.type`
marker already use (`himeji-keep`, `okayama-keep`, `hikone-keep`), looked up with `shopfronts.interior(family)`.

**Art: one sprite redrawn and one added per keep, none retired.** `<keep>-in-stair-up` is redrawn 1x3 under
its own key (so its palette slot stays live); `<keep>-in-edge` is new. `stair-down`, the walls, the windows
and the stands are untouched.

## Changes

### `tools/generate_house_art.py` (Himeji, Okayama) and `tools/generate_lakebiwa_art.py` (Hikone)

Per keep (`himeji-keep-in-`, `okayama-keep-in-`, `biwa-keep-in-`), in that keep's existing look and tones
(house-look ramps, `TIMBER`, the ink; rectangles and pixels at half size, doubled; no `f3d890`):

- **`edge_0_0`**, new, 1x1, fills its cell, tiles sideways: the cut edge of the lookout's floor seen from the
  front. From the top: the lit lip of the boards, a timber joist band with joist ends, a shadow line at the
  foot where it meets the hall wall's head beam. At least three tones in bands, none over half the cell.
- **`stair-up_0_0`**, redrawn 1x3 (64x192 px), fills its cells, flat. Top cell: the `edge` tile with the
  stairwell cut through it on half-size columns 4..27 (dark, the top treads in it); outside those columns it
  is the `edge` tile pixel for pixel. Lower two cells: the keep's wall courses (`himeji_courses` /
  `keep_courses`) with the stair's posts as now and the steep stair running the WHOLE height, from the floor
  to the stairwell: treads every five rows, lit at the bottom, darker as they climb. No plaster or beam
  crosses the treads (today the top third of the sprite is wall: you would walk on plaster).
- Register both in each tool's `SPRITES` table and docstring list. Run the art tools before the room generator.

### `tools/generate_houses.py`

- Replace `HIMEJI_KEEP_TOP`, `KEEP_TOP`, `KUW`, `KUH`, `HIKONE_TOP` and the three builders with:
  - `KEEP_Y, KEEP_H = 11, 18` (the hall's first board row; the room's height), commented with the row table.
  - Per layout (`HIMEJI_KEEP`, `KEEP`, `HIKONE`, their `wall` / `floor` / `door` unchanged): `art` (the sprite
    prefix), `ground` (the floor key function: the `izakaya-in-floor-a/b` checker for Himeji and Okayama,
    `home-wood-floor_0_0` for Hikone), `walls`, `stands` (one shape for all three, `{ch: (key, w)}`: today
    `HIMEJI_KEEP_STANDS` and `HIKONE_STANDS` map to a bare key and `KEEP_STANDS` to `(key, w)`), `panes` (the lookout columns its panes start on, in
    floor columns: `(0, 2, 5, 7)`, `(0, 2, 5, 7)`, `(1, 3, 5)`; every other column takes `wall`), `flavour` and
    `wide` for `check_interior` (the hall's and the lookout's of today, joined: Himeji and Okayama
    `(wall-rack, window)` for both; Hikone `HIKONE_FLAVOUR + window`, wide `window` only).
  - `KEEPS = {'himeji-keep': HIMEJI_KEEP, 'okayama-keep': KEEP, 'hikone-keep': HIKONE}`, read in `build_keep` as
    `KEEPS[shopfronts.interior(family)]` (Hikone's front family is `biwa-hikone-keep`, its interior `hikone-keep`).
  - `build_keep(name, host, front, family, key=None)` returning `(room, arrive)`:
    `it = Interior(fw, 5, oy=KEEP_Y, w=ROOM_W, h=KEEP_H)` (ox centred: 5 or 6, as today); floor, `back_wall`
    and stands as the hall's builder does today, minus the `stair-up` prop and its `view` cell; then in floor
    rows: the lookout wall on row -8 (a prop per piece, `w` x 2, its cells added to `it.view`, as
    `back_wall(view=True)` does), boards on rows -6..-4 (`Floor`, added to `it.walk`), `edge` on row -3 on
    every column (`Floor`), `stair-up` on `Over Floor` at (stair, -3) with `it.walk |=` its three cells,
    `stair-down` on `Over Floor` at (stair, -4); then the street `doorway` and `lobby-mat` as today;
    `room = it.room(name, shopEnabled=False)`; `check_interior`.
  - Asserts kept from the old builders: the tables fit; the stair's column is free floor on every hall row and
    is not the door's column; the door's column is free on the last row; panes and plain bays fill the width;
    Hikone's stands stand on the hall's first row (its old `r == 0` assert, now for every keep that has it).
    (`Interior.room` already fails if the lookout cannot be reached from the mat.)
- `SHOP_BUILDERS`: `'himeji-keep'`, `'okayama-keep'`, `'hikone-keep'` -> `build_keep`.
- `apply()` is unchanged: its `above` branch still serves the port tower, and its stale sweep already deletes
  the three lookout rooms (they carry `shop.host` and are no longer built; `save_config` deletes their `.tmj`).
- Update the module docstring's three keep paragraphs, the layout comments and the `SHOP_TYPES` comments
  ("two rooms of its own") to the one-room design.

### Generated data (run, do not hand-edit)

```
python3 tools/generate_house_art.py && python3 tools/generate_lakebiwa_art.py
python3 tools/generate_houses.py --shops Himeji Okayama LakeBiwa --dry-run   # then without --dry-run
python3 tools/config_to_tiled.py ShopHimeji_13_7 ShopOkayama_17_18 ShopLakeBiwa_35_11 Himeji Okayama LakeBiwa
```

Expect: three rooms rebuilt 20x18; `removed` lines for `ShopHimeji_13_7Up`, `ShopOkayama_17_18Up`,
`LookoutLakeBiwa_35_11` and `deleted tiled/...` for their maps; the town doors' targets move from (9,9) to
(9,15) (so `Himeji`, `Okayama`, `LakeBiwa` change in `config.json` and `tiled/`, by that only); three palette
entries appended; `stair-up` metadata now `anchorY` 32/192.

### `src/`

No behaviour change. The bump rules (`Interactions.js`) match by sprite, not by room; nothing reads the lookout
keys. Only the two comment lines over the Okayama and Himeji rules there name `KEEP_TOP` and `HIMEJI_KEEP_TOP`,
which go: reword them to `generate_houses.py KEEP` / `HIMEJI_KEEP` (`build_keep`).

### Comments and docs

- `tools/roomgen.py` (comment near `SHOP_DOORS`, "a display floor and a lookout"), `tools/generate_himeji.py`,
  `generate_okayama.py`, `generate_lakebiwa.py` (docstring lines naming two rooms / the lookout).
- `docs/landmarks-and-towns.md`: the lines naming `ShopHimeji_13_7Up`, `ShopOkayama_17_18Up`,
  `LookoutLakeBiwa_35_11` and `Lookout · <town>` (Sealed landmarks list; Kansai's Himeji and Lake Biwa
  paragraphs; "Shop floors": the Okayama and Himeji paragraphs), and add a short "Keeps (#556)" paragraph
  there: the row table, the stair and hatch, the equal widths and the plain bay, no light flag, and the rule
  that a keep is one room.
- `docs/generators-and-checks.md`: the sprite counts and lists for the three keeps (`edge` added; `stair-up`
  is 1x3 and flat).

## Data and interfaces

- Rooms removed: `ShopHimeji_13_7Up`, `ShopOkayama_17_18Up`, `LookoutLakeBiwa_35_11` (config and `tiled/`).
- Rooms kept, same key, name and `shop` marker (`{host, door, doors, type}`): 20x18, one transporter (the mat
  (9,16) to the same street cell as today), flags `interior: true`, `shopEnabled: false`, nothing else.
- Boundaries (from `interiors.outline`):
  - Himeji `[[5,3],[14,3],[14,8],[9,8],[9,9],[14,9],[14,16],[10,16],[10,17],[9,17],[9,16],[5,16],[5,9],[8,9],[8,8],[5,8]]`
  - Okayama `[[5,3],[14,3],[14,8],[12,8],[12,9],[14,9],[14,16],[10,16],[10,17],[9,17],[9,16],[5,16],[5,9],[11,9],[11,8],[5,8]]`
  - Hikone `[[6,3],[13,3],[13,8],[12,8],[12,9],[13,9],[13,16],[10,16],[10,17],[9,17],[9,16],[6,16],[6,9],[11,9],[11,8],[6,8]]`
- Colliders: rows 3-4 on every room column; rows 9-10 on every column but the stair's; the stands' feet, six
  rows lower than today.
- New sprites: `himeji-keep-in-edge_0_0`, `okayama-keep-in-edge_0_0`, `biwa-keep-in-edge_0_0`.
  `tilePalette` is appended to only; no slot is retired.
- No save key, URL parameter, HUD kind or `game.lookUp` entry changes.

## Tests

Rewrite in `tools/tests/himeji-keep.test.js`, `okayama-keep.test.js`, `hikone-keep.test.js` (same structure in
each; rooms still found by their `shop` markers):

- No room has `shop.of` pointing at the keep; no room of the town is named `Lookout · ...`; the keep's builder
  row in `SHOP_BUILDERS` is `build_keep`.
- The room: 20x18, name, flags (no `daylight`, no `lanternLight`), the boundary above, exactly one
  transporter, the town's door transporters arriving on (9,15).
- Layers, cell by cell as the tests do today: `Collidables` (hall wall and stands six rows down; lookout wall
  per the table), `Over Floor` (`stair-up` at (stair,8), `stair-down` at (stair,7), `lobby-mat` at (9,16)),
  `Floor` (boards on rows 5-7 and 11-15 and the mat cell, `edge` on row 8), `Colliders` as above (Himeji and
  Okayama's checker keeps today's formula, `'ab'[(x - ox + y - 5) % 2]`: rows 5 and 11 have the same parity, and
  `y - 11` would go negative on the lookout, where JavaScript's `%` gives -1); `Tops` and
  `Other` empty; every tile is void, the floor tile, the mat or the keep's own prefix, and no other room uses
  that prefix.
- The walk (`worldWith`): in by each door cell to (9,15) and out by the mat, as today; a held `n` from the mat
  still stops at the model / palanquin / armour; from (stair,11) six steps `n` reach (stair,5) with every step
  `moved` and none `transported`, and the next `n` bumps the window's line; from (stair,5) ten steps `s`
  reach the hall's last row, (stair,15), none transported, and the next does not move; on
  (stair,8) and (stair,9) steps `e` and `w` do not move; the lookout's front edge holds you: from (stair-1,7)
  and (stair+1,7) a step `s` does not move, and from (stair,7) it moves to (stair,8); the hall's bumps of today, six rows lower;
  `world.lint(KEY).errors` is empty.
- The line rules test: unchanged but for dropping the lookout room.
- Art: the sprite list gains `edge` (1x1, opaque) and `stair-up` is 1x3 and opaque; replace "the stair joins
  the wall" with "the stair's top cell is `edge` outside the stairwell" (px columns 0..7 and 56..63 of rows
  0..63 equal); keep the palette, pixel-doubling and "the rack joins the wall" checks. Hikone's art is in
  `tools/tests/lakebiwa-art.test.js`: add `edge` to `ART`, make `stair-up` `[1, 3]`, take `stair-up` out of
  the head-beam join list and add the same edge check.

Also `tools/tests/interior-keys.test.js`: delete the `m.of && !m.door` branch (no `Shop...Up` room exists; one
appearing again should fail). Fix whatever else the full run shows (a count of sprites or rooms).

Run, from `gamev2/`: while working `node tools/test_game.js keep lakebiwa interior-keys kansai`; after the
map step `node tools/play.js lint ShopHimeji_13_7 ShopOkayama_17_18 ShopLakeBiwa_35_11 Himeji Okayama LakeBiwa`
and look at `node tools/play.js render <room> out.png` for each keep; once before committing
`node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `node tools/browser/regress.js`.

In the browser (`node tools/browser/serve.js start`, stop it after), for each keep, with real key presses, at
desktop size and at 390x844 and 844x390 with `?touch=1`: walk in from the street, up the stair with the key
held, along the windows (bump one: its line), back down with the key held, out by the mat. Look at
screenshots in the hall, on the stair's middle cell, on the hatch and at the windows: no fade on the stair,
the player never drawn under the wall or the edge, the camera following up and down, the HUD bar reading the
keep's name throughout, the edge and the plain bay meeting their neighbours without a seam. Save them to
`/work/media/`.

## Risks and open questions

- **Night.** With no light flag the lookout's windows show the day at every hour (they followed the street's
  hour before). The other choices are `daylight=True` in `build_keep`, which grades the hall as dark as the
  street at night with no lamp in it, or `lanternLight=True`, the pagoda's own flag, which dims the whole room
  at night (`DayNight.LANTERN_NIGHT`) but has no lamp in a keep to glow. Chosen: lit, as the halls are today.
  One word to flip if the owner prefers either.
- **Wider lookouts.** Each gains one column and a plain wall bay among its panes; Himeji's and Okayama's
  panorama is split by a post in the middle. The wall's head beam and the panes' differ by a pixel row or two
  (Okayama's skirting also differs from the panes' sill boards): look at the render, and if the bay reads as
  a seam, not a post, adjust the pane's beam rows in the art tool, not the layout.
- **Desktop view.** The room is 18 rows and the view 15: standing in the hall, the top 40px of the lookout's
  wall is under the HUD bar until you climb and the camera follows. Expected, as in a pagoda.
- **`Lookout · <town>` no longer shows on the HUD bar** in a keep; the whole room reads `Castle · Himeji`,
  `Castle · Okayama`, `Hikone keep · Lake Biwa`.
- **Map data is serial**: this rebuilds the three keep rooms and rewrites two door transporters in each of
  `Himeji`, `Okayama` and `LakeBiwa`. Name them in the summary.
- A town rebuild after this (`generate_himeji.py` and the others) keeps the doors as loaded
  (`keep_house_doors`), so the new arrival cell survives; `check_generators.py` confirms.

## Review

Design review, read against `master` at `8fa6c0d0`. Checked by reading the code: the row and column arithmetic
(the three outlines recomputed with `interiors.outline`: they match), `Interior.room`'s view and reach asserts,
`check_interior`'s fronts for windows over the hall's `oy`, `apply()`'s `above` branch and stale sweep
(`drop_stale` deletes the three lookouts, `save_config` their maps), the anchors (`pagoda-in-stair` is
`anchorY` 1/6, as planned for the 1x3 stair), the 64x64 player (nothing on the wall rows overlaps it on the
stair), `interior-keys.test.js` (98 marked rooms today, 96 after: still over its floor of 70), the
"nothing below the outline's foot" test (row 17 stays void) and every test and doc that names a lookout.
No save key holds a room, so no player can be stranded in a deleted lookout.

| # | Criticism | Fix | Adopted |
|---|---|---|---|
| 1 | "`src/`: no change" is not quite so: `Interactions.js` has comment lines naming `KEEP_TOP` and `HIMEJI_KEEP_TOP`, constants this deletes. | Reword those comments (no behaviour change). | Yes, in `src/`. |
| 2 | The walk test never checks the lookout's front edge: the boards on row 7 beside the hatch end at the boundary notch, and nothing asserts you cannot step off them onto the `edge` row. | Assert `s` from (stair±1,7) does not move, and from (stair,7) it does. | Yes, in Tests. |
| 3 | The three stands tables differ in shape (`HIMEJI_KEEP_STANDS` / `HIKONE_STANDS` bare keys, `KEEP_STANDS` `(key, w)`), so "one builder over a table" does not fall out as written. | Normalise all three to `(key, w)`. | Yes, in Changes. |
| 4 | `KEEPS` keyed by the front's family gives Hikone a third name (`biwa-hikone-keep`) beside `hikone-keep` in `SHOP_BUILDERS` and the `shop.type` marker. | Key `KEEPS` by the interior key, `shopfronts.interior(family)`. | Yes, in Approach and Changes. |
| 5 | A test written with the new hall origin, `(x - ox + y - 11) % 2`, goes negative on the lookout's rows and JavaScript's `%` returns -1 (`'ab'[-1]` is undefined). | Keep today's `y - 5` (same parity, never negative). | Yes, in Tests. |
| 6 | Night: the pagoda the ticket names as the model is `lanternLight`, a third choice the Risks did not list (the whole room dims at night, windows too). | List it beside `daylight`. Kept lit: a keep has no lamp to glow, and the halls are lit today. | Listed; choice unchanged (owner's call). |
| 7 | Himeji's and Okayama's plain bay sits in the middle of a panorama drawn as one view cut in four, so panes 2 and 3, drawn to meet, are parted by a post; Hikone's bay is at the west end. An end bay (x5) would keep the view whole, keep today's window columns and make one seam, not two. | Bay at the west end for all three. | No: the centre bay keeps the lookout symmetric over the hall's door axis (column 9), and a post between panes reads as a window frame; the design already says to look at the render. The owner can flip it (Risks, "Wider lookouts"). |
| 8 | 18 rows with three void rows on top means the desktop camera scrolls 2 rows; a 15-row room (lookout 2 rows deep) would show the whole keep at once. | Shrink the lookout to 2 rows. | No: the lookouts are 3 rows today and a pagoda scrolls too; the void rows match today's wall at row 3 under the HUD. |

Nothing here needs the owner before building; the three choices in Risks (night, the bay, the HUD name) stand
as the design's defaults.
