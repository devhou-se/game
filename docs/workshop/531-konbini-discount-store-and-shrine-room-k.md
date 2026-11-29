# 531: konbini, discount-store and shrine rooms keyed by their own door, and saved stamps follow a rename

All paths are under `gamev2/`; commands run from `gamev2/`. Read from the code and the committed
`config.json` (master `127ede93`); nothing was prototyped.

## Context

Three generators number their rooms per host in door order: `generate_konbinis.py`
(`Konbini<Host><n>`), `generate_shrines.py` (`Shrine<Host><n>`) and `generate_discount_stores.py`
(`DonTakote<Host>`, which becomes `DonTakote<Host><n>` once a host has two). Adding or removing a building
that sorts earlier renames the later rooms. The stamp card (`gamev2_shop` `stamps`) and "Paint the board"
(`gamev2_painted_tiles`) are keyed by room key, and `config.json` `roomRenames` (#486) is applied only to
painted cells, so a renamed store would lose its stamp or show another's.

Outcome: each of these rooms is keyed by its kind, its host and its own door cell; the 25 rooms that exist
are renamed once, with `roomRenames` rows; saved stamps follow `roomRenames` as painted cells do. Nothing a
player sees changes.

#487 (same change for `find_houses` rooms) is designed but not landed. This ticket does not need it and
uses the same key form, `<Prefix><Host>_<x>_<y>`.

## Approach

- **Key = `<Prefix><Host>_<x>_<y>`**, `(x, y)` the door cell in the host (the cell the transporter sits on,
  each generator's `door`). `KonbiniMarket2` -> `KonbiniMarket_12_24`, `DonTakoteOsaka` ->
  `DonTakoteOsaka_15_16`, `ShrineTokyo1` -> `ShrineTokyo_30_20`.
- **Display names keep their wording and their door-order number** (`7-Eleven · Asakusa 3`): only the key
  is fixed, as in #487.
- **Migration: rename in place, then prove the generators agree.** A one-off script (not committed) renames
  the keys in `config.json`, the transporters into them and the `tiled/` maps (`git mv`), and writes the
  `roomRenames` rows; the generators with the new formula must then be a no-op.
- **Stamps**: `Shop.load` passes the saved card through `roomRenames`, reusing the chain-following rule of
  `AchievementManager.applyRenames` (pulled out as one static). `vending:<room>` ids follow too.
- **The stamp card's order is held.** It lists `Stamps.stores(config)` in config (key) order, which today is
  door order within a host; the new keys sort as strings (`_12_24` before `_7_29`), which would list
  Asakusa's stores 2, 5, 1, 3, 6, 4. `Stamps.stores` sorts a host's stores by the number in their names.

Two commits: (A) the stamp rename, code and tests only; (B) the keys, the rename and every reference.

## Changes

### Commit A: saved stamps follow `roomRenames`

- `src/AchievementManager.js`: new `static renamedKey(key, renames)` holding the loop now inside
  `applyRenames` (follow `renames` while it has the key, stop on a key already seen; returns the last key);
  `applyRenames` calls it. Behaviour unchanged.
- `src/Energy.js` `Stamps`, beside `clean`:
  `renamed(stamps, renames)` returns a new `{ id: 1 }` map with every id under its current key: a store id
  is `AchievementManager.renamedKey(id, renames)`; `vending:<room>` is `'vending:' + renamedKey(room, renames)`.
  Two stamps that end on one id are one. With no table the map comes back equal. Header comment: a stamp
  follows its room through `roomRenames` (#531).
- `src/Shop.js` `load`: `this.stamps = Stamps.renamed(Stamps.clean(raw.stamps), (this.scene.config || {}).roomRenames);`
  (`scene.config` is absent in the unit-test Shop). No write on load: `load` renames again every time, and
  every later `save()` writes the renamed card.
- `tools/tests/room-renames.test.js`, new tests (file header says stamps too):
  - "saved stamps move to their store's new key (#531)": `Stamps.renamed` on
    `{ KonbiniMarket2: 1, DonTakoteOsaka: 1, 'vending:Old': 1, KonbiniMachi1: 1, 'vending:Market': 1 }` with
    `{ KonbiniMarket2: 'KonbiniMarket_12_24', DonTakoteOsaka: 'A', A: 'DonTakoteOsaka_15_16', Old: 'New' }`
    gives the three renamed (the chain at its end), the two others as they were; an old and a new key
    both stamped become one stamp; `undefined` renames returns an equal map.
  - "Shop.load reads a stamp card saved under old room keys onto the new ones, and the next save writes
    them (#531)": `shopWith({ v: 4, money: 100, stamps: { KonbiniMarket2: 1 } })`, set
    `s.shop.scene.config = { roomRenames: { KonbiniMarket2: 'KonbiniMarket_12_24' } }`, `s.shop.load()`,
    assert `s.shop.stamps`; `s.shop.save()`, assert `s.saved().stamps`.
- `docs/shop-and-economy.md` (stamp card section, save blob line) and the `roomRenames` bullet of
  `docs/landmarks-and-towns.md`: the table carries painted cells (`AchievementManager.load`) **and** the
  stamp card (`Shop.load`, `Stamps.renamed`).

### Commit B: the keys

**1. `tools/interiors.py`**, beside `named`:
```python
def key_of(prefix, host, door):
    """The room key of the interior behind the door on cell `door` of `host`: its kind, its town and that
    cell, nothing else, so adding or removing another building renames no room (issue #531)."""
    return f'{prefix}{host}_{door[0]}_{door[1]}'
```
(If #487 has landed with `generate_houses.key_of`, make that one call this, or use it: one formula.)

**2. `tools/generate_konbinis.py`**
- `find_stores`: `'key': interiors.key_of('Konbini', host, door)`. `ordinal` and the name stay.
- Stale rooms: `re.fullmatch(f'Konbini{re.escape(host)}(\\d+|_\\d+_\\d+)', k)` (the numbered shape too, so a
  room merged in from a branch that still numbers is dropped, not orphaned).
- Docstring: `Konbini<Host>_<x>_<y>`; the room that goes is the removed store's own.

**3. `tools/generate_discount_stores.py`**
- `room_key(host, door)` returns `interiors.key_of('DonTakote', host, door)`;
  `door_transporter(host, door)` loses `ordinal`/`count` (`generate_osaka.py` and `generate_sapporo.py`
  already call it as `(host, store_door)`: no change there); `find_stores` uses `room_key(host, door)`.
- Stale rooms: `re.fullmatch(f'DonTakote{re.escape(host)}(\\d*|_\\d+_\\d+)', k)`.

**4. `tools/generate_shrines.py`**
- `find_halls`: `'key': interiors.key_of(PREFIX, host, (x + dx, y + dy))`. Stale rooms are found by the
  `shrine` marker already. Docstring: `Shrine<Host>_<x>_<y>`, "it is the highest number that goes" removed.

**5. `tools/roomgen.py`** (comments): `SHRINE_PREFIX` comment; `drop_stale` docstring ("a generator that
keys its rooms per town"; a room keyed by its door cell that goes is its own; the renumbering clause stays
true only for `find_houses` rooms until #487).

**6. `config.json`, `tiled/`: the one-off rename** (after 1-5; not committed; safe to re-run, it skips keys
already in the new shape):
```python
# from gamev2/:  python3 - <<'EOF'
import json, re, subprocess, sys
sys.path.insert(0, 'tools')
import interiors, roomgen as rg
cfg = rg.load_config()
renames = {}
for key, room in cfg['rooms'].items():
    m = re.fullmatch(r'(Konbini|DonTakote|Shrine)[A-Za-z]+\d*', key)
    if not m:
        continue
    doors = [(h, t['gridX'], t['gridY']) for h, r in cfg['rooms'].items() if h != key
             for t in r.get('transporters', []) if t['targetRoom'] == key]
    assert len(doors) == 1, (key, doors)
    host, x, y = doors[0]
    assert re.fullmatch(m.group(1) + host + r'\d*', key), (key, host)
    assert 'shrine' not in room or (room['shrine']['host'], room['shrine']['door']) == (host, [x, y]), key
    renames[key] = interiors.key_of(m.group(1), host, (x, y))
assert len(set(renames.values())) == len(renames) and not set(renames.values()) & set(cfg['rooms'])
for old, new in renames.items():          # before save_config, which deletes the map of a room that is gone
    subprocess.run(['git', 'mv', f'tiled/{old.lower()}.tmj', f'tiled/{new.lower()}.tmj'], check=True)
cfg['rooms'] = {renames.get(k, k): r for k, r in cfg['rooms'].items()}
hosts = set()
for host, room in cfg['rooms'].items():
    for t in room.get('transporters', []):
        if t['targetRoom'] in renames:
            t['targetRoom'] = renames[t['targetRoom']]
            hosts.add(host)
left = json.dumps({k: v for k, v in cfg.items() if k != 'roomRenames'})
assert not [k for k in renames if f'"{k}"' in left], 'an old key is still named somewhere in config.json'
cfg['roomRenames'] = {**cfg.get('roomRenames', {}), **renames}
rg.save_config(cfg)
json.dump(renames, open('/tmp/renames-531.json', 'w'), indent=1)
print(len(renames), 'rooms renamed; hosts:', ' '.join(sorted(hosts)))
EOF
```
Expected on `127ede93`: 25 rooms, hosts Asahikawa, Fukuoka, Kanazawa, Market, Nara, Osaka, Park,
SanFranbourne, Sapporo, Sendai, Tokyo, and these `roomRenames` rows:

| old | new | old | new |
|---|---|---|---|
| `DonTakoteMarket` | `DonTakoteMarket_48_29` | `KonbiniOsaka1` | `KonbiniOsaka_12_32` |
| `DonTakoteOsaka` | `DonTakoteOsaka_15_16` | `KonbiniPark1` | `KonbiniPark_25_7` |
| `DonTakoteSapporo` | `DonTakoteSapporo_18_18` | `KonbiniPark2` | `KonbiniPark_34_24` |
| `KonbiniAsahikawa1` | `KonbiniAsahikawa_13_9` | `KonbiniSanFranbourne1` | `KonbiniSanFranbourne_53_27` |
| `KonbiniFukuoka1` | `KonbiniFukuoka_50_18` | `KonbiniSapporo1` | `KonbiniSapporo_39_37` |
| `KonbiniKanazawa1` | `KonbiniKanazawa_20_28` | `KonbiniSendai1` | `KonbiniSendai_39_20` |
| `KonbiniMarket1` | `KonbiniMarket_38_23` | `ShrineFukuoka1` | `ShrineFukuoka_38_30` |
| `KonbiniMarket2` | `KonbiniMarket_12_24` | `ShrineFukuoka2` | `ShrineFukuoka_47_48` |
| `KonbiniMarket3` | `KonbiniMarket_43_28` | `ShrineKanazawa1` | `ShrineKanazawa_45_42` |
| `KonbiniMarket4` | `KonbiniMarket_7_29` | `ShrineMarket1` | `ShrineMarket_44_15` |
| `KonbiniMarket5` | `KonbiniMarket_17_34` | `ShrineNara1` | `ShrineNara_44_30` |
| `KonbiniMarket6` | `KonbiniMarket_48_34` | `ShrinePark1` | `ShrinePark_41_13` |
| | | `ShrineTokyo1` | `ShrineTokyo_30_20` |

Then:
1. `python3 tools/generate_konbinis.py`, `python3 tools/generate_discount_stores.py`,
   `python3 tools/generate_shrines.py` (no host). Each prints only `built` lines (no `shut`, `removed`,
   `deleted`) and leaves `config.json` byte-identical to what the script wrote (compare a copy). A
   `removed` line means the script's cell and the generator's differ: fix that row and map name by hand.
2. `python3 tools/config_to_tiled.py <the 25 new keys> <the 11 hosts>`. `git diff --stat` then shows the 25
   maps as renames (only `gv2room` differs) and the hosts' maps changed only in those doors' `targetRoom`.
   No layer, NPC, name or cell changes; `assets/map` is not rebuilt.

**7. `src/Energy.js` `Stamps.stores`**: after the `map`, sort by the key without its door cell
(`id.replace(/_\d+_\d+$/, '')`, compared with `<`), then by `name` with
`localeCompare(b.name, 'en', { numeric: true })`. The order is exactly today's. Doc comment: "by kind and
town as the keys sort, a town's stores by the number in their names".

**8. References to the old names.** Mechanical: replace each old key with its new key, whole word
(`\b...\b`; from `/tmp/renames-531.json`) in the files
`git grep -lE '\b(Konbini|Shrine|DonTakote)[A-Z][A-Za-z]*[0-9]*\b' -- src tools docs tiled/README.md` lists,
**except** `config.json`, `tiled/*.tmj`, `tools/tests/room-renames.test.js` (its keys are sample data), and
keys that are not rooms and stay as they are: `KonbiniMachi1`, `KonbiniTestTown1`, `KonbiniTown1`,
`ShrineTown1`, `ShrineAsahikawa1`, the bare `Konbini`. `docs/workshop/` at the repository root is left.
That covers `tools/browser/regress.js` (`KonbiniOsaka1`), the docstrings of `generate_fukuoka.py`,
`generate_kanazawa.py`, `generate_osaka.py`, `generate_sanfranbourne.py`, `generate_sapporo.py`,
`generate_sendai.py`, `tools/test_blog_to_npc.py`, about thirty files in `tools/tests/` and the docs.

Then by hand:
- `tools/tests/sapporo.test.js`: the door kinds strip `/(_\d+_\d+|\d+)$/`, not `/\d+$/`.
- `tools/tests/energy.test.js` "every store in config is on it": the ids equal the store keys of config as
  a set (sort both), and Asakusa's six names read `7-Eleven · Asakusa 1` .. `6` in the listed order.
- Any list compared after `.sort()` or in key order: re-sort for the new strings.
- `tools/tests/stale-interiors.test.js` (header comment too: these three kinds lose the room of the building
  that went and rename nothing):
  - `konbinis(c)` matches `^Konbini${host}_\d+_\d+$`; the "numbered in (y, x) order" assertion becomes
    "each key is `Konbini${host}_${x}_${y}` of its door".
  - 7-Eleven test (a host with three or more loses its **first** in door order): `gone` is that store's own
    key; `doorsInto(after, host, 'Konbini')` is the map before less that door; every other store room
    equals its room before except `name`. Then the ticket's case the other way round: put the host room
    back as it was (`c.rooms[host] = before.c.rooms[host]`, write), run the generator again, and
    `s.read()` deep-equals `before.c` (a store added first in door order renames no room).
  - Shrine test (a town with two halls loses its first, the two taken in door order with `byDoor`, not key
    order): `gone` is the first hall's own key; the second keeps its key, its door and its room (equal
    except `name`); one door is left, into it.
  - Discount test: the host is one with a door into a `DonTakote` room; `key` is that door's `targetRoom`.
- Docs, wording about numbering (`git grep -n -i 'renumber\|numbered\|highest number' -- docs tools`):
  `docs/landmarks-and-towns.md` "Konbini interiors per host" (key `Konbini<Host>_<x>_<y>`, the door cell;
  removing a store removes its own room, `removed  KonbiniMarket_48_34 ...`; only the number in the display
  name follows door order), "Shrine worship halls" (`Shrine<Host>_<x>_<y>`; "Removing a hall"), the Sapporo
  line that says the 7-Eleven kept its key through a move (keep "same name"), and the `roomRenames` bullet:
  a row is needed when one of these buildings **moves** to another door cell (old key -> new key), and it
  carries paint and stamps. `docs/shop-and-economy.md`: `DonTakote<Host>_<x>_<y>`.
  `docs/generators-and-checks.md` "When a building goes" and "What happens when its building is removed":
  a generator that keys its rooms per town calls `rg.drop_stale`; the room that goes is the building's own
  (a `find_houses` kind still renumbers until #487). `docs/tokyo-redesign.md` "No room key is renamed":
  the new names; an interior keeps its key while its district-local door cell stays.
- Finish with the same `git grep` (and `-i` for map names): what is left is `roomRenames` in `config.json`,
  `room-renames.test.js` and the sample keys above.

**9. `tools/tests/store-hall-keys.test.js`** (new; a file of its own so it does not collide with #487's
`interior-keys.test.js`):
- "a konbini, a discount store and a worship hall are keyed by their kind, their town and their own door
  cell (#531)", on `realConfig()`: every room whose key starts with `Konbini`, `DonTakote` or `Shrine` has
  exactly one door into it from another room, and its key is `<Prefix><that room>_<gridX>_<gridY>`; a
  hall's `shrine.host` / `shrine.door` say the same; at least 15 konbinis, 3 stores, 7 halls.
- "the stamp card lists a town's stores in the order of the numbers in their names (#531)":
  `Stamps.stores(realConfig())` names, filtered to `7-Eleven · Asakusa`, are `1..6` in order; and the ids
  without their door cell are in non-descending string order.
- "config.json roomRenames carries the numbered store and hall keys to the door-cell keys (#531)":
  `roomRenames.KonbiniMarket1 === 'KonbiniMarket_38_23'`, `DonTakoteOsaka === 'DonTakoteOsaka_15_16'`,
  `ShrineFukuoka2 === 'ShrineFukuoka_47_48'`; `Stamps.renamed({ KonbiniMarket1: 1, DonTakoteOsaka: 1 },
  roomRenames)` has no id in `Stamps.closed(config, ...)`.

## Data and interfaces

- Room keys of konbinis, discount stores and worship halls: `<Prefix><Host>_<x>_<y>`; maps
  `tiled/<lower-case key>.tmj`. Nothing in `src/` or the tools parses these keys beyond `startswith` on the
  prefix (checked), except the new suffix strip in `Stamps.stores`.
- `config.json` `roomRenames`: 25 rows (above). Read by `AchievementManager.load` (paint) and now
  `Shop.load` (stamps). The `gamev2_shop` blob's shape and version do not change.
- `interiors.key_of(prefix, host, door)`; `generate_discount_stores.room_key(host, door)` and
  `door_transporter(host, door)`; `AchievementManager.renamedKey(key, renames)`;
  `Stamps.renamed(stamps, renames)`.

## Tests

While working:
`node tools/test_game.js room-renames energy stale store-hall konbini shrines don-takote shop`.
Before each commit, once: `node tools/test_game.js`. Before commit B also, once each:

```bash
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py      # every generator a no-op, maps in step, no map without a room
python3 tools/sync_cities.py --check
python3 tools/rehearse_blog.py         # Sapporo's and Asahikawa's doors were rewired
node tools/browser/regress.js          # its Family Mart walk names the room
```

In a browser (`node tools/browser/serve.js start`, `stop` after), desktop size and a phone size with
`?touch=1`: with `localStorage.gamev2_shop` holding `stamps: { KonbiniMarket2: 1, DonTakoteOsaka: 1 }` and
`gamev2_painted_tiles` holding cells under `KonbiniMarket2`, load the game, open menu -> Stamp Card: those
two stores are inked, none "since closed", Asakusa's stores read 1 to 6; walk into a konbini, a Dan Takote
and a shrine and back out; buy something and see the saved blob under the new key. Screenshots of the card
into `/work/media/`.

Summary must name the rooms touched (map data is serial): the 25 interiors and the door targets in the 11
hosts.

## Risks and open questions

- **No browser in the design environment.** The regression script is edited and the stamp card must be
  looked at: the ticket needs the `workshop/needs:browser` label for Implementation.
- **A building that moves is a new room.** Numbered keys survived a town being shifted; door-cell keys do
  not. A rebuild that moves a store or hall must add a `roomRenames` row, or its stamp shows as "since
  closed" (it still counts) and its paint is lost. The Tokyo redesign keeps district-local cells, so its
  interiors keep their keys.
- **Other map work in flight** (#487, #505 and the landmark interiors): whichever lands second conflicts in
  `config.json` (`roomRenames`, door targets), `tiled/`, `stale-interiors.test.js` and the doc passages. For
  this change: take the other side's map data and re-run step 6 (it skips renamed keys), then the generators.
- **Stamps saved before an earlier renumbering** are already under another store's key and cannot be told
  apart; the table maps the keys deployed now.
- **Two stamps merging into one** lowers the count by one, and the milestone above it would pay again. It
  cannot happen through these rows (no save holds an old key and its new key: the new keys ship with the
  table), so nothing guards it.
- Display names still follow door order, so adding a store can change another room's `name` (and its map
  file's content), not its key.
