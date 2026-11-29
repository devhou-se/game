# blog_to_npc.py: hold a placement's wander cells to the never-in-the-way rule (#480)

Checked against `master` at `c05ce169`; paths are under `gamev2/` unless they start with `docs/workshop`.

## Context

`tools/blog_to_npc.py` stands a post's author on a cell that passes `walls_in`, but tests only that cell
(`walkable_near`, and through it `area_cell`). The author wanders in the game (`NPCManager`: a box of
`npcWanderRadius` cells, off doorways) and is solid, so they can walk into a lane the pipeline would never have
stood them in. `node tools/play.js check` reports that since #465 (`WorldModel.wanderers`), so a real post placed
like that turns the Checks workflow red, and `rehearse_blog.py` runs `check --no-wanderers` as a stopgap.

Measured on the committed world with the existing command (a scratch config with one NPC on each spot's cell,
`play.js --config=… wanderers`; nothing built): of the 181 ids `all_spots` offers, the cell the first author
gets is in the way for **31** (23 named spots, 8 areas). They are listed at the end; those cells move.

Outcome: the pipeline refuses a standing cell when a wanderer put there could get in the way, by the same rule
as `WorldModel.wanderers`; the rehearsal passes with plain `check`; the two rules are pinned to each other.

## Approach

**Port the rule, cell for cell.** A new `wanders_in_way(cfg, room_key)` returns a test `(x, y) -> bool` that
is `WorldModel.wanderers` for one stand:

- *free* is `walk_region(cfg, room_key)` with nobody taken out (the game's check uses the reach without NPCs;
  `test_city_reach` already pins the two floods to each other). A room with no way in (`None`): never in the way.
- *doorways* are the transporters of the room as the stitched game has them, and the four cells round each: for
  a district of a city, every district's transporters in this room's coordinates, without the seams (a
  transporter whose target is a sibling district; `CityStitcher.build` drops them).
- *box* is `radius` cells either way of the cell, cut to `0..w-1, 0..h-1` for a district of a city (not cut for
  a room on its own). `radius = cfg['game'].get('npcWanderRadius', 0)`: a made-up config without the key gets
  the home cell alone.
- *wander cells* (`WorldModel.wanderCells`): the cell, and every cell reached from it by 4-neighbour steps that
  are in the box, in *free* and not a doorway.
- In the way when: the cell is a doorway; or `walls_in(c, free)` for any wander cell `c`; or a wander cell is
  the only cell a shop fixture is used from (`shop_fronts`, below).

**`walkable_near` refuses such a cell** (`wander=True`, the default), so its three tiers (open, inside a sprite,
under a roof) are all clear of it, and it returns `None` when no cell in range is.

**A post is still placed when nothing is clear.** A skipped post is worse than one `check` reports, so the two
callers that place people give the wander rule up last: `stand_cell` tries `walkable_near` and then
`walkable_near(..., wander=False)`; `area_cell` tries ordinary ground, then road, with the rule, then both
again without it (a clear road cell before an ordinary cell at a bridgehead).

**`find_spots` keeps judging the stand cell alone** (`wander=False`). Its "in the open" test decides which
tile a landmark hangs on; letting it move would move spots between districts (config `districts`' `spots`) and
change which house doors `generate_houses.find_houses` seals: map changes this ticket must not cause. So no
spot id or stand cell changes; only the cell an author is resolved to does.

**Nobody shipped is moved.** The six stands in `tools/wanderers_known.json` stay (moving them is
player-visible; see Risks). One test asserts a shipped cell is where `--rehome` would put it again; it is
restated for a stand on the known list.

Shop fixtures need `Interactions.RULES` in Python. Only the `shop` rules that hold outside an interior matter
(the pipeline never places in an `interior` room): they are copied as a table and a test reads
`src/utils/Interactions.js` to keep the table equal. Sprite sizes come from the `spriteMetadata` anchor, as
`overhead_cells` does (checked: equal to the PNG size the game's tool uses for all 19 shop keys in overworld rooms).

## Changes

### 1. `tools/blog_to_npc.py`

- `sprite_cells(cfg, key)` -> `(w, h)`: the anchor formula now inside `overhead_cells`, which calls it.
- `doorway_cells(cfg, room_key, stitched=False)`: unchanged without the flag (`area_cell` keeps seams out).
  With `stitched=True`: the doorways above, via `city_districts` (a room in no city: its own transporters, all).
- `SHOP_FIXTURES`: `(kind, pattern)` in `Interactions.RULES` order for the rules with `group: 'shop'` and no
  `room`: `vending` `vending-machine`, `counter` `^station-kiosk`, `pub` `^airport-bar`, `stall`
  `^snowfest-stall-drinks`, `bakery` `^chika-shop-bakery`, `kissa` `^chika-shop-kissa`, `standbar`
  `^chika-shop-bar`, `taproom` `^pub-in-bar`, `tasting` `^distillery-in-counter`, `ramen`
  `^susukino-ramen-stall`, `yatai` `^yatai-ramen`, `mos` `^mos-in-(counter|table)`. A key's kind is the first
  whose pattern `re.search` finds. Comment: mirrors `Interactions.js`, pinned by the test.
- `shop_fronts(cfg, room_key, free)` -> the set of cells that are the only cell some fixture is used from
  (`WorldModel.shopFronts` plus the `size === 1` filter), in `room_key`'s coordinates:
  1. For every district of the room's city (or the room alone), every layer, every tile whose key has a kind:
     skip a tile whose city cell lies inside a later-listed district's rectangle (the stitcher gives an
     overlapped cell to the later one); its footprint is `sprite_cells` from the tile's cell; the footprint
     cells not in `free` are the *solid* cells of that kind. Match each key once (a dict), as the JS does.
  2. Per kind, group the solid cells 4-connected; a group's fronts are the `free` cells 4-adjacent to it; a
     group with exactly one front contributes it.
- `wander_cells(home, box, free, doorways)`: the flood above; `box` is `(x0, y0, x1, y1)`; `home` is always in it.
- `wanders_in_way(cfg, room_key)`: builds free, doorways, fronts, the cut and the radius once and returns the
  test. `walls_in(c, free)` is kept in a dict inside it, so each cell is flooded at most once per test built
  (a cell that really cuts a city floods all of it, about 25 ms in Tokyo). Nothing is cached across calls
  (`city_reachable`'s reason: callers edit rooms in place).
- `walkable_near(..., wander=True)`: build the test once per call when `wander` and the region is not `None`;
  in `ok`, after the existing tests, `return not in_way((x, y))`. `wander=False` is today's behaviour exactly.
- `find_spots`: `walkable_near(cfg, room_key, *cell, wander=False) == cell`.
- `stand_cell`: for a landmark, `walkable_near(...) or walkable_near(..., wander=False)`.
- `area_cell`: `for wander in (True, False): for test in (allowed, crowded):` first cell found; else `None`.
- `process_post`: when the placed cell fails `wanders_in_way(cfg, room_key)`, print one more line under the
  placement line: `  nowhere clear of a lane or doorway near here: node tools/play.js wanderers will name it`.
- Docstrings: `walkable_near` (the wander rule and `wander`), `area_cell`, `stand_cell`, `find_spots`, and the
  module docstring's placement paragraphs. `walls_in` keeps its text.

### 2. `tools/rehearse_blog.py`

`game_view` sends `check`; the check's label says `node tools/play.js check`; drop the wanderer sentences from
the module docstring and `game_view`'s. The check "stands within two cells of the landmark's standing cell"
takes `B` of section 4 (and says so); if a rehearsed spot is in `FAR_SPOTS`, its distance.

### 3. `tools/world-model.js`

One line in the comment on `wanderers`: `tools/blog_to_npc.py` `wanders_in_way` is this rule in Python, pinned
by `test_blog_to_npc.py`. No code change.

### 4. `tools/test_blog_to_npc.py`

- `test_not_in_the_way`, new cases on a made-up room with `npcWanderRadius: 2` (the ticket's case). For
  example 20x5: a yard x 0-5, a one-cell lane on row 2 from x 6 to 11, a yard x 12-19, the transporter at 0,0.
  `walkable_near(room, 'A', 4, 2, wander=False) == (4, 2)` (clear by `walls_in`, two cells from the lane at
  6,2); with the rule the result is another cell, more than two cells from the mouth (5,2); with the key
  removed from `game` it is (4,2) again. A vending tile on a collision cell at 18,0 walled at 17,0 and 19,0:
  `shop_fronts == {(18, 1)}` and (18,3) is refused; with 17,0 opened it is accepted. `wander_cells` on the
  JS test's own cells (`wanderers.test.js`, "wanderCells, inTheWay and shopFronts on hand-made cells"): the box
  edge, a doorway and a wall each stop it. `stand_cell` and `area_cell` still return a cell where every cell
  fails the rule and one passes `walls_in` (a one-cell corridor: its dead end), and `walkable_near` returns `None`.
- `SHOP_FIXTURES` pin: the `(kind, pattern)` pairs of every line of `src/utils/Interactions.js` matching
  `{ kind: '…', group: 'shop', pattern: /…/, footprint: true }` (so without `room`) equal the table, in order.
- New `test_wander_pin(cfg)` (needs node, like `test_city_reach`; add it to `__main__`): collect, per id of
  `all_spots`, the cells `stand_cell` gives seven authors one after another, and for each named spot the
  `wander=False` cell too; one always-present NPC (`hidden_base_def` with `present: True`, names `W0`, `W1`, …)
  per distinct (room, cell) in a deep copy of the config written to a temp directory; run
  `node tools/play.js --config=<tmp>/config.json wanderers` (exit 0 or 1); the set of `W` names on lines
  `<room> <x>,<y>[ (<city> …)]: <name> can get in the way` must equal the set for which
  `wanders_in_way(cfg, room)(cell)` is true, both ways, and holds `Market 26,17`. This is the pin for the
  whole rule against the game's.
- `test_spots`: the first-author check splits in two: the `wander=False` cell is within 2 of the stand cell
  (today's assertion), and `stand_cell`'s cell is within `B`. `B` is the largest distance found, at most 5; a
  spot further than 5 goes by name with its distance in a dict in the test (`FAR_SPOTS`) and in the summary.
  The seven-deep loops here and at the end of `test_not_in_the_way` place through `stand_cell`. The sakura
  `in_open` list passes `wander=False` (it mirrors `find_spots`).
- `test_districts`: the five Tokyo-district spots assert `walkable_near(..., wander=False) == cell` (Senso-ji
  temple and the temple gate are among the 31). If a district's first author now lands off ordinary ground
  (`taken[0] in plain`), exempt that district by name there and name it in the summary; do not change the order.
- `test_shipped_whereabouts`, the two "a second `--rehome` leaves the same state" loops: for a stand whose
  `"<room> <x>,<y> <name>"` is a key of `wanders_known.json` (today only Dylan 2025-11-04, LakeBiwa 34,12),
  assert instead that the re-home moves it to a cell `wanders_in_way` passes; the others are unchanged.
- Any other pinned cell that moves: update it to the new cell, never by loosening the rule.

### 5. `tools/tests/pagodas.test.js`

`'Fukuoka · the pagoda': [56, 27]` is one of the 31: pin the new cell (still off the pagoda's doors). Market's
and Park's stay.

### 6. Docs

- `docs/blog-pipeline.md`: "Never in the way" says the rule covers the wander cells (`wanders_in_way`: box,
  doorways, `walls_in` over the walk region, a shop's only front cell), that `find_spots` judges the stand cell
  alone, the order in which `stand_cell` and `area_cell` give the rule up, and the two pins; replace "The rule
  is on the standing cell only … still be reported there". The rehearsal bullet: plain `check`.
- `docs/tools-play-test-studio.md`, Wanderers: drop "(the blog rehearsal does, until the pipeline looks at
  wander cells too)"; add that the pipeline holds placements to the same rule.

## Data and interfaces

No config, map, schema or command-line change; `play.js check --no-wanderers` stays (its unit test uses it).
New in `blog_to_npc.py`: `sprite_cells`, `SHOP_FIXTURES`, `shop_fronts`, `wander_cells`, `wanders_in_way`,
`doorway_cells(..., stitched=)`, `walkable_near(..., wander=)`. No room is touched.

## Tests

From `gamev2/`, once each for the finished code: `python3 tools/test_blog_to_npc.py`,
`python3 tools/rehearse_blog.py` (about 90 s; must pass with plain `check`), `node tools/test_game.js`
(`node tools/test_game.js pagodas wanderers` while working), `node tools/play.js check`,
`python3 tools/check_generators.py` and `python3 tools/sync_cities.py --check` (both must be unchanged:
`find_spots` did not move, so `districts` and the houses did not). No browser: nothing a player sees changes.

Say in the summary: `B` and any `FAR_SPOTS`, the cells the three rehearsed placements moved to, how many of the
31 first-author cells moved, the run time of `test_blog_to_npc.py` before and after.

## Risks and open questions

- **How far the 31 move is not known** (no prototype). If many land beyond 5, the remedy is a `LANDMARKS`
  stand offset or a map edit per spot, which changes `find_spots` and so districts and house doors: not this
  ticket; record them in `FAR_SPOTS` and report.
- **The six shipped stands on the known list** could now each be cleared with `blog_to_npc.py --rehome <NPC>
  <date> "<the same spot>"` and their line removed. That moves people a player sees (browser regression), so
  it is left for the owner to ask for.
- **A fallback placement turns `check` red**, as today, when nothing near a spot is clear; the pipeline log
  says so. Expected to be rare: `walkable_near` searches eleven cells out.
- **Test time**: each `walkable_near` call now scans the room's (or city's) tiles for shop fixtures and floods
  for the cells that cut; `test_blog_to_npc.py` makes a few thousand calls. If it grows by more than about
  30 s, build the test lazily (on the first cell that passes everything else) before anything cleverer.
- **Not modelled**, as in `WorldModel.wanderers`: other NPCs (the flood passes through them), two wanderers
  shutting a two-cell lane, `?stitch=0`. #467's townsfolk are held by `check`, not by this.
- `SHOP_FIXTURES` ignores a non-shop rule that would match the same key earlier in `RULES` (none does today);
  `test_wander_pin` catches a difference at any offered spot.

### The 31 first-author cells in the way today

Named: Fukuoka the pagoda (56,27); Kanazawa the fox statues; LakeBiwa Hikone Castle; Market Senso-ji temple,
the temple gate, the shrine; Nara the deer cracker stall, the shrine, Kasuga Taisha; Okayama the Bizen-ware
stall; Osaka the Dotonbori boat pier, the Dotonbori arch; Palace Tokyo Station (30,10); Sapporo the vending
machines (22,13); Sendai Zuihoden, the pond, the vending machines; Shinjuku the vending machines; Tokyo the
sakura trees, the temple bell, the pond; Toyama the port observation tower, the vending machines.
Areas: Fukuoka Hakata Station; Market Asakusa; Nara Kasuga Taisha; Osaka Shinsekai; Sapporo Station front
(25,14); Sendai Zuihoden; Shinjuku; Shirakawago Far bank and bridge.
Three take a shop's only front cell (the vending machines of Shinjuku and Toyama, Shinjuku's area); the rest
shut a lane or a nook (Sapporo's machines and station front: the lane at 23,11-13).
