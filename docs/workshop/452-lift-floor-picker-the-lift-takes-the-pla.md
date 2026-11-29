# #452 Lift floor picker: the lift takes the player to a chosen floor of the tower

## Context

Every tower has a lobby (`Lobby<Town><n>`, floor 1) and one office floor (`Office<Town><n>`, floor 2, #464).
Today its lifts do two different things (`docs/landmarks-and-towns.md` says so, and leaves it to this ticket):

- the lobby's **right** lift is solid; a bump on it is `Career.check`: no pass, a toast pointing at the desk;
  with the pass, the shift's ready screen;
- the lobby's **left** lift and the office's only lift are walked into: their two door cells are transporters
  to `(7,4)` of the other room, and they take anyone, pass or not.

Wanted (#449: "put them in an elevator, select which floor, then put them on an office space"): a lift asks
which floor, the lobby and each office floor of its tower, and takes a player with the staff pass there. No
shift starts at a lift any more; #454 puts the shift on the office computer.

All paths below are under `gamev2/`.

## Approach

**Every tower lift asks, however it is used.** A bump on a solid lift (`Career.check`) and a step into a
walked-into lift's doors (`RoomManager.checkTransporter`) end in the same place, `Career.callLift()`:

- no pass, on the tower's floor 1: the toast as today (`the lift wants a pass. the reception desk hands them
  out`), nothing opens. Upstairs the lift answers without a pass, so nobody is ever shut in on a floor;
- otherwise the Career overlay opens in a new state, `lift`: one row a floor, top floor first, the floor you
  are on marked, the cursor on the first floor you are not on. ↑/↓ (W/S, the d-pad) move it round, SPACE/ENTER
  (A) or a click or tap on a row takes the lift there, ESC (B) leaves. Choosing the floor you are on, or
  leaving, closes it and does nothing else.

Stepping into a lift moves nobody by itself any more: you stand in its doorway (drawn in front of the doors,
`/work/media/452-design-today-in-lift-door-desktop.png`) with the list up. That is the only way the office's
lift can ask (it has no bumpable cell a player can reach), and it makes the lobby's two lifts the same lift.
The alternative, a picker on the bumped lift only, leaves the walk-in lift taking anyone up with no pass and
never shows the list on an office floor.

**Going there is the ordinary door fade**, `roomManager.switchRoom(room, x, y)`, as the tower's lift does today.
`x, y` is the floor's **lift stop**: the cell a lift door on another floor of the tower leads to (today `(7,4)`
in both rooms, the generator's `lift_exit`, beside the doors). It is read from the maps' transporters, which
stay as they are: no map, generator or config change, and the world model's room graph still joins the floors.

**The list is a state of the Career overlay**, not a new class: it is the desk's choice again (the same key
reader `Career.read`, the same cursor rule `Career.choose`, the same strips for touch, the same panel colours,
already in `InputHandler`'s overlay list), on a smaller panel. The floors and stops are two `RoomManager`
statics beside `floorOf` / `liftFor`, because `tools/world-model.js` needs them too and does not load `Career`.

**The shift's ready screen keeps one entry, `Career.clockOn()`, that nothing in the game calls** until #454's
computer does. The browser regression's two shift scenes call it directly so the shift stays covered meanwhile.

## Changes

### `src/systems/RoomManager.js`

- `static liftStop(rooms, configRooms, key)`: the cell the lift lets out on in floor `key`, `{ x, y }`: the
  `targetX, targetY` of the first transporter with `targetRoom === key` in another room that `floorOf` puts in
  the same tower (floors taken top floor first). `null` when `key` is no tower's floor or no such door exists.
  `rooms` are rooms with their transporters (`this.rooms`; the model's `roomManager.rooms`), `configRooms`
  is `config.rooms`, which carries the markers (as `liftFor`'s comment says).
- `static liftFloors(rooms, configRooms, key)`: every floor of the tower `key` is a floor of, top floor first:
  `[{ room, floor, here, x, y }]`, `here` true on `key`, `x, y` its `liftStop`. A floor with no stop is left
  off unless it is `key` (then `x, y` are `null`). `[]` for a room that is no tower's.
- `checkTransporter`: keep the two lines `views.test.js` reads verbatim (the `liftFor(...)` call and
  `dir && this.scene.viewRide && RoomManager.liftView(...)`). After the ride's branch and before
  `this.switchRoom(...)`: when `dir` is set, the pair has no view (`!RoomManager.liftView(...)`),
  `this.scene.career` exists and `this.scene.career.board()` returns true, `return true`. Without a Career the
  door fades as today. Update the comment: a tower's lift asks which floor.

### `src/Career.js`

- `state` gains `lift`; new fields `floors` (the rows shown, `[]`) and `floorRows` (their strips).
- `check()`: the desk branch is unchanged; the lift branch becomes `return this.callLift();`.
- `board()`: the player has stepped onto a tower lift's door cell. Returns false when `isActive()` or there is
  no shop. Otherwise remembers the key that walked in as a bump on the cell ahead,
  `this.bump = { cell: "<gridX + facingX>,<gridY + facingY>", dx: facingX, dy: facingY }` (the player's
  `facingX` / `facingY`, the step just made), and returns `this.callLift()`. Without that, Up still held when
  the list is left bumps the lift's back wall (the same `lift` rule) and opens it again at once.
- `callLift()`: `const out = Career.lift(shop.career, RoomManager.liftFloors(rm.rooms, scene.config.rooms, rm.currentRoom))`.
  `out.line`: toast it. Else `this.read()` (the key that bumped or walked in is not a press in the list),
  `this.floors = out.rows`, `this.pick = out.pick`, `state = 'lift'`, `render()`. Returns true.
- `go(i = this.pick)`: `const floor = this.floors[i]; this.leave(); if (!floor.here) this.scene.roomManager.switchRoom(floor.room, floor.x, floor.y);`
- `clockOn()`: the three lines the lift branch has today (`read()`, `state = 'ready'`, `render()`), with a
  comment that the office computer calls it from #454 and nothing does until then.
- `act()`: state `lift` behaves as `desk` does: ESC `leave()`, confirm `go()`, else
  `Career.choose(this.pick, dirs, this.floors.length)` and `paint()` when it moved.
- `render()`: in state `lift` the panel is `pw = 560`, `ph = 184 + 76 * this.floors.length` (336 for two
  floors; four floors are 488, the desk panel's height, which fits a landscape phone); otherwise 760x490 as
  now. `jobRows` are built only outside `lift`; in `lift`, `floorRows`: per floor `i` a strip centred at
  `py + 164 + 76 * i`, `pw - 48` wide and 64 tall, built as a job strip is (depth, hand cursor), its
  `pointerdown` calling `this.go(i)` while the state is `lift`, and one text (24px bold) centred on it. The
  head (`py + 44`), the question (`py + 100`) and the hint (`py + ph - 26`) are the existing texts.
- `paint()`: `lift` joins the state flags; `level` is `null` in `lift` as at the desk (there may be no record).
  Head `LIFT`, question `which floor?`, hint
  `Hints.text(scene, '↑/↓ to choose    SPACE to go    ESC to leave')`. A floor row reads `row.name`, plus
  ` · you are here` when `row.here`, in `[ ... ]` when picked; gold `#ffd700` picked, else grey `#9aa7b0` for
  the floor you are on, else white; its strip is filled `0.08` when picked, as a job's.
- `leave()` also drops `floorRows`.
- Statics:
  - `Career.floorName = (floor) => floor + 'F  ' + (floor === 1 ? 'Lobby' : 'Office')` (two spaces): `1F  Lobby`,
    `2F  Office`. A lobby is floor 1 of its tower by `RoomManager.floorOf`.
  - `Career.lift(career, floors)`, `floors` from `liftFloors`:
    1. no `career` and the `here` floor is floor 1 or missing: `{ line: 'the lift wants a pass. the reception desk hands them out' }`;
    2. fewer than two floors: `{ line: 'the lift has nowhere else to go' }` (no tower is like that; a guard);
    3. else `{ rows, pick }`: `rows` the floors with `name: Career.floorName(floor)` added, `pick` the index of
       the first row that is not `here`.
- Header comment: the lift's line, the `lift` state, `board()`, and RoomManager's line in "To take it out".

### `src/utils/Interactions.js`, `src/GameScene.js`

Comments only: the `lift` rule's (a lift asks which floor of its tower) and the one above `career.check` in
`checkNPCInteraction`. No new rule, no new overlay registration.

### `tools/world-model.js`

- `describe()`, the career lift: `the lift: asks which floor of the tower to take, the lobby or an office floor (needs the staff pass from the reception desk)`.
- `liftCells()`: the cells of the current room a lift is used from, a Set of `"x,y"`: every transporter cell
  whose pair is a lift without a view (`liftFor` set, `liftView` false), and every cell beside a cell of a
  `career` / `lift` interaction that cannot be stepped onto from it (`canStep` false). Compute the room's
  interactions once per call, not per cell.
- `lift()`: `RoomManager.liftFloors(this.roomManager.rooms, this.config.rooms, <current room>)` when the
  player's cell is in `liftCells()`, else `null`.
- `takeLift(floor)`: the row of `lift()` with that floor number that is not `here`; `enter(room, x, y)` and
  true, or false (no lift here, no such floor, the floor you are on).
- `step()`: a step onto a transporter whose pair is a lift without a view no longer changes room: it returns
  `{ moved: true, lift: this.lift() }`. A deck's lift is unchanged (`transported: { from, to, lift }`). The
  model has no pass, as it has no wallet: it reports the list.
- `survey()`, where each room's transporters are checked (the room is entered there), for every room `k` that
  `RoomManager.floorOf` puts in a tower:
  - `liftStop` is null: `the lift cannot let out here: no lift door on another floor of <lobby> leads to this room`;
  - no cell of `liftCells()` is in `reach[k]`: `no lift can be walked to on this floor`;
  - `k` is a lobby and `liftFloors` has fewer than two rows: `the tower's lift has no other floor to go to`.

  A stop on a blocked cell is already reported (it is a transporter's target). This is what makes
  `play.js check` cover each floor reached from the lift.

### `tools/play.js`

- `report()`: for `r.lift`, a line saying the lift asks which floor, each floor's number, room and stop (or
  `here`), and that `floor <n>` takes it; it stops a `move` / `goto` as a transport does.
- `where()`: a line `at a lift: floor <n|...>` when `world.lift()` is not null (as the boarding cell's line).
- Command `floor <n>`: `not at a lift ...` when `world.lift()` is null; the floors when `takeLift` is false;
  else `took the lift -> <where>`. One line in `help`.

### Tests, browser regression, docs

Under Tests. Docs:

- `docs/shop-and-economy.md` "Career": the loop (both lifts ask; the pass; the list's keys, taps and wording;
  one answer per bump or step in; upstairs needs no pass), that a shift has no way in until #454
  (`Career.clockOn`), the tests list.
- `docs/landmarks-and-towns.md`: "Tower lobbies" (drop "the two lifts differ"; the left lift is still walked
  into and the right still bumped, both ask; the office's lift asks; `liftStop` is `lift_exit`'s cell) and the
  deck's "The door is a lift" / "Without a browser" bullets (`checkTransporter` hands a tower's lift to
  `Career.board`; `step()` reports `lift`).
- `docs/tools-play-test-studio.md`: the lift paragraph (`step()`'s `lift`, `takeLift`, `floor <n>`, the three
  survey lines). `docs/architecture.md`: Career's line in the file list.
- `.claude/skills/play-game/SKILL.md` (repo root): `floor <n>` beside `ride <station>`.
- `tools/browser/README.md`: the first paragraph's "a shift at the job in a tower lobby".

## Data and interfaces

- No change to `config.json`, `tiled/`, the generators, the palette, the save blob or `localStorage`.
- New: `RoomManager.liftStop`, `RoomManager.liftFloors`; `Career.lift`, `Career.floorName`, `Career#board`,
  `#callLift`, `#go`, `#clockOn`, state `lift`; `WorldModel#liftCells`, `#lift`, `#takeLift`; `play.js floor <n>`.
- Changed: `WorldModel.step()` onto a tower lift's door returns `{ moved: true, lift: [...] }` and stays in the
  room (was `transported`); `describe()`'s lift line; `Career.check`'s lift branch never opens `ready`.

## Tests

`tools/tests/career.test.js` (the harness `shiftWith` gains `floorRows` built from `g.floors`, a
`config.rooms`, `roomManager.rooms` / `currentRoom`, a recording `switchRoom`, and `player.facingX/Y`):

1. **`Career.lift` and `floorName` on made-up floors**: no pass in the lobby is the line; no pass upstairs is
   the list with the pick on the lobby; with the pass in the lobby the rows are `2F  Office`, `1F  Lobby`
   (here) and the pick 0; from the middle of three floors the pick is the top one; one floor is the
   nowhere line; a room with no floors and no pass is the pass line.
2. **Every tower's list** (`worldWith(false)` for the rooms with transporters): for each room with `lobby`,
   `liftFloors` from the lobby is its office (floor 2, the stop the lobby's lift doors name) then the lobby
   (floor 1, `here`, the stop the office's doors name); from the office `here` moves; no tower has more than
   four floors (the panel's height).
3. **Rewrite "a bump at the desk or a lift"**: the pass-less bump and the held key are as now; with the pass
   the bump opens `lift` (never `ready`), head `LIFT`, the two rows, the hint, no key left as a press; ESC
   leaves and `switchRoom` was not called; ↓ goes to the lobby row and wraps; SPACE on the floor you are on
   closes and moves nobody; SPACE on the office calls `switchRoom(<office>, 7, 4)` once and closes; a tapped
   row (`go(0)`) does the same; the direction still held does not open it again, let go it does.
4. **Stepped into the doors** (`board()`): no pass, one toast, and the held key's bump on the cell ahead is not
   a second answer; with the pass the list opens, and after ESC with the key held `check(<cell ahead>)` does
   not reopen it; on an office floor with no pass the list opens with the pick on the lobby.
5. `clockOn()` opens the ready screen; the hints test gains the list's line in both wordings
   (`d-pad to choose    A to go    B to leave`); the world-model test's `describe` string for the lift.

`tools/tests/office-floor.test.js`:

6. `liftStop` / `liftFloors` on made-up rooms: a three-floor tower, another tower's floors left out, a floor
   no door leads into left off (kept when it is `key`), a town and `null` rooms.
7. Update the #464 walk: a step north onto each lift door returns `{ moved: true, lift }` with the tower's
   floors, the room unchanged; `takeLift(2)` puts the player on the office's stop, `takeLift(1)` from the
   office's door on the lobby's; `takeLift` of the floor you are on, of a floor that is not there, and away
   from a lift are false; after the walk north from the mat ends in the bump, `world.lift()` is not null and
   `takeLift(2)` works from there too. The held-key test also asserts `!r.lift` at each arrival.
8. The survey: no lift line for the real world (covered by `play.js check`); with `worldWith(false, edit)`,
   an office whose two doors are deleted gives the "cannot let out here" line for its lobby, and an office
   whose `office` marker is deleted gives "no other floor" for its lobby.

`tools/tests/views.test.js`: the source check also holds that `checkTransporter` asks `this.scene.career.board()`
before `this.switchRoom(`.

`tools/browser/regress.js` (update strictly; screenshots `regress_career_lift.png`, `regress_phone_career_lift.png`):

- `career-desk`: its last step expects the lift to open state `lift` with `LIFT` shown, and ESC to leave.
- `career-shift`: the pass-less toast stays. After hiring, a new part before the shift: the bump opens the
  list (state `lift`, every visible text inside the 560 panel, the hint, both rows); ArrowDown and ArrowUp move
  the pick; ESC leaves with the room and cell unchanged; bump again and Enter: the office floor, on its stop.
  There, hold ArrowUp from the cell below a lift door: the list opens with the pick on the lobby; ESC with the
  key still down does not reopen it; step in again, Enter: the lobby, on its stop. Then the shift, entered
  with `__t.s.career.clockOn()` from the lift's cell, the rest unchanged.
- `phone-landscape-touch`: the d-pad bump opens the list (hint `d-pad to choose    A to go    B to leave`), B
  leaves, the bump again and a tap on the office row arrives on the office floor; the shift part then starts
  from `clockOn()`.

Run, from `gamev2/`: while working `node tools/test_game.js career office views`; once before committing
`node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `node tools/browser/regress.js`.

In a browser (`node tools/browser/serve.js start`, a script on `tools/browser/browser.js`, `serve.js stop` at
the end), real keys at 1280x960 and the d-pad, A, B and taps at 844x390 (`?touch=1`), screenshots to
`/work/media/` and looked at, in `LobbyOsaka1` and once in `LobbyShinjuku1`: no pass, both lifts toast and
nothing moves; with the pass, the right lift bumped and the left lift walked into both open the list, sized
and placed well on both screens (today's desk for comparison: `/work/media/452-design-today-desk-phone.png`);
pick the office with the keys and by a tapped row; arrive at `(7,4)`; down again from the office's lift; ESC / B
and the floor you are on do nothing; a key held throughout never reopens the list or rides twice.

## Risks and open questions

- **No shift can be started between this ticket and #454.** The ticket asks for that ("do not start the shift
  here"). The job's pay is out of the game until #454 lands: merge the two close together. #454 calls
  `clockOn()` from its `computer` rule and moves the regression's shift scenes to the computer.
- **master does not boot in a browser today**: `GameScene.syncNpcPresence` (`src/GameScene.js:566`, from #467)
  calls `baseOf`, which no page script defines; the scene fails with `baseOf is not defined`. It is not this
  ticket's to fix (reported from this design). Run `node tools/browser/smoke.js` first: if it still fails so,
  the regression and the browser verification cannot pass on this branch, and the implementation should
  return blocked on that fix rather than patch it here.
- **Standing in the doorway.** A player who leaves the list, or has no pass, is left on the lift's door cell,
  and a sideways step to the other door cell asks again. Judged fine from the screenshot; look at it at phone
  size too.
- **`step()` changes meaning for tower lifts.** Anything scripted on `transported` across a lobby and its
  office now gets `lift` and must call `takeLift`. In the repository only `office-floor.test.js` does.
- **Floor names are by floor number** (`Lobby`, `Office`). A tower with differently named floors, or more than
  four, needs `Career.floorName` and the panel revisited; test 2 fails first.
