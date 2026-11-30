# Ambient traffic: passing trains, boats and streetcars

The decorative trains and moat / canal boats (`src/AmbientTrains.js`, `src/AmbientBoats.js`) and the `waterways` data;
the streetcar on a room's `tramways` (`src/AmbientTrams.js`).

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

### Ambient Traffic (issue #29)

Purely decorative movers that make a room feel alive. Both are built in `GameScene.create()`, re-armed by
`RoomManager.switchRoom()` through `onRoomChange(roomKey)` (which also destroys whatever is on screen), find
their route in the room's map data rather than in coordinates, have no collision, and send the first one
3-10s after you enter a room and another every 15-40s after it finishes.

- **`AmbientTrains`** - any room with `train-track*` tiles that is not a `stations` room (Palace, Osaka,
  Sendai, Sapporo, Asahikawa...) gets a train running the topmost track row, off-screen edge to
  off-screen edge, depth `min(48, (row + 1) * 10 + 4)` - 48 for a track on row 4 or lower, and always just
  under a player standing on the track row (feet depth `(row + 1) * 10 + 5`), so on a level crossing the
  player is drawn over the passing train in every room.
  - **Palace's track is row 3, behind Tokyo Station's roof line** (issue #63). The station sprite
    (rows 2-9, depth 100) is drawn over the train, and its top two rows are empty apart from the domes and
    the centre gable, so on row 3 the rails show along the back of the roof and the whole train runs on
    them, passing behind the domes. It used to be row 5, which is half way up the building: the train was
    a strip of roof sliding along above the station with no rails under it. It is a map change; the
    only code change is the depth rule above (44 on row 3, so the player on the crossing is not drawn
    under the train). Since #506 the track is columns 7-58 only: it ends under the station's west wing
    (the sprite is columns 7-47), and only the east road crosses it, `(54,3)`-`(56,3)` (issue #138; left
    unsealed, as `seal_tracks.py` does for any track cell over a road, with cones on `(53,4)` and `(57,4)`
    beside it - a unit test fails a sealed road-over-track cell in any room). West of the end of the line,
    `(0..6, 3)` is open ground, so the strip behind the station (rows 0-2) opens onto the west yard and the
    west road. From the forecourt the camera cannot reach row 3 - the train is seen from the west road, the
    yards beside the station (rows 4-7) or the strip behind it.
  - The west end of the track is inside the room, stitched or not (it used to run on west through the woods
    to the city's edge until #506 moved Shiba Park west of Marunouchi), so it is "closed": a train fades in /
    out standing on the rails there, at column 7, over the station's west roof, where its top rows are open
    and the train is seen fading, not hidden. The depth rule uses the district's own row and is then moved down by the district's
    offset (`span.lift`), so the Palace train sits at the same place in the draw order as it does unstitched.
  - In `KansaiCity` Osaka's track is carried on west over the wood above Himeji and Okayama to the city's
    edge and, since Nara (issue #268), east across the bare strip the backdrop keeps clear of trees above
    Nara (`extendClear`). Since Lake Biwa (issue #380) the city is wider than Nara, so the east end no longer
    meets the city's edge: it stops in the wood at city (147,34), capped by a shrub (`backdrop.extendStop: 4`,
    chosen so the capped end is never in view from Osaka or the towpath; "Kansai" in
    `landmarks-and-towns.md`). The train runs off-screen to the west and fades on the rails at that closed
    east end, out of view.
- **`AmbientBoats`** - a room gets boats from its waterways, which it finds in the map data in two ways:
  - **moat tiles** (the Tokyo moat): a "run" is a line of consecutive cells holding the same plain
    `moat-<north|south|east|west>` tile; `-rocks` tiles, corner pieces and gaps end a run, so a boat never
    crosses rocks, the bridge gap in the south moat or the stone bank. The open-water strip inside the tile
    is measured from the tile image itself (`waterBand`: the longest stretch of the dominant colour across
    the middle of the tile), so no per-tile offsets are hard-coded.
  - **a room's `waterways` list** in config.json (issue #61; written by the room's generator, so any water
    tile family can be navigable): `{"axis": "h"|"v", "from", "to", "row"|"col", "rows"|"cols", "under": [[a, b], ...]}`
    in cells, inclusive - `from`..`to` along the channel, `rows` wide from `row`. The open water across it
    is measured from the tiles of one cross-section (`stackBand`: the pixel rows that are water along the
    whole tile, so a rock rim that bulges anywhere stays outside). **`under`** lists the cells where a
    bridge deck lies over the channel: the boat carries on beneath and is cropped at the deck's edge
    (`hideUnder`), invisible while wholly under it - so it passes under the bridge and under whoever is
    standing on it, with no depth juggling (the deck is ordinary Floor; the boat is never drawn on it).
    An end on the room's edge is **open**: the boat sails in from off the map and out again, as a train
    does; any other end is closed and the boat fades in / out there. On a waterway longer than the screen
    the boat sets off just out of view rather than from the far end. In a stitched city a district's
    waterways are moved to the district's place, and **declared runs that meet end to end are one run**
    (`AmbientBoats.joinRuns`, issue #68: same axis, one's end the other's start, and at least the
    narrowest hull's width of water in common across the channel - each district measures its own band,
    so a few pixels of bank may differ and the joined band is the part they share). The joined run has
    both lists of `under`, and an end is open only on the room's edge: where two districts' canals meet
    the boat sails on instead of fading at the seam. They are joined before `clearWater` and `fit`, so
    the water left in view and the hulls are those of the whole waterway. Two pairs of declared
    waterways meet today, Himeji's moat and Osaka's canal, and Osaka's canal and Nara's river: one run
    from the moat's bank to the river's bend (below; a unit test holds that they are the only ones). **Osaka's Dotonbori canal** is rows 20-22, the whole width of the map, `under` columns 21-28.
    The boat pier and the canal rail (issue #397) stand on the bank (rows 17-19), not on the water: the
    canal's cells are all still water, and nothing is moored on them.
    In the stitched `KansaiCity` it **runs on west as Himeji's castle moat** (issue #255: Himeji rows
    14-16, the same city rows, `under` columns 32-33, the castle's bridge), and **on east as Nara's
    river** (issue #268: Nara rows 14-16, declared `from` 0 `to` 19, the columns before it bends north),
    so a boat sails from the bend in Nara to the moat's bank or back without fading at either seam, under
    both bridges, and fades in and out at the bend (no waterway is declared north of it). The moat's west
    end is closed (a bank at column 6), and its run is declared `from` column 7, not 6: the band of open
    water is measured on the run's first cell, and the bank column's corner tiles give none - a run with
    no band is dropped, which would leave the canal ending at the seam again. Osaka's deck is dressed as a
    bridge (issue #180; `tools/make_bridge_tiles.py`, Pillow): `bridge-parapet-w|e` is a stone coping on
    the outer 14px of the deck's edge cells - not solid, so the two-cell pavement keeps its width - and
    `bridge-shade-w|e` is the deck's shadow on the water cell beside it. They lie flat on
    `Non-Collidables` with `depthBias: -200` (the `asahibashi-deck` recipe: over the Water layer and a
    passing boat, under everyone standing), and the shade is translucent, so `clearWater` does not
    count it as scenery hiding the canal. **Sendai's Matsushima bay** declares the one vertical waterway
    (issue #66: columns 66-68, from just under the rail embankment to the south edge of the map, which is
    its open end; the islets, the pier and the moored boat keep west of it). **Fukuoka's Naka river** is
    another horizontal one (issue #67: rows 40-42, `from` the first rimmed column east of the beach - a
    closed end at the river mouth - `to` the east edge, `under` columns 29-32, the same parapet and shade
    tiles as Osaka's bridge). **Toyama's sea** declares a horizontal one too (issue #68: rows 1-3, from
    the river mouth to the east edge of the map, its open end). Frozen water (Asahikawa's river)
    declares none, so it gets no boats.
  Runs too short for a boat to travel `MIN_TRAVEL` (128px, so a run is at least four cells for either
  hull - the three-cell pockets between the moat's rocks get none) are dropped. On a closed run a boat
  fades in at one end, drifts to the other at `SPEED` with a small bob and fades out. Runs with a boat's
  length plus `MIN_TRAVEL` of water on camera (below the HUD bar) are preferred, so a boat is not spent on
  a sliver of a run at the screen's edge.
  Depth is `calculateLayerDepth(1) + 1`: above the flat ground/water layers, below everything Y-sorted.
  Because scenery standing on the near bank is drawn over the water, `clearWater()` narrows each run's band
  to the lanes that room sprites of higher depth leave in view (a lane covered for more than `COVER_LIMIT`
  of the run is hidden). **What is left decides which boats fit** (`fit()` -> `run.hulls`, issue #62):
  `AmbientBoats.HULLS` has the `punt` (116x44px) and the one-man `skiff` (80x28px), and a livery names its
  hull. Tokyo's north moat shows only a 32px lane above the `blue-wall-short` palace wall (the wall hides
  the lower half of the channel), so its three runs carry skiffs only - a boat is never drawn half behind
  the wall; the south, east and west moat take both. A tree crown overhanging one end of a run is allowed.
- **Boat art is a placeholder drawn in code** (`AmbientBoats.pixels` -> `buildTexture`): no hand-drawn boat
  sprite exists yet (issue #60), so each livery (`AmbientBoats.LIVERIES`: `wood`, `lacquer`, `white` on the
  punt; `skiff`, `skiffGreen` on the skiff) is drawn to a canvas on the tile art's 4x pixel grid, once per
  facing, under the key `boat-<livery>-<right|left|down|up>`. The boat is seen as the rest of the world is,
  from the south and a little above, not from straight overhead: sailing right or left it shows its near
  side, its upswept bow and the people in it; sailing down, its bow and their faces; sailing up, its stern
  and their backs. So a hull (`HULLS.<hull>`) is three pictures written as rows of characters, an art pixel
  each - `side` (left is `side` mirrored), `down` and `up` - with the boatman in his straw hat, his oar, the
  wake and the hull's shadow in the picture. `AmbientBoats.INK` says what each character is painted with: a
  colour the livery names (`rim`, `side`, `coat`...) or one every boat shares (skin, straw, wake). What a
  livery carries is its `aboard` list, `[part, station, colours]`: a part of `AmbientBoats.ABOARD`
  (`passenger`, `parasol`, the yakatabune's `cabin`, a `basket`) stamped on the deck `station` art pixels
  from the stern, in its own colours. The boatman is part of the hull picture, so keep a part's station
  clear of him (the first six art pixels of the punt, five of the skiff). `side` is the sprite's size
  (`AmbientBoats.size(hull)`: 116x44px and 80x28px, `down` / `up` the same turned), which run fitting uses;
  the unit test holds every picture to it.
  `ensureTexture()` only draws a key that is not already loaded, so real art replaces the placeholder by
  loading a sprite under the same key (keep it within `AmbientBoats.size(hull)`, or resize the `HULLS`
  pictures to match, since run fitting uses that size).
- **Testing** - both expose `cross()` to send one immediately (a no-op in a room with no track / no water):
  `game.scene.keys.GameScene.ambientTrains.cross()` / `.ambientBoats.cross(run, dir, livery)` (all optional;
  `run` is an entry of `ambientBoats.runs`, `dir` is `1` or `-1`; a livery whose hull does not fit the run
  is replaced by one that does). To make new water navigable, declare it in the room's `waterways` (above)
  from its generator; `AmbientBoats.WATER_TILE` is only for self-describing straight channel tiles like
  the moat. An ordinary pond is not a waterway.

### Streetcars: a room's `tramways` (issues #219, #245)

`AmbientTrains` only runs station liveries on `train-track*` rows. A tram in a street is declared instead, in the
room's config; with no `tramways` nothing is built, nothing runs and nothing is drawn. Every line declared today is
a shuttle that can be ridden (below): Sapporo's streetcar (Susukino's tram street, issue #219 stage 4, a shuttle
since #550: row 48 between the hedges, columns 2-53, one stop at the platform, column 22), Toyama's tram, and San
Franbourne's cable car (west of the avenue) and tram (east of it). Their generators write them
(`generate_sapporo.py`, `generate_toyama.py`, `generate_sanfranbourne.py`), as Toyama's writes its `waterways`. A unit test (`tools/tests/glows-trams.test.js`) holds every declared row to what can run:
a line `AmbientTrams.line` accepts, inside its room, with cars that are in `spriteMetadata` (so they are loaded),
and no two lines of a room sharing cells of a row.

```json
"tramways": [{ "row": 21, "from": 4, "to": 55, "sprite": "sapporo-streetcar_0_0",
               "speed": 160, "headway": 30, "stops": [14, { "x": 38, "dwell": 6 }], "dwell": 4 }]
```

- **`row`** is the rail row, in the room's own cells: the car's wheels stand on it (its art is drawn up from the
  bottom of that row, like a train on its track bed, so a 5x3 streetcar covers the two rows above too).
  **`from` / `to`** are the first and last rail cell; left out, they are the row's `tram-rail-h` / `tram-rail-cross`
  tiles (`AmbientTrams.RAIL`), so painting the rails is enough. Only a horizontal line exists: the car is side-on art.
- **`sprite`** is a loaded sprite key (it must be in `spriteMetadata` to be loaded; a line whose art is missing
  waits and tries again), or a list of keys taken in turn, one per trip. `speed` is px a second (default 160, 2.5
  cells), `headway` the seconds between one car finishing and the next setting off (30), `stops` the cells it
  stops at - the car's middle over the middle of the cell - each for `dwell` seconds (4) or its own.
- **One car is on a line at a time.** It runs west to east, waits `headway`, and the next runs east to west,
  mirrored (`flipX`). An end on the room's edge is open - the car comes in from off the map
  and leaves the same way; any other end is a terminus, where it fades in / out standing on the last of the rails
  (as the Palace train does at the end of its track). It pulls away from and draws up to a stop or a terminus.
- **`faces`** is the way the car's art is drawn heading: `"east"` (the default) or `"west"`. A car is mirrored only
  when it runs against its art (`AmbientTrams.flipped`), and its first trip heads the way it is drawn
  (`AmbientTrams.direction`), so the head lamp always leads. Both trams are drawn heading west (amber head lamp on
  the left); the cable car is symmetric.
- **A moving car is decoration, like a passing train**: it adds nothing to collision, never waits for anyone, and
  the player can stand in it. Its depth is `(row + 1) * 10 + 4` (`AmbientTrams.depthAt`) - with whatever stands on the rail
  row and one under a character there, so a player on the rails is drawn over the car as it passes through them,
  and one on the row behind is hidden by it. That is the passing train's level-crossing rule without its cap of
  48: a tram is in the street and sorts like anything else on it. Being in the world, it is under the day/night
  grade and darkens at night with the street.
- **At night a running car is lit** (issue #220): a soft warm glow along its windows and a small pale headlight
  on the end it is heading for - two tinted copies of the lamps' halo texture (`Glows.texture`, no art of their
  own), ADD-blended at depth 955 with the lamp halos. `AmbientTrams.lights(width, height, dir, GS)` gives them as
  offsets from the corner of the car's art: the window glow is on the centre line, so it is the same both ways,
  and the headlight is mirrored about it with the car (`x -> width - x`). They are on only while the room's lamps
  are (`DayNight.lights`: night outdoors), follow the car every frame, fade with it at a terminus, are hidden
  whenever the car is, and are destroyed with it.
- **The timetable is a pure function of time**: `AmbientTrams.line(def, layers, offset, cols)` normalises a
  declaration (and moves it to its district's place in a stitched city), `AmbientTrams.plan(line, opts)` lays out
  one trip as legs, `AmbientTrams.at(plan, ms)` says where the car is. `GameScene.update` advances it; the car is
  hidden whenever the camera cannot see it, so off screen only that arithmetic runs, and it still arrives on time.
- **Testing**: `game.scene.keys.GameScene.ambientTrams.cross(index, dir)` sends a car now (`dir` 1 east, -1 west;
  a shuttle starts over, standing at its first stop). Unit tests: `tools/tests/glows-trams.test.js`.
- **In the Studio and `play.js render`** every line is shown with its car at its first stop (`WorldModel.tramways`;
  "Studio" in `tools-play-test-studio.md`).

#### Shuttles: the cars you can ride (issue #245)

```json
"tramways": [{ "row": 16, "from": 4, "to": 27, "sprite": "sfb-cable-car_0_0", "shuttle": true, "name": "cable car",
               "stops": [11, 20], "speed": 192, "dwell": 5, "headway": 8 }]
```

- **`"shuttle": true` is one car that is always in the street.** Both ends must be termini (a shuttle with an end
  on the room's edge, or with a list of sprites, is not a line). It never fades: it stands at each terminus for
  `headway` seconds and runs back, the same car, mirrored. Its stops are snapped to whole cells (a car of an even
  number of cells cannot have its middle over the middle of one). **On entering the room it stands at its first
  stop**, drawn as its art is, so a town looks as it was authored until the car pulls away: the first stops are
  the cells the three vehicles used to occupy as map tiles.
- **A standing shuttle is solid** over the cells of its art - or, with `"rows": n`, over its lower `n` rows only -
  at a stop or a terminus: `AmbientTrams.carAt(x, y)`,
  asked by `CollisionSystem.checkCollision` for the player and NPCs alike (and skipped where there are no cars:
  `tools/world-model.js`, so `play.js`, and the unit tests - the terminal player sees open road). Moving, it is
  decoration like any other line and passes through whoever is on the rails. Only the cells stepped *to* are
  tested, so someone the car stopped on can step out.
- **Bump a standing shuttle and you are on board** (`src/TramRide.js`, called from `GameScene.checkNPCInteraction`
  after the NPC check). The car is not a tile, so this is not an `Interactions` rule. The player's sprite is hidden
  and kept at the car's middle on the rail row, and `gridX` / `gridY` are the cell under it, so the camera, chunk
  streaming, the district in the HUD and the map dot follow without knowing. It is free. The menu (ESC) still
  opens; the direction keys do not walk. **At a halt, up / down gets off on that side of the street** - onto the
  free cell nearest the car's middle (`TramRide.alightCell`), facing away from it - and on that side only: if it
  is blocked a toast says so and the rider stays (put off on the other side with the key still held, they would
  walk straight back into the car). The key that boarded does nothing until it is let go (`TramRide.step`).
  `name` is what the boarding toast calls the car ("On the cable car"); it defaults to "tram". A ride ends where
  the rider is if the room changes or the line is re-sent under them.
- **Walking into a standing car boards it, wanted or not.** Toyama's way south (columns 18-19) passes the stop
  (cells 19-23): on column 19, let go and press down again to get off on the south side; column 18 is clear.
- **`rows`: a tall car's roof over the kerb.** Sapporo's streetcar is 5x3 cells of art, but its roof row (46) is over
  the snowbanks along the back of the street, so it declares `"rows": 2`: only its body and wheels (rows 47-48) are
  solid and walked into, and a rider gets off beside them (`AmbientTrams.footprint`'s `rows`), never through the
  bank into the ramen alley on row 45. The street stays passable on row 49, the platform, while it stands.
  `"walled": "north"` (or `"south"`) tells the map check below that the side may be walled at a halt: at
  Sapporo's stop the north side is the bank, so up says there is no room and down gets off onto the platform.
- **What a shuttle needs of the map** (the same test holds it for every declared one): nothing solid on the cells
  it runs over (the rail row and the rows of its art above it, or its `rows`), every halt on whole cells, and beside
  every halt a walkable cell on the north side and one on the south (except a side it says is `walled`). A car's size in cells there is its `spriteMetadata`
  anchors' (`0.5 / anchorX` by `0.5 / anchorY`).
- **Two lines may share a row if their cells do not overlap**: San Franbourne's are split at the avenue, the cable
  car on the western rails and the tram on the eastern (which starts one cell in, clear of the traffic light drawn
  over the first rail). One line with both sprites taking turns was the earlier sketch; a car that fades out at a
  terminus cannot keep a passenger.
- **Not shuttles yet**: buses (there are bus-stop signs but no bus art) and Sendai's moored ferry (`AmbientTrams`
  is horizontal rails only) - issue #249.
- **Testing**: `tools/tests/tram-ride.test.js` (the ride and the collision rule); the browser regression's
  `tram-ride` and `phone-landscape-tram` checks ride the first shuttle declared with real keys and touches, and
  `tram-ride-sapporo` rides Sapporo's streetcar (a `rows` car, got on and off from its platform).

