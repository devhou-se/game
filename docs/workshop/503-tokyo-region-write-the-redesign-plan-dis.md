# Tokyo region: the redesign plan (#503)

Checked against `master` at `ebf342c9`. Paths are under `gamev2/` unless they start with `docs/workshop` or
name `devhouse.world`. A mock-up of the planned city, pasted together from today's district renders, is in the
ticket's media (`503-tokyo-redesign-district-map.png`).

## Context

#484: the Tokyo region reads as things dropped in over time. Shinjuku is a dead-end street in a wood, Tokyo
Tower stands in the road in front of Tokyo Station, and the Imperial Palace's front gate faces a fence. The
owner wants a redesign that is cohesive and roughly true to real Tokyo, with the tower moved, and likes the
`Tokyo` district and the `Market` layout as they are.

This ticket writes the plan only: `gamev2/docs/tokyo-redesign.md`. #504-#508 build it. No map, config or
code changes here.

## Approach

**The Imperial Palace is the hub and every district sits on its real bearing from it** (the east side turned
about 45 degrees clockwise, as it already is: Asakusa due east, the station south-east).

| Real place, bearing from the palace | Planned |
|---|---|
| Asakusa, north-east | `Market`, east. Kept. |
| Tokyo Station / Marunouchi, east | `Palace`, south-east, under Asakusa. Kept. |
| Shiba Park and Tokyo Tower, south | `Park`, moved to directly south of `Tokyo`; the tower inside it. |
| Shinjuku, west | `Shinjuku`, rebuilt directly west of `Tokyo`. |
| Karuizawa, far north-west | `Karuizawa`, west of Shinjuku, most of it north of the avenue. Kept. |

Why this works with little rebuilding, all read from the maps:

- `Tokyo`, `Market`, `Palace` and `Park` are the same module: a block inside a ring road. `Park` moved to
  3 columns east and 41 rows south of `Tokyo`'s corner lands with its west road on Tokyo's west road (Tokyo
  columns 3-4), its east road on the avenue between Tokyo and Market (the same three columns `Palace`'s west
  road is on), and its north road on Tokyo's south road (Tokyo rows 41-43), which is already one road with
  Market's south road. Tile for tile the kerbs, centre lines and pavements agree. So **Park moves without
  one of its cells changing coordinates**: its doors, interiors, NPC stands and the Devhouse stay valid.
- That makes a 2x2 core with a loop (palace, Asakusa, station, park) and one crossroads where all four meet,
  and the palace's south crossing leads into the park instead of to a fence.
- Tokyo's south road, carried west, is Shinjuku's avenue, and the road to Karuizawa leaves from its west end.
  Shinjuku becomes a street you walk through, not a spur. (Really: Shinjuku-dori runs from the palace moat
  west to Shinjuku.)
- Overlaps do the joining, as Palace/Park do today: a later room in `cities.TokyoCity.rooms` owns shared
  cells, so Park (after Tokyo) hides Tokyo's south fence and Shinjuku (last) hides its west fence, and the
  ported `Tokyo` map is hardly edited.

Two consequences decided here:

- **The railway ends at Tokyo Station.** With Park west of Marunouchi the line cannot carry on west. Tokyo
  Station is the real terminus of the Shinkansen lines, and `AmbientTrains` already handles a closed end
  (the train fades on the rails there), here behind the station's roof line.
- **`Park` is named Shiba Park**, the real park the tower stands in (owner rule: only real places). Key
  unchanged.

Rejected: leaving Park south-east with the tower in it and only moving Shinjuku (an L-shaped city, the tower
south-east of the palace, the palace gate still facing a fence); Park nine rows lower with the railway cutting
kept between palace and park (Park could not share the avenue, and the gap would need a district of its own).

## Changes

### 1. Add `gamev2/docs/tokyo-redesign.md`

Title `# Tokyo: the redesign plan (#484; plan #503, built by #504-#508)`, the usual "A see X..." line, then
the sections below. The facts are fixed; wording is free. Open with the Kansai plan's convention
(`landmarks-and-towns.md`, "Kansai: one plan..."): this is a plan, not what is built; **fixed** means a ticket
may not change it; a **target** is the cell the plan was drawn with, which the ticket's own design may shift
but not change in kind; each ticket rewrites the docs for what it built and marks its part here done.
Coordinates are a district's own cells unless they say "city" (the stitched room, top-left 0,0) or "world"
(`devhouse.world` pixels / 64).

**a. The idea and the geography** - the bearing table and the four bullets above, and the two consequences.

**b. District map** (fixed):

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

- **No room key is renamed**, and no interior key (`LobbyShinjuku1..9`, `LobbyPalace1..2`, `KonbiniPark1..2`,
  `ShrinePark1`, `PagodaPark3`, `DevhouseTokyo*`, `TokyoStation`, `ShopKaruizawa1..3`). Say plainly that the
  key `Palace` is Marunouchi and the key `Tokyo` is the Imperial Palace. The only name change is Park's
  display name.
- Every Tokyo map but Karuizawa slides 34 cells east in `devhouse.world`, so the city grows into its own
  footprint and not into Lake Biwa and Nara (world x -106..-60), which `make_worldmap.py` wants clear of the
  city's box. The new box is world x -48..151, y 0..86; Sendai (y up to -2) stays clear.
- `cities.TokyoCity.rooms` order stays `Tokyo, Market, Palace, Park, Karuizawa, Shinjuku`. Owners of the
  overlaps: Park owns Tokyo rows 41-45 (columns 3-58), Market (0..3, 42..47) and Palace columns 0-3;
  Shinjuku owns Tokyo columns 0-2. Park must own its overlaps (Tokyo's fence row would otherwise hide the
  7-Eleven and pagoda anchored on Park row 4).
- The wood south of Marunouchi (city x 144..198, y 70..85) and south of Shinjuku and Karuizawa stays backdrop.
  Nothing in this series builds there.

**c. Tokyo Tower and Tokyo Station** (#504):

- **Tokyo Tower: from `Palace` (8,6) to `Park`, in the round dirt plaza in its south-west** (centre about
  (12,28), rows 22-34). Target top-left `(8,17)`: feet on row 31, colliders as the sprite has them today
  (row 29 columns 9-14; row 30 columns 8-9 and 14-15; row 31 columns 8 and 15). Reason: the tower stands in
  Shiba Park, south of the palace and south-west of the station; once Park moves that is exactly where it is,
  and until then it is at least off the road. Fixed: one sprite wholly in Park (Park's `tokyo-tower-feet`
  copy and `cities.TokyoCity.drop` go; the palette slot stays); the plaza behind the base is planted solid so
  nobody walks hidden behind the lattice (as the garden behind Tsutenkaku); a walk stays round it; the
  `LANDMARKS` standing cell is in front of the feet (target (12,32)), not between them. Palace loses the
  tile at (8,6) and the colliders (9..14,18), (8..9,19), (14..15,19), (8,20), (15,20); Park loses the tile at (8,0) and the
  colliders (9..14,0), (8..9,1), (14..15,1), (8,2), (15,2).
- **Tokyo Station: stays at `Palace` (7,2)**, door (27,9). Reason: Marunouchi is already where the station
  belongs (east side of the palace, under Asakusa), the sprite is centred on its block and its forecourt and
  colliders are pinned by tests (#259); with the tower gone the forecourt is clear. #504 changes nothing of
  the station itself.
- Both stay in `game.lookUp.sprites`. `districts.py` descriptions: Marunouchi drops "Tokyo Tower on the
  skyline"; Park's becomes Shiba Park's (the tower in its round garden, the shrine, pagoda and bell, gravel
  walks, the Tokyo Devhouse) and drops "stands in for Ueno Park and Shibuya". #504 also sets
  `rooms.Park.name` to `Shiba Park` and the district name with it (district key `park` kept).

**d. Each district**:

- **`Tokyo`** - keep. Its own map changes only for `?stitch=0`: the two gate cells `(0,41..42)` lead to
  Shinjuku instead of Karuizawa (#505), and three fence cells `(29..31,45)` open below the south crossing as
  the seam to Park (#507). Stitched, its columns 0-2 are Shinjuku's and its rows 41-45 Park's.
- **`Market`** - keep, no edit expected. #507 confirms its south-west corner reads right against Park.
- **`Palace`** (#506) - the track is cut back so no rail shows west of the station (target: track and its
  colliders removed from columns 0-6, cone (2,4) with them; the east end still runs off the city's edge);
  one row added (22) so the south street has a two-row pavement with the edge fence like every outer edge;
  the south-east box becomes a bend (`square_junctions.py` `(54,18,'SE')`, `PAVEMENT` round it); the lanterns
  at (37,21) and (40,21) that flanked Park's torii go. The station, forecourt, two office blocks, their
  lobbies and the NPC home (21,13) do not move.
- **`Park`** (#506) - moves; nothing inside the ring road changes but the tower (#504). Its north road is now
  the avenue in front of the palace and takes over what Tokyo's hidden rows drew: the zebra on Park columns
  26-28, rows 0-2 (Tokyo columns 29-31) and the signal south of it. Its east road is the avenue beside
  Marunouchi and needs the T-junction with Marunouchi's south street at `(54..56, 23..25)`, closed on the
  west. Its torii at (36..38, 0..3) stays, now a gate on the avenue. Where a neighbour's road runs into
  Park's edge, Park's own map keeps reading right on its own and `cities.TokyoCity.patch` opens it in the
  city, as today (target: Park `Floor` (0,0), (1,0), (54..56,0), (56,1), (56,2) `road-plain`, and
  (57..58, 0..2) the avenue's three road rows).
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
  Targets: five towers with their feet on row 38 facing the avenue; four with their feet on row 20 facing a
  brick promenade on rows 21-24 that runs east to the pavement at Tokyo's west crossing; the turning box on
  columns 2-4 with the bus bay; the zebra and two signals on the avenue; trees elsewhere.
- **`Karuizawa`** - the map is kept. `generate_karuizawa.py` stops writing Tokyo's two gate cells and points
  its own gate at Shinjuku (#505); the fingerpost, the gate's dressing, `karuizawa.test.js` and the docs
  follow in #508. World y stays 8, so its rows 34-35 are Shinjuku's rows 41-42.
- **`TokyoCity`** - `drop` removed (#504); `patch` rewritten for Park's new neighbours (#506);
  `backdrop.edges` kept (Park's west kerb south of city row 46 is still drawn by it); `backdrop.extend*`
  unused once the line ends at the station, removed in #508.

**e. Links** - what the player walks, and the hidden seam transporters `?stitch=0` needs (targets; both sides
of a seam change in the same ticket):

| Between | Stitched | Seam, each way | Ticket |
|---|---|---|---|
| Karuizawa - Shinjuku | the two-cell gate | Karuizawa `(47,34..35)` -> Shinjuku `(3,41..42)`; Shinjuku `(0,41..42)` -> Karuizawa `(44,34..35)` | #505 |
| Shinjuku - Tokyo | the avenue, three cells; and the whole west road, with Tokyo's zebra `(2..4,22..23)` landing on Shinjuku's pavement | Shinjuku `(36,41..43)` -> Tokyo `(3,41..43)`; Tokyo `(0,41..42)` -> Shinjuku `(33,41..42)` | #505 |
| Tokyo - Park | the avenue along Tokyo's whole south side; the palace crossing | Tokyo `(29..31,45)` -> Park `(26..28,3)`; Park `(26..28,0)` -> Tokyo `(29..31,40)` | Park's side #506, Tokyo's #507 |
| Park - Palace | the avenue between them; Park's east zebra `(54..56,20..21)` to the station forecourt; Marunouchi's south street | Palace `(0,18..20)` -> Park `(52,23..25)`; Park `(58,23..25)` -> Palace `(4,18..20)` | #506 |
| Tokyo - Market | unchanged | unchanged (`Tokyo (58,22..23)`, `Market (0,23..24)`) | - |
| Market - Palace | unchanged | unchanged | - |
| Market - Park | they touch at the crossroads, city (139..141, 42..44) | none | - |
| Palace - Shinjuku | gone | Palace `(0,18..20)` and Shinjuku's three removed | #505 |
| Palace - Park (old) | gone | `Palace (38..39,21)`, `Park (38..39,0)` removed | #506 |

Rail: one line, in from the city's east edge to Tokyo Station, row 3 of `Palace`. No other district may hold
a `train-track*` tile (the ambient train runs the topmost track row of the city).

**f. Path safety** (what every ticket holds to):

- Every link is a three-cell road or a two-cell pavement or gate: nothing is joined by a one-cell lane.
- No NPC home, dated stand or blog spot on a seam cell, a gate cell or the cell in front of one. Stitched,
  seams are not transporters, so `NPCManager.doorway` does not guard them: `node tools/play.js wanderers`
  must pass, stitched and `--stitch=0`.
- Today's stands survive by coordinate, because five of the six maps keep their cells: Tokyo (35,39),
  (34,39), (30,22), (32,21) and homes (16|20|24|28, 42); Market (26,17), (6,38), (49,30), home (10,20);
  Palace home (21,13); Park (33,10), homes (23,3), (23,4); Karuizawa (13,8), (21,8). Shinjuku has none, so
  its rebuild moves nobody. `tools/wanderers_known.json` keeps `Tokyo 32,21` and `Market 26,17`.
- Tokyo's four homes on row 42 stand on the avenue's centre line, which becomes the through road. If
  `wanderers` reports them, #507 moves them to free cells of Tokyo row 40 (the pavement by the palace lawn).
- Wander boxes are cut to the NPC's district rectangle, which still includes its overlapped rows: no change.
- `districts.py` bounds are trimmed to cells the district still owns: Tokyo `(6,5,54,40)`, Palace from
  column 4, Shinjuku new; Park's `(4,3,52,37)` stands. `LANDMARKS` moves the tower's standing cell.
- Saves hold district and cell: only Shinjuku's cells change meaning, so #505 checks that a save inside the
  old Shinjuku lands on a walkable cell. Achievement paint on Tokyo rows 41-45 and columns 0-2 counts for
  Park and Shinjuku afterwards.
- The HUD names the owner of the cell: "Shiba Park" on the avenue in front of the palace, "Shinjuku" on the
  west road's west kerb, as "Park" is shown on the Palace/Park road today.
- At the end of every ticket: `play.js check`, `play.js wanderers`, `play.js lint TokyoCity` (a sprite
  anchored in an overlapped cell disappears whole: check nothing but fences, lanterns, a cone and signals
  goes), the five no-browser checks and the browser regression.

**g. Order** - one at a time (map data is serial), each leaving a playable world:

1. **#504** tower into Park's plaza, Park named Shiba Park, station confirmed. No offset changes.
2. **#505** Shinjuku rebuilt at world (0,1); Tokyo, Market, Palace and Park slid 34 east (Park to (92,65)
   for now); the gate handed to Shinjuku; Palace's three Shinjuku seams removed. The old site becomes wood
   and the Palace/Park road ends in a T again (the backdrop draws the kerb). Must precede #506: old Shinjuku
   stands on Park's new site. Recommended here: a layout module `tools/tokyo.py` holding the table in (b)
   and the seam rows, as `tools/kansai.py` does, for the generators and `square_junctions.py` to share.
3. **#506** Park to world (37,42); Palace's track, south edge and seams; `patch`. City becomes 199x86.
4. **#507** Tokyo's south fence opening and seam; Tokyo and Market corners checked against the new
   neighbours; `districts.py` bounds; the four homes if `wanderers` says so.
5. **#508** Karuizawa's side of the gate (fingerpost wording, dressing, tests); `backdrop.extend*` removed;
   `stitched-city.md`, `landmarks-and-towns.md`, `ambient-traffic.md`, `CLAUDE.md` and the tests brought to
   the built city; this file marked built.

#500 (doors and interiors for the Tokyo landmarks) runs after #504, since the tower's door is at its new site.

### 2. `gamev2/CLAUDE.md`

One row in the index table, after `stitched-city.md`:
`tokyo-redesign.md` | The plan for the Tokyo region's redesign (#484): district map, Tokyo Tower and Station
sites, links, path safety, ticket order | any map work in Tokyo, Market, Palace, Park, Shinjuku or Karuizawa.

### 3. `gamev2/docs/stitched-city.md`

One sentence under the section heading: the region is being rebuilt to `tokyo-redesign.md`; this file
describes what is built today.

## Data and interfaces

None in this ticket. The plan fixes, for later tickets: the six offsets and two sizes in (b); the `rooms`
order; the seam cells in (e); `rooms.Park.name`; removal of `cities.TokyoCity.drop` and `backdrop.extend*`.

## Tests

Docs only. From `gamev2/`, once: `node tools/test_game.js` (`repo-layout.test.js` reads every `.md` under
`gamev2/`: keep the new file free of the removed Godot project's path words, which it will be if it uses
only the names above). Check by hand that the plan names `Tokyo`, `Palace`, `Park`, `Market`, `Shinjuku`,
`Karuizawa` and `TokyoCity`.

## Risks and open questions

- **Read, not built.** Alignment was checked tile by tile on the edge rows and columns and in the mock-up,
  and the seam targets against `play.js reach`; nothing was stitched. If #506 finds Park cannot own an
  overlap cleanly, the fallback is more `patch` cells, not a different site.
- **Trains no longer cross the city**; they fade at the closed end behind the station roof. If that reads
  badly in #506, hide the end further under the roof; the line still cannot go west.
- **#505 is the big one** (rebuild, slide, gate hand-over) and does the working part of #508's gate rewiring,
  because Shinjuku takes the gate's place. The owner may want to resize #505 and #508.
- **Shiba Park** is decided here; if the owner prefers "Park", only the name line in (c) changes.
- The tower's exact cell in the plaza is a target: #504 settles it against occlusion and the path from the
  Devhouse lot (the antenna would stand over the one-cell path on column 12).
- Other agents must not land Tokyo map work between these tickets; Kansai's entries in `devhouse.world` are
  not touched.
