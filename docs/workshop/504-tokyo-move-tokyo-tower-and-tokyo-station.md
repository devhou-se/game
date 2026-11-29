# Tokyo: Tokyo Tower into Shiba Park's plaza, Tokyo Station confirmed (#504)

Checked against `master` at `b0909148`. Paths are under `gamev2/` unless they start with `docs/workshop`.
Coordinates are a district's own cells. A paste-up of the planned site (today's Park render with the tower
and the garden pasted on; the sakura at (7,31) still in it) is in the ticket's media,
`504-tower-site-sketch.png`.

## Context

Step 1 of the Tokyo redesign (`docs/tokyo-redesign.md`, "Tokyo Tower and Tokyo Station (#504)"). Today
`tokyo-tower_0_0` (8x15) is anchored at `Palace` (8,6): it stands in the road in front of Tokyo Station, and
its bottom three rows are `Park` rows 0-2, where Park keeps a copy (`tokyo-tower-feet`) that
`cities.TokyoCity.drop` hides in the stitched city. The plan puts the tower in the round dirt plaza in Park's
south-west, names Park "Shiba Park", and keeps Tokyo Station where it is.

Outcome: one tower sprite, wholly in Park, standing in the plaza with a garden behind it; the road and the
station forecourt in Palace clear; Park shown as "Shiba Park"; Tokyo Station, its door, its interior, its
train stop and post 480 on its platform untouched. No district offset or size changes.

## Approach

**The tower: top-left `Park` (8,17)**, the plan's target, kept. Rows 17-31, columns 8-15: the feet stand on
rows 30-31, where the plaza is eleven cells wide (columns 7-17), three plaza rows stay in front of them
(32-34), and the mast's tip ends one row under the Devhouse (rows 9-16). One row lower the feet take the
plaza's whole width and leave no walk beside them; one row higher the mast is drawn over the Devhouse.
Column 8 or 9 is the same half cell off the plaza's centre; 8 is the plan's.

**A prefab, stamped once.** Park and Palace are ported maps with no generator: their `config.json` layers
are edited by `tools/stamp_prefab.py` and the maps re-seeded, as the Tokyo Devhouse was. The tower gets a
prefab, `tokyo-tower` (as `tsutenkaku` has), with the colliders it has today: the waist over the legs (sprite
row 12, columns 1-6) and the feet (row 13: 0, 1, 6, 7; row 14: 0, 7). The cells between the legs stay open
and see-through (already tested).

**The garden.** Measured with `Occlusion`'s own sample points on the sprite: a character is hidden (7 or
more of 12 points covered) on sprite cells (3..4, 2..8), (2,8), (2..5, 9) and (1..6, 10..12). At (8,17) those
are Park (11..12, 19..25), (10,25), (10..13, 26), (9..14, 27..28) and the solid waist. The part in the plaza
is planted solid with eight `shrub-large` in a stepped bed that follows the tower: (10..13, 23..24) and
(9..14, 25..28). They stand on the plaza's dirt, as Park's shrubs stand on its gravel: no floor edit. The
plaza stays open all round the bed and the feet; the sakura at (7,31), whose trunk (7,32) would close the
walk at the west foot, is removed.

**The path from the Devhouse lot stays, and the tower fades over it.** The upper decks cover the one-cell
path (12, 19..21) and its mouth (11..12, 22); with (11,19) and (11,20) beside it that is seven open cells
where the tower goes to 40% while someone stands there. That is the game's rule for tall art
(`docs/occlusion.md`: colliders are not for walk-behind strips), it is less than today (the tower fades over
the whole station forecourt), and closing the path would mean re-laying its floor. The existing sakura at
(11,20) stays (its trunk already blocks (11,21)). Alternative, only if the owner dislikes the fade: see Risks.

**Park's copy of the feet is retired** the way `office-bin` was: tile, colliders, PNG, `spriteMetadata` and
`tileNames` go, the positional palette slot stays, `generate_tokyo_art.py` stops cutting it, and
`cities.TokyoCity.drop` is deleted (the `drop` code in `CityStitcher` stays, unused).

**Tokyo Station does not move** (plan: `Palace` (7,2), door (27,9)). Nothing of it, of `TokyoStation`, of
`stations.TokyoStation` or of post 480's stand (`TokyoStation` (2,5), Julia, 2025-10-27) changes. No
placement names the tower today, so nothing is re-homed.

**Park is named Shiba Park** (`rooms.Park.name`, district name; keys `Park` and `park` kept). Interiors name
their host, so the konbini, shrine and pagoda generators are re-run for Park.

## Changes

Do them in this order, from `gamev2/`.

1. **`tools/make_prefabs.py`**: beside `tsutenkaku`, add

   ```python
   'tokyo-tower': dict(w=8, h=15, sprites=[('Collidables', 0, 0, 'tokyo-tower_0_0')],
                       colliders=[(x, 12) for x in range(1, 7)] + [(0, 13), (1, 13), (6, 13), (7, 13), (0, 14), (7, 14)],
                       doors=[]),
   ```

   with a comment: art by `generate_tokyo_art.py`; stamped once in Park's plaza (#504); you walk between the
   legs; the lattice above hides a person and is not solid, Park plants the plaza behind it. Run
   `python3 tools/make_prefabs.py` (adds `tiled/prefabs/tokyo-tower.tmj`).

2. **`tools/generate_tokyo_art.py`**: `build()` returns the tower and the station only; `sheet()` lists two
   keys; the docstring loses the `tokyo-tower-feet` entry and says two PNGs. Delete
   `assets/sprites/tokyo-tower-feet.png`. Run the tool: the other two PNGs must not change.

3. **`config.json`, the old site and the names** (a one-off scripted edit, not a committed tool):

   ```python
   import json
   cfg = json.load(open('config.json')); pal = cfg['tilePalette']
   LEGS = [(x, 12) for x in range(1, 7)] + [(0, 13), (1, 13), (6, 13), (7, 13), (0, 14), (7, 14)]
   for room, key, (x, y), top in (('Palace', 'tokyo-tower_0_0', (8, 6), 6), ('Park', 'tokyo-tower-feet', (8, 0), -12)):
       tiles = {l['name']: l['tiles'] for l in cfg['rooms'][room]['layers']}
       assert pal[tiles['Collidables'].pop(f'{x},{y}')] == key
       for dx, dy in LEGS:
           del tiles['Colliders'][f'{x + dx},{top + dy}']
   for table in ('spriteMetadata', 'tileNames'):
       del cfg[table]['tokyo-tower-feet']
   del cfg['cities']['TokyoCity']['drop']
   cfg['rooms']['Park']['name'] = 'Shiba Park'
   open('config.json', 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
   ```

   That lifts Palace's tile (8,6) and colliders (9..14,18), (8..9,19), (14..15,19), (8,20), (15,20), and
   Park's tile (8,0) and colliders (9..14,0), (8..9,1), (14..15,1), (8,2), (15,2). The road under them is
   whole already. `tilePalette` is not touched.

4. **The new site**:

   ```bash
   python3 tools/stamp_prefab.py Park --remove sakura-small 7 31 \
       --add shrub-large 10 23 --add shrub-large 12 23 \
       --add shrub-large 9 25 --add shrub-large 11 25 --add shrub-large 13 25 \
       --add shrub-large 9 27 --add shrub-large 11 27 --add shrub-large 13 27
   python3 tools/stamp_prefab.py Park --add tokyo-tower 8 17 --allow-overlap
   ```

   The first run must pass without `--allow-overlap`. The second needs it only because the tower's picture
   covers the new shrubs, the sakura at (11,20) and the shrubs at (10,21), (13,21), (15,22), all behind it.
   The bed is a target: it may be reshaped after looking at it, as long as the test in Tests ("hidden and
   open") still lists only the seven path cells and the plaza walk stays open.

5. **`tools/blog_to_npc.py`** `LANDMARKS`: `('tokyo-tower_', 'Tokyo Tower', (4, 15))`, comment "the plaza in
   front of its feet, Park (12,32); not between them, where #500's door goes".

6. **`tools/districts.py`** `DISTRICTS`: Marunouchi's description drops ", Tokyo Tower on the skyline";
   Park's entry becomes `d('park', 'Shiba Park', 'Tokyo Tower in its round garden, gravel walks and trees, a
   small shrine, a pagoda and a temple bell, the Tokyo Devhouse', (4, 3, 52, 37), stand=(30, 18))`. The
   docstring's "Ueno and Shibuya in Tokyo's Park" example goes. Run `python3 tools/districts.py`: `Tokyo
   Tower` moves from Marunouchi's `spots` to Shiba Park's.

7. **Interiors of the renamed host**: `python3 tools/generate_konbinis.py Park`,
   `python3 tools/generate_shrines.py Park`, `python3 tools/generate_pagodas.py Park`. Expected names:
   `7-Eleven · Shiba Park 1`, `7-Eleven · Shiba Park 2`, `Shrine · Shiba Park`, `Pagoda · Shiba Park`;
   nothing else in those rooms changes.

8. **Maps**: `python3 tools/config_to_tiled.py Palace Park KonbiniPark1 KonbiniPark2 ShrinePark1 PagodaPark3`,
   then `python3 tools/make_worldmap.py --pil`. No `.tmj` is edited by hand.

9. **`src/systems/CityStitcher.js`**: header comment only. The `drop` line of the example becomes generic
   (`"drop": { "<District>": ["<sprite key>"] }`, "art a neighbour already draws; no city uses it since
   #504"). Comments that give `7-Eleven · Park 1` or `Park shrine` as examples (`src/utils/NpcStates.js`,
   `src/GameScene.js` near `layoutHUD`) take real names: `7-Eleven · Shiba Park 1`, `Osaka shrine`. No code
   changes in `src/`.

10. **Comments**: `tools/generate_devhouses.py` docstring ("under Tokyo Tower's feet" becomes "north of
    Tokyo Tower's plaza"); `tools/shopfronts.py` keeps its `tokyo-tower` row.

11. **Docs**:
    - `docs/landmarks-and-towns.md`: the landmark table's Tokyo Tower row (Room `Park` (Shiba Park), 8x15 at
      (8,17), prefab `tokyo-tower`, one sprite, no feet copy) and Tokyo Station row (Room `Palace`
      (Marunouchi), 41x8 at (7,2), door (27,9)); a bullet after "Tokyo Station's footprint", "Tokyo Tower's
      site (#504)": the two stamp commands and that they are a one-off on a ported map, the colliders, the
      bed's cells and why, the seven path cells where it fades, the removed sakura, the standing cell
      (12,32). The survey row `tokyo-tower`: Room `` `Park` `` (the test reads this column), "8x15 at
      (8,17)", door cells "(11,29), (12,29) `+(3,12)`, `+(4,12)`: the waist between the legs, entered from
      (11,30), (12,30) under it", "not drawn". Districts: the table row `| Park | Shiba Park |`, and the
      sentence about Park standing in for Ueno and Shibuya goes. `7-Eleven · Park 1` becomes
      `7-Eleven · Shiba Park 1`; the Devhouse table's "under Tokyo Tower's feet" becomes "north of Tokyo
      Tower's plaza".
    - `docs/tokyo-redesign.md`: status `#504 | built`; the #504 section rewritten as built (the cells
      above, the path decision, "Park moves whole in #506, so these cells stand"); the two "as Park is shown
      today" / "`LANDMARKS` moves" remarks brought up to date.
    - `docs/stitched-city.md` (`drop`: no city uses it since #504), `docs/maps-and-rooms.md` (`Park` ->
      "Shiba Park"), `docs/buildings-and-street-props.md` (Devhouse row: "Park (10,9), north of Tokyo
      Tower"), `docs/hud-input-touch.md` (the `7-Eleven · Park 1` and `Shrine | Park` examples take real
      names, as in 9).

## Data and interfaces

- `config.json`: `rooms.Park.name` "Shiba Park"; `districts.Park[0].name` "Shiba Park" with the new
  description and `Tokyo Tower` in its `spots`; `districts.Palace[0]` without it; four interior names;
  `cities.TokyoCity.drop` removed; `spriteMetadata` and `tileNames` lose `tokyo-tower-feet` (palette slot 290
  kept, placed nowhere); Palace and Park layers as in 3 and 4.
- New prefab `tiled/prefabs/tokyo-tower.tmj`. Deleted sprite `assets/sprites/tokyo-tower-feet.png`.
- Blog spot ids are keyed by room key: `Palace · Tokyo Tower` becomes `Park · Tokyo Tower`, standing at
  (12,32). Nothing stored uses the old id.
- Unchanged: room and district keys, `devhouse.world`, every offset, `cities.TokyoCity.patch` and
  `backdrop`, `game.lookUp.sprites`, `stations`, every transporter.

## Tests

Update:

- `tools/tests/landmark-placeholders.test.js`: `SIZES` and the #308 loop lose `tokyo-tower-feet`; the "Park's
  copy of Tokyo Tower's feet" test is replaced by one modelled on the `office-bin` test in
  `map-data.test.js` (no PNG, not in `spriteMetadata` or `tileNames`, slot still in `tilePalette`, no room
  layer places it, `cities.TokyoCity.drop` undefined); "you can see yourself between Tokyo Tower's feet"
  reads `tiled/park.tmj` and expects `[8, 17, 8, 15]`, its open-cell list unchanged.
- `tools/tests/occlusion-camera.test.js`: drop the `LandmarkView.family('tokyo-tower-feet')` line.
- `tools/tests/hud-phone-layout.test.js`: the names pin becomes `[..., 'Shiba Park']`; add
  `bar(744 and 715, 'Shiba Park', ...)` = `'Shiba Park | devhouse 3 in 8d | ¥5,000'` and
  `hudBrief('Shrine | Shiba Park') === 'Shrine'`. The literal `Shrine · Park` cases stay as cases of a short
  town name (as `Shrine · Asahikawa` is one of a long one); reword the comments that say the Park's own
  rooms read "Park shrine" / "Park pagoda".
- `tools/tests/pagodas.test.js`: `'Pagoda · Shiba Park'`; the brief list becomes
  `['Asakusa pagoda', 'Pagoda', 'Fukuoka pagoda']`.
- `tools/tests/japan-map.test.js`: `'Shiba Park (in Tokyo)'`.
- `tools/test_blog_to_npc.py`: `'Park': 'Shiba Park'`; `'7-Eleven · Shiba Park 1'`; the `'Ueno' in ...`
  assertion becomes `'Tokyo Tower' in cfg['districts']['Park'][0]['description']`; add
  `('Park', 'Tokyo Tower', (12, 32))` to the spots loop and `'Palace · Tokyo Tower' not in spots`.

Add `tools/tests/tokyo-tower.test.js`:

- **one tower, in the plaza**: exactly one room layer in `config.json` places `tokyo-tower_0_0`, Park
  `Collidables` at `8,17`; Palace (9..14,18), (8..9,19), (14..15,19), (8,20), (15,20) and Park (9..14,0),
  (8..9,1), (14..15,1), (8,2), (15,2) are not solid; the prefab's colliders are solid at Park rows 29-31.
- **hidden and open**: decode the PNG, take `Occlusion.SAMPLE_X`, `SAMPLE_Y` and `HIDDEN` from the game
  source (as `occlusion-camera.test.js` loads it), and for every cell of the footprint count the covered
  points at its centre; the hidden cells that are not solid in Park are exactly (11,19), (12,19), (11,20),
  (12,20), (12,21), (11,22), (12,22).
- **a walk round it**: with `worldWith(true)` and `worldWith(false)` (`reachByRoom`, as the Tokyo Station
  test in `map-data.test.js`), Park reaches (12,22), (9,24), (14,24), (7,30), (7,32), (16,30), (16,32),
  (12,32) and the cells under the legs (10..13,30), (9..14,31).
- **names and station**: `rooms.Park.name` and `districts.Park[0].name` are "Shiba Park"; `Tokyo Tower` is
  in Shiba Park's `spots` and not Marunouchi's; `stations.TokyoStation.town === 'Palace'` and Palace's
  transporter (27,9) leads to `TokyoStation`.

Run, from `gamev2/`: while working `node tools/test_game.js tokyo-tower landmark hud pagodas japan-map
occlusion shopfronts`; then once each: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`python3 tools/rehearse_blog.py` (`blog_to_npc.py` changed), `node tools/play.js wanderers` and again with
`--stitch=0`, `node tools/play.js lint TokyoCity Park Palace`, `node tools/browser/regress.js`.

Look at `node tools/play.js render TokyoCity out.png` and at Park with colliders. For a district's colliders
use `node tools/play.js --stitch=0 render Park out.png --colliders`: without `--stitch=0` the wash is painted
on the wrong cells.

In a browser, desktop and a phone size (landscape and portrait), day and `?tod=night`, stitched and
`?stitch=0`: leave the Devhouse by its door and walk the path (the tower fades on the seven cells and comes
back; it does not fade at the door or on the lot); go round the bed and the feet both ways; stand between
the legs; stand at (12,32) and south of it (the camera looks up, the tower's top under the HUD bar as far as
the view allows); the HUD reads "Shiba Park"; the Marunouchi road and station forecourt without the tower;
into Tokyo Station and out. Screenshots to `/work/media/`.

"Enterable" in the ticket is the station; the tower's door and interior are #500's.

## Risks and open questions

- **The fade on the path** is a decision of this design. If the owner wants no fade at all: plant
  `shrub-large` at (11,19) and (11,21) (after `--remove sakura-small 11 20`) and re-lay nine `Floor` cells as
  gravel, `gravel-autotile_edge-n` on (11..13,19), `_center` on (11..13,20), `_edge-s` on (11..13,21). Not
  built here.
- **The rename reaches further than the map**: HUD strings, the Map's "(in Tokyo)" line, four interior
  names. "Shiba Park" is as long as "Marunouchi", so it counts down on both phone bars; the shrine and
  pagoda read "Shrine" and "Pagoda" there (the town-led form is 17 characters, over `HUD_BRIEF_MAX`). The
  full suite finds any pin not listed above.
- The walk round the tower is one cell wide at the west foot (column 7, rows 30-32) and at (16,32). It is not
  a district link and no NPC stands there; widening it means removing the shrubs at (6,30), (6,31), (17,32),
  which are not prefabs.
- A blog NPC at (12,32) wanders within two cells, so under the legs as well. When #500 wires the door at
  (11..12,29), `NPCManager.doorway` keeps wanderers off it and its front cells.
- #506 moves Park whole and rebuilds Palace; every cell here is Park's own and stands. Other Tokyo map work
  must not land in between. Rooms touched: `Palace`, `Park` and Park's four interiors (names only).
- Read from the maps and the sprite; nothing was built. The stamp checks (overlap, solid cells, reachability)
  and the tests above are what confirm it.
