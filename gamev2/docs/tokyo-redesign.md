# Tokyo: the redesign plan (#484; plan #503, built by #504-#508; done)

Where every district of the Tokyo region goes, where Tokyo Tower and Tokyo Station stand, the links between
the districts, the path-safety rules and the order the tickets run in.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

**Built** (#504-#508): the region is as planned. `stitched-city.md` and `landmarks-and-towns.md` describe the
rooms as they are and win where they differ; this file is kept for why the region is laid out so and for the
path-safety rules later Tokyo work holds to. **Fixed** meant a ticket might not change it. A **target** was
the cell the plan was drawn with: the ticket's own design might shift it, but not change what it is or which
side of what it stands on. Each ticket rewrote the docs for what it built and marked its part here done.

Coordinates are a district's own cells unless they say **city** (the stitched room `TokyoCity`, top-left 0,0)
or **world** (`devhouse.world` pixels / 64). Room keys are not display names: the key **`Tokyo` is the
Imperial Palace** and the key **`Palace` is Marunouchi** (Tokyo Station's district).

### The idea and the geography

#484: the region reads as things dropped in over time. Shinjuku is a dead-end street in a wood, Tokyo Tower
stands in the road in front of Tokyo Station, and the Imperial Palace's front gate faces a fence. The owner
asked for a redesign that is cohesive and roughly true to real Tokyo, with the tower moved, and likes the
`Tokyo` district and the `Market` layout as they are.

**The Imperial Palace is the hub and every district sits on its real bearing from it** (the east side turned
about 45 degrees clockwise, as it already is: Asakusa due east, the station south-east).

| Real place, bearing from the palace | Planned |
|---|---|
| Asakusa, north-east | `Market`, east. Kept. |
| Tokyo Station / Marunouchi, east | `Palace`, south-east, under Asakusa. Kept. |
| Shiba Park and Tokyo Tower, south | `Park`, moved to directly south of `Tokyo`; the tower inside it. |
| Shinjuku, west | `Shinjuku`, rebuilt directly west of `Tokyo`. |
| Karuizawa, far north-west | `Karuizawa`, west of Shinjuku, most of it north of the avenue. Kept. |

Why this works with little rebuilding (read from the maps):

- `Tokyo`, `Market`, `Palace` and `Park` are the same module: a block inside a ring road. `Park` moved to
  3 columns east and 41 rows south of `Tokyo`'s corner lands with its west road on Tokyo's west road (Tokyo
  columns 3-4), its east road on the avenue between Tokyo and Market (the same three columns `Palace`'s west
  road is on), and its north road on Tokyo's south road (Tokyo rows 41-43), which is already one road with
  Market's south road. Tile for tile the kerbs, centre lines and pavements agree. So **Park moves without one
  of its cells changing coordinates**: its doors, interiors, NPC stands and the Devhouse stay valid.
- That makes a 2x2 core with a loop (palace, Asakusa, station, park) and one crossroads where all four meet,
  and the palace's south crossing leads into the park instead of to a fence.
- Tokyo's south road, carried west, is Shinjuku's avenue, and the road to Karuizawa leaves from its west end.
  Shinjuku becomes a street you walk through, not a spur. (Really: Shinjuku-dori runs from the palace moat
  west to Shinjuku.)
- Overlaps do the joining, as Palace/Park do today: a later room in `cities.TokyoCity.rooms` owns shared
  cells, so Park (after Tokyo) hides Tokyo's south fence and Shinjuku (last) hides its west fence, and the
  `Tokyo` map is hardly edited.

Two consequences, decided here:

- **The railway ends at Tokyo Station.** With Park west of Marunouchi the line cannot carry on west. Tokyo
  Station is the real terminus of the Shinkansen lines, and `AmbientTrains` already handles a closed end (the
  train fades on the rails there), here behind the station's roof line.
- **`Park` is named Shiba Park**, the real park the tower stands in (only real places). The key stays `Park`.

Rejected: leaving Park south-east with the tower in it and moving only Shinjuku (an L-shaped city, the tower
south-east of the palace, the palace gate still facing a fence); Park nine rows lower with the railway cutting
kept between palace and park (Park could not share the avenue, and the gap would need a district of its own).

### District map (fixed)

```
city x 0          48        82 85                     140               199
y  0                                                   +-----------------+
   1              +---------+-------------------------+  Market          |
   8  +-----------+ Shinjuku|  Tokyo (Imperial Palace) | (Asakusa)       |
      | Karuizawa |         |                          |                 |
  42  |     gate =+== the avenue ==+== palace crossing =+= crossroads ===|
  47  +-----------+---------+  Park (Shiba Park)       +-----------------+
                            |   Tokyo Tower (SW)       | Palace (Marunouchi)
  70     wood               |                          +-- Tokyo Station-+
  86                        +--------------------------+   wood
```

| Key (display name) | Size | Today, world | Planned, world | Planned, city | Verdict |
|---|---|---|---|---|---|
| `Karuizawa` (Karuizawa) | 48x40 | (-48, 8) | (-48, 8) | (0, 8) | keep the map; its gate now meets Shinjuku |
| `Shinjuku` (Shinjuku) | 34x36 -> 37x46 | (24, 51) | (0, 1) | (48, 1) | move and rebuild |
| `Tokyo` (Imperial Palace) | 59x46 | (0, 1) | (34, 1) | (82, 1) | keep; edges only |
| `Market` (Asakusa) | 59x48 | (58, 0) | (92, 0) | (140, 0) | keep, untouched |
| `Palace` (Marunouchi) | 59x22 -> 59x23 | (58, 47) | (92, 47) | (140, 47) | keep in place; tower leaves, line ends, south edge finished |
| `Park` (Park -> Shiba Park) | 59x44 | (58, 65) | (37, 42) | (85, 42) | move; insides kept cell for cell; gets the tower |
| `TokyoCity` | 165x109 -> 199x86 | | | | key kept; `rooms` order kept |

- **No room key is renamed**, and no interior key either (`LobbyShinjuku_9_20..9`, `LobbyPalace_49_13..2`,
  `KonbiniPark_25_7`, `KonbiniPark_34_24`, `ShrinePark_41_13`, `PagodaPark_34_17`, `DevhouseTokyo*`, `TokyoStation`, `ShopKaruizawa_18_32..3`;
  the konbini and the hall are keyed by their door cell, issue #531, which stays district-local, so they keep their keys).
  The only name change is Park's display name, `Park` -> `Shiba Park`.
- Every Tokyo map but Karuizawa slides 34 cells east in `devhouse.world`, so the city grows into its own
  footprint and not into Lake Biwa and Nara (world x -106..-60), which `make_worldmap.py` wants clear of the
  city's box. The new box is world x -48..151, y 0..86; Sendai (y up to -2) stays clear. Kansai's entries in
  `devhouse.world` are not touched.
- `cities.TokyoCity.rooms` order stays `Tokyo, Market, Palace, Park, Karuizawa, Shinjuku`. Owners of the
  overlaps: **Park** owns Tokyo rows 41-45 (columns 3-58), Market (0..3, 42..47) and Palace columns 0-3;
  **Shinjuku** owns Tokyo columns 0-2. Park must own its overlaps: Tokyo's fence row would otherwise hide the
  7-Eleven and pagoda anchored on Park row 4.
- The wood south of Marunouchi (city x 144..198, y 70..85) and south of Shinjuku and Karuizawa stays
  backdrop. Nothing in this series builds there.

### Tokyo Tower and Tokyo Station (#504, built)

- **Tokyo Tower: moved from `Palace` (8,6) to `Park`, in the round dirt plaza in its south-west**, top-left
  `(8,17)`: feet on rows 30-31, three plaza rows in front of them, the mast ending a row under the Devhouse.
  The real tower stands in Shiba Park, south of the palace and south-west of the station; Park moves whole in
  #506, so these cells stand. Built:
  - one sprite, wholly in Park, from the `tokyo-tower` prefab stamped once (`stamp_prefab.py`; Park is a
    ported map). Its colliders are the old ones: the waist (9..14, 29) and the feet (8..9, 30), (14..15, 30),
    (8, 31), (15, 31); the cells between the legs are open. Park's `tokyo-tower-feet` copy and
    `cities.TokyoCity.drop` are gone (the palette slot stays);
  - the plaza behind the base is planted: eight `shrub-large` in a stepped bed, (10..13, 23..24) and
    (9..14, 25..28), the cells where `Occlusion`'s sample points say someone would be hidden; the sakura at
    (7,31) went so the walk round the west foot stays open;
  - the path from the Devhouse lot stays open: the tower fades over its seven cells under the upper decks,
    (11..12, 19..20), (12, 21), (11..12, 22) (`occlusion.md`: colliders are not for walk-behind strips). Were
    a fade there unwanted, `shrub-large` at (11,19) and (11,21) and nine `Floor` cells re-laid as gravel would
    close it;
  - the `LANDMARKS` standing cell is in front of the feet, (12,32), not between them, where #500's door is
    (built: `landmarks-and-towns.md`, "Tokyo Tower's Foot Town and Main Deck");
  - Palace lost the tile at (8,6) and the colliders (9..14,18), (8..9,19), (14..15,19), (8,20), (15,20);
    Park lost the tile at (8,0) and the colliders (9..14,0), (8..9,1), (14..15,1), (8,2), (15,2).

  `landmarks-and-towns.md` ("Tokyo Tower's site") has the commands; `tools/tests/tokyo-tower.test.js` holds it.
- **Tokyo Station: stays at `Palace` (7,2)**, door (27,9). Marunouchi is already where the station belongs
  (east side of the palace, under Asakusa), the sprite is centred on its block, and its forecourt and
  colliders are pinned by tests (#259); with the tower gone the forecourt is clear. #504 changed nothing of
  the station itself, its train stop or post 480 on its platform.
- Both stay in `game.lookUp.sprites`. `districts.py` descriptions: Marunouchi dropped "Tokyo Tower on the
  skyline"; Park's is Shiba Park's (the tower in its round garden, gravel walks and trees, the shrine, pagoda
  and bell, the Tokyo Devhouse). `rooms.Park.name` is `Shiba Park`, and the district name with it (room key
  `Park`, district key `park` kept); Park's konbini, shrine and pagoda interiors name it.
- #500 (doors and interiors for the Tokyo landmarks) ran after #504, since the tower's door is at its new
  site; it is built (`landmarks-and-towns.md`, "Tokyo Tower's Foot Town and Main Deck").

### Each district

- **`Tokyo`** (Imperial Palace) - keep. Its own map changes only for `?stitch=0`: the two gate cells
  `(0,41..42)` lead to Shinjuku instead of Karuizawa (#505), and three fence cells `(29..31,45)` open below
  the south crossing as the seam to Park (#507, built: they lead to Park `(26..28,3)`, the pavement at the
  zebra's foot, because Park `(26,4..6)` is the 7-Eleven's wall). devhouse 2's four homes moved from the
  avenue's centre line to the pavement, `(16|21|24|26, 40)` (#507). Stitched, its columns 0-2 are Shinjuku's
  and its rows 41-45 Park's.
- **`Market`** (Asakusa) - kept, not edited. #507 checked both crossroads on the avenue and the pavement where
  Market, Palace and Park meet, cell by cell in the stitched city: they read right, and
  `tools/tests/tokyo-links.test.js` pins them.
- **`Palace`** (Marunouchi, #506, built) - 59x23. The track and its colliders are removed from columns 0-6,
  the cone at (2,4) with them, so the line (columns 7-58 of row 3) ends under the station's west wing and the
  east end still runs off the city's edge; only the east road crosses it. Row 22 is added: the south street
  has a two-row pavement with `fence-barriers_1_2` and colliders on (4..58, 22), like every outer edge, and
  the west road runs on down (0..1, 22). The south-east box is a bend (`square_junctions.py`
  `(54,18,'SE')`, `PAVEMENT` round it); the lanterns at (37,20..21) and (40,20..21) that flanked Park's torii
  are gone. The station, forecourt, two office blocks, their lobbies and the NPC home (21,13) did not move.
- **`Park`** (Shiba Park, #506) - moves; nothing inside the ring road changes but the tower (#504). Its north
  road is now the avenue in front of the palace and takes over what Tokyo's hidden rows drew: the zebra on
  Park columns 26-28, rows 0-2 (Tokyo columns 29-31) and the signal south of it. Its east road is the avenue
  beside Marunouchi and needs the T-junction with Marunouchi's south street at `(54..56, 23..25)`, closed on
  the west. Its torii at (36..38, 0..3) stays, now a gate on the avenue. Where a neighbour's road runs into
  Park's edge, Park's own map keeps reading right on its own and `cities.TokyoCity.patch` opens it in the
  city, as today. Built (#506): Park at world (37,42) by offset alone; the zebra on (26..28, 0..2) and the
  signal at (29,1); the T-junction at (54..56, 23..25) with the street's two cells (57..58, 23..25) as road to
  Park's east edge and the pavement turning into it; the patch is Park `Floor` (0,0), (1,0), (54..56,0),
  (56,1), (56,2) `road-plain`, (57..58, 0..2) the avenue's three road rows, and the pavement corner
  (57,3), (58,3), (58,4). The overlaps drop Tokyo's zebra, signal and fence there, and two lanterns, Market's
  at (2,45..46) and Palace's at (2,0..1).
- **`Shinjuku`** (#505) - a new 37x46 room on Tokyo's rows (its row n is Tokyo's row n). Fixed:
  - column 36 is Tokyo's column 2, the west road's west kerb: rows 0-1 pavement, row 2 `road-corner-nw`,
    rows 3-40 `road-edge-left` (with `crossing-v-left` on 22-23), rows 41-43 `road-plain`, rows 44-45
    `road-edge-left` (Park's west road runs on south beside it). Columns 34-35 are the pavement Tokyo's
    columns 0-1 were, with the west crossing's signal at (35,19);
  - the avenue is rows 41-43, from column 36 west to a capped turning box, pavements on rows 39-40 and 44-45;
  - the gate to Karuizawa is the two brick cells `(0..1, 41..42)` on the west edge, the only open cells
    there;
  - nine towers, each with its lobby (`generate_houses.py --lobbies Shinjuku`); the city kit's sprites, no
    new art; no `train-track*` tile; no bins.

  Built (#505): five towers with their feet on row 38 facing the avenue (midrise-apartment, -blue, -glass,
  -apartment, -yellow, west to east) and four on row 20 facing a brick promenade on rows 21-24 that runs east
  to the pavement at Tokyo's west crossing (highrise-apartment, -glass, -blue, -yellow), so every
  `LobbyShinjuku<n>` kept its kind of tower; `sakura-small` along the promenade; a two-cell west walk
  (columns 2-3) joining the promenade to the avenue, so the avenue's towers stand in a ringed block; the
  turning box on columns 2-4 with the bus bay at (4,40); the zebra on columns 22-23 and two signals on the
  avenue; Tokyo's lantern pair at the gate and its barrier down column 0 and along row 45; wood elsewhere.
  The layout and seams are `tools/tokyo.py`; `generate_shinjuku.py` pins Tokyo's seams (the gate's two, and the
  palace crossing's three, #507), and Park's and Palace's (#506).
- **`Karuizawa`** - the map is kept. `generate_karuizawa.py` stopped writing Tokyo's two gate cells and points
  its own gate at Shinjuku (#505, built). World y stays 8, so its rows 34-35 are Shinjuku's rows 41-42. Built
  (#508): the fingerpost says "east, through the gate: Shinjuku, then Tokyo"; the gate's two brick cells
  `(47,34..35)` are the kerbed west end of Shinjuku's pavement (`flat-grey-brick-autotile_corner-nw` over
  `_corner-sw`); the larch road's description names Shinjuku's avenue; `karuizawa.test.js` and the docs
  follow the built city.
- **`TokyoCity`** - key kept, `rooms` order kept. `drop` removed (#504); `patch` rewritten for Park's new
  neighbours (#506, built: 16 cells, above); `backdrop.edges` kept (Park's west kerb south of city row 46 is still drawn by it);
  `backdrop.extend*` unused once the line ends at the station, removed (#508, built).

### Links

What the player walks, and the hidden seam transporters `?stitch=0` needs (both sides of a seam changed in
the same ticket). Every row is built as listed:

| Between | Stitched | Seam, each way | Ticket |
|---|---|---|---|
| Karuizawa - Shinjuku | the two-cell gate | Karuizawa `(47,34..35)` -> Shinjuku `(3,41..42)`; Shinjuku `(0,41..42)` -> Karuizawa `(44,34..35)` | #505 |
| Shinjuku - Tokyo | the avenue, three cells; and the whole west road, with Tokyo's zebra `(2..4,22..23)` landing on Shinjuku's pavement | Shinjuku `(36,41..43)` -> Tokyo `(3,41..43)`; Tokyo `(0,41..42)` -> Shinjuku `(33,41..42)` | #505 |
| Tokyo - Park | the avenue along Tokyo's whole south side; the palace crossing | Tokyo `(29..31,45)` -> Park `(26..28,3)`; Park `(26..28,0)` -> Tokyo `(29..31,40)` | #506, #507 (built both ways) |
| Park - Palace | the avenue between them; Park's east zebra `(54..56,20..21)` to the station forecourt; Marunouchi's south street | Palace `(0,18..20)` -> Park `(54,23..25)` (the road beside the seam, not the far pavement: the step is one cell); Park `(58,23..25)` -> Palace `(4,18..20)` | #506 |
| Tokyo - Market | unchanged | unchanged (`Tokyo (58,22..23)`, `Market (0,23..24)`) | - |
| Market - Palace | unchanged | unchanged | - |
| Market - Park | they touch at the crossroads, city (139..141, 42..44) | none | - |
| Palace - Shinjuku | gone | Palace `(0,18..20)` and Shinjuku's three removed | #505 |
| Palace - Park (old) | gone | `Palace (38..39,21)`, `Park (38..39,0)` removed | #506 |

**Rail**: one line, in from the city's east edge to Tokyo Station, row 3 of `Palace`. No other district may
hold a `train-track*` tile (the ambient train runs the topmost track row of the city).

### Path safety

What every ticket in the series holds to:

- Every link is a three-cell road or a two-cell pavement or gate: nothing is joined by a one-cell lane.
- No NPC home, dated stand or blog spot on a seam cell, a gate cell or the cell in front of one. Stitched,
  seams are not transporters, so `NPCManager.doorway` does not guard them: `node tools/play.js wanderers`
  must pass, stitched and `--stitch=0`.
- Today's stands survive by coordinate, because five of the six maps keep their cells: Tokyo (35,39),
  (34,39), (30,22), (32,21) and homes (16|21|24|26, 40) (#507); Market (26,17), (6,38), (49,30), home (10,20);
  Palace home (21,13); Park (33,10), homes (23,3), (23,4); Karuizawa (13,8), (21,8). Shinjuku has none, so
  its rebuild moves nobody. `tools/wanderers_known.json` keeps `Tokyo 32,21` and `Market 26,17`.
- Tokyo's four homes stood on row 42, the avenue's centre line, which became the through road (Park's cells in
  the city). #507 moved them to free cells of Tokyo row 40, the pavement by the palace lawn: `(20,40)` is the bus
  stop, `(27,40)` the vending machine's front, `(28,40)` the signal's foot and `(29..31,40)` Park's landing
  cells, and Damian and Julia stay within `Trips.NEAR` of the trip home `(29,38)`, so the start does not move.
- Wander boxes are cut to the NPC's district rectangle, which still includes its overlapped rows: no change.
- `districts.py` bounds are trimmed to cells the district still owns: Tokyo `(6,5,54,40)` and Palace from
  column 4 (both trimmed in #506; `districts.UNCOVERED` is empty since #507 moved the four Tokyo homes), Shinjuku new; Park's `(4,3,52,37)` stands. `LANDMARKS` moved the tower's standing cell (#504).
- Saves hold district and cell: only Shinjuku's cells change meaning, so #505 checks that a save inside the
  old Shinjuku lands on a walkable cell. Achievement paint on Tokyo rows 41-45 and columns 0-2 counts for
  Park and Shinjuku afterwards.
- The HUD names the owner of the cell: "Shiba Park" on the avenue in front of the palace, "Shinjuku" on the
  west road's west kerb, as "Shiba Park" is shown on the Palace/Park road today.
- At the end of every ticket: `play.js check`, `play.js wanderers`, `play.js lint TokyoCity` (a sprite
  anchored in an overlapped cell disappears whole: check that nothing but fences, lanterns, a cone and
  signals goes), the five no-browser checks and the browser regression.
- Other Tokyo map work did not land between these tickets (map data is serial). The series is over (#508):
  later Tokyo work holds to the rules above, one ticket per district at a time.

### Order

One at a time, each leaving a playable world:

1. **#504** - Tokyo Tower into Park's plaza, Park named Shiba Park, the station confirmed. No offset changes.
2. **#505** - Shinjuku rebuilt at world (0,1); Tokyo, Market, Palace and Park slid 34 east (Park to (92,65)
   for now); the gate handed to Shinjuku; Palace's three Shinjuku seams removed. The old site becomes wood
   and the Palace/Park road ends in a T again (the backdrop draws the kerb). Must come before #506: the old
   Shinjuku stands on Park's new site. Recommended: a layout module `tools/tokyo.py` holding the table in
   "District map" and the seam rows, as `tools/kansai.py` does, for the generators and
   `square_junctions.py` to share. #505 is the largest ticket and does the working part of #508's gate
   rewiring, because Shinjuku takes the gate's place.
3. **#506** - Park to world (37,42); Palace's track, south edge and seams; `patch`. The city becomes 199x86.
   If Park cannot own an overlap cleanly, the fallback is more `patch` cells, not a different site; if the
   train's closed end reads badly, hide it further under the station roof (the line still cannot go west).
4. **#507** - Tokyo's south fence opening and seam; Tokyo's and Market's corners checked against the new
   neighbours; `districts.py` bounds; the four homes if `wanderers` says so.
5. **#508** - Karuizawa's side of the gate (fingerpost wording, dressing, tests); `backdrop.extend*` removed;
   `stitched-city.md`, `landmarks-and-towns.md`, `ambient-traffic.md`, `CLAUDE.md` and the tests brought to
   the built city; this file marked built. Built: the fingerpost names Shinjuku, then Tokyo; the apron's two
   cells are kerbed (`_corner-nw`, `_corner-sw`); the larch road's description names Shinjuku's avenue; the
   three `extend*` keys deleted (the stitched city is tile for tile the same without them).

| Ticket | Status |
|---|---|
| #504 | built |
| #505 | built |
| #506 | built |
| #507 | built |
| #508 | built |
