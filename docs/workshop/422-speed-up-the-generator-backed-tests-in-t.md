# Speed up the generator-backed tests in the full run (#422)

## Context

Seven tests in `node tools/test_game.js` take 160 s of a 370 s run on the agent image (part 2 of #419). The
ticket puts it down to town rebuilds. Timing each command the tests spawn (scratch project, committed config,
this machine; the agent image is about 1.25 times slower) says otherwise:

| command | time |
|---|---|
| a town generator (`generate_osaka.py`, `_asahikawa`, `_fukuoka`, `_kanazawa`), `generate_shrines.py` | 0.05–0.09 s |
| `--help`, `-h`, an unknown option, any of the four tools | 0.02 s |
| `generate_houses.py` naming one town (any kind, dry or not) | 1.0–1.2 s |
| `generate_pagodas.py` (all / four towns) | 2.8 s / 3.9 s |
| `generate_houses.py --lobbies` | 8.6 s |
| `generate_houses.py --dry-run --lobbies` and eight towns | 9.5 s |
| `generate_houses.py` | 14.8 s |
| `make_worldmap.py --pil` (19 rooms and 3 stitched cities, a `node play.js render` each) | 14.1 s |

Town rebuilds are cheap. The cost is in `generate_houses.find_houses` (which `generate_pagodas.py` also calls):
once per (kind, town) job it calls `blog_to_npc.find_spots(cfg)`, which scans every overworld room (1.0–1.4 s),
and then keeps only the host's spots. `generate_houses.py` with no town runs about 14 jobs, and five of the
seven tests run it. A room's spots depend on no other room: `find_spots` keys both `spots` and `settled` by
`'<room> · <label>'`, and `behind` is per room. Scanning one room alone gave the same entries as the full scan
for the 12 hosts tried, in 0–0.2 s. With the scan held to the host (patched in from outside, config unchanged
after every run): `generate_houses.py` 1.5 s, `--lobbies` 0.8 s, one town 0.12 s, pagodas about 0.5 s.

The world-map test is the other cost: it runs the real `make_worldmap.py --pil` on the whole world.

## Approach

1. **Fix the cause in the generator, output unchanged.** `find_spots` takes an optional list of rooms;
   `find_houses` asks for its host's. No test is narrowed by this, and `check_generators.py` and the
   stale-interior tests get faster too.
2. **Share the re-runs on the committed world** (the ticket's way a). A memoised `rerun(...args)` on the test
   helpers runs a command once per process in a scratch project of its own and keeps the result. The four tests
   that each assert "`generate_houses.py` leaves the committed config as it is" then share one run. This is the
   same assertion: today each command in those loops is asserted to leave the config byte-identical, so each
   already starts from the committed bytes. It is lazy and order-free, so `--reverse` and #421's name filter hold.
3. **Narrow two checks** (the implementer names both in its summary):
   - `--help` test: the closing real run, which only proves the scratch config (committed + `\n`) is one a run
     rewrites, names one town. Same `main` → `apply` → `rg.save_config` path, same assertion.
   - World-map test: a world of the smallest stitched city instead of all 19 rooms, its map drawn first by the
     tool itself. Every branch of `make_worldmap.py --pil` that runs on the committed world still runs (room
     pastes, the stitched-city paste, `sync_cities.check()`), and `cg.check` is unchanged. What moves out of
     this test is "the committed full map is what the tool draws", which `python3 tools/check_generators.py`
     asserts.

The 7-Eleven test (`lobbies.test.js:146`) is not edited: step 1 alone takes it to about 1 s.

## Changes

- `gamev2/tools/blog_to_npc.py` `find_spots(cfg, rooms=None)`: skip a room not in `rooms` when it is given; the
  docstring says a room's spots depend on no other room's, so this is the same entries for those rooms. Default
  behaviour and every other caller unchanged.
- `gamev2/tools/generate_houses.py` `find_houses` (line 535): `bn.find_spots(cfg, [host])`; the `if r == host`
  filter stays.
- `gamev2/tools/test_game.js`: `rerun` after `worldWith`, added to `helpers`; needs `os` and `spawnSync`.
- `gamev2/tools/tests/houses.test.js`
  - no-op test (283): the three commands go through `rerun`, each `status === 0` and `config` equal to the
    committed text; no `scratch`. Add one source check beside the others: `generate_houses.py` matches
    `/bn\.find_spots\(cfg, \[host\]\)/` (a whole-world scan per job is what cost a second each).
  - `--help` test (270): `python(['tools/generate_houses.py', 'Asahikawa'], tmp)` for the real run; the two
    assertions after it stay as written.
- `gamev2/tools/tests/lobbies.test.js` re-run test (272): the six-command loop goes through `rerun`; `dry` reads
  `rerun('tools/generate_houses.py', '--dry-run', '--lobbies', 'Sapporo').stdout` (the loop's own run). The
  Fukuoka steps after it (which build on each other) stay in `scratch`.
- `gamev2/tools/tests/pagodas.test.js` (348) and `shrines.test.js` (441): the four-command "changes nothing"
  loop goes through `rerun`; everything after it (sealed, marker deleted, room deleted) stays in the test's own
  scratch.
- `gamev2/tools/tests/check-generators.test.js` world-map test (173):
  - `city` = the entry of config `cities` with the fewest rooms (HokurikuCity today: Kanazawa, Shirakawago, Toyama).
  - Scratch `config.json`: the committed config with `cities` cut to that one. Scratch `devhouse.world`: the
    committed one with `maps` cut to that city's rooms (by `.tmj` basename, lower case).
  - In the Python snippet, with Pillow: run `tools/make_worldmap.py --pil` in `root` (`check=True`, `TMPDIR`
    the test's tmp, stdout dropped), then paint the patch and call `cg.check([cg.WORLDMAP], root)` as now.
  - The assertion is unchanged: `{ make_worldmap: ['assets/map/world-map.png changed'] }`. The no-Pillow early
    return stays, and the comment says the map is the scratch world's own.
- `gamev2/tools/test_blog_to_npc.py` `test_spots`: for every key of `b.overworld_rooms(cfg)`,
  `b.find_spots(cfg, [key])` equals the full result's entries for that room; `b.find_spots(cfg, [])` is `{}`.
- `gamev2/docs/tools-play-test-studio.md`: one sentence on `rerun` in the `test_game.js` paragraph.

## Data and interfaces

```js
// test_game.js. `python3 <args>` on the committed world, in a scratch project of its own (config.json copied;
// tools, assets and tiled linked; PYTHONDONTWRITEBYTECODE=1), run once per command line and kept.
rerun(...args) -> { status, stdout, stderr, config }   // config: config.json's text after the run; frozen
```

Keyed by `JSON.stringify(args)`; the scratch folder (`gamev2-rerun-` under `os.tmpdir()`) is removed in a
`finally` before returning. For commands on the unchanged world only: a test that edits the config first keeps
its own scratch.

```python
find_spots(cfg, rooms=None)   # rooms: an iterable of room keys, or None for every overworld room
```

No config, map or generated file changes.

## Tests

Run from `gamev2/`, each once:

- `node tools/test_game.js`: passes, same test count as on `origin/master`. Report before and after seconds for
  the seven tests: before from the ticket, after from #421's timing if it has landed, else a `Date.now()` around
  `fn()` that is not committed. Expected after, this machine: `--help` under 1 s, 7-Eleven about 1 s, houses
  no-op, lobbies re-run, pagodas and shrines 0.5–3 s each (whichever runs first pays the 1.5 s shared run),
  world map about 7 s (two tool runs of 3.5 s).
- `python3 tools/test_blog_to_npc.py` and `python3 tools/rehearse_blog.py` (`blog_to_npc.py` is touched).
- `python3 tools/check_generators.py`: passes; `git status` clean afterwards.
- `node tools/play.js check`, `python3 tools/sync_cities.py --check`.

Nothing a player can see changes: no browser regression.

## Risks and open questions

- **A generator edit in a tests ticket.** It is what lets six tests keep every command they run. If
  `find_spots(cfg, [room])` differs from the full scan for any room, the new `test_spots` case fails and the
  change must not land as designed: fall back to steps 2 and 3 alone and say so (sharing still removes four of
  the five 15 s runs).
- **World map still about 7 s.** A one-town world with no city would take about 1.5 s but skips the
  stitched-city paste, so it is not the same code path; not taken.
- **The scratch baseline is drawn through the linked `tools`**, so `play.js` there reads the real project while
  `cg.check`'s copy reads the scratch one. Both drew the same picture when tried (`cg.check` returned `{}` before
  the patch). If that ever differs, copy `tools` into the scratch root instead of linking it.
- **#421 edits `test_game.js` at the same time**: the `helpers` line may conflict; keep the edit to the helper
  block and one name.
