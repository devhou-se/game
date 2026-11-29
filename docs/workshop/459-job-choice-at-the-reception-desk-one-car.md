# Design: job choice at the reception desk, one career record per job (#459)

All paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code; nothing was
prototyped. The ladder arithmetic and the line lengths below were checked with a one-line script.

## Context

The reception desk of a tower lobby signs the player on to one fixed job, software engineer
(`Career.signOn`, a toast), and the saved `career` is one record, `{merged, shifts, earned}`. #450 wants
three jobs chosen at the desk. This is part 1 of 3: the choice, three ladders and one record per job. All
three jobs play the existing arrow game here; #460 and #461 give the Designer and the Architect their own.

Outcome: a bump on the desk opens a choice of three jobs; picking one makes it the job held, starts its
record at zero the first time and goes back to it as it was left every other time; the lift, the shift and the
menu's Career card use the held job's ladder; an old save loads as the Software Engineer's record.

## Approach

**Code only**: no map, art, config or generator change.

**The choice is one more screen of the Career overlay**, state `desk` (`idle | desk | ready | playing |
result`), not a new class. `Career` is already in `InputHandler`'s overlay list, reads all its keys in one
place every frame (`Career.read`, #220) and already has the panel; the browser tools already see it
(`__t.overlays()` says `career`, `__t.reset()` leaves it). The desk screen gets the bump rule, the key
swallowing and the phone fitting for nothing.

**Words.** A *record* is `{merged, shifts, earned}`; the *career* is the whole saved blob. Functions that
took "a career" and meant a record now say record.

**The jobs** (`Career.JOBS`, in this order on the desk; `Career.LEVELS` stays the engineer's ladder, unchanged):

| id | name | floor | titles, first to last |
|---|---|---|---|
| `engineer` | Software Engineer | engineering | Intern, Junior Engineer, Engineer, Senior Engineer, Staff Engineer, Principal Engineer |
| `designer` | Designer | design | Design Intern, Junior Designer, Designer, Senior Designer, Lead Designer, Art Director |
| `architect` | Software Architect | architecture | Trainee Architect, Junior Architect, Architect, Senior Architect, Principal Architect, Chief Architect |

Every ladder has the engineer's thresholds and row lengths (`at` 0, 10, 25, 50, 90, 150; `len` 3..8): they
are the arrow game's difficulty, and the game is the same. **A clean shift pays the same in every job**
(¥80, 150, 250, 375, 525, 750), so the balance table in the docs and the ¥11,160 way up hold for all three
and no job out-earns another when played well. What differs is the split:

| step | engineer pay / bonus | designer pay / bonus | architect pay / bonus |
|---|---|---|---|
| 1 | 10 / 30 | 8 / 40 | 12 / 20 |
| 2 | 20 / 50 | 16 / 70 | 24 / 30 |
| 3 | 35 / 75 | 30 / 100 | 40 / 50 |
| 4 | 55 / 100 | 45 / 150 | 62 / 65 |
| 5 | 80 / 125 | 65 / 200 | 90 / 75 |
| 6 | 110 / 200 | 90 / 300 | 125 / 125 |

The Designer is paid mostly for the clean shift, the Architect mostly by the ticket. In each ladder `pay`,
pay per arrow (`pay / len`) and clean-shift pay per arrow rise at every step: a promotion is never a pay cut.

**The saved shape**: `career: { job: '<id>', jobs: { '<id>': {merged, shifts, earned}, ... } }`. `job` is the
job held; `jobs` has a record for every job ever taken. Having a `career` is still the staff pass. The blob
stays `v: 4` (the field was always optional; `Shop.careerOf` reads both shapes whatever `v` says).

## Changes

### `src/Career.js`

Statics (all pure; new ones marked):

- `Career.JOBS` (new): `[{ id, name, floor, levels }]` as the two tables above; `JOBS[0].levels === Career.LEVELS`.
  The comment says the three invariants and that a clean shift pays the same in each.
- `Career.job(id)` (new): the `JOBS` row with that id; `JOBS[0]` for anything else (so `Career.signOn(null)`
  still means the engineer).
- `Career.jobOf(career)` (new): `Career.job(career && career.job)`. `Career.recordOf(career)` (new):
  `career ? career.jobs[career.job] : null`.
- `Career.levelOf(merged, levels = Career.LEVELS)`, `Career.next(merged, levels = Career.LEVELS)`,
  `Career.status(record, levels = Career.LEVELS)`: the same bodies over `levels`.
- `Career.settle(record, level, merged, clean, levels = Career.LEVELS)`: as now, but the result is
  `{ record, pay, bonus, promoted }` (the key `career` is renamed `record`).
- `Career.booked(career, record)` (new): a new career with the held job's record replaced:
  `{ job: career.job, jobs: { ...career.jobs, [career.job]: record } }`.
- `Career.signOn(career, id)`: `{ fresh, career, line }`, never changing the career it is given.
  - job `id` has no record: `fresh: true`, `career` = the old `jobs` plus `{merged: 0, shifts: 0, earned: 0}`
    under `id`, with `job: id`; `line` = `` `You fill in a form. Staff pass: ${levels[0].title}. The lifts go up to ${floor} now.` ``
    (the engineer's line is today's, character for character).
  - it has a record and is not the job held: `fresh: false`, `career` = `{ job: id, jobs }` (same records),
    `line` = `Career.status(record, levels)`.
  - it is the job held: `fresh: false`, **no `career` key**, `line` = the status. Nothing to save.
- `Career.desk(career)` (new): `{ rows, pick }`. `rows` is one `{ id, name, line, current }` per `JOBS` row;
  `current` is `career.job === id`; `line` is `` `${title} · ${Career.count(merged)}` `` for a job with a
  record, plus `' · your job'` when current, and `` `new · starts as ${levels[0].title}` `` for one never
  taken. `pick` is the current row's index, 0 when there is none.
- `Career.choose(pick, dirs, n = Career.JOBS.length)` (new): the row after one frame's directions: `down`
  alone is +1, `up` alone is -1, wrapping; both, neither, or only left / right is `pick`.

The class:

- Constructor: `this.job = Career.JOBS[0]`, `this.pick = 0`. Header comment: the desk asks which job, the
  states, the per-job records; the "To take it out" list is unchanged.
- `check()`, the `desk` branch (the `fresh` bump rule above it is unchanged): `this.read()` (the key held
  against the desk is not a press in the choice), `this.pick = Career.desk(shop.career).pick`,
  `this.state = 'desk'`, `this.render()`, `return true`. No toast, no save. The lift branch is unchanged.
- `take(i = this.pick)` (new): `out = Career.signOn(shop.career, Career.JOBS[i].id)`; if `out.career`, set
  `shop.career` and `shop.save()`; `this.leave()`; `shop.toast(out.line)`.
- `act()`: a `desk` branch first: `esc` leaves (nothing saved, no toast); `confirm` is `take()`; otherwise
  `next = Career.choose(this.pick, dirs)` and, when it differs, set `this.pick` and `paint()`.
- `begin()`: `this.job = Career.jobOf(shop.career)`; `this.level = Career.levelOf(Career.recordOf(shop.career).merged, this.job.levels)`.
  The job is locked in with the level.
- `finish()`: `out = Career.settle(Career.recordOf(shop.career), this.level, this.merged, clean, this.job.levels)`;
  `shop.career = Career.booked(shop.career, out.record)`. The rest as now.
- `render()`: before the texts, three strips, one a job, the way `StationPicker` makes a row a target:
  `scene.add.rectangle(W / 2, py + y, pw - 48, 72, 0xffffff, 0)` at depth 2002, scroll factor 0, pushed to
  `objs`, `setInteractive({ useHandCursor: true })`, `pointerdown` -> `if (this.state === 'desk') this.take(i)`.
  Row `i` is centred at `y = 176 + 84 * i`. Kept as `this.jobRows = [{ hit, name, line }]` with
  `name = text(y - 14, '24px', true)` and `line = text(y + 16, '18px', false, '#9aa7b0')`. One more line,
  `this.noteText = text(414, '16px', false, '#9aa7b0')`. `leave()` sets `this.jobRows = null`.
- `paint()`: `desk = state === 'desk'`. `job = playing ? this.job : Career.jobOf(shop.career)`,
  `record = Career.recordOf(shop.career)`, and `level` is computed only when not `desk` (at the desk there
  may be no career: nothing in the desk branch may read `record.merged`).
  - `headText`: `desk` -> `RECEPTION`; `ready` -> `job.floor.toUpperCase()` (`ENGINEERING` / `DESIGN` /
    `ARCHITECTURE`); the rest as now.
  - `nameText`: `desk` -> `which job would you like?`; the rest as now.
  - rows, from `Career.desk(shop.career).rows`: the name is `` `[ ${name} ]` `` in `#ffd700` on the picked
    row (the nomikai's stake picker's mark) and plain white on the others; the line is `#5fd38d` when
    `current`, else `#9aa7b0`; `hit.setFillStyle(0xffffff, picked ? 0.08 : 0)`; names, lines and strips are
    hidden (`setVisible(false)`) off the desk screen.
  - `noteText`: `desk` -> `each job keeps its own tickets, shifts and pay`.
  - `hintText`: `desk` -> `Hints.text(scene, '↑/↓ to choose    SPACE to take the job    ESC to leave')`
    (touch: `d-pad to choose    A to take the job    B to leave`).
  - result: `Career.next(record.merged, job.levels)`.

### `src/Shop.js`

`Shop.careerOf(raw)` returns `{ job, jobs }` or null:

- `record(r)`: today's rule (a usable `merged`, damaged `shifts` / `earned` read as 0), null otherwise.
- `raw` not an object: null.
- `raw.jobs` is not an object: the old shape. `record(raw)` or null; a record becomes
  `{ job: Career.JOBS[0].id, jobs: { engineer: record } }`.
- else: keep `record(raw.jobs[id])` for each id in `Career.JOBS` (unknown ids and dented records are
  dropped); none left is null; `job` is `raw.job` when that job kept a record, else the first kept in
  `JOBS` order.

It reads `Career.JOBS` when called (at `Shop.load`, as `Energy.clamp` and `Stamps.clean` are); `Shop.js`
still loads before `Career.js`. Update the two comments (`load`, `careerOf`). `save()` is unchanged.

### `src/AchievementManager.js`

`careerProgress()`: **First Paycheck** counts tickets merged in any job (the sum over `career.jobs`);
**Principal Engineer** stays the engineer's ladder and reads `career.jobs.engineer` whatever job is held.
Names, descriptions, order and row shape unchanged.

### `src/GameScene.js`, `showCareer()`

Hired: `job = Career.jobOf(career)`, `record = Career.recordOf(career)`, every `Career.LEVELS` becomes
`job.levels` and every `career.merged / shifts / earned` reads `record`. One new line, `job.name`, 20px
`#bbbbbb` at `py + 70`; the title, counts, next line and ladder each move down 26 (`py + 106`, `144`, `176`,
ladder from `py + 224`); `ph = 276 + job.levels.length * 30`. Not hired: unchanged.

### `src/utils/Interactions.js`

No rule changes kind or group. The comment says the desk asks which job. The directory's line becomes
`three teams are hiring, the directory says. ask at the desk` (59 characters; `lobbies.test.js` holds it to 60).

### `tools/world-model.js`

The desk reads: `the reception desk: asks which of three jobs you want (free; each job keeps its own record)`.

### `tools/tests/career.test.js`

Helper: `shiftWith(record, focus, touch, job = 'engineer')` wraps the record as
`{ job, jobs: { [job]: record } }`, stubs `jobRows` (three of `{ hit: { setFillStyle() {}, setVisible() {} },
name, line }`) and `noteText`, and sets `job` and `pick`; assertions on `shop.career` read
`shop.career.jobs[...]`. Existing tests that change:

- the ladder test: `[...].map(Career.next)` becomes `.map((n) => Career.next(n))` (map's index would be read
  as a ladder);
- the settle test: `career:` -> `record:`;
- the desk test, the save test, the bump test, the world-model strings: rewritten as below.

New or rewritten cases (the four the ticket names are 2, 3, 4 and 6):

1. **Three ladders**: `JOBS` ids, names, floors; each job's titles and `[at, len, pay, bonus]` pinned; the
   existing invariant loop run over every job; each job's clean shifts are `[80, 150, 250, 375, 525, 750]` and
   its way up ¥11,160; the 18 titles are all different; `JOBS[0].levels === LEVELS`.
2. **The desk choice**: `Career.desk(null)` (three `new · starts as ...` rows, pick 0); with a career (lines,
   `· your job`, pick on the held job); `Career.choose` (down, up, wrap both ways, both / neither / sideways
   stay). Stubbed overlay: a bump on the desk opens state `desk` with nothing saved and no toast; ESC leaves
   and saves nothing; down then SPACE hires the Designer, saves once, toasts the hire line and closes; a key
   still held against the desk does not open it again; `take(2)` (a tapped row) hires the Architect; an
   arrow pressed at the desk is not left for the world.
3. **Records are separate**: Engineer with 14 merged, then the Designer is taken: a clean shift plays rows
   of 3, pays the Design Intern's ¥80 into `jobs.designer` and leaves `jobs.engineer` as it was; the ready
   screen says `DESIGN` / `Design Intern`; an Architect's ready screen says `ARCHITECTURE`.
4. **A re-pick does not reset**: `signOn` of the held job has no `career` key and reads the status back; of
   another held job returns the same records with `job` switched; neither changes its argument; back at the
   Engineer the title is `Junior Engineer` again. Every status line is at most 80 characters and every hire
   line at most 100, for every job.
5. **Settling a Designer's shift** promotes on the designer's ladder (`promoted: 'Junior Designer'`).
6. **The save**: an old `{merged: 12, shifts: 3, earned: 240}` loads as `{ job: 'engineer', jobs: { engineer:
   that } }` with the wallet untouched, and saves and reloads in the new shape; a three-job blob round-trips;
   the existing junk list is still no job; an unknown job id is dropped; a dented record is dropped and the
   others kept; a `job` with no record falls to the first kept; a damaged counter beside a good `merged` is 0.
7. **Hints**: the desk's line in both wordings, added to the existing hint test.
8. **Achievements**: First Paycheck from a designer's ticket alone; Principal Engineer not from an Art
   Director, and still from the engineer's 150 while another job is held.

### `tools/browser/regress.js`

- New check `career-desk`, immediately before `career-shift` (its own check: `career-shift` plays a whole
  shift inside the 25 s limit, #410). Start unhired, restore the save in `finally` as `career-shift` does.
  Bump the desk: state `desk`, overlays `career`, the three names and the hint in the panel, nothing saved;
  screenshot `regress_career_desk.png`. ArrowDown, ENTER: closed, the Designer's hire line as the toast,
  saved `job: 'designer'`. Bump again: the cursor is on the Designer; ArrowUp, SPACE: the Engineer hired,
  both records saved. Bump again, ESC: closed, the save unchanged, the menu not opened. Bump a lift: the
  ready screen says `ENGINEERING`; ESC.
- `career-shift`: the desk bump now waits for state `desk`, then SPACE and the hire toast; the save
  assertions read `career.jobs.engineer`. The two lines `browser-regress.test.js` looks for
  (`Career.MIN_CLOCK_MS *= scale; ...` and its restore) stay inside this check, word for word.
- `phone-landscape-touch`, before the staff pass is handed out: with no career, a d-pad touch bumps the desk
  (state `desk`, hint `d-pad to choose    A to take the job    B to leave`), ▼ moves the pick to 1,
  screenshot `regress_phone_career_desk.png`, a tap on A hires the Designer; bump again, a tap on B leaves
  and the menu stays shut. Then the existing lift part, unchanged.

### Docs

- `docs/shop-and-economy.md`: the save-blob paragraph (the new shape, the old one read as the engineer's);
  the Career section: the loop (the desk's choice, a re-pick, the toast), the three ladders, one sentence
  under the balance table (a clean shift pays the same in every job, the split differs), where it shows,
  the "To add a job" bullet rewritten for `Career.JOBS` (and that a job's own game is #460 / #461), tests.
- `docs/landmarks-and-towns.md` (Tower lobbies), `docs/hud-input-touch.md` (the job's keys: ↑/↓ and
  SPACE/ENTER at the desk), `docs/architecture.md` (the `Career.js` line): one sentence each.

## Data and interfaces

- `localStorage.gamev2_shop.career`: was `{merged, shifts, earned}`, now
  `{ job, jobs: { engineer?, designer?, architect?: {merged, shifts, earned} } }`. Old blobs are converted on
  load and written in the new shape on the next save. `v` stays 4.
- `scene.shop.career` is the new shape everywhere; only `Career`, `AchievementManager.careerProgress`,
  `GameScene.showCareer` and the regression read inside it.
- `Career.settle` returns `record`, not `career`; `Career.signOn` takes the job id and omits `career` when
  nothing changes. No other caller exists.
- No new keys: ↑/↓ (W/S), SPACE/ENTER, ESC; a click or tap on a row takes that job.

## Tests

From `gamev2/`:

- While working: `node tools/test_game.js career lobbies shrines browser-regress views`.
- Once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`.
- `node tools/browser/regress.js` (not beside the unit tests), and look at `regress_career_desk.png`,
  `regress_career_ready.png` and `regress_phone_career_desk.png`.
- Played with real keys and touches (`node tools/browser/serve.js start` / `stop`), at 1280x960, 844x390 and
  390x844 with `?touch=1`: bump the desk, read the choice, take each job in turn (keys on desktop; the d-pad
  and A, and a touch on a row, on the phone), ride the lift and finish a shift in each, come back to the
  desk and see each record kept, open the menu's Career card as a Designer. Screenshots to `/work/media/`.
  Also load a save with the old `career` (set `gamev2_shop` by hand, reload) and see the Engineer's title.

## Risks and open questions

- **The pay split is a judgement.** A clean shift pays the same in every job, but a shift that runs out of
  clock pays most as an Architect and least as a Designer. If the owner wants the three identical, or
  further apart, it is an edit to two rows of numbers and the pins in test 1.
- **Tickets are still commit lines** and the count still reads "tickets merged" for all three jobs; #460 and
  #461 bring each job's own game and words. `this.job`, locked in `begin()`, and the `JOBS` row are where
  they hook in.
- **No achievement for the top of the two new ladders**: not asked for; Principal Engineer stays the
  engineer's.
- **A tap on a row takes the job at once** (as a tap on the departures board boards). A wrong tap costs
  nothing: every record is kept and the desk is one bump away.
- **An older build cannot read the new shape**: a tab left open on the old script reads the new blob as "no
  job" and its next save drops the field. The pages are served `no-cache`, so this needs two tabs across a
  deploy; accepted.
- #452 and #454 change the lift branch of `Career.check`; this ticket changes the desk branch and the state
  list. Whichever lands second has a small textual merge there.
