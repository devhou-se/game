# Tokyo: Shiba Park moved south of the palace, Marunouchi's line cut and south edge finished (#506; part 4 of #484)

Checked against `master` at `5e0bdc60`. Paths are under `gamev2/` unless they start with `../` or
`docs/workshop`. Cells are a district's own unless they say **city** or **world**. Room keys: `Tokyo` is the
Imperial Palace, `Palace` is Marunouchi, `Park` is Shiba Park.

## Context

Step 3 of the order in `docs/tokyo-redesign.md` (#503). #504 moved Tokyo Tower into `Park` and #505 rebuilt
Shinjuku west of the palace. `Park` still sits south of `Palace` at the city's south-east corner, joined to
the rest only through the Palace/Park road; the palace's south crossing faces a fence; the railway runs on
west of Tokyo Station through the wood to the city's edge (`/work/media/506-city-before.png`).

Outcome:

- `Park` is at world (37,42), directly south of `Tokyo`: its north road is the avenue in front of the palace,
  its west road is Tokyo's west road carried south, its east road the avenue beside Marunouchi. Not one Park
  cell changes coordinates. The city is 199x86.
- You walk Tokyo - Park over the palace crossing, Park - Marunouchi along the whole of the avenue between them
  (Park's east zebra, Marunouchi's south street), Shinjuku - Park and Asakusa - Park at the two crossroads,
  with no fade. `?stitch=0` has the seams of Park and Palace (Tokyo's side of the palace crossing is #507's).
- `Palace` is 59x23: no rail west of the station, a two-row south pavement with the edge fence, the south-east
  box a bend.
- No room key or interior key is renamed. `PalaceHallTokyo1`, `ShrineTokyo1` (doors in `Tokyo`, untouched),
  `TokyoStation`, `LobbyPalace1..2`, `KonbiniPark1..2`, `ShrinePark1`, `PagodaPark3` and `DevhouseTokyo*` keep
  their doors and are walked to from every district (a test holds it).

`/work/media/506-city-planned-pasteup.png` is today's six room renders pasted at the planned offsets, later
room over earlier (a picture: nothing was built). It shows the roads agreeing tile for tile; it does not show
the palace zebra on Park's row 0-2, the T-junction, the track cut, Palace's row 22 or the `patch`.
`/work/media/506-park-marunouchi-seam-pasteup.png` is the same picture at the avenue between Park and
Marunouchi.

Rooms touched: **Park**, **Palace** (maps and seam transporters), `cities.TokyoCity` (Park's offset, `patch`),
`districts.Palace`, `districts.Tokyo` (bounds only), `../devhouse.world`, `assets/map`. `Tokyo`, `Market`, `Shinjuku`, `Karuizawa` and every
interior are not written. No art, no palette entry, no `src/` behaviour.

## Approach

**Park moves by offset only; overlaps do the joining** (the plan's fixed part). Park stays fourth in
`cities.TokyoCity.rooms`, after Tokyo, Market and Palace, so it owns what it covers:

| Park cells | Lie over | What drops out of the city there |
|---|---|---|
| (0..55, 0..4) | `Tokyo` (3..58, 41..45) | Tokyo's copy of the avenue with the palace zebra (29..31, 41..43), its signal (32,42) with foot (32,44), the fence on row 45 |
| (55..58, 0..5) | `Market` (0..3, 42..47) | the lantern at (2,45..46) |
| (55..58, 5..27) | `Palace` (0..3, 0..22) | the lantern at (2,0..1) |

Read cell by cell, Park's rows 0-4 are Tokyo's rows 41-45 (kerbs, centre line, both pavement rows, the
pavement corner at Tokyo (55..56, 44..45)) and Park's columns 55-58 are Palace's 0-3 (centre line, kerb,
two pavement cells), but for what the table lists and the junctions below. So:

- **Park takes over the palace crossing**: the zebra on Park (26..28, 0..2) and the signal at (29,1), foot
  (29,3), the same city cells Tokyo's stand on. South of the zebra (27..28, 4) are open between the 7-Eleven
  and the pagoda, so the crossing leads into the park two cells wide.
- **The two lanterns are not re-laid.** They flanked the Market/Palace seam on a pavement that is now the east
  side of a through avenue; the plan lists lanterns among what an overlap may drop. They stay in Market's
  and Palace's own maps.
- **Park's own map changes only where you could stand or where it reads wrong on its own**: the zebra and
  signal, and the T-junction with Marunouchi's south street. Everything else the city needs is `patch`.

**The T-junction is in Park's own map, the two crossroads are `patch`.** Marunouchi's south street (Palace
rows 18-20 = Park rows 23-25) ends on Park's east road. Park's map gets the box (54..56, 23..25), closed on
the west, and the street's two cells (57..58, 23..25) as road to its east edge, with the pavement turning
into the street. It reads the same stitched and alone (alone, the stub leads to the seam), so it is map
data, laid by `square_junctions.py`. The north-west and north-east boxes stay a T and a bend in Park's own
map (alone, nothing joins them from the north or east) and `patch` opens them in the city, as today.

**Seams: three cells each way on the south street, three on the palace crossing; the torii pair goes.** A
seam cell leads to the first cell past the overlap, as `tools/tokyo.py` says for Shinjuku:

| From | To | Why there |
|---|---|---|
| `Palace` (0, 18..20) | `Park` (54, 23..25) | Palace column 0 is Park column 55; 54 is the next cell west (the plan's target was (52, ..), the far pavement: 54 keeps the step one cell long and lands on the road you were on) |
| `Park` (58, 23..25) | `Palace` (4, 18..20) | Park column 58 is Palace column 3 |
| `Park` (26..28, 0) | `Tokyo` (29..31, 40) | Park row 0 is Tokyo row 41; row 40 is Tokyo's pavement at the palace gate |

Removed: `Palace` (38..39, 21) -> Park and `Park` (38..39, 0) -> Palace. Tokyo (29..31, 45) -> Park is #507's
(it needs Tokyo's fence opened). Until then `?stitch=0` walks Park -> Tokyo there and Tokyo -> Park by way of
Market and Marunouchi; nothing checks for a return seam.

**The seams live in `tools/tokyo.py` and `generate_shinjuku.py` pins them**, as it already pins Tokyo's two
gate seams: Park and Palace are ported maps with no generator, and this keeps `check_generators.py` holding
them. #507 adds Tokyo's three to `seams('Tokyo')` and they are pinned with no other change.

**Palace** (the plan's targets, kept): the track and its colliders go from columns 0-6 with the cone at (2,4),
so the line ends under the station's west wing (the sprite is columns 7-47) and the ambient train fades on
the rails behind the roof line (`AmbientTrains` treats an end inside the room as closed; no code). Row 22 is
added: pavement with `fence-barriers_1_2` and colliders on (4..58, 22), as on Park's row 43. The south-east
box becomes a bend and the road cells (54..56, 21) pavement. The lanterns at (37,20..21) and (40,20..21)
stood in for Park's torii across the road and go. Palace's own columns 0-3 keep the west road (hidden in the
city; alone, it is the way from Market's seam to Park's).

**How the ported maps are edited**: as #504 and #505 did. `stamp_prefab.py` for prefabs, `square_junctions.py`
for junction boxes, road arms and pavement (its tables updated, so a later run does not undo this), one
throwaway script for the rest, then `config_to_tiled.py`. No `.tmj` is edited by hand.

**Not done here**: a fence down Park's east pavement where it now faces the wood south of Marunouchi (Park
(58, 28..42)). The barrier set has no piece for an east edge (`fence-barriers_0_2` is a rail on a cell's west
side), the plan asks for none, and open pavement meets backdrop today at Tokyo (55..56, 45). See Risks.

## Changes

### 1. `tools/tokyo.py`

- `AT['Park'] = (85, 42)` (drop the "#506 moves Park" comment); `SIZE['Palace'] = (59, 23)`.
- Docstring: Palace `59x23`, Park `at (85, 42)  Shiba Park, directly south of Tokyo`; a paragraph on Park's
  overlaps (the table above in words) and that Tokyo's side of the palace crossing is #507's.
- Constants and seams (plain literals, one line each):

  ```python
  CROSSING = (26, 27, 28)       # Park: the palace crossing's columns on its row 0 (Tokyo's 29-31)
  STREET = (18, 19, 20)         # Palace: the rows of Marunouchi's south street (Park's 23-25)
  ```

  `seams('Park')`: `[t(x, 0, 'Tokyo', x + dx, dy - 1, hidden=True) for x in CROSSING]` then
  `[t(pw - 1, y + py, 'Palace', pw - px, y, hidden=True) for y in STREET]`, and `seams('Palace')`:
  `[t(0, y, 'Park', px - 1, y + py, hidden=True) for y in STREET]`, where `(dx, dy)` is Park's `AT` less
  Tokyo's (3, 41), `(px, py)` Palace's less Park's (55, 5) and `pw` Park's width (59): the cells in the
  Approach table. `seams('Tokyo')` is unchanged; the docstring of `seams` lists the two new districts.

### 2. `tools/generate_shinjuku.py`

The pin loop becomes `for district in ('Tokyo', 'Park', 'Palace'): for t in tk.seams(district): rg.pin(cfg['rooms'][district]['transporters'], t)`.
Docstring: it pins the ported districts' seams that `tokyo.py` lists (Tokyo's gate cells, Park's six,
Palace's three); the build order's `config_to_tiled.py` line names Park and Palace too. Nothing of the room
it builds changes.

### 3. `tools/square_junctions.py`

| Table | Entry |
|---|---|
| `JUNCTIONS['Palace']` | `(-1, 18, 'W')` (Park's T with the south street, the half Palace's own map has; same tiles as before) and `(54, 18, 'SE')` (the east road turns west into the south street) |
| `JUNCTIONS['Park']` | add `(54, 23, 'W')` (Marunouchi's south street ends on the east road) |
| `ARMS['Park']` | `[(57, 23, 2)]` (the street's last two cells, to Park's east edge) |
| `PAVEMENT['Palace']` | `(57, 16, [RUN] * 5)`, and `(2, 21, [row21, row22])` over columns 2-58: row 21 `corner-nw`, 54 x `edge-n`, `center`, `edge-e`; row 22 `edge-w`, `center`, 54 x `edge-s`, `corner-se` (build the strings with `' '.join`) |
| `PAVEMENT['Park']` | add `(57, 21, ['edge-w center', 'corner-sw edge-s'])` and `(57, 26, ['corner-nw edge-n', 'edge-w center'])` (the pavement turns into the street on both sides) |

Docstring rewritten for the built city: Palace no longer holds copies of Park's top boxes; the east road is
the city's edge in Market and Palace only; Park's lone map closes its north-east box and `patch` opens it.
The follow-up line names `config_to_tiled.py Tokyo Market Palace Park`.

### 4. `tools/districts.py`

`'Palace'` bounds `(4, 5, 52, 20)` (columns 2-3 are Park's in the city) and `'Tokyo'` bounds `(6, 5, 54, 40)`
(rows 41-44 are Park's in the city from this change; the plan's figure). `stand`s unchanged. Park's
`(4, 3, 52, 37)` stands. Re-running `districts.py` rewrites each district's `spots` list from the new
bounds: a spot that leaves Tokyo's or Palace's list is named in the summary.

### 5. Data, by command, from `gamev2/` in this order

`../devhouse.world`, by hand (pixels): `park.tmj` `x` 2368, `y` 2688; `palace.tmj` `height` 1472.

A throwaway script (not committed; the writer every tool uses):

```python
import json
cfg = json.load(open('config.json')); pal, rooms = cfg['tilePalette'], cfg['rooms']
P = {l['name']: l['tiles'] for l in rooms['Palace']['layers']}
for x in range(7):                                   # the line ends at the station
    assert pal[P['Over Floor'].pop(f'{x},3')] == 'train-track_0_0'
    P['Colliders'].pop(f'{x},3', None)               # (0,3) and (1,3) had none: the road crossed there
rooms['Palace']['worldHeight'] = 23 * 64             # row 22
rooms['Palace']['boundary'] = [[0, 0], [59, 0], [59, 23], [0, 23]]
for x in (0, 1):
    P['Floor'][f'{x},22'] = P['Floor'][f'{x},21']    # the west road runs on (Park's east road, in the city)
for x in range(4, 59):
    P['Collidables'][f'{x},22'] = pal.index('fence-barriers_1_2')
    P['Colliders'][f'{x},22'] = pal.index('gk_blank')
for room, other in (('Palace', 'Park'), ('Park', 'Palace')):      # the torii pair of seams
    rooms[room]['transporters'] = [t for t in rooms[room]['transporters'] if t['targetRoom'] != other]
road, brick = 'road-{}_0_0'.format, 'flat-grey-brick-autotile_{}'.format
cfg['cities']['TokyoCity']['patch'] = {'Park': {'Floor': {
    **{f'{x},0': road('plain') for x in (0, 1, 54, 55, 56)}, '56,1': road('plain'), '56,2': road('plain'),
    **{f'{x},{y}': road(r) for x in (57, 58) for y, r in enumerate(('edge-top', 'div-horizontal', 'edge-bottom'))},
    '57,3': brick('corner-nw'), '58,3': brick('edge-n'), '58,4': brick('center')}}}
open('config.json', 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
```

Then:

```bash
python3 tools/square_junctions.py        # expect Palace: 65 cells, Park: 18 cells (below)
python3 tools/stamp_prefab.py Palace --remove traffic-cone 2 4 --remove lantern-red 37 20 --remove lantern-red 40 20
python3 tools/stamp_prefab.py Park --add crossing-h 26 0 --add crossing-h 27 0 --add crossing-h 28 0 --add traffic-light 29 1
python3 tools/sync_cities.py             # Park -> (37, 42); needs Palace 59x23 in both files
python3 tools/generate_shinjuku.py       # pins the nine new seams; AFTER the zebra (stamp_prefab refuses to cover a transporter)
python3 tools/districts.py
python3 tools/config_to_tiled.py Palace Park
python3 tools/make_worldmap.py --pil
```

What `square_junctions.py` must report, and nothing else:

- **Palace** (65): (54,20), (55,20) `road-edge-bottom`, (56,20) `road-corner-se`; (53..56, 21) `edge-n`, (57,21)
  `center`; all 57 cells of (2..58, 22).
- **Park** (18): (55..56, 23..25) `road-plain`; (57..58, 23) `road-edge-top`, (57..58, 24)
  `road-div-horizontal`, (57..58, 25) `road-edge-bottom`; (58,21) `center`, (57,22) `corner-sw`, (58,22)
  `edge-s`; (57,26) `corner-nw`, (58,26) `edge-n`, (58,27) `center`.

Both stamp runs must pass without `--allow-overlap`. Expected afterwards: `cities.TokyoCity.rooms` is Tokyo
(34,1), Market (92,0), Palace (92,47), Park (37,42), Karuizawa (-48,8), Shinjuku (0,1), order unchanged;
Park's and Palace's new seams are last in their transporter lists; `check_generators.py` is clean (every
interior generator judges its door in the city and must still find it).

The `patch`, in the city: both crossroads, city (84..86, 42..44) and (139..141, 42..44), are nine cells of
`road-plain`; Market's south road runs into the east one through Park (57..58, 0..2); the pavement south-east
of it turns the corner on Park (57..58, 3..4). Nothing in it changes where you can stand.

### 6. Comments

- `src/systems/CityStitcher.js`: in `buildBackdrop`, the `edges` comment names Park's west road (not "the road
  down Palace's west side"). `src/AmbientTrains.js` header: Tokyo's line ends inside `Palace`, under Tokyo
  Station's west wing, not in the woods. No code in `src/` changes.
- `tools/fix_fences.py`: Palace joins the districts whose barrier is intentional. `tools/seal_tracks.py`
  docstring: the example crossing is Palace's east road, (54..56, 3).
- `tools/browser/regress.js`, the comment over `avenue()` and at its two call sites: the walk onto the
  avenue now starts on Shiba Park's cells of the crossroads (the function finds them from the data and needs
  no change).

### 7. Docs

- `docs/tokyo-redesign.md`: `#506 | built`; the `Palace`, `Park` and `TokyoCity` bullets and the Links rows
  turned into what was built (the landing cells Park (54, 23..25); the patch cells; row 22; the lanterns at
  (37,20..21) and (40,20..21); the two lanterns the overlap drops); `Shinjuku`'s "Until #506" sentence goes;
  the Path safety bullet on `districts.py` bounds says Tokyo's and Palace's were trimmed in #506.
- `docs/landmarks-and-towns.md`: a section after Shinjuku's, "Shiba Park and Marunouchi, south and south-east
  of the palace (#506)": where each sits and what it overlaps, the palace crossing, Park's ways in (the
  crossing, the east zebra, the torii on the avenue, the two crossroads), the T-junction, Marunouchi's cut
  line, bend and fenced south pavement, the seams, the commands of Changes 5 as a one-off on ported maps,
  the tests. The landmark table's Tokyo Tower and Tokyo Station rows and the Districts table's `Palace` and
  `Park` rows say where the district is (Shiba Park south of the palace across the avenue; Marunouchi
  south-east, across the avenue from Shiba Park). Shinjuku's "Until #506" bullet goes; Karuizawa's "No track"
  bullet loses "the Palace line's cutting passes under Karuizawa".
- `docs/stitched-city.md`: Park's offset and the city's size (199x86, `depthScale` 0.97, 86 rows); the overlap
  list (Park over Tokyo five rows, over Market and Palace four columns; Palace/Park is no longer four rows);
  the seam counts (32, in both places that give one); `patch` as built; the woods paragraph (`edges` draws
  Park's west kerb; no line is carried west, `extend*` is unused until #508 removes it); "Road junctions"
  (fifteen boxes, Park's T, Palace's bend, the patch cells) and "The east road is the edge of the city"
  (Market and Palace only; Park's east road is the avenue beside Marunouchi); the Shinjuku paragraph's
  offsets, "ends there in a T" and "Until #506" bullet.
- `docs/ambient-traffic.md`: Palace's track is columns 7-58 and only the east road crosses it; the "(2,2) must
  stay open" rule goes (the strip behind the station opens onto the west yard); stitched, the line ends at
  the station and the train fades on the rails behind the roof line.
- `docs/buildings-and-street-props.md` (signalled crossings: Park's north road at the palace path, drawn by
  Park in the city), `docs/tools-play-test-studio.md` (the overlap example and the covered seams: Palace
  (0, 18..20) under Park), `tiled/README.md` (the overlap list and whose copy to edit, Palace's level crossing
  cells, the junction list), `CLAUDE.md` ("pinned by `generate_shinjuku.py`": Tokyo's gate cells and Park's
  and Palace's seams).

## Data and interfaces

- `rooms.Palace`: `worldHeight` 1472, `boundary` to row 23; layers as above; transporters: two to Park removed,
  three added last.
- `rooms.Park`: layers as above; transporters: two to Palace removed, six added last. Doors, NPCs and every
  other cell unchanged.
- `cities.TokyoCity.rooms[3]` (Park): `x` 37, `y` 42. `patch.Park.Floor`: 16 cells. `backdrop`: unchanged.
- `districts.Palace[0].bounds`: `[4, 5, 52, 20]`; `districts.Tokyo[0].bounds`: `[6, 5, 54, 40]`.
- `../devhouse.world`; `assets/map/world-map.{png,json}`; `tiled/palace.tmj`, `tiled/park.tmj`.
- Seam transporters among the six districts: 27 -> 32.
- Saves: paint is kept per district; `AchievementManager` already hands a painted cell to the district that
  owns it now. No migration.

## Tests

### Update (each fails or goes stale on a number this change moves)

- **`tools/tests/roads-waterways.test.js`**
  - "a road over a train track...": Palace's crossings are `['54,3', '55,3', '56,3']` (the east road only).
  - "road junctions are plain boxes" (#179): the patch loop. Park's own row 0 is unchanged; stitched,
    (56,0) is `road-plain`. Add (56,1), (56,2): own `road-edge-right`, stitched `road-plain`; and
    (57..58, 0..2): own brick, stitched `road-edge-top` / `road-div-horizontal` / `road-edge-bottom`. Comment:
    Tokyo's, Market's and Shinjuku's roads run into Park's top row now.
  - "each district on its own..." (#247): title and comments (Palace keeps its half of Park's T-junction with
    the south street, not copies of Park's top boxes); the `[17, 21]` rows become `[17, 21, 22]`; add Park's
    own box: (54, 23..25) `road-edge-left`, (55..56, 23..25) `road-plain`, (57..58, 23..25) the three road rows.
  - "the east road is the city's edge" (#240): the kerb down column 56 is Market rows 3 to the last and
    Palace rows 0-19, ending in `road-corner-se` at Palace (56,20), with Palace (56, 21..22) brick. Park's
    column 56, on its own, is `road-edge-right` on rows 1-40 but `road-plain` on 23-25 (corners at rows 0 and
    41 as before), and (57..58, y) is brick but on rows 23-25. The straight-run list is Market 3-7 and 40-46,
    Palace 16-20, Park 0-4 and 37-41; Palace's bend is (57..58, 21) `center`, `edge-e` and (57..58, 22)
    `edge-s`, `corner-se`. In the city, the open-pavement-on-the-east-edge loop reads Market 3, Market 42 and
    Palace 18 (Park's column 58 is city column 143 now: assert that instead).
- **`tools/tests/shinjuku.test.js`**: test 1, Park `{ x: 37, y: 42 }` and the city `[199, 86]`; the stitched
  walk becomes two legs, `walk('Park', 3, 1)` with `['Karuizawa>Shinjuku', 'Shinjuku>Park']` (the avenue runs
  on as Park's north road), then `walk('Tokyo', 6, 40)` with `['Park>Tokyo']`; the comment on the kerb cell
  (36,45).
- **`tools/tests/karuizawa.test.js`**: the city is `[199, 86]` (message: as tall as Shiba Park's south edge).
- **`tools/tests/stitched-city.test.js`**, "a cell two districts share...": take the shared Market/Palace cell
  from the cells **Palace owns** (`rm.districtsAt(...)[0].room === 'Palace'`). The first one found today is on
  the west road, which is Park's now, where Palace's collider is rightly ignored.
- **`tools/test_blog_to_npc.py`**, `test_city_reach`: the same, in Python: skip a shared cell that a district
  listed after Palace covers (`sorted(reach['Palace'])` starts at (0,0), Park (55,5) in the city).
- **`tools/tests/studio-editor.test.js`**: the comment on the covered seam (the literals stand).
- **`tools/tests/wanderers.test.js`** should pass as it is. If it names somebody new, see Risks.

### Add: `tools/tests/park-marunouchi.test.js` (names end `(#506)`)

Helpers as in `shinjuku.test.js` (`floor`, `solid`, `open`, `seam`, `tokyo.py` read from its text).

1. **Where they are**: `cities.TokyoCity.rooms[3]` is Park (37,42); Park's offset is Tokyo's plus (3,41) and
   Palace's less (55,5); Palace is 59x23, Park 59x44; `devhouse.world` agrees; the city is 199x86 with the
   order unchanged. Owners, by `rm.districtsAt(...)[0].room`: Tokyo (10,42), Tokyo (58,45), Market (2,43) and
   Palace (2,10) are Park's; Tokyo (10,40), Palace (4,10) and Market (4,43) their own; Tokyo (2,44) Shinjuku's.
2. **The palace crossing is Park's**: `crossing-h-top/mid/bottom` on Park (26..28, 0..2) and nowhere else on
   rows 0-2; `traffic-light_0_0` at (29,1), (29,3) solid; they are Tokyo's own zebra and signal moved by
   (-3,-41) (read Tokyo's map, do not repeat the numbers); (26..28, 3) and (27..28, 4) open.
3. **The T-junction and the street**: Park's cells listed under Changes 5, the signal foot (57,22) still solid,
   the rest of (57..58, 21..27) open; Palace (2..3, 18..20) and Park (57..58, 23..25) hold the same tiles.
4. **Marunouchi**: `train-track_0_0` on exactly (7..58, 3), every one of (7..47, 3) under the station sprite
   (anchored (7,2), 41 wide); (0..6, 3) open; no `traffic-cone` at (2,4); no `red-lanterns_*` on rows 20-21;
   row 22: the floor pieces, `fence-barriers_1_2` and solid on (4..58), open on (0..3); the bend's nine cells;
   the station door (27,9), the two lobby doors and the home (21,13) where they were.
5. **Nothing inside Park moved**: its transporters that are not seams are exactly today's six, in order:
   (25,7) `KonbiniPark1`, (34,24) `KonbiniPark2`, (41,13) `ShrinePark1`, (13,16) `DevhouseTokyo1F`, (34,17)
   and (35,17) `PagodaPark3`;
   the tower at (8,17), the Devhouse at (10,9), the torii top at (36,0); NPC homes (23,3), (23,4).
6. **Seams**: Park's to siblings are exactly the six, Palace's to Park the three, each as in the Approach
   table and equal to `tokyo.py`'s; none on Palace (38..39, 21) or Park (38..39, 0); every seam cell and
   landing cell open, no landing cell a transporter; no NPC home or dated stand of the room on a seam cell, a
   landing cell or a cell next to a seam cell. With `worldWith(false)`: Palace (1,19) step west lands Park
   (54,24); Park (57,24) step east lands Palace (4,19); Park (27,1) step north lands Tokyo (30,40); from
   Tokyo's start every district is still reached.
7. **The patch and the city's roads**: `patch.Park.Floor` is exactly the 16 cells; in the stitched room both
   crossroads are nine `road-plain`; no `Backdrop ...` layer holds a `train-track` tile and every track tile
   of the city is on city row 50, columns 147-198; the backdrop gives Park's west road its kerb, city
   (84, 47..82) `road-edge-left` and (84,83) `road-corner-sw`.
8. **Walking it, stitched**: with a `walk` like `shinjuku.test.js`'s (never transported): Tokyo (30,40) to
   Park (27,5) is `['Tokyo>Park']` (straight over the crossing); on to Palace (10,19), Palace (6,16) to Park
   (52,20), Shinjuku (30,44) to Park (0,30) and Market (10,43) to Park (55,10) each arrive on foot (pin the
   crossings only where the route is forced). From Park (27,5), a way on foot to the cell in front of every
   door of Tokyo (`ShrineTokyo1`, `PalaceHallTokyo1` twice), of Palace (`TokyoStation`, `LobbyPalace1..2`) and
   of Park, and to an open cell of each of the six districts. `lint('Park')`, `lint('Palace')` and `lint('TokyoCity')`
   have no errors and no warnings.
9. **What the overlaps drop**: the standing sprites of Tokyo, Market and Palace anchored on a cell Park owns
   are only `fence-barriers_*`, `traffic-light_0_0` and `red-lanterns_*`. No `objects` or `signage` entry of
   Tokyo, Market or Palace is on a cell Park owns, and none of Park's is on a cell it does not own
   (`CityStitcher.build` copies both lists without asking who owns the cell, so one there would be drawn on
   the neighbour's ground; none is today).
10. **The districts**: `districts.Palace[0].bounds` is `[4, 5, 52, 20]`, `districts.Tokyo[0].bounds`
    `[6, 5, 54, 40]`, Park's unchanged; for every district of every room of `cities.TokyoCity`, every cell of
    its bounds is that room's in the city (`rm.districtsAt(...)[0].room`).

### Run

While working, from `gamev2/`: `node tools/test_game.js park-marunouchi roads shinjuku karuizawa stitched wanderers studio map-data`.

Trip starts, as #505 did: `Trips.hopsFrom` counts transporters from the trip's home room, one way. From
`Tokyo` nothing changes (it has no seam to Park until #507: Park stays three hops, by Market and Marunouchi);
from a home in or behind Park (the Devhouse) Tokyo comes nearer, by the new Park -> Tokyo seam. Before and after the build, write `Trips.startFor(config, date, { played })` for every date with
content and every cast member (and none) to a scratch file and diff: no difference is expected; a start that
moves is named in the summary and pinned in `dates-trips.test.js`.

Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
node tools/play.js wanderers            # and again with --stitch=0
node tools/play.js lint                 # every district, then TokyoCity: nothing new
python3 tools/check_generators.py       # with Pillow: covers make_worldmap
python3 tools/sync_cities.py --check
python3 tools/check_distinct.py         # sprite families are unchanged: Tokyo's numbers must not move
node tools/browser/regress.js
```

Look at `node tools/play.js render TokyoCity out.png`, `render Park` and `render Palace`: no doubled zebra,
signal or lantern at the overlaps, no rail west of the station, the kerbs and centre lines unbroken through
both crossroads and the T-junction, wood south of Marunouchi and west of Park's west road.

As a player (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`; desktop 1280x960 and a landscape
phone with `?touch=1`; screenshots to `/work/media/`): from the start at the palace gate south over the
crossing into Shiba Park (the HUD name changes on the avenue), past the 7-Eleven to Tokyo Tower; out over
the east zebra to Tokyo Station's forecourt and into the station; Marunouchi's south street to its bend and
back; the avenue from the Asakusa crossroads down Park's east road; from Shinjuku's avenue down Park's west
road to the south-west bend; under the torii from the avenue; a train coming in from the east and fading
out on the rails along the back of the roof, its west end at column 7 (the roof's top rows are open, so it
is seen fading, not hidden), and the yard (4..6, 3) west of it now walkable; `?tod=night` at the crossing (the signal's glow); the three seams with `?stitch=0`
(Palace to Park and back, Park to Tokyo). Stop the server after.

Commit as one change, `gamev2: ... (#506)`: the tools, the data, the tests and the docs depend on one another
and no part passes the checks alone.

## Risks and open questions

- **#532** (the game does not boot in a browser on `master`: `src/GameScene.js` calls a bare `baseOf(...)`
  in `syncNpcs`, which is `Trips.baseOf`; still so at `04d119b4`). The browser regression and the
  play-through need it. If the base still has it, apply that one-word fix in the working tree only, run the
  regression and the play-through on it, revert it before committing (it is #532's), and say so in the
  summary. Do not skip the browser checks and do not commit the fix.
  #527 and #530 were reported red on `master` too: a failure of theirs is not this change's.
- **Where the line ends.** The train stops with its west end at column 7 and fades above the station's west
  roof. If that reads badly, cut the track further east (it is hidden under the sprite to column 47) and say
  which column; the plan allows it.
- **Park's east pavement beside the wood**, Park (58, 28..42): open pavement against backdrop, no fence
  (Approach). If it reads as a way out, say so in the summary: a right-hand barrier piece is new art.
- **The HUD says "Shiba Park"** on the avenue in front of the palace, on both crossroads and on Marunouchi's
  west pavement, because Park owns those cells. The plan accepts it.
- **Tokyo's four homes** stand on row 42 (the avenue, Park's cells in the city now). #507's by the plan
  (Tokyo's district bounds are trimmed here: Changes 4). If `play.js check` or `wanderers.test.js`
  reports one of the homes here, move it as the plan says (a free cell of Tokyo row 40) and name it.
- **`?stitch=0` is one-way at the palace crossing until #507** (Park to Tokyo only). Nothing tests for a
  return seam; `play.js check --stitch=0` reaches Park through Marunouchi.
- **Alone, Palace's west road** still runs off its south edge with no seam (rows 21-22), as row 21 does today.
- **Interior generators judge their doors in the city** (`find_houses`, `city_reachable`). Run nothing between
  the script and `sync_cities.py` that reads `cities`; `check_generators.py` at the end must be clean.
- **Paint totals move**: Tokyo's and Marunouchi's reachable cells shrink by what Park now owns. Painted cells
  go to their new owner (`AchievementManager.load`).
- **Tests not foreseen.** Anything else that pins the city's height, Park's city cell or a Palace cell on
  columns 0-3: fix the number, not the map.
- **Map data is serial**: this rebuilds Park and Palace and moves Park in `devhouse.world`; #507 follows on
  Tokyo and Market.

## Review

Design review against `04d119b4`. Checked by reading the maps and code: every Park cell against what it
covers in Tokyo, Market and Palace (only the cells the Approach lists differ, plus the patch cells, Park's
west road at (0..3, 3..4) over Tokyo's south pavement, and the lone-map junction tiles), the
`square_junctions.py` counts (Palace 65, Park 18: they follow from the tables), the seam arithmetic in
`tokyo.py`, the `devhouse.world` pixels, the prefab shapes (`traffic-light` 1x3 with its collider on the
third cell, `crossing-h` 1x3, `lantern-red` 1x2), the free cells at the crossing, the fence pieces (no east
rail exists: `fence-barriers_2_0` is a south-east end), `CityStitcher.build` and `buildBackdrop`,
`AmbientTrains`, `Trips.hopsFrom`, the regression's `avenue()`, and `play.js lint` for Park, Palace and
TokyoCity (0 errors, 0 warnings today, so the "no warnings" bar in test 8 is reachable). No sprite of
Tokyo, Market or Palace spills onto Park's cells and none of Park's spills out.

| # | Criticism | Fix | Adopted |
|---|---|---|---|
| 1 | Test 5 said Park keeps "today's eight" non-seam transporters. It has six: `KonbiniPark1` (25,7), `KonbiniPark2` (34,24), `ShrinePark1` (41,13), `DevhouseTokyo1F` (13,16), `PagodaPark3` (34,17), (35,17). Written as is, the test pins a wrong number. | Test 5 lists the six. | Yes |
| 2 | The trip-start note said Park becomes one hop from Tokyo. `hopsFrom` follows transporters one way from the home room, and Tokyo gets no seam to Park until #507: from Tokyo, Park stays three hops (by Market and Marunouchi). What changes is the other way: from a home in Park (the Devhouse), Tokyo is nearer by the new Park -> Tokyo seam. | Corrected. The before/after diff of `startFor` stays as the real check. | Yes |
| 3 | #532 is still on this base (`GameScene.js` calls a bare `baseOf` in `syncNpcs`). "Return blocked" would stop an L ticket whose data work can't be tested without a browser, over a one-word bug that belongs to another ticket. | If the base still has it: apply the fix in the working tree only, run the regression and the play-through, revert before committing, and say so. The browser checks are still required. | Yes |
| 4 | `CityStitcher.build` gives an overlapped cell's tiles to one owner, but copies every district's `objects` and `signage` without checking who owns the cell. An entry on a Park-owned cell of Tokyo, Market or Palace (or one of Park's outside its own cells) would be drawn on the neighbour's ground. None exists today (checked), but nothing would catch one later. | Test 9 also asserts that no such entry exists. | Yes |
| 5 | Tokyo's district bounds `(6, 5, 54, 44)` were left to #507, but this change is what gives rows 41-44 to Park. Until #507, `area_cell` could place a Tokyo-district blog NPC on Park's pavement, and Palace's bounds are trimmed here for the same reason. It is one tuple in a tool, not Tokyo's map, and it is the plan's figure (`(6,5,54,40)`). | Trim Tokyo to `(6, 5, 54, 40)` in Changes 4. Test 10 checks, for every TokyoCity district, that its bounds are its own cells in the city. Name any spot that leaves a list. The four row-42 homes stay #507's. | Yes |
| 6 | The play-through asked for the train "fading behind the station". `docs/ambient-traffic.md` says the station sprite's top rows are open but for the domes and gable, so the train on row 3 stays visible: it fades in view at column 7 over the west wing. The tester should judge that, not look for a train that is hidden. The cut also opens (4..6, 3), so the player can stand right beside the end of the line. | Play-through wording changed to say what to look at. "Where the line ends" in Risks still applies. | Yes |
| 7 | With `?stitch=0`, someone walking down Palace's west road on column 0 is moved to Park at row 18, while column 1 runs on to a dead end at row 22. A seam pair on (0..1, 22) -> Park (55..56, 28) would make the lone road lead somewhere. | None. The south-street seam is the T-junction the plan asks for, column 0 is a lane of it, and the dead end exists today at row 21 (it is in Risks). Adding seams no player normally walks would only add numbers to pin. | No |
| 8 | Palace's `JUNCTIONS` entry `(-1, 18, '')` -> `(-1, 18, 'W')` changes no tile (column -1 is off the map). | Kept on purpose: it records Park's T as closed on the west, so the table reads true. | No change needed |
| 9 | Park's east pavement (58, 28..42) has no fence beside the wood. | The barrier set has no east rail (checked: `_0_2` west rail, `_0_3` south-west end, `_1_2` south rail, `_2_0` south-east end). It stays in Risks, as the design says. | No (needs art) |

Nothing here needs the owner's decision.
