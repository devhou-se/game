# 520: Himeji Castle's keep opens through a gate in its base into a display hall and a lookout

## Context

The 10×8 keep stands at (8,0) in Himeji. The branch already has the dark timber display hall, its exhibits and a working stair to the lookout. Review found that the gate admits the player from only the west half. From Honmaru, walking north from **either (13,8) or (14,8)** must enter the same hall through the visible gate. The other 78 cells of the keep stay solid.

## Approach

Treat the entrance as one wide gate with two walkable cells. Use the paired shopfront mechanism already used for Okayama’s keep on master. `find_houses()` groups the offsets of one sprite into one front and derives the room key from its first offset. `apply()` records both doors and calls `roomgen.open_door()` for each with the single arrival cell returned by `build_himeji_keep()`. On subsequent town rebuilds, `keep_house_doors()` restores both from the marker.

Both paths arrive one step inside the mat in `Castle · Himeji`, where the player can inspect the displays and climb to `Lookout · Himeji`. The return mat leads to the west approach, one step clear of the gate. The stair and hatch occupy a different column so a held direction carries the player away from the return transporter. The existing floor plans show the routes.

```
Castle (the hall): 9x5, floor (0,0) = room (5,5), floor izakaya-in-floor-a/-b
wall   R r w U w w w R r      two rows, inside the boundary. w wall   Rr a weapon rack (2x2)
       | | | ^ | | | | |      U the stair (1x2): its top cell solid, its lower cell, room (8,4), walked into
  0    . . . . . . . . .
  1    . A . . M . . A .      A a suit of armour, M the model of the keep: 1x2, foot here, top over row 0
  2    . . . . . . . . .
  3    . . . . . . . . .
  4    . . . . . . . . .
               ^ lobby-mat on room (9,10); you arrive on (9,9); straight up, two cells on, is the model

Lookout: 8x3, floor (0,0) = room (6,5), the same boards, `daylight`
wall   1 1 2 2 3 3 4 4        two rows, inside the boundary: himeji-keep-in-window-1..4, 2x2 each
  0    . . . . . . . .
  1    . . . . . . . .
  2    . . . . . . . .
           ^                  himeji-keep-in-stair-down (1x1, Over Floor) on room (8,8): the way down
```

## Changes

Paths and commands below are relative to `gamev2/`.

- In `tools/roomgen.py`, set `SHOP_DOORS['himeji-keep_0_0']` to `[(5, 7), (6, 7)]`, west first. In `tools/generate_himeji.py`, update the docstring and stamp comment to name both cells. Keep the existing stamp and the `FRONTS` interior row in `tools/shopfronts.py`, the Himeji builder registration in `tools/generate_houses.py`, and the keep’s removal from the sealed-landmark survey.
- In `tools/generate_kansai_art.py`’s `keep()`, draw the gate across half-size x=160..223 in the existing base at y=216..254. The lintel spans both cells, with iron-bound posts and folded leaves at the outside edges, one continuous opaque dark opening that includes x=176..208, and a sill below it. Use the existing timber, stone and iron colours and `ka.iron_post()`. Center the opening between the two cells (x=191.5) and keep the roofs and bell window at their current center (x=178).
- Correct the entrance description in `docs/landmarks-and-towns.md` (Himeji and Shop floors) and the gate art description in `docs/generators-and-checks.md`.
- Regenerate from the merged sources in this order. The outputs include the keep PNG, `config.json`, the runtime Himeji map and the world map. Reseed the two interior maps from the same config.

```sh
python3 tools/generate_kansai_art.py
python3 tools/generate_house_art.py
python3 tools/generate_himeji.py
python3 tools/generate_houses.py --shops Himeji
python3 tools/config_to_tiled.py Himeji ShopHimeji_13_7 ShopHimeji_13_7Up
python3 tools/make_worldmap.py --pil
```

## Data and interfaces

| Source cell | Hidden transporter destination |
|---|---|
| Himeji (13,7) and (14,7), one transporter per cell | `ShopHimeji_13_7` (9,9) |
| Hall mat (9,10) | Himeji (13,8) |
| Hall stair (8,4) | `ShopHimeji_13_7Up` (8,7) |
| Lookout hatch (8,8) | `ShopHimeji_13_7` (8,5) |

The hall’s `shop` marker is `{host: 'Himeji', door: [13,7], doors: [[13,7],[14,7]], type: 'himeji-keep'}`. The lookout keeps its `of: 'ShopHimeji_13_7'` marker. Relative to the reviewed implementation, Himeji loses the collider at (14,7) and gains its hidden transporter. Existing room keys, NPC placements and district seams are preserved.

## Tests

- In `tools/tests/himeji-keep.test.js`, assert the ordered pair in the marker, the two exact hidden routes, and clear door and approach cells. For each x in [13,14], start at (x,9), step north twice and assert arrival in the hall at (9,9). Step south onto the mat and assert arrival at Himeji (13,8), then (13,9) on the next south step. Retain the exhibit and stair round-trip tests. Check Damian’s (12,8) placement on 2025-11-13 clears both approaches.
- In `tools/tests/kansai.test.js`, allow exactly the two gate cells in the footprint check and exactly those two hall transporters alongside the Osaka and Okayama seams. In `tools/tests/shopfronts.test.js`, assert both Himeji offsets from `door_sprites()` and retain the survey parity check. Master uses `out.keep` for Okayama, so give Himeji its own field.
- In `tools/tests/kansai-art.test.js`, use the existing half-size pixel helper to assert opaque dark opening across x=176..208 at y=236, stone sill below both centers at y=252, timber at the outer posts and stone outside the pair. Preserve the palette, size and Okayama gate checks.
- During implementation run `node tools/test_game.js himeji kansai shopfronts interior-keys`. Inspect `node tools/play.js render Himeji /work/media/520-himeji.png`. Run the following checks on the final generated state.

```sh
node tools/play.js lint Himeji ShopHimeji_13_7 ShopHimeji_13_7Up KansaiCity
node tools/play.js check
python3 tools/shopfronts.py
python3 tools/check_distinct.py
python3 tools/check_generators.py
python3 tools/sync_cities.py --check
python3 tools/test_blog_to_npc.py
node tools/test_game.js
REGRESS_TIME_SCALE=3 node tools/browser/regress.js
```

Use `node tools/browser/serve.js start` for player verification. With desktop keys (1280×960) and phone touches (844×390), enter from each approach, bump an exhibit, take the stair up and back, and exit onto Honmaru. Check the gate with Damian present and at night. Save and inspect fresh gate, hall and lookout screenshots at both sizes in `/work/media/`. Check that the phone camera shows the player lined up with either half of the opening. Stop the server with `node tools/browser/serve.js stop`.

## Risks and open questions

The branch diverged from `origin/master` across shared generators, tests, palette and map outputs. Implementation should integrate the local `origin/master` first. Keep its paired-door and upper-room handling in `apply()` and retain the Himeji builder alongside the other landmarks. Use master’s positional palette as the base, register Himeji’s interior sprites through the art generator, then regenerate the affected rooms and world map. Copying layer indices between the two configs can silently substitute other sprites. No owner decision is needed.
