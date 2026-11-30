# Centre elevator doors on one tile

## Context

In the issue screenshot the seam between the steel doors falls between two floor tiles. A player can enter the lobby’s office lift from either column. The same geometry appears upstairs and at both ends of the Fukuoka Tower ride. The visible opening and the cell that boards each lift should share one centreline.

## Approach

Keep the eastern cell of each existing two-cell opening. In the lobby this puts the right-hand lift directly in line with the street mat and the left-hand lift beside the existing arrival spot. Draw both steel leaves within one tile. The left lift and office lift keep their walk-in floor picker. The right lift keeps its staff-pass bump interaction. Fukuoka keeps its scenic ride in both directions. `RoomManager.liftFor` selects the ride by room markers and `liftStop` reads transporter targets, so the geometry belongs in the generators.

## Changes

- **Lobby and office.** In `gamev2/tools/generate_house_art.py`, draw `lobby-lift_0_0` on a 1×2 canvas (64×128 exported). Use `lobby_wall_frame`, centre the seam and indicator, and fit the call button in the side margin. In `generate_houses.py`, set the lobby wall to `ppLppLppDpp`, the shared office shaft to floor column 2 and the solid job lift to column 5. Panel every vacated column. For each walk-in lift, use `Interior.prop` with one solid top cell and `doorway(n=1, fy=-1, inward=1)` on the lower cell. Keep the street mat first. Update the layout guards and `check_interior` calls for the narrower footprint. Set `lift_exit(lift)` to `(LX + lift + 1, LY)` so both floors still let out at (7,4), under plain panelling.
- **Fukuoka Tower.** In `generate_fukuoka_art.py:tower`, centre the entrance and canopy on local column 2 (source x=80) and fill the former opening with façade detail. Set `roomgen.DECK_DOORS` to the single offset `(2, 11)`. In `generate_tower_deck.py`, keep floor column 9 for the sill, column 10 for the sign, and use a one-column `front_wall` gap and `doorway(n=1)`. Pair the sole result from `sprite_doors` with the inside arrival via `open_door`. In `generate_tower_deck_art.py`, draw a single `deck-in-lift-sill` tile with both jambs and centre the deck’s doorlight over its approach with a 1×3 image.
- **Regeneration.** From `gamev2/`, run the three edited art generators, then `python3 tools/generate_houses.py --lobbies` for all 24 lobby/office pairs. With the new door table in place, run `python3 tools/generate_fukuoka.py` **before** `python3 tools/generate_tower_deck.py`. The town rebuild stamps the tower solid and restores only the surviving owned door. Run `tools/config_to_tiled.py` with Python for the rooms and hosts printed by the generators, then `python3 tools/make_worldmap.py --pil`. Commit the changed config, sprites, Tiled maps and world-map output. Update the lift descriptions in `docs/landmarks-and-towns.md`.

## Data and interfaces

`deck.doors` remains a list with one coordinate pair. Each direction of a lift uses one hidden transporter. Keep the lobby sprite key and regenerate its anchor from the PNG dimensions. Append the new sill key to `tilePalette` through the generator and retain the old west/east palette indices as retired slots. Room keys, saves and runtime APIs stay compatible.

## Tests

- Update `tools/tests/{house-art,lobbies,office-floor,career,views,fukuoka}.test.js`. Assert the sprite dimensions and anchor, one threshold directly below each walk-in lift sprite, and one hidden link each way. Try the former doorway cell from the floor or plaza and assert movement is blocked there. Cover all office pairs, the job lift bump straight up from the mat, safe arrivals with north held, and the round trip from the tower façade to the matching deck sill.
- From `gamev2/`, run `node tools/test_game.js house-art lobbies office-floor career views fukuoka` while iterating. Lint regenerated rooms with `node tools/play.js lint <rooms>` and inspect representative `play.js render` outputs. Run the full `node tools/test_game.js` once, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py` and `python3 tools/sync_cities.py --check`.
- Run `node tools/browser/regress.js`. With real keys and phone touch controls, approach a lobby lift, the office lift and both ends of the deck ride. Inspect screenshots with the player one step from each doorway so the floor grid, feet and door centre are visible. Confirm that stepping sideways by one column puts the player in front of wall.

## Risks and open questions

Running the deck generator alone on the old world leaves the retired plaza entrance open. Verify that Fukuoka (11,18) is solid and has no transporter after the town rebuild, and that (12,18) is the sole entrance. Ordinary glass-tower street doors have their own exterior artwork and door table. Their paired entrances still serve a single lobby.
