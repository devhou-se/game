# The stitched city (TokyoCity)

How the six Tokyo districts are merged into one runtime room, and what every system and tool has to know about it.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

### Stitched cities: one continuous Tokyo (issues #40 / #41)

The region was rebuilt to the plan in [`tokyo-redesign.md`](tokyo-redesign.md) (#484, built by #504-#508); this file describes it as built, and wins where the two differ.

Tokyo, Market, Palace, Park, Shinjuku and Karuizawa (room KEYS: the player reads their display names, "Imperial Palace",
"Asakusa", "Marunouchi", "Shiba Park", "Karuizawa", issue #219 — see `name` in `maps-and-rooms.md`; Shinjuku's name is its key) are still six Tiled maps and six room keys in `config.json` — but at
load they are merged into ONE runtime room, `TokyoCity`, so you walk between them with no fade, no input
block and no reload, and the next district is on screen before you reach it. (Four are the ported maps; Shinjuku, the street of high-rises, is generated: issues #94 and #505, "Shinjuku is a district" below. Issue #68 deleted Machi, a made-up town west of Tokyo; issue #260 put Karuizawa, a real one, where it stood: see The west gate below.) Interiors and trains keep their fade.

- **Data** — config `cities`: `{"TokyoCity": {"name", "rooms": [{"room", "x", "y"}...], "drop", "patch", "backdrop"}}`.
  `rooms` lists the districts with their world-cell offsets, copied from `../devhouse.world` (not deployed)
  by **`python3 tools/sync_cities.py`** (`--check` exits 1 on any disagreement; `tools/make_worldmap.py`
  runs the check first, even when the map art is `custom`, and at boot `CityStitcher.plan` re-checks the offsets against `assets/map/world-map.json`
  — a city that fails is reported with `console.error` and its districts stay separate rooms). The list
  ORDER matters: a later room owns the cells it overlaps with an earlier one (Tokyo/Market share a column,
  Market/Palace a row, Park/Tokyo five rows and Park/Market and Park/Palace four columns since #506,
  Shinjuku/Tokyo three columns), and the loser's tiles and
  colliders there are left out. Shinjuku/Tokyo is the first overlap where the two maps disagree on what is
  walkable (Tokyo's column 0 is a fence, Shinjuku's column 34 pavement): the city plays the owner's, and the
  loser's own map there is only what `?stitch=0` plays.
  `drop` removes art a neighbour already draws; no city uses it since #504 (it hid Park's `tokyo-tower-feet`, the
  copy of the old Palace tower's base).
  `patch` = `{district: {layer name: {"x,y": tile | null}}}` (district cells) touches up single tiles in
  the stitched room only, without editing the map: both crossroads on Park's north road (the avenue in front
  of the palace) are opened, Park `Floor` (0,0), (1,0), (54..56,0), (56,1), (56,2) `road-plain`, Market's
  south road runs on into the east one over (57..58, 0..2), and the pavement south-east of it turns the
  corner on (57,3), (58,3), (58,4) (#506). Anything that changes where you can STAND belongs in the
  district's own map instead: `findWalkableNear`, `?stitch=0`,
  `tools/play.js` and `tools/blog_to_npc.py` read the district data and never see a patch.
- **Merge** — `src/systems/CityStitcher.js` (`build`): layers, objects, signage and door transporters are
  translated into merged cells (the union's top-left is 0,0 — Karuizawa is at 0,8, Shinjuku at 48,1, Tokyo at
  82,1, Market at 140,0, Palace at 140,47, Park at 85,42); the 35 hidden seam transporters (target = a sibling district) are dropped; `RoomManager.rooms`
  gets the city next to its districts, which stay as data and are never entered. **`config.rooms` is not
  touched** — it still has exactly the authored rooms, so `tools/blog_to_npc.py`, the world map, the
  generators and the seam transporters themselves are unchanged.
- **Coordinates** — everything authored stays district-local. `roomManager.resolve(room, x, y)` maps a
  legacy `('Market', x, y)` to the city room (used by `applyRoomSwap`, so konbini exits, the station exit,
  train arrivals and map travel land correctly with no data edits; by `syncNpcPresence` for NPC homes and
  dated-state positions; by the player start). The inverse is `roomManager.localize(x, y)` /
  `districtsAt(x, y)` and **`roomManager.currentDistrict()`** — use that, not `currentRoom`, for anything
  per district: the HUD name (updates as you cross), `AchievementManager` (painted and counted per district
  in district cells, so old saves stay valid; a shared cell counts once, for its owner), the map's "You"
  marker and NPC dots (`roomManager.npcsIn(room)`), debug flags. `npc.homeRoom` is an NPC's district and its
  wander box is clamped to it. Code that scans `rooms[currentRoom].layers` (shop, fishing, glows, ambient
  traffic, clocks) just works: the city's layers are the merged ones.
- **The woods** — the union is not a rectangle and the camera is clamped to its bounding box, so every cell no
  district covers is filled by `CityStitcher.buildBackdrop` from config `backdrop`: grass, unevenly spaced
  trees, shrubs, and the missing kerb of Shiba Park's west road (`edges`: city column 84, rows 47-82, and
  the `road-corner-sw` at row 83). Since #506 no line is carried into the wood: Marunouchi's railway ends
  under Tokyo Station's west wing, inside its own map, so Tokyo's backdrop has had no `extend`,
  `extendClear` or `extendStop` since #508 (those carry a railway that reaches a district's edge on through a
  cutting `extendClear` cells wide, stopping `extendStop` cells short of another district; Hokuriku, Kansai
  and Hokkaido use them). It is scenery: `RoomManager.checkBoundary` only admits
  district cells. Backdrop layers are named `Backdrop ...`, never `Floor`.
- **Depth** — Y-sorted depth is 10 per row, and 86 rows would climb past the name labels (900) and the HUD
  (1000), so a city has a `depthScale` (0.97). Anything Y-sorted must go through **`roomManager.yDepth()`**
  (tiles, signage, characters and the ambient train do).
- **Performance** — `RoomManager.loadFloorTiles` indexes every tile as a record (`tileRecords`: cell, key,
  depth, pixel bounds) and collision as a set (`blockedCells`; `CollisionSystem` does one lookup per cell
  instead of scanning every sprite). In EVERY room (stitched or not) a collision layer's `gk_blank` markers
  feed that set only: they are not records and never get a sprite (issue #148 — it was 2,440 records in the
  city, 858 sprites in the old Tokyo room, 37 in a konbini); the debug overlay and inspector read colliders
  from the set. Anything else painted on a collision layer still blocks and is drawn. A city (~16k tiles
  with the woods) is **streamed**: records are bucketed in 4-cell chunks (`buildChunks` — every room is
  bucketed, `Occlusion` looks art up by place through `artNear`) and only those within 3 cells of the view
  — and of the point the camera follows, which is above the player while it looks up at a landmark
  (`LandmarkView`, see Small Viewports and Touch) —
  have a sprite (`updateStreaming`, every frame; retired sprites are pooled OFF the display list), about
  1,000 at a time versus ~3,500 for the old Tokyo room. `floorSprites` is therefore "the sprites that exist
  now" — read `tileRecords` / `standingArt()` when you need the whole room (AmbientBoats does). Night lamp
  halos are culled the same way (`DayNight.cullGlows`).
- **The city's index is kept** (issue #175) — a streamed city's records, `blockedCells` and chunks are the
  same on every visit, so `loadFloorTiles` builds them on the first entry and keeps them in
  `roomManager.tileIndexes`; leaving a konbini or a station afterwards only spawns the sprites of the chunks
  in view (the swap went from 18 ms to 8 ms, 73 ms to 32 ms on a 4x-throttled CPU). `clearFloorTiles` hands
  kept records back with no sprite and no Occlusion fade. Only a stitched, streamed room is kept
  (`RoomManager.keepsIndex`): with `?cull=0` or `?stitch=0`, and in every other room, each entry rebuilds as
  before. A kept index is used only while the room object, its layer list and each layer's tile table are
  the same objects (`RoomManager.indexFits`) — stitching again or giving a room new layers / a new tile
  table rebuilds it; code that changes a tile of a live room IN PLACE must call
  `roomManager.forgetTileIndex(roomKey)` (nothing in the game does; the studio and editor never run
  `loadFloorTiles`).
- **Bumps are a lookup** (issue #145) — what a blocked step opens (shop / pond / clock) comes from
  **`roomManager.interactionAt(x, y, group)`**: the room's interactive cells are indexed once, on the first
  bump after a room load (`Interactions.index`: cell -> interactions, footprints expanded; thrown away by
  `clearFloorTiles`), so a bump costs the same in a konbini and in the city (0.002 ms; the scan it replaced
  was 7.5 ms, 30 ms on a 4x-throttled CPU). A held key against a wall therefore asks every frame again in
  every room — the 150 ms throttle the stitch added is gone. `Shop`, `Fishing` and the clock check all go
  through it; do not call `Interactions.find` (a full scan) from per-frame code.
- **Systems that re-read the room** — `TrafficLights` rebuilds its signal list whenever `floorSprites` is
  replaced (every chunk change), so signals streamed in are put on the current phase before they scroll into
  view and its night glow follows them; `UIScale`'s overlay camera re-filters the display list every frame it
  is up, which covers sprites coming back from the pool; `Intro.whereFriendsAre` reads the cast from config per district (`Trips.membersByRoom`) and names
  "here" with `roomManager.currentDistrict()` (a district's own `rooms[...].npcs` is empty once it is
  stitched — ask `roomManager.npcsIn(room)` for live NPCs).
- **Tools** (issue #144) — `tools/world-model.js` (shared by `tools/play.js` and `/studio/`) loads
  `src/systems/CityStitcher.js` and calls `RoomManager.stitchCities` — the same two functions the game's
  `setupCities` runs — so the tools hold the room the game plays, not a second implementation of it.
  `play.js` walks the city continuously (`goto Market 5 24` from Tokyo; a step that changes district says
  `walked from Tokyo into Market`), always speaks DISTRICT coordinates (`where` = `Market 5,24 (TokyoCity
  111,24)`; `look` rules its map in the district's cells, so a neighbour's cells are negative or past the
  edge; sessions are saved as district + cell), `check` surveys the stitched world AND then the separate
  rooms (problems only the fallback has are tagged `[--stitch=0]`, so the seam transporters stay guarded),
  `lint` with no room lints every district and then `TokyoCity` (floor holes anywhere in the bounding box,
  colliders lost to an overlap, a `patch` gone wrong; `Backdrop ...` layers are scenery and are not linted
  as objects), `lint <District>` is unchanged, `render TokyoCity out.png` draws the city with its woods,
  and `reach` prints the walkable cells of every room as JSON. `--stitch=0` (play.js) / `?stitch=0`
  (studio) give the six rooms joined by the 35 seam transporters, i.e. what the game's `?stitch=0` plays.
  `tools/blog_to_npc.py` has no node at hand, so it carries a ten-line port of "who sits where, later room
  owns the overlap" (`city_districts` / `city_reachable`); `tools/test_blog_to_npc.py` pins it to
  `play.js reach` for every cell of every room.
- **The west gate leads to Karuizawa** (issues #147, #68, #260, #505, #508): a two-cell gate in the city's west
  fence. #147 paved it in Tokyo's west fence (Tokyo cells `(0, 41..42)`, a brick apron between a lantern pair)
  for the dirt path from Machi; #68 deleted that town and fenced the gap; #260 opened it again for the road to
  `Karuizawa`, the 48x40 district at world cell `(-48, 8)`. #505 rebuilt Shinjuku between them, so the gate is
  now **Shinjuku's** west end, `(0, 41..42)`, the same two rows (Shinjuku's row n is Tokyo's; Karuizawa's rows
  34-35 are Shinjuku's 41-42): plain brick (`flat-grey-brick-autotile_center`) with hidden seam transporters to
  Karuizawa `(44, 34..35)`, whose gate cells `(47, 34..35)` lead back to Shinjuku `(3, 41..42)`. Shinjuku lays
  the lantern pair and the barrier on its own side, since the overlap hides Tokyo's. Tokyo's own map keeps its
  gate as it was (plain brick at `(0, 41..42)`, the fence at `(0,40)` and `(0,43)`, the junction box with
  `road-corner-sw` at `(2,43)`); its two transporters now lead onto Shinjuku's avenue, `(33, 41..42)`, and
  are pinned by `generate_shinjuku.py`; nothing else of Tokyo's ported map is written, and
  `generate_karuizawa.py` writes nothing outside Karuizawa. Karuizawa's two gate cells are the kerbed west
  end of the same brick (`flat-grey-brick-autotile_corner-nw` over `_corner-sw`, #508), where it turns to the
  dirt road, and the fingerpost inside, at `(44,32)`, says "east, through the gate: Shinjuku, then Tokyo".
  The city is 199x86 (to Shiba Park's south edge): Karuizawa's column 0 is the west edge, Shinjuku's column 0 is merged column 48, Tokyo's column 0 is 82. Karuizawa has no `train-track*`
  tile and must not get one above world row 50: the ambient train runs on the topmost track row of the whole
  city room. It is a place of its own on the Map (`places.Karuizawa`, `minor`; see Karuizawa in
  `landmarks-and-towns.md`).
- **Road junctions are plain boxes** (issue #179): the port drew every three-cell road straight through
  each junction, so a joining road's mouth was closed by the other road's kerb and its centre line ran
  on into the junction. **`python3 tools/square_junctions.py`** lays each of the fifteen 3x3 boxes in
  Tokyo, Market, Palace and Park the way #147 laid the west gate: `road-plain` throughout, the kerb along a
  CLOSED side (the far side of a T, the outside of a bend), a two-kerb `road-corner-*` where two closed
  sides meet. `JUNCTIONS` lists them per district (top-left cell + closed sides); a box may hang over
  the map edge - the Tokyo/Market road is half in each map - and the neighbour's entry lays the rest.
  Sides are as the district reads on its own (`?stitch=0`): Park's top row is a kerb there, and
  `cities.TokyoCity.patch` opens it (the patch cells above) where Tokyo's, Shinjuku's and Market's roads
  run in. Park's own map has the T where Marunouchi's south street ends on its east road (`(54,23,'W')`,
  with the street's last two cells as an `ARMS` entry, #506), and Palace's the bend at its south-east
  corner (`(54,18,'SE')`). Park's west road is half in the woods, so `cities.TokyoCity.backdrop.edges` gives it its kerb
  beside `road-plain` as well and a `road-corner-sw` beside the bottom kerb. Idempotent; a new junction
  is one more entry (then `config_to_tiled.py` for the districts and `make_worldmap.py`).
  `ARMS` in the same tool lays a stretch of an east-west road the port paved over as road (issue #194:
  two cells of brick across the avenue either side of the Tokyo/Market crossroads).
- **The east road is the edge of the city** in Market and Palace (issue #240; since #506 Park's east road is
  the avenue beside Marunouchi, and the city's east edge south of Market is Palace's): the port ran every east-west road of Market,
  Palace and Park on across the pavement east of the east road, two cells to the edge of the map and
  nothing, so that road read as four crossroads. A road leaves a junction only if it leads somewhere:
  those four boxes are closed on the east (`Market` `(54,3,'NE')` and `Park` `(54,39,'SE')` are bends
  with a `road-corner-*`, `Market` `(54,42,'E')` and `Park` `(54,0,'NE')` carry the kerb straight
  down), and `PAVEMENT` in the same tool lays the stubs as the two-cell pavement they cut through
  (`edge-w` by the kerb, `edge-e` on the map's edge; round a bend the outer corner is a `corner-*` and
  the inner one `center`, as at Tokyo's western bends). Since #506 Palace's south-east box is a bend,
  `(54,18,'SE')`, with a two-row fenced pavement round it on rows 21-22, and Palace keeps its half of
  Park's T with the south street (`(-1,18,'W')`, issue #247): its west road comes into it from the north
  and runs on out of the bottom of the map. The three one-row side lanes across that pavement
  (`road-2-tile-vertical`, Market rows 15, 24 and 32) are not junctions: the kerb passes them.
- **Shinjuku is a district** (issues #94, #505): Market and Palace had no free street front for a street of
  high-rises, so the towers have a district of their own. #94 put it in the wood south-west of the palace, a
  dead end off the Palace/Park road; #505 rebuilt it to the redesign's plan (`tokyo-redesign.md`) directly
  west of `Tokyo`: `Shinjuku`, 37x46, at config offset `(0,1)` (`devhouse.world` `0,64`), last in
  `cities.TokyoCity.rooms`, with `Tokyo`, `Market`, `Palace` and `Park` slid 34 cells east to make room
  (offsets `(34,1)`, `(92,0)`, `(92,47)`; Park then `(92,65)`, moved to `(37,42)` by #506; in
  `tools/tokyo.py`'s city cells, whose `(0,0)` is Karuizawa's corner: Karuizawa `(0,8)`, Shinjuku `(48,1)`,
  Tokyo `(82,1)`, Market `(140,0)`, Park `(85,42)`). It is
  generated (`tools/generate_shinjuku.py`, in `check_generators.py`; "Shinjuku" under Tokyo in
  `landmarks-and-towns.md` has what stands there). The old site is Shiba Park's since #506.
  - **How it joins.** Its last three columns (34-36) lie over Tokyo's first three (0-2) and it owns them:
    Tokyo's west pavement and the west road's kerb, drawn again by Shinjuku (with Tokyo's west-crossing
    signal; Tokyo's fence and gate lanterns there drop out). Tokyo's south road (rows 41-43) runs on west
    through column 36 as Shinjuku's avenue to the Karuizawa gate, and Tokyo's west zebra (rows 22-23) lands
    on Shinjuku's promenade.
  - **The seams** (`tools/tokyo.py` `seams`): `Shinjuku` `(36,41..43)` to `Tokyo` `(3,41..43)`, the first
    cell east of the overlap; `Tokyo` `(0,41..42)` to `Shinjuku` `(33,41..42)`, the first cell west of it;
    and the gate's two each way with Karuizawa (above). Tokyo is a ported map, so its seams (these two, and
    the three into Park, below) are pinned by the generator (`roomgen.pin`). With `?stitch=0` Shinjuku is a room of its own; the avenue's three
    cells at its east edge are the way to Tokyo, the gate the way to Karuizawa. Tokyo's west zebra has no
    seam: unstitched, Tokyo's fence is there.
  - **Shiba Park** (#506) sits directly south of Tokyo, its north road the avenue, its west road Tokyo's west
    road carried south past Shinjuku's kerb cells `(36,44..45)`. The palace crossing has a seam each way:
    Park `(26..28,0)` -> Tokyo `(29..31,40)`, and Tokyo's fence gap `(29..31,45)` -> Park `(26..28,3)` (#507).
    Its seams with Tokyo and Palace are in `tools/tokyo.py` too and pinned by `generate_shinjuku.py` ("Shiba Park and Marunouchi" in
    `landmarks-and-towns.md`).
- **`?stitch=0`** is the safety valve: no cities, the districts are separate rooms joined by the fade
  transporters exactly as before. `?cull=0` keeps stitching but creates every sprite (for measuring).
- **The second city** (issue #68): `HokurikuCity` stitches Kanazawa, Shirakawa-go and Toyama (see
  "Hokuriku" in `landmarks-and-towns.md`). Nothing in the stitcher, `RoomManager`, the tools or the blog
  pipeline is Tokyo-specific - every one of them loops over config `cities` - so the second city needed no
  code change; `tools/tests/kanazawa.test.js` walks it stitched and with `--stitch=0`. A city's key sorts
  into config order (`HokurikuCity` before `TokyoCity`): do not read "the city" as the first entry.
- **The third city** (issue #255): `KansaiCity` stitches Osaka, Himeji, Okayama, Nara and Lake Biwa (see "Kansai" in
  `landmarks-and-towns.md`), again with no code change. It is the first city planned to GROW: its layout
  module (`tools/kansai.py`) places five districts and names the ones built, a generator closes an edge
  whose neighbour is not built yet, and `cities.KansaiCity.rooms` lists only the built ones. It began as
  two districts; Okayama (issue #267) was the first added, west of Himeji, and moved nothing: the city
  grew from 94x46 to 138x46 and its (0,0) is Okayama's corner of the union now, so a CITY cell of Himeji
  or Osaka is 44 columns further east than it was (district cells, which is what is authored, did not change).
  Nara (issue #268) was the second, east of Osaka: it moved nothing either (the union's (0,0) stays
  Okayama's corner), and the city was 190x46 with four districts. Lake Biwa (issue #380) was the third and
  last, north of Nara (joined by the towpath on Nara's north edge, the first top/bottom seam of the city):
  it moved nothing, and the city is 198x76 with all five. Being wider than Nara, it made Osaka's railway the
  first line in a city to stop short of the city's edge (`extendStop`, below and in "Kansai").
  `tools/tests/kansai.test.js` walks it stitched and with `--stitch=0`. A town that used to be a room of its
  own becomes a district this way: the room the game plays in Osaka is `KansaiCity` now, and code or a test
  that wants "a town that is not stitched" must not use Osaka (Sendai is one).
- **The fourth city** (issue #444): `HokkaidoCity` stitches Sapporo, Route 12 and Asahikawa (see "Hokkaido" in
  `landmarks-and-towns.md`, layout in `tools/hokkaido.py`), with no code change. The three sit side by side
  with the tops level, so the rail corridors are one line and the passing train (which runs the topmost track
  row) crosses all of them. Route 12 is a district that is not a town: a path through a wood between the two,
  so that neither town's streets have to meet the other's (the joined streets of #494 and #513 are gone). It
  has no dot on the Map (`Places.of` finds Sapporo through its seam). Its backdrop is snow, and carries
  Sapporo's tram street on to the city's edge. The city is 126x51, Sapporo at world cell (4,-59), Route 12 at
  (60,-59) and Asahikawa at (88,-59). `SapporoStation` is the city's one station: Asahikawa's
  train was retired (issue #446), as Hokuriku's and Kansai's small places have none. `tools/tests/hokkaido.test.js`
  pins the offsets and walks it stitched and with `--stitch=0`; neither Sapporo nor Asahikawa is "a town that is not stitched" any more.
- **Adding a district / a second city**: place the map in `devhouse.world` so the shared road lines up,
  add it to `cities.<City>.rooms`, run `tools/sync_cities.py` and `tools/make_worldmap.py`. Keep the hidden
  seam transporters in the maps — `?stitch=0` (and `play.js --stitch=0`, which `play.js check` runs too) still use them.
