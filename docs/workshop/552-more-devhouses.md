# Design: four more Devhouses — Shiogama, Kita, Kanazawa, Fukuoka (#552)

## Context

The game has two Devhouses, a room per floor behind a street door: Tokyo (Minato, 6 floors, in `Park`) and
Osaka (4 floors). The owner wants one in every other major stop of the 2025 trip, from the four floor plans
on the ticket (`/work/media/issue-1.png` Shiogama, `issue-1.jpg` Kita, `issue-2.png` Kanazawa, `issue-3.png`
Fukuoka), squared off, "not too spacious", at the Tokyo Devhouse's scale.

Outcome: four new buildings you walk into, nine new rooms.

| House (name, key) | Host room, site | Floors |
|---|---|---|
| Shiogama (`Devhouse 1F · Shiogama`, `DevhouseShiogama1F/2F`) | `Sendai`, the south-east corner by the bay promenade | 1F, 2F |
| Kita (`Devhouse B1 · Kita` ..., `DevhouseKitaB1/1F/2F/3F`) | `Shinjuku`, east end of the promenade's tower row | B1, 1F, 2F, 3F |
| Kanazawa (`DevhouseKanazawa1F/2F`) | `Kanazawa`, Nagamachi, a yard off the samurai house's court | 1F, 2F |
| Fukuoka (`DevhouseFukuoka1F`) | `Fukuoka`, the lawn north of the station plaza | 1F |

Site pictures (yellow: the building, red: the door, cyan: ground opened or the cell in front):
`/work/media/552-site-*.png`.

## Approach

Extend what #69 built instead of adding a second mechanism: `tools/generate_devhouses.py` gets four more
`CITIES` rows and nine `FLOORS` grids, `roomgen.DEVHOUSE_DOORS` four more sprites (so the doors are kept
doors and `shopfronts.py` leaves them alone), `generate_devhouse_art.py` four street sprites and three paper
screens, and each host's town generator stamps its building sealed, as `generate_osaka.py` does. No engine
(`src/`) change.

The generator needs four small generalisations, because the new plans have what Tokyo and Osaka do not:

1. **Floor labels and a basement.** A house lists its floors bottom to top and says which is the street
   floor. Kita's is `B1, 1F, 2F, 3F`. The basement is `B1`, not `B1F`: `Devhouse B1` is 11 characters, the
   most a phone's one-row bar holds beside the countdown (`hud-phone-layout.test.js`'s rule).
2. **Void cells.** A space in a floor row is no floor at all: Kita 2F's void over the courtyard (the bedroom
   and the deck joined by a one-cell catwalk), the one place the owner asked for one. Fukuoka's plan is three
   boxes with a notch between the bath and bedroom 1; the ticket says "just make every square", so its floor
   is a plain rectangle and the notch is the bathroom's.
3. **Paper screens.** `~` and `!` are partitions drawn as shoji (new art) for Shiogama's tatami rooms.
4. **Four home-kit pieces in the legend**: TV, bookshelf, low table, tokonoma.

Decisions and why:

- **No existing building is replaced.** `houses.test.js` pins Sendai's and Kanazawa's sealed houses and their
  numbers, so each Devhouse goes on ground that is solid scenery or lawn today.
- **Kita is in `Shinjuku`.** Tokyo has no Kita district; Shinjuku is the north-west of the stitched city, is
  generated (the four other districts are ported maps), and has a free three-cell lot at the east end of the
  promenade's tower row, a narrow lot for a narrow house. The existing house keeps the name `· Tokyo`.
- **Named for the area where the owner gave one** (Shiogama, Kita); `Places.whereText` then reads
  `Devhouse 1F · Shiogama (in Sendai)`.
- **Scale**: Tokyo's floors are 10x7 for one flat. Floor sizes below follow each plan's area at that scale;
  every new floor has at most 60% of its laid cells free to stand on (Tokyo's are 43-68%), held by a test.
- **Stairs** are single stair cells with a `#` run, as today. Kita has one stair hall at the entrance end
  (B1-1F-2F, on the same room cells) and its 2F-3F flight in the void off the catwalk, as the plan draws it.
  Every flight was checked against the held-key rule (table under Data and interfaces).
- Simplified on purpose ("for simplicity, just make every square"): irregular outlines and notches are
  rectangles; a double bed is one `home-bed`; Fukuoka's loft bed is the bunk sprite; Kanazawa 2F has no
  WC; Shiogama's stair has the hall on its west and the open room on its east.

The nine grids below were checked by arithmetic only (row lengths, footprints against `+` cells, every free
cell reached from the arrival cells without crossing an exit, no enclosed void, the held-key rule). Nothing
was built: the generator's own asserts and lint are the real check.

## Changes

Run everything from `gamev2/` with `export PYTHONDONTWRITEBYTECODE=1`.

### 1. `tools/generate_devhouse_art.py` — seven sprites

Four street sprites, drawn like `devhouse_tokyo` / `devhouse_osaka` (the `S_*` colours only, `canvas(w, h)`,
`outline(im, NAVY)`, the helpers `flat_roof`, `kawara`, `lattice`, `window`, `glass`, `foliage`), added to
`STREET` and `SPRITES` (label = key without `_0_0`). Each must pass the #319 rules in `devhouse.test.js`:
sheet colours, navy edge, 2x2 blocks, both glass tones `2c2d51` and `4b6396` present, no colour over a
quarter of the opaque pixels, nothing lit, and **the door drawn as dark glass**.

| Key | Cells | Door column | What it is |
|---|---|---|---|
| `devhouse-shiogama_0_0` | 5x5 | 3 | an old two-storey house: grey `kawara` roof seen from above on the top two rows, a plaster-and-timber upper floor with paper windows, a tiled pent roof, a ground floor that is a row of glazed sliding doors (the engawa), the entrance right of centre |
| `devhouse-kita_0_0` | 3x5 | 1 | a narrow modern three-storey box: `flat_roof` on the top row and a half, charred-board (`S_SOOT`) and pale concrete (`S_WALL`) bands, one tall dark window per floor, a recessed glass door, a small tree in a planter at the foot |
| `devhouse-kanazawa_0_0` | 4x5 | 1 | a machiya: `kawara` roof on the top two rows, a low upper floor of dark timber with `lattice` windows, a pent roof, a ground floor of timber lattice with a wooden-framed glass door |
| `devhouse-fukuoka_0_0` | 5x3 | 3 | three single-storey boxes side by side with flat roofs at three heights (the tallest in the middle), white render, one box in dark timber, glazed sliding doors, the entrance in the fourth cell |

Three interior sprites, 1x1, drawn in the home kit's `PAPER` / `BEAM` colours and repainted by `SWAP` like
the other 35: `devhouse-shoji-h_0_0` (a paper screen seen from the front: timber frame, paper panes with a
grid of glazing bars; fills the cell like `wall_h`), `devhouse-shoji-v_0_0` (the same screen seen from
above, a thin timber-and-paper rail down the cell) and `devhouse-shoji-v-end_0_0` (its end post, as
`wall_v(True)` is to `wall_v(False)`). `tileNames` label `devhouse-shoji`. Update the docstring's counts.

### 2. `tools/make_prefabs.py`, `tools/roomgen.py`

```python
    'devhouse-shiogama':  building(5, 5, door=3, roof=0),
    'devhouse-kita':      building(3, 5, door=1, roof=0),
    'devhouse-kanazawa':  building(4, 5, door=1, roof=0),
    'devhouse-fukuoka':   building(5, 3, door=3, roof=0),
```

(`roof=0`: solid over the whole footprint, so no town needs extra colliders.)

```python
DEVHOUSE_DOORS = {'devhouse-tokyo_0_0': [(3, 7)], 'devhouse-osaka_0_0': [(1, 6)],
                  'devhouse-shiogama_0_0': [(3, 4)], 'devhouse-kita_0_0': [(1, 4)],
                  'devhouse-kanazawa_0_0': [(1, 4)], 'devhouse-fukuoka_0_0': [(3, 2)]}
```

### 3. The four town generators (each stamp is sealed; `save_config` keeps the door on later rebuilds)

- **`generate_sendai.py`**, in "the compounds behind the wall": `b.stamp('devhouse-shiogama', 50, 39)`
  (cols 50-54, rows 39-43; door 53,43). Open a yard in front of it onto the promenade:
  `b.autotile('gravel-autotile', rect(50, 44, 55, 45))`, `b.stamp('sendai-stone-lantern', 50, 44)`. Take out
  what stands there: pines `(51, 41)`, `(54, 44)`, `(54, 40)`, maple `(52, 46)`, shrub `(55, 45)`. Close the
  yard with hedge: `shrub-small` on `(55, 40..43)` and `(50..55, 46)` (`(55, 39)` already has one, from the
  line that also stamps `(55, 45)`: keep that half of it). The band is the loop
  `for x0, x1 in ((2, 17), (30, PROM0 - 1)): solid_rect(x0, 39, x1, SOUTH - 1)`: its second pair becomes
  `(30, 49)` (the shrubs and the prefab make the rest solid). Yard cells `(50..55, 44..45)` end up open except the lantern's foot.
- **`generate_kanazawa.py`**, Nagamachi: `b.stamp('devhouse-kanazawa', 14, 44)` (cols 14-17, rows 44-48;
  door 15,48). Add `rect(14, 49, 18, 50)` to the court's `gravel-autotile` call; the court's west hedge loop
  skips `(18, 49)` and `(18, 50)`; pines become `[(2, 47), (8, 46)]`, the maple `(14, 45)` goes;
  `k.solid_rect(2, 44, 17, SOUTH - 1)` becomes `k.solid_rect(2, 44, 13, SOUTH - 1)`. The three walled houses
  and their sealed doors do not move.
- **`generate_fukuoka.py`**, station plaza block: `b.stamp('devhouse-fukuoka', 51, 8)` (cols 51-55, rows
  8-10; door 54,10; the cell in front, 54,11, is the plaza's top row). Nothing else moves.
- **`generate_shinjuku.py`**, after the towers loop and before the woods:
  `b.stamp('devhouse-kita', 31, FRONT_P - 4)` (cols 31-33, rows 16-20; door 32,20; front 32,21 on the
  promenade). The wood plants round it; its seeded shrub scatter shifts, which is expected.

Add a line to each generator's docstring.

**`tools/districts.py`** (the blog pipeline's area list): append the house to the description of the
district its door's front cell lies in, as Park's says "the Tokyo Devhouse": Sendai `samurai-quarter`
"..., the Shiogama Devhouse", Shinjuku `shinjuku` "..., the Kita Devhouse", Kanazawa `nagamachi` "..., the
Kanazawa Devhouse", Fukuoka `tenjin` "..., the Fukuoka Devhouse". Bounds and stands do not change.

### 4. `tools/generate_devhouses.py`

`CITIES` rows become `(host, sprite, letter, labels, ground)`; `labels` bottom to top, `ground` the index of
the street floor:

```python
CITIES = {'Tokyo': ('Park', 'devhouse-tokyo_0_0', 'T', ['1F', '2F', '3F', '4F', '5F', '6F'], 0),
          'Osaka': ('Osaka', 'devhouse-osaka_0_0', 'O', ['1F', '2F', '3F', '4F'], 0),
          'Shiogama': ('Sendai', 'devhouse-shiogama_0_0', 'S', ['1F', '2F'], 0),
          'Kita': ('Shinjuku', 'devhouse-kita_0_0', 'N', ['B1', '1F', '2F', '3F'], 1),
          'Kanazawa': ('Kanazawa', 'devhouse-kanazawa_0_0', 'K', ['1F', '2F'], 0),
          'Fukuoka': ('Fukuoka', 'devhouse-fukuoka_0_0', 'F', ['1F'], 0)}
```

- Floors are indexed `i = 0..len(labels)-1`. `room_key = f'Devhouse{city}{label}'`, `FLOORS` key
  `f'{letter}{label}'`, name `f'Devhouse {label} · {city}'`. Marker `floor`: `i - ground + 1` at or above the
  street, `i - ground` below it (B1 is `-1`); only floor `ground` carries `door` and may have `=`. Exits
  allowed: `u` unless top, `d` unless bottom, `=` only on `ground`. Tokyo's and Osaka's rooms must come out
  byte-identical (the re-run test).
- `shell`: Shiogama `(14, 10, 3, 4, 17)` for 1F, `(10, 5, 5, 4, 15)` for 2F; Kita `(6, 5, 10, 4, 15)` for B1,
  `(12, 5, 4, 4, 15)` for the rest; Kanazawa `(9, 10, 5, 4, 17)`; Fukuoka `(14, 8, 3, 4, 15)`.
- **Void**: a `' '` in a floor row lays `interiors.VOID + '_center'` on the Floor, is taken out of `it.walk`
  before `it.room()`, and gets nothing else; a `' '` in `wall` draws no back-wall piece. Exits and their
  arrival cells are never void.
- **Legend**: `ONE['~'] = 'devhouse-shoji-h_0_0'`; `BIG['N'] = ('home-table_0_0', 2, 1)`,
  `BIG['O'] = ('home-tokonoma_0_0', 2, 2)`; `TALL['V'] = ('home-tv_0_0', 1)`,
  `TALL['S'] = ('home-bookshelf_0_0', 1)`; `WALLS = '|-#~!'`. `!` is drawn as `|` is, with
  `devhouse-shoji-v` / `-v-end`; either turns into the face piece of what it meets (`-` or `~` beside it:
  `devhouse-wall-h` for `|`, `devhouse-shoji-h` for `!`).
- `ZONES` and `FLOORS` additions:

```python
    'S1F': [('tile', 5, 0, 5, 1), ('tile', 7, 0, 9, 1), ('tatami', 0, 5, 3, 7), ('tatami', 5, 5, 7, 7)],
    'N1F': [('tile', 8, 0, 11, 1)], 'N3F': [('tile', 11, 0, 11, 4)],
    'K1F': [('gravel', 7, 0, 8, 2), ('tile', 7, 4, 8, 6), ('tile', 8, 8, 8, 9), ('tatami', 0, 6, 3, 9)],
    'K2F': [('tatami', 0, 7, 8, 9)],
    'F1F': [('tile', 0, 6, 4, 7), ('tile', 9, 0, 10, 1), ('tatami', 6, 0, 7, 2), ('tatami', 6, 5, 8, 7),
            ('tatami', 12, 0, 13, 7)],
```

```python
 # Shiogama. 1F: three-bed room, WC, bath, the kitchen open to the room below it (cols 11-13); the hall;
 # the 8J room and the two-bed room on tatami behind paper screens; the stair; the engawa and the entrance
 'S1F': dict(wall='pnpppppnppppnp', front='         =    ', rows=[
    'BBB.|x|bhA|K+R',
    '+++.|.|..+|...',
    '---.-.--.--...',
    '..............',
    '~~.~~~.~~.#...',
    '....!B.B!.#...',
    'zN+z!+.+!.#.He',
    '....!...!.u.+e',
    '~.~~~~.~~.....',
    '.............g']),
 'S2F': dict(wall='pnppnppnpp', front='          ', rows=[   # the corridor, two two-bed rooms, the stair
    '..........',
    '-.----.--d',
    'B.B.!B.B|#',
    '+.+.!+.+|#',
    'l...!...|#']),
 # Kita. B1 the studio (under the entrance end); 1F bedroom, courtyard room, wet room and entrance;
 # 2F bedroom, the void with the flight to 3F off the catwalk, the deck room; 3F the DK, bedroom, shower
 'NB1': dict(wall='pppppp', front='    u ', rows=[
    'S.....',
    '.nnnn.',
    '.T+++.',
    '.ssss.',
    '......']),
 'N1F': dict(wall='pnpppnpppppp', front='        = u ', rows=[
    'K+DB|pq|Axbm',
    '...+|.t|+...',
    '....|..|--.#',
    'l...|..|...d',
    'p...........']),
 'N2F': dict(wall='pnppp   pnpp', front='            ', rows=[
    'K+DB|   pq.p',
    '...+| # .t..',
    '....| # ...#',
    'c...| u p..d',
    'l...........']),
 'N3F': dict(wall='pnpppnpppnpp', front='            ', rows=[
    'K+RX+....B|h',
    '......d..+|b',
    '.wHe..#.....',
    '.w+e..#..D|.',
    'p.........|x']),
 # Kanazawa. 1F: living and dining, the tsuboniwa (gravel, behind a fence), bath and washroom, the
 # Japanese room with its desk, the hall, WC, entrance. 2F: bedroom and hanging space, the stair hall,
 # the second bedroom with its desk, the big Japanese room with the tokonoma
 'K1F': dict(wall='pnppnppff', front='      =  ', rows=[
    'K+RQ+V|yi',
    '..wMe..:r',
    '..w+e.|:y',
    '..w+e.|--',
    'u.......A',
    '-----.|.+',
    't......mb',
    's...|..--',
    '....|...x',
    'l...|..gb']),
 'K2F': dict(wall='pnppnppnp', front='         ', rows=[
    'C.CB.B..D',
    '+.++.+...',
    '.........',
    '-.-------',
    'd...|.tBB',
    '......s++',
    '--.----O+',
    '.......++',
    '.zN+z....',
    'l.......D']),
 # Fukuoka, one floor, squared: kitchen and living-dining, the bath under it out to bedroom 1's wall;
 # bedroom 3 (bunk, library: the way from the living room to the corridor); two WCs; the corridor running
 # into bedroom 2 (futons, loft bed) with no wall; bedroom 1 and its veranda; the entrance
 'F1F': dict(wall='pnpppppnpppppn', front='          =   ', rows=[
    'K+RQ+|SY|xb|.p',
    '.......+|.x|.F',
    '..oMo|..|.-|.+',
    '..o+o|........',
    'V.o+o|-.-|.|.F',
    '-.---|B.B|.|.+',
    'A...m|+.+|.|.Y',
    '+.b.b|q.t|.|.+']),
```

Update the docstring (six houses, the new legend, the void, the label rule). If an assert or lint fires on a
grid, move the piece by a cell and keep the room's contents; do not widen a floor.

### 5. Build

```bash
python3 tools/generate_devhouse_art.py && python3 tools/make_prefabs.py
python3 tools/generate_sendai.py && python3 tools/generate_kanazawa.py
python3 tools/generate_fukuoka.py && python3 tools/generate_shinjuku.py
python3 tools/generate_devhouses.py
python3 tools/config_to_tiled.py Sendai Kanazawa Fukuoka Shinjuku <the nine new rooms it lists>
node tools/play.js lint Sendai Kanazawa Fukuoka Shinjuku <the same>
python3 tools/districts.py
python3 tools/make_worldmap.py --pil
python3 tools/check_distinct.py        # --update only if it reports a city better or new
```

Look at `node tools/play.js render <room> out.png` for the four hosts and the nine floors. Expected diff:
`config.json` (palette appended; the four hosts; nine new rooms; `spriteMetadata`, `tileNames`; four
`districts` descriptions), seven PNGs,
four prefabs, thirteen `.tmj`, `assets/map`. `devhouse.world` and the other rooms do not change.

### 6. Tests and the browser regression — see Tests

### 7. Docs

`docs/landmarks-and-towns.md`: retitle the section "The Devhouses (issues #69, #552)", add the four houses
to its table (site, sprite, door, rooms, floors), the label / basement rule, void cells, paper screens, the
60% rule, the extended run order; one line each under Sendai, Kanazawa, Fukuoka and Shinjuku for the new
building and yard. `docs/buildings-and-street-props.md`: the four sprites in the building table.
`docs/generators-and-checks.md`: 44 `devhouse-*` sprites, nineteen floors. `gamev2/CLAUDE.md` index row:
"the Devhouses" (drop "of Tokyo and Osaka"). `tools/browser/README.md`: the new regression steps.

## Data and interfaces

No schema, save or engine change. `tilePalette` is appended to (seven keys, in the order the generators
first place them). New rooms carry `devhouse: {host, floor[, door]}` as today; `floor` is `-1` for Kita's B1.

| Host door -> lands in | Back out on |
|---|---|
| `Sendai` 53,43 -> `DevhouseShiogama1F` 12,13 | 53,44 |
| `Shinjuku` 32,20 -> `DevhouseKita1F` 12,8 | 32,21 |
| `Kanazawa` 15,48 -> `DevhouseKanazawa1F` 11,13 | 15,49 |
| `Fukuoka` 54,10 -> `DevhouseFukuoka1F` 13,11 | 54,11 |

Stairs, room cells (`u`/`d` cell -> where it lands; "from" is the side it is walked into from):

| Flight | Up | Down |
|---|---|---|
| Shiogama 1F-2F | 13,11 from S (also E, W) -> 2F 14,4 | 14,5 from N -> 1F 13,12 |
| Kita B1-1F | 14,9 from N -> 1F 15,8 | 15,7 from S, W -> B1 14,8 |
| Kita 1F-2F | 14,9 from N -> 2F 15,8 | 15,7 from S, W -> 1F 14,8 |
| Kita 2F-3F | 10,7 from S -> 3F 10,4 | 10,5 from N, E, W -> 2F 10,8 |
| Kanazawa 1F-2F | 5,8 from N, E -> 2F 5,9 | 5,8 from S, E -> 1F 5,7 |

In every case the same step repeated from the landing cell meets a wall, the void, furniture or plain floor,
never an exit.

## Tests

`tools/tests/devhouse.test.js` (extend, do not fork):

- `HOUSES` gains the four houses with `host`, `sprite`, `at`, `door`, `labels`, `ground`, `place`
  (`Sendai`, `TokyoCity`, `Kanazawa`, `Fukuoka`) and the door's column on the sprite; `key`, `floors` and the
  loops that say `n === 1`, `n + 1`, `` `${n}F` `` work from `labels` / `ground`. Then the existing generic
  tests cover all six: the roster (19 rooms, names, markers, one sealed front with one open door, a free cell
  outside, nobody and no district stand on it; hosts with a Devhouse door are exactly `Fukuoka, Kanazawa,
  Osaka, Park, Sendai, Shinjuku`), the two ends of every flight, the held-key rule (`entered` has
  6 + 6 + 2 x 13 = 38 exits), the walk in, to the top (and to Kita's basement) and back out, every cell
  reached, every flavour fixture bumpable, the wet rooms on tile, names (`hudName`, `hudBrief` of at most 11
  characters, `Places.of`, `whereText`: `Devhouse 1F · Shiogama (in Sendai)`, `Devhouse B1 · Kita (in
  Tokyo)`, and `Devhouse 1F · Kanazawa` / `Devhouse 1F · Fukuoka` with no "(in ...)", because
  `Places.whereText` drops it when the name already holds the town's label, as for Osaka), and the sealed-and-rebuilt run.
- Lint: the nine new floors strictly clean (errors and warnings); the four new hosts with no lint error.
- `PLAN` rows for the nine floors (counts by sprite):
  - `DevhouseShiogama1F`: `home-bed` 5, `home-kitchen` 1, `home-fridge` 1, `devhouse-bath` 1,
    `devhouse-shower` 1, `devhouse-basin` 1, `devhouse-toilet` 1, `home-table` 1, `devhouse-table-small` 1,
    `devhouse-chair-e` 2, `home-getabako` 1, `devhouse-shoji-h` 14. `DevhouseShiogama2F`: `home-bed` 4.
  - `DevhouseKitaB1`: `devhouse-table-wide` 1, `devhouse-chair-n` 4, `devhouse-chair-s` 4, `home-bookshelf`
    1. `1F`: `home-bed` 1, `home-kitchen` 1, `home-tansu` 1, `devhouse-bath` 1, `devhouse-toilet` 1,
    `devhouse-basin` 1, `devhouse-washer` 1, `devhouse-garden-seat` 1. `2F`: `home-bed` 1, `home-kitchen` 1,
    `devhouse-armchair` 1, `devhouse-garden-seat` 1, `devhouse-stairwell` 3. `3F`: `home-kitchen` 1, `home-fridge` 1,
    `devhouse-counter` 1, `devhouse-table-small` 1, `devhouse-chair-w` 2, `devhouse-chair-e` 2, `home-bed` 1,
    `devhouse-shower` 1, `devhouse-toilet` 1.
  - `DevhouseKanazawa1F`: `home-kitchen` 1, `home-fridge` 1, `lobby-sofa` 1, `home-tv` 1,
    `devhouse-table-tall` 1, `devhouse-chair-w` 3, `devhouse-chair-e` 3, `devhouse-fence` 2, `devhouse-rock`
    1, `devhouse-shrub` 2, `devhouse-lantern` 1, `devhouse-bath` 1, `devhouse-washer` 1, `devhouse-toilet` 1,
    `home-getabako` 1. `2F`: `home-bed` 4, `devhouse-clothes-rack` 2, `home-tokonoma` 1, `home-table` 1.
  - `DevhouseFukuoka1F`: `home-kitchen` 1, `home-fridge` 1, `lobby-sofa` 1, `home-tv` 1,
    `devhouse-table-tall` 1, `devhouse-stool` 6, `devhouse-bath` 1, `devhouse-washer` 1, `devhouse-basin` 3,
    `devhouse-toilet` 2, `devhouse-bunk` 2, `home-bookshelf` 1, `home-bed` 2, `home-futon-blue` 1,
    `home-futon-rose` 1.
- New test, "the four houses of #552 are the plans the owner drew, at Tokyo's scale": each floor's laid
  cells (140, 50, 30, 60, 51, 60, 90, 90, 112) and at most 60% of them to stand on (77, 24, 17, 33, 30, 35,
  44, 51, 45 as designed); only Kita 2F has void cells; Shiogama's two tatami rooms lie on tatami and every cell round them is a paper
  screen or a doorway, and no collider stands between its kitchen and the room south of it; Kita 2F's floor
  cells between the bedroom's wall and the deck are the catwalk row and the flight only, the rest void;
  Kanazawa's garden is gravel behind the fence; Fukuoka's floor is a whole rectangle, and its corridor runs
  into bedroom 2 with no collider.
- Tool test: the `DEVHOUSE_DOORS` regex and the kept doors (six: add `Fukuoka 54,10`, `Kanazawa 15,48`,
  `Sendai 53,43`, `Shinjuku 32,20`); each town generator stamps its sprite; six prefabs; the palette holds 44
  `devhouse-*` keys, the first 37 still one run, the seven new ones after them.
- Art tests: `STREET` gains the four sprites (size, anchor, a roof probe or a kawara row, the door pixel in
  glass: read the probes off the drawn art); `CELLS` gains the three screens (38 interior sprites), listed
  with `wall-h` / `wall-v` in `UNEDGED` / `FLAT` as their shapes need.

Other tests: `shinjuku.test.js` line 139 counts Shinjuku's non-lobby doors as seams: leave the Devhouse door
out of that list. Anything else that enumerates a host's doors or sprites will show in the full run; update
the list, never loosen a rule.

`tools/browser/regress.js`:

- `devhouseEnter(page, key)` takes the ground-floor room key in place of `tallest` (the "smallest house" is
  now Fukuoka, which has no stair); the two existing steps pass `DevhouseTokyo1F` and `DevhouseOsaka1F` and
  keep their assertions.
- `devhouseStair` picks the way **up** (the exit into a room whose `devhouse.floor` is higher: Kita's ground
  floor also has a way down) and, where a stair can be walked into from several sides, the side north or
  south of it.
- New desktop step `devhouse-new`: for the four new ground floors, `devhouseEnter`, a screenshot
  (`regress_devhouse_<city>.png`) and, for the three with stairs, `devhouseStair`. New phone step
  `phone-landscape-devhouse-wide`: `devhouseEnter` into `DevhouseShiogama1F` (14 cells wide) and a
  screenshot. Add the step names wherever the existing ones are listed.

Run (from `gamev2/`): `node tools/test_game.js devhouse shinjuku sendai kanazawa fukuoka houses` while
working; once before committing `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`node tools/browser/regress.js`.

As a player, desktop and a 667x375 touch phone, with screenshots to `/work/media/`: walk to each of the four
doors from its town (Sendai from the promenade, Kanazawa through the samurai gate and the court, Fukuoka
from the plaza, Kita along the promenade from the palace's west crossing), go in, hold the key through every
flight up and down (Kita to B1 too), walk each room, bump the baths, washers, bunks, TVs and bookshelves, sit
on a bed and a chair, cross Kita's catwalk, and leave onto the cell in front of the door.

## Risks and open questions

- **"devhouse3".** The ticket says devhouse3, but the four places are the 2025 trip's (the game's
  `devhouse 2`). This builds the four listed; Sapporo and Asahikawa get none (no plans given).
- **Sites and names are my choice.** Especially Kita in Shinjuku and the names `· Shiogama` / `· Kita`. A
  different lot is one stamp line and the yard edits; a different name is the `CITIES` key (it renames the
  rooms, so decide before merge).
- **Art is the largest unknown**: four buildings and the screens drawn in code. The tokonoma in Kanazawa 2F
  stands with its top half in the wall row (`O` at 7,6); if it reads badly in the render, put it one row
  down and note it. Check each street sprite against its neighbours in the town render.
- **Void cells are new** to `Interior`: the boundary must stay one piece (the grids keep every void open to
  an edge). Look at Kita 2F's catwalk in the browser; if bare void reads as a hole in the
  map rather than a drop, that is a follow-up for a railing sprite, not a reason to fill it.
- **Shinjuku's wood changes** (seeded scatter round the new building: a taken cell skips its draw, so every
  shrub after the lot moves, in all three of Shinjuku's woods; `woods(clear=...)` cannot keep it, because it
  fells a tree by deleting a Collidables key on the tree's top row, where `tree-green` has none), and all four hosts and the world map
  are rebuilt: this is serial map data. Rooms touched: `Sendai`, `Kanazawa`, `Fukuoka`, `Shinjuku`, nine
  new `Devhouse*` rooms. After a rebase, re-run section 5 rather than merging JSON.
- **Shiogama 1F is 14x10**, the largest interior floor here; it is 55% walkable because of the hall and the
  engawa. If the owner finds it spacious, the engawa row can go.

## Review

Design review (adversary pass). Checked against the code and the maps: the generator
(`generate_devhouses.py`, `interiors.Interior`: `outline`, `room`'s reachability assert), the host
generators' lines the design edits, `play.js look` / `inspect` at the four sites, `Places.of` / `whereText`,
`hudBrief` and the HUD width rule, `regress.js`'s `devhouseEnter` / `devhouseStair`, `districts.py`. The nine
grids were re-checked by script: every row and wall string the shell's width, every `+` matching a
footprint, exactly one free cell north or south of every `u` / `d` / `=` (the arrival cells in the Data
table are right), every free cell reached from the exits, and the laid / free counts. All held. The sites
are as described: lawn or solid scenery, no NPC (or dated state) standing in them, every front cell free.

| # | Criticism | Fix | Adopted? |
|---|---|---|---|
| 1 | The owner said "for simplicity, just make every square", but Fukuoka 1F kept the plan's notch between the bath and bedroom 1 as two void cells: a one-cell black slot in the floor that the ticket asked to square away, and the only reason void cells had to work anywhere but Kita. | Fukuoka 1F is a whole 14x8 rectangle: the bathroom runs out to bedroom 1's wall (`'A...m|...'`, `'+.b.b|...'`, the tile zone to column 4); same pieces, 112 laid, 45 free (40%), all reached (checked). Void cells stay for Kita 2F, where the owner asked for one. | Yes |
| 2 | The test list expected `whereText` to add "(in ...)" only for Shiogama and Kita and said nothing of the other two; `Places.whereText` leaves it off when the name already holds the town's label, so `Devhouse 1F · Kanazawa` and `· Fukuoka` read as the bare name. A test written as "(in Kanazawa)" would fail. | Tests name all four forms. | Yes |
| 3 | Sendai: the design says to replace `solid_rect(30, 39, PROM0 - 1, SOUTH - 1)`, but no such line exists; the band is a loop over `((2, 17), (30, PROM0 - 1))`. And with the band cut back to column 49, `(55, 39)` looked like it would become an open nook off the promenade. | The edit names the loop's second pair. `(55, 39)` already has a `shrub-small` (the line that also stamps `(55, 45)`): keep that half of the line, so the corner stays closed. | Yes (wording; no layout change) |
| 4 | The blog pipeline's district descriptions (`tools/districts.py`) name the Tokyo Devhouse in Park's, but nothing would tell the placement model the new houses exist, so a post about "the house in Kanazawa" has nothing to land near. | Append "the <name> Devhouse" to the description of the district each door's front cell lies in (Sendai `samurai-quarter`, Shinjuku `shinjuku`, Kanazawa `nagamachi`, Fukuoka `tenjin`; all four front cells are inside one); run `districts.py`. Nothing pins those strings in the tests. | Yes |
| 5 | Shinjuku: stamping the house before the woods shifts the seeded scatter of all three of Shinjuku's woods (a taken cell skips its `rng.random()`), a wide diff for a three-cell lot. | Considered `woods(clear=...)` (it exists to keep the scatter) and stamping after the woods. `clear` fells a tree by deleting a Collidables key on the tree's top row, and `tree-green` has its top on `Tops` and its base two rows down, so it would raise on a felled `tree-green`; stamping after the woods means unpicking canopies by hand. The shift is harmless map data and the generator stays the source of truth. | No: kept, with the reason now in Risks |
| 6 | Shiogama 1F's row 3, a corridor the whole width of the house, is not in the plan (there the 3-bed room and the bathroom open straight into the hall), and it is the main thing that makes the floor 140 cells. The owner asked for "not too spacious". | Dropping it needs the 3-bed room and the wet rooms rewired to the hall and every coordinate below it moved, the stair's held-key cases included. The floor is 55% free, inside the 60% rule. | No: left as the owner's call; the Risks note already offers the engawa row as the row to cut |
| 7 | Kanazawa 2F's tokonoma is the home kit's two-row back-wall piece set on a one-row partition, so its lower half stands a row into the Japanese room. | The design's fallback (one row down, noted) is the right one to try if the render reads badly; no better piece exists without new art. | No change |
| 8 | Kanazawa 2F has no WC though the plan has one. | No free cell for one outside a bedroom without regridding the floor. | No: already listed as a simplification in Risks |
| 9 | The ticket says "devhouse3"; in `config.trips` that is the Hokkaido trip (Sapporo, Asahikawa), and the four places listed are devhouse 2's. | The owner listed the four cities with their plans, so building those four is unambiguous; the Risks note stands. | No change (not a blocker) |

Facts confirmed while checking, for the implementer: `Devhouse B1` is the most a phone's bar holds
(`B1F` would make `Devhouse B1F | devhouse 3 soon | ¥5,000` 718px against the 715px rule); Kita 3F is four
hops from Shinjuku, inside `Places.of`'s eight; the new legend letters (`~ ! N O V S`) collide with no
existing key; Kita 2F's void stays open to the floor's top edge, so `interiors.outline` keeps one piece;
`regress.js`'s `devhouseStair` asserts `from.length === 1`, which the planned "north or south side" pick
replaces for Shiogama's stair (three sides).
