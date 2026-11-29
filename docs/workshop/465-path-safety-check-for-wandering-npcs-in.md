# Path-safety check for wandering NPCs (#465)

Checked against `master` at `ba2946db`; paths are under `gamev2/` unless they start with `docs/workshop`.

## Context

An NPC without `stationary` wanders: `NPCManager.spawnNPC` gives it a box of `npcWanderRadius` (2) cells round
where it was put (cut down to its district in a stitched city, `GameScene.syncNpcPresence`), and every few
seconds it steps to a neighbouring cell if collision allows and the cell is not a doorway
(`NPCManager.atDoorway`: a transporter or a cell beside one). An NPC is solid, so one that walks into a
one-cell lane shuts it. Nothing checks that today: the blog pipeline's "never in the way" rule (`walls_in` in
`tools/blog_to_npc.py`) tests only the cell the author is stood on, and three town tests guard one lane each
(`sapporo.test.js`, `kanazawa.test.js`, `temple.test.js`).

#467 will add townsfolk wanderers to every town. This ticket is the gate for them: `node tools/play.js check`
fails when a wanderer can get in the way, the wanderers that already can are recorded, and nobody is moved.

## Approach

**What a wanderer can stand on, by the game's own rule.** Its *wander cells* are its home cell plus every cell
reached from it by steps to a 4-neighbour that is inside its box, can be walked on, and is not a doorway. The
ticket says "whose box covers"; the check reads that as the cells of the box the game lets it reach, as the
ticket's first sentence does ("can stand on, or box in"). The whole 5x5 box would flag 23 of today's 73 stands
for a door the NPC can never step up to.

**In the way** is judged against where a player can walk with nobody about (`survey(dates, { npcs: false }).reach`).
A wanderer is reported for any of:

| Ticket's case | Rule | Reason text |
|---|---|---|
| a transporter; a cell in front of a door | its home cell is a doorway (the only doorway cell it can ever be on) | `stands in the doorway at X,Y` |
| a walkway edge; boxing a cell in | a wander cell `c` for which the reach round `c` is no longer one walk without `c`: a port of `walls_in`, so the wander cells are held to the rule the pipeline holds the standing cell to (a one-cell lane, the mouth of a dead end or of a one-cell nook, the cell before a door's front cell) | `shuts the way through X,Y X,Y` |
| a shop counter | a wander cell that is the only cell a shop fixture can be bumped from | `takes X,Y, the only cell the <kind> at X,Y is used from` |
| a cell with no walkable neighbour | left to the survey, which already reports it for every NPC (`cannot be walked up to`); not said twice | - |

A shop fixture is the 4-connected run of solid cells of `shop`-group interactions of one kind (a machine's
two tiles, a row of machines, a counter of several tiles: one till), and its front cells are the reach cells
beside it. Standing in front of a counter that has another front cell blocks nothing and is not reported:
the pipeline puts station posts beside the platform machine on purpose.

**Every stand on every surveyed day.** NPCs move by dated state, so the check takes each distinct (room, cell,
name) a non-stationary NPC has on any of `check`'s dates, whoever the session plays as.

**Recorded, not fixed.** Measured with a throwaway script (not in the repository) on the committed world: 73
stands, 6 in the way, all by the second rule, the same stitched and with `--stitch=0`. They go in
`tools/wanderers_known.json` with their reason; `check` reports a wanderer only when it is not there with
exactly that reason, so the shipped world still prints `no problems found` (a unit test and the blog rehearsal
compare that text). A new command, `play.js wanderers`, lists all of them.

**One definition of the box and the doorway.** Two static functions on `NPCManager` hold them; the game and
the model both call them.

**The blog rehearsal leaves the wanderers out.** Its 14 synthetic placements were measured too: 3 can wander
into the way (Palace 30,10 Bailey; Sapporo 25,14 Dylan; Sapporo 22,13 Julia), because the pipeline does not
look at the wander cells. Teaching it to is a change to where posts are placed and is not this ticket
(reported as noticed); until then `rehearse_blog.py` runs `check --no-wanderers`.

Rejected: a separate `check_wanderers.py` (it would re-derive reach, stitching and dated states in Python, all
of which `world-model.js` has from the game's code); putting the findings in `survey().problems` (the Studio
shows those, and has no known list).

## Changes

### 1. `src/systems/NPCManager.js`, `src/GameScene.js`: the two decisions as statics (no behaviour change)

- `static wanderBox(gridX, gridY, radius, within)` returns `{ minGridX, maxGridX, minGridY, maxGridY }`:
  `radius` cells either way, and when `within` (`{ x, y, w, h }`, a district's rectangle) is given, cut down
  to it (`max(min, x)`, `min(max, x + w - 1)`, same for y).
- `static doorway(transporters, gridX, gridY)`: true when a transporter is at Manhattan distance 0 or 1.
  `atDoorway` becomes a call to it with the current room's transporters.
- `spawnNPC` spreads `NPCManager.wanderBox(gridX, gridY, wanderRadius, options.within)` into the `Character`
  config in place of the four literal lines.
- `GameScene.syncNpcPresence` passes `within: member` to `spawnNPC` and drops its four `npc.min/max` lines
  (keep the comment about the district's edge, on the option). The result is the same box.

### 2. `tools/world-model.js`: the check

- Move the cell formula in `npcsIn` (`r.gridX !== null ? r.gridX : this.cx + r.gridOffsetX`, same for y) into
  a small method both it and the new code use.
- `static wanderCells(home, box, free, doorway)`: `home` is `[x, y]`, `free` a Set of `"x,y"`, `doorway` a
  function `(x, y)`. Returns the Set described above (home is always in it).
- `static inTheWay(x, y, free)`: `walls_in`, in JS. The 4-neighbours of the cell that are in `free`; none:
  true. Otherwise flood `free` without the cell from the first neighbour, stopping once every other neighbour
  is found; true when one never is. Say in its comment that it is the pipeline's `walls_in`.
- `static shopFronts(interactions, free)`: from `Interactions.all(..., { group: 'shop' })`, per kind, the
  footprint cells not in `free`, grouped 4-connected; each group is `{ kind, x, y, cells }` with `x, y` its
  first cell in row order (smallest y, then x) and `cells` the Set of `free` cells 4-adjacent to it.
- `wanderers(dates)` (default `[this.date]`), returning findings sorted by `key`:
  1. `reach = this.survey(dates, { npcs: false }).reach`.
  2. For each date in order, each config room, each raw NPC: `resolveNpc(raw, date, this.trips)`; skip null
     and `stationary`. No `as` filter and no drinking-opponent filter. Keep the first date per
     `key = "<room> <x>,<y> <name>"` (the room's own cell, as in config).
  3. Per stand: `at = roomManager.resolve(room, x, y)`, `free = reach[at.room]` (none: skip),
     `member = memberOf[room].member` when `at.room !== room`, `box = NPCManager.wanderBox(at.x, at.y,
     config.game.npcWanderRadius, member)`, `doorway` over `rooms[at.room].transporters`. Skip a stand whose
     home has no 4-neighbour in `free` (the survey's case). Then the three rules in the table's order; the
     second tests only wander cells that are in `free`; fixtures are computed once per runtime room, with
     `this.config.rooms[at.room] || {}` as the room config, `this.cells` as `sizeOf` and `Shop.VENUES`.
  4. A finding: `{ room: at.room, x: at.x, y: at.y, where: "<room> <x>,<y>", key, name, date, why, text }`.
     `why` is the reasons joined with `; `; cells in it are in the home room's own coordinates (runtime cell
     minus `at` plus the home cell), a list sorted by x then y and joined with spaces; the doorway's cell is
     the first matching transporter in room order. `text` is `<name> can get in the way (<date>): <why>`.
  `NPCManager` is a global here like `RoomManager`; the Studio does not load it and does not call this.

### 3. `tools/play.js`

- Add `systems/NPCManager.js` to the load list (before `world-model.js`). The known list is read from
  `path.join(__dirname, 'wanderers_known.json')` when a command needs it, whatever `--config` is.
- Lift `check`'s `line` helper to module scope so both commands print a finding the same way
  (`Market 26,17 (TokyoCity 132,17): Bailey can get in the way (2025-11-01): shuts the way through 24,18 26,16`).
- `check(w, args)`: unless `args` has `--no-wanderers`, after the stitched survey and lint lines and before
  the `--stitch=0` pass, push the line of every `w.wanderers(dates)` finding whose `known[key] !== why`.
  Only the world `check` was started in is asked (not the `--stitch=0` copy).
- `wanderers [room]...`: every finding (of the named home rooms, or all), each line ending ` (known)` when it
  matches the known list, then `N in the way, M known (tools/wanderers_known.json)`; `nobody who wanders can
  get in the way` when there is none; throws (exit 1) like `check` when one is not known. Uses the same dates
  as `check`.
- `help`: a line for `wanderers`, and `check`'s line names the wanderers and `--no-wanderers`.

### 4. `tools/wanderers_known.json` (new)

See Data and interfaces. Write it from the implemented command's output, not from this file; the six expected:

| key | first day | why |
|---|---|---|
| `LakeBiwa 34,12 Dylan` | 2025-11-04 | `shuts the way through 35,12 36,12` |
| `Market 26,17 Bailey` | 2025-11-01 | `shuts the way through 24,18 26,16` |
| `Osaka 21,18 Damian` | 2025-11-15 | `shuts the way through 19,18` |
| `Sendai 49,14 Damian` | 2025-10-27 | `shuts the way through 48,13` |
| `Tokyo 32,21 Bailey` | 2025-11-04 | `shuts the way through 33,22 34,22` |
| `Toyama 35,8 Julia` | 2025-11-04 | `shuts the way through 35,9 36,9 37,9` |

Toyama's is a one-cell promenade with about ten cells beyond it; the other five are mouths of one- or two-cell
nooks. If the implementation finds a different list, find out why before recording it, and say so in the summary.

### 5. `tools/rehearse_blog.py`

`game_view` sends `check --no-wanderers`; the check's label and the docstring say so, with one comment: the
pipeline stands authors by `walls_in` on the standing cell only, so a rehearsed author may wander into the way.

### 6. `tools/test_game.js`

Add `systems/NPCManager.js` to `worldWith`'s load list.

### 7. Docs

- `docs/tools-play-test-studio.md`: a paragraph: what `check` asks of wanderers (the three rules and the
  survey's), wander cells, the known list and when a line leaves it, `wanderers`, `--no-wanderers`.
- `.claude/skills/play-game/SKILL.md`: a row in "Asking questions" (`Who can wander into the way?` ->
  `wanderers [room]...`), wanderers in the list under "Checking a change" (that paragraph's "NPCs are checked
  for the current date only" is out of date: `check` surveys every content and trip day; correct it), a clause
  on "NPCs do not wander" (`wanderers` says where they could go), `NPCManager.js` in "How it stays honest".
- `docs/architecture.md`, the `npcWanderRadius` line: name `NPCManager.wanderBox` / `doorway` and the check.
- `docs/maps-and-rooms.md`, the `npcs` bullet: `stationary` keeps an NPC on its cell; anyone else wanders and
  is held to `play.js check`'s wanderer rule; place a new one in open ground.
- `docs/blog-pipeline.md`: in "Never in the way", that the rule is on the standing cell and `check` also looks
  at the wander cells; in the rehearsal bullet, `check --no-wanderers`.

## Data and interfaces

`tools/wanderers_known.json`:

```json
{
  "about": "Wanderers who could already get in the way when the check was added (#465). `node tools/play.js wanderers` prints each with its reason; `check` passes one only while its reason is exactly the one here. Take a line out when its NPC is moved or the map opened up. A new NPC is moved to open ground, not added.",
  "known": {
    "Market 26,17 Bailey": "shuts the way through 24,18 26,16"
  }
}
```

Keys sorted. No `config.json`, map or schema change; no NPC moves. New on the command line: `play.js wanderers
[room]...` and `play.js check --no-wanderers`. New in code: `NPCManager.wanderBox`, `NPCManager.doorway`,
`spawnNPC`'s `within` option, `WorldModel.wanderCells` / `inTheWay` / `shopFronts` / `wanderers`.

## Tests

New `tools/tests/wanderers.test.js` (made-up rooms in the main context like `world-model-lint.test.js`'s, with
`if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js')` first; dates passed in):

1. **A wanderer in a doorway, one in open ground** (the ticket's test). A room with a wall along row 0, one
   transporter in it, open floor below, a way in. A wanderer on the cell under the transporter: one finding,
   `why` starts `stands in the doorway at` and also has `shuts the way through` its own cell. A wanderer in the
   middle of the floor: none. The same doorway NPC with `stationary: true`: none. A wanderer two cells under
   the door: none (its wander cells leave out the door's front cell).
2. **A gap, a counter, a sealed cell.** A wall across the room with one open cell: a wanderer two cells from
   it is reported with that cell; moved out of reach of it (three cells away), not. A `white-vending-machine`
   tile on a collision cell walled on three sides: a wanderer whose cells take in its one front cell is
   reported with `the only cell the vending at`; with a second front cell opened, not. A wanderer walled in
   on all four sides: no finding from `wanderers`, and `survey` says `cannot be walked up to`.
3. **The statics.** `wanderCells` on a hand-made Set (box edge, doorway cell and a wall each stop it);
   `inTheWay` on the pipeline's own cases (middle of a one-cell lane, mouth of a dead end: true; open ground,
   a cell beside a wall: false); `shopFronts` groups two touching machine cells into one fixture.
4. **The committed world holds only the recorded wanderers**: `worldWith(true).world.wanderers(
   WorldModel.surveyDates(config))` as `{ key: why }` deep-equals `wanderers_known.json`'s `known` (so a new
   offender and a stale line both fail), and no finding belongs to a `stationary` NPC.
5. **The command**: with a scratch `--config` (as the `#188` test builds one) holding a wanderer beside its
   door, `check` exits 1 and names it, `check --no-wanderers` prints `no problems found`, `wanderers` exits 1
   and lists it without `(known)`.

In `tools/tests/npcs.test.js`: `NPCManager.wanderBox` (plain, and cut down by a `within` on each side) and
`doorway`; and `spawnNPC` with a stub `Character` on `ctx` (removed in `finally`, as the test above it does
with `Phaser`) and a stub scene, asserting the box the `Character` is given with and without `within`.

Existing tests that must still pass unchanged: `play.js check exits 1 when it lists problems...` (the shipped
world still prints `no problems found`), the `atDoorway` tests, `temple.test.js`.

Run, from `gamev2/`: `node tools/test_game.js wanderers npcs lint temple` while working; then once each:
`node tools/test_game.js`, `node tools/play.js check`, `python3 tools/rehearse_blog.py` (about 90 s; its
script changed), `python3 tools/test_blog_to_npc.py`. `check_generators.py` and `sync_cities.py --check` are
not affected (no map or config change) but are cheap to run. Nothing a player sees changes, so no browser
regression; `src/` changes are the refactor in section 1, covered by the `npcs.test.js` cases.

## Risks and open questions

- **`check` gets slower**: one more survey without NPCs plus the rules, about 2 s on top of about 7.5 s
  (measured: survey 1.3 s, rules 0.4 s), and the same again in the one unit test that runs `check` on the
  shipped world. If that matters, the survey can be given back from one pass later; not now.
- **Nooks count.** Five of the six recorded wanderers shut only a one- or two-cell nook. That is `walls_in`'s
  rule and the ticket's "box in", and it keeps the rule one sentence; the cost is that #467 must stand
  townsfolk where no wander cell is a nook's mouth (67 of 73 of today's stands already are such). If the owner
  finds it too strict, the knob is a minimum size for what is cut off; not added without being asked.
- **A new blog post can turn `check` red** (Checks is a signal, it does not gate the deploy) until the
  pipeline looks at the wander cells: about one placement in five does in the rehearsal. The way out for such a
  post is `blog_to_npc.py --rehome`. Reported as noticed.
- **Not modelled**: other NPCs (two wanderers closing a two-cell lane between them), a streetcar standing at a
  stop, a wanderer standing on the cell a door or train puts the player on. None is in the ticket.
- **The known list is matched on the reason text**, so a map edit beside one of the six changes its line and
  fails `check` until the line is updated: intended (what the NPC blocks changed), but it is one more thing
  a town rebuild near Market's temple steps, Toyama's waterfront or the other four can trip.
- **`GameScene.syncNpcPresence` has no unit test.** Its edit is one option passed and four lines removed; the
  browser regression is not required for it, and Implementation may have no browser.
