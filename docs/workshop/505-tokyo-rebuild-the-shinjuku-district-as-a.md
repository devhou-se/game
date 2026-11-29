# Tokyo: Shinjuku rebuilt west of the palace, on the avenue to Karuizawa (#505; part 3 of #484)

Checked against `master` at `6518423e`. Paths are under `gamev2/` unless they start with `../` or
`docs/workshop`. Cells are a district's own unless they say **city** or **world**. Room keys: `Tokyo` is the
Imperial Palace, `Palace` is Marunouchi.

## Context

`docs/tokyo-redesign.md` (#503) fixes what Shinjuku becomes: a 37x46 district directly west of `Tokyo`, on
Tokyo's rows, whose avenue is Tokyo's south road carried west to the Karuizawa gate. Today it is a 34x36
dead-end street in the wood at world (24,51), joined only to the Palace/Park road
(`/work/media/505-tokyo-city-before.png`).

Outcome of this ticket (step 2 of the plan's order):

- `Shinjuku` is rebuilt 37x46 at world (0,1); `Tokyo`, `Market`, `Palace` and `Park` slide 34 cells east in
  `../devhouse.world` (Park stays at y 65 until #506). The city is 199x109.
- You walk Karuizawa - gate - avenue - Tokyo's south road, and Tokyo's west zebra - promenade, with no fade;
  `?stitch=0` has the matching seam transporters on all three maps.
- The old site is wood again and the Palace/Park road ends in a T (the backdrop draws its kerb; no code).

`/work/media/505-shinjuku-planned-sketch.png` is a paste-up of the layout below from existing sprites,
between today's Karuizawa and Tokyo renders (a picture: nothing was built or generated).

Rooms touched: **Shinjuku** (rebuilt), **LobbyShinjuku1..9** (re-run), **Tokyo**, **Palace**, **Karuizawa**
(seam transporters only), `cities.TokyoCity.rooms` offsets, `districts.Shinjuku`, `../devhouse.world`,
`assets/map`. No new art, no palette entry, nothing in `src/` but a comment.

## Approach

**Follow the plan's fixed cells; settle its targets.** Fixed and kept: the size, column 36 (Tokyo's west
kerb), columns 34-35 (Tokyo's west pavement), the avenue on rows 41-43 with pavements on 39-40 and 44-45,
the gate `(0, 41..42)`, nine towers with lobbies, no track, no bins. Settled here:

- **The towers keep their lobby keys' kinds.** Lobbies are numbered in (y, x) order of their doors
  (`generate_houses.find_houses`), so the promenade row (row 20) is now 1-4 and the avenue row (row 38) 5-9.
  Today 1-5 are apartment, glass, blue, yellow, midrise and 6-9 blue, glass, apartment, yellow. Putting
  apartment, glass, blue, yellow on the promenade and midrise, blue, glass, apartment, yellow on the avenue
  (west to east) leaves every `LobbyShinjuku<n>` the same kind of tower with the same number of doors.
- **A block, not two spurs.** A two-cell walk down the west side (columns 2-3) joins the promenade's west end
  to the avenue's north pavement, so the five avenue towers stand in a block ringed by pavement and the
  promenade is not a dead end.
- **The gate is Tokyo's west gate, moved 34 columns west.** Tokyo's fence, lantern pair and brick apron on its
  columns 0-1 are hidden by the overlap, so Shinjuku lays the same pieces on its own columns 0-1: the brick
  cells, `lantern-red` either side, the city's barrier down column 0 and along row 45. The barrier pieces
  (`fence-barriers_*`, as on Tokyo's edges) are put on **after** `Builder.finish()`, which would turn them
  into garden pickets. A fence on row 45 instead of open pavement because the ground south of it is backdrop
  nobody can enter: every outer edge of the city shows why you cannot walk off it.
- **The promenade** gets a row of `sakura-small` (the palace garden's tree) along its south side, so it reads
  as the walk to the palace crossing.

**Overlap, not seam, joins Shinjuku and Tokyo.** Shinjuku is last in `cities.TokyoCity.rooms`, so its columns
34-36 own Tokyo's columns 0-2: Tokyo's west fence, its gate lanterns and its signal at (1,19) drop out and
Shinjuku draws the pavement, the kerb and that signal. Tokyo's map is not edited except the two transporter
targets. This is the first overlap where the two maps **disagree** on what is walkable (Tokyo's column 0 is a
fence, Shinjuku's column 34 is pavement), which one test assumed never happens (Tests, `stitched-city`).

**A layout module, `tools/tokyo.py`**, as the plan recommends and `hokkaido.py` does: the six districts'
city cells and sizes and the seam cells, read by `generate_shinjuku.py` and `generate_karuizawa.py`.
`square_junctions.py` needs nothing from it yet (Shinjuku's junction is generated); #506 can add to it.

**Who writes what.** `generate_shinjuku.py` builds the room and pins the two seam transporters on Tokyo's
gate cells (as it pinned Palace's three). `generate_karuizawa.py` stops editing Tokyo altogether: those two
cells are plain brick in the committed map already, and the ported map is their source of truth from now on.

**Until #506** the two cells (36, 44..45) south of the avenue read as a one-cell kerb stub between Shinjuku's and
Tokyo's south pavements (Park's west road runs there after #506). They are walkable and lead nowhere. Accepted: the plan
fixes these cells, and #506 does not rebuild Shinjuku.

## Changes

### 1. `tools/tokyo.py` (new)

Docstring in the manner of `hokkaido.py`: the district map from `tokyo-redesign.md`, what overlaps what, who
owns Tokyo's gate cells. Plain literals, each dict on one line (the tests read them from the text):

```python
AT = {'Karuizawa': (0, 8), 'Shinjuku': (48, 1), 'Tokyo': (82, 1), 'Market': (140, 0), 'Palace': (140, 47), 'Park': (140, 65)}   # city cells; #506 moves Park to (85, 42)
SIZE = {'Karuizawa': (48, 40), 'Shinjuku': (37, 46), 'Tokyo': (59, 46), 'Market': (59, 48), 'Palace': (59, 22), 'Park': (59, 44)}
ORIGIN = (-48, 0)             # the city's (0, 0) in ../devhouse.world cells
CITY, IN = 'TokyoCity', 3
AVENUE = (41, 42, 43)         # Shinjuku's and Tokyo's rows of the avenue (Shinjuku's row n is Tokyo's row n)
GATE = (41, 42)               # Shinjuku: the gate's rows at x = 0; also Tokyo's own gate cells at its x = 0
K_GATE = tuple(y + AT['Shinjuku'][1] - AT['Karuizawa'][1] for y in GATE)    # Karuizawa: 34-35, at x = 47
OVERLAP = AT['Shinjuku'][0] + SIZE['Shinjuku'][0] - AT['Tokyo'][0]          # 3: Shinjuku 34-36 are Tokyo 0-2
```

`seams(district)` returns the hidden transporters (`rg.transporter(..., hidden=True)`), in this order:

| `district` | Cells | Lead to |
|---|---|---|
| `Shinjuku` | `(36, 41..43)` then `(0, 41..42)` | `Tokyo (3, 41..43)` (the first cell east of the overlap); `Karuizawa (44, 34..35)` |
| `Tokyo` | `(0, 41..42)` | `Shinjuku (33, 41..42)` (the first cell west of the overlap) |
| `Karuizawa` | `(47, 34..35)` | `Shinjuku (3, 41..42)` |

### 2. `tools/generate_shinjuku.py` (rewritten; still `rg.Builder`, `hokuriku.Kit`, seeded `random.Random`)

`W, H = tk.SIZE['Shinjuku']`, `KERB = 36`, `AVE = 41`. In this order (later steps rely on earlier cells
being taken):

| Step | What | Cells |
|---|---|---|
| ground | `b.fill('grass-autotile')` | all |
| pavement | one `b.autotile('flat-grey-brick-autotile', ...)` over the union | rows 39-40 and 44-45, columns 0-35; the gate end (0..1, 41..43); the promenade (2..35, 21..24); the west walk (2..3, 25..38); the east pavement (34..35, 0..40) and (34..35, 44..45) (not rows 41-43, which are road: in the union they would turn (34..35, 40) and (34..35, 44) into `_center` and break the kerb line), and (36, 0..1) |
| pavement, by hand | pieces the autotile gets wrong at an edge | (36,0) `_edge-n`, (36,1) `_edge-s` (the pavement runs on into Tokyo); (0,41), (0,42) `_center` (the same brick as Karuizawa's gate cells) |
| avenue | `k.road_h(2, 35, 41, cap_w=True)`; `road-plain_0_0` on (3,42), (4,42) (the turning box, columns 2-4) and (22,42), (23,42) (under the zebra) | rows 41-43 |
| kerb column | `Floor` (36, y): 2 `road-corner-nw_0_0`; 3-40 and 44-45 `road-edge-left_0_0`; 41-43 `road-plain_0_0`. `Over Floor` (36,22), (36,23) `crossing-v-left_0_0`. No collider | column 36 |
| crossings | `b.stamp('crossing-h', x, 41)` for x in 22, 23; `traffic-light` at (21,38) (foot (21,40)), (24,43) (foot (24,45), in the barrier's line so row 44 stays open) and (35,19) (foot (35,21): Tokyo's west-crossing signal, which the overlap hides) | |
| towers, promenade | `k.building(name, x, 20 - h + 1, w)` (w x h as in today's `NORTH` / `SOUTH`): `highrise-apartment` x 7, `highrise-glass` x 14, `highrise-blue` x 20, `highrise-yellow` x 27 | feet on row 20; doors (9,20); (15,20)+(16,20); (22,20); (28,20) |
| towers, avenue | the same on row 38: `midrise-apartment` x 5, `highrise-blue` x 11, `highrise-glass` x 17, `highrise-apartment` x 22, `highrise-yellow` x 28 | feet on row 38; doors (7,38); (13,38); (18,38)+(19,38); (24,38); (29,38) |
| kerbside | `vending-white` (10,37), `vending-red` (16,37), `utility-pole` (27,36), `bus-stop` (4,40) + `b.solid` | the gaps between the avenue towers; the bus bay beside the turning box |
| gate | `lantern-red` at (1,39) and (1,43) (feet (1,40), (1,44)) | |
| promenade trees | `b.stamp('sakura-small', x, 23)` for x in 5, 9, 13, 17, 21, 25, 29 (feet on row 24) | |
| woods | `k.woods(0, 0, 33, 20, ['tree-green'], rng)`; `k.woods(0, 21, 1, 38, ...)`; `k.woods(4, 25, 33, 38, ..., over=0)` (no crown over the promenade: a crown on a sakura's cell is lint's `canopy-overlap`) | everything else |
| finish | `k.dress()`, `b.finish()` | |
| barrier | after `finish()`, each with `b.put('Collidables', ...)` + `b.solid`: `fence-barriers_0_2` on (0,39), (0,40), (0,43), (0,44); `fence-barriers_0_3` on (0,45); `fence-barriers_1_2` on (1..35, 45) but (24,45), the signal's foot | |

Then, as today: `seams = tk.seams('Shinjuku')`; `b.room('Shinjuku', npcs=prev npcs, transporters=rg.kept_order(prev, seams))`;
`rg.pin(cfg['rooms']['Tokyo']['transporters'], t)` for `t in tk.seams('Tokyo')` (in place: the list keeps its
order); append to `cities.TokyoCity.rooms` at `AT + ORIGIN` if absent; `rg.save_config`. The Palace pins go.
Docstring and the printed line rewritten; build order in the docstring as under "Build" below.

Resulting open cells worth naming: the only open cells of column 0 are (0,41), (0,42); row 44 is open from
column 2 to 36; (36,45) is an open kerb cell; (1,39) and (1,43) are open under the lantern heads, as in Tokyo.

### 3. `tools/generate_karuizawa.py`

- Seams from `tk.seams('Karuizawa')`; `GATE = tk.K_GATE`; `IN` from `tk`.
- Delete everything that edits Tokyo: `HOST`, `HOST_GATE`, `DISTRICTS`, `seam()`, the "Tokyo's west gate,
  reopened" block, and the docstring paragraphs about owning Tokyo's cells. The gate is now "Shinjuku's west
  gate (Shinjuku x=0, rows 41-42)" in the docstring and the printed line. Nothing in the room's tiles changes.
- Not here (#508): the fingerpost's wording, the gate's dressing, the district's description.

### 4. `tools/districts.py`

`'Shinjuku'`: bounds `(2, 21, 33, 40)` (promenade, west walk, block, north avenue pavement; not the east
pavement, the road or the gate), `stand=(16, 23)`, description: `'the skyscraper district west of the
Imperial Palace: office towers and blocks of flats on an avenue that runs on to the Karuizawa gate, a
promenade under small cherry trees, a zebra crossing under the signals, vending machines, the bus bay at the
end of the avenue'`. No other district changes (Tokyo's and Palace's bounds are #507's).

### 5. Data, by command (never hand-edit `tiled/`)

`../devhouse.world`, by hand (pixels):

| Map | x, y | width, height |
|---|---|---|
| `tokyo.tmj` | 2176, 64 | unchanged |
| `market.tmj` | 5888, 0 | unchanged |
| `palace.tmj` | 5888, 3008 | unchanged |
| `park.tmj` | 5888, 4160 | unchanged |
| `shinjuku.tmj` | 0, 64 | 2368, 2944 |
| `karuizawa.tmj` | unchanged | unchanged |

One-off edit of `config.json` before the generators run (a throwaway script, written with
`json.dumps(cfg, indent=2, sort_keys=True)` like every tool; not kept):

- delete `rooms.Palace.transporters` whose `targetRoom` is `Shinjuku` (three);
- set `targetRoom` to `Shinjuku` on the two `rooms.Karuizawa.transporters` that lead to `Tokyo` (their
  `targetX/Y` (3, 41..42) are already right). Doing it in place keeps them first in the list; left to
  `kept_order` they would be re-added after the shop doors.

Build, from `gamev2/`:

```bash
python3 tools/generate_shinjuku.py
python3 tools/generate_karuizawa.py
python3 tools/sync_cities.py                             # offsets from ../devhouse.world: BEFORE generate_houses
python3 tools/generate_houses.py --lobbies Shinjuku      # re-wires the nine doors; note every room it prints
python3 tools/districts.py
python3 tools/config_to_tiled.py Shinjuku Tokyo Palace Karuizawa LobbyShinjuku1 ... LobbyShinjuku9   # plus any other room generate_houses printed
python3 tools/make_worldmap.py --pil
```

`sync_cities` must run before `generate_houses`: `find_houses` judges each door's front cell by
`blog_to_npc.city_reachable`, which floods the city at `cities.TokyoCity` offsets, and until `sync_cities` runs
those still put the new 37x46 room at (24,51) over Palace's and Park's west columns.

Expected: `generate_houses` reports nine `built`, none `skipped`; `LobbyShinjuku1..9` have doors as in the
table above; `cities.TokyoCity.rooms` is Tokyo (34,1), Market (92,0), Palace (92,47), Park (92,65),
Karuizawa (-48,8), Shinjuku (0,1) in the unchanged order. If #464 has landed, `generate_houses` also rebuilds
the towers' office floors: seed their maps too and keep its tests' Shinjuku rows in step.

### 6. Tests

- **`tools/tests/shinjuku.test.js`**: rewrite every test for the new room (unique names, `(#505)`):
  1. where it is: 37x46; `cities.TokyoCity.rooms` exactly as listed above; `tokyo.py`'s `AT + ORIGIN` and
     `SIZE` equal them and the room sizes (read from the text, as `hokkaido.test.js` does); `devhouse.world`
     agrees; Shinjuku's x + 34 is Tokyo's x and their y are equal; Karuizawa's x + 48 is Shinjuku's x; it
     overlaps no district but Tokyo; the stitched city is 199x109.
  2. column 36 row by row (the tiles above, every cell open), the two `crossing-v-left`, and that Tokyo's own
     column 2 has the same tile on rows 2-40; columns 34-35 are open brick on rows 0-40 and 44 but (35,21), the
     signal's foot, and road on rows 41-43; the brick on (2..35, 40) is `_edge-s` and on (2..35, 44) `_edge-n` (the
     kerb line is unbroken to column 35).
  3. the avenue: road and open on (2..36, 41..43); the cap at column 2; the turning box; `bus-stop` at
     (4,40); the zebra on columns 22-23 with no centre line under it; signal feet (21,40) and (24,45) solid;
     row 44 open on columns 2-36; no `train-track*` tile and no bin in the room.
  4. the gate: (0,41), (0,42) are `flat-grey-brick-autotile_center` and the only open cells of column 0;
     the lantern pair; the barrier pieces on column 0 and row 45.
  5. the seams: Shinjuku's transporters that are not lobby doors are exactly `tk.seams('Shinjuku')` (five);
     Tokyo's into Shinjuku and Karuizawa's into Shinjuku as in the table; no transporter anywhere from
     Tokyo to Karuizawa, Karuizawa to Tokyo, Palace to Shinjuku or Shinjuku to Palace; every seam and its
     landing cell is open and the landing cell is no transporter. With `worldWith(false)`: Tokyo (1,41) step
     west lands Shinjuku (33,41); Shinjuku (1,41) step west lands Karuizawa (44,34); Karuizawa (46,35) step
     east lands Shinjuku (3,42); Shinjuku (35,42) step east lands Tokyo (3,42).
  6. towers: the nine sprites at the cells above, in key order; feet rows `[20,20,20,20,38,38,38,38,38]`;
     each lobby's `host`, `doors`, open doors, open brick in front, and its mat back (today's assertions).
  7. stitched (`worldWith(true)`): Karuizawa (44,34) to Tokyo (6,42) on foot, crossings exactly
     `Karuizawa>Shinjuku`, `Shinjuku>Tokyo`, never transported; Tokyo (5,23) to Shinjuku (16,23) (over the
     zebra onto the promenade), on through the west walk to Shinjuku (3,40); `lint('Shinjuku')` and
     `lint('TokyoCity')` have no errors and no warnings; every open cell of Shinjuku is reached; in and out
     of every tower by each door.
  8. the generator is in `check_generators.py` before `districts`; the district's bounds, stand (open brick)
     and the seven sakura.
- **`tools/tests/stitched-city.test.js`**, "both agree on what can be reached, district by district": compare
  only the cells the district **owns** in the city (`rm.districtsAt(x, y, 'TokyoCity')[0].room` of the cell's city position is
  that district; not `localize`, which reads the current room). The lone map of an overlap's loser is by design not what the city plays any more.
- **`tools/tests/roads-waterways.test.js`**, the west-gate test (#147/#260): Tokyo's own map keeps the gate
  (floor, fence at (0,40), (0,43), kerb, corner: unchanged assertions); its two transporters now lead to
  `Shinjuku (33, y)`; `?stitch=0`: rows 41-42 are still the only way off Tokyo's west edge. Stitched: the
  assertion moves to the city's gate, the only steps from Shinjuku's column 0 into Karuizawa are rows 41-42,
  and `rm.resolve('Tokyo', 0, 0).x` is 82.
- **`tools/tests/karuizawa.test.js`**: a `GATE_HOST = 'Shinjuku'` beside `HOST` for the gate: offsets
  `[-W, 7]` measured from Shinjuku; transporter targets `[Shinjuku, Shinjuku, Shop...]`; the gate test's two
  seam lists; the walk test starts at Shinjuku (6,41), expects 199x109, `rm.resolve('Shinjuku', 0, 0).x === W`,
  lands back on Shinjuku (3,42); `onFoot()` seeds from Shinjuku's seams; `hops[KEY] === 2` (Tokyo, Shinjuku,
  the gate) and still less than Osaka's, Lake Biwa's and Toyama's, so Bailey's 2 November start does not move.
  `HOST` stays `Tokyo` for the Map, the trips and the starts.
- **`tools/tests/palace.test.js:50`**: Tokyo's transporter targets `['Market', 'Market', 'Shinjuku', 'Shinjuku', ...]`.
- **`tools/tests/lobbies.test.js`**: the nine Shinjuku rows' door cells (kinds and names unchanged) and the comment.
- **`tools/tests/map-data.test.js`**, "laid out like Japan": Sapporo is due north of the **city's box**
  (centre of the six districts' extent, still within half of Tokyo's width), not of the `tokyo` map, which
  is now the city's middle district.
- **`tools/test_blog_to_npc.py:697`**: Tokyo is at city `(82, 1)`.
- **`tools/browser/regress.js`**: `avenue()` finds its seam from the data and should pass as it is (it walks
  west off Tokyo's south road onto the avenue); only its comments and `tools/browser/README.md` say
  "Palace/Park road".

### 7. Docs

- `docs/landmarks-and-towns.md`: the Shinjuku section rewritten for what is built (where it is, the avenue
  and gate, the promenade and block, the nine towers and their cells, the district, the checks); the Tower
  lobbies table row; Karuizawa's section where it says the gate is Tokyo's.
- `docs/stitched-city.md`: "Shinjuku is the fifth district" and "The west gate leads to Karuizawa" rewritten;
  the city's size and offsets (Shinjuku 48,1; Tokyo 82,1; Market 140,0); the overlap list (Shinjuku/Tokyo
  three columns, the first where the maps disagree); the seam count (count them: 27 expected).
- `docs/tokyo-redesign.md`: #505 marked built; its Shinjuku bullets and Links rows turned from targets into
  what was built (tower order, west walk, sakura, barrier, the stub until #506, the seam table as above).
- `docs/buildings-and-street-props.md` (tower cells, the crossing's line), `docs/generators-and-checks.md:197`,
  `tiled/README.md:144-149`, `CLAUDE.md` ("Tokyo's west gate cells are written by..."): `generate_shinjuku.py`
  pins Tokyo's two gate seams; `generate_karuizawa.py` writes nothing outside Karuizawa.
- Comments: `check_generators.py` (the two `GENERATORS` lines); the example offsets in the headers of
  `src/systems/CityStitcher.js` and `sync_cities.py` (`"Tokyo", "x": 0` is 34 now).

## Data and interfaces

- `rooms.Shinjuku`: 2368x2944 px, new layers, five seam transporters then the lobby doors.
- `rooms.Tokyo.transporters[2..3]`: `targetRoom` `Shinjuku`, `targetX` 33, `targetY` 41/42.
- `rooms.Karuizawa.transporters[0..1]`: `targetRoom` `Shinjuku`. `rooms.Palace.transporters`: three fewer.
- `rooms.LobbyShinjuku1..9`: `lobby.door(s)` and the mat's target; keys, names and tower kinds unchanged.
- `cities.TokyoCity.rooms`: offsets only. `backdrop`, `patch`: unchanged.
- `districts.Shinjuku`: bounds, stand, description.
- `../devhouse.world`, `assets/map/world-map.{png,json}`.
- New module `tools/tokyo.py`. No palette entry, no sprite, no `src/` behaviour.
- Saves: the game stores no player position. `gamev2_painted_tiles` holds Shinjuku cells; progress counts
  only painted cells that are reachable now, so stale paint is ignored or, where a cell is still open,
  kept. No migration.

## Tests

While working: `node tools/test_game.js shinjuku karuizawa lobbies stitched roads palace map-data`.

Trip starts: `Trips.hopsFrom` counts transporters, and this change moves them (from Tokyo: Karuizawa 1 -> 2,
Shinjuku 3 -> 1), which `startFor` uses to break ties. Before the build and after it, write
`Trips.startFor(config, date, { played })` for every date with content and every cast member (and none) to a
scratch file and diff them: the only accepted difference is none. A start that moves is named in the summary
and pinned in `dates-trips.test.js` (karuizawa.test.js already pins Bailey's 2 November).

Once, before committing, from `gamev2/`:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
node tools/play.js wanderers            # stitched; and again with --stitch=0
node tools/play.js lint                 # every district, then TokyoCity: no errors, no warnings in Shinjuku or the city
python3 tools/check_generators.py       # with Pillow: covers make_worldmap
python3 tools/sync_cities.py --check
python3 tools/check_distinct.py         # Tokyo's kit is unchanged; its numbers should not move
node tools/browser/regress.js
```

Look at `node tools/play.js render TokyoCity out.png` and `render Shinjuku out.png`: in the city nothing of
Tokyo's columns 0-2 shows but through Shinjuku (no doubled signal, lantern or fence), and the old site is wood
with a kerb down the Palace/Park road.

As a player (`node tools/browser/serve.js start`, desktop 1280x960 and a landscape phone with `?touch=1`,
screenshots to `/work/media/`): from Karuizawa through the gate, along the avenue into Tokyo; over Tokyo's west
zebra onto the promenade, round the block by the west walk; into a promenade tower and an avenue tower and
out; the HUD name changing at each seam; night (`?tod=night`) for the towers' glow and the signals; the same
walk with `?stitch=0`. Stop the server after.

## Risks and open questions

- **The stub at (36, 44..45) until #506** (Approach). If it reads too badly in the browser, say so in the
  summary; do not change the fixed cells.
- **#464 / #451 / #487** change what `generate_houses.py --lobbies` writes per tower. Run it as it is on the
  branch's base; lobby keys do not change here, only door cells.
- **Tokyo's four homes on row 42** (x 16, 20, 24, 28) stand on the avenue's centre line, which becomes a
  through road here. The plan gives them to #507 if `wanderers` reports them, but this ticket's `play.js check`
  (which runs `wanderers`) must pass: if it reports them, move them now as the plan says (free cells of Tokyo
  row 40) and name them in the summary.
- **The reach test change** is a change of an invariant, not a relaxation for convenience: #506 (Park over
  Tokyo's fenced south rows) needs the same rule. The pipeline is safe with it: `walkable_near` and
  `find_houses` ask the district's own map as well as the city's reach.
- **`avenue()` in the regression** picks the first seam with three quiet open cells outside it. If Tokyo's
  road there is not quiet on the regression's date it takes fewer steps or the Karuizawa side; both are valid.
- **Tests not foreseen.** Anything else that pins a city cell of Tokyo, Market, Palace or Park (they are all
  34 further east) fails on a number: fix the number, not the map.
- **Barrier after `finish()`** is new for a generated room. `fix_fences.py` must not be run on Shinjuku (its
  comment already says the Tokyo districts' barriers are intentional; add Shinjuku to that comment).
- Paint achievements: a player who painted the old Shinjuku keeps credit only for cells that are open in the
  new one. Accepted by the plan.

## Review

Design review against `master` at `e527cc73`, from the code and the committed maps (Tokyo's columns 0-4 dumped
cell by cell, `Builder.autotile`, `find_houses`, `city_reachable`, `keep_house_doors`, `Trips.hopsFrom`,
`reachByRoom`, `regress.js avenue()`). Nothing was built.

| # | Criticism | Fix | Adopted |
|---|---|---|---|
| 1 | **Build order.** `generate_houses --lobbies` ran before `sync_cities`. `find_houses` asks `blog_to_npc.city_reachable` whether each door's front cell can be walked to, and that floods the city at the config's offsets, which still put the new 37x46 Shinjuku at (24,51) over Palace's and Park's west columns. A front judged unreachable is skipped and its door sealed. | Run `sync_cities.py` right after the two generators, before `generate_houses` (Changes 5). The room's size and `devhouse.world` already agree by then, so `sync_cities` writes. | Yes |
| 2 | **The kerb line breaks at columns 34-35.** The pavement union included the east pavement on rows 41-43, which the avenue then paves over. `Builder.autotile` looks at the set's 4-neighbours, so (34..35, 40) would come out `_center` / `_edge-e` and (34..35, 44) `_center`, where columns 2-33 are `_edge-s` / `_edge-n`. | Leave rows 41-43 out of the east pavement: (34..35, 0..40) and (34..35, 44..45) (Changes 2). | Yes |
| 3 | **Test 2 contradicted the layout.** It said columns 34-35 are open brick on rows 0-44, but `road_h(2, 35, 41)` makes them road on 41-43 (as the plan intends: the avenue runs from column 36). | Brick on rows 0-40 and 44, road on 41-43, and the kerb rows' edge pieces pinned through column 35 (Tests 2). | Yes |
| 4 | **Trip starts can move.** `Trips.hopsFrom` counts transporters: from Tokyo, Karuizawa goes from 1 hop to 2 and Shinjuku from 3 to 1. `startFor` breaks ties on hops. The design checked only Bailey's 2 November. | Diff `startFor` over every content date and cast member before and after the build. Any start that moves is named and pinned (Tests). | Yes |
| 5 | **`rm.localize` in the reach test** reads the current room, which is not always the city in that test. | Use `rm.districtsAt(x, y, 'TokyoCity')[0].room` (Tests, stitched-city). | Yes |
| 6 | **Tokyo's row-42 homes.** The plan defers them to #507 "if `wanderers` reports them", but `play.js check` runs `wanderers`, and this ticket is the one that turns the avenue into a through road. | Contingency added to Risks: if they are reported, move them here as the plan says and name them. | Yes |
| 7 | **The stub was mislabelled** as (36, 43..45). (36,43) is avenue road. The stub is (36, 44..45). | Wording fixed. | Yes |
| 8 | **The open cell (36,45) on the city's south edge** has no barrier, unlike the rest of row 45. | A fence there would stay after #506 and block Park's west road, because Shinjuku is last in `rooms` and owns column 36, and #506 does not rebuild Shinjuku. It is an edge cell and cannot be walked off, so it is left. | No |
| 9 | **The plan asks #505 to check that a save inside the old Shinjuku lands on a walkable cell.** | Confirmed that nothing stores a position: `localStorage` holds paint, purchases, character, voice and debug only. The design's "no migration" stands. | No change needed |

Checked and found right (no change): every Shinjuku and Karuizawa seam cell and landing (Karuizawa's
`targetX/Y` are already (3, 41..42)). Every lobby keeps its kind and door count under the (y, x) numbering,
which was recomputed from the prefab door offsets in `lobbies.test.js`. No old lobby door cell coincides with a
new one, so `keep_house_doors` restores none. Tokyo's own column 2 matches the plan's column-36 tiles on rows
2-40. Palace (0, 18..20) is `road-plain`, and Park's (0, 0..2) is too, with `road-div-vertical` below, so
`backdrop.edges` closes the old junction as a T. `map-data`'s Sapporo test does fail on the `tokyo` map's
middle (31.5 cells off, tolerance 29.5) and passes on the city box's (19.5). The new city box (world x
-48..151, y 0..109) overlaps no other map. `regress.js avenue()` finds Shinjuku (36, 41..43) with three open
Tokyo cells east of it and needs no change.
