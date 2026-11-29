# Design: architect diagram minigame, the pure rules and their unit tests (#490)

All paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code; nothing was
prototyped. The press counts below are worked out by hand from the rules, not measured.

## Context

The Software Architect (`Career.JOBS`, #459) still plays the engineer's arrow row. #461 gives the job its
own game, drawing a system diagram that matches a spec; Workshop split it in two. This ticket is part 1:
the decision code only, with no Phaser and no wiring. #491 puts it in the Career overlay.

Outcome: a new pure module, `src/ArchitectDiagram.js`, that makes a shift's tickets from a `rand`, holds a
board and its moves as plain data, and judges a board against a spec; and `tools/tests/career-architect.test.js`.
Nothing a player sees or plays changes: every job still plays the arrow row.

## Approach

**What the clock allows decides the game.** The clock is fixed: `Career.clockMs(level.len, focus)` is 20,
20, 25, 30, 35, 40 s for five tickets, so 4 to 8 s a ticket. Drawing a whole diagram with a cell cursor costs
about six presses a link, which no level's clock pays for. So a ticket is **a diagram that is nearly right,
and a spec**: the board starts as the spec's diagram with one or two **defects**, and the player finds and
fixes them. Three kinds of defect, each about five presses to fix:

- `link`: a link of the spec is not drawn.
- `cut`: a link that is not in the spec is drawn.
- `box`: a box of the spec is not on the board (it waits in the tray), and so its one link is not drawn.

This makes the three failures the ticket names (a missing box, a wrong or missing link, an extra link) real
states of play, uses all the moves it asks for (place, move, link), and keeps the pace near the arrow row's
one press a second.

**One action key.** The game has arrows and SPACE/ENTER only (ESC clocks off). Arrows move a cursor over
the grid; the action key does everything else by where the cursor is and whether a box is held (below).

**A module of its own**, written like `src/Energy.js` (`const X = { ... }` of pure functions that call each
other as `ArchitectDiagram.f`, a header comment with the rules, `window.ArchitectDiagram` at the end), not
more statics on `Career`: `Career.js` is 660 lines and #491 adds the overlay side to it. It reads `Career`
only inside functions (`Career.TICKETS`), so load order does not matter.

**No retries anywhere in generation**, so it ends and has no duplicates under any `rand`, a constant one
included (`career.test.js` uses `() => 0` and `() => 1`): names and kinds are dealt by splice
(`Career.names`' way), a shift's box sets differ by construction, and every "none to pick" case falls
through to another kind of defect.

**Links are generated between neighbouring cells**: the diagram is grown on the grid, each new box in a
free cell beside the box it links to. So a start board never has a line passing through a third box, and a
fix is always short.

## Changes

### `src/ArchitectDiagram.js` (new)

Data shapes (plain JSON; nothing is ever mutated, every function returns new objects):

```js
link key   'api|db'              // ArchitectDiagram.link(a, b): the two kinds, smaller first, joined by '|'
spec       { name, boxes: ['api', 'db', 'web'], links: ['api|web', 'db|web'] }   // both lists sorted
board      { cols, rows, cursor: { x, y },
             boxes: [{ kind, x, y }],    // on the grid, one a cell at most
             links: ['db|web'],          // sorted keys, both ends on the grid
             tray:  ['cache'],           // kinds still to place; the first is the next one
             held:  null }               // or the kind of the box picked up
ticket     { spec, board }               // board: the start board
```

Constants:

- `COLS: 4`, `ROWS: 3`, `HOME: { x: 1, y: 1 }` (where the cursor starts: no cell is more than 3 steps away).
- `KINDS: ['web', 'api', 'db', 'cache', 'queue', 'auth', 'cdn', 'worker']` (the box labels; `/^[a-z]+$/`, 6
  characters at most).
- `STEP: { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }` (keys are `Career.DIRS`).
- `SHAPES`, one row for each `len` of the ladders (comment: tune here, the tests hold the pace):

  | len | boxes | defects | kinds |
  |---|---|---|---|
  | 3 | 3 | 1 | `link` |
  | 4 | 4 | 1 | `link`, `cut` |
  | 5 | 5 | 1 | `link`, `cut`, `box` |
  | 6 | 6 | 1 | `link`, `cut`, `box` |
  | 7 | 6 | 2 | `link`, `cut`, `box` |
  | 8 | 7 | 2 | `link`, `cut`, `box` |

  `boxes` must stay under `KINDS.length` (the no-duplicates rule below needs it).
- `TICKET_NAMES` (the style of `Career.TICKET_NAMES`: lower case, ASCII, 40 characters at most, `word: text`),
  in this order: `design: the checkout flow`, `rfc: split the monolith`, `adr: one more queue`,
  `design: login, but with a cache`, `rfc: put the monolith back`, `review: who calls the database`,
  `design: the upload pipeline`, `adr: no more direct db access`, `rfc: microservices, but fewer`,
  `review: the diagram from 2019`, `design: search, third attempt`, `adr: a cdn in front of everything`,
  `rfc: the worker that never sleeps`, `design: auth for the new app`, `review: why are there two queues`,
  `adr: boxes and arrows, version 2`.

Small helpers:

- `pick(list, rand)`: `list[Math.min(list.length - 1, Math.floor(rand() * list.length))]`.
- `deal(list, n, rand)`: `n` of `list`, no two the same, by splicing a copy (the body of `Career.names`).
- `link(a, b)`, `ends(key)` (`key.split('|')`).
- `shape(len)`: the `SHAPES` row with the largest `len` not over the one given; the first row for less.
- `boxAt(board, x, y)`: the box in that cell or null.
- `cells(cols, rows)`: every cell `{ x, y }`, row by row (y, then x). "Row order" below means this.

Generation:

- `shift(len, rand)` → `Career.TICKETS` tickets. In this order of `rand` draws:
  1. `names = deal(TICKET_NAMES, Career.TICKETS, rand)`.
  2. `deck = deal(KINDS, KINDS.length, rand)`, the shift's shuffle.
  3. Ticket `i` is `ticket(names[i], kinds, shape(len), rand)` with `kinds` the `shape.boxes` kinds from
     position `i` round the deck (`deck[(i + j) % deck.length]`). Windows of the same length under the
     deck's length that start at different places are different sets, so **no two tickets of a shift have
     the same boxes**, whatever `rand` says.
- `ticket(name, kinds, shape, rand)` → `{ spec, board }`:
  1. **Grow.** The first kind goes in `pick(cells(COLS, ROWS), rand)`. Each next kind: list every
     (placed box, free cell beside it) pair, placed boxes in the order placed and each one's cells in the
     order up, down, left, right; `pick` one; the kind goes in that cell and links to that box. (The list
     is never empty while there are fewer boxes than cells.)
  2. `spec = { name, boxes: kinds sorted, links: the keys sorted }`.
  3. **Defects**, `shape.defects` times: `kind = pick(shape.kinds, rand)`, then
     - `box`: from the boxes on the board with exactly one spec link, that link still drawn and no other
       link drawn to them (in `spec.boxes` order), `pick` one: it leaves the board for the end of the tray
       and its link is undrawn. None to pick: go on as `cut`.
     - `cut`: from the pairs of boxes on the board that the spec does not link, that are not linked on the
       board, and whose cells touch at a side or a corner (`|dx| <= 1 && |dy| <= 1`; pairs in `spec.boxes`
       order, `i < j`), `pick` one and draw it. None: go on as `link`.
     - `link`: from the spec's links still drawn (in `spec.links` order), `pick` one and undraw it. None:
       nothing.
  4. `board = { cols: COLS, rows: ROWS, cursor: a copy of HOME, boxes (in spec.boxes order, the tray's
     left out), links sorted, tray, held: null }`.

  A defect never undoes another, so a start board needs exactly `shape.defects` fixes and never matches.

Moves (each returns **the same object** when nothing changes, so the overlay can skip a repaint, as
`Career.choose` returns `pick`):

- `move(board, dir)`: the cursor one cell along `STEP[dir]`, stopping at the edges; an unknown `dir` or an
  edge is no change.
- `act(board)`, the action key, by what is under the cursor:

  | held | under the cursor | result |
  |---|---|---|
  | nothing | a box | that box is held |
  | nothing | an empty cell, tray not empty | the tray's first box is placed there, **and is held** |
  | nothing | an empty cell, tray empty | no change |
  | a box | that box | let go |
  | a box | another box | the link between the two is toggled (drawn if absent, undrawn if drawn); let go |
  | a box | an empty cell | the held box moves there, its links with it; let go |

  A placed box is held because it always needs a link next (a tray box's link is never drawn): place, step,
  act. A placed box goes on the end of `boxes`; a moved one keeps its place in the list.

Judging:

- `judge(spec, board)` → `{ match, have, of, missing: { boxes, links }, extra: { boxes, links } }`.
  Positions, the cursor, the tray and `held` are ignored. `missing` is what the spec has and the board
  does not, `extra` the other way (kinds and link keys, in the order of the list they come from).
  `of = spec.boxes.length + spec.links.length`, `have = of - missing.boxes.length - missing.links.length`,
  `match` is nothing missing and nothing extra. A wrong link is one missing and one extra.

A reference player (for the tests here, and for #491's browser run to press real keys from):

- `solve(spec, board)` → the list of inputs (`'up' | 'down' | 'left' | 'right' | 'act'`) that brings the
  board to a match, or `null` when no moves can (a box on the board or in the tray that the spec lacks, or
  a spec box in neither). Not the shortest, but short. It plays its inputs through `move` and `act` on a
  working board as it goes, so it cannot disagree with them:
  1. A box held: go to it, `act`.
  2. Each extra link (`judge` order): go to its end nearer the cursor, `act`, go to the other, `act`.
  3. While the tray is not empty: `k` is its first box, `partner` the other end of the first spec link of
     `k` whose other end is on the board. Go to the free cell nearest the cursor among those beside
     `partner` (none, or no partner: the nearest free cell of all), `act`; then go to `partner` and `act`,
     or with no partner `act` again to let go.
  4. Each link still missing (`judge` again): nearer end, `act`, other end, `act`.

  "Go" is the steps along x, then along y. "Nearest" is by steps (`|dx| + |dy|`), ties to the first in row
  order; for a link's ends, ties to the first in the key.

Worked example, to pin in the tests (`rand = () => 0`, `shift(3, rand)[0]`): name
`design: the checkout flow`; `web` at (0,0), `api` at (0,1) linked to `web`, `db` at (1,0) linked to `web`;
`spec.boxes` `['api', 'db', 'web']`, `spec.links` `['api|web', 'db|web']`; the defect undraws `api|web`;
board boxes `api (0,1)`, `db (1,0)`, `web (0,0)`, links `['db|web']`, tray `[]`, cursor (1,1), `held` null;
`judge` says `have` 4 `of` 5; `solve` is `['left', 'act', 'up', 'act']`. The five tickets' boxes are
`api db web`, `api cache db`, `cache db queue`, `auth cache queue`, `auth cdn queue`. If the code gives
something else, it has left the orders written above.

The pace, by hand (the tests hold it): from `HOME` a `link` fix is at most 5 presses (2 to the nearer end,
act, 1, act), a `cut` or a `box` at most 6. So a one-defect shift is at most 30 presses on a 20 to 30 s
clock. A two-defect ticket is about 10, at most 18.

### `index.html`

`'src/ArchitectDiagram.js',` in the script list, on the line before `'src/Career.js',` (the rules before
their user, as `Energy.js` is before `Shop.js`).

### `tools/test_game.js`

`'ArchitectDiagram.js'` in the list of sources it loads, before `'Career.js'`. Nothing else.

### `tools/tests/career-architect.test.js` (new)

See Tests.

### Docs

- `docs/architecture.md`, after the `src/Career.js` entry: `src/ArchitectDiagram.js` - the rules of the
  Software Architect's diagram game (tickets from a `rand`, the board and its moves, judging; pure
  functions, no Phaser); not played yet, the overlay is #491.
- `docs/shop-and-economy.md`, the "To add a job" bullet of the Career section: after "A job's own game
  instead of the arrows is #460 and #461", one sentence: the architect's rules are in
  `src/ArchitectDiagram.js` (tests: `career-architect.test.js`) and no shift plays them until #491.
  #491 writes the player's guide.

No change to `src/Career.js` or any other source, to config, maps or art.

## Data and interfaces

No save, config or schema change. The new global is `ArchitectDiagram`. What #491 is expected to call:
`shift(level.len, Math.random)` as a shift begins (`ticket.spec.name` is the ticket's name line), `move` /
`act` on presses, `judge(spec, board)` after each `act` (`match` merges the ticket; `have` / `of` and the
`extra` counts are the progress), and `solve` from the browser regression. The clock, pay, bonus and
settling stay `Career.clockMs`, the level's `pay` / `bonus` and `Career.settle`, untouched.

## Tests

`tools/tests/career-architect.test.js`, in the shape of `career.test.js` (`module.exports = ({ test,
assert, game }) => { ... }`; `plain` to bring values out of the vm's realm before `deepStrictEqual`; a
`seeded(list)` rand and an LCG as there). Every test name starts `architect:` (names are unique across
files). Rands for the generation tests: `() => 0`, `() => 0.999999`, `() => 1`, two short `seeded` lists
and an LCG run 200 shifts for each `len` 3 to 8.

1. **Deterministic**: the same seeded rand twice gives deep-equal shifts; the worked example above, in full.
2. **A shift's shape**: `Career.TICKETS` tickets; five different names, all from `TICKET_NAMES`, which
   holds the style rule (`/^[a-z]+: [ -~]+$/`, 40 at most, lower case, no repeats, at least 16); no two
   tickets with the same `{ boxes, links }`; every `len` on the architect's ladder
   (`Career.job('architect').levels`) has its own `SHAPES` row, `shape(2)` is the first and `shape(30)` the
   last; `boxes < KINDS.length` in every row.
3. **Every ticket is well made**: boxes are `shape.boxes` different `KINDS`; links are `boxes - 1`, between
   spec boxes, and connect them all; the start board is inside the grid with one box a cell, links between
   boxes on the board, tray kinds in the spec and not on the board, cursor at `HOME`, nothing held; every
   board link, and every spec link whose ends are both on the board, joins cells that touch (side or corner);
   `judge` says no match, and `missing.boxes.length + missing.links.length + extra.links.length` is
   `shape.defects` plus the tray's length (a `box` defect is a box and its link). Under the LCG each kind
   of defect turns up at the levels that allow it, and `len` 3 only ever has `link`.
4. **Judging** on hand-written specs and boards: the spec's own diagram matches, wherever the boxes sit and
   whatever the cursor, the order of the lists or `held` are; a missing box does not (and is named in
   `missing.boxes`); a wrong link does not (one missing, one extra); an extra link does not (`have === of`,
   `extra.links` has it); an extra box does not; `have` / `of` count up as parts are added.
5. **Moves**: each row of the `act` table, one case each; `move` in the four directions and stopped at the
   four edges; a no-change move or act returns the very object it was given; no move changes the board it
   is given (`JSON.stringify` before and after).
6. **Moves keep the board inside the grid**: from generated start boards, 500 inputs each drawn by the LCG
   from the four directions and `act`; after every one the cursor and every box are inside `cols` x `rows`,
   no two boxes share a cell, links are sorted, unique and between boxes on the board, `held` is null or a
   box on the board, and the kinds on the board plus the tray are the same set as at the start.
7. **Every ticket can be finished with the moves, at the clock's pace**: for every generated ticket, play
   `solve(spec, board)` through `move` / `act`: it ends in `judge(...).match`; a one-defect ticket takes at
   most 6 inputs and a two-defect one at most 18; for each architect level, the inputs of all the LCG's
   shifts are on average at most 2 for each second of `Career.clockMs(level.len, 0)`. `solve` is `null` for
   a board with a box the spec lacks, and `[]` for a board that already matches with nothing held.

If 7 fails on pace, lower `SHAPES` (fewer defects or boxes); do not raise the limits.

Run, from `gamev2/`: `node tools/test_game.js architect` while working (it also runs the existing career
tests with "architect" in their names), then the full `node tools/test_game.js` once before committing
(its build tests cover the new line in `index.html`). No browser run is needed: nothing a player sees
changes. Put the measured average inputs a second for each level in the summary, for #491.

## Risks and open questions

- **Nobody has played it.** Whether one fix in 4 s (two in 7 s at the top) reads as fair is a guess from
  press counts; reading the spec is not in them. `SHAPES` is the one place to tune and #491, which plays it
  in a browser, should expect to. Erring easy is safe: a clean shift pays the same in every job.
- **How the spec is shown is #491's**, and it sets the difficulty more than `SHAPES` does: as text
  (`web - api`, up to six links) it is a reading puzzle, as a small picture it is spot the difference. The
  rules do not keep a layout for the spec; a picture would need one.
- **A frame's input is not judged here.** The d-pad sends two keydowns for a diagonal and one for a thumb
  rolling off (`Career.press` rule 4); whether a diagonal moves the cursor twice or not at all is for #491
  to decide with touch in hand, over `move` and `act`.
- **A link the player draws between far boxes can pass through a third box.** Start boards never have one;
  moving a box (the last row of the `act` table) is the player's way to tidy it. It does not affect judging.
- `solve` is greedy; the limits in test 7 are bounds for this solver, not the shortest play.
