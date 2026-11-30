# 502: the last three sealed landmarks of the survey open — San Franbourne's pyramid and spire, Asahikawa Station's hall

All paths are under `gamev2/`; commands run from `gamev2/`. Written at `e9762a3c` (the branch was
fast-forwarded to `origin/master` first: it was 29 commits behind and the sprites, keys and tables below
changed in them). Read from the code and the committed world; the door cells were put through
`generate_houses.find_houses` in memory. Nothing was built.

## Context

#436 made the rule "every landmark opens"; #498 wrote the survey table ("Sealed landmarks" in
`docs/landmarks-and-towns.md`). Three of its rows are this ticket's:

| Sprite | Room | Door cells (both solid today, both pass `find_houses`' rules) | Drawn door |
|---|---|---|---|
| `sfb-pyramid` | `SanFranbourne`, 4x12 at (35,16) | (36,27), (37,27) `+(1,11)`, `+(2,11)` | yes, since #483's redraw |
| `sfb-spire` | `SanFranbourne`, 4x11 at (41,17) | (42,27), (43,27) `+(1,10)`, `+(2,10)` | yes |
| `asahikawa-station-front` | `Asahikawa`, 10x5 at (28,5) | (32,9), (33,9) `+(4,4)`, `+(5,4)`, the prefab's door points | yes |

**Fukuoka needs nothing.** Dazaifu's hall already opens: (47,48) leads into `ShrineFukuoka_47_48`
"Dazaifu Tenmangu", a large red worship hall with the offerings laid out before the sanctuary
(`generate_shrines.py`; walked with `play.js`, rendered: `/work/media/502-dazaifu-hall-already-open.png`).
Fukuoka Tower, Canal City and Hakata Station are open too. The implementer only adds an assertion.

Outcome: the three buildings are entered through their drawn doors, each into a room that fits it; no
row of the table is #502's any more; the audit and the five checks pass.

## Approach

One mechanism each, the one the survey proposed, all through `generate_houses.py` (found by sprite, kept
through a town rebuild by `roomgen.OWNED_DOORS`, no town generator edited but for comments):

1. **The pyramid is a tower** (`roomgen.TOWER_DOORS` row). `--lobbies SanFranbourne` gives it the lobby,
   the receptionist, the job and an office floor up its lift, as every office block has. No art. Its door
   then belongs to another kind (`OTHER_KINDS`), so its `FRONTS` row is **taken out** (audit failure 6
   otherwise; "Adding a building" item 5 in `generators-and-checks.md` says so).
2. **The spire is the arts centre's foyer**: a `SHOP_LAYOUTS` row `foyer` built by `build_shop` on the shop
   floor's shell (7x5, door column 3), `FRONTS['sfb-spire'] = dict(interior='foyer')`. Nothing is sold: the
   box office, the theatre doors and the posters say a line. Seven new `foyer-in-*` sprites in the house
   look; the floor, sofa, palms and mat are the lobby kit's.
3. **The station hall is a concourse with no platform**: a room of its own (`SHOP_BUILDERS['concourse']`,
   `build_concourse`) on the lobby's shell (11x6), `FRONTS['asahikawa-station-front'] =
   dict(interior='concourse')`. It is the station kit (`generate_station_art.py`, already in the house
   look, as Flinders Street's concourse reuses it): ticket machines, a line of gates that are shut, the
   7-Eleven kiosk (which sells, by its existing rule), benches (seats already), planters. Two new kit
   sprites: a shut gate and a departures sign with no service. It is not a station: not in
   `config.stations`, no train, #446's retirement stands.

Two small generator changes carry it: a shop front with a **pair of doors** records `doors` in its marker
(so `rg.owned_door` keeps both through a town rebuild, as a lobby's pair), and a `SHOP_LAYOUTS` row may
say `sells=False` (no `shopMenu`).

**Room keys.** #487 (keys by door cell, at merge stage) decides them. Merge `origin/master` before
starting. With #487: `LobbySanFranbourne_36_27` + `OfficeSanFranbourne_36_27`, `ShopSanFranbourne_42_27`,
`ShopAsahikawa_32_9`, and no other room is renamed. Without it: the pyramid becomes `LobbySanFranbourne1`
(the glass tower's rooms move to `...2`), the foyer `ShopSanFranbourne1`, the concourse `ShopAsahikawa5`
(the ramen bar moves to `ShopAsahikawa6`): then fix every reference
(`grep -rn "ShopAsahikawa5\|LobbySanFranbourne1\|OfficeSanFranbourne1" tools docs`, about a dozen, one in
`tools/browser/regress.js`). Either way the **display names** follow door order: the pyramid's lobby is
"Lobby · San Franbourne 1" and the glass tower's becomes "Lobby · San Franbourne 2" (offices alike).
New tests find rooms by marker (`lobby.door`, `shop.door`), never by key.

## Changes

### `tools/roomgen.py`

- `TOWER_DOORS`: add `'sfb-pyramid_0_0': [(1, 11), (2, 11)],` with a comment that does not contain
  `tower`, `castle`, `shrine`, `pagoda`, `discount` or `tsutenkaku` (a test greps the table for them):
  e.g. `# San Franbourne's pyramid, an office block (issue #502)`. In the comment above the table, the
  sentence "A landmark tower ... is not in here" gains "but for the pyramid, which is offices".
- `SHOP_DOORS`: add `'sfb-spire_0_0': [(1, 10), (2, 10)]` and
  `'asahikawa-station-front_0_0': [(4, 4), (5, 4)]` (must equal the prefab's door points:
  `shopfronts.door_sprites` asserts it); extend the comment above.

### `tools/shopfronts.py`

- `FRONTS`: `'asahikawa-station-front': dict(interior='concourse')` (replaces the #446 reason);
  `'sfb-spire': dict(interior='foyer')`; delete the `'sfb-pyramid'` row. The San Franbourne comment
  becomes: the spire is the arts centre's foyer; the pyramid is a tower (`roomgen.TOWER_DOORS`), so it has
  no row.

### `tools/generate_houses.py`

- `SHOP_TYPES`: `'sfb-spire': ('Arts centre', 'foyer', None)`,
  `'asahikawa-station-front': ('Station', 'concourse', None)` (label, marker type, no shelf). The labels
  are 11 and 7 characters: both fit a 667x375 phone's HUD bar, so `hud-phone-layout.test.js`' lists of
  long names do not change. Rooms: "Arts centre · San Franbourne", "Station · Asahikawa".
- `apply`, kind `shop`: after the marker is set, `if len(h['all_doors']) > 1:
  interior[marker]['doors'] = [list(d) for d in h['doors']]`. Single-door shops stay byte-identical.
- `build_shop`: `shopMenu` only when the layout sells:
  `**({'shopMenu': menu} if layout.get('sells', True) else {})`. Document `sells` in the layout comment.
- `FOYER`, registered as `SHOP_LAYOUTS['foyer']` (kit letters win over the built-in `S`, `P`, as in the
  other layouts):

  ```python
  FOYER = dict(wall='BbDddPQ',          # two rows: the box office, the doors to the theatre, two posters
               floor=['.......',       # the row the wall is bumped from; its west end is the queue's lane
                      'Rr.....',       # the rope that makes the lane
                      '.....Ss',       # a sofa to wait on (a seat: Seats.js lobby-sofa)
                      '.......',
                      'L.....L'],      # a palm in each front corner
               door=3, sells=False, back='foyer-in-wall_0_0',
               ground=lambda c, r: 'foyer-in-carpet_0_0' if 2 <= c <= 4 else f"lobby-floor_{'ab'[(c + r) % 2]}",
               kit={'B': ('foyer-in-wall-boxoffice_0_0', 2, 2), 'D': ('foyer-in-wall-doors_0_0', 3, 2),
                    'P': ('foyer-in-wall-poster-a_0_0', 1, 2), 'Q': ('foyer-in-wall-poster-b_0_0', 1, 2),
                    'R': ('foyer-in-rope_0_0', 2), 'S': ('lobby-sofa_0_0', 2), 'L': ('lobby-plant_0_0', 1)})
  ```

  Add `'foyer-in-wall-boxoffice', 'foyer-in-wall-doors', 'foyer-in-wall-poster'` to `SHOP_FLAVOUR`.
- `CONCOURSE` and `build_concourse(name, host, front, family)`, registered as
  `SHOP_BUILDERS['concourse']`. Shell: `Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)` (the lobby's).
  Floor coordinates, 11 columns by 6 rows:

  ```
  wall   station-wall-green_0_0 x11, two rows (back_wall(..., 2, view=True))
         on Other, the wall's lower row (-1): station-name-asahikawa_0_0 (3x1) at columns 0 and 8
         on Tops, row -1: station-departures-none_0_0 (4x1) at column 3, over the gates
  row 0  M m m E G G e K k k k   the gate line, every cell solid
  row 1  m m m . . : . k k k k
  row 2  . . . . . : . k k k k
  row 3  b b . . . : . . . . .   the kiosk's front is (7..10, 3)
  row 4  B B . p p : q q . b b
  row 5  . . . P P : Q Q . B B
  ```

  `M` `it.prop('station-ticket-machines_0_0', 0, 0, 3, 2)`; `K` `it.prop('station-kiosk_0_0', 7, 0, 4, 3)`;
  `E`/`e` `it.stand('station-gate-end-w_0_0', 3, 0)` and `-e` at column 6; `G`
  `it.stand('station-gate-shut_0_0', c, 0)` at columns 4 and 5 (a gate is 1x2, drawn from the row above;
  on `Collidables` and solid, where a station's open gate is on `Other`); `B` `it.stand('station-bench_0_0',
  c, foot, w=2)` at (0, foot 4) and (9, foot 5); `P`/`Q` `it.stand('station-planter-a_0_0', 3, 5, w=2)` and
  `-b` at column 6; `:` the tactile path on `Over Floor`, column 5, rows 1-5 (`station-tactile-stop` on rows
  1 and 5, `-v` between). Floor: `station-floor_0_0` on row 0, `station-concourse_0_0` below. Way out:
  `it.doorway(5, host, front, n=1, mat='station-concourse_0_0')` and `lobby-mat_0_0` on `Over Floor`.
  `it.room(name, shopEnabled=False)`: no `shopMenu`, no `lanternLight` (a concourse is lit at night, as
  Flinders'). Then `check_interior(name, it, flavour=('station-gate-shut',), wide=())` and an assert that
  the four cells in front of the kiosk are in `it.reached`. If a check objects to a piece, move the piece.
- Docstring: the shop paragraph names the two rooms; the tower paragraph's "Landmark towers ... are not
  towers here" gains the pyramid as the exception.

### Art

- `tools/generate_house_art.py`, a section "the arts centre's foyer (issue #502)", seven rows in
  `SPRITES`, drawn as the shooting gallery's are (`house_look` ramps and `TIMBER` only, ink silhouette on
  everything but walls and floor, light from the upper left, half size then doubled):
  `foyer-in-wall_0_0` (1x2: plum wall, `purple` ramp, over a timber dado with an unlit brass rail; tiles
  sideways, fills its cells); `foyer-in-wall-doors_0_0` (3x2: that wall with a pair of padded red doors,
  brass plates, a dark porthole in each, a small plate over them); `foyer-in-wall-boxoffice_0_0` (2x2:
  that wall with an arched ticket window, dark glass with a glare, a brass grille, a sill);
  `foyer-in-wall-poster-a_0_0`, `-b_0_0` (1x2: that wall with a framed show poster each, two different
  pictures); `foyer-in-carpet_0_0` (1x1 floor: red carpet with a faint pattern, fills its cell);
  `foyer-in-rope_0_0` (2x1: two brass posts and a red rope). `tileNames` as the other kits.
- `tools/generate_station_art.py`, in `sprites()`: `station-gate-shut` (as `gate()`, the two flaps drawn
  out across the walk-through and meeting, the cabinets' lamps the tool's red, not green);
  `station-departures-none` (as `departures()`: line one unchanged, line two `運休` and `NO SERVICE` in a
  dim tone, not `GO`); and `out['station-name-asahikawa'] = name_board('Asahikawa', '旭川', 'train-green')`
  with a comment (a hall with no train: its board is no longer a `STATIONS` row, and the committed PNG was
  drawn by nothing). The board must come out as committed; if not, keep the new pixels.

### `src/utils/Interactions.js` (flavour rules, lower case, 100 characters at most)

- `/^foyer-in-wall-boxoffice/`: `tonight is sold out. so is tomorrow. the man behind the glass suggests the year after next`
- `/^foyer-in-wall-doors/`: `through the doors an orchestra is tuning up. it has been tuning up for some time`
- `/^foyer-in-wall-poster/`: `coming soon: an opera four hours long, a ballet about swans, a man with a ukulele`
- `/^station-gate-shut/`: `the gates are shut and the board over them says no service. sapporo is a pleasant walk west`

All `footprint: true`. A station's open gates (`station-gate_`) are untouched. The kiosk needs no rule
(`/^station-kiosk/`, `counter`, any room: the konbini list, no stamp since the room is `shopEnabled:
false`).

### Comments only

`tools/generate_asahikawa.py` ("doors shut" becomes: opened by `generate_houses.py --shops Asahikawa` into
a concourse, #502; no train, #446); `tools/generate_sanfranbourne.py` docstring (the pyramid's lobby and
the spire's foyer, and the two commands in its run list).

### Build order

```
python3 tools/generate_house_art.py && python3 tools/generate_station_art.py
python3 tools/generate_houses.py --dry-run --lobbies SanFranbourne   # nothing skipped
python3 tools/generate_houses.py --lobbies SanFranbourne
python3 tools/generate_houses.py --shops SanFranbourne Asahikawa
python3 tools/config_to_tiled.py <every room the two runs print> SanFranbourne Asahikawa
node tools/play.js lint <the same rooms>
```

`node tools/play.js render <room> out.png` for each new room and look at it. No outdoor tile moves, so
`assets/map` is not rebuilt (if `check_generators.py` says it is stale, run `make_worldmap.py --pil`).

### Docs

- `docs/landmarks-and-towns.md`:
  - "Sealed landmarks": delete the three rows; the intro's "(`shut=LANDMARK`, and Asahikawa Station's
    hall under #446's reason)" loses its second half; "Already open" gains the pyramid (a lobby), the
    spire (the foyer) and Asahikawa Station's hall (the concourse).
  - "San Franbourne": the pyramid's doors (36,27), (37,27) into its lobby; the spire's (42,27), (43,27)
    into the foyer, with what is in it and what says a line; the build list gains the two commands.
  - Asahikawa, "The station": open into the concourse; what is in it; still no stop.
  - "Shop floors": a paragraph each for `FOYER` (a layout that sells nothing: `sells=False`) and the
    concourse (a room of its own; a pair of doors recorded as `shop.doors`), and the lists of towns.
  - "Tower lobbies": the table's SanFranbourne row (two lobbies, the pyramid first), "twenty-five lobbies",
    and "What is a tower" names the pyramid as the one landmark that is an office block.
- `docs/generators-and-checks.md` "Shopfronts": nothing but an example if useful (item 5 already covers
  both ways). `docs/buildings-and-street-props.md:18`: twenty-five. `docs/shop-and-economy.md`: the kiosk
  row gains Asahikawa's concourse (no stamp). `docs/trains-and-stations.md`: one line under the kit that a
  shut gate and a no-service sign exist for a hall with no train.

## Data and interfaces

- `config.json`: three new interiors (and the pyramid's office floor) with their `tiled/*.tmj`; six hidden
  transporters and six colliders off in `SanFranbourne` and `Asahikawa`; `tilePalette` appended;
  `spriteMetadata` / `tileNames` for nine sprites. No town layer changes.
- A shop room's marker may carry `doors` (a pair): `shop: {host, door, doors, type}`.
- A `SHOP_LAYOUTS` row may carry `sells=False`.
- No save field, key binding, overlay or `roomRenames` row (with #487 landed nothing is renamed).

## Tests

New `tools/tests/landmark-interiors.test.js` (rooms found by marker):

1. For each of the three sprites: both door cells (sprite cell + offsets) are open and carry a hidden
   transporter into one room; the rest of the sprite's solid rows are solid; the room's first transporter
   leads back to the cell under the first door; the marker lists both doors.
2. The pyramid: a `lobby` room with a `lobby-desk`, and an `office` room above it; `shopfronts.py` has no
   `sfb-pyramid` row; `python3 tools/shopfronts.py` exits 0.
3. The foyer: its name, `interior`, `shopEnabled === false`, no `shopMenu`, `shop.type === 'foyer'`; the
   wall pieces, rope, sofa and palms on their cells; carpet on columns 2-4 and the mat cell;
   `Interactions.match` gives each of the three rules a lower-case line of 100 characters or fewer and
   nothing for `foyer-in-wall_0_0`.
4. The concourse: its name; no `shopMenu`; not in `config.stations`, no `AsahikawaStation` room; row 0
   solid from end to end; the kiosk matches the `counter` rule and `Stamps.isStore(room)` is false; the
   shut gate says its line and `/^station-gate_/` does not match its key; the benches are `Seats` seats.
5. The seven `foyer-in-*` PNGs: size, `spriteMetadata`, `tileNames`, house-look colours, pixel-doubled, ink
   silhouette (the shooting gallery test's loop).
6. Fukuoka: (47,48) leads into a room with a `shrine` marker named "Dazaifu Tenmangu".

Update, strictly: `asahikawa.test.js` (the "shut" test: doors at (32,9), (33,9) into the concourse, the
rest of the hall solid, still no station; the list of Asahikawa's shop rooms); `houses.test.js` (the
station hall leaves the sealed list); `lobbies.test.js` (`TOWERS` gains the pyramid, which has no prefab:
check its row against the sprite's bottom row instead; the SanFranbourne rows, 25 lobbies, the dry run's
48 interiors); `office-floor.test.js` (25); `airports.test.js` (the city's doors and the rooms that lead
into it); `hud-phone-layout.test.js` (the glass tower's lobby name); `station-interior.test.js` (#327 kit
list gains the two sprites). `shopfronts.test.js` passes as it is: the three rows left the table with
their `shut` rows.

`tools/browser/regress.js`: one check on the desktop profile, `landmark-interiors`: with real keys, step
into each of the three doors from the cell below it, arrive in the room, bump the box office / the shut
gate (toast text) and the kiosk (the shop opens), step out by the mat.

Run while working: `node tools/test_game.js landmark shopfront lobb office airports asahikawa houses hud
station`, `python3 tools/shopfronts.py`, `python3 tools/check_generators.py shopfronts`. Once before
committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `python3
tools/rehearse_blog.py` (a Hokkaido map changed), `node tools/browser/regress.js`. Then play it: each door
on desktop and on a landscape and a portrait phone (`?touch=1`), by day and `?tod=night`, screenshots to
`/work/media/`. `python3 tools/check_distinct.py`: interiors are not measured and no town tile changes, so
no number should move; do not `--update` (its failure on master is #530's).

## Risks and open questions

- **The pyramid has no `FRONTS` row.** The ticket says every row "reads `interior=`"; a tower cannot (the
  audit rejects a row for a door another kind owns). If the owner wants a bespoke pyramid room instead, it
  is a `SHOP_DOORS` row and a layout like the foyer's, and the lobby goes.
- **#446 shut the station hall on purpose.** This opens it because #436 and the survey say to, with no
  train and no stop. If the owner wants it shut, drop the concourse and restore the row.
- **Master does not boot in a browser today** (`baseOf` in `GameScene.syncNpcPresence`, #532/#533, at
  merge): the browser regression cannot pass until that lands. **#487** decides the keys (above); it
  rewrites many of the tests listed, so merge it first rather than after.
- **The glass tower's lobby is renamed for the player** ("Lobby · San Franbourne" to "... 2"); on a phone
  both read "Lobby 1" / "Lobby 2".
- **Phones**: the foyer and the concourse are taller than a landscape phone's view (wall inside the
  outline), so the camera follows and stops at the door, as the karaoke bar and the office floors. #509
  (portrait phone after a shop door) is open and not this ticket's.
- **Map data is serial**: `SanFranbourne` and `Asahikawa` change (doors only) and four rooms are added.
  #496 rebuilds Asahikawa's west edge; the hall at (28,5) is clear of it, and the doors survive a rebuild
  (`keep_house_doors`, now for both of a pair).
- A clerk at the kiosk or the box office is left out: staff on new floors wait for an owner's rule (#528).
