# Design: Devhouse improvements — walls on the lines between cells, floors that reach the wall, and the four houses laid from the owner's plans (#558)

## Context

The owner walked the four Devhouses of #552 (Shiogama, Kita, Kanazawa, Fukuoka) and sent corrections: walls
running east-west should sit between tiles, floors should reach the wall, and a list per house.

**Where this stands.** A first design (commits `b73a3bb4`, `62b4636f`) was built on this branch (`738cf40e`,
`ce30ccf4`, `73bee919`). The owner looked at its screenshots and rejected it: *"The floorplans have now
drifted significantly from #552, that is not acceptable."* That design was written without the #552 floor
plans and moved rooms to make its corrections fit. This revision has the plans (fetched from the public
issue page, saved as `/work/media/558-plan-shiogama.png`, `-kita.jpeg`, `-kanazawa.png`, `-fukuoka.png`) and
re-lays the floors that drifted. **The wall mechanism that was built stays.**

What drifted, floor by floor, against the plan and against #552's floors (master), which the owner's
corrections were written about:

| Floor | As built on this branch | Plan |
|---|---|---|
| Kita 1F | stairs along the north wall, wet room in the south-east corner, flights entered the wrong way | wet room along the north wall of the entrance end (bath, basin and washer, WC, west to east); entrance hall under it, door in the east wall; the stairs along the south wall |
| Kita B1 | stair along the north wall | stair in the south-east corner, climbed heading west from a landing at its east end |
| Kita 2F | flight to 3F beside the catwalk; the stair down on the north wall | the flight to 3F in the middle of the void, walked onto from the deck heading west; the stair down along the deck's south side; the catwalk ("Hall") along the south |
| Kita 3F | stair opening at the south, entered from the bedroom side; a wall between the DK and the bedroom | stair opening in the middle row, its head at the DK end; no wall between DK and bedroom |
| Kita 1F, 2F | kitchenette on the bedroom's north wall (as #552) | kitchenette down the bedroom's west wall |
| Fukuoka | the library's bed at the bottom of the room, the library opened into a new "WC hall", the corridor a row lower, bedroom 1 two rows deep; bedroom 2's plant moved from the top to between the futons and the loft bed | bunk at the top of bedroom 3, shelves under it, then the library floor, open to the corridor; the WCs open onto the corridor; bedroom 2 the alcove (plant) at the top, two futons, the loft bed |
| Kanazawa 1F | close; the WC is a toilet with a wall on two sides, not a room | a WC room with the toilet at its south end |
| Shiogama 1F, 2F; Kanazawa 2F | in step with the plans and with #552's floors but for the wall rows that became lines | no change in this revision |

Sketches of the six re-laid floors: `/work/media/558-design-kita.png`, `-fukuoka.png`, `-kanazawa1f.png`.

## Approach

**The rule for every floor: #552's floor as merged, the owner's corrections from this ticket, and nothing
else moved.** A wall that was a row of its own becomes a band on a line; rooms keep their width, depth,
order and furniture. Where a correction needs a place or a direction (Kita's stairs, the library's bed, the
kitchens), it is read off the plan image, not chosen. Where #552 differed from the plan and the owner did
not object (Kita 3F's kitchen on the north wall, Fukuoka's TV on the west wall), #552 stays, with one
exception: Kita's bedroom kitchenette goes to the west wall, as the plan draws it and as the owner asked for
Fukuoka's ("kitchen was oriented vertically").

**Built on this branch and kept as it is** (described in `gamev2/docs/landmarks-and-towns.md` "The
Devhouses" and `docs/architecture.md` "Collision Detection"):

- Edge walls: a sprite with `spriteMetadata.edge: 's'` blocks the south edge of its cell
  (`RoomManager.wallBetween`, checked in `CollisionSystem.checkCollision` / `checkSeatStep` and before a
  bump); the model, lint, `play.js` (`_`) and the `?debug` overlay know it.
- `plan=` floors in `tools/generate_devhouses.py`: rows and lines interleaved, `-` / `~` on a line a band
  (pieces chosen from neighbours: whole, `cap-w`, `cap-e`, `arm-e`, `arm-w`); `|` `!` `/` strips keep a
  cell and take the west room's floor with the east room's half over it; `rows=` for Tokyo and Osaka.
- Flights run east-west (`#` directly east or west of `u` / `d`: the arrival cell is the cell on the stair's
  other side; `-h` art), a street door in the east wall (`east=`), the void's drop tile (`below=`), grey
  tile, `devhouse-bed-h` (sat on at its pillow end), `devhouse-kitchen-v`, `devhouse-glass-v`.
- Shiogama 1F and 2F and Kanazawa 2F as built.

**Changed by this revision:** six floor grids, two zone lists, one legend letter. No engine, art or
generator-logic change. All six grids were checked by a scratch script (not built): widths, footprints
against `+`, band pieces the kit has, every free cell reached from the arrival cells with bands blocking,
no piece across a band, no tall piece south of a band, no band beside the void, at most 60% free, and the
held-key rule over every flight.

## Changes

Run everything from `gamev2/` with `export PYTHONDONTWRITEBYTECODE=1`.

### 1. `tools/generate_devhouses.py`

**Legend.** `ONE['j'] = 'bookshop-in-wall-a_0_0'` (a 1x1 bookcase seen from the front, already in the
palette, with its own bump line in `Interactions.js`): Fukuoka's library shelves, which cannot be the tall
`home-bookshelf` once the bed lies along the back wall.

**Zones** (the other entries stay):

```python
    'K1F': [('gravel', 7, 0, 8, 2), ('tile', 7, 3, 8, 5), ('tile', 8, 6, 8, 7), ('tatami', 0, 5, 3, 8)],
    'F1F': [('tile', 0, 5, 4, 6), ('tile', 9, 0, 10, 2), ('tatami', 6, 0, 7, 2), ('tatami', 12, 0, 13, 6)],
```

**Floors.** Replace these six `FLOORS` entries (shells do not change; `S1F`, `S2F`, `K2F` stay):

```python
 # Kita B1, under the entrance end: the chill-out room - shelf of games, TV, low table, a couch facing it,
 # beanbags; the stair in the south-east corner, climbed heading west from the landing at its east end
 'NB1': dict(wall='pppppp', front='      ', plan=[
    'S..V.p',
    '      ',
    '..N+..',
    '      ',
    'a.U+..',
    '      ',
    'a.....',
    '   -- ',
    'l.p#u.']),
 # Kita 1F, grey tile throughout: the bedroom (kitchenette down its west wall, its door in the south-east
 # corner), the courtyard, and the entrance end - bath, basin, washer and WC along the north wall, the hall
 # with the way in in the east wall, the stairs along the south wall (down at the west end, up at the east)
 'N1F': dict(wall='pnpppnpppppp', front='            ', east='   = ', plan=[
    'D.BB|qp|Abmx',
    '            ',
    '..++|.t|+...',
    '        -- -',
    'W...|...g...',
    '            ',
    '+...|.......',
    '        --- ',
    '+.......d#u.']),
 # Kita 2F: the bedroom, open to the void; the flight to 3F in the void, walked onto from the deck; the
 # catwalk along the south; the deck behind glass, a couch and a table, the stair down along its south side
 'N2F': dict(wall='pnpp   ppnpp', front='            ', below='grey', plan=[
    'D.BB   /Q+..',
    '            ',
    '..++   /N+..',
    '            ',
    'W... ##u...p',
    '            ',
    '+...   /....',
    '         -- ',
    '+........d#.']),
 # Kita 3F: the DK, the stair's opening in the middle (its head at the DK end), three beds, the shower room
 'N3F': dict(wall='pnpppnpppnpp', front='            ', plan=[
    'K+RX+..BBB|h',
    '            ',
    '.......+++|b',
    '     ---    ',
    'wHe..d##....',
    '     ---    ',
    'w+e......D|.',
    '            ',
    'p.........|x']),
 # Kanazawa 1F: living and dining, the tsuboniwa; the bath, washer and basin; the Japanese room; the WC a
 # room of its own (a cell of floor, the toilet at its south end, walled west, north and south), the basin and
 # shoe shelf by the door
 'K1F': dict(wall='pnppnppff', front='      =  ', plan=[
    'K+RQ+V|yi',
    '         ',
    '..wMe..:r',
    '         ',
    '..w+e.|:y',
    '       --',
    '..w+e.|.A',
    '         ',
    'u.......+',
    '-----    ',
    't.....|mb',
    '       --',
    's...|....',
    '         ',
    '....|..|x',
    '        -',
    'l...|..gb']),
 # Fukuoka: the kitchen down the west wall, living-dining, the bath under it; bedroom 3 - the bed lying
 # east-west along the back wall, the shelves under it, the library floor open to the corridor; one WC;
 # the corridor (row 3) running into bedroom 2 (plant, futon, futon, loft bed, as #552); bedroom 1 on boards;
 # the entrance
 'F1F': dict(wall='ppnppppnpppppn', front='          =   ', plan=[
    'WR.Q+|E+|xb|.p',
    '              ',
    '+......j|..|.F',
    '              ',
    '+.oMo|..|..|.+',
    '          -   ',
    '..o+o|.......F',
    '      - -     ',
    'V.o+o|B.B|.|.+',
    '- ---         ',
    'A...m|+.+|.|.Y',
    '              ',
    '+.b.b|q.t|.|.+']),
```

How each follows #552 and the plan:

- **Kita B1** (6x5). #552's room with the owner's furniture; the stair at the plan's place.
- **Kita 1F** (12x5). #552's columns: bedroom 0-3, wall 4, courtyard 5-6, entrance end 8-11. The wet room is
  rows 0-1 behind a band with its doorway at column 10; the block's west wall (column 7) stands beside the
  wet room only, so the hall (rows 2-3) opens onto the courtyard as the plan's glazed line does, and `7,4`
  is the landing of the stair down. Two beds; `D` (the tansu of #552) at `0,0`; `W` at `0,2`.
- **Kita 2F** (12x5, ten void cells). The bedroom has no wall to the void; the void is columns 4-6, rows
  0-3, less the flight `##u` on row 2 (the `u` stands in the glass line, column 7). Glass at `7,0`, `7,1`,
  `7,3`. The plant at `11,2` stands for the plan's black post.
- **Kita 3F** (12x5). #552's floor with its stair turned: `d##` on row 2, bands on the lines either side so
  it is entered from the west only; three beds; the dining table a column west so the cell you arrive on
  heading west has floor ahead, not a chair.
- **Kanazawa 1F** (9x9). As built, with three edits: the band under the living room covers columns 0-4 and
  the way south is column 5 (as #552); the WC is `8,6`-`8,7`, entered from `7,6`, with its toilet at the
  south end (`8,7`, as the plan), a strip west of the toilet (`7,7`) and bands on the lines over `8,6` and
  under `8,7`; the shoe shelf is back at `7,8` beside the basin.
- **Fukuoka** (14x7). #552's floor less its three part-rows of wall: the living room 5 rows and the bath 2;
  the library 3 rows, the corridor row 3, bedroom 1 3 rows with #552's seat and table; the WC 2x3 with one
  toilet and a band at column 10 on its south line; bedroom 2 down the east wall in #552's order and the
  plan's (plant, futon, futon, loft bed: the first build had put the plant between the futons and the
  loft bed). The library's way in from the living room stays at `5,1`.

Update the docstring's Kita and Fukuoka paragraphs to say the above. If an assert or lint fires on a grid,
move one piece by a cell, keep the room's place and contents, and say so in the summary; do not move a
room, a stair or a wall.

### 2. Build

```bash
python3 tools/generate_devhouses.py
python3 tools/config_to_tiled.py Shinjuku DevhouseKitaB1 DevhouseKita1F DevhouseKita2F DevhouseKita3F DevhouseKanazawa1F DevhouseFukuoka1F
node tools/play.js lint Shinjuku DevhouseKitaB1 DevhouseKita1F DevhouseKita2F DevhouseKita3F DevhouseKanazawa1F DevhouseFukuoka1F
```

Expected diff: six rooms and one transporter target in `Shinjuku` in `config.json`, seven `.tmj`. No PNG,
palette, prefab, world-map or other room changes (`git diff --stat` must show none; the other thirteen
Devhouse rooms come out byte-identical).

**Then compare with the plans, before anything else.** `node tools/play.js render <room> out.png` for the
six floors, and look at each beside its plan in `/work/media/558-plan-*`: every room of the plan in its
place, every stair where the plan draws it and climbing the way it draws. A floor that does not match is
not done. The design review built these grids in a scratch checkout and rendered them
(`/work/media/558-review-<floor>.png`): your renders should look the same.

### 3. Tests, the browser regression, docs — see Tests; docs:

`docs/landmarks-and-towns.md` "The Devhouses": the Floors row for Kita, Kanazawa and Fukuoka, the sentence
on Fukuoka's library (bed along the back wall, the shelves under it), the example in the east-west flight
paragraph (Kita 1F's `d#u`), and one sentence stating the rule under Approach (a floor is #552's with the
owner's corrections; places are read off the plans). `tools/browser/README.md`: Kita's way up is walked
into heading west.

## Data and interfaces

No schema, engine, sprite or palette change. `Shinjuku` 32,20 now lands on `DevhouseKita1F` 15,7 (the mat
is 16,7, east of you). The other three street doors land where they do today (`DevhouseShiogama1F` 12,10,
`DevhouseKanazawa1F` 11,12, `DevhouseFukuoka1F` 13,10).

Stairs, room cells (stair → where it lands; "from" is the one side it is walked into from):

| Flight | Up | Down |
|---|---|---|
| Kita B1-1F | 14,8 from E → 1F 11,8 | 12,8 from W → B1 15,8 |
| Kita 1F-2F | 14,8 from E → 2F 12,8 | 13,8 from W → 1F 15,8 |
| Kita 2F-3F | 11,6 from E → 3F 8,6 | 9,6 from W → 2F 12,6 |
| Kanazawa 1F-2F | 5,8 from N, E → 2F 5,8 | 5,7 from S, E → 1F 5,7 (unchanged) |

The same step repeated from each landing cell meets floor, a wall or furniture, never an exit: 1F 15,8 is
under the door's row (the mat is 16,7), and `Shinjuku` 33,21 is pavement.

## Tests

`tools/tests/devhouse.test.js` (edit the expectations; no rule is loosened):

- flights: Kita's `u` on B1 and on 1F are both at 14,8 (was 12,4).
- `PLAN`: Kita B1 `home-tv` 1, `home-bookshelf` 1, `lobby-sofa-back` 1, `openplan-beanbag-w` 2, `home-table`
  1, `home-plant` 2. 1F `home-bed` 2, `devhouse-kitchen-v` 1, `home-kitchen` 0, `home-tansu` 1,
  `devhouse-clothes-rack` 0, bath, toilet, basin, washer, garden seat, getabako 1 each. 2F `home-bed` 2,
  `devhouse-kitchen-v` 1, `home-kitchen` 0, `home-tansu` 1, `lobby-sofa` 1, `home-table` 1,
  `devhouse-glass-v` 3, `devhouse-stairwell-h` 3, `home-tv` 0. 3F as today plus `devhouse-basin` 1,
  `home-tansu` 1. Kanazawa 1F as today. Fukuoka as today but `home-bookshelf` 0, `bookshop-in-wall-a` 1,
  `devhouse-garden-seat` 1, `devhouse-side-table` 1.
- laid / free: `KitaB1 [30, 17]`, `Kita1F [60, 34]`, `Kita2F [50, 29]`, `Kita3F [60, 31]`,
  `Kanazawa1F [81, 43]`, `Fukuoka1F [98, 41]`; Shiogama's two and Kanazawa 2F as today. Kita 2F's box less
  its laid cells is 10.
- Kita 2F: ten `devhouse-drop` cells (room 8-10 on rows 4, 5 and 7, and 8,6), none walked on; the flight is
  9,6 and 10,6 (`stairwell-h`) and 11,6 (`stairs-up-h`); the catwalk 8-11,8 walked; glass at 11,4, 11,5,
  11,7; still no wall or glass on columns 5-8.
- **New assertions, one per thing that drifted** (so it cannot again): Kita 1F's bath, basin, washer and
  toilet are on row 4 at columns 12-15, in that order, its stairs on row 8 with `stairs-down-h` at 12 and
  `stairs-up-h` at 14, its mat at 16,7, `devhouse-kitchen-v` at 4,6 (also on 2F); Kita B1's stair at 14,8;
  Kita 3F's `stairs-down-h` at 9,6 with the stairwell east of it and no `devhouse-wall-v` on column 10;
  Fukuoka's `devhouse-bed-h` at 9,4 (the library's top row) with the bookcase at 10,5, the corridor row 7,
  columns 9-15, standable, the toilet at 12,4 and a band on the line under 13,6, the two `home-bed` at 9,8
  and 11,8 on boards, bedroom 2 down column 16 as `home-plant` at 16,4, the two futons at 16,5 and 16,7,
  `devhouse-bunk` at 16,9.
- Kanazawa 1F: the WC's floor 13,10 and its toilet 13,11, both on tile; a strip west of the toilet (12,11),
  a band north of the WC (on 13,9) and one south of the toilet (on 13,11); 12,10 standable (the WC's
  doorway); `home-getabako` at 12,12.
- The test "every cell of every Devhouse floor is walked to" starts from a free cell north or south of each
  room's first exit. Kita 2F's first exit is now the flight to 3F, which stands in the glass line with
  glass north and south of it, so the test finds no cell and throws. Let it look on all four sides
  (`[[0, -1], [0, 1], [-1, 0], [1, 0]]`); nothing else in it changes.

`tools/tests/edge-walls.test.js`: Fukuoka's corridor is a row up. The band pushed against is at 9,7 (bed
behind it at 9,8), the doorway beside it 10,7 → 10,8; the pillow of the `bed-h` is 9,4, got onto from 9,5
heading north, its foot 10,4 no seat; the scratch band that seals a floor goes on the corridor cell over
bedroom 2's lower passage (15,7) and the test expects the cells it then seals; `play.js` is asked for row 7.

`tools/browser/regress.js` `devhouseWall`: `['DevhouseKanazawa1F', 6, 8, 10]` (the doorway is column 10)
and `['DevhouseFukuoka1F', 9, 7, 10]`.

Run (from `gamev2/`): `node tools/test_game.js devhouse edge` while working; once before committing
`node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `node tools/browser/regress.js`.

As a player, desktop and a 667x375 touch phone: in by Kita's street door, every Kita flight up and down
with the key held (B1 to 3F and back), across the catwalk, round the 3F stairwell to the beds; Fukuoka from
the door to the library, into its bed, the WC, bedroom 2; Kanazawa's WC in and out. Save a screenshot of
each of the six floors to `/work/media/` as `558-after2-<floor>.png`, and in the summary set each beside its
plan image by name so the owner can compare them.

## Risks and open questions

- **Readings that are still mine**, each one grid edit if wrong: Fukuoka's lower bedroom on boards ("lower
  bedroom has floorboards not tatami", though the plan tints it); the library's bunk as a single bed lying
  east-west (a `bunk-h` would be new art); Kita's kitchenette on the west wall (the plan; #552 had it on the
  north wall and the owner did not mention it); two beds on Kita 2F ("same issue as 1F"); three beds on 3F.
  "downs." in the owner's 2F note is not understood and nothing was done for it.
- **Which way Kita's flights climb is read from the plan's geometry, not its arrows.** The plan puts its
  arrow mark at the west end of the 1F, 2F and 3F flights and the east end of B1's, so the marks cannot all
  mean the same end. B1's flight is shut in on three sides and open only at its east end, so it climbs
  west; the 2F flight stands in the void and is open only to the deck at its east end, so it climbs west
  too. The design has every flight climb west, each one stacked over the last: you arrive at a flight's
  west end on the floor above (`d`'s landing on 2F and 3F, and 1F's stair down landing west of the
  stairwell), as the plan draws the openings. The other reading, 1F to 2F climbing east from the hall's
  west end (switchback stacking), needs two stair rows on 1F and moves the 2F deck stair, so it is not
  done. If the owner reads it that way, it is a change to two grids.
- **Not as the plan, kept from #552 because the owner called them fine or the art cannot do it:** Kita 3F's
  kitchen on the north wall (plan: south), TVs on a north or west wall (plan: Fukuoka's on the south wall),
  futons and Kita's beds lying north-south, Kanazawa's kitchen on the north wall (plan: west).
- **Kita 1F's two flights are end to end** (`d#u`), where the house stacks them: the stair row needs
  columns 7-11, so the courtyard-side wall stops at the wet room and `7,4` is open floor.
- **Kita 2F's flight stands alone in the void**, joined to the deck at its east end only, as the plan
  draws it. `interiors.outline` takes the shape (no hole, no cells touching at a corner only); look at it
  in the browser, and at the `u` standing in the glass line.
- **Shiogama and Kanazawa 2F are not re-laid.** I compared the built floors with the plans and #552 and
  found the same rooms in the same places. If the owner sees drift there, the room needs naming. On
  Shiogama 1F three of the six dining chairs cannot be sat on (stairwell, counter and table round them);
  the room is three cells wide, so this is left.
- Serial map data: `DevhouseKitaB1`, `DevhouseKita1F`, `DevhouseKita2F`, `DevhouseKita3F`,
  `DevhouseKanazawa1F`, `DevhouseFukuoka1F`, and one transporter in `Shinjuku`. After a rebase re-run
  section 2 rather than merging JSON.

## Review

Checked against the code by building the six grids in a scratch checkout: the legend letter added, the
generator run, `config_to_tiled.py` and `play.js lint` on the seven rooms, then the devhouse tests run
against the result. The generator's asserts pass, all seven rooms lint clean, and `config.json` changes in
those seven rooms only. The laid/free counts are the ones under Tests, and the held-key and
walk-every-flight tests pass unchanged. The flight landings, the Shinjuku target (15,7), the regress.js
cells and the edge-walls cells match the grids. Renders: `/work/media/558-review-*.png`.

| # | Criticism | Fix | Adopted |
|---|---|---|---|
| 1 | **Fukuoka's bedroom 2 still has the first build's drift.** The design re-lays Fukuoka "as #552", but its column 13 runs futon, futon, plant, loft bed. #552 and the plan run plant (the alcove at the top), futon, futon, loft bed. This is the kind of quiet move the owner rejected. | Column 13 is `p F + F + Y +` top to bottom. Same pieces and the same laid/free counts (98, 41); a test pins it. | Yes |
| 2 | **Kanazawa's toilet is at the wrong end of the WC.** The design's own table says the plan's WC has "the toilet at its south end", but the grid puts the toilet at `8,6` (north) and the floor at `8,7`. | Swap them: floor `8,6` entered from `7,6`, the toilet at `8,7` with the strip west of it at `7,7`; the bands stay where they are. Lints clean, same counts (81, 43); the tests move to 13,10 / 13,11 / 12,11. | Yes |
| 3 | **A test the design did not list breaks.** "every cell of every Devhouse floor is walked to" looks for a free cell north or south of each room's first exit. On Kita 2F that exit is the flight to 3F, standing in the glass line, so the test throws `beside is not iterable`. | Look on all four sides. Added under Tests. | Yes |
| 4 | **The plan's stair arrows contradict each other.** The arrow mark is at the east end on B1 and at the west end on the other three floors, so "climbing the way it draws" cannot be read straight off the arrows. | Checked against the geometry: B1's flight and the 2F flight each have only one open end, and both climb west. The design's every-flight-west stacking is consistent with both and with where each floor's opening is. No grid change; recorded under Risks as a reading, with the other reading and its cost. | Yes (documented) |
| 5 | Kita 1F's wet room is one room with one doorway (bath, basin, washer, WC). The plan gives the WC its own room and door. | A north-south wall between the washer and the WC, and a doorway from the hall for each. | No: #552 had them together, and the owner did not mention it. Under the rule "nothing else moved", it stays. |

## History

The first design and its review (twelve points, nine adopted) are in this file at `62b4636f`; what they
specified for the engine, the art and the generator is built and described in the docs named under
Approach. The review of this revision (five points, four adopted) is the Review section above.
