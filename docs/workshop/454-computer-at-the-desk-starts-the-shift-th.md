# #454 Computer at the desk starts the shift; the lift no longer does

## Context

The job (`src/Career.js`) is: hired at a tower lobby's reception desk, then a shift of five tickets for pay.
Since #452 every tower lift only asks which floor, and since #464 every tower has an office floor with twelve
desks (`office-desk-computer_0_0`, the computer is the desk's own sprite) and an office chair, a seat facing
up, on the cell below each. The shift's ready screen has one way in, `Career.clockOn()`, and **nothing in
the game calls it**: on master a player can be hired and ride up, but cannot work. Four browser checks that
still bump a lift for the shift fail for the same reason (open ticket #537).

Wanted (#449: "sitting at a desk and opening the computer lets them work"): the office computer opens the
shift. The shift itself, its pay, the levels and the save do not change.

All paths below are under `gamev2/`.

## Approach

**One more rule in the bump table**: kind `computer`, group `career`, on `office-desk-computer`. The sprite
stands only in the 24 office floors (12 each, checked in `config.json`), so the rule reaches every office the
generators build, and one built later, with **no map, generator or config change**.

**What the computer answers** is one pure function, `Career.computer(career, seated)`, called from
`Career.check` beside the desk's and the lift's branches:

| who bumps it | answer |
|---|---|
| no staff pass (`shop.career` null), seated or not | toast `the computer wants a staff pass. the reception desk downstairs hands them out` |
| the pass, standing (from behind the screen or beside the desk) | toast `the screen faces the chair. sit down to log on` |
| the pass, sitting on a seat | `Career.clockOn()`: the ready screen, as it is today |

`seated` is "the player's cell is a seat" (`roomManager.seatAt(player.gridX, player.gridY)`). In an office
that can only be the desk's own chair: a chair's side neighbours are chairs or floor, never a desk
(`office-floor.test.js` holds the layout to it), so no direction check is needed.

Why the chair is required, when the ticket's short form says "bumping a computer": the parent ticket, this
ticket's first line and its done-when all say *sitting* at a desk; and the lift lets out on `(7,4)`, straight
above a desk, so the first thing a new hire holding ↓ does is bump a computer from behind its screen. A line
there teaches the chair; a shift opening there would not look like sitting at a desk
(`/work/media/454-design-office-seated-desktop.png`, `454-design-office-seated-phone.png`: today's office
with the player seated, facing the screen).

Everything else is already there and is reused as it is: one answer per bump and the held key
(`ShrineVisit.fresh` / `Career.hold`: left with ↑ still down, the computer does not open again), the key that
bumped not being a press in the overlay (`clockOn` reads the keys first), the overlay, its touch hints and its
place in `InputHandler`'s overlay list. A key held from the floor below a chair sits you down and then bumps
the desk, so it sits and logs on in one go; that is the lift's walked-into behaviour and is left so.

**The lift is not touched**: `callLift` has no way to the ready screen since #452. A new unit test pins it.

**The hire line points at the computer** ("the desk's line" in the ticket). `Career.signOn`'s line becomes
`You fill in a form. Staff pass: ${title}. Take the lift up and sit at a computer.` (90 characters at the
longest title; the test's limit is 100). It no longer names `job.floor`: the lift lists `2F  Office`, not
"engineering". `floor` stays on the `JOBS` rows: it is the ready screen's heading.

## Changes

### `src/utils/Interactions.js`

After the `lift` rule (same comment block, extended: "...and upstairs a desk's computer, sat at from its
chair, is the shift (#454)"):

```js
{ kind: 'computer', group: 'career', pattern: /^office-desk-computer/, footprint: true },
```

No earlier rule matches the key (the `office-` rules are counter, shelves, fridge, freezer, watercooler,
clock, poster).

### `src/Career.js`

- `Career.computer = (career, seated) => ...` beside `Career.lift`, with a doc comment in its style:
  `{ line }` for the two toasts in the table above (no pass first), else `{ open: true }`.
- `check()`: after the `desk` branch, before `return this.callLift()`:
  ```js
  if (hit.kind === 'computer') {
      const out = Career.computer(shop.career, !!scene.roomManager.seatAt(from.gridX, from.gridY));
      if (out.line) shop.toast(out.line);
      else this.clockOn();
      return true;
  }
  ```
  Its doc comment: "the desk's choice of jobs / the computer's shift / the lift's floors".
- `clockOn()` comment: the office computer opens it, from its chair (drop "nothing calls it until then").
- `Career.signOn`: the new hire line.
- Header comment: add the computer to the list of what is bumped ("sit at an office desk and bump its
  computer: the shift's ready screen; without the pass, or standing, a line"); replace the paragraph "No
  shift starts at a lift: ... Nothing in the game does until then." with "No shift starts at a lift: the
  office computer is the one way to the ready screen (`clockOn`)"; "The desk and the lift are rules" becomes
  the desk, the lift and the computer; in "To take it out", "the two 'career' rules" becomes three.

### `src/GameScene.js`

Comment only, in `checkNPCInteraction` (it does not read the kind): "...a lift: which floor (#452); an office
computer: the shift (#454)".

### `tools/world-model.js`

- `describe()`: after the `lift` line (which already describes the floor list and stays):
  `if (i.kind === 'computer') return 'an office computer: sat at from its chair, opens a shift of the job you hold: five tickets against a clock, paid at the end (needs the staff pass from the reception desk); bumped standing, it says to sit down';`
- The lint comment above `const flavour = ...` ("a lobby's reception desk and lifts"): add an office's
  computers. No lint change: a computer is held to `flavour-no-front` like the desk, and every one has the
  aisle above it.
- Nothing else: `step()` already reports the bump with its interaction, and the model has no pass.

### Docs

- `docs/shop-and-economy.md`, Career: the opening line (hired in the lobby, worked upstairs); in **The loop**
  the hire line's quote; replace "**No shift starts at a lift** ... between the two tickets." with the
  computer: the rule, the table above, `Career.computer`, sits-and-logs-on with a held key; "All three are
  rules" becomes four (kinds `desk`, `lift`, `computer`); in **Tests** the new unit tests and the regression
  scenes as changed below. Also fix `Career.board` to `Career.boardLift` where this paragraph says it.
- `docs/architecture.md`: the `Interactions.js` line ("...reception desk and lifts, an office floor's
  computers") and the `Career.js` line ("...the lift's floor list (#452), the office computer that opens a
  shift (#454)...").
- `docs/landmarks-and-towns.md`, Tower lobbies: "The shift moves to the office computer (#454)" becomes
  what it does now, and the office-floor bullet says the desk's computer is the shift (kind `computer`).
- `docs/tools-play-test-studio.md`: one sentence after the lift's: a bump on an office computer is described,
  no shift is modelled.
- `.claude/skills/play-game/SKILL.md`: the `J` row gains "an office floor's computers".

## Data and interfaces

- New interaction kind `computer` in group `career`. New static `Career.computer(career, seated)`.
- No config, map, palette, generator or save change. `Career.clockOn()` keeps its name.

## Tests

### `tools/tests/career.test.js`

Find rooms by their markers (`config.rooms[k].office`, `.lobby`), never by a literal key: master has renamed
the generated rooms (#487) since this branch was cut.

1. **Moved to the computer**: the test `clockOn opens the shift's ready screen, which nothing at a lift does
   any more (#452)` is replaced by `the computer: no pass points at the desk, standing says to sit, from its
   chair the ready screen, one answer a bump (#454)`. With `shiftWith(null)` (state `idle`), a `computer` cell
   added to the stub's `interactionAt` and a `seatAt` on the stub's `roomManager`:
   - `Career.computer` alone: the three rows of the table, and no pass wins over standing;
   - no pass, seated: `check` is true, the one toast, state `idle`; the key held on is no second toast;
   - the pass, `seatAt` null: the sit-down toast, state `idle`;
   - the pass, seated, with `up` and `w` down: state `ready`, heading `ENGINEERING`, no `_justDown` left;
     SPACE starts (`playing`); ESC, ESC leaves; with the bump's direction still held `check` is true and the
     state stays `idle`; let go (`hold({x:0,y:0})`), it opens again; while it is open `check` is false.
2. **New**: `the lift opens only the floor list, bumped or stepped into, on either floor (#454)`: with the
   pass, `check` on the lift cell and `boardLift()` in `LobbyT` and in `OfficeT` each give state `lift`;
   SPACE on the other floor's row ends `idle` with one `switchRoom`; the state is never `ready` or `playing`;
   and in the source, `this.clockOn()` appears once, inside `check`'s `computer` branch (the old test's regex
   on `callLift` moves here).
3. **New, the real world**: `in every office every desk is a computer sat at from its own chair (#454)`.
   `worldWith(false)`; for every room with an `office` marker, entered on its lift stop
   (`RoomManager.liftStop`): the kinds `world.interactionAt` finds over the room are exactly
   `career/computer` and `career/lift`; every `office-desk-computer_0_0` cell answers `computer`; the cell
   below it is a solid seat that `world.canSit` reaches from a cell in `world.reachable()`; from that chair
   `world.step('n')` is `{ moved: false, bumped: [x, y] }` with that interaction; `world.describe` is the new
   line; `world.lint` is clean. Also `Interactions.match('office-desk-computer_0_0', {interior: true,
   shopEnabled: false, office: {...}}, venues)` is kind `computer`, group `career`, `footprint`, no `say`.
4. The hire line in the six assertions that quote it (`signOn`'s three, the desk test's two, the bump test's
   one). The file's header comment: three rules.

`lobbies.test.js` and `office-floor.test.js` need no edit (a lobby has no computer; the office tests read
tiles, seats and lifts).

### `tools/browser/regress.js`

- A harness helper beside `seatSpot`, `T.workstation()`: the office of the first hiring tower
  (`Career.where(s.config)[0].room`, its `RoomManager.liftFloors` row with `floor > 1`), entered on its lift
  stop; the first `career` `computer` cell with a solid seat below it and an open, quiet cell **beside** that
  chair (so sitting and logging on are two presses). Returns `{ room, desk, chair, from: { x, y, dx, dy } }`
  with the player placed on `from`, or null.
- `career-shift`: before hiring, sit at the workstation and press ↑: a toast matching `/pass/` and `/desk/`,
  no overlay. After the walked-into lift's list upstairs (as now), in place of the `clockOn()` block: from
  the cell above a desk press ↓ (the sit-down toast, no overlay), then `workstation()`, one key onto the
  chair, ↑ opens `ready`; the shift is played as now; after ESC the player is still on the chair with nothing
  left up. The "step out and in again, ENTER: the lobby, on its stop" block moves to the end, so the check
  ends back in the lobby. Keep the clock stretch and its restore where
  `browser-regress.test.js` pins them.
- `career-designer`, `career-architect`: in place of "a free cell to bump a lift from", `workstation()`, onto
  the chair, ↑ expects `ready` (these two fail on master today).
- `phone-landscape-touch` (its career part), `phone-landscape-designer`, `phone-landscape-architect`: the
  same with the d-pad: a touch on the arrow towards the chair until the player is on it, then ▲ until
  `ready`. In `phone-landscape-touch` this follows the tapped office row, replacing the `clockOn()` block;
  cells asserted after the shift are the chair's.
- Messages and comments that say the lift opens the shift are reworded.

### What to run (from `gamev2/`)

- While working: `node tools/test_game.js career office lobbies browser-regress`.
- Once before the commit: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
  and `node tools/browser/regress.js` (README: `REGRESS_TIME_SCALE` on a slow machine).
- By hand in a browser (`node tools/browser/serve.js start` / `stop`), at 1280x960 with keys and at a phone
  size with touch (`?touch=1`, 844x390 and 390x844): from a lobby, the desk hires, the lift goes to 2F, ↓
  into a desk's back says to sit, sit, ↑ opens the ready screen, a shift to the result screen, ESC / B, off
  the chair, the lift back to 1F. Screenshots of the seated bump, the ready screen and the result to
  `/work/media/`.

## Risks and open questions

- **Sitting is required** (a standing bump says a line). If the owner wants any bump to open the shift,
  it is the `seated` argument, its toast and two test cases removed; nothing else depends on it.
- **#537** (open) is the four regression checks this ticket moves to the computer. If it lands first with
  another fix, `regress.js` conflicts there; the computer version is the one to keep.
- **The branch is behind `origin/master`** (generated rooms renamed to `<Prefix><Town>_<x>_<y>`, #487).
  Nothing here names a room key; `regress.js` and `Interactions.js` changed on master in other places.
- `career-shift` gains about six key presses; it must stay inside the regression's 25 s a check.
- A player upstairs without a pass (a save reset on the office floor) gets the pass toast and can still leave
  by the lift, which answers anyone upstairs.
