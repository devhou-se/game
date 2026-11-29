# Design: the Designer's shift is a layout game (#460)

All paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code; nothing was
prototyped. The shift overlay was opened once in Chromium at 1280x960 and 844x390 to measure the room the
grid has (`/work/media/460-design-shift-today-*.png`); names, line lengths and the grid's counts below
were checked with a throwaway script.

## Context

The Designer (`Career.JOBS`, #459) has its own ladder and record but still types the engineer's arrow
rows. This ticket gives the job its own game inside the same shift: `Career.TICKETS` tickets, the level's
clock (`Career.clockMs`), the level's `pay` a ticket and `bonus` for a clean shift, settled by
`Career.settle`. The Software Engineer's and the Software Architect's shifts do not change.

Outcome: a Designer's ticket is a small grid with a block and one to three guides. The arrows move the
block a cell a press; SPACE/ENTER snaps it onto the guide that is lit; the last guide snapped merges the
ticket. A snap anywhere else flashes MISALIGNED and the ticket starts again, which costs time and nothing
else, as BUILD FAILED does.

## Approach

**A ticket costs exactly `len` presses, like a row.** The clock is one second a press of the level's
`len` (20 to 40 s for five tickets), so a layout for `len` is `targets` guides and `steps` moves along the
shortest way through them, with `targets + steps = len` (`SHAPES` below). A clean shift is `5 x len`
presses in both jobs: the clock, the terms line and the balance table in the docs hold as they are.

**Only a snap can miss.** Moving is free (the edge stops the block), so the game is "get there, then
commit": what a miss throws away grows with the level, as a row's does. Guides are not numbered: the one
wanted is white (the arrow row's "wanted" box), the ones after it grey, the snapped ones green. Any
shortest path does, so nothing has to be planned ahead.

**The d-pad cannot cost a step it did not mean.** The pad sends two keydowns for a touch on a diagonal and
one more when a thumb rolls off an arrow (`Career.press` rules 2 to 4). The same care here, as one pure
rule (`DesignerLayout.step`): a frame moves the block at most one cell; a direction that brings the block
nearer the lit guide is always taken; one that does not is dropped when it came as half of a diagonal or
with a direction across it still held. No state is needed for it.

**A rules module of its own**, `src/DesignerLayout.js`, in the shape of `src/Energy.js` and of master's
`src/ArchitectDiagram.js` (#490): an object of pure functions that call each other as `DesignerLayout.f`,
plain data never mutated, the same object back when nothing changes. `Career` keeps the overlay: a job row
says which game it plays (`game: 'layout'`), and four small branches hand the Designer's shift to it.

**This branch is 33 commits behind `origin/master`**, which added `ArchitectDiagram.js` next to most lines
this ticket would naturally touch (`index.html`'s list, `tools/test_game.js`'s one-line list, two doc
bullets). Placements below are chosen so the two merge without a conflict; do not "tidy" them.

Words: the ticket flash stays `MERGED` and the result `n/5 merged`: the saved counter, the desk and the
card say "tickets merged" for every job.

## Changes

### `src/DesignerLayout.js` (new)

A **layout** is one ticket and its state, plain JSON:

```js
{ name, cols, rows, start: { x, y }, targets: [{ x, y }, ...],   // the ticket: never changes
  x, y,                                                           // the block
  done }                                                          // guides snapped: targets[done] is the lit one
```

Constants:

- `COLS: 5`, `ROWS: 3`, `CELL: 48` (canvas px: 240 x 144, in the 171 px between the ticket's name and the clock).
- `STEP: { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }`.
- `SHAPES` (comment: tune here; `targets + steps` is the row length, the tests hold it):

  | len | targets | steps |
  |---|---|---|
  | 3 | 1 | 2 |
  | 4 | 1 | 3 |
  | 5 | 2 | 3 |
  | 6 | 2 | 4 |
  | 7 | 3 | 4 |
  | 8 | 3 | 5 |

- `RULES: 'move the block onto the white guide and snap it. a snap off it starts again'` (the ready
  screen's line; names no key, so it is not a hint).
- `TICKET_NAMES` (the rule of `Career.TICKET_NAMES`: `/^[a-z]+: [ -~]+$/`, lower case, 40 at most), in this
  order: `design: make the logo bigger`, `fix: the button is two pixels off`, `layout: centre the div`,
  `design: the hero, but friendlier`, `fix: align the icons to the grid`,
  `layout: the pricing page, version 9`, `review: can it pop more`, `fix: the modal on small phones`,
  `design: final_final_v3`, `layout: more white space`, `layout: less white space`,
  `fix: the footer floats`, `design: one more shade of grey`, `review: the client liked the first one`,
  `fix: kerning on the sign-up form`, `design: empty state for the inbox`,
  `layout: the settings page nobody opens`, `fix: the carousel`.

Helpers: `pick(list, rand)` (`list[Math.min(list.length - 1, Math.floor(rand() * list.length))]`),
`deal(list, n, rand)` (`n` of `list` by splicing a copy, `Career.names`' body), `cells(cols, rows)` (every
`{ x, y }`, y then x: "row order"), `dist(a, b)` (`|dx| + |dy|`), `shape(len)` (the `SHAPES` row with the
largest `len` not over it; the first row for less).

Generation (no retries, so it ends under any `rand`, a constant one included):

- `shift(len, rand)` -> `Career.TICKETS` layouts: `names = deal(TICKET_NAMES, Career.TICKETS, rand)`, then
  `layout(names[i], shape(len), rand)` for each in turn.
- `layout(name, shape, rand)`, in this order of draws:
  1. `legs`: `shape.targets` ones, then `shape.steps - shape.targets` times one more on the leg at
     `pick` of the leg indices. (A leg is 3 at most with `SHAPES` as given.)
  2. `start = pick(cells(COLS, ROWS), rand)`.
  3. For each leg `d`, from the cell before it (the start, then each target): `pick` from the cells in row
     order at `dist` exactly `d` that are not an earlier target of this layout. That is the next target.
     (Every cell of the 5x3 grid has at least two cells at each distance 1 to 3 and at most one is taken,
     so the list is never empty. A later guide may lie on the start cell; the first never does.)
  4. `{ name, cols: COLS, rows: ROWS, start, targets, x: start.x, y: start.y, done: 0 }`.

Play:

- `target(layout)`: `layout.targets[layout.done]` or null.
- `helps(layout, dir)`: a step along `STEP[dir]` stays on the grid and is nearer `target(layout)`.
- `step(layout, dirs, held)` -> the direction the block moves this frame, or null. `dirs` went down this
  frame, `held` were down already (`Career.read`'s; omit `held` and nothing is forgiven):
  1. no direction: null;
  2. more than two, or two opposite ones: null (slapping every key moves nothing);
  3. one of them helps: the first that does, in `dirs` order (a touch on a diagonal moves one cell, the
     useful way);
  4. two, and neither helps: null;
  5. one that does not help, with a direction across it in `held`: null (a thumb rolling round the pad);
  6. otherwise that one: the block may wander.
- `move(layout, dir)`: the block one cell along `dir`; the same object at an edge or for an unknown `dir`.
- `snap(layout)` -> `{ layout, out }`: on the lit guide, `done + 1` and `out` `'snap'`, or `'done'` when it
  was the last; anywhere else (an earlier or later guide included) the block back on `start`, `done: 0`
  and `out` `'miss'`.
- `frame(layout, { dirs, held, confirm })` -> `{ layout, out }`, `out` one of `null`, `'move'`, `'snap'`,
  `'done'`, `'miss'`; the same layout object and `out: null` when nothing changed:
  - no `confirm`: the `step`, moved (`'move'` if the block did).
  - `confirm` on the lit guide: `snap` first; if that was `'done'` return it; else the frame's `step`,
    judged against the new lit guide, is moved too and `out` stays `'snap'`.
  - `confirm` off it: the `step` is moved first, then `snap` there. (A snap and a step in one frame count
    in the order in which the snap scores.)
- `marks(layout)` -> `[{ x, y, mark }]` in drawing order: every target in order as `'done'` (index under
  `done`), `'next'` (index `done`) or `'later'`, then the block as `'block'`.
- `solve(layout)` -> the inputs (`'up' | 'down' | 'left' | 'right' | 'snap'`) that finish it from where it
  stands: for each guide still to snap, the steps along x, then along y, then `'snap'`. For the tests and
  the browser run.

Worked examples to pin (`rand = () => 0`): `shift(3, rand)[0]` is `design: make the logo bigger`, start
(0,0), targets [(2,0)], `solve` `right right snap`; `shift(8, rand)[0]` has start (0,0), targets
[(3,0), (2,0), (1,0)], `solve` `right right right snap left snap left snap`. With `() => 1`,
`shift(3, rand)[0]` has start (4,2), targets [(2,2)]. If the code gives something else it has left the
orders above.

Ends with `if (typeof window !== 'undefined') { window.DesignerLayout = DesignerLayout; }`.

### `src/Career.js`

- `Career.JOBS`: the Designer's row gets `game: 'layout'` (`{ id: 'designer', name: 'Designer', floor:
  'design', game: 'layout', levels: [...] }`); the other two rows are untouched (no `game` is the arrow
  row). The comment above says so, and that a layout costs the presses of a row.
- Header comment: one paragraph on the Designer's shift (a layout a ticket, `src/DesignerLayout.js`, the
  snap, MISALIGNED); `src/DesignerLayout.js` and its `index.html` line join the "To take it out" list.
- Constructor: `this.layouts = null;` (the Designer's shift: its five layouts) and `this.layout = null;`
  (the one in play; null in a job that types rows).
- `begin()`: the three lines that make the shift become
  `this.layouts = this.job.game === 'layout' ? DesignerLayout.shift(this.level.len, Math.random) : null;`
  `this.layout = this.layouts ? this.layouts[0] : null;`
  `this.names = this.layouts ? this.layouts.map(l => l.name) : Career.names(Math.random);`
  `this.seq = this.layouts ? [] : Career.sequence(this.level.len, Math.random);`
  (the engineer's two `Math.random` calls stay in their order).
- `act()`, the playing part: after `if (esc) return this.finish(false, true);`, one line:
  `if (this.layout) return this.actLayout({ dirs, held, confirm });`. Nothing below it changes.
- `actLayout(input)` (new): `const { layout, out } = DesignerLayout.frame(this.layout, input);` no `out`:
  return. `this.layout = layout`. `'miss'`: `this.flash('MISALIGNED', '#ff6b6b')`. Not `'done'`:
  `return this.paintRow()`. `'done'`: `this.merged++`; at `Career.TICKETS` `return this.finish(true)`; else
  `this.layout = this.layouts[this.merged]`, `this.paint()`, `this.flash('MERGED', '#5fd38d')` (the order
  the row's merge uses).
- `paint()`: `const layout = job.game === 'layout';`. `rulesText`: `ready && (layout ? DesignerLayout.RULES
  : 'press the arrows in order. a wrong one fails the build and the ticket starts again')`. The playing
  hint: `layout ? 'arrows to move    SPACE to snap    ESC to clock off' : 'arrows to type    ESC to clock
  off'`, still through the one `Hints.text` call (touch: `d-pad to move    A to snap    B to clock off`).
- `paintRow()`: after the `state !== 'playing'` return, `if (this.layout) return this.paintLayout(g);`.
- `paintLayout(g)` (new), on the same Graphics, centred on `rowGeometry` (`left = x - cols * CELL / 2`,
  `top = y - rows * CELL / 2`): every cell's outline 1 px `0x2a333c`; then `DesignerLayout.marks`:
  `done` a filled `0x5fd38d` square inset 4; `later` a 2 px `0x4a5560` outline inset 4; `next` a 3 px
  `0xffffff` outline inset 4; `block` a `0x10161c` square inset 8 with a `0xffd700` square inset 12 on it
  (the dark ring keeps it apart from a green cell, where it sits after every snap). Only `clear`,
  `fillStyle`, `fillRect`, `lineStyle`, `strokeRect`: the test stub has them.
- `leave()`: `this.layout = null; this.layouts = null;`.

`render()`, `finish()`, the clock, the desk and every static are unchanged.

### `index.html`

`'src/DesignerLayout.js',` on the line **after** `'src/Career.js',` (each reads the other only inside
functions; master's `ArchitectDiagram.js` line is before it, and an insertion there would conflict).

### `tools/tests/career-designer.test.js` (new) and `tools/tests/career.test.js`

`tools/test_game.js` is not edited (master changed its one-line source list). Both files load the module
the way `career.test.js` loads `ShrineVisit.js`: `if (!game('typeof DesignerLayout !== "undefined"'))
vm.runInContext(src('DesignerLayout.js'), ctx, { filename: 'DesignerLayout.js' });` (in `career()` there,
in a helper of its own in the new file). See Tests.

### `tools/browser/regress.js`

- New desktop check `career-designer`, between `career-shift` and `station-concourse` (after
  `career-shift`: `browser-regress.test.js` finds that check's two clock lines by first occurrence; they
  stay where they are, word for word). Keeps and restores the save and the two clock constants as
  `career-shift` does (stretched by `SCALE`). In the first lobby with
  `s.shop.career = Career.signOn(null, 'designer').career`: bump a lift: the ready screen has `DESIGN`,
  `Design Intern` and `DesignerLayout.RULES`, every Text inside the panel; `regress_designer_ready.png`.
  SPACE: playing, `career.layout` set, the hint `/SPACE to snap/`. Each ticket is played from
  `DesignerLayout.solve(career.layout)` with real keys (arrows and WASD in turn through `keyFor`, SPACE and
  ENTER in turn), each press waited on the block's cell, `layout.done`, `merged` or the result. On the
  third ticket, after its first step: `__t.flashed = {}`, SPACE, wait on `__t.flashed["MISALIGNED"] > 0`
  (never on the status line itself); then playing, the block on `start`, `done` 0, `merged` and the money
  as they were; `regress_designer_miss.png`. One `regress_designer_shift.png` mid-ticket. Result: `SHIFT
  COMPLETE`, `5/5 merged`, the wallet up by the Design Intern's 80, the saved `career.jobs.designer`
  `{ merged: 5, shifts: 1, earned: 80 }`; `regress_designer_result.png`; ESC leaves, nothing left up.
- New phone check `phone-landscape-designer`, after `phone-landscape-touch` on the same page (the d-pad's
  arrows and A / B read from the DOM as `phone-landscape-family-mart` does; `touchEnd` in `finally`; the
  save restored). A d-pad touch bumps the lift, A starts, the hint is `d-pad to move    A to snap    B to
  clock off`. The first ticket from `solve`: each step a touch on its arrow; before the first one lifts it
  slides to the diagonal on the side for which `DesignerLayout.helps` is false, and three frames on the
  block has not moved again; `regress_phone_designer.png`; a tap on A snaps and merges. B: `CLOCKED OFF`,
  the wallet up by one ticket's 8; B again leaves and the menu stays shut.

### Docs

- `docs/shop-and-economy.md`, Career section. Master rewrote lines 402 and 403 (the end of the "To add a
  job" bullet): leave lines 399 to 405 alone, the first line of "Tests" included.
  - "The jobs" bullet: replace "All three play the arrow game for now (...)" with: the Engineer and the
    Architect type arrow rows (the Architect until #491), the Designer lines up layouts, a row's `game`
    says which.
  - "A shift" bullet: say that the commit line and row of arrows are the row game's ticket.
  - A new bullet after "Judging", **The Designer's shift**: the grid, the guides and their colours, the
    keys, MISALIGNED, the `SHAPES` table and why `targets + steps = len`, the six rules of `step`, a snap
    and a step in one frame, where it lives (`src/DesignerLayout.js`, `Career.actLayout` /
    `paintLayout`), how to tune it, and its tests (`career-designer.test.js`, the overlay cases in
    `career.test.js`, `career-designer` and `phone-landscape-designer` in the regression).
  - "Balance": one sentence, a layout is `len` presses, so the table holds press for press.
  - "Phones" (lines 396 to 398): the grid's size and the Designer's hint.
- `docs/hud-input-touch.md`, the "A shift at the job" line: in the Designer's shift the arrows move the
  block one cell a press and SPACE/ENTER (A) snaps it; a d-pad diagonal moves it one cell.
- `docs/architecture.md`: a `src/DesignerLayout.js` entry on the line **before** the `src/Career.js` entry
  (master added one after it); the `Career.js` entry is not edited.
- `tools/browser/README.md`: in the opening list, "a shift at the job in a tower lobby" gains "and a
  Designer's shift of layouts (with the keys, and with the d-pad and A on a landscape phone)".

## Data and interfaces

- No save, config, map or art change. A Designer's shift settles into `career.jobs.designer` as before.
- New global `DesignerLayout`. A `Career.JOBS` row may carry `game` (`'layout'`; absent is the arrow row).
- `Career` instances: `layout`, `layouts`, `actLayout`, `paintLayout`. `seq` is `[]` in a Designer's shift.
- Keys: nothing new. Arrows / WASD (d-pad) move, SPACE / ENTER (A) snap, ESC (B) clocks off.

## Tests

`tools/tests/career-designer.test.js`, in the shape of `career.test.js` (`plain`, `seeded`, an LCG); every
name starts `designer:`. Rands for generation: `() => 0`, `() => 0.999999`, `() => 1`, two `seeded` lists,
and an LCG for 200 shifts of each `len` 3 to 8.

1. **Deterministic**: the same seeded rand twice gives equal shifts; the three worked examples.
2. **A shift's shape**: `Career.TICKETS` layouts, five different names from `TICKET_NAMES`, which keeps the
   style rule, no repeats, at least 16; every `len` of `Career.job('designer').levels` has its own `SHAPES`
   row with `targets + steps === len`; `shape(2)` is the first row, `shape(30)` the last; `RULES` is at
   most 82 characters, names no key (`/SPACE|ENTER|ESC|arrow/i`) and is not a hint.
3. **Every layout is well made**: `COLS` x `ROWS`; start and targets inside; `shape.targets` targets, no
   two on one cell, the first not on the start; the legs are each at least 1 and sum to `shape.steps`; the
   block on the start, `done` 0.
4. **The grid has room**: from every cell, at every distance from 1 to the longest leg `SHAPES` can make,
   at least two cells.
5. **`step`**, one case each side of the six rules (block (1,1), guide (3,1)): nothing; `right`; `left`
   and `up` wander; `up + right` is `right`; `up + left` is null; with the guide at (3,0) `up + right` is
   `up`; opposite pairs and three are null; `up` with `right` held is null, with `down` held or nothing
   held is `up`; `right` with `up` held is `right`; `held` omitted forgives nothing.
6. **`move`, `snap`, `frame`**: the four directions and the four edges (the same object back); a snap on
   the lit guide (`'snap'`, then `'done'` on the last), off it, on a guide already snapped and on a later
   one (`'miss'`: block on `start`, `done` 0, targets as they were); `frame` with a snap and a step both
   ways round; a no-change frame returns the very object; nothing mutates what it is given.
7. **`marks`**: a fresh layout, one mid-way, the block on the lit guide; the block is last.
8. **`solve` finishes every generated layout in exactly `len` inputs** through `frame`, `'done'` on the
   last input and not before: so a clean shift is `TICKETS x len` presses at every level, the engineer's
   count.
9. **A walk stays on the grid**: 500 LCG inputs (four directions, pairs, `confirm`) through `frame` from
   generated layouts: the block inside, `done` within `0..targets.length`, the ticket's own fields unchanged.

`tools/tests/career.test.js`: `shiftWith`'s stub gets `layout: null, layouts: null`, and `ticket()` plays
`DesignerLayout.solve(g.layout)` when there is a layout (directions as arrow and WASD keys in turn, `snap`
as SPACE and ENTER in turn). Changed: the #459 "each job keeps its own record" test asserts
`g.layout.targets.length === 1` and `g.seq.length === 0` in place of `g.seq.length === 3`; the hints
test's source check becomes the bare rules string, and it adds the Designer's three lines in both wordings
and both jobs' rules lines on the ready screen. New cases:

- a Design Intern's clean shift: three taps a ticket, MERGED after tickets 1 to 4, nothing paid until the
  end, `+¥40` / `clean shift +¥40`, `jobs.designer` `{5, 1, 80}`, one save, First Paycheck, no timer left;
- a wrong snap at Senior Designer (two guides): the first snapped, SPACE again on it: MISALIGNED, the
  block on `start`, `done` 0, the same layout, `merged` and money unchanged, the line down after
  `FLASH_MS`; every arrow at once moves nothing; then the ticket merges;
- ESC mid-shift pays the merged tickets and no bonus; ESC with a SPACE on the same frame is the ESC; the
  clock running out;
- no press outlives its screen: arrows and SPACE on the ready screen, and an arrow pressed with the SPACE
  that starts the shift, leave `g.layout === g.layouts[0]` and no flash; the SPACE that snaps the last
  guide does not skip the result;
- `Career.job('designer').game === 'layout'`, the engineer has none; an engineer's and an architect's
  shift still have `layout === null`, a row of `len` and the arrows' hint and rules.

Run, from `gamev2/`:

- while working: `node tools/test_game.js career browser-regress build`;
- once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`;
- `node tools/browser/regress.js` (in the container with `REGRESS_TIME_SCALE`, see its README), not beside
  the unit tests; look at the four `regress_designer_*.png` and `regress_phone_designer.png`;
- played by hand (`node tools/browser/serve.js start` / `stop`) at 1280x960 with real keys, and at 844x390
  and 390x844 with `?touch=1` and real touches: hire the Designer at the desk, a whole shift to the result,
  a wrong snap, a clock-off and its result, another shift from the result; an Engineer's shift once, to see
  it unchanged. Screenshots to `/work/media/`.

## Risks and open questions

- **Nobody has played it.** The pace matches the arrow row by presses, not by thought: finding the lit
  guide may be slower than reading an arrow, most of all with two thumbs. If a clean shift is out of reach
  at a fair pace, lower `steps` in `SHAPES` (and the `targets + steps === len` pin with a reason); do not
  touch the clock, which the Engineer shares.
- **`MERGED` and "tickets merged" are kept** for the Designer. Words of its own (`APPROVED`, "signed off")
  would mean per-job counts on the desk, the toast and the card: the owner's call, not needed here.
- **Guides are not numbered.** Only the lit one matters and text in a 48 px cell is small on a phone. If
  play shows people want to see the order, numbers are a painter change.
- **The last press of a ticket is SPACE**, the key that asks for another shift on the result. One press is
  read once, so the result is not skipped; a double tap goes on to the ready screen, where nothing is lost.
- **#491** (the Architect's overlay) is being designed now and branches the same four methods. `job.game`
  is there for it (`'diagram'`); whichever lands second has a small merge in `begin`, `act`, `paint` and
  `paintRow`. The names here (`layout`, `actLayout`, `paintLayout`) were chosen not to collide with a
  `board`.
- After the merge with master the tests' own loader for `DesignerLayout.js` can move to
  `tools/test_game.js`'s list beside `ArchitectDiagram.js`: a tidy, not needed for anything to pass.
