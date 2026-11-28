# Osaka: ground bands, roads and seams rebuilt to the Kansai plan (#396)

## Context

Osaka (`gamev2/tools/generate_osaka.py`, 50x46, the town of the stitched `KansaiCity`) is the last room of
the Kansai plan (`gamev2/docs/landmarks-and-towns.md`, "Osaka (#277): a browse", over Stage E of
`docs/workshop/219-city-redesign-plan-from-the-210-audit-ne.md`). #277 is split in three; this is part 1:
**only the ground and the water**. #397 places the fronts, Tsutenkaku's plaza pieces, labels, districts
and dated posts on it ("Do not change the seams or the ground"); #398 closes out interiors, tests and docs.

Today the main street is four cells of asphalt from the station to a T-junction on the avenue, with a
zebra crossing on row 18; the banks are grey brick and grass; Shinsekai is brown brick with a concrete
plaza, two townhouses, a block of flats, a glass tower and sakura.

Outcome: Osaka is paved from hedge to hedge in the plan's bands. Canal-side Avenue (rows 24-28) is the
room's one road, edge to edge; the main street is paving you walk and meets the avenue at one signalled
crossing; the canal has a three-row boardwalk north and a one-row quay south; Shinsekai is open retro
paving from the avenue to the fence, with the tower and its garden where they are. Seams, fingerposts,
`waterways`, the station, arch, Devhouse, discount store, office block, wheel, tower and every NPC keep
their cells. `tools/kansai.py`, `devhouse.world` and `cities.KansaiCity` do not change.

## Approach

Edit the ground, road and Shinsekai blocks of `generate_osaka.py` (appendix), register the two ground
families the art tool already draws, and regenerate. All of it was built as a blockout in a scratch copy
and played in headless Chromium (pictures on the pull request). There, with every edit under Changes:

- the five checks pass (542 unit tests; `rehearse_blog.py` 313/313, 21/21 posts placed);
  `play.js lint Osaka LobbyOsaka1` gives 0 errors and 0 warnings; the browser regression passes 39/39 with
  no assertion changed;
- stitched, the player walks station door (24,10) -> crossing -> Tsutenkaku (26,43) -> Himeji (30,18) ->
  back -> Nara (10,18) -> the wheel (39,19); with `--stitch=0` the seam transporters at x=0 and x=49 carry
  both ways; every Osaka trip day starts where it does today;
- `check_distinct.py`: Kansai 0.07 / 0.33 / 53% (baseline 0.12 / 0.41 / 27%), no city worse.

### The bands (rows; x 2..47 unless said)

| Rows | Ground | Notes |
|---|---|---|
| 0-8 | rail corridor, platform, station | unchanged, less the row-0 sakura |
| 9-16 | `grey-brick-autotile` | was 9-18 |
| 17-19 | `osaka-boardwalk-autotile` | the north boardwalk; lamps (31,18), (46,18), bikes, scooter and the boarding gondola stand on it |
| 20-22 | canal, `pond-autotile` on `Water`, x 0..49 | unchanged: `waterways`, parapets, deck shadow, bridgehead lanterns |
| 23 | `osaka-boardwalk-autotile` | the south quay: `corner-nw` (2,23), `edge-n` between, `corner-ne` (47,23) |
| 24 | `flat-grey-brick-autotile`, x 0..49 | north pavement; seam pieces as today |
| 25-27 | `road-edge-top` / `road-div-horizontal` / `road-edge-bottom`, x 0..49 | the avenue; row 26 is `road-plain` on columns 23-26 |
| 28 | `flat-grey-brick-autotile`, x 0..49 | south pavement; fingerposts (2,28), (47,28) as today |
| 29-43 | `osaka-retro-paving-autotile` | Shinsekai; the tower (21,29)-(28,41) and its garden (grass under the thicket, columns 22-27, rows 30-37) unchanged; rows 38-43 are the plaza (open paving, no concrete pad) |
| 44 | fence | unchanged |

The main street (columns 22-27, rows 10-23) and the bridge deck (columns 21-28, rows 19-24) stay
`flat-grey-brick-autotile`, one region with the pavements. Columns 23-26 carry no road tile.

**The crossing** is the Fukuoka / Shinjuku pattern: `b.stamp('crossing-h', x, 25)` for x 23..26 (tiles
`crossing-h-top|mid|bottom_0_0` on `Over Floor`, rows 25-27). Two `traffic-light` prefabs (1x3, the
collider is the base): stamped (22,22), base **(22,24)** on the north pavement; stamped (27,26), base
**(27,28)** on the south. Each stands one column outside the crossing; the way round is the quay (row 23)
or the paving (row 29). `TrafficLights.js` finds them by tile; no code change.

**Decisions**

1. **Row 23 gets its strip roles by autotiling rows 23-24 as boardwalk, then repainting row 24.** A
   one-row autotile region is all `center`; this gives the quay a north edge against the water and ends.
2. **All four Shinsekai buildings go now** (`highrise-apartment` (3,30), `house-black` (10,32),
   `house-blue` (37,32), `highrise-glass` (42,29)), with every sakura, the bus stop, the red scooter and
   Shinsekai's vending machines, lanterns at (9,37) / (41,37), pavers and shrubs. The ticket says to remove
   what the new bands cover, and Stage E leaves none of the four a site. Close alternative: keep them on
   the new paving until #397. Rejected: #397 would then have to clear ground it is told not to change.
3. **So their interiors are pruned here, not in #398**: `check_generators.py` re-runs
   `generate_houses.py` over every host and fails on a room whose door is gone. `HouseOsaka1`,
   `HouseOsaka2`, `LobbyOsaka2`, `LobbyOsaka3` are removed by the generator's own re-run; `LobbyOsaka1`
   (the blue office block, door (5,17)) is now Osaka's only lobby and loses its number: "Lobby · Osaka".
   #398's "interiors pruned" is left with nothing to prune for these four.
4. **The two families are registered by the art tool**, which so far wrote PNGs only:
   `generate_osaka_art.py` calls `art_register.register` for the keys of the families in a new `PLACED`
   tuple and joins `check_generators.ART_TOOLS`. #397 extends `PLACED` as it places more.
5. **"No walkable cell where the plan has none"** is read as: the border, the canal, the rail corridor
   and the ground behind the tower stay shut (they do). Rows 29-43 are open paving where #397 stands its
   fronts, which the ticket allows ("may leave a building unplaced").

## Changes

All paths under `gamev2/`. Rooms touched: **`Osaka`**, **`LobbyOsaka1`** (name only), and removed
`HouseOsaka1`, `HouseOsaka2`, `LobbyOsaka2`, `LobbyOsaka3`.

### `tools/generate_osaka.py`

Body: the appendix, exactly. Everything not named there is unchanged (rail, platform, station, arch,
`highrise-blue` (3,7), `devhouse-osaka` (9,10), `discount-store` (13,9), vending (18,13) / (19,13) and the
platform's, wheel and gondola, shrubs (46,10) / (46,13), canal, parapets, lanterns, tower, garden, lamps,
hedges, fences, seam pieces, fingerposts, transporters in `JOINS` order, `waterways`).

Docstring and comments:
- "A later Osaka must keep those rows at both edges" stays.
- Replace the "The ROADS (issues #106, #151)" paragraph: the avenue (rows 25-27, pavements 24 and 28) is
  the one road, edge to edge; the main street (columns 22-27) is paving, under the arch and over the
  bridge, and crosses the avenue on a signalled zebra crossing (columns 23-26) in front of the tower's
  garden (#396). Add one line on the bands (boardwalk rows 17-19, quay row 23, retro paving rows 29-43).
- "south Shinsekai": Tsutenkaku on the street's axis with its garden behind it, on open retro paving;
  the fronts come with #397. Drop "townhouses, an apartment block and a glass tower either side" and
  "standing on its own plaza".
- Street-accessories comment: bikes and a scooter on the north bank, a utility pole; the crossing and
  its signals are with the avenue, above.
- "Run from gamev2/": drop the `make_road_tiles.py` line's claim on Osaka (keep the tool listed as
  "corner + lane pieces, no longer placed here" or remove the line); add
  `python3 tools/generate_osaka_art.py` before `make_prefabs.py`, and after `generate_osaka.py`:
  `python3 tools/generate_houses.py Osaka`, `python3 tools/generate_houses.py --lobbies Osaka`,
  `python3 tools/districts.py`; `config_to_tiled.py` and `lint` gain `LobbyOsaka1`; `make_worldmap.py --pil`.

### `tools/generate_osaka_art.py`

- `import art_register` with the other local imports (after the `sys.path.insert`).
- After `SPR = 'assets/sprites'`:
  ```python
  # what generate_osaka.py places so far, and so what main() registers in config.json
  PLACED = ('osaka-boardwalk-autotile', 'osaka-retro-paving-autotile')
  ```
- In `main()`, before the `--sheet / --scenes / --manifest` loop:
  ```python
  art_register.register({k: im for k, im in built.items() if k.rsplit('_', 1)[0] in PLACED})
  ```
- Docstring ("writes the PNGs ... and NOTHING else: no config.json, no prefabs") and the manifest's
  "Nothing is registered: ..." sentence: say that the families in `PLACED` are registered
  (`spriteMetadata`, `tileNames`, palette on first use) and nothing else is.

### `tools/check_generators.py`

Before the `generate_fukuoka_town_art` line:
```python
ART_TOOLS += ['generate_osaka_art']          # Osaka's own art (issue #219, stage E; #396 registers the two ground families)
```

### Regenerate, in this order (from `gamev2/`)

```bash
python3 tools/generate_osaka_art.py
git checkout -- assets/sprites          # the tool rewrites all 52 osaka-*.png: same pixels, other bytes
python3 tools/generate_osaka.py
python3 tools/generate_houses.py Osaka              # removes HouseOsaka1, HouseOsaka2
python3 tools/generate_houses.py --lobbies Osaka    # removes LobbyOsaka2, LobbyOsaka3; renames LobbyOsaka1
python3 tools/districts.py
python3 tools/config_to_tiled.py Osaka LobbyOsaka1
git rm tiled/houseosaka1.tmj tiled/houseosaka2.tmj tiled/lobbyosaka2.tmj tiled/lobbyosaka3.tmj   # if the tools left them
node tools/play.js lint Osaka LobbyOsaka1
node tools/play.js render Osaka /tmp/osaka.png      # look at it
python3 tools/make_worldmap.py --pil
```

Expected result: under Data and interfaces. `git status` must show no `assets/sprites` change and, under
`assets/map`, only `world-map.png`.

### Tests

- **`tools/tests/roads-waterways.test.js`** (appendix has both bodies):
  - "Osaka: both pavements pass the signal posts at the bridgehead without the road" becomes
    **"Osaka: both pavements pass the signal posts at the crossing without the road (#396)"**: posts at
    (22,24) and (27,28), each a `traffic-light_0_0` two rows up on `Collidables` with a collider at its
    base, and the pavement either side joined without a road cell inside rows 23-24 / 28-29.
  - "Osaka: the canal is a declared waterway ... and the streets have centre lines" becomes
    **"... and the avenue is the one road, crossed once (#396)"**. The waterway half is kept as it is.
    The `road-lane-left` and `road-div-horizontal` halves are replaced by: exactly `3 * W` road tiles;
    every column's rows 24-28; the crossing's `Over Floor` tiles on 23-26 only; no collider on rows
    25-27; the street's cells (23..26, 10..23) are open `flat-grey-brick-autotile`; rows 17-19 and 23 are
    boardwalk and 29-43 retro paving; the quay's two end roles; nothing placed matches
    `/^sakura|^road-(lane|corner)|^house-(black|green|red)|^highrise-(apartment|glass)/`. The
    "is loadable" loop over the lane and corner keys stays.
- **`tools/tests/lobbies.test.js`**:
  - Osaka's lobbies are `['LobbyOsaka1']`; replace the `[1, 1, 2]` door-count assert with
    `[[r.name, towerAt(c, osaka, ...r.lobby.door), r.lobby.doors]]` equal to
    `[['Lobby · Osaka', 'highrise-blue_0_0', [[5, 17]]]]`; `standing` 3 -> 1; `lobbies(c).length` 26 -> 24;
    `dry run: 25 interior` -> `23`. Comment: the office block is Osaka's one tower since #396.
  - "leaves lobbies alone": run `generate_houses.py Fukuoka` / `--lobbies Fukuoka` and read
    `c.rooms.Fukuoka.transporters` (Fukuoka has both houses and lobbies; Osaka has no house now).
  - The "skipped and sealed when someone stands at its door" test moves to Fukuoka: `Osaka` ->
    `Fukuoka` throughout; the glass pair is `LobbyFukuoka1` (doors (17,18), (18,18)), the single door
    `LobbyFukuoka2` (22,18); the untouched rest is `['LobbyFukuoka3', 'LobbyFukuoka4']`, each asserted
    equal to the original; the restore loop covers `LobbyFukuoka1..4`. (Fukuoka has three NPCs for
    `npcs[0]`; Shinjuku has none.)
- **`tools/tests/devhouse.test.js`**: `HouseOsaka` rooms `[]` (comment: Shinsekai's two went with its
  ground, #396); the tiled check's regex `/^houseosaka3/` -> `/^houseosaka/`; the lint loop is
  `ALL.concat(['Park', 'Osaka'])`.
- **`tools/tests/houses.test.js`**, "the roll-out": title drops Osaka; `Osaka: [1, 2]` leaves `byTown`;
  the two "no Sapporo house" asserts become `/^House(Sapporo|Osaka)/` and `/^house(sapporo|osaka)/`.
- **`tools/tests/hud-phone-layout.test.js`** l.323: the message's "twenty-six lobbies" -> "twenty-four".
- **`tools/test_blog_to_npc.py`** `test_spots`: `SAKURA = 'Osaka'` -> `'Tokyo'` (Osaka has no sakura; the
  test only needs a room with a `sakura-large-top` on `Tops`).

### Docs

- **`docs/landmarks-and-towns.md`**
  - Osaka bullet ("Featured locations"): the walk is station -> arch -> boardwalk -> bridge -> the
    crossing on Canal-side Avenue -> Tsutenkaku. Replace "the main street and the avenue are its asphalt
    roads (issues #106 / #151 ...)" with: the avenue is its one road and the main street meets it at a
    signalled crossing (#396, see Street accessories); the ground is banded - grey brick to row 16,
    boardwalk on rows 17-19 and the quay on row 23, retro paving on rows 29-43. "the street forks round
    at the avenue" -> "you walk round it".
  - Kansai, "Osaka changed only at its two edges": finish the cut-off sentence: "A later Osaka must keep
    the avenue on rows 24-28 and the canal on rows 20-22 at both edges; #396 rebuilt the ground between
    them and did."
  - Kansai plan, "Build order" item 3: add "Part 1 (#396) built: the ground, the road and the seams; the
    four Shinsekai interiors are already pruned."
  - House interiors: "20 houses" -> 18; Osaka row -> "none: Shinsekai's two townhouses went when its
    ground was rebuilt (#396)".
  - Tower lobbies: example `Lobby · Osaka 2` -> `Lobby · Sapporo 2`; "twenty-six" -> "twenty-four";
    Osaka row -> `LobbyOsaka1` "Lobby · Osaka", the blue office block (5,17).
- **`docs/buildings-and-street-props.md`**
  - Intro: houses "in Fukuoka, Market and Sendai"; "twenty-six" -> "twenty-four".
  - Prefab table: drop "Osaka (42,29)" and "Osaka (3,30)".
  - "Placing one": "(Fukuoka does)".
  - "Where": "Osaka (where the main street meets Canal-side Avenue, columns 23-26)".
  - "Osaka's roads" bullet, rewritten: Canal-side Avenue only (rows 25-27, pavements 24 and 28, edge to
    edge through the hedge); the main street has no roadway since #396; the crossing is `crossing-h` on
    columns 23-26 over `road-plain` on row 26; signals stamped (22,22) and (27,26), bases (22,24) and
    (27,28), a column outside the crossing, the way round being row 23 or row 29; the lane tiles and
    two-kerb corners are still made by `tools/make_road_tiles.py` and loadable but no room places them;
    no bus stop.

## Data and interfaces

No schema, API or code change. `config.json`, as the regenerate step leaves it:

- `tilePalette` 1074 -> 1092: the 18 keys of the two families appended (if #380 has landed first the
  numbers differ; append-only either way). `spriteMetadata` and `tileNames` gain the same 18.
- `rooms.Osaka`: `layers` rewritten; `transporters` are (24,9) `OsakaStation`, (15,16) `DonTakoteOsaka`,
  (5,17) `LobbyOsaka1`, (10,16) `DevhouseOsaka1F`, then the five to Himeji (x=0, rows 24-28) and the five
  to Nara (x=49); `waterways` and `npcs` identical.
- `rooms.HouseOsaka1`, `HouseOsaka2`, `LobbyOsaka2`, `LobbyOsaka3` removed, with their four `.tmj`;
  `rooms.LobbyOsaka1.name` "Lobby · Osaka 1" -> "Lobby · Osaka" (its `.tmj` does not change).
- `districts.Osaka`: `shinsekai.spots` loses "the sakura trees"; bounds and stands unchanged.
- `tiled/osaka.tmj` re-seeded; `assets/map/world-map.png` rebuilt (`.json` unchanged).

## Tests

From `gamev2/`, all must pass:

```bash
node tools/test_game.js                 # 542 passed on the blockout (takes 3-4 minutes)
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # needs Pillow: generate_osaka_art.py must print ok, not skip
python3 tools/sync_cities.py --check
python3 tools/rehearse_blog.py          # 313/313
python3 tools/check_distinct.py         # no city worse than the baseline; do not --update (left to #398)
node tools/play.js lint Osaka LobbyOsaka1
```

Browser regression (`tools/browser/README.md`; no assertion should need changing):
`REGRESS_TIME_SCALE=4 PORT=<port> node tools/browser/regress.js` against `python3 -m http.server`.
In the Workshop image `playwright-core` asks for a Chromium build that is not installed: start the
browser server with `executablePath` set to the newest `chrome-headless-shell` under
`$PLAYWRIGHT_BROWSERS_PATH`, `host: '127.0.0.1'` and `--use-gl=swiftshader --enable-unsafe-swiftshader`.

Play it with real keys at 1280x960, 844x390 and 390x844 (`?notitle=1&nointro=1&date=2025-11-16`), and
look at the screenshots:

1. Station door -> down the main street under the arch -> over the bridge -> over the crossing to (24,29):
   no asphalt north of row 25, stripes on columns 23-26, a signal each side; at `?tod=night` the lamps light.
2. Along the quay (row 23) from the deck to both hedges, and the north boardwalk past the gondola (bump it:
   the ride still opens).
3. West along the pavement out of Osaka into Himeji and back; east into Nara and back; the avenue,
   pavements and canal line up across both seams. Repeat one seam with `?stitch=0`.
4. Round Tsutenkaku to (26,43): nobody walks behind the tower; the garden is shut.
5. The office block's door (5,17) opens "Lobby · Osaka" and its mat returns to (5,18).

## Risks and open questions

- **Shinsekai is bare until #397**: open paving, four lamps, the tower. Post 590 (Dylan, 3 Nov 2025)
  stays at (17,35), now on open paving without its sakura; #397 re-homes it as planned.
- **Overlap with #398** (decision 3): the four interiors go here because the checks require it.
- **#380 (Lake Biwa, at merge)** also appends to `tilePalette` and rebuilds `assets/map`. Whichever
  lands second re-runs the regenerate block on top of the other; the palette order then differs from the
  numbers above, which is fine.
- `road-lane-*` and `road-corner-*` are placed by no room after this; the art and `make_road_tiles.py`
  stay (a test keeps them loadable).
- The Kansai baseline is not re-recorded here, though it improves.
- No open question for the owner.

## Appendix: prototyped code

### `generate_osaka.py`

Remove `import random`, `rng = random.Random(17)`, `FLAT = {'center'}`; the row-0 loop
`for x in range(4, W - 3, 6): b.stamp('sakura-small', x, 0)`; the line
`b.stamp('sakura-small', 30, 13); b.stamp('sakura-small', 2, 16)`; and the whole
"greenery on the canal banks" block.

Replace everything from the `# ---- ground:` comment down to (not including)
`# ---- Dotonbori: the entrance arch` with:

```python
# ---- ground (issue #396): paved from hedge to hedge, in bands. Grey brick under the
#      north fronts, the canal's boardwalk on both banks (three rows north, the
#      one-row quay south), Shinsekai's retro paving from the avenue to the fence -
b.autotile('grey-brick-autotile', rect(2, 9, 47, 16))
b.autotile('osaka-boardwalk-autotile', rect(2, 17, 47, CANAL_Y0 - 1))
b.autotile('osaka-boardwalk-autotile', rect(2, CANAL_Y1 + 1, 47, AVENUE_Y - 1))   # row 24 is repainted below
b.autotile('osaka-retro-paving-autotile', rect(2, AVENUE_Y + 4, 47, H - 3))
# the main street (columns 22-27, station to avenue) and the bridge deck (two cells
# wider, rows 19-24) are the darker brick, and so are the avenue's two pavements,
# which run out to the map's edge with it. One region, so the paving has no seam
# where the street meets the avenue. The street has no roadway (#396): you walk it.
STREET_X0, STREET_X1 = 23, 26
DECK_X0, DECK_X1 = 21, 28
b.autotile('flat-grey-brick-autotile',
           rect(STREET_X0 - 1, 10, STREET_X1 + 1, AVENUE_Y - 1) + rect(DECK_X0, 19, DECK_X1, AVENUE_Y - 1)
           + rect(0, AVENUE_Y - 1, W - 1, AVENUE_Y + 3))

# ---- Canal-side Avenue, the room's one road: the standard three-cell road (kerb,
#      centre line, kerb) from one edge of the map to the other. The main street
#      crosses it on a signalled zebra crossing, as wide as the street
#      (TrafficLights.js runs the lamps); the centre line stops for the stripes -----
for x in range(W):
    crossing = STREET_X0 <= x <= STREET_X1
    b.put('Floor', x, AVENUE_Y, 'road-edge-top_0_0')
    b.put('Floor', x, AVENUE_Y + 1, 'road-plain_0_0' if crossing else 'road-div-horizontal_0_0')
    b.put('Floor', x, AVENUE_Y + 2, 'road-edge-bottom_0_0')
for x in range(STREET_X0, STREET_X1 + 1):
    b.stamp('crossing-h', x, AVENUE_Y)
b.stamp('traffic-light', STREET_X0 - 1, AVENUE_Y - 3)     # 1x3: base on the north pavement (22,24)
b.stamp('traffic-light', STREET_X1 + 1, AVENUE_Y + 1)     # base on the south pavement (27,28)
```

(`DECK_X0` / `DECK_X1` are used further down, by the canal; keep them.)

In Shinsekai, delete every line between
`b.stamp('lantern-red', 19, 35 + S); b.stamp('lantern-red', 30, 35 + S)` and
`for x in (8, 13, 36, 41):` (the pavers, the four buildings, two vending machines, two lanterns, the
sakura and three shrubs). Under the street accessories, the second line becomes
`b.stamp('utility-pole', 19, 16)`.

### `roads-waterways.test.js`, first test

```js
test('Osaka: both pavements pass the signal posts at the crossing without the road (#396)', () => {
    // the posts stand on the avenue's pavements, at (22,24) and (27,28), a cell outside the crossing (columns
    // 23-26); each pavement is one row, so the way round its post is the quay (row 23) or Shinsekai's paving (29)
    const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    const name = (t) => (typeof t === 'number' ? cfg.tilePalette[t] : t) || '';
    const layer = (n) => (cfg.rooms.Osaka.layers.find((l) => l.name === n) || {}).tiles || {};
    const floor = layer('Floor'), colliders = layer('Colliders');
    const open = (xy) => xy in floor && !(xy in colliders) && !name(floor[xy]).startsWith('road-');
    const reach = (from, to, y0, y1) => {
        const seen = new Set([from]), todo = [from];
        while (todo.length) {
            const [x, y] = todo.pop().split(',').map(Number);
            for (const n of [`${x + 1},${y}`, `${x - 1},${y}`, `${x},${y + 1}`, `${x},${y - 1}`]) {
                const ny = Number(n.split(',')[1]);
                if (ny >= y0 && ny <= y1 && open(n) && !seen.has(n)) { seen.add(n); todo.push(n); }   // round the post, not round the town
            }
        }
        return seen.has(to);
    };
    for (const [x, y, y0, y1] of [[22, 24, 23, 24], [27, 28, 28, 29]]) {
        assert.strictEqual(name(layer('Collidables')[`${x},${y - 2}`]), 'traffic-light_0_0', `a signal stands on ${x},${y}`);
        assert.ok(`${x},${y}` in colliders, `signal post base at ${x},${y}`);
        assert.ok(reach(`${x - 1},${y}`, `${x + 1},${y}`, y0, y1), `the pavement on row ${y} is cut off by its signal post`);
    }
});
```

### `roads-waterways.test.js`, second test

Title: `'Osaka: the canal is a declared waterway, open water except under the bridge, and the avenue is the
one road, crossed once (#396)'`; the opening comment keeps only the #61 half. Replace the lines from
`const rows = Object.keys(floor).filter(... 'road-lane-left_0_0')` to the
`'the avenue leaves town at both edges'` assert with:

```js
// #396: the avenue (rows 24-28: pavement, kerb, centre line, kerb, pavement) is the room's one road, from
// edge to edge. The main street has no roadway: it meets the avenue at one zebra crossing, as wide as itself
const W = room.worldWidth / 64, over = layer('Over Floor');
const family = (xy) => name(floor[xy]).replace(/_[^_]*$/, '');
const roads = Object.keys(floor).filter((xy) => name(floor[xy]).startsWith('road-'));
assert.strictEqual(roads.length, 3 * W, 'a road tile off the avenue, or a gap in it');
for (let x = 0; x < W; x++) {
    const crossing = x >= 23 && x <= 26;
    assert.deepStrictEqual([24, 25, 26, 27, 28].map((y) => name(floor[`${x},${y}`]).replace(/^flat-grey-brick-autotile_.*/, 'pavement')),
        ['pavement', 'road-edge-top_0_0', crossing ? 'road-plain_0_0' : 'road-div-horizontal_0_0', 'road-edge-bottom_0_0', 'pavement'], `the avenue at column ${x}`);
    assert.deepStrictEqual([25, 26, 27].map((y) => name(over[`${x},${y}`])),
        crossing ? ['crossing-h-top_0_0', 'crossing-h-mid_0_0', 'crossing-h-bottom_0_0'] : ['', '', ''], `the crossing at column ${x}`);
    for (const y of [25, 26, 27]) assert.ok(!(`${x},${y}` in colliders), `the avenue is shut at ${x},${y}`);
}
// the street the crossing serves is paving you walk, station to avenue, and the ground is paved in the
// plan's bands: boardwalk on both banks (rows 17-19 and the one-row quay, 23), Shinsekai's paving south
for (let y = 10; y <= 23; y++) for (let x = 23; x <= 26; x++) {
    assert.ok(family(`${x},${y}`) === 'flat-grey-brick-autotile' && !(`${x},${y}` in colliders), `the main street at ${x},${y}`);
}
const bands = { 17: 'osaka-boardwalk-autotile', 18: 'osaka-boardwalk-autotile', 19: 'osaka-boardwalk-autotile', 23: 'osaka-boardwalk-autotile' };
for (let y = 29; y <= 43; y++) bands[y] = 'osaka-retro-paving-autotile';
for (const [y, want] of Object.entries(bands)) {
    const got = new Set();
    for (let x = 2; x <= 47; x++) got.add(family(`${x},${y}`));
    for (const f of ['flat-grey-brick-autotile', 'grass-autotile']) got.delete(f);     // the street and its deck; the tower's garden
    assert.deepStrictEqual([...got], [want], `row ${y}`);
}
assert.deepStrictEqual([name(floor['2,23']), name(floor['47,23'])], ['osaka-boardwalk-autotile_corner-nw', 'osaka-boardwalk-autotile_corner-ne'], 'the quay is a strip with ends');
// no tree but the tower's garden: the sakura went with the old ground, and nothing brings a lane tile back
const placed = room.layers.flatMap((l) => Object.values(l.tiles || {}).map(name));
assert.deepStrictEqual(placed.filter((k) => /^sakura|^road-(lane|corner)|^house-(black|green|red)|^highrise-(apartment|glass)/.test(k)), []);
```
