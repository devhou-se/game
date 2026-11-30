# Tokyo: the palace crossing's seam from Tokyo's side, the four homes off the avenue, the corners checked (#507; part 5 of #484)

Checked against `master` at `696cfea9`. Paths are under `gamev2/` unless they start with `../` or
`docs/workshop`. Cells are a district's own unless they say **city**. Room keys: `Tokyo` is the Imperial
Palace, `Market` is Asakusa, `Palace` is Marunouchi, `Park` is Shiba Park.

## Context

Step 4 of the order in `docs/tokyo-redesign.md`. #505 and #506 are built: Shinjuku is west of the palace, Shiba
Park south of it, and the avenue in front of the palace is Park's cells in the stitched city. Three things are
left on Tokyo's and Market's side:

- **`?stitch=0` is one-way at the palace crossing.** Park `(26..28,0)` leads to Tokyo `(29..31,40)`, but
  Tokyo's own map still has its fence under the zebra, so Tokyo reaches Park only by way of Market and
  Marunouchi.
- **devhouse 2's four homes stand on the centre line of the avenue**, Tokyo `(16|20|24|28, 42)`
  (`/work/media/507-start-before.png`): a through road now, Park's cells in the city, outside Tokyo's district
  bounds. #506 listed them in `districts.UNCOVERED` as "#507 moves the home off the avenue".
- **The corners have not been checked** against the new neighbours.

Outcome: Tokyo's fence is open on `(29..31,45)` with three seams into Park; the four homes are on Tokyo's
pavement, row 40; `UNCOVERED` is empty; a test pins every link and both crossroads. Market's map is not
edited: its corners already read right (below).

Rooms touched: **Tokyo** only (three fence cells, three transporters, four NPC homes). `Market`, `Palace`,
`Park`, `Shinjuku`, `Karuizawa`, `cities`, `../devhouse.world` and every interior are not written. No art, no
palette entry, no `src/` change.

## Approach

**The corners need no map edit.** Read cell by cell from the stitched city
(`/work/media/507-crossroads-city-today.png`), both crossroads on the avenue are whole:

| | West crossroads, city (84..86, 42..44) | East crossroads, city (139..141, 42..44) |
|---|---|---|
| box | nine `road-plain` (Shinjuku (36,41..43), Park (0..1,0..2)) | nine `road-plain` (Park (54..56,0..2)) |
| north arm, row above | Shinjuku (36,40), Tokyo (3,40), (4,40) | Tokyo (57,40), Market (0,41), (1,41) |
| south arm, row below | Shinjuku (36,44), Park (0,3), (1,3) | Park (54..56,3) |
| west arm, column left | Shinjuku (35,41..43) | Park (53,0..2) |
| east arm, column right | Park (2,0..2) | Park (57,0..2) |
| pavement corners NW, NE, SW, SE | Shinjuku (35,40), Tokyo (5,40), Shinjuku (35,44), Park (2,3) | Tokyo (56,40), Market (2,41), Park (53,3), Park (57,3) |

North and south arms are `road-edge-left`, `road-div-vertical`, `road-edge-right`; west and east arms
`road-edge-top`, `road-div-horizontal`, `road-edge-bottom`; the four corners `flat-grey-brick-autotile_`
`corner-se`, `corner-sw`, `corner-ne`, `corner-nw`. Tokyo (5,40) is solid (the road mirror's foot); the
pavement is two cells wide round it. Where Market, Palace and Park meet on the avenue's east pavement (city
(142..144, 45..48)) the brick runs on unbroken. Market's and Tokyo's own maps (`?stitch=0`) keep their old
corners, which nobody sees stitched. So "checked" becomes a test (Tests, 4), and Market is left alone, as the
plan expected.

**Tokyo's fence opens on the three cells under its zebra, and they lead to Park's row 3.** Tokyo
`(29..31,45)` lose `fence-barriers_1_2` and their colliders; the barrier piece is a whole segment with a post
at each end, so the gap needs no end pieces (Shinjuku's row 45 has such a gap at column 24). No lanterns: the
zebra and signal mark the way, and (32,44) is the signal's foot. Seams, in `tools/tokyo.py`:

| From | To | Why there |
|---|---|---|
| `Tokyo` (29..31, 45) | `Park` (26..28, 3) | The plan's target. Tokyo row 45 is Park row 4, where (26,4) is the 7-Eleven's wall (so are (26,5) and (26,6)): neither the same cell nor the first row past the overlap can take all three. Row 3 is the pavement at the zebra's foot, all three open, with (27..28,4) open south of it. |

Stitched, Park owns these cells and nothing changes.

**The four homes go to free cells of Tokyo's row 40** (`/work/media/507-tokyo-own-map-plan.png`: yellow today,
green planned, red the fence cells):

| NPC | From | To |
|---|---|---|
| Dylan | (16,42) | (16,40) |
| Bailey | (20,42) | (21,40): (20,40) is the bus stop |
| Damian | (24,42) | (24,40) |
| Julia | (28,42) | (26,40): (28,40) is the signal's foot, (27,40) the vending machine's front, (29..31,40) Park's landing cells |

Rules these cells meet: `flat-grey-brick-autotile_edge-s`, not solid, inside Tokyo's bounds `(6,5,54,40)`,
Tokyo's own cells in the city, no transporter within one cell, more than one cell from a seam or landing cell
(#506's seam test checks that), not a blog spot. **Damian and Julia both stay within `Trips.NEAR` (6) of the
trip home (29,38)**, as today: whoever is played, somebody is near the home and the player starts on it.
(Evenly spaced cells further west failed this: played as Julia, the start moved onto the road.) Checked on a
scratch config in `/tmp`: `play.js wanderers`, stitched and `--stitch=0`, reports nobody new, and
`Trips.startFor` is the same for every day from 2025-09-01 to 2027-03-10 and every played member, with the
three new seams counted. Dialogue is unchanged ("camped down here by the road" still fits).

**How the ported map is edited**: as #506 did. One throwaway script on `config.json`, then the generators
and `config_to_tiled.py`. No `.tmj` is edited by hand. `generate_shinjuku.py` already pins everything
`tokyo.seams('Tokyo')` returns, so it needs no code change.

## Changes

### 1. `tools/tokyo.py`

- `seams('Tokyo')` returns the gate's two, then the crossing's three:

  ```python
  if district == 'Tokyo':
      return ([t(0, y, 'Shinjuku', sw - 1 - OVERLAP, y, hidden=True) for y in GATE]
              + [t(x + dx, SIZE['Tokyo'][1] - 1, 'Park', x, IN, hidden=True) for x in CROSSING])
  ```

  (`dx` is 3, so the cells are Tokyo (29,45) -> Park (26,3), (30,45) -> (27,3), (31,45) -> (28,3).)
- Docstrings: the header names #507; the sentence "Tokyo's side of the palace crossing (Tokyo -> Park) is
  #507's" becomes what is built (the fence open on (29..31,45), the landing on Park's row 3 and why not row
  4 or 5); `seams`' own docstring lists Tokyo's five.

### 2. Data, by command, from `gamev2/` in this order

A throwaway script (not committed):

```python
import json
cfg = json.load(open('config.json')); pal, tokyo = cfg['tilePalette'], cfg['rooms']['Tokyo']
L = {l['name']: l['tiles'] for l in tokyo['layers']}
for x in (29, 30, 31):                                    # the fence under the palace crossing
    assert pal[L['Collidables'].pop(f'{x},45')] == 'fence-barriers_1_2'
    assert pal[L['Colliders'].pop(f'{x},45')] == 'gk_blank'
HOMES = {'Dylan': (16, 40), 'Bailey': (21, 40), 'Damian': (24, 40), 'Julia': (26, 40)}
base = [n for n in tokyo['npcs'] if n.get('trip') == 'devhouse2']
assert sorted(n['name'] for n in base) == sorted(HOMES) and all(n['gridY'] == 42 for n in base)
for n in base:
    n['gridX'], n['gridY'] = HOMES[n['name']]
open('config.json', 'w').write(json.dumps(cfg, indent=2, sort_keys=True))
```

Then:

```bash
python3 tools/generate_shinjuku.py       # pins Tokyo's three new seams
python3 tools/districts.py               # after Changes 3; writes nothing new
python3 tools/districts.py --coverage    # exit 0, nobody "IN NO DISTRICT"
python3 tools/config_to_tiled.py Tokyo
python3 tools/make_worldmap.py --pil     # expected to change nothing: Tokyo's row 45 is under Park
```

Expected `git diff`: in `config.json` only `rooms.Tokyo` (six layer entries gone, three transporters added
last, eight `gridX`/`gridY` values); `tiled/tokyo.tmj`. Tokyo's transporter targets, in order: `Market`,
`Market`, `Shinjuku`, `Shinjuku`, `ShrineTokyo_30_20`, `PalaceHallTokyo1`, `PalaceHallTokyo1`, `Park`, `Park`,
`Park`. If a generator settles on another order, `check_generators.py` is the authority and the tests
follow it.

### 3. `tools/districts.py`

Delete the four `UNCOVERED` lines and the comment over them: `UNCOVERED = {}`. The comment that explains
what the table is for stays.

### 4. Comments

- `tools/generate_shinjuku.py` docstring: it pins Tokyo's five (the two gate cells onto the avenue, the
  three under the palace crossing into Park). `tools/check_generators.py`, the comment on
  `generate_shinjuku`: the ported districts' seams, not "Tokyo's two gate seams".

### 5. Docs

- `docs/tokyo-redesign.md`: `#507 | built`. The `Tokyo` bullet (built: the fence open on (29..31,45), the
  three seams, the four homes on row 40); the `Market` bullet (checked, not edited); the Links row Tokyo -
  Park (built both ways); Path safety: the homes are `(16|21|24|26, 40)`, the row-42 bullet says where they
  went and why those cells, the `districts.py` bullet says `UNCOVERED` is empty.
- `docs/landmarks-and-towns.md`, "Shiba Park and Marunouchi": the Seams bullet gains Tokyo `(29..31,45)` ->
  Park `(26..28,3)` and loses "Tokyo's side ... is #507's ... until then"; the Districts bullet says the four
  homes moved to row 40 (#507) and loses the `UNCOVERED` sentence; "How it was built" gains this ticket's
  one-off in a line.
- `docs/stitched-city.md`: 35 seam transporters, in both places that say 32; "The seams" under Shinjuku:
  Tokyo's five are pinned by the generator; the "Shiba Park" bullet: the palace crossing has a seam each way.
- `tiled/README.md` and `docs/generators-and-checks.md` ("the two seam transporters it pins on Tokyo's west
  gate cells ... the only thing a generator writes to a ported map"): `generate_shinjuku.py` pins the seams
  of Tokyo (five), Park and Palace that `tools/tokyo.py` lists. `CLAUDE.md`, the rule on ported rooms: the
  same wording ("Tokyo's seams to Shinjuku and Park").

## Data and interfaces

- `rooms.Tokyo`: `Collidables` and `Colliders` lose (29..31,45); transporters gain three, last; four NPCs'
  `gridX`/`gridY`. `tiled/tokyo.tmj` re-seeded.
- Seam transporters among the six districts: 32 -> 35.
- `Trips.hopsFrom(config, 'Tokyo').Park`: 3 -> 1. No start cell moves (Approach).
- `districts.UNCOVERED`: empty. `config.districts`: unchanged.
- No save data changes: NPC homes and seams are not saved.

## Tests

### Update

- `tools/tests/palace.test.js`, "the host's other ways out are its seams": the target list ends
  `KEY, KEY, 'Park', 'Park', 'Park'`; the comment adds the palace crossing into Shiba Park (#507).
- `tools/tests/dates-trips.test.js`, "devhouse 2 starts with all four in Tokyo": the base row is
  `'Bailey 21,40 | Damian 24,40 | Dylan 16,40 | Julia 26,40'` (comment: on the pavement by the road);
  `where('2025-10-02')` has Damian `Tokyo 24,40`, Dylan `Tokyo 16,40`, Julia `Tokyo 26,40`, and
  `where('2025-10-07')` Dylan and Julia the same. The start `{ room: 'Tokyo', x: 29, y: 38 }` stands.
- `park-marunouchi.test.js`, `shinjuku.test.js`, `wanderers.test.js` and `test_blog_to_npc.py` should pass as
  they are (`test_shipped_coverage` fails on a stale `UNCOVERED` line, so it holds Changes 3).

### Add: `tools/tests/tokyo-links.test.js` (names end `(#507)`)

Helpers as in `park-marunouchi.test.js` (`floor`, `solid`, `open`, `doorAt`, `seam`, `owner`, `tokyo.py`'s
`CROSSING` read from its text, `walk` that never teleports, `hop` on `worldWith(false)`).

1. **The fence is open under the zebra**: Tokyo's columns with `crossing-h-top_0_0` on row 41 are 29..31
   (read from the map); on row 45 those three are brick `edge-s`, hold no `Collidables` tile and are open;
   `fence-barriers_0_3` at (0,45), `fence-barriers_1_2` and solid on (1..28,45) and (32..53,45),
   `fence-barriers_2_0` at (54,45).
2. **The palace crossing's seams, both ways**: Tokyo's transporters to Park are exactly
   `CROSSING.map(x => seam(x + 3, 45, 'Park', x, 3))` and last in its list; Park's to Tokyo are the three of
   #506. A Tokyo seam cell is the city cell of Park `(x, 4)`, and Park (26,4) is solid (why the landing is row
   3). Seam and landing cells are open, no landing cell is a transporter, and no home or dated stand of Tokyo
   or Park is within one cell of any of the twelve cells. With `worldWith(false)`: Tokyo (30,44) step south
   lands Park (27,3); from there Park (27,1) is walked to and a step north lands Tokyo (30,40).
   `Trips.hopsFrom(config, 'Tokyo').Park === 1`.
3. **Every link, as the plan's table has it**: the seams among the six districts are 35, between exactly
   these pairs, each both ways: Karuizawa-Shinjuku 2/2, Shinjuku-Tokyo 3/2, Tokyo-Market 2/2, Tokyo-Park 3/3,
   Market-Palace 5/5, Palace-Park 3/3; none between Market and Park. The seam cells of a pair lie in runs of
   two or more side by side (no one-cell lane); every seam cell and landing cell is open in its own map. With
   `worldWith(false)`, `survey(null, { npcs: false })` has no problems and reaches all six from Tokyo's start.
4. **Both crossroads read as crossroads**: in the stitched room, for the boxes at city (84,42) and (139,42):
   the tiles and owners of the Approach table (box, four arms, four pavement corners), every arm cell open.
5. **On foot, stitched**: from Tokyo (30,40) to an open cell inside the district bounds of Park, Shinjuku and
   Market, and from such a cell of Market to Palace, Park and Tokyo, each walked with no teleport (arrival
   only: #506's test pins the crossing itself). `lint('Tokyo')`, `lint('Market')` and `lint('TokyoCity')` have
   no errors and no warnings.
6. **The four are on the palace pavement**: the devhouse 2 base NPCs of Tokyo stand on the four cells of the
   Approach table; each is brick `edge-s`, open, inside `cfg.districts.Tokyo[0].bounds`, Tokyo's own in the
   city, with no transporter within one cell; at least two are within `Trips.NEAR` of the trip's home, and
   `Trips.startFor(config, '2025-09-20', { played })` is the home for nobody played and for each of the four.

### Run

While working, from `gamev2/`: `node tools/test_game.js tokyo-links palace dates-trips park-marunouchi shinjuku stitched wanderers`.

Before and after the build, write `Trips.startFor(config, date, { played })` for every date with content
and every cast member (and none) to a scratch file and diff, as #506 did: no difference is expected; one
that moves is named in the summary and pinned in `dates-trips.test.js`.

Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
node tools/play.js wanderers            # and again with --stitch=0
node tools/play.js lint Tokyo Market TokyoCity
python3 tools/check_generators.py       # with Pillow: covers make_worldmap
python3 tools/sync_cities.py --check
python3 tools/rehearse_blog.py          # cast homes moved
node tools/browser/regress.js           # REGRESS_TIME_SCALE as tools/browser/README.md says for this machine
```

Look at `node tools/play.js render Tokyo out.png` (the gap under the zebra, nothing else moved) and
`render TokyoCity` (unchanged at the avenue).

As a player (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`; desktop 1280x960 with keys, and a
landscape phone 844x390 with `?touch=1` and the d-pad; screenshots to `/work/media/`; stop the server after):

- `&date=2025-09-20`: the start at the palace gate with the four on the pavement beside it, none on the
  road; talk to each; watch a while that a wanderer on the pavement or the road can be walked round.
- Stitched: from the start south over the crossing into Shiba Park (the HUD name changes on the avenue);
  west along the avenue through the west crossroads onto Shinjuku's avenue; back east to the east crossroads;
  north up the avenue between the palace and Asakusa and across into Asakusa at the lanterns; Asakusa's
  south road back to the crossroads and down the avenue to Marunouchi's south street. No fade anywhere.
- `&stitch=0`: from Tokyo's start south over the zebra and through the gap: a fade, Shiba Park at the zebra's
  foot, then on south past the 7-Eleven; back north over the zebra: a fade, the palace gate. Also Tokyo east
  into Asakusa, Asakusa's west road south into Marunouchi, Tokyo's west gate onto Shinjuku's avenue: each
  lands on a street.

Commit as one change, `gamev2: ... (#507)`.

## Risks and open questions

- **Landing a row back.** Unstitched, a step south onto Tokyo row 45 lands on Park row 3, the city cell one
  north of it; the zebra is drawn in both rooms, so it reads as arriving at its south foot. If it jars in
  the play-through, say so; the alternative is seams on two cells only, (30..31,45) -> Park (27..28,5).
- **A wanderer in the road.** The four wander two cells either way of home, so they still step onto the
  avenue (rows 41-42), as they stood on it before. `wanderers` passes: the road is three cells wide.
- **The start cell.** It depends on two homes being within six cells of (29,38). Test 6 holds it; if a later
  ticket moves a home, that test says why.
- **The HUD says "Shiba Park"** one step south of the four. Accepted by the plan.
- **Tokyo and Market on their own** (`?stitch=0`) keep roads that run off an edge with no seam (Tokyo's east
  road south of row 43, Market's south road west of column 0): the plan gives Market - Park no seam, and the
  ways round are tested (Tests, 3).
- **Tests not foreseen.** Anything else that pins Tokyo's transporter list or the homes: fix the number, not
  the map.
- **Map data is serial**: this rebuilds `Tokyo` (`config.json`, `tiled/tokyo.tmj`); #508 follows.

Nothing here needs the owner's decision.
