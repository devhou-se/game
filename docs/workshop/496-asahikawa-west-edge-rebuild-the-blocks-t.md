# Asahikawa’s west blocks at Route 12

## Context

Route12 occupies city columns 56–83 between Sapporo and Asahikawa. All three districts already start on row 0. The track, frozen river and two-cell trodden path line up at Asahikawa’s west edge. What a player sees on arrival is a straight belt of snow trees and shrubs on columns 0–1. The path should lead visibly from Route 12’s marker to the houses, then on to Asahibashi and the shopping streets.

## Approach

Rebuild only Asahikawa, around the existing front doors. Use district-local cells, inclusive below.

- **South bank.** Keep the joined `dirt-snow` path on rows 28–29. Starting at column 2, widen it onto row 27 through column 16 to serve all three house doors. Turn a two-cell lane up columns 2–3 to row 21 and carry the walk east along row 21 to the existing bridge approach at columns 20–21. The houses now face a street with a way around the block. Repeat Route 12’s `odori-lamp` on the verge at (1,26), with its foot clear of the lane and the crossing.
- **North bank.** Bring the existing ramen alley asphalt west to column 1 on rows 14–15 and around the corner along the river on row 16, columns 1–8. Keep the shoyu shop’s doorstep, the gate and the loop around its east end clear. Close the west end of the shops’ rear yard against the south rail fence so the new corner cannot lead behind their roofs.
- **Boundary.** Split the west planting from the east hedge loop in `tools/generate_asahikawa.py`. Keep a small grove in the closed yard. Use short runs of the existing solid `snowbank-v` and `snowbank-pile` prefabs where the alley and house block face Route 12’s wood. Let the river close rows 17–19. The only reachable cells on column 0 must be the two path cells. Keep crowns, posts and piles clear of the sightline along those rows.

## Changes

- In `gamev2/tools/generate_asahikawa.py`, extend the existing `b.paint('dirt-snow', …)` footprint and `ALLEY` set so the current painters calculate the rims. Use the existing `hk.PATH`, `joined` neighbours, rail fences and river ford. Update the west-edge description in `gamev2/docs/landmarks-and-towns.md`.
- From `gamev2/`, run the following in order. Commit the resulting Asahikawa entry in `config.json`, `tiled/asahikawa.tmj` and changed `assets/map/world-map.*` output.

  ```sh
  python3 tools/generate_asahikawa.py
  python3 tools/generate_konbinis.py Asahikawa
  python3 tools/generate_houses.py Asahikawa
  python3 tools/generate_houses.py --shops Asahikawa
  python3 tools/config_to_tiled.py Asahikawa
  python3 tools/make_worldmap.py --pil
  ```

## Data and interfaces

This is a map layout change. `tools/hokkaido.py` supplies the existing dimensions, offsets and hidden transporters for unstitched play. Keep every building anchor and door coordinate so the prefab keys in `tools/shopfronts.py`, coordinate-keyed interiors and return cells still agree. Asahikawa Station’s doors (32,9) and (33,9) open into `ShopAsahikawa_32_9`. SapporoStation remains Hokkaido’s train stop.

## Tests

- In `tools/tests/hokkaido.test.js`, keep Sapporo’s tree count and replace Asahikawa’s minimum of eight west-edge trunks with checks for the open view across the approach and the painted frontage on row 27. Retain the exact edge, rail, river, path and round-trip checks in both stitch modes. In `tools/tests/asahikawa.test.js`, reuse `walk` to connect the seam, new lane and alley corner to the existing door-front checks, including stand cells (7,14) and (9,14) for the two sealed ramen shops. Check paving as well as reachability so a strip of bare snow cannot pass as the new street.
- From `gamev2/`, run `node tools/test_game.js hokkaido asahikawa terrain shopfronts trains-stations` while editing. Run `node tools/play.js lint Asahikawa HokkaidoCity`, inspect `node tools/play.js render HokkaidoCity /tmp/hokkaido.png`, and run `python3 tools/check_distinct.py` and `python3 tools/rehearse_blog.py`. Before committing, run the full `node tools/test_game.js` once, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py` and `python3 tools/sync_cities.py --check`.
- Run `REGRESS_TIME_SCALE=3 node tools/browser/regress.js`. In stitched play, cross from Route 12 with desktop keys and a landscape phone’s d-pad. Enter and leave a west house, then walk the bridge to the ramen alley. Capture and inspect both viewport sizes with the route marker, crossing and first house in view across the screenshots. Inspect the north bank and rail join as well. Save the evidence under `/work/media/`.

## Risks and open questions

Prefab anchors and solid feet can occupy different rows. Check that a player can walk both sides of the house block, that a character on the alley’s south row can be passed, and that closing the yard leaves no accessible pocket behind the shops. The two existing `?stitch=0` landings at (3,28) and (3,29) must stay clear. The current Route 12 layout resolves the ticket’s older description of a direct Sapporo seam.
