# Design: the Architect's shift plays the diagram game (#491)

All paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code; nothing was
prototyped. Two facts were checked in Chromium: the room the shift's panel has today at 1280x960 and 844x390
(`/work/media/491-design-shift-today-*.png`), and that a tap on a Phaser rectangle of this overlay (a desk
row) lands at 844x390 and 390x844 when aimed through `scene.uiScale.project`.

## Context

The Software Architect (`Career.JOBS`, #459) still types the engineer's arrow rows. Part 1 (#490) put the
rules of its own game in `src/ArchitectDiagram.js` (a ticket is a spec and a nearly-right board with one
or two defects; `move`, `act`, `judge`, `solve`), with nothing playing them. This ticket wires them into the
Career overlay for the architect only: same ready screen, clock (`Career.clockMs`), ticket counter, pay,
bonus, result and settling (`Career.settle`, one save at the end). The Engineer's and Designer's shifts do
not change.

## Approach

**The spec is a small picture, not text.** The clock gives 4 to 8 s a ticket; reading up to six `a - b`
lines and checking each takes longer than that. So the ticket shows two diagrams side by side: the spec
(small, grey, not playable) on the left and the board on the right, drawn in the same cells, so a defect
is a difference you can see. The rules keep no layout for the spec, so `ticket()` gains `plan`, the cells
the diagram was grown in (one line there).

**A job row says which game it plays**: `game: 'diagram'` on the architect's row, and small branches in
`begin`, `act`, `paint` and `paintRow` hand the shift over. #460 (the Designer, being built on another
branch) does the same with `game: 'layout'`, `layout` / `layouts`, `actLayout` and `paintLayout`; the names
here (`tickets`, `board`, `setBoard`, `paintDiagram`, `diagram`) do not collide with them. Whichever lands
second has a small merge in those four methods; where a placement is free (the regress checks, the docs
section) it is chosen below to stay clear of #460's.

**Keys go through `Career.read`, as now; one new pure rule turns a frame into cursor steps**
(`ArchitectDiagram.steps`). #490 left the d-pad to this ticket: a touch on a diagonal moves the cursor
diagonally (one cell each way), and on the touch pad a direction that goes down while one across it is
still held is dropped (a thumb rolling round the pad; `Career.press` rule 4's case). On a keyboard that
second press counts: fast typing overlaps keys. The overlay tells the rule which with `Hints.touch(scene)`.

**The board takes a click or a tap on a cell**, the way the desk's rows do: one interactive rectangle a
cell with a `pointerdown` handler. The cursor goes to that cell and acts, so a link is two taps. The
on-screen d-pad, A and B work with no code here: `TouchControls` synthesizes the keys. Nothing asks whether
the device has touch.

**Nothing is a miss.** A wrong link costs the presses to undo it, nothing else; the only flash is `MERGED`.
A progress line (`4 of 5 drawn · 1 too many`, from `judge`) says what is still off.

## Changes

### `src/ArchitectDiagram.js`

- Header comment: played by the Career overlay (#491), not "not played yet"; `ticket { spec, board, plan }`.
- `ticket()` returns `{ spec, board, plan }`, `plan: spec.boxes.map(k => ({ kind: k, x: at[k].x, y: at[k].y }))`
  (every spec box in the cell it was grown in; the boxes on the start board sit in their plan cells).
- `RULES: 'make the diagram match the spec: link two boxes, cut a link, place a missing box'` (the ready
  screen's line; names no key, so it is not a hint).
- `steps(dirs, held, pad)` -> the directions the cursor moves this frame (`dirs` went down this frame,
  `held` were down already, as `Career.read` gives them; `pad` is "the touch pad is in use"):
  1. no direction: `[]`;
  2. more than two, or two opposite (`Career.OPPOSITE`): `[]`;
  3. with `pad`, drop each direction that has one across it (neither it nor its opposite) in `held`;
  4. what is left, in `dirs` order: one step, or two for a perpendicular pair.
- `frame(board, { dirs, held, confirm }, pad)` -> the board after one frame: each of `steps(...)` through
  `move`, then `act` when `confirm` (the moves first). The same object when nothing changed.
- `tap(board, x, y)` -> outside the grid, the same board; else `act` of the board with its cursor on
  `(x, y)` (the same board object is passed to `act` when the cursor is already there).
- `progress(spec, board)` -> `` `${have} of ${of} drawn` `` plus `` ` · ${n} too many` `` when
  `judge(...).extra.links.length` is `n > 0`.

### `src/Career.js`

- `Career.JOBS`: the architect's row gets `game: 'diagram'` (no `game` is the arrow row). The comment
  above: the ladders share thresholds and `len` because `len` sets the clock in every game (and the
  diagram's size, `ArchitectDiagram.SHAPES`); a row's `game` names the job's own game.
- Header comment: a paragraph on the architect's shift; `src/ArchitectDiagram.js` and its `index.html` line
  join the "To take it out" list.
- New statics, panel-relative px (the panel is 760 x 490): `Career.SPEC = { x: 36, y: 160, w: 68, h: 44,
  bw: 60, bh: 30 }` and `Career.BOARD = { x: 372, y: 132, w: 88, h: 64, bw: 76, bh: 44 }` (origin, cell,
  box). The board is 352 x 192 (88 x 64 a cell: 59 x 43 CSS px at 844x390), the spec 272 x 132.
- Constructor: `this.tickets = null;` (an architect's shift: its five tickets), `this.board = null;` (the
  board in play; null in a job that types rows), `this.diagram = null;` (what `render` built for it).
- `render()`:
  - `const diagram = Career.jobOf(scene.shop.career).game === 'diagram';` (the overlay is rebuilt every
    time it opens and the job cannot change while it is up). `this.origin = { x: px, y: py };`.
  - The `text` helper takes an optional panel-relative x (default the centre).
  - `clockText` and `statusText`: for a diagram at (172, 336) and (172, 382), under the spec; else where
    they are.
  - After `this.row` is made (so labels draw over it), when `diagram`, build `this.diagram`:
    `spec` and `boxes`, each `max(SHAPES.boxes)` Texts (16px `#9aa7b0`; 18px bold white), `tray`,
    `max(SHAPES.defects)` Texts (18px bold `#9aa7b0`), `specTitle` (`spec`, 16px `#9aa7b0`, at (172, 144)),
    `trayTitle` (`to place`, 16px `#9aa7b0`, at (416, 351)), and `cells`: for each cell of
    `ArchitectDiagram.cells(COLS, ROWS)` a `scene.add.rectangle` over that board cell (fill alpha 0, depth
    2002, scroll factor 0, `setInteractive({ useHandCursor: true })`, `pointerdown` -> `this.tapCell(x, y)`),
    as the desk's rows are made. All pushed to `objs`.
- `begin()`: the lines that make the shift become
  `this.tickets = this.job.game === 'diagram' ? ArchitectDiagram.shift(this.level.len, Math.random) : null;`
  `this.board = this.tickets ? this.tickets[0].board : null;`
  `this.names = this.tickets ? this.tickets.map(t => t.spec.name) : Career.names(Math.random);`
  `this.seq = this.tickets ? [] : Career.sequence(this.level.len, Math.random);`
  (the engineer's two `Math.random` calls keep their order).
- `act()`, the playing part: after `if (esc) return this.finish(false, true);`, one line:
  `if (this.board) return this.setBoard(ArchitectDiagram.frame(this.board, { dirs, held, confirm }, Hints.touch(this.scene)));`
- `tapCell(x, y)` (new): nothing unless `state === 'playing' && this.board`; else
  `this.setBoard(ArchitectDiagram.tap(this.board, x, y))`.
- `setBoard(next)` (new): `next === this.board`: return. `this.board = next`. No
  `ArchitectDiagram.judge(this.tickets[this.merged].spec, next).match`: `return this.paintRow()`. Else
  `this.merged++`; at `Career.TICKETS` `return this.finish(true)`; else
  `this.board = this.tickets[this.merged].board`, `this.paint()`, `this.flash('MERGED', '#5fd38d')` (the
  row's order).
- `paint()`: `rulesText` is `ready && (job.game === 'diagram' ? ArchitectDiagram.RULES : <the arrows' line>)`.
  The playing hint, still one `Hints.text` call: for a diagram
  `'arrows to move    SPACE or click two boxes to link or cut    ESC to clock off'` (touch: `d-pad to
  move    A or tap two boxes to link or cut    B to clock off`), else as now.
- `paintRow()`: after `g.clear()`, `this.paintDiagram(g);` then the arrows only when playing with no board.
- `paintDiagram(g)` (new): nothing without `this.diagram`. `on = state === 'playing' && !!this.board`.
  Hide every label and title and every cell rectangle unless `on`; when `on`, with `t =
  this.tickets[this.merged]`, origins `this.origin` plus `Career.SPEC` / `Career.BOARD`, a cell's centre
  `origin + (i + 0.5) * cell`:
  1. Spec: a 1 px `0x2a333c` frame round the picture; each `t.spec.links` a 2 px `0x9aa7b0`
     `lineBetween` its two `t.plan` centres; each plan box a `0x10161c` `fillRect` (`bw` x `bh`, centred)
     with a 2 px `0x9aa7b0` `strokeRect`, and a `spec` label on its centre.
  2. Board: every cell a 1 px `0x2a333c` `strokeRect`; each `board.links` a 4 px `0x5fd38d` line between
     box centres; each box a `0x1c2630` fill with a 2 px `0x9aa7b0` outline, the held one 3 px `0xffd700`,
     and a `boxes` label on it (white, the held one `#ffd700`); last, the cursor: a 3 px `0xffffff`
     `strokeRect` of its cell inset 2.
  3. Tray: `trayTitle` shown when the tray is not empty; tray box `i` a 2 px `0x4a5560` outline, 76 x 32
     at (372 + 88 x (1 + i) + 6, 335), with a `tray` label.
  4. `noteText`: `ArchitectDiagram.progress(t.spec, this.board)`, shown.
  Labels are placed with `setPosition`, `setText`, `setFill`, `setVisible`; the Graphics calls are
  `fillStyle`, `fillRect`, `lineStyle`, `strokeRect`, `lineBetween` (lines first, so boxes cover their ends).
- `leave()`: `this.tickets = null; this.board = null; this.diagram = null;`.

`finish()`, the clock, the flash, `Career.read`, the desk and the result screen are unchanged: time up and
ESC pay `merged x pay` with no bonus, the fifth merge pays the bonus, one `shop.save()`.

### `tools/browser/regress.js`

No assertion there plays an architect's shift today (`career-shift` is the engineer's, `career-desk` hires
the Designer and the Engineer), so nothing is rewritten; two checks are added.

- `career-architect`, a desktop check **after `station-concourse`** (before `occlusion-fade`: #460 adds its
  check between `career-shift` and `station-concourse`, and `browser-regress.test.js` needs the first
  `Career.MIN_CLOCK_MS *= scale; ...` and the first restore line to stay inside `career-shift`). Keeps and
  restores the save and the two clock constants as `career-shift` does (stretched by `SCALE`). In the first
  lobby, with `s.shop.career = Career.signOn(null, 'architect').career`: bump a lift; the ready screen has
  `ARCHITECTURE`, `Trainee Architect` and `ArchitectDiagram.RULES`, every Text in the panel;
  `regress_architect_ready.png`. SPACE: playing, `career.board` set, the hint `/SPACE or click two boxes/`,
  every visible Text in the panel. Each ticket from `ArchitectDiagram.solve(spec, career.board)`, worked
  out in the page as `[{ input, after: JSON.stringify(board after it) }]`: real keys (arrows and WASD in
  turn through `keyFor`, SPACE and ENTER in turn), each press waited on `JSON.stringify(career.board) ===
  after`, the last of a ticket on `merged` or the result. The first `act` of the second ticket is a real
  mouse click on its cell instead (the cell rectangle's centre through `s.uiScale.project`, then canvas px
  to CSS px by the canvas's bounding rect). `regress_architect_shift.png` mid-ticket. Result: `SHIFT
  COMPLETE`, `5/5 merged`, the wallet up by 80, the saved `career.jobs.architect` `{ merged: 5, shifts: 1,
  earned: 80 }`; `regress_architect_result.png`. Then the clock running out: SPACE (ready), `Career.MIN_CLOCK_MS
  = 1500; Career.ARROW_MS = 100;` in the page, SPACE, wait for the result: `TIME'S UP`, `0/5 merged`, `+¥0`,
  no bonus line, the wallet unchanged, `shifts` 2. ESC leaves, nothing left up, the menu shut.
- `phone-landscape-architect`, **after `phone-landscape-family-mart`** on the same page (d-pad arrows, A and
  B read from the DOM as that check does; `touchEnd` in `finally`; the save restored). A d-pad touch bumps
  the lift, a tap on A starts; the hint is `d-pad to move    A or tap two boxes to link or cut    B to
  clock off`. Ticket 1 by taps on the board: the cells `solve` acts on, each a `page.touchscreen.tap` at
  its projected centre, waited on the board, the last on `merged === 1`. Ticket 2 on the pad: each step a
  held touch on its arrow, A for `act`; before the first step's touch lifts it slides to a diagonal beside
  it, and three frames on the cursor has not moved again. `regress_phone_architect.png`. B: `CLOCKED OFF`,
  the wallet up by two tickets' 24; B again leaves and the menu stays shut.

### Docs

- `docs/shop-and-economy.md`, the Career section:
  - "The jobs" bullet, the one sentence "All three play the arrow game for now (...)": the Engineer and
    the Designer type arrow rows (the Designer until #460), the Architect fixes diagrams (see below); a
    row's `game` says which.
  - "To add a job" bullet: replace "The architect's rules are ... until #491" with a pointer to the new
    section.
  - A new heading **after the Career section's "Tests" bullet**, before "Energy and the stamp card":
    `#### The Software Architect's shift: a diagram to fix (issues #461, #490, #491)`. It covers: the ticket
    (spec picture, board, tray; the three defects; the `SHAPES` table); the moves (the `act` table) and
    that judging ignores positions; nothing is a miss, the progress line; the clock, pay and bonus are the
    shift's own (`Career.clockMs`, the architect's ladder, time up and ESC pay the merged tickets without
    the bonus, saved once); the keys, the click or tap on a cell, and the touch pad (the four rules of
    `steps`, moves before the act in one frame); the press counts (a one-defect ticket at most 6 inputs,
    two taps for a link) and that the Balance table's times are the row game's; the layout and sizes
    (`Career.SPEC`, `Career.BOARD`) and the touch hint; where it lives and how to tune it (`SHAPES`); its
    tests (`career-architect.test.js`, the overlay cases in `career.test.js`, `career-architect` and
    `phone-landscape-architect` in the regression).
- `docs/hud-input-touch.md`, the "A shift at the job" line: in the Architect's shift the arrows move a
  cursor, SPACE/ENTER (A) picks up, places and links, and a click or tap on a cell does both.
- `docs/architecture.md`: the `src/ArchitectDiagram.js` entry says the Architect's shift plays it (the
  `Career.js` entry is left as it is: #460 inserts beside it).
- `tools/browser/README.md`, the opening list: after "a shift at the job in a tower lobby", "an Architect's
  shift of diagrams (with the keys and a click; with taps, the d-pad and A on a landscape phone)".

No change to `index.html` or `tools/test_game.js` (part 1 listed the file), to config, maps or art.

## Data and interfaces

- No save, config or schema change. An architect's shift settles into `career.jobs.architect` as before.
- A `Career.JOBS` row may carry `game` (`'diagram'`; absent is the arrow row).
- `ArchitectDiagram`: a ticket has `plan`; new `RULES`, `steps`, `frame`, `tap`, `progress`.
- `Career`: statics `SPEC`, `BOARD`; instance `tickets`, `board`, `diagram`, `origin`, `tapCell`,
  `setBoard`, `paintDiagram`. `seq` is `[]` in an architect's shift.
- Keys: nothing new. Arrows / WASD (d-pad) move the cursor, SPACE / ENTER (A) act, ESC (B) clocks off; a
  click or tap on a board cell moves there and acts.

## Tests

`tools/tests/career-architect.test.js` (names start `architect:`; header comment updated):

- `plan`: for every generated ticket, each spec box once, in `spec.boxes` order, inside the grid, one a
  cell; every board box in its plan cell; every spec link joins plan cells that share a side. Pin
  `shift(3, () => 0)[0].plan`: `api (0,1)`, `db (1,0)`, `web (0,0)`.
- `steps`, a case each side of each rule: nothing; `['up']`; `['up', 'right']` both; an opposite pair and
  three are `[]`; `['right']` with `up` held is `[]` with `pad` and `['right']` without; with `pad`,
  `['up']` with `down` held, or nothing held, is `['up']`.
- `frame`: moves then act (a direction and `confirm` in one frame acts on the new cell); a frame with
  nothing, and one that changes nothing, return the very board; nothing mutates its input.
- `tap`: equals cursor-there-then-`act`; outside the grid the same board; for every generated ticket,
  tapping the cells `solve` acts on, in order, ends in a match (two taps for a one-defect ticket).
- `progress`: a start board, an extra link (`· 1 too many`), a match.
- `RULES`: at most 82 characters, no key or pointer word (`/SPACE|ENTER|ESC|arrow|click|tap/i`), not
  `Hints.isHint`.

`tools/tests/career.test.js`: `shiftWith`'s stub gets `tickets: null, board: null, origin`, `lineBetween`
on the row, `setPosition` on texts, and for the architect a `diagram` of stub labels and cells (as it
makes `jobRows`); `ticket()` plays `ArchitectDiagram.solve` when there is a board (directions as arrow and
WASD keys in turn, `act` as SPACE and ENTER in turn). The hints test's source check becomes the bare
arrows rules string, and it adds the architect's playing hint in both wordings. New cases:

- a Trainee Architect's clean shift: the ready screen (`ARCHITECTURE`, `RULES`), then `tickets.length` 5,
  `seq` empty, the ticket's name, the progress line, `MERGED` after tickets 1 to 4 with the next ticket's
  start board in play, nothing paid until the end, `+¥60` / `clean shift +¥20`, `jobs.architect`
  `{5, 1, 80}`, one save, First Paycheck, no timer left, the diagram's labels and cells hidden on the result;
- a link that is not in the spec: no flash, `merged` and the money unchanged, `1 too many` on the progress
  line; undone, then the ticket merges; every arrow at once moves nothing;
- the touch pad: W, then D while W is held, moves the cursor up only with touch on, up and right with it
  off; W and D in one frame move it diagonally either way;
- `tapCell`: the two ends of a missing link merge the ticket; on the ready and result screens it does nothing;
- ESC mid-shift pays the merged tickets and no bonus (`CLOCKED OFF`); ESC with SPACE on one frame is the
  ESC; the clock running out after two merges: `TIME'S UP`, `2/5 merged`, `+¥24`, no bonus, one save;
- no press outlives its screen: arrows and SPACE on the ready screen, and an arrow with the SPACE that
  starts, leave `g.board === g.tickets[0].board`; the SPACE that draws the last link does not skip the result;
- `Career.job('architect').game === 'diagram'`, the engineer has none, and an engineer's shift has
  `board === null`, a row of `len` and the arrows' hint and rules.

Run, from `gamev2/`:

- while working: `node tools/test_game.js career architect browser-regress`;
- once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`;
- `node tools/browser/regress.js` (in the container with `REGRESS_TIME_SCALE`, see its README), not beside
  the unit tests; look at the three `regress_architect_*.png` and `regress_phone_architect.png`;
- played by hand (`node tools/browser/serve.js start` / `stop`) at 1280x960 with real keys and the mouse,
  and at 844x390 and 390x844 with real touches (taps on the board, the d-pad, A and B): hire the Architect
  at the desk, a whole shift to the result, a shift left to run out with a ticket or two merged, another
  shift from the result; an Engineer's shift once, to see it unchanged. Screenshots to `/work/media/`.

## Risks and open questions

- **Nobody has played it.** Whether a difference is found and fixed in 4 s is a guess. If a clean shift is
  out of reach at a fair pace, lower `SHAPES` (fewer boxes or defects; part 1's tests hold the bounds); do
  not touch the clock or the ladder, which the other jobs share. Erring easy is safe: a clean shift pays
  the same in every job.
- **Small cells on the smallest phones.** A board cell is about 49 x 36 CSS px at 667x375 and 43 x 31 in
  portrait (390x844). Taps there need checking by hand; the d-pad and A always work. If they are too
  small, widen `Career.BOARD` at the spec's expense, not the panel.
- **The pad rule follows `Hints.touch`**, so with `?touch=1` and a real keyboard an overlapped key press
  is dropped. Only testing does that.
- **#460 touches the same four methods of `Career.js`, the `JOBS` comment and one sentence of the docs.**
  The second to land merges by hand; nothing here depends on it.
- **The regression grows by two checks** of about the size of `career-shift`. If `career-architect` nears
  a check's limit in the container, move the clock-runs-out part into a check of its own after it.
- A link the player draws between far boxes passes behind any box between them (#490's note); it does not
  affect judging, and moving a box tidies it.
