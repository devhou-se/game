# 453: every shopfront door has a declared interior or a declared reason it is shut

All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `ba2946db`. Read from the
code; the numbers below were counted on the committed `config.json` with a throwaway script, nothing was
prototyped.

## Context

A front's door is solid unless a generator opens it. For shops the wiring is spread over three tables:
`roomgen.SHOP_DOORS` (sprite -> door cells), `generate_houses.SHOP_TYPES` (family -> label, list, shelves) and
`generate_houses.SHOP_LAYOUTS` (list id -> layout, with the generic `SHOP` as the silent fallback) plus
`SHOP_BUILDERS` (family -> builder, the karaoke bar). A front with no `SHOP_DOORS` row just stays shut; the
only record of why is a comment beside the `b.stamp(...)` that placed it. Nothing fails when a new front is
shut for no reason, and nothing stops a new front from falling through to the generic floor (#448 forbids it).

Today's world (door sprites that are not a house, a tower or another generator's building):

- **Open, a shop floor** (15 families, all of `SHOP_DOORS`): Tanukikoji's three, Susukino's karaoke bar,
  Asahikawa's four, Karuizawa's three, Osaka's four.
- **Open, another generator's** (no shop floor): `seven-eleven`, `family-mart`, `discount-store`,
  `asahikawa-station-front`, `sapporo-station-front`.
- **Shut** (17 families, 20 buildings): `heiwa-shop-books`, `ramen-narrow-front`, `ramen-miso-front`
  (Asahikawa); `kanazawa-chaya-a` x2, `kanazawa-chaya-b` x2, `kanazawa-whisky-bar` (Kanazawa); `toyama-ramen`,
  `toyama-glass-museum`, `toyama-port-tower` (Toyama); `osaka-okonomiyaki-front`, `osaka-shogi-parlour`,
  `osaka-gyoza-izakaya`, `osaka-retro-arcade` (Osaka); `sapporo-akarenga`, `sapporo-clock-tower` (Sapporo);
  `sendai-zuihoden` (Sendai); `shirakawa-gassho` x2 (Shirakawago).
- **No door drawn** (the check cannot see these): `osaka-gacha-row`, `osaka-gacha-single`,
  `osaka-shooting-gallery`. `osaka-sign-tower-a` has a door and is not placed.

Outcome: one table says, per front, its interior's layout key or why it stays shut; `generate_houses.py`
takes the layout from that table; a check fails on a shut front door the table does not account for. The
rendered world does not change. #455, #456 and #458 then replace `shut` rows (and `generic` ones) with
interiors.

## Approach

**One new data module, `tools/shopfronts.py`** (data plus the audit, like `tools/districts.py`): `FRONTS`,
sprite family -> `dict(interior='<layout key>')` or `dict(shut='<reason>')`. One dict, so a front cannot be
both.

**The table drives the wiring, it does not only record it.** `generate_houses.py` picks a shop floor's layout
by the front's declared key instead of by its list id: `SHOP_LAYOUTS` gains `'generic': SHOP` and loses the
`.get(menu, SHOP)` fallback; `SHOP_BUILDERS` is keyed by layout key (`'bar'`). The keys of the four bespoke
layouts stay as they are (`ramenya`, `omiyage`, `drugstore`, `crab`), so every front maps to the layout it has
today and `generate_houses.py` stays a no-op (table under Data). A record the generator did not read would
drift from it.

**What the check looks at is found mechanically, not from the table**, or an undeclared front could not be
caught. A *front* is a sprite that carries a door and belongs to no other kind of interior:

- door sprites: for every committed prefab with a `kind=door` point (`tiled/prefabs/*.tmj`, read with
  `prefab.load_prefab`, the way `Builder.stamp` does), its lowest sprite on a door layer
  (`roomgen.DOOR_LAYERS`) and the door cells relative to it; plus every row of `roomgen.SHOP_DOORS`
  (Karuizawa's three fronts are placed without a prefab);
- minus the sprites of every `roomgen.OWNED_DOORS` row other than `Shop`: houses and towers (shut by
  `find_houses`' own rules, reported by that generator), shrines, the pub, CoCo, MOS and the rest (their
  generator reopens the door, so a shut one is already `DRIFT`).

A front is **shut** when none of its door cells has a transporter. The audit fails for:

1. a shut front with no row (the ticket's case);
2. a shut front whose row declares an `interior` (the shop floor was never built or was skipped);
3. an open front whose row says `shut` (a stale reason);
4. a row whose family is no sprite (`<family>_0_0` not in `tilePalette`): a typo;
5. table shape: a row without exactly one non-empty `interior` / `shut` string; an `interior` row with no
   `SHOP_DOORS` row, or a `SHOP_DOORS` row with no `interior` row.

An open front with no row passes (a konbini, a station front). Landmarks are in scope and get a row
(`a landmark: ...`, the owner rule in `docs/working-on-issues.md`): a new sealed building then needs a decision.

**The check is a named entry of `check_generators.py`, read not run**: `python3 tools/check_generators.py
shopfronts` (instant; also part of the full run and so of the Checks workflow). It reads the committed
`config.json`, like `unmatched_maps`. A test file holds the same functions to a synthetic world and to the
committed one. `play.js check` is not changed (the table is Python; #458's "run over all towns" is
`python3 tools/shopfronts.py`, below).

## Changes

### `tools/shopfronts.py` (new)

Imports `json`, `os`, `sys`, `prefab as _prefab`, `roomgen as rg` (constants only; no `rg.load_config`, the
audit reads the palette from the config it is given). Docstring: what a front is, the two kinds of row, how to
add one, the CLI.

- `LANDMARK = 'a landmark: looked at, not entered (the owner rule, docs/working-on-issues.md)'`
- `FRONTS`: the table under Data, grouped by town with a comment per group.
- `interior(family)`: the declared layout key; `AssertionError` naming the family when it has no row or is
  declared shut (`generate_houses.py` then stops instead of falling back).
- `door_sprites()`: `{sprite key: [(dx, dy), ...]}` as described above. Prefabs in name order; skip one with no
  door or no sprite on a door layer; the door sprite is `max(sprites on DOOR_LAYERS, key=dy)`; two sources
  naming the same sprite must give the same cells (`assert`). It must reproduce `HOUSE_DOORS`
  (`building-entrance-1_0_0` -> `(1, 0)`) and `shrine-building_0_0` -> `(1, 4)`.
- `OTHER_KINDS`: `{key for prefix, (_, sprites) in rg.OWNED_DOORS.items() if prefix != rg.SHOP_PREFIX for key in sprites}`.
- `survey(cfg, doors)`: every front standing in any room of `cfg`, in room order then `(y, x)`:
  `dict(room, family, origin, doors, leads)`; `family = key.rsplit('_', 2)[0]`, `leads` the `targetRoom`s of
  the transporters on its door cells. Scans the layers named in `rg.DOOR_LAYERS` with `cfg['tilePalette']`.
- `problems(cfg, doors, fronts=None)`: lines for cases 1-4 (`fronts` defaults to `FRONTS`). Pure: no file is
  read. Each line starts `<Room>: <family> at <origin>` (case 4: `<family>:`), gives the first door cell as
  `(x, y)`, and says what to do: 1 "give it an interior or say why it stays shut in tools/shopfronts.py";
  2 "run generate_houses.py --shops <Room>"; 3 "it leads into <target>: change its row".
- `table_problems(fronts=None)`: lines for case 5.
- `audit(root='.')`: `table_problems() + problems(json.load(open(root/config.json)), door_sprites())`.
- `main(argv)`: `rg.cli(__doc__, argv)` (`--help`; any option is an error). Prints one line per standing front
  (`room, family, door, open -> <target> (<interior key or '-'>)` or `shut: <reason>`), then the rows that
  stand nowhere or have no door, then the problems; exit 1 if there are any. Writes nothing.

### `tools/generate_houses.py`

- `import shopfronts`.
- L256: `SHOP_LAYOUTS = {'generic': SHOP, 'ramenya': RAMEN, 'omiyage': OMIYAGE, 'drugstore': DRUGSTORE, 'crab': CRAB}`,
  comment: layout key (`shopfronts.FRONTS` `interior`) -> layout; `generic` is today's eight only, never a new
  front (#448).
- `build_shop` (L412): `layout = SHOP_LAYOUTS[shopfronts.interior(family)]`; docstring to match.
- L474-475: `SHOP_BUILDERS = {'bar': build_bar}`, comment: a layout key with a room of its own -> its builder.
- `apply` (L632): `build = SHOP_BUILDERS.get(shopfronts.interior(h['family']), build_shop)`.
- Module docstring (L62-87): one sentence that a front's layout is its row in `tools/shopfronts.py`, which
  also says why every other front is shut; `SHOP_LAYOUTS` / `SHOP_BUILDERS` are keyed by that row's key.

`SHOP_TYPES`, `SHOP_DOORS` and the room's `shop` marker (`type` = the list id) keep their text and shape
(`osaka.test.js` and `karuizawa.test.js` read the two tables as text).

### `tools/roomgen.py`

Comment only, above `SHOP_DOORS` (L70-72): a front with no row here keeps a solid door, and
`tools/shopfronts.py` says why; every row here has an `interior` row there.

### `tools/check_generators.py`

- `import shopfronts`; `SHOPFRONTS = 'shopfronts'` with a comment (not a tool that is run: the committed world
  read against `tools/shopfronts.py`, #453); `CHECKS = GENERATORS + [TILED, SHOPFRONTS] + ART_TOOLS`
  (`CHECKS[-1]` stays `WORLDMAP`: `check-generators.test.js` asserts it).
- `check(names, root)`: before the scratch copy is made, `if SHOPFRONTS in names:` put `shopfronts.audit(root)`
  into `failures[SHOPFRONTS]` when it is not empty, drop the name, and return at once if no other name is
  left (so `check_generators.py shopfronts` copies nothing).
- `main`: for `SHOPFRONTS` print `ok    shopfronts.py accounts for every shut front door`, or
  `SHUT  shopfronts.py does not account for a front door:` and the lines. The closing "A generator no longer
  rebuilds..." paragraph only when something other than `SHOPFRONTS` failed; for `SHOPFRONTS` its own two
  lines: give the front its row in `tools/shopfronts.py` `FRONTS`, see `docs/generators-and-checks.md`
  "Shopfronts".
- Module docstring: a short paragraph on the audit.

### Docs

- `docs/generators-and-checks.md`: one sentence in the first paragraph of "check_generators.py", and a new
  section after it, **"Shopfronts: an interior or a reason (`shopfronts.py`)"**: where the table is; what a
  front is and what is out of scope (houses, towers, buildings with their own generator; a front with no door
  drawn is invisible to the check and is listed by hand); the five failures; the two commands; and **how to
  add a building**:
  1. a front that opens into a shop floor: its `SHOP_DOORS` and `SHOP_TYPES` rows, a layout in `SHOP_LAYOUTS`
     (or a builder in `SHOP_BUILDERS`) under a new key, and `FRONTS[family] = dict(interior='<key>')`; never
     `generic`;
  2. a front that stays shut: `dict(shut='<reason>')`; a lasting reason says what the building is (a landmark,
     a sign tower, no door drawn); one waiting for its interior starts `no interior yet` and names the issue;
  3. a building opened by a generator of its own (an `OWNED_DOORS` row) or by its town (a konbini): no row;
  4. when a shut front is opened, its `shut` row is replaced in the same change (failure 3 otherwise).
- `docs/landmarks-and-towns.md`, "Shop floors": "`RAMEN`, for a list in `SHOP_LAYOUTS`" becomes for a front
  whose `FRONTS` row says `ramenya`; `SHOP_BUILDERS` is layout key -> builder; the last bullet ("A new
  shopfront elsewhere is a row in ...") adds the `FRONTS` row and points to the new section.
- `CLAUDE.md` index, the `generators-and-checks.md` row: add "Shopfronts (`shopfronts.py`)" to Covers and
  "opening or adding a shopfront" to Read before.

## Data and interfaces

`FRONTS` as committed by this ticket (no `config.json`, map, sprite or game-code change):

| Family | Row | Layout built today |
|---|---|---|
| `tanukikoji-shop-souvenir` | `interior='omiyage'` | `OMIYAGE` |
| `tanukikoji-shop-crab`, `osaka-crab-restaurant` | `interior='crab'` | `CRAB` |
| `tanukikoji-shop-drug` | `interior='drugstore'` | `DRUGSTORE` |
| `susukino-karaoke` | `interior='bar'` | `build_bar` |
| `ramen-shoyu-front`, `osaka-dragon-ramen` | `interior='ramenya'` | `RAMEN` |
| `heiwa-shop-sake`, `heiwa-shop-bakery`, `heiwa-shop-woodcraft`, `karuizawa-shop-bakery`, `karuizawa-shop-jam`, `karuizawa-shop-lounge`, `osaka-oni-kushikatsu`, `osaka-tachinomi` | `interior='generic'` | `SHOP` |
| `heiwa-shop-books` | `shut='no interior yet: nothing in the catalogue is a book (#458)'` | |
| `ramen-narrow-front`, `ramen-miso-front` | `shut='no interior yet: one ramen counter is open on the alley, the shoyu one (#458)'` | |
| `kanazawa-chaya-a`, `kanazawa-chaya-b`, `kanazawa-whisky-bar`, `toyama-ramen` | `shut='no interior yet (#458)'` | |
| `osaka-shogi-parlour`, `osaka-gyoza-izakaya`, `osaka-retro-arcade` | `shut='no interior yet (#455)'` | |
| `osaka-okonomiyaki-front` | `shut='no interior yet (#456)'` | |
| `osaka-gacha-row`, `osaka-gacha-single` | `shut='no door drawn: capsule machines on the street (#456)'` | |
| `osaka-shooting-gallery` | `shut='no door drawn (#456)'` | |
| `osaka-sign-tower-a` | `shut='a sign tower, not a shop (drawn, not placed)'` | |
| `sapporo-akarenga`, `sapporo-clock-tower`, `sendai-zuihoden`, `shirakawa-gassho`, `toyama-glass-museum`, `toyama-port-tower` | `shut=LANDMARK` | |

Interfaces: `shopfronts.FRONTS`, `interior`, `door_sprites`, `survey`, `problems`, `table_problems`, `audit`;
CLI `python3 tools/shopfronts.py [--help]`; `check_generators.py` takes the name `shopfronts`.
`generate_houses.SHOP_LAYOUTS` and `SHOP_BUILDERS` change their keys' meaning (layout key, not list id /
family); nothing outside the file reads them.

## Tests

New `tools/tests/shopfronts.test.js`, Python snippets run the way `check-generators.test.js` does (`python3 -c`,
`PYTHONPATH=tools`, cwd `gamev2`, JSON on the last line). Assert on fragments of a line (room, family, door
cell), not its whole wording.

1. **A shut front nobody declared fails, a reason passes** (synthetic, `sf.problems`): palette
   `['x-shop_0_0', 'gk_blank', 'machiya-red_0_0']`, one room `Town` with `x-shop_0_0` at `3,4` and
   `machiya-red_0_0` at `10,4` on `Collidables`, `doors = {'x-shop_0_0': [(1, 3)], 'machiya-red_0_0': [(2, 4)]}`.
   - no rows, no transporter: exactly one line, with `Town`, `x-shop`, `(4, 7)` (the shut machiya is a house:
     not reported);
   - `{'x-shop': {'shut': 'a sign tower'}}`: `[]`;
   - `{'x-shop': {'interior': 'generic'}}`, still shut: one line;
   - a transporter on `(4, 7)`: `[]` with the `interior` row, `[]` with no row, one line with the `shut` row;
   - a second row `'x-shpo'`: one more line naming `x-shpo`.
2. **The committed world passes; take a row away and its door is named**: `sf.audit('.') == []`; with
   `sapporo-clock-tower` removed from a copy of `FRONTS`, `sf.problems(cfg, sf.door_sprites(), rows)` is one line
   with `Sapporo`, `sapporo-clock-tower`, `(39, 18)`. Also `door_sprites()['building-entrance-1_0_0'] == [(1, 0)]`
   and `['karuizawa-shop-jam_0_0'] == [(1, 3)]`.
3. **The table and the generator agree** (`import generate_houses as gh`): the families with an `interior` are
   exactly `gh.SHOP_TYPES`' and `rg.SHOP_DOORS`' (minus `_0_0`); every `interior` key is in
   `set(gh.SHOP_LAYOUTS) | set(gh.SHOP_BUILDERS)`; `sf.table_problems() == []`; `gh.SHOP_LAYOUTS['generic'] is gh.SHOP`;
   `sf.interior('sapporo-clock-tower')` and `sf.interior('nothing')` raise; the families on `generic` are the
   eight above, as a literal list (a front leaves the list when it gets its own floor; none joins: #448).
4. **`check_generators` runs it**: `'shopfronts' in cg.CHECKS` and `cg.CHECKS[-1] == cg.WORLDMAP`;
   `cg.check(['shopfronts'], '.') == {}`; for a temp root holding only a `config.json` with the committed
   palette and one room with `seven-eleven_0_0` at `2,2` and no transporter, `cg.check(['shopfronts'], root)`
   is `{'shopfronts': [one line with 'Town', 'seven-eleven', '(3, 5)']}`; `python3 tools/check_generators.py
   shopfronts` exits 0 and prints `ok    shopfronts.py`; `docs/generators-and-checks.md` names
   `tools/shopfronts.py` and `FRONTS`.

Existing tests that must stay green untouched: `houses`, `sapporo-shops`, `crab-shop`, `karaoke-bar`, `osaka`,
`karuizawa`, `check-generators`, `generator-blocks`, `stale-interiors` (several re-run `generate_houses.py` on
the committed world and compare `config.json`).

Run:

```bash
node tools/test_game.js shopfronts check-generators houses shop osaka karuizawa karaoke   # while working
python3 tools/shopfronts.py                    # the survey: 15 shop floors open, 17 families shut, no problem
python3 tools/check_generators.py              # once: every generator `ok` (generate_houses is the no-change proof), `ok    shopfronts.py`
git status --short                             # no config.json, tiled/ or assets/ file changed
node tools/test_game.js                        # once, before committing
node tools/play.js check
python3 tools/test_blog_to_npc.py
python3 tools/sync_cities.py --check
```

No browser regression: nothing a player can see changes.

## Risks and open questions

- **A front with no door drawn, or placed without a prefab door and without a `SHOP_DOORS` row, is invisible
  to the check.** It can only be listed by hand (the gacha fronts, the shooting gallery). #456 and #458 survey
  those; the docs section says so.
- **Houses and towers are out of scope on purpose**: 16 are shut today under `find_houses`' rules or because
  their town has not been opened (Toyama, San Franbourne). They are not shopfronts; their generator reports
  them.
- **`no interior yet (#N)` is a placeholder, not a lasting reason.** The ticket asks for it so the check passes
  today; #455, #456 and #458 replace those rows. Whether Kanazawa's teahouses and whisky bar and Toyama's ramen
  shop (all in the landmarks table) get interiors or `LANDMARK` is #458's call.
- **Failure 2 is stricter than the ticket's wording** (a declared interior behind a shut door fails). It holds
  the table to the world; a shop `find_houses` must skip (somebody standing at its door) would have to be
  declared shut or the obstacle moved. None exists today.
- **Merge overlap**: #441 edits the `RAMEN` layout a few lines above `SHOP_LAYOUTS`; #455/#456/#458 all add
  rows to `FRONTS` (one line each, grouped by town, so conflicts are trivial).
- The stale comment in `roomgen.py` above `SHOP_DOORS` lists the shut fronts by name; it now points at
  `shopfronts.py` instead of repeating them.
