# Tokyo: Karuizawa's side of the west gate, `backdrop.extend*` removed, the docs and tests brought to the built region (#508; part 6 of #484)

Checked against `master` at `1b255ba3`. Paths are under `gamev2/` unless they start with `../` or
`docs/workshop`. Cells are a district's own unless they say **city**. Room keys: `Tokyo` is the Imperial
Palace, `Market` is Asakusa, `Palace` is Marunouchi, `Park` is Shiba Park.

## Context

Last step of the order in `docs/tokyo-redesign.md`. #504-#507 are built, and #505 already did the working
part of this ticket: the gate to Karuizawa is Shinjuku's west end `(0,41..42)`, Karuizawa's gate cells
`(47,34..35)` lead to Shinjuku `(3,41..42)` and back from Shinjuku to Karuizawa `(44,34..35)`
(`tools/tokyo.py` `seams`), and `generate_karuizawa.py` writes nothing outside Karuizawa. Read from the map
and played in a browser (`/work/media/508-gate-now-desktop.png`, `508-gate-now-phone.png`): the road, the
gate and the avenue line up, stitched and with `?stitch=0`; the Tokyo-related unit tests pass
(`node tools/test_game.js karuizawa shinjuku tokyo park-marunouchi palace stitch city`: 92 passed). **Nothing
is moved or re-linked.**

What is left:

- **The fingerpost still says the gate leads to Tokyo.** It leads to Shinjuku, and Tokyo is beyond it.
  The larch-road district's description (blog pipeline) says "Tokyo's west gate" too.
- **Karuizawa's brick apron is unfinished.** Its two gate cells are bare `flat-grey-brick-autotile_center`
  with no kerb against the grass or the dirt road, beside a pavement (Shinjuku's) that is kerbed everywhere.
- **`cities.TokyoCity.backdrop.extend*` does nothing** since #506 ended the line at Tokyo Station, and
  `shinjuku.test.js` still reads it.
- **Docs**: the earlier tickets rewrote most of them; a residue still says "being rebuilt", "removed in
  #508", "five districts", and `tokyo-redesign.md` is marked "not built".

Rooms touched: **Karuizawa** only (two `Floor` cells), plus `cities.TokyoCity.backdrop`, `districts`,
`tiled/karuizawa.tmj` and `assets/map` if its pixels change. No transporter, collider, NPC, sprite or
palette entry changes; no `src/` change but one line and its comment in `Interactions.js`.

## Approach

- **Fingerpost line**: `east, through the gate: Shinjuku, then Tokyo. west, up the road through the larches: Karuizawa`
  (94 characters; the flavour limit is 100). The sprite, its cell `(44,32)` (foot `(44,33)`), its kind and the
  blog spot label `the road from Tokyo` stay: the road does come from Tokyo, and shipped placements may hold
  the label.
- **The apron gets the kerb the autotile would give it** were Shinjuku's brick in the same map: a kerb on
  every side that is not brick. `(47,34)` -> `flat-grey-brick-autotile_corner-nw`, `(47,35)` ->
  `flat-grey-brick-autotile_corner-sw` (both already in the palette; Shinjuku uses them). Shinjuku's
  `(0,41..42)` stay `_center`: their north and south neighbours are brick. Mocked from the shipped sprites,
  today left, proposed right: `/work/media/508-gate-apron-mock.png`. `edge-n` / `edge-s` (no kerb facing the
  dirt) was the close alternative; the corners read as a finished end of the pavement, which is what it is.
  No lantern, fence or post is added on Karuizawa's side: Shinjuku's lantern pair and barrier dress the gate
  and are in view from the road (the screenshots), and the larch wood runs to the edge.
- **`extend`, `extendClear`, `extendStop` are deleted from `cities.TokyoCity.backdrop`**; `edges`, `floor`,
  `shrub`, `tree` stay. Checked: the stitched city's twelve layers are tile for tile the same without them
  (4 `Backdrop` layers: 4623 / 37 / 1173 / 792 tiles). `CityStitcher` is not changed: Hokuriku, Kansai and
  Hokkaido use `extend`.
- **Docs and tests**: the edits listed below, then one read of each Tokyo section against the map for anything
  else that names the old layout.

## Changes

### Code and data

| File | Change |
|---|---|
| `src/utils/Interactions.js` (line 200-201) | the `karuizawa-fingerpost` row's `say` is the line above; its comment: "the fingerpost inside Karuizawa's gate, at the end of Shinjuku's avenue (#260; #508 names Shinjuku)" |
| `tools/generate_karuizawa.py` | `BRICK = 'flat-grey-brick-autotile'` (the family). The gate loop becomes `for y, piece in zip(GATE, ('corner-nw', 'corner-sw')): b.put('Floor', W - 1, y, f'{BRICK}_{piece}')`, commented "the west end of Shinjuku's pavement: kerbed on the sides that are not brick (#508)". Docstring: the `gate` paragraph says the two cells are the kerbed end of Shinjuku's brick; `post` says "Shinjuku and Tokyo one way, the road the other"; the title line adds #508. Nothing else |
| `tools/generate_karuizawa_art.py` | docstring and one comment only ("out of Shinjuku's west gate"; the east arm is "east (Shinjuku, then Tokyo)"). **No drawing code changes**: `check_generators.py` must show no art drift |
| `tools/districts.py` | Karuizawa's description: `"the packed-dirt road in from the gate at the end of Shinjuku's avenue, through golden larch woods to Shiraito Falls, where the bus stops and a stall grills corn"`. Bounds, stand and key unchanged |
| `config.json` | by the tools, in the order below; and by hand, the three lines `"extend"`, `"extendClear"`, `"extendStop"` of `cities.TokyoCity.backdrop` deleted (the fourth such set in the file, about line 170; no tool writes `backdrop`) |

Build, from `gamev2/`, in this order (Karuizawa's documented order, without Tokyo):

```bash
python3 tools/generate_karuizawa.py
python3 tools/generate_houses.py --shops Karuizawa
python3 tools/districts.py
python3 tools/config_to_tiled.py Karuizawa ShopKaruizawa_18_32 ShopKaruizawa_22_32 ShopKaruizawa_26_32
python3 tools/make_worldmap.py --pil
```

Expected diff: in `config.json`, Karuizawa's two `Floor` cells, its district description and the three
`backdrop` lines; in `tiled/karuizawa.tmj`, the same two cells; `assets/map/world-map.png` only if a pixel
changed (`world-map.json` not at all). Anything else in the diff (a shop room, a transporter, another room)
means stop and find out why before going on.

### Tests (`tools/tests/`)

| File | Change |
|---|---|
| `karuizawa.test.js` | Gate test: instead of "the same brick either side" (`[BRICK, BRICK]`), assert Shinjuku `(0,41)`, `(0,42)` are `flat-grey-brick-autotile_center` and Karuizawa `(47,34)`, `(47,35)` are `_corner-nw`, `_corner-sw`; title gains #508. Fingerpost test: `say` matches `/Shinjuku.*Tokyo.*Karuizawa/` and is 100 characters or fewer; title gains #508. Blog test: the description matches `/Shinjuku/` and not `/Tokyo's west gate/`. Header comment: one line for #508 |
| `shinjuku.test.js` (line 114-117) | drop `const extend = new RegExp(cfg.cities.TokyoCity.backdrop.extend)` (with the key gone it would match every tile) and keep `!/^train-track/.test(name(t))`; comment: "no track tile: the city's train runs the topmost track row" |
| `park-marunouchi.test.js` ("the patch opens both crossroads ... the city's line ends at Tokyo Station") | add `assert.deepStrictEqual(Object.keys(cfg.cities.TokyoCity.backdrop).sort(), ['edges', 'floor', 'shrub', 'tree'], 'no extend*: no line reaches the wood (#508)')` |
| `roads-waterways.test.js` (line 295) | title only, it says Tokyo's gate leads to Karuizawa: `"Tokyo's own west gate leads onto Shinjuku's avenue, and the city's gate to Karuizawa is Shinjuku's: two cells wide between the fence (#68, #260, #505)"` |

Then read the other Tokyo tests (`tokyo-links`, `tokyo-tower`, `stitched-city`, `palace`, `map-data`,
`hud-phone-layout`) for a title or comment that names an old position and fix the wording; they pass today,
so no assertion there should need to change. No browser-regression check is added or changed.

### Docs

Minimum edits; each file's Tokyo text is then read once against the map and the facts below.

- **`docs/tokyo-redesign.md`** (marked done): the "**This is a plan, not what is built**" paragraph becomes
  "**Built** (#504-#508)": the region is as planned, `stitched-city.md` and `landmarks-and-towns.md` describe
  the rooms as they are and win where they differ, and this file is kept for why the region is laid out so
  and for the Path safety rules later Tokyo work holds to. The Karuizawa bullet under "Each district" and
  step 5 of "Order" say what #508 built (the fingerpost's line, the apron's kerb, `extend*` removed, docs
  and tests); the `TokyoCity` bullet says `backdrop.extend*` is removed; "Links" drops "targets until their
  ticket is built"; the last Path safety bullet ("Other Tokyo map work does not land between these
  tickets") says the series is over; the status table's #508 row is `built`.
- **`docs/stitched-city.md`**: line 9 says the region was rebuilt to the plan (#484, built by #504-#508).
  "The woods": Tokyo's backdrop has no `extend*` since #508, and the sentence that explains `extend` /
  `extendClear` / `extendStop` names the cities that use it (Hokuriku, Kansai, Hokkaido). "The west gate
  leads to Karuizawa": add Karuizawa's side (its two cells are the kerbed end of the same brick,
  `_corner-nw` / `_corner-sw`; the fingerpost inside names Shinjuku, then Tokyo), issue list gains #508.
- **`docs/landmarks-and-towns.md`**: Karuizawa section: heading issue list gains #505 and #508; "What is
  there now" has the apron's two tiles and the fingerpost's new line; "Blog pipeline" notes the description
  names Shinjuku's avenue; "Build order" drops `Tokyo` from `config_to_tiled.py` and lints `Karuizawa
  Shinjuku TokyoCity` and the three shops (the generator no longer writes Tokyo). Districts section, line
  247: "Tokyo's five rooms" -> six. Hokuriku, line 433: "the same spec as Tokyo's" -> Tokyo's wood and kerb
  rules plus `extend`.
- **`docs/maps-and-rooms.md`**, line 13: "the fifth district, Shinjuku, is generated and its name is its
  key" -> the two generated districts, Shinjuku and Karuizawa, are named by their keys.
- **`docs/tools-play-test-studio.md`** (lines 87, 89) and **`tiled/README.md`** (line 17): "five districts" /
  "five rooms" of Tokyo -> six.
- **`CLAUDE.md`** (gamev2's index): the `tokyo-redesign.md` row reads "The Tokyo region's redesign (#484),
  built by #504-#508: ... why the region is laid out as it is, path safety"; the `stitched-city.md` row's
  list of districts gains Shinjuku.
- **`docs/ambient-traffic.md`** and **`docs/generators-and-checks.md`**: read, no edit expected (the line's
  end at Tokyo Station and the pinned seams are already described; no recorded number changes, see Tests).

Facts to hold the docs to: city 199x86; city offsets Karuizawa (0,8), Shinjuku (48,1), Tokyo (82,1), Market
(140,0), Palace (140,47), Park (85,42); `rooms` order Tokyo, Market, Palace, Park, Karuizawa, Shinjuku; 35
seam transporters (Tokyo 7, Market 7, Palace 8, Park 6, Karuizawa 2, Shinjuku 5); the track is Palace row 3,
columns 7-58.

## Data and interfaces

- `cities.TokyoCity.backdrop`: keys `extend`, `extendClear`, `extendStop` removed. The schema is unchanged
  (all three were optional).
- `rooms.Karuizawa` `Floor` `47,34` and `47,35`: other pieces of the same autotile family.
- `districts.Karuizawa[0].description`: new text. Flavour line of kind `fingerpost` for
  `karuizawa-fingerpost`: new text. No save key, URL parameter or API changes.

## Tests

From `gamev2/`. While working: `node tools/test_game.js karuizawa shinjuku park-marunouchi roads-waterways
tokyo stitch`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py
python3 tools/sync_cities.py --check
python3 tools/check_distinct.py          # not a gate; expect no number to move, so no --update and no edit to generators-and-checks.md
node tools/play.js lint Karuizawa Shinjuku TokyoCity
node tools/play.js wanderers && node tools/play.js wanderers --stitch=0
REGRESS_TIME_SCALE=3 node tools/browser/regress.js
```

Look at `node tools/play.js render Karuizawa out.png` (outside the repo) at the gate.

Play it in a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`; stop the server after),
with real keys at desktop size and with the d-pad on a landscape phone (844x390) and a portrait one
(390x844), screenshots to `/work/media/`:

1. From Tokyo `(5,42)` (the avenue in front of the palace) hold west: along Shinjuku's avenue, through the
   gate, onto the dirt road to Karuizawa `(44,35)`. No fade; the HUD goes Shiba Park -> Shinjuku ->
   Karuizawa; the apron shows its kerb.
2. Step to `(44,34)` and bump north: the fingerpost says the new line, whole inside the panel on each size.
3. Walk back east through the gate onto the avenue.
4. The same out and back with `?stitch=0`: a fade at the gate each way, landing on Karuizawa `(44,34..35)`
   and Shinjuku `(3,41..42)`.

## Risks and open questions

- **Master is red in places this change does not touch**: `test_game.js` on the office lift (#536) and
  the ramen stool (#527 / #544), the regression's career lift checks (#537). Report them as they are; check
  the base only for a failure this change cannot explain, once.
- **The rebuild must be the two cells and nothing more.** If `generate_karuizawa.py` or `generate_houses.py
  --shops Karuizawa` changes anything else, the generator and the committed room had already drifted: say
  so in the summary and do not commit the unrelated drift without understanding it.
- **The world map** may or may not change by a pixel at the gate; `check_generators.py` decides
  (`DRIFT make_worldmap.py` means commit the rebuilt `assets/map`).
- **Map data is serial**: the summary names Karuizawa as the room touched. #500 (Tokyo landmark doors) works
  in Park and Palace and does not meet this change.
- The apron's kerb is a judgement of taste, shown in `/work/media/508-gate-apron-mock.png`. If the owner
  prefers the bare slab, it is the two `b.put` pieces and one test assertion back to `_center`.
