# Generators, check_generators, the world map and asset generation

Room generators as the source of truth, `tools/check_generators.py`, `tools/make_worldmap.py` and the tile / art generators.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

## check_generators.py

`python3 tools/check_generators.py [generator ...]` checks that the room generators still rebuild the
committed world: it runs each one in a scratch copy and fails, naming the rooms and cells, if `config.json`
would change (issue #107, see "Generated rooms stay regenerable"). It also re-seeds every room with
`config_to_tiled.py` and fails if a committed `tiled/*.tmj` would change (a config edit whose map was not
re-seeded), and runs the art / prefab tools (`make_prefabs`, `generate_hokkaido`, `_sendai_art`, `_fukuoka_art`, `_hokuriku_art`, `_sapporo_art`, `_sanfranbourne_art`, `_tsutenkaku`, `_tsutenkaku_deck_art`, `_tokyo_tower_deck_art`, `_tokyo_art`,
`_discount_art`, `_cooler_art`, `_office_art`, `_konbini_art`, `_seven_eleven_art`, `_station_art`, `_house_art`, `_ramen_bar_art`, `_shrine_art`, `make_snow_tiles`, `make_road_tiles`, `make_bridge_tiles`, `generate_ads`, `generate_cast`, the
`extract_*.py` scripts, `extract_station` among them) and fails if `assets/sprites`, `assets/ads`, `assets/map`, `tiled/prefabs` or `config.json` would
change (issues #186, #193). Last it runs `make_worldmap.py --pil` and fails if `assets/map/world-map.png` or
`world-map.json` would change (issue #270, see "The world map"). Run it after any edit to a
generated room, a map or a generator. One entry, `shopfronts`, runs no tool: it reads the committed
`config.json` against `tools/shopfronts.py` and fails on a shut shopfront door that table does not account
for (issue #453, see "Shopfronts" below). The room and map checks take a few seconds and need no Pillow; the
art tools are listed as `skip` without it, so use `.venv/bin/python tools/check_generators.py` to cover them
(`node tools/check.js` makes that venv with the pinned Pillow, and runs this check with the others). The whole
check takes about 45 seconds: the tools are shared out over several processes, a core each up to 8
(`--jobs=<n>`), each with a scratch project of its own. None needs a system font: `generate_ads` (#279) and
`extract_city`'s Don Quijote sign (#346) set their text in the game's own PixelMplus12, so they are checked wherever
Pillow is.

The `extract_*.py` tools cut their sprites from the source sheets in `../art-source/GuttyKreum` (the
repository's `art-source/`, beside `gamev2/`; its `README.md` lists the sheets and how to bring back another
one from history). `check_generators.py` links that folder beside its scratch copy, so the tools find it there
too. A sheet a tool reads is added to `art-source/` and to `SHEETS` in `tools/tests/repo-layout.test.js`.
`generate_tokyo_art.py` and `generate_tsutenkaku.py` read the line drawings they paint from
`../art-source/line-art` in the same way, through `tools/line_art.py` (#271).
`generate_tsutenkaku.py` stays an art tool though its placeholder is no longer placed: Osaka stands the
house-look `osaka-tsutenkaku_0_0` (issue #397), which `generate_osaka_art.py` registers with the other
families it places (`PLACED`, with their glow spots) and with `LOOK_UP` (`game.lookUp.sprites`).

**A PNG is compared by its decoded pixels, not its bytes** (`same_picture`, issue #230): the same size and the
same RGBA values. The bytes of a PNG also depend on the zlib that Pillow was built with, so the same picture
is a different file from one machine to the next, and a byte comparison passed only on the machine that wrote
the art. `config.json`, the `.tmj` maps and the prefabs are still compared byte for byte. So any `python3`
with a Pillow that draws the same pixels will do, not only the macOS one:

- The Checks workflow installs the release pinned in `tools/requirements-art.txt` (`pip install -r tools/requirements-art.txt`);
  move the pin only together with the art it changes.
- Workshop's agent image (`.workshop/Dockerfile` at the repository root) installs the same release, so plain
  `python3 tools/check_generators.py` covers the art tools there. The image has no Japanese font, so
  `extract_city` stays `skip` as it does in the workflow. The pin is written out in the
  Dockerfile (the build cannot read `requirements-art.txt`): move the two together.
- **Pillow 11.2 to 13.0 rebuild the committed art** (11.2.1, 11.3.0, 12.0.0, 12.1.1, 12.3.0 and 13.0.0 were
  run on Linux on 27 Nov 2026, every art tool but the two that then needed a Japanese font; `generate_ads`,
  checked since #279, has been run on 11.3.0: its text is 1-bit PixelMplus12 as `generate_station_art`'s is).
- **Pillow 11.1 and older do not**: they draw some curves and slanted lines a pixel off, and the check reports
  `DRIFT` for 8 to 15 sprites (`sendai-cedar`, `palace-in-fusuma-tiger`, ...). That is Pillow, not the tool:
  use a newer one. When an art tool drifts the check prints the Pillow version it ran on.
- A new Pillow can move a pixel too. Pillow 13 fills the one-column middle of a rounded rectangle that older
  ones left empty, which changed the cabin windows of `plane-interior`; `generate_sanfranbourne_art.py` now
  draws that column itself, so the picture is the committed one on either. Do the same when a new Pillow
  moves something: draw the committed pixels with rectangles and points, do not regenerate the art to suit one
  version.

**Rooms and maps are one to one** (`unmatched_maps`, issue #243): under `config_to_tiled` the check also fails
for a `tiled/<name>.tmj` that no room in `config.json` has (`... has no room in config.json: delete it`) and
for a room with no map (`room <Key> has no tiled/<key>.tmj: run config_to_tiled.py <Key>`). A map nobody
loads is otherwise invisible: Tiled and `devhouse.world` still show it, and nothing else fails. The interior
generators delete the map themselves when a building goes (see "Interior building blocks"), so the first
line means a room was deleted by hand.

`tools/districts.py` is one of the generators checked: it writes config `districts` (the named areas of every
town, `landmarks-and-towns.md` "Districts") from its own `DISTRICTS` list and each landmark's standing cell,
so a map change that moves a landmark across a district's edge shows as `DRIFT districts.py`: re-run it.

## Shopfronts: an interior or a reason (`shopfronts.py`)

Every shopfront door in a town either opens into an interior or is shut on purpose, and **`tools/shopfronts.py`
`FRONTS`** is the one table that says which (issue #453): sprite family -> `dict(interior='<layout key>')` or
`dict(shut='<reason>')`. `generate_houses.py --shops` reads it: a shop floor's layout is
`SHOP_LAYOUTS[<key>]`, or the builder `SHOP_BUILDERS[<key>]` for a room of its own, so a front with no row, or
one declared shut, is never given a floor by accident. **`SEALED`**, beside it, accounts for a copy of an opened
front that cannot open (`generate_houses.py` prints it as `skipped`): `(room, its first door cell) -> why`, such
as Shirakawa-go's second big gassho farmhouse, whose door faces the border's trees (#517).

**What a front is** is found from the art, not from the table, so an undeclared one is caught: the door sprite
of every prefab with a `kind=door` point (its lowest sprite on `Collidables` / `Over Floor`) and every row of
`roomgen.SHOP_DOORS`, less the door sprites of every other `roomgen.OWNED_DOORS` kind. Houses and towers are
not fronts (`generate_houses.py` reports those by its own rules), nor are shrines, the pub, CoCo, MOS and the
other buildings a generator of their own opens. A front is shut when no transporter stands on its door. A front
with no door drawn (Osaka's gacha machines), or placed with neither a prefab door nor a
`SHOP_DOORS` row, cannot be seen: it is listed by hand.

`python3 tools/check_generators.py shopfronts` (instant; also part of the full run) prints `SHUT` and fails for:

1. a shut front with no row;
2. a shut front whose row declares an `interior` (its shop floor was never built: `generate_houses.py --shops <Town>`),
   unless `SEALED` accounts for that copy;
3. an open front whose row says `shut` (a stale reason);
4. a row whose family is no sprite in `tilePalette` (a typo);
5. a row that is not exactly one non-empty `interior` / `shut` string, an `interior` row with no `SHOP_DOORS`
   row, or a `SHOP_DOORS` row with no `interior` row;
6. a row whose sprite is another kind of interior's door (`roomgen.OWNED_DOORS`): its own generator opens it,
   so the row is stale;
7. a `SEALED` row whose front is open, whose family is not declared an `interior`, that names no front in a
   room the world has, or that is not `(room, (x, y)) -> a non-empty reason`.

An open front with no row passes (a konbini, a station front). `python3 tools/shopfronts.py` lists every front
standing in the world, open or shut and why, then the rows that stand nowhere, then the same problems. Tests:
`tools/tests/shopfronts.test.js`.

**Buildings with no door (the #479 survey).** The audit cannot see a building with no door sprite, so the
towns outside Shinsekai (Sapporo, Asahikawa, Sendai, Karuizawa, Kanazawa, Toyama, Shirakawa-go and the Tokyo
districts) were swept for them by hand: every sprite two cells or more each way on a layer above the floor,
every building laid from single tiles (the ported Tokyo maps), whether a transporter stands in its footprint,
and whether the cell under its face can be walked to (`node tools/play.js render <room>`, `warp <room>` then
`inspect x y`, `reach <room>`). Houses and towers, ramen shops and Toyama's houses were left out; the landmarks are in
`landmarks-and-towns.md` "Sealed landmarks".

| Town | Building | Decision |
|---|---|---|
| Sapporo | the arcade's south row, `tanukikoji-south-row-a` / `-b` (seven, on row 40) | shut, `BACK_WALL`: the backs of the next street's shops, whose fronts are Susukino's and open; the strip under them (row 43) cannot be walked to |
| Asahikawa | `zoo-ticket-booth` (34,23), beside the Asahiyama Zoo gate | shut: a ticket window with the clerk drawn in it, no door; a bump is her line (`zoo-ticket-clerk`, #540) |
| Market (Asakusa) | the two Nakamise stall halls either side of the temple approach, laid from `shrine-walls` tiles | opened: `nakamise-door` at (22,37) and (33,37), `interior='nakamise'`, into `ShopMarket_22_37` / `ShopMarket_33_37` (`landmarks-and-towns.md` "Shop floors") |
| Sendai, Karuizawa, Kanazawa, Toyama, Tokyo, Park, Palace, Shinjuku | none beyond landmarks | nothing to do |

Left out as not buildings: gateways walked through (Market's temple gate and its two wings, the Tanukikoji,
ramen-alley and Nagamachi gates, Kanazawa's Ishikawa gate, the Asahiyama Zoo gate); stalls and counters that
answer a bump (Sapporo's festival tents and ramen counters, Karuizawa's corn stall); shrine furniture two cells
wide (Tokyo's wayside shrine behind the blue torii, Park's bell house); Toyama's tram shelter (walked under) and
Asahikawa's fishing tent (on the ice); statues, sculptures, the ferry, the rice racks, the lookout. The rule for
the next one: a building gets a door sprite and an `interior` row; something that is not one gets
`shut='no door drawn: ...'` only if a player could mistake it for one, and a test holds the reason to the
world (`shopfronts.test.js`, #479).

**Adding a building:**

1. A front that opens into a shop floor: its `roomgen.SHOP_DOORS` and `SHOP_TYPES` rows, a layout in
   `SHOP_LAYOUTS` (or a builder in `SHOP_BUILDERS`) under a new key, and `FRONTS[family] = dict(interior='<key>')`.
   A front of a kind that already has its own floor takes that key instead (a ramen shop: `ramenya`, #524).
   Never `generic`: that is the plain `SHOP` floor of the five fronts that have it today, and the test holds the
   list (#448). If its layout has a `clerk` cell, also a `SHOP_CLERKS` row in `generate_houses.py` (#466), and a `server` cell a
   `SHOP_SERVERS` row (#540): a till inside a room is tended by somebody (`tools/tests/extras.test.js`).
2. A front that stays shut: `dict(shut='<reason>')`. A lasting reason says what the building is (a sign
   tower, no door drawn); one waiting for its interior starts `no interior yet` and names the issue. `LANDMARK`
   is the waiting reason for a landmark (#436).
3. A building opened by a generator of its own (an `OWNED_DOORS` row) or by its town (a konbini, a station
   front): no row.
4. When a shut front is opened, its `shut` row is replaced in the same change (failure 3 otherwise).
5. A landmark is a front like any other. It opens by item 1 (for a room that sells nothing, a `SHOP_BUILDERS`
   builder that sets no `shopMenu`; its `SHOP_TYPES` list is then unused; the builder is called
   `(name, host, front, family, key)` and may return a third value, `{key: room}`, the rooms up from it) or by a generator of its own (item
   3, and its `FRONTS` row is taken out). Either way its row leaves the "Sealed landmarks" table of
   `landmarks-and-towns.md` in the same change.
6. A copy of an opened front that `generate_houses.py` prints as `skipped` (nobody can stand in front of its
   door) gets a `SEALED` row, and a test that holds its reason to the world (`gassho-farmhouse.test.js`, #517).

## check_distinct.py: is each city still its own?

`python3 tools/check_distinct.py` prints, per city (a stitched city's districts as one; stations and
interiors left out), the measure from the city audit (issues #210, #219), over the tiles of its rooms' layers
and the cars on their `tramways`:

| Number | What it is | Target |
|---|---|---|
| `buildings` | the highest Jaccard overlap (shared / all of the pair) of its building sprites with any other city's, and which city | 0.25 or less |
| `sprites` | the same over every sprite, ground and shared kit included | 0.40 or less |
| `own` | the share of its building and scenery sprites (no ground, no shared kit) used in no other city | a third or more |

A sprite is a tile family (`grass-autotile_edge-n` -> `grass-autotile`, `torii-red-top` + `-feet` ->
`torii-red`, `building-roof-blue` -> `house-blue`); the shared kit (7-Eleven, vending machines, roads,
crossings, traffic lights, track) counts neither for nor against a city.

- **A car that runs a street counts as the tile it was** (issue #264). A room's `tramways` sprites (Toyama's
  tram, San Franbourne's cable car and tram: `ambient-traffic.md`) are drawn by `AmbientTrams` and are on no
  layer, and they are the city's art all the same: `sprite_sets` adds them. When #245 took the three parked
  cars off the maps and put them on their rails, the measure stopped seeing them, and Hokuriku and San
  Franbourne (and Asahikawa and Sendai, whose worst pair is Hokuriku) read as worse than the baseline with no
  art lost. Art that moves off the layers some other way needs the same: count it there, do not `--update`.
- **It does not fail on the targets.** Today Tokyo, Sapporo and San Franbourne pass them; the others miss by
  design until each is rebuilt (issue #219). It exits 1 only when a city is **worse than the baseline**, `tools/distinct_baseline.json`:
  a higher overlap or a lower own share than recorded. A city that is not in the baseline (a new town) is
  printed against the targets and does not fail.
- **The baseline** (28 Nov 2026, buildings / sprites / own; Kansai, Fukuoka, Sapporo and Tokyo re-recorded by #398): Tokyo 0.17 / 0.31 / 60% (was 0.18 / 0.33 / 54% (0.15 / 0.32 / 56% before Shinjuku, issue #94: its nine towers are the city kit's, which Osaka and Fukuoka use too, and the street of high-rises was the point; Fukuoka, whose towers are the same kit, reads Tokyo as its most-alike town at 0.18 where it was 0.17 / Hokuriku; both entries were re-recorded after it with `--update`, nothing else moved; later gains, passing and not recorded, were recorded by #398), Hokuriku 0.27 / 0.54 / 40%,
  Sendai 0.23 / 0.54 / 29%, Fukuoka 0.17 / 0.37 / 26% (was 0.18 / 0.39), Hokkaido 0.01 / 0.14 / 94% (recorded by #444, which stitched Sapporo and Asahikawa into one city and dropped their rows; 93% until Route 12 was laid between them: Sapporo was 0.02 / 0.17 / 81% (buildings 0.04 before #398's re-record; after stages 1-3 of its rebuild; it was 0.50 / 0.49 / 12%) and Asahikawa 0.00 / 0.11 / 87%; Kansai moved by a thousandth with it, 0.059 / 0.246 / 72%), Kansai 0.06 / 0.25 / 72% (recorded by #398; it was 0.12 / 0.41 / 27%: Osaka and Himeji as one city, issue #255; Osaka alone was 0.18 / 0.44 / 17%; with Okayama, issue #267, it measures 0.11 / 0.38 / 37% and passes all three targets - a gain, not recorded: the baseline was not re-run; with Nara, issue #268, 0.11 / 0.35 / 45%, passing, not recorded either - Nara's torii is its own drawing because the kit's `torii-red` beside `shrine-red` measured Kansai's building overlap at 0.14, worse than the baseline; with Lake Biwa, issue #380, 0.10 / 0.33 / 51%, passing, not recorded - its own `biwa-` art counts as Kansai's, the paddy aside (`biwa-(?!paddy)` in `LANDMARK_ART`), and `kansai.test.js` runs the check and fails if Kansai's line says `WORSE`; with Osaka's own fronts, issue #397, 0.06 / 0.25 / 72%, passing, not recorded - the `osaka-` building prefixes are in `LANDMARK_ART`, its props are not; recorded by #398, whose shop rooms are interiors and change no town's numbers),
  (Asahikawa, rebuilt from its own art, #219 stage B, was 0.27 / 0.20 / 10% before it; Fukuoka, Hokuriku and Sendai, whose most-alike town it was, fell on buildings with no map of theirs changing), San Franbourne 0.13 / 0.32 / 69%. `--update` records today's numbers: do it when a rebuild made a city better or
  a new town landed, and say so in the commit. Never to hide a city getting worse.
- The 28 Nov baseline records only gains since the 27 Nov one (issue #264; no number is worse): Osaka was
  0.20 / 0.45 / 11% before its Devhouse (`devhouse-osaka`) and the wheel's boarding platform (`wheel-boarding`)
  stood on Dotonbori, which also took a little off the overlaps of Fukuoka, Sapporo and San Franbourne, each
  most like Osaka by one measure or the other; Tokyo (0.16 / 0.32 / 55%) gained its Devhouse and the corners of its east road.
- Every town is judged: the made-up towns (Machi, Inaka, Yukimura), which were compared against and not judged,
  are deleted (issue #68). Several cities' worst pair was one of them, which is why the building overlaps of
  Asahikawa, Osaka, Sapporo, Fukuoka and Tokyo fell in the 27 Nov baseline with no map of theirs changing.
- A new town's own landmark art counts as building sprites once its sprite prefix is in `LANDMARK_ART`.
- A town that becomes a district of a stitched city is measured as that city from then on: the baseline's
  key changes with it (`Osaka` became `Kansai`; `Sapporo` and `Asahikawa` became `Hokkaido`), which only `--update` writes.
- It is not one of the five gates: run it after a town's map or generator changes. Unit test: `test_distinct`
  in `tools/test_blog_to_npc.py`.

## Generated rooms

- **Generated rooms stay regenerable** (issue #107): a room generator re-run on an unchanged world leaves
  `config.json` byte-identical, and `python3 tools/check_generators.py` fails when one would not. That
  holds for `generate_osaka`, `_sapporo`, `_asahikawa`, `_sendai`, `_fukuoka`,
  `_kanazawa`, `_shirakawago`, `_toyama`, `_airports`, `_sanfranbourne`, `_konbinis`,
  `_discount_stores`, `_stations`, `_izakaya` (the Izakaya interior plus its street door,
  lantern pair and two pinned ad boards in Market, see Shop, Food and Drink), `_houses` (every house
  interior and its door, see House interiors) and `_shrines` (the worship halls and the doors into
  them, see "Shrine worship halls" in `landmarks-and-towns.md`) and `_devhouses` (the nineteen floors of
  the six Devhouses, their stairs and their street doors in Park, Osaka, Sendai, Shinjuku, Kanazawa and
  Fukuoka, issues #69 and #552, see "The Devhouses" there) and `_coco` (CoCo Ichibanya's room in Osaka and its door, issue #376), each run on its own. (The four that take
  town names - `_houses`, `_shrines`, `_konbinis`, `_discount_stores` - read their command line through
  `roomgen.cli`: `--help` / `-h` prints the tool's docstring and an unknown option is an error, exit 2,
  both before the config is loaded, so neither is taken for "no town named" and run for real, issue
  #220. The town generators take no arguments and ignore any.) What keeps a re-run a no-op:
  - a town generator ends with `b.finish()` (`roomgen.Builder`), which runs the picket-fence and
    solid-track passes itself — `fix_fences.py` / `seal_tracks.py` are the same code
    (`roomgen.picket_fences` / `roomgen.seal_tracks`) for a room named on the command line, and are no
    longer a step to remember after a town generator;
  - it keeps what it does not own from the room as it stands: NPCs (the blog pipeline's states), a room's
    ad `signage`, and a 7-Eleven door wired by `generate_konbinis.py` (`roomgen.kept_door`; with none to
    keep, on a first build, the door is sealed until `generate_konbinis.py <Host>` runs). Doors are listed in
    the order the room already has them (`roomgen.kept_order`; the shop generators replace their door in
    place), so a first build followed by the shop generators also passes the check. House doors and
    shrine-hall doors are the one thing a town generator keeps without knowing it: `roomgen.save_config`
    puts them back (`keep_house_doors`, which keeps the door of every kind of interior in
    `roomgen.OWNED_DOORS`; issues #208 and #212, see House interiors and Shrine worship halls).
  So a generated room may be changed either way — edit the generator and re-run it, or make a surgical
  edit (`/adjust-game`, `stamp_prefab.py`) **and mirror it in the generator** — and the check tells you if
  the two have come apart. Never leave it failing: a generator that has drifted silently drops the hand
  edit the next time someone runs it. (That is what had happened to the generator of Machi, a town since deleted: it wiped the blog
  NPCs, the signage and the stitched city's gate colliders, and resurrected the legacy `Konbini` room.)
  Ported rooms (Tokyo, Market, Park, Palace) have no generator; their map is the source of truth. A generator
  may still own a few cells of one, and re-makes that edit every run: `generate_palace.py` its doors in Tokyo,
  `generate_shinjuku.py` the seam transporters of Tokyo (five: its west gate cells `(0, 41..42)` and the palace
  crossing's `(29..31, 45)`), Park and Palace that `tools/tokyo.py` lists (issues #505-#507;
  `generate_karuizawa.py` wrote those cells until then, and now writes nothing outside Karuizawa).
- `tools/generate_stations.py` keeps an existing station room's NPCs (the blog pipeline parks dated NPC
  states there), and `tools/seal_tracks.py` takes room names; a track cell with a road under it (Palace's level
  crossing) is left open.

### Interior building blocks

A new interior is a short script that puts shared blocks together and adds only its own art and layout
(issue #224). Three layers, the lowest first:

1. **Primitives on `roomgen.Builder`** (room coordinates; towns use them too): `solid(x, y, w, h)`, a collider
   over a rect; `place(layer, x, y, key, solid)`, a sprite and a collider on each listed offset
   (`rg.block(w, h, y0)` makes the offsets); `prop(key, x, y, w, h)`, a sprite on its top-left cell with a
   `w`x`h` footprint, always given (`*rg.sprite_cells(key)` is the sprite's own size, rounded);
   `stand(key, x, foot, w, h)`, a piece `h` rows tall of which only the `foot` row is solid, so it is walked
   behind; `railing_row(y, taken)`, the tube railing in every gap of a row (stations, airports). Beside them
   `rg.png_size`, `rg.register_metadata(cfg, keys)` and `rg.find_sprites(room, keys)` (every tile of a room
   with one of those keys, in the `(y, x)` order a town's buildings are numbered in). One meaning per name: a
   generator defines no `solid`, `prop` or `stand` of its own, and the only local `place` is a town
   generator's one line that adds `_0_0`.
2. **The door in the host room**, in `roomgen.py` beside the kept-door rules: `rg.open_door(host_room, cell,
   target, arrive)` takes the doorway's collider off and pins a hidden transporter onto it; `rg.pin(items,
   item)` is the rule under it (replace the entry on that cell where it sits, delete later ones, append only
   a new one, so a re-run moves nothing); `rg.shut_door(host_room, cell, prefix)` takes the transporter
   into a `<prefix>...` room off the cell, and seals the cell only where a doorway of that kind
   (`OWNED_DOORS`) still stands on it and no other door is left there, so the cell of a building that is
   gone stays as the town left it. **When a building goes** (issue #243): a generator that keys its rooms
   per town ends its run with `rg.drop_stale(cfg, host, prefix, opened, stale)`, which shuts every door of
   that prefix on a cell the run did not open (`opened`), deletes the rooms in `stale` (the ones of that host
   the run did not build: the building's own room where rooms are keyed by their door cell, konbinis,
   discount stores and worship halls, issue #531; the highest numbers for a `find_houses` kind, whose rooms
   are still renumbered) and returns the `shut` /
   `removed` lines to print, a room's NPCs named if it had any. `rg.save_config` then deletes
   `tiled/<key>.tmj` of every room that was loaded and is not saved (`deleted  tiled/...`). It never deletes
   through a symlinked `tiled/` (a test's scratch copy linking the committed maps): the map is printed as
   `kept` instead. Nothing is deleted on a `--dry-run`, which does not save.
3. **The shell, `tools/interiors.py`**: `Interior(fw, fh)` is a room of void with a `fw`x`fh` floor, and every
   call on it is in **floor coordinates** (`(0, 0)` the floor's top-left cell, row `-1` the wall above it, row
   `fh` the row below it). A generator calls, in this order: `floor(key_of)`; `back_wall(pieces, depth)`,
   `side_walls(west, east, above)`, `front_wall(key, gap, thresholds)` if it has them (the two wall tops are
   Floor tiles in place of the void, or with `layer='Over Floor'` art laid over it, as a 7-Eleven's); `prop` /
   `stand` / `place` / `put` for its furniture (the Builder's calls, moved to the floor; `put` takes whole
   palette keys, so a piece-name mapper stays in the generator); `edge(key, fx, fy)`, a wall on the south edge
   of a floor cell (#558: a sprite whose metadata says `edge: 's'`, put on `Non-Collidables`; `it.edges` holds
   the room cells, and `room()`'s reach check, `interiors.reachable(walk, starts, edges)`, steps across none of
   them); `doorway(fx, host, front)`, which adds the
   exit cells and returns where you arrive from the street; and `room(name, **flags)`, which lists the exits
   in the order `doorway` was called, draws the boundary round `walk` (`interiors.outline`) and fails if a
   floor cell cannot be reached from the exits (a cell closed on purpose goes in `pockets=`). The room is at
   least 20x15 and a small floor is centred in it; `ox`, `oy`, `w`, `h` place it by hand. `it.walk` (room
   cells) is the generator's to add to: a genkan, the arcade's corridors, the storeys and stairs over a
   pagoda's ground floor. `back_wall(..., view=True)` puts the wall inside the boundary too (`it.view`,
   solid cells nobody walks): a phone's camera holds a room no taller than its view to the boundary, so
   round the floor alone it cuts a tall back wall off the top of the screen (the 7-Elevens). With the wall
   inside it a room of 8 rows or more is taller than a landscape phone's view: the camera then follows you
   and stops at the door (#481), so the wall shows whole only from floor you can walk to near it. Also there:
   `interiors.named(cfg, label, host, n)` for "Label · Town 2" and `interiors.seed_of(text)`.

The whole of a new interior but its art and its `OWNED_DOORS` row (`tools/tests/generator-blocks.test.js`
builds exactly this block, without the save, so it cannot rot):

```python
import roomgen as rg
from interiors import Interior

cfg = rg.load_config()
HOST, DOOR, KEY = 'Market', (7, 37), 'TeaRoomMarket1'          # an example, not a room to add
it = Interior(10, 6)                                           # a 10x6 floor, centred in a 20x15 room
it.floor(lambda fx, fy: 'office-warm-autotile_center')
it.back_wall([(fx, 'office-wall-white_0_0', 1) for fx in range(10)], depth=1)
it.prop('office-counter2_0_0', 6, 0, *rg.sprite_cells('office-counter2_0_0'))
inside = it.doorway(4, HOST, (DOOR[0], DOOR[1] + 1), mat='office-warm-autotile_center')
cfg['rooms'][KEY] = it.room('Tea Room', npcs=cfg['rooms'].get(KEY, {}).get('npcs', []),
                            shopEnabled=False, tearoom={'host': HOST, 'door': list(DOOR)})
rg.open_door(cfg['rooms'][HOST], DOOR, KEY, inside[0])
rg.save_config(cfg)
```

What a new interior has to decide beyond that:

- **Who keeps its door through a town rebuild**: a row in `roomgen.OWNED_DOORS` and a `{host, door}` marker on
  the room (the `tearoom=` above), or `roomgen.kept_door` in the town's own generator.
- **What happens when its building is removed**: if it keys its rooms per town, it calls
  `rg.drop_stale` before it saves (above): the room that goes is the building's own (a `find_houses` kind
  still renumbers the rest), and a run with no argument also visits a host that a marker
  names and no door is wired in any more (`generate_shrines.wired_hosts`), so the town that lost its only
  one is cleaned up too. `tools/tests/stale-interiors.test.js` has a case per generator: add one.
- **`shopEnabled=False`, unless it is a store.** `interior: true` alone makes every counter a konbini's
  (`Interactions.js`, `Energy.isStore`). `room()` sets `interior` and nothing else.
- `lanternLight` / `shopMenu` if it wants them, and a rule in `Shop.VENUES` / `Interactions.js` for anything a
  bump should open. `daylight` for a room that is all window (Fukuoka Tower's deck): it is graded by the hour
  as the street is (`DayNight.gradeFor`). `neonLight` for a room lit by its own signs (the Don Quijote stores):
  the same light at every hour, its glow spots always on.
- **Who draws the mat**: a `front_wall` threshold, or `doorway(mat=<Floor key>)` (or `mat=key_of`, as
  `floor` takes, where the cells differ). `doorway` draws nothing otherwise, and an exit cell left on the
  void is invisible.
- Its generator goes in `check_generators.GENERATORS`. Every file listed there is read by
  `generator-blocks.test.js`, which fails on a hand-wired door, a PNG header read, or a local `outline`,
  `stand` or void fill.

Changing a block changes every generator on it: `check_generators.py` proves the committed rooms, not the
rooms the next town will ask for (a konbini's plan is dealt from its door). Before changing `Interior` or a
primitive, build rooms from made-up inputs with the old code (`build_interior` of the konbinis, discount
stores, houses and shrines takes any door or seed), keep their digests, and compare after.

## Painted terrain (`terrain.py`)

A ground that has a family of pieces (`<name>-autotile`: paths, gravel, pavings, snow, water) is **painted**,
not placed: a generator says which cells are the terrain and never names a piece.

```python
b.paint('dirt-snow', cells)                       # any shape: one cell wide, a spur, a lone cell
b.paint('gravel-snow', cells, joined=[(W, y) ...])   # it runs on over the east seam: no rim there
b.paint('ice-pond', cells, ford=bridge_cells)     # water is solid, but for the cells a deck lies over
```

- **The rule** is `terrain.pieces(cells, joined)`: a cell's piece names the sides on which its neighbour is not
  the terrain, and its inner corners. Forty-seven roles, every way a cell can sit among its eight neighbours:
  `center`, the four `edge-*` and the four outer `corner-*` (the nine every family draws); `strip-h` /
  `strip-v` (open on two opposite sides), `end-n|e|s|w` (open on three: the rounded end, named for the way it
  faces) and `single`; and any of the first nine with an **inner corner**, where the two sides that meet are
  terrain and the cell diagonally across is not (the angle of an L, the mouth of a side path): `inner-nw`,
  `inner-nw-se`, `edge-n-inner-sw`, `corner-nw-inner-se`.
- **`joined`** cells are not the terrain but it runs on into them with no rim: the next district over a seam
  (cells outside the room), a road it meets square, another ground at the same level. List the diagonal
  ones too where a corner would otherwise get a notch.
- **Every family is classed** in `tools/terrain.py`, and a test fails on one that is not. `THIN`: its nine
  pieces compose, the other thirty-eight are drawn, any shape can be painted (thirty families; each was
  looked at in a shape that uses every role). `CHUNKY`: the two pond families, whose rock rim is larger than
  a quarter of a tile: an end or a lone cell comes out as rubble, so water is painted two cells wide or more
  (a thinner shape is an error that names the cell) and has the thirty-one pieces with an inner corner and
  no strip or end. `FILL`: not a terrain with an edge (the three office floors, one tile each; flowering
  grass, four corners that make one patch).
- **The thirty-eight pieces nobody draws** are composed by `tools/make_terrain_tiles.py` (Pillow; in
  `check_generators.py`), a 32px quarter at a time (`terrain.quadrants`), and no pixel is drawn or mixed:
  each is a pixel of one of the family's nine pieces at the same place. A quarter with one or two open
  sides is the same quarter of the drawn piece with that rim. An **inner corner** is the two edges that
  meet there, mitred on the diagonal out of the corner, so the rim of the cell above runs on down this
  cell's side, the one beside runs along its top, and they turn the corner round a little notch of open
  ground. A rock rim is not mitred (it cuts the rocks into shards): the side bank runs on into the quarter,
  whole rocks, to the gap between two of them. A family whose art is drawn ahead of its town and not
  registered in `config.json` yet is skipped until it is. Before adding a family to `THIN`, look at its
  pieces in a shape that uses them all.
- **Roads** are painted as `'road'` and have pieces of their own (`terrain.road_pieces`): a kerb along each
  open side, a mitred corner where two kerbs meet (a bend, or the cap of a road that ends), a lane line down
  the middle where the road is exactly three cells across, and bare asphalt in the box where two cross. At a
  T the far side keeps its kerb. A road that runs on (under a hedge, into the next district, onto a tram
  street, under a join) lists those cells as `joined` and gets no cap. One cell wide is an error. The tram
  street's rails and the `road-path-snow` join are not road: they are laid by name.
- **Pieces are laid at `Builder.finish()`**, in the order the terrains were first painted; call
  `b.lay_painted()` earlier when something placed afterwards must see them (a wood that is never planted on
  ice). Painting the same terrain twice adds to it.
- **Painted so far**: the three Hokkaido rooms' gravel, paths, ice and roads. Their output is what the
  hand-placed code laid, cell for cell, but for Route 12's one-cell track to its pond, the far kerb of
  Sapporo's two T junctions (six cells that were bare) and the notch at every concave corner.
  `Builder.autotile` is the same rule laid at once: it gives every other generated town its notches too
  (58 cells in eleven towns), and still lays `center` for a strip or an end, so nothing else of theirs
  moved. The ported Tokyo rooms have no generator and keep their old corners until they are repainted.
  The other generators' own overrides (seam
  ends, the water-bank pickers, `hroad` / `vroad` helpers, `square_junctions.py`) are still there and move
  over one town at a time, with the town's own tests. Two grounds meeting is `joined` (no rim between them);
  one ground drawn over another exists only where it was drawn (`dirt-snow`, `gravel-snow`, the road join).
- **In the Studio** the same rule is `studio/terrain.js` and the **Terrain** tool paints with it (see
  `tools-play-test-studio.md`). `tools/tests/terrain.test.js` holds the rule, the two implementations to
  each other, the composed pieces, the classes, the painted rooms and the brush.

## The world map

- **The world map shows the stitched city** (issue #146): after the rooms are drawn, `tools/make_worldmap.py`
  renders each config `cities` entry with `node tools/play.js render <City>` — the room the game plays,
  woodland and seam patches included — and pastes it over the city's bounding box. **The train-only towns
  stand clear of that box in `devhouse.world`** (issue #174: Osaka used to sit inside the box and showed as a clearing in Tokyo's woods). The tool
  warns if a town is ever placed back inside (it is still redrawn on top), and `tools/test_game.js` fails.
  **The world file is laid out like Japan** (issue #68, north up; compass order, not true distance): Asahikawa
  east of Sapporo against its edge (one stitched city, issue #444), both north of the Tokyo city, Osaka west-south-west of Tokyo, and no two detached
  maps overlapping — `tools/tests/map-data.test.js` holds it (Fukuoka, far south-west of Osaka: `fukuoka.test.js`). A new town goes at its compass position; moving
  a detached town changes nothing but the Map (`cities` offsets are the stitched districts' only).
  Widening the world costs nothing on the Map screen while it stays wider than about 1.47:1 - the
  overlay is height-limited. `world-map.json` keeps the same contract (one rect per room). **The game's Map overlay no longer shows
  this picture** (issue #211: it is a map of Japan, below); the studio's world layout, `CityStitcher`'s boot check,
  `TrainTravel.dirTo` and the map-data tests still read it. Regenerate
  `assets/map` with the tool whenever a district, `cities.<City>.backdrop` or `patch` changes.
- **A stale world map fails `check_generators.py`** (issue #270): `make_worldmap` is the last of its
  `ART_TOOLS`, run as `make_worldmap.py --pil` in the scratch copy (which has `src/`, for `play.js`, and a copy
  of `devhouse.world` beside it), and the picture is compared by its pixels like any other PNG, `world-map.json`
  byte for byte. `DRIFT make_worldmap.py` means an outside changed (a map, a sprite on one, `devhouse.world`, a
  city's `backdrop` or `patch`) and the map was not rebuilt, or a merge took one side's `world-map.png`: unlike
  the other tools, the fix is to run **`python3 tools/make_worldmap.py --pil`** and commit `assets/map` (fix
  whatever else drifts first: the map shows it). **The committed map is the `--pil` one.** The check forces
  `--pil` (`ARGS`) because `tmxrasterizer` draws another picture, so a map made without the flag on a machine
  that has Tiled fails the check; the tool says so when it uses `tmxrasterizer`. It needs `node` and Pillow
  (`skip` without Pillow), and eight seconds. Should the map ever be hand-made art (`"custom": true`), the tool
  refuses to run and the check fails: take `make_worldmap` out of `ART_TOOLS` then (a unit test says so too).
- **The Map overlay's picture of Japan** (issue #211): `tools/make_japan_map.py` (Pillow, in `ART_TOOLS`;
  `assets/map` is one of `check_generators`' compared `OUTPUTS`) draws `assets/map/japan.png` from
  hand-authored coastlines in the tool (`ISLANDS`: Hokkaido, Honshu, Shikoku, Kyushu and ten small islands,
  as simplified lon / lat polygons — nothing is downloaded): sea with shallows, an ink coast, lowland / hill /
  mountain greens from the distance inland plus hash noise, a little snow on the highest ground, in the
  beach and grass tiles' colours. `assets/map/japan.json` is the contract `Places.project` reads —
  `lon0`, `lat0` (the NORTH edge), `pxPerLon`, `pxPerLat` (equirectangular, squeezed east-west by
  cos 38°), and the `islands` outlines, which `japan-map.test.js` uses to hold every town's `geo` on
  land. Change a coastline or the bounds there and re-run it; the dots follow the json. `--preview out.png`
  writes a 3x picture and nothing else.
- **World map without Tiled**: `tools/make_worldmap.py` uses `tmxrasterizer` when Tiled is installed and
  otherwise (or with `--pil`, which is how the committed map is made) draws the rooms itself via `node tools/play.js render`, which is also the
  "look at the render" step for a new room: `node tools/play.js render <Room> out.png [--scale .5] [--colliders]`.

## House look: GuttyKreum

The look every generated sprite is drawn in, so that it sits beside the purchased GuttyKreum art it hangs on
(issue #279, the pilot of #278: the ad pool; #280 to #284 redraw the rest). Every number here was measured
from the 11 sheets in `../art-source/GuttyKreum`. **Compare a redraw against the sheets, on a contact sheet
(`python3 tools/house_look.py --sheet OUT.png [--scale N] PNG...`), not from memory**; keep a crop of the
sheets outside the repository and outside anything published (the packs may not be redistributed).

- **Grid**: draw at half size, 32px a cell, and double (`Image.NEAREST`). Never mix pixel sizes in one sprite.
- **Palette**: only colours of the sheets (516 between them; 55 to 189 a sheet), taken as ramps of 4 to 6
  tones (`house_look.RAMPS`). A shadow is not the base mixed with black: it moves in hue toward red-brown,
  indigo or navy (gold `c6a663` h41 -> `86624f` h21; green `6c8e7f` h154 -> `506b6b` h180; blue `5a86de`
  h220 -> `172459` h228), and a highlight toward cream, pink or cyan (red `d16b56` -> `ffe2e0`; blue ->
  `bbe9ff` h199). The darkest tones are `2a2636`, `2c2d51`, `0a1627`; pure black is not used.
- **Outline**: the silhouette is 1px of ink, `0a1627` (or `080d16`): 100% of UrbanAccessories' silhouette
  pixels, 81 to 90% of `GK_JC_B` and `GK_DB_B`'s (the rest, and half of `GK_DB_F`'s, is `2a2636`). Never
  black. Lines inside the silhouette take the darkest tone of the family they cross (`8a3a22` in red,
  `172459` in blue, `2c2d51` in glass, browns in wood), ink only between two families (`line_art`'s rule 6).
- **Light**: from the upper left. Top and left edges take the `hi` tone, bottom and right the `lo`; a lip
  casts one row of shadow on what is under it.
- **Colours per sprite**: 8 to 16 for a sprite of one or two cells (the sheets' signs use 10 to 12), up to
  24 for a larger one (the sheets' objects: median 17, quartiles 12 and 25). Two or three ramps and ink.
- **Flat areas**: a face is never one colour from edge to edge, and no colour covers half a sprite. Either
  texture it with alternating rows of two neighbouring tones (scanlines, courses, planks), or shade it: a
  lighter row along the lit edge and a darker part on the far side, joined by a single dithered row. Dither
  is an edge, never a gradient (at most 1.6% of a sheet's 2x2 blocks are checkered).
- **Text**: PixelMplus12 at 12px, 1-bit, one pixel thick, lighter than its ground with a (+1, +1) shadow in
  the ground's `line` tone, or darker with none.

`tools/house_look.py` holds the helpers, and is a leaf: it imports only the standard library and Pillow, so
any generator can import it (it must not import `line_art` or a generator, which would make a cycle). A
material is `line_art`'s `(base, hi, lo, line)` tuple (`material(ramp, i)`: tones i, i+1, i-1, i-2), so
`line_art.paint` takes it as it is. `canvas`, `double`, `fill`; `outline` (ink on the clear pixels
4-adjacent to drawn ones, the rule of `generate_hokkaido.outline`); `bevel` (light from the upper left);
`scanlines`; `shade` (a painted face: a lit top row, the lowest third darker, one dithered row between);
`pixmap` (a hand-set picture, one character a pixel) and `stamp`; `text` / `text_size` (PixelMplus12,
horizontal or vertical, ー upright and small kana in the upper right when vertical); `sheet`. Rectangles,
pixel access and 1-bit text only, so every Pillow paints the same pixels. `tools/tests/house-look.test.js`
holds the ramps to the sheets and the ad pool to the recipe. `generate_hokkaido.py` draws the Clock Tower,
the TV Tower, the bridge and the ramen banner by the recipe too (#355; `tools/tests/hokkaido-art.test.js`).

A sign board (`generate_ads.py`), as the sheets' own boards are built: an ink outline with the corner pixels
clear; a steel housing, its lip `dae2e4` lightest, the bottom and right darkest, and the lip's one-row
shadow on the face; a lit face in scanlines or a painted one shaded, the text on it, the sub on a band along
the bottom.

### Names on signs

The owner's rule (#442, #529): *if the building, landmark or brand is a direct copy of an existing thing,
use the real name. If it is a generic made-up brand for a generic product, made-up is fine, unless a better,
real product can fill in* (a beer is better a known one). So:

- A sign that stands in for a famous real one reads the real name, and shows the real mascot where the
  original has one. It is lettered in the tool's own font (PixelMplus12 through `house_look.text`, or the
  tool's 5x7 capitals) in the colours the sprite already has; a mascot is drawn by hand in the tool's
  helpers. Nothing is imported or traced. The sprite key keeps its old word (`don-takote-*`,
  `osaka-oni-kushikatsu`, `osaka-lucky-idol`), because `tilePalette` is positional and the maps use it.
- A generic shop keeps a generic word (RAMEN, BAR, BOOKS, SAKE, MALT BAR, 牛タン ...), and a made-up name
  that copies no one place stays made up (THE OLD OAK, NANIWA DINER, NANIWA MARU, BAR TAKO).
- The ad pool (`generate_ads.py`) is generic trades in generic words, with real names where a board names a
  chain or a drink. Konbini names stay off it: they mark the stores you can enter.

Real names in the art today: 7-Eleven, Family Mart, MOS Burger, CoCo Ichibanya, Don Quijote (#442), Nikka
(the Susukino board, #485; the Sendai kiln and still house), and from #529: ASAHIYAMA ZOO (Asahikawa's
gate); かに道楽, 大阪王将, 金龍ラーメン, 串かつ だるま and its scowling chef, Billiken (ビリケン), HITACHI on
Tsutenkaku's band and HEP FIVE on the wheel mall (Osaka); ラーメン横丁 (Susukino's ramen gate); 箔一
(Kanazawa's gold-leaf shop); クリスロード (Sendai's arcade gate); STARBUCKS (Dazaifu's lattice cafe); and on
the ad boards アサヒ, カラオケ館, ヤマダ電機, 餃子の王将, ストロング ゼロ and ニッカ. Still a stand-in on purpose:
`osaka-sprinter-billboard` (a hurdler where the Glico runner goes), on no map; redraw it as the Glico board
when it is placed. `tools/tests/real-names.test.js` holds the words in the tools.

The sales floor of every Don Quijote (`generate_discount_art.py`, issues #373 and #430) is drawn with these
helpers only: a floor tile, six gondola cells and a rack two cells tall, a pallet, a bargain wagon, a checkout,
baskets, a patrol lamp and two hanging banners, each object 8 to 16 colours with none over half of it and an
ink outline; two wall posters (8 to 24 colours) and a floor sticker (3 to 8, flat: no outline). `tools/tests/don-takote.test.js` holds them to the
sheets' colours and the recipe.

Ground and recoloured pack tiles (`make_snow_tiles.py`, #357): an exact swap of pack colours to sheet
colours, not a luminance ramp and no noise. Each listed colour of the source tile becomes one tone, mostly of
the `snow` ramp (`a0bbc2 bfd2db d1e2eb ecfaff fafcfd`; the ground is `ecfaff`, the ice `bcd3de`, a tree's
shadow `949bb2`); every other colour stays the pack's own pixel, so the texture, the ink, the pond's rocks,
the indigo shadows and the trunk are kept as drawn. A centre is flat where the pack's is flat (the grass and
pond centres are one colour each). The shrubs, which a swap would leave a white disc, get a lit cap with a
shaded crescent on the lower right and one dithered band between. `generate_hokkaido.SNOW_FRINGE` swaps the
dirt and gravel fringes to the same tones, its lightest the ground's, and `generate_sapporo_art.py` and
`generate_asahikawa_art.py` build on `snow-autotile_center`, so after a change run `make_snow_tiles.py`,
`generate_hokkaido.py`, `generate_sapporo_art.py`, `generate_asahikawa_art.py` and `make_worldmap.py --pil`,
in that order. `tools/tests/snow-tiles.test.js` holds the tiles to this.

Kanazawa's ten building fronts in `tools/generate_kanazawa_art.py` (the three `chaya-front`s, the gold-leaf
shop, the phonograph museum, Katamachi's four bars and the samurai house; #307, part of #290) are drawn by it
and held to it by `tools/tests/kanazawa-art.test.js`. The castle's gate, turret, storehouse and five wall
pieces and the Tsuzumi-mon (#385, part of #312) are drawn the same way, their roofs hipped and seen from
above in the pack's tile, and held by the same test file. Kenrokuen's lanterns, pines, tea house, bridge, moss
and path tiles (#386) are drawn the same way; the ground tiles and the bridge are flat, and `2a3151` at alpha 90
is their only translucent colour. The station dome and bus stop, Teramachi's stair, gate and hall and the
Chaya lane's nine tiles (#387) are drawn the same way: the gate and hall under hipped roofs seen from above,
the dome's glass dark under a slanted glare; the stair and the lane tiles are flat. The samurai gate, the Nagamachi
canal's two banks and Katamachi's andon post (#434) are drawn the same way: the gate under a hipped roof of
the pack's kawara seen from above, the andon unlit, the banks flat ground tiles.
The seven Nagamachi wall pieces (`nagamachi-wall`, `-bare`, `-corner-e`, `-corner-w`, `-v`, `-end`, `-gate`;
#300) are the castle wall's skeleton in another dress: one function, `_wall_piece`, draws the five kinds of
both walls from a roof palette and three painters, the castle's lead, plaster, namako and stone, Nagamachi's
cedar shingle (`G_SHINGLE`), ochre rammed earth, komo mats a shade paler than it and river stones. The wicket
gate is drawn on its own. They are held to the recipe and to their joins by the same test file.

Two drawn pieces that are not in a town's art tool (#300): the Izakaya stool (`izakaya-stool_0_0`, drawn by
`extract_street.stool()`, not cut from the packs) is a hand-set 32px picture in the Izakaya kit's timber with an
ink outline, doubled, held by `tools/tests/izakaya.test.js`. The wheel's boarding gondola
(`wheel-boarding_0_0`, `generate_wheel_art.py`) is not on the 2x2 grid on purpose: it is cut from the pack
wheel, whose gondolas are drawn 4 px to the pixel, and it hangs under three of them, so a finer one would be
the odd one out. Only what the tool adds is brought to the recipe (the lamp `f3d890`, the shade `2a3151` at
alpha 90), held by `tools/tests/views.test.js`. `generate_tsutenkaku_deck_art.py` (#519) draws Tsutenkaku's
deck, its view north over Osaka and the lift hall's entrance under the arch on the wheel tool's recipe and the
tower deck tool's helpers (its far layer is the wheel's turned round), held to the sheets by the same test file.
`generate_tokyo_tower_deck_art.py` (#500) draws Tokyo Tower's Main Deck, its view north over the palace and
Shinjuku (with Fuji on its own far layer) and the entrance in the tower's waist, by the same rules and tests.
The Dotonbori arch and wheel are pack art
(`extract_dotonbori.py`) and the doormat was redrawn with the house kit (#330).

Sendai's distillery-yard pieces in `tools/generate_sendai_town_art.py` (the still house, the cask rack, the red
maple and Yamadera; #344, part of #339) are drawn in the look with `house_look` and `generate_sendai_art`'s
`roof_tile` / `foliage`, and held by `tools/tests/sendai-distillery-yard-art.test.js`.

Five of Sendai's landmarks in `tools/generate_sendai_art.py` (the kiln house, Masamune, the samurai gate, the
earthen wall and the casks; #324, part of #288) are drawn in the look, as the file's trees and pub are: the
kiln's and the gate's roofs in the pack's tile seen from above, dark arched glass, lamps in dim `c6a663`.
The wall's three courses, `coping` / `plaster` / `footing`, are the ones `generate_kansai_art.py` imports for
Himeji's Koko-en gate wings and wall end, so those follow it. Held by `tools/tests/sendai-landmark-art.test.js`,
which also pins the seams between the wall and the gate's wings.

Sendai's seven downtown pieces in `tools/generate_sendai_town_art.py` (the two keyaki, the Jozenji bronze,
the gyutan grill, the zunda shop, the izakaya and the mid-rise; #343, part of #288) are drawn by the recipe:
the trees' foliage in autumn ramps that run gold or russet into green, teal, blue and purple, the roofs
kawara or slate seen from above, the glass dark with a slanted glare and gold only as the pack's dim `c6a663`.
They are held to it by `tools/tests/sendai-town-art.test.js`, whose last test checks that the tool still draws
every committed PNG it owns; `check_generators.py` reproduces the tool's sprites and prefabs too (it is in
`check_generators.ART_TOOLS`, #393).

The six Matsushima bay pieces of the same tool (Godaido, the red bridge and its head, the cruise booth, the
oyster shack and the bay lamp; #345) are drawn the same way: Godaido's roof is the pack's tile seen from
above on the bay's grey-white rock, the booth's and the shack's roofs are sheet metal seen from above, the
bridge is flat, and the lamp is the pack's dim `c6a663`. They are held to it by
`tools/tests/sendai-bay-art.test.js`.

Fukuoka's ramen shop, mentaiko shop, neon bar and motsunabe house in `tools/generate_fukuoka_town_art.py`
(#354, part of #291) are drawn in the look. A neon tube is a pack light tone inside its own ramp's dark tone
(pink, blue, green, orange) on a dark scanlined board in a steel housing; gold (`c6a663` / `f3d890`) is for
lamps only, never a tube, and the night colour comes from the glow spots in `PIECES`' `lit`, not from the
pixels. `neon()` and `dim()` are shared with the Nakasu gate and were not changed. They are held by
`tools/tests/fukuoka-food-night-art.test.js`.

Osaka's 20 Dotonbori pieces of `tools/generate_osaka_art.py` (the four mascot fronts: かに道楽's crab, 大阪王将's
gyoza, 金龍ラーメン's dragon and the okonomiyaki pancake; the takoyaki stand, the
billboard, the two sign towers, the pier, landing, boat, rails, quay walls and street props; #426, part of #296) are drawn in the look on the same rules: roofs seen from above under the
mascots (a flat steel deck, the pack's tile, a ribbed sheet), each mascot built of parts lit with
`generate_sendai_art.modelled`, dark glass in every window and door, neon as tubes on dark boards, gold for
lamps only, lettering in PixelMplus12 at 12px, and the night colour from the glow spots, which were not moved.
The helpers are local to that section (`dt_…`), because the old ones still draw the Shinsekai and station
pieces. They are held by `tools/tests/osaka-dotonbori-art.test.js`.

Osaka's Shinsekai in `tools/generate_osaka_art.py` (#427, part of #296): the five fronts (Kushikatsu Daruma and its
chef, key `osaka-oni-kushikatsu`; retro arcade, shooting gallery, shogi parlour, tachinomi), Billiken
(`osaka-lucky-idol`), the two pufferfish, the gacha machines, the
lantern post and the beer crates are drawn in the look, in the section between the two #427 markers, with its
own `SK_` colours and `sk_` helpers. Their roofs are seen from above, the glass is dark (`pane()`), lamps are
`c6a663`, the arcade's GAME is a neon tube by #354's rule, and the night light comes from the glow spots in
`PIECES`' `lit`, which were not moved (but the shooting gallery's, recentred when #474 narrowed its stall to the
two west cells and drew glass doors under a red noren in the third). The two ground families (retro paving and the boardwalk) keep their
patterns and kerbs, recoloured to the sheets with one dithered kerb row. Not yet in the look: the Tsutenkaku
(#428), the Dotonbori pieces (#426). They are held by `tools/tests/osaka-shinsekai-art.test.js`. The street's
arch (`osaka-shinsekai-arch`, #432; #300's arch is Dotonbori's pack one) is drawn the same way with the same
`SK_` colours and `sk_` helpers, in its own section between two #432 markers: mint lattice posts, a cream beam
between red rims with lamp bulbs, SHINSEKAI on red discs, a gold star on top, paper lanterns beneath; its key,
size, walk-through cells and glow spots are as they were. It is held by `tools/tests/osaka-shinsekai-arch.test.js`.

Osaka's station front and wheel mall in `tools/generate_osaka_art.py` (#429, part of #296) are drawn in the
look, in one marked section with its own `SF_` palette and `sf_` helpers. The station's roof is glass seen from
above in three bands of the blue ramp, the bays and doors dark glass under `c6a663` lamp strips with what is
behind the glass drawn over it (shelves, `191c2a` silhouettes), and the lettering PixelMplus12; the wheel is an
open red lattice by an integer direction table (`sf_at`), standing in a new flat roof, and is edged in ink round
its rim only (`outline_hull`), so it stays see-through. The night light is the glow spots in `PIECES`, which did
not change. Neither sprite is placed in a room. They are held by `tools/tests/osaka-station-art.test.js`.

Sendai's 17 Samurai quarter pieces in the same tool (the gate, the board fence family, the two houses and the
store, the well, the propped pine, the kabuto stand, the andon lamp and the stepping stones; #333, part of #288)
are drawn by it too, in black lacquer, gilt, verdigris copper, thatch and cut grey stone: their roofs are hipped
and seen from above in copper and thatch (`hip_cells`), nothing is lit (the lamps are the dim `c6a663`), and the
pine is a pack-look tree. They are held to it by `tools/tests/sendai-samurai-quarter-art.test.js`. The tool
saves with `save_png`, so a rerun leaves unchanged sprites' files alone.

A sprite painted from a line drawing (`tools/line_art.py`) gets the pack's glass, tile and courses through
`line_art.paint(glass=, texture=)`: `glass` is the material a pane becomes, `texture` a `{material: f(x, y)}`
that replaces a material's base tone inside its bevels. `tools/generate_tokyo_art.py` is the worked example
(#308): `generate_sendai_art.roof_tile` as the roof's texture, bed joints every third row on the brick, a
slanted glare on the glass; `tools/tests/landmark-placeholders.test.js` holds it to the sheets.

All 42 sprites of `tools/generate_hokuriku_art.py` (Kanazawa, Shirakawa-go and Toyama; #304, part of #290;
seven of them the inside of Shirakawa-go's gassho farmhouse, #517, and 14 the inside of Toyama's Glass Art Museum
and port tower, #516) are drawn by it too, the two `kanazawa-chaya` teahouses first as the model, and held to it, and the chaya
to their pixels, by `tools/tests/hokuriku-art.test.js`; it borrows #385's castle and shopfront helpers from
`generate_kanazawa_art.py` through a lazy import, since that file imports `kawara` and `bars` from it.

All 27 sprites of `tools/generate_kansai_art.py` (Himeji, Okayama, Nara and the district fingerposts; #425,
part of #296, and the two of Okayama Castle's landing, #521) are drawn in the look. The keeps, the gatehouses, the hall and the Nandaimon are built from
Kanazawa's castle helpers (`lead_hip`, `lead_band`, which now takes a `pal` as `lead_hip` does, `plaster`,
`musha`, `iron_post`): roofs hipped and seen from above, a keep's lower roofs skirts under the storey drawn
over them, gables stepped into the front falls in rows of whole numbers. Three roof palettes keep the towns
apart: `HIMEJI` (grey tiles, every joint white), `CROW` (Okayama: the pack's kawara, Sendai's `roof_tile`
tones) and `NARA` (Todaiji's grey-green). The stone is the file's own `stonework` and `batter`, Kanazawa's
courses in greys only. Openings are dark and barred, never lit; gold is the dim `c6a663`. The Koko-en gate's
wings and wall end keep Sendai's `coping` / `plaster` / `footing`. `okayama-bank-rock` is left as it was: it
is the pond rim's own stone (`pebble`, the only Pillow polygons left in the tool). `tools/tests/kansai-art.test.js`
holds the 27 to the recipe and pins the four gateways clear, the wall and Koko-en wall seams, the Koko-en
gate's wings against `sendai-earthen-wall`, the two decks, the three fingerposts as one drawing and the bank
rock's pixels. Himeji's keep has a timber gate in its stone base under the main keep (#520). The same test checks
the continuous dark opening and stone sill across both cells registered in `roomgen.SHOP_DOORS`. Kansai's PNGs depend on Sendai's and Kanazawa's helpers: a change there shows as
`DRIFT generate_kansai_art.py`, fixed by re-running it and `make_worldmap.py --pil`.

The station interior kit in `tools/generate_station_art.py` (walls, concourse, gates, machines, kiosk, signs,
lockers and the name boards; #327, part of #294) is drawn the same way and held to it by the #327 test in
`tools/tests/station-interior.test.js`.
The crab shop of Tanukikoji (issue #370) is drawn in this look by the last section of
`generate_house_art.py` (`crabshop-*`: floor, wall, noren, tank, ice display, counter, crates), which imports
`house_look` and nothing from `generate_hokkaido`; the noren's かに and the counter card's 蟹 are PixelMplus12,
so that tool now reads `fonts/PixelMplus12-Grid.ttf` and is run from `gamev2/`.
`tools/tests/crab-shop.test.js` holds the seven sprites to the ramps, the ink silhouette and the colour counts.
The okonomiyaki house of Osaka (issue #472) is drawn in the look by the section after it (`okonomiyaki-in-*`: wall,
sign, hood, menu, range, dresser and the counter's three lengths, which start from one drawing, `okonomi_counter`,
so they join with no ink between them); `tools/tests/osaka.test.js` holds the nine sprites and the join.
The shogi parlour of Shinsekai (issue #473) is drawn in the look by the section after the okonomiyaki house's
(`shogi-in-*`: wall, name-tag board, the framed `王将` in PixelMplus12, the two boards, which are one drawing with a
different game on each, the keeper's desk and the shelf); `tools/tests/shogi-parlour.test.js` holds the seven.
Shinsekai's gyoza izakaya's seven `gyoza-in-*` sprites (issue #471: wall, menu strips, noren, grill, shelf and the
counter's two lengths, both drawn from one `gyoza_counter` so they join) are `generate_house_art.py`'s too, held
the same way by `tools/tests/gyoza-izakaya.test.js`.
The seven `zuihoden-in-*` sprites of Sendai's Zuihoden (issue #515: two lacquer walls, one with the Date crest, the
altar with the seated statue, the offering box, the candle stand, the case of relics and the armour) are drawn in
the look by `generate_house_art.py`, the three wall pieces from one set of courses so they join, and held by
`tools/tests/zuihoden.test.js`.
The seven `daibutsuden-in-*` sprites of Nara's Great Buddha Hall (issue #522: the plaster wall, the Great Buddha
on his dais, a great pillar and the one with the hole, the offering box, the incense burner, the stone floor) are
drawn in the look by `generate_house_art.py`, the wall and the Buddha from one set of courses so they join, and
held by `tools/tests/daibutsuden.test.js`; the tool also writes its `LOOK_UP` to `game.lookUp.sprites`.
The twelve `okayama-keep-in-*` sprites of Okayama Castle's keep (issue #521: the wall, the weapon rack and the stair
up, drawn from one set of courses, `keep_courses`, so they join; the stair 1x3 and flat, its top cell the lookout
floor's cut edge, `edge`, with the stairwell through it (#556); the hatch down, the armour, the roof fish, the
palanquin and four windows cut from one view of Korakuen, `keep_view`) are `generate_house_art.py`'s too, held by
`tools/tests/okayama-keep.test.js`.
The twelve sprites of Sapporo's Akarenga and Clock Tower (issue #518: `akarenga-in-*`, a plaster-over-brick wall, two
portraits, the grand stair with its runner, the carpet, a map case and a model of the hall; `tokeidai-in-*`, a
weatherboard-over-wainscot wall, the movement behind glass, the pendulum's window and two exhibit boards) are
`generate_house_art.py`'s too: each town's wall pieces drawn on one wall (`akarenga_wall_on`, `tokeidai_wall_on`)
so they join, ramp tones, `TIMBER` and the glare only, at most 24 colours a sprite (16 the plain walls, 8 the
carpet), `f3d890` under 3%, no colour on over half a sprite but the carpet; held by
`tools/tests/sapporo-landmarks.test.js`.
The eleven `himeji-keep-in-*` sprites of Himeji Castle's keep (issue #520: the wall, the wall with a weapon rack, the
stair up (1x3 and flat, #556), the lookout floor's cut edge, the hatch down, a suit of armour, the model of the keep and the lookout's four windows, one view south cut
in four) are drawn in the look by `generate_house_art.py`, the wall, the rack and the stair from one set of courses
(`himeji_courses`) so they join, and held by `tools/tests/himeji-keep.test.js`.

## Asset Generation

Python scripts in `tools/` directory generate 64×64 PNG tiles saved to `assets/`:
- `generate_tile.py` - Player tile (yellow border) → `assets/single-tile.png`
- `generate_npc_tile.py` - NPC tile → `assets/npc-tile.png`
- `generate_transporter_tile.py` - Transporter tile (green border) → `assets/transporter.png`
- `generate_object_tile.py` - Object tile (black border) → `assets/object-tile.png`
- `generate_grid.py` - Background grid → `assets/background-grid.png`

Run with: `python3 tools/generate_<type>.py`

`tools/generate_ads.py [--sheet out.png]` draws the ad pool, `assets/ads/` and its `manifest.json`, that
`RoomManager.placeSignage` hangs on the `signage` spots (issues #26, #279): 12 square, 12 tall, 14 wide and 6
big boards from `SPECS`, in the house look above (`--sheet` also writes a contact sheet of the pool, in
manifest order). The text is the game's `fonts/PixelMplus12-Grid.ttf` at 12px, so the tool runs, and is
checked, on any machine with Pillow. A 12px glyph holds less than scaled text did, so each shape has a fixed
budget and a spec that does not fit raises, naming itself: a square 1 or 2 glyphs, a tall 2 to 4 set
vertically (a sub only under 3 or fewer), a wide or big 60px of title (5 full-width glyphs), a sub 24px on a
square or tall and 60px on a wide or big (a half-width glyph is 6px). A big has a picture panel, the
hand-set `PICTURES` its spec names in `motif`. `--claude N` asks for more specs and skips the ones that do
not fit. The file names are numbered per shape in `SPECS` order, which `generate_izakaya.py`'s pinned
boards depend on: append, do not reorder.

`tools/generate_lakebiwa_art.py [--preview out.png]` draws Lake Biwa's nineteen `biwa-*` sprites: the eight
outdoors (issue #380: the keep, with the timber gate of #523 in its base, the torii, the tunnel, a monkey, the
Biwaichi sign, the paddy, Takashima's nameboard, the fingerpost) and the eleven `biwa-keep-in-*` inside the keep
(#523: its hall's wall pieces, stair (1x3 and flat, #556), armour and banner, the lookout floor's cut edge and its
three windows), with `house_look.py`
alone and the Izakaya's timber (`TIMBER`, the six tones `generate_house_art.py` uses): its ramps, an ink outline, rectangles and pixels, at half size and doubled. The one
text, たかしま, is set in the game's own PixelMplus12, so it runs, and is checked, on any machine with Pillow.
It registers the sprites (`art_register.register`) and puts `biwa-hikone-keep` in `game.lookUp.sprites`.
`tools/tests/lakebiwa-art.test.js` holds every colour of the room, its own art and every other sprite it uses,
to the GuttyKreum sheets; `biwa-paddy` is opaque ground and the one key `LANDMARK_ART` leaves out.

`tools/generate_cooler_art.py [--preview out.png]` draws `office-fridge_0_0`, the konbini's upright
glass-door drinks cooler (issue #140): 1x2 cells, fully procedural (no source image or font, so a re-run is
byte-identical), in the house look: the pack's steel lit from the upper left, and its dark glass with a
slanted glare (`pane` from `generate_sendai_art.py`) with the drinks showing through; drawn at half size and
pixel-doubled. Size (64x128) and anchor (0.5, 0.25) are fixed by the
maps that already place it - change the art, not the footprint. Needs Pillow. In a 7-Eleven it stands
against the back wall, its upper cell over the wall's lower row (issue #221).

`tools/generate_office_art.py [--sheet out.png]` draws the office kit of the shop floors in the
house look at the old keys, sizes and anchors, and writes the PNGs only: `office-register` (the till),
`office-plant-b` (a snake plant), `office-poster-menu` (the wall calendar that opens Time Travel) and
`office-poster-photo` (the framed picture) (issue #301), and `office-plant-a` (a rubber plant), the three
shelves (`office-shelf-drinks`, `-snacks`, `-glass`), `office-freezer`, `office-cabinet`, the counter
(`office-counter2`; `office-counter` is the same table), the two piles of cartons (`office-boxes-small`,
`-large`), `office-watercooler`, the back wall (`office-wall-white`) and the two vinyl floors
(`office-floor-autotile`, `office-warm-autotile`) (issue #415). The wall and floors are tiles: opaque, no
ink. Not drawn there: `office-fridge` (`generate_cooler_art.py`), `office-void-autotile` (the pagodas' and
the temple's walls are painted to meet its `0c0c11`), and `office-clock` / `office-poster-chart`, placed by
nothing: redraw one before placing it again. Since the Don Quijote stores got their own floor (issue #430),
`office-plant-b`, `office-freezer`, `office-cabinet`, both piles of cartons and `office-floor-autotile` are
drawn and placed by no room, with `office-counter`; `office-watercooler` stands on the office floors up the
towers since issue #551. `office-art.test.js` holds all of it and fails on any other
`office-*` PNG.

`tools/generate_konbini_art.py [--preview out.png]` draws the rest of a konbini's interior, the 28
`konbini-*` sprites (issue #221): the checkered floor, the wall-top edges, the two-row back wall (plain,
with the clock, with the tobacco rack under the 7 or, for a Family Mart, the `FM` plate: issue #374), the counter nook (`-w`, and `-e` its mirror) and the clerk who stands in it (`konbini-clerk`, worn by a staff NPC: #540), the
open chillers, the coffee machine, the water dispenser, the cash machine, the copier, the four shelf
blocks, the ice-cream chest, the magazine rack, the baskets and the mat. Fully procedural, so a re-run is
byte-identical; it writes each sprite's `spriteMetadata` and `tileNames` and `generate_konbinis.py`
appends the keys to the palette as it places them. Sizes are whole cells and are what the plans in
`generate_konbinis.py` assume - change the art, not the footprint. Needs Pillow. It is drawn in the house
look (issue #340) with its own palette of sheet colours: the pack's navy `172459` outline, the street store's
stripes, dark glass, and gold only as the unlit `c6a663` / `e3c587`, nothing lit. It takes only its canvas
and text helpers from `generate_station_art.py`, none of its colours; `konbini.test.js` holds the kit to
that palette.

`tools/generate_izakaya_art.py [--sheet out.png]` draws the Izakaya's interior in Tokyo, the 15
`izakaya-in-*` sprites (issue #286), in the house look (above, with `house_look.py`'s helpers and a timber
ramp of sheet colours of its own): the board floor, the wall tops and the doorway's thresholds, the two-row
back wall (plain, with the menu strips, with the clock), the back bar, the bar, the table, the hung lantern
(its night glow is in its `spriteMetadata`) and the sake casks. Fully procedural with fixed seeds, so a
re-run is identical; it writes each sprite's `spriteMetadata` and `tileNames` and `generate_izakaya.py`
appends the keys to the palette as it places them. Needs Pillow.

`tools/generate_mos_art.py [--sheet out.png]` draws MOS Burger in Osaka (issue #377) in the house look, with
pack ramps only: the front on the street (`mos-front`, 3x4) and the 14 `mos-in-*` sprites of its room (the
tile floor, the frame and thresholds, the back wall plain and with the menu boards, the counter with the
staff's aisle, the table, the two chairs, the plant). The front and the menu boards have night glows in their
`spriteMetadata`. `tools/generate_mos.py` builds `MosOsaka1` from them and wires the front's door
(`roomgen.MOS_DOORS`); both are in `check_generators.py`. Needs Pillow.

`tools/generate_slurp_art.py [--preview out.png]` draws the twelve character-independent pictures of a bowl
of ramen slurped at the counter (issue #445, `src/Slurp.js`) in the house look: `slurp-bowl-0` to `-3` (32x24,
full to empty), `slurp-noodles-0` / `-1` (16x32, the strands pulled to the mouth, drawn under the player) and
`slurp-fx-0` to `-5` (48x48: steam, the chopsticks lifting noodles, flecks, sparkles; nothing over the bowl,
their bottom-centre 24x16). It registers each in `spriteMetadata` (centred, one frame, no tile name) and
rewrites `config.json` only when that changes it. In `check_generators.py`; `tools/tests/slurp.test.js` holds
the frames to the recipe. Needs Pillow.

`tools/generate_coco_art.py [--sheet out.png]` draws CoCo Ichibanya in Osaka (issue #376) in the house look:
the 3x4 front (`coco-ichibanya_0_0`: a flat roof seen from above, the yellow fascia with `CoCo壱番屋` in
PixelMplus12, dark glass with a slanted glare either side of the doors on the middle bottom cell) and the
seven `coco-in-*` pieces of its room (two cream floor tiles, the back wall plain, with the menu and with the
kitchen pass, the counter, the table). Rectangles and points only, sheet colours only (`coco.test.js` holds
them), gold only as the dim lamp `c6a663` / `e3c587`; it registers the eight sprites. Needs Pillow.

`tools/generate_ramen_bar_art.py [--sheet out.png]` draws the ramen bars' own kit (issue #443), the five
`ramenya-in-*` pieces `generate_houses.py`'s `RAMEN` layout furnishes the ramen bars (`ShopAsahikawa_5_13`, `_7_13`, `_9_13`, `ShopToyama_28_14`, `ShopOsaka_45_37`) with, in
the house look with the Izakaya's timber: `ramenya-in-range` (4x2: a fryer, the noodle boiler, two stock pots and
their steam, which alone is not inked), `ramenya-in-prep` (2x2, the prep table), `ramenya-in-wall-noren` (3x2, a
length of the Izakaya's wall with the kitchen pass under a red ラーメン noren), `ramenya-in-counter` (6x1, bowls of
ramen on it; the till) and `ramenya-in-stool` (1x1, a seat facing the counter). The noren piece is drawn on
`generate_izakaya_art.bay`, so a change to the Izakaya's wall shows as `DRIFT generate_ramen_bar_art.py`: re-run it.
It registers the five sprites; `ramen-bar.test.js` holds them to the look. Needs Pillow.

`tools/generate_seven_eleven_art.py [--preview out.png]` draws `seven-eleven_0_0`, the 7-Eleven on the
street (issue #89): 3x4 cells, a one-storey store drawn in the manner of the GuttyKreum city pack - the flat
roof seen from above with two condensers on it, the white fascia with the orange / green / red stripes and
the 7, a dark glass shopfront with a slanted glare and the shelves showing through, and the sliding doors on
the middle cell of the bottom row, the cell the `seven-eleven` prefab leaves open. Every colour is one the
pack's sheets use and the outline is the pack's blue, not black. **It is a placeholder**: the store is
still waiting for hand-made art (the issue stays open, `needs-art`). A PNG drawn by hand replaces
`assets/sprites/seven-eleven_0_0.png` at the same 192x256; take the tool out of `check_generators.ART_TOOLS`
(and delete it) in the same commit, or the check reports the hand-made picture as drift, and keep only the
size, anchor and door of its case in `tools/tests/konbini.test.js`, which also counts this picture's colours.
Fully procedural, and drawn with rectangles and points only, so a re-run draws the same pixels on any
Pillow. Size and anchor are fixed by the maps of every town that places it - change the art, not the
footprint - and the tool does not touch `config.json`. Needs Pillow.

`tools/generate_family_mart_art.py [--preview out.png]` draws the second konbini chain's street art (issue
#374): `family-mart_0_0`, the 7-Eleven's building (that tool's own `roof`, `shopfront` and `step`) under a
white fascia with `FamilyMart` in blue over a green band and a blue one, so its size, anchor and door are
the 7-Eleven's and the `family-mart` prefab is a copy of `seven-eleven`'s; and `family-mart-sign_0_0`, a
1x2 `FM` pole sign (prefab `sign-family-mart`, solid at its foot). In the house look, in
`check_generators.py` after the 7-Eleven's tool: a redraw of the 7-Eleven's body changes this front too, so
re-run it then. It registers both sprites in `config.json`. Needs Pillow.

`tools/generate_devhouse_art.py [--preview out.png]` draws the 65 `devhouse-*` sprites (issues #69, #552, #558): the six
buildings (`devhouse-tokyo_0_0` 5x8, `devhouse-osaka_0_0` 3x7, and #552's `-shiogama` 5x5, `-kita` 3x5,
`-kanazawa` 4x5, `-fukuoka` 5x3; their prefabs are in `make_prefabs.py`), the
stair tiles, the wet-room tile, gravel and stepping stone, the partitions and paper screens, the locked door and the bamboo
fence of the back wall, and the furniture and garden pieces the home kit did not have; #558 added the bands
on the lines between rows (`devhouse-wall-edge` and `devhouse-shoji-h` with their caps and arms: `edge: 's'` and
`depthBias: -3` in their metadata, `EXTRA`), the glass strip, Kita's grey tile and its drop, the east-west stair
pieces, the bed lying east-west and the kitchen down a wall, and five half floors (`HALVES`) cut, not drawn,
from the floor PNGs as they are saved (`home-wood-floor` is `extract_house_interior.py`'s, the tatami
`generate_house_art.py`'s: both run before it in `check_generators.py`), so they never differ from the floor
beside them. Fully procedural, and
drawn with rectangles and points only (no Pillow ellipse, polygon or slanted line, which move by a pixel
between Pillow versions), so a re-run draws the same pixels on any Pillow; it writes each sprite's
`spriteMetadata` and `tileNames`, and `generate_devhouses.py` appends the keys to the palette as it places
them. Sizes are whole cells and are what the floor grids assume. Needs Pillow.
The six buildings that stand on a street are in the house look (#319): sheet colours only (their own `S_*`
block), a navy `172459` outline, the pack's dark glass with its slanted glare, ragged foliage and tiled
roof, from `generate_sendai_art.py` (`pane`, `foliage`, `roof_tile`, `speck`, `LEAF`); Tokyo, Kita and
Fukuoka have flat roofs seen from above, Osaka its roof garden seen from above inside a kawara eave, Shiogama
and Kanazawa a kawara roof seen from above (`hip_roof`). The 59 interior sprites are in
the house look too (#325): repainted at save by `SWAP` (the home kit's `SWAP` plus this file's own pairs; the
six street sprites are skipped), a navy outline on what stands, the stone lantern dim gold and unlit.
