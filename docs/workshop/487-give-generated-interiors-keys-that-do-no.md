# 487: generated interiors get keys that do not depend on their neighbours

All paths are under `gamev2/`; commands run from `gamev2/`. Read from the code; the counts and the rename
table were taken from the committed `config.json` with a throwaway script, nothing was prototyped.

**This branch is 33 commits behind `origin/master`** (branch base `5b667910`, master read at `085c1efa`), and
master has since opened and renumbered shops (#470-#478: Osaka is `ShopOsaka1..9` there, `1..4` here). The
facts below are master's. The code this design changes is the same text on both.

## Context

`tools/generate_houses.py` `find_houses` gives every front it finds the key `{prefix}{host}{n}`, `n` being its
place in the town's (door y, door x) order. Opening a front that sorts earlier renames every later room
(#472 pushed Osaka's crab house from `ShopOsaka1` to `ShopOsaka2`), which breaks every test and doc that names
a room and leaves a player's saved "Paint the board" cells (`gamev2_painted_tiles`, keyed by room key) under
another room. Houses, tower lobbies and shops are numbered this way, and so are pagodas
(`generate_pagodas.py` calls `find_houses` with its own kind row).

Outcome: the key is a function of the front's own town and door cell only. The rooms that exist are renamed
once, `config.json` `roomRenames` (#486) carries saved paint across, and nothing a player sees changes.

## Approach

**Key = `{prefix}{host}_{x}_{y}`**, `(x, y)` the front's first door cell as its door table gives it
(`h['all_doors'][0]`, not `h['door']`, which becomes the second door of a pair when the first may not open).
`ShopOsaka2` becomes `ShopOsaka_30_16`. This is the form the ticket suggests and the one #486's tests already
use. The family is left out: one front per door cell, so it adds nothing and would rename the room when art is
renamed.

**All four kinds that `find_houses` names change** (House, Lobby, Shop, Pagoda): it is one line they share, and
houses and lobbies renumber the same way (the parent ticket #482 names them). Gating it to shops would be a
flag on the `KINDS` row and leave the defect in the rest; not chosen.

**The display name keeps its wording and its number.** `find_houses` keeps counting `n` and stores it as
`h['n']`; the names that took the number out of the key (`House · Sendai 2`, `Lobby · Shinjuku 9`,
pagodas) take `h['n']`. Shops are named by their own per-type ordinal already. So a room's `name` can still
change when a neighbour opens; only the key is fixed.

**Migration: rename in place, then prove the generators agree.** A one-off script (not committed) renames the
room keys in `config.json`, the transporters that lead into them and the `tiled/` maps (`git mv`, so tile ids
and history are kept), and writes the `roomRenames` rows. The generators, run afterwards with the new formula,
must then be a no-op. This loses nothing that lives in the old rooms (a plain regenerate would rebuild them
under the new keys and drop the old rooms as stale, with any NPC a generator does not make), and the no-op
is the check that the script and the formula agree.

Konbini, discount-store, shrine and devhouse rooms are numbered by their own generators, not by
`find_houses`: unchanged.

## Changes

### 0. Bring the branch up to master first

`git merge origin/master` (no conflict: the branch only adds this file). The rename table must map the keys
that are deployed, and those are master's, not this branch's. Every step below is written to be re-run on
whatever tip that gives.

### 1. `tools/generate_houses.py`

- Beside `seed_of`, add
  ```python
  def key_of(prefix, host, door):
      """The room key of the interior behind the front whose first door cell is `door`: its kind, its town
      and that cell, nothing else, so opening or removing another front renames no room (issue #487)."""
      return f'{prefix}{host}_{door[0]}_{door[1]}'
  ```
- `find_houses`, where `n += 1` is: `h['n'] = n` and `h['key'] = key_of(K['prefix'], host, h['all_doors'][0])`
  (replacing `h['key'] = f"{K['prefix']}{host}{n}"`).
- `find_houses`, the last line that names by kind: `interiors.named(cfg, K['label'], host, h['n'] if n > 1 else None)`;
  its comment says "its number in door order", not "the number in its key".
- `find_houses` docstring: the dicts carry `n`; the key is the kind, town and first door cell; `n` is only
  for the display name. Module docstring: `House<Town><n>` / `Lobby<Town><n>` / `Shop<Town><n>` become
  `House<Town>_<x>_<y>` etc., and "numbered" goes from the lists of what the kinds share.

### 2. `tools/generate_pagodas.py`

- `apply`: `p['key'][len(PREFIX + host):]` becomes `p['n']`. Docstring: `rooms.Pagoda<Host>_<x>_<y>`.

### 3. `tools/roomgen.py` (comments only)

- The four `*_PREFIX` comments (`rooms.House<Town><n>` ...) take the new shape. `drop_stale`'s docstring stays
  true (konbinis and shrines still number); add that a `find_houses` room is keyed by its door cell.

### 4. `config.json`, `tiled/`: the one-off rename (run once, after steps 1-3, not committed)

```python
# from gamev2/:  python3 - <<'EOF'
import json, subprocess, sys
sys.path.insert(0, 'tools')
import roomgen as rg
cfg = rg.load_config()
KINDS = {'house': rg.HOUSE_PREFIX, 'lobby': rg.LOBBY_PREFIX, 'shop': rg.SHOP_PREFIX, 'pagoda': rg.PAGODA_PREFIX}
renames = {}
for key, room in cfg['rooms'].items():
    for marker, prefix in KINDS.items():
        m = room.get(marker)
        if m and key.startswith(prefix):
            renames[key] = f"{prefix}{m['host']}_{m['door'][0]}_{m['door'][1]}"
assert len(set(renames.values())) == len(renames) and not set(renames.values()) & set(cfg['rooms'])
for old, new in renames.items():          # before save_config, which deletes the map of a room that is gone
    subprocess.run(['git', 'mv', f'tiled/{old.lower()}.tmj', f'tiled/{new.lower()}.tmj'], check=True)
cfg['rooms'] = {renames.get(k, k): r for k, r in cfg['rooms'].items()}
for room in cfg['rooms'].values():
    for t in room.get('transporters', []):
        t['targetRoom'] = renames.get(t['targetRoom'], t['targetRoom'])
left = json.dumps({k: v for k, v in cfg.items() if k != 'roomRenames'})
assert not [k for k in renames if f'"{k}"' in left], 'an old key is still named somewhere in config.json'
cfg['roomRenames'] = {**cfg.get('roomRenames', {}), **renames}
rg.save_config(cfg)
json.dump(renames, open('/tmp/renames.json', 'w'), indent=1)
print(len(renames), 'rooms renamed in', sorted({cfg['rooms'][n][m]['host'] for n in renames.values() for m in KINDS if cfg['rooms'][n].get(m)}))
EOF
```

It takes the cell from each room's marker (`{host, door}`); on master every marker's `door` is its front's
first door cell (checked for all 78). Then, in this order:

1. `python3 tools/generate_houses.py` and `python3 tools/generate_pagodas.py` (no town: everything there is).
   Both must print only `built` / `skipped` / `not a ...` lines, no `removed`, `shut` or `deleted`, and leave
   `config.json` byte-identical to what the script wrote (compare a copy). If a room is `removed`, its marker
   door was not the front's first cell: use the key the generator printed for that row and fix its
   `roomRenames` row and map name by hand.
2. `python3 tools/config_to_tiled.py <every new key> <every host>` (the values of `/tmp/renames.json` and the
   hosts the script printed). The moved maps are re-seeded in place; the hosts' maps change only in the
   `targetRoom` of those doors.

Expected on master `085c1efa`: 78 rooms (23 House, 24 Lobby, 28 Shop, 3 Pagoda) in 13 hosts: Asahikawa,
Fukuoka, Kanazawa, Karuizawa, Market, Osaka, Palace, Park, SanFranbourne, Sapporo, Sendai, Shinjuku, Toyama.
For example `ShopOsaka1..9` -> `ShopOsaka_19_16`, `_30_16`, `_6_37`, `_10_37`, `_15_37`, `_34_37`, `_39_37`,
`_41_37`, `_45_37`; `HouseSendai2` -> `HouseSendai_17_33`; `LobbyShinjuku1` -> `LobbyShinjuku_6_11`;
`PagodaPark3` -> `PagodaPark_34_17`. `roomRenames` ends with exactly those rows. No layer, NPC, name or
transporter cell changes: `git diff --stat` shows the maps as renames, and `assets/map` is not rebuilt.

### 5. References to the old names

Mechanical first: replace each old key with its new key (whole word, from `/tmp/renames.json`) in every file
`git grep -lE '\b(House|Lobby|Shop|Pagoda)[A-Z][A-Za-z]+[0-9]+\b' -- src tools docs studio editor` lists,
**except** `config.json`, `tiled/`, and `tools/tests/room-renames.test.js` (its old-style keys are the test's
own sample data). `docs/workshop/` at the repository root is the record of past designs: leave it. That covers
`src/Shop.js` (comments), `tools/browser/regress.js`, the generator docstrings (`generate_osaka.py`,
`generate_kanazawa.py`, `generate_karuizawa.py`, `generate_shinjuku.py`, `generate_ramen_bar_art.py`),
`tools/test_blog_to_npc.py`, about two dozen files in `tools/tests/`, and the docs.

Then by hand, what a word-for-word replace cannot do:

- **Ranges and shapes**: `ShopOsaka3..9`, `LobbyShinjuku1-9`, `ShopMarket1` / `2`, `ShopKanazawa1..4` and the
  like (write the rooms out, or say "the nine `ShopOsaka_<x>_<y>` rooms"); `House<Town><n>`,
  `Lobby<Town><n>`, `Shop<Town><n>`, `Pagoda<Host><n>` in `docs/landmarks-and-towns.md`, `src/Shop.js`
  and the tools.
- **Wording about numbering** (`git grep -n -i 'renumber\|door order\|moved up'`): in
  `docs/landmarks-and-towns.md` the House interiors, Shop floors, Tower lobbies and Pagodas sections and the
  Osaka history lines; `docs/buildings-and-street-props.md`; `docs/shop-and-economy.md`;
  `docs/generators-and-checks.md` ("When a building goes": a `find_houses` room that goes is its own, the
  rest keep their keys); the header comments of `arcade`, `kanazawa-whisky-bar`, `shogi-parlour`,
  `shop-clerks`, `osaka` and `asahikawa` tests that say keys renumber. Say once, in "House interiors": the key
  is `<Prefix><Town>_<x>_<y>`, the front's first door cell (#487); only the number in the display name
  follows door order.
- **The `roomRenames` bullet** in `docs/landmarks-and-towns.md`: opening a front no longer renames anything;
  a row is needed when a building's door **moves** to another cell (a town rebuild), old key -> new key. The
  same in `docs/tokyo-redesign.md`, whose "no interior key is renamed" line lists numbered keys: an interior
  that stays on its door cell keeps its key, one that moves needs a row.
- **Tests that hold the old shape**:
  - `houses.test.js`, `lobbies.test.js`: `/^House[A-Z][A-Za-z]+\d+$/` (and Lobby) become
    `/^House[A-Z][A-Za-z]+_\d+_\d+$/`; `HouseSendai1` (the skipped house, never a room) is
    `HouseSendai_40_31`.
  - `stale-interiors.test.js`: `houseTown` is any town with three or more houses (drop the `1..n` test).
    When the first house is demolished, the room and map that go are **its own**
    (`House${host}_${x}_${y}` of `doors[0]`), every other door leads into the key it had, the `shut` line
    says it led into that same key, and the other rooms differ from before only in `name`. The dry-run and
    symlink tests name that key instead of the last number.
  - Any list compared after `.sort()`: string order of the new keys is not door order
    (`LobbyShinjuku_11_11` sorts before `LobbyShinjuku_6_11`).
- Finish with the same `git grep` (and once with `-i` for lower-case map names): what is left must be
  `roomRenames` in `config.json`, `room-renames.test.js`, and other generators' rooms (`KonbiniPark1`,
  `ShrinePark1`, `DevhouseTokyo1F`, ...).

### 6. `tools/tests/interior-keys.test.js` (new)

- **"an interior's key is its kind, its town and its front's door cell (#487)"**, on `realConfig()`: for every
  room with a `house`, `lobby`, `shop` or `pagoda` marker, the key matches
  `^<Prefix><marker.host>_(\d+)_(\d+)$`; `[x, y]` is `marker.door`, or `marker.door` is `[x + 1, y]` (a pair
  whose first door is shut); the host has a transporter on `marker.door` into the key; and no room key
  matches `/^(House|Lobby|Shop|Pagoda)[A-Za-z]+\d+$/`.
- **"taking one shopfront away renames no other shop room (#487)"**: one `python3 -c` from `gamev2/` (as
  `generator-blocks.test.js` spawns its snippets) that loads the committed config with `rg.load_config()`,
  takes `{first door cell: key}` of `gh.find_houses(cfg, 'Osaka', 'shop')`, then sets
  `gh.KINDS['shop'] = dict(K, doors={all but the sprite of the front that is first in door order})` and takes
  it again. Assert the second is not empty, is the first less that front, and every key in it equals the
  committed room's. (With the numbered keys this fails: it is the ticket's case in reverse.)
- `room-renames.test.js` needs no change: its third test now holds 78 real rows.

## Data and interfaces

- Room keys of generated houses, lobbies, shops and pagodas: `<Prefix><Host>_<x>_<y>` (maps
  `tiled/<lower-case key>.tmj`). Nothing in `src/` or the tools parses a room key (checked: the prefix tests
  in `roomgen.py` are `startswith`, the runtime only lower-cases a key for its map file).
- `find_houses` dicts gain `n` (place in door order among the fronts that got a key).
- `config.json` `roomRenames`: one row per renamed room. `AchievementManager.load` (#486) moves saved paint.
  No other save is keyed by these rooms (stamps are for stores only, and none of these rooms has a vending
  machine).
- `Career.where` sorts lobbies by key: the order of towns is unchanged (no host name is a prefix of
  another), and its first entry is still Fukuoka's lobby at (17,18), which `regress.js` uses.

## Tests

While working: `node tools/test_game.js interior-keys room-renames houses lobbies pagodas stale shop osaka`.
Before committing, once each:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py      # every generator a no-op, maps in step, no map without a room
python3 tools/sync_cities.py --check
python3 tools/rehearse_blog.py         # Hokkaido hosts' doors were rewired
node tools/browser/regress.js
```

By hand, the ticket's check: comment out one row of `roomgen.SHOP_DOORS` for an Osaka front (or add one for
a shut front), run `python3 tools/generate_houses.py --dry-run --shops Osaka`, see every other `built` line
keep its key, and put the row back.

In a browser (`node tools/browser/serve.js start`, stop it after): walk into Osaka's shops through their
doors and back out, at desktop size and a phone size with `?touch=1`; with a saved
`gamev2_painted_tiles` holding cells under an old key (`ShopOsaka2`), reload and see them under
`ShopOsaka_30_16` in storage. Screenshots into `/work/media/`.

One commit: `gamev2: ... (#487)`. Name the 13 hosts and "every House, Lobby, Shop and Pagoda room" in the
summary: map data is serial.

## Risks and open questions

- **Other map work in flight** (#505 Shinjuku rebuild, #528 shop clerks, #467, the landmark interiors):
  whichever lands second conflicts in `config.json` and `tiled/`. For this change the resolution is to take
  the other side's files and run section 4 again; tests on other branches that name `ShopOsaka<n>` need the
  new keys.
- **A building that moves is a new room.** Numbered keys survived a town being shifted; door-cell keys do
  not. A rebuild that moves a house, tower, shop or pagoda (#505-#508 do) must add `roomRenames` rows, or
  saved paint in those rooms is lost. This is the ticket's chosen trade.
- **Paint saved before #470-#478** is already under the wrong Osaka and Asahikawa rooms (those renumberings
  landed with `roomRenames` empty) and cannot be told apart; the table maps the keys deployed now.
- **Display names still follow door order**, as the ticket asks, so opening a front can still change another
  room's `name` (and so its map file's content), not its key.
- If the tip has a marker whose `door` is not its front's first cell, step 4.1 shows it (`removed`); the fix
  is given there.
