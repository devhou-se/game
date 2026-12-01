# Design: debug mode (#555)

Paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code at `3890fa7a` and from the
game run in a browser at 1920x1080 (`/work/media/555-now-*.png`: today's grid inspector and hidden menu); nothing
was built.

## Context

The game already has debug tools, all behind a hidden chord: triple backtick opens a Phaser menu
(`src/DebugManager.js`) with seven rows (grid view + inspector, flag keys, map click travel, time of day, wallet
by `window.prompt`, fast hunger, noclip). The grid view draws a small green stats text and lists a clicked
cell's tiles. There is no URL switch, no way to go to a room, the only state it edits is the wallet, and a row
menu cannot hold a 211-room list or an item list.

The ticket asks for a debug mode switched on by `?debug`, made for desktop, that shows technical detail about
where you are and the tiles there, edits state through a UI (cash, items, "properties"), and teleports.

Outcome: `…/?debug` opens a debug panel docked on the right of the window: live readouts, a cell inspector under
the mouse, a room and cell teleport, and editors for the wallet, energy, items and the job. The old Phaser menu
and stats text go; their rows become controls in the panel. Nothing changes for a player without `?debug`.

## Approach

- **The switch is the URL**: `?debug` (or `?debug=1`) is on, `?debug=0` or no parameter is off. Nothing new is
  saved: a Time Travel hop keeps the parameter (`setGameDate` rewrites only `date`), so the mode survives the
  reloads without a cookie or a storage key. The triple-backtick chord stays as the keyboard switch: it turns
  the mode on or off for the session (it used to open the menu).
- **Saved debug toggles act only while the mode is on.** Today a noclip or time-of-day pin left on applies to
  every later load with nothing on screen saying so. One accessor, `debugManager.on(key)`, answers
  `enabled && settings[key]`; the two outside readers (`CollisionSystem`, `GameScene.showMap`) use it.
- **The panel is DOM, not a Phaser overlay.** "Optimise for desktop" means text fields, a filtered list of 211
  rooms and 40 item counts: native inputs do that and Phaser text rows do not. It is a `position: fixed` column
  320 CSS px wide on the right edge. From 1920 px of window width the canvas (1280 wide, centred) leaves a
  320 px bar there and the panel covers none of the game; on a narrower window it lies over the canvas's right
  edge and its header collapses it. It is not a Phaser object, so `UIScale`, `Viewport`, the overlay list and
  the touch rules do not apply to it and are not changed. It is not laid out for phones.
- **Keys typed in the panel never reach the game**, the way the character creator's name input does it
  (`CharacterCreator.createNameInput`): `stopPropagation` on the field's key events and
  `disableGlobalCapture` / `enableGlobalCapture` on focus. A click on a button, checkbox or list blurs it
  afterwards, so WASD walks again at once.
- **Teleport goes through the existing room swap** (`RoomManager.switchRoom`, or `switchRoomInstant` inside the
  room the player is in), so every on-room-change hook runs. The landing cell is the nearest walkable one
  (`GameScene.findWalkableNear`, as map click travel).
- **State edits and teleports apply only while the player is free to walk** (no overlay, ride, fade or step in
  progress), so no open list shows a stale wallet and nobody is moved out of a ride. Otherwise the panel's
  status line says `close what is open first`.
- **"Properties" is read as the player's other saved values**: energy and the job with its ticket count. There
  is no real estate in the game. Other `gamev2_*` values (stamps, painted cells, the character) stay with the
  browser's own storage editor.
- Code split: `DebugManager` keeps the mode, settings, flags, the world overlay, the cell description, teleport
  and the state setters (pure statics, unit-tested); a new `DebugPanel` is the DOM only.

Not chosen: keeping the Phaser menu beside the panel (two UIs for the same toggles); a raw JSON editor for the
save keys (the browser's devtools already are one); moving the canvas left to make room for the panel
(`Viewport.layout` is measured to the pixel by tests, and a collapsible panel is enough).

## Changes

### `src/DebugManager.js`

Remove: the menu (`menuVisible`, `menuObjs`, `menuRows`, `menuIndex`, `menuKeys`, `menuItems`, `openMenu`,
`closeMenu`, `paintMenu`, `handleMenuInput`), the stats text (`this.text`), `this.visible`, `setGrid`,
`cycleTod`, `setWallet`. Keep: settings and flag persistence, `flagCell`, `tilesAt`, `addNote`, `clearFlags`,
`exportCSV`, `rebuildLabels`, the overlay graphics. Rewrite the header comment.

Statics (no Phaser, no DOM):

- `requested(search)`: `const p = new URLSearchParams(search); return p.has('debug') && p.get('debug') !== '0'`.
- `roomList(config, filter)`: `[{ key, name }]` for every `config.rooms` key, sorted by key; with a filter, those
  whose key or `name` contains it, case-insensitive.
- `roomCells(config, room)`: `[w, h]` in cells, `Math.round((room.worldWidth || config.game.worldWidth) /
  config.game.gridSize)` and the same for height (what `findWalkableNear` computes).
- `target(config, room, x, y)`: where a teleport aims, `{ x, y, given }`, or null for an unknown room. With both
  `x` and `y` finite: floored and clamped into `roomCells` (`given: true`). Otherwise the room's arrival cell:
  `config.player.startX/Y` when `room` is `config.player.startRoom` and they are set; else the `targetX/Y` of
  the first transporter of any room (in `Object.keys` order) whose `targetRoom` is `room`; else the middle of
  the room.
- `amount(raw)`: `parseInt(String(raw).replace(/[^\d]/g, ''), 10)`, or null when that is NaN (today's wallet
  parse).
- State setters, each on a `Shop`, returning true when it changed something and false for bad input (nothing
  touched). None saves; the caller does.
  - `setMoney(shop, raw)`: `shop.money = amount(raw)`.
  - `setEnergy(shop, raw)`: `Number(raw)` must be finite; `shop.energy = Energy.clamp(n)`.
  - `setItem(shop, id, raw)`: `shop.itemById(id)` must exist and not be `Shop.eatsIn`; `n = Math.min(99,
    amount(raw))`; `shop.items[id] = n`, or the key deleted at 0; at 0, `shop.riding = null` if it was `id`.
  - `setCareer(shop, jobId, raw)`: `''` sets `shop.career = null`. Otherwise `jobId` must be a `Career.JOBS` id;
    `merged = amount(raw)`, or when that is null the job's saved `merged`, or 0; `shop.career =
    Shop.careerOf({ job: jobId, jobs: { ...(shop.career ? shop.career.jobs : {}), [jobId]: { merged, shifts,
    earned } } })` with `shifts` and `earned` kept from the job's saved record (0 without one).

Instance:

- Constructor: `settings` (defaults gain `clickTravel: false`, `panel: true`), flags, the overlay graphics and
  flag labels as today; `this.urlTod = scene.dayNight.forced` (the `?tod=` override, read before any pin);
  `this.cell = null`, `this.pinned = false`; the backtick, N, E, X listeners; one scene `pointerdown` listener
  `(pointer, over) => this.click(pointer, over)`; then `this.setEnabled(DebugManager.requested(location.search))`.
- `on(key)`: `this.enabled && !!this.settings[key]`.
- `setEnabled(on)`: sets `this.enabled`. On: `this.panel = new DebugPanel(this)`, and `applyTod()`. Off:
  `this.panel.destroy()` and null, overlay cleared, flag labels destroyed, `applyTod()`,
  `scene.shop.energyDrain = 1` (when the shop exists; at construction it does).
- `applyTod()`: `dayNight.forced = this.urlTod || (this.enabled ? this.settings.tod : null) || null`, then
  `dayNight.apply()`. `setTod(v)` (`null | 'day' | 'dusk' | 'night' | 'dawn'`) saves `settings.tod` and calls it.
- `set(key, value)`: `settings[key] = value`, save, `labelsDirty = true`; turning `grid` off clears the overlay
  and labels.
- `onBacktick()`: the title and intro guards and the three-in-900 ms count as today; then
  `this.setEnabled(!this.enabled)`.
- `flagKeysActive()`: `this.on('flagKeys')` (the grid no longer has to be on).
- `free()`: `scene.inputHandler.free && !scene.player.isMoving && !scene.roomManager.isTransitioning`.
- `describe(gx, gy)`: a runtime cell of the current room as
  `{ x, y, room, lx, ly, blocked, tiles, door, bump, seat, npc, flag }`: `room, lx, ly` from
  `roomManager.localize`; `blocked` from `isBlocked`; `tiles` from `tilesAt`; `door` the transporter of
  `rooms[currentRoom].transporters` on the cell (`targetRoom`, `targetX`, `targetY`); `bump` the `kind` and
  `group` of `roomManager.interactionAt(gx, gy)`; `seat` whether `roomManager.seatAt(gx, gy)` is one; `npc` the
  current room's NPC standing on it (`name`, `homeRoom`, `staff` / `local`); `flag` the note of
  `findFlag(room, lx, ly)`.
- `click(pointer, over)`: nothing unless `enabled` and `over.length === 0` (a click on the HUD's menu word or an
  overlay row is not a click on the world) and `scene.inputHandler.free`. The cell is
  `floor(pointer.worldX / GS), floor(pointer.worldY / GS)`. A click on the pinned cell unpins it. Otherwise the
  cell is described and pinned, `lastCell = { x: lx, y: ly, room, tiles }` as `inspect` set it, and with
  `on('clickTravel')` it calls `teleport(room, lx, ly)`. Replaces `inspect`.
- `teleport(room, x, y)`: returns a status string, which the panel shows.
  1. `!free()` → `'close what is open first'`.
  2. `t = DebugManager.target(scene.config, room, x, y)`; null → `'no such room'` (a cell of a stitched city's
     backdrop localizes to the city key, which is not a config room).
  3. `cell = (t.given && on('noclip')) ? [t.x, t.y] : scene.findWalkableNear(room, t.x, t.y) || [t.x, t.y]`.
  4. `at = roomManager.resolve(room, cell[0], cell[1])`; `at.room === roomManager.currentRoom` →
     `roomManager.switchRoomInstant(room, ...cell)`, else `roomManager.switchRoom(room, ...cell)`.
  5. Unpin. Return `'→ <room> (<x>,<y>)'`.
- `edit(fn)`: `!free()` → `'close what is open first'`; `fn(scene.shop)` false → `'not a valid value'`; else
  `shop.save(); shop.updateEffectChip(); scene.updateHUD();` and `'saved'`. The panel calls
  `debug.edit(s => DebugManager.setMoney(s, value))` and so on.
- `where()`: the readout as label and value pairs: room (`currentRoom`, and `› <district> "<name>"` when the
  district differs or has a name); cell (runtime, the district's own when it differs, and the sprite's px);
  facing (`player.currentDirection`), sprite depth, moving; room size (`roomCells` of the district), live tile
  sprites (`roomManager.floorSprites.length`), NPCs and doors of the current room; game date (`gameDate()`),
  period (`dayNight.period()`, with `pinned` or `?tod` when forced), fps (`game.loop.actualFps`); build
  (`window.GAME_BUILD ? GAME_BUILD.commit : 'source'`); flags (total, here).
- `update()`: nothing unless `enabled`. Each frame the cell under the mouse:
  `scene.input.activePointer.positionToCamera(scene.cameras.main)` over `GS` (so it follows a scrolling
  camera; if 4.2.0's `Pointer` has no such method, keep the `worldX/worldY` of the last `pointermove`). When
  it differs from the last one and nothing is pinned, `this.cell = this.describe(...)` and
  `panel.renderCell()`. Every 250 ms, `panel.sync()`. With `settings.grid`: the overlay and labels exactly as
  today (the red and yellow cells, `rebuildLabels`), which now also check `settings.grid` where they checked
  `visible`.

### `src/DebugPanel.js` (new)

`class DebugPanel { constructor(debug) … }`, DOM only; every decision is a call into `debug`. Added to
`index.html`'s script list straight after `'src/DebugManager.js'`. At load the file only defines the class:
`tools/build_dist.js` and the unit tests evaluate the script list where there is no `document`.

- One `<style id="debug-panel-style">` (added once, as `TouchControls` adds its own) and one
  `<div id="debug-panel">` on `document.body`: `position: fixed; top: 0; right: 0; bottom: 0; width: 320px;
  z-index: 2000; overflow-y: auto; box-sizing: border-box; background: rgba(16,20,24,.95); color: #ddd;
  font: 12px/1.5 monospace; border-left: 2px solid #00ff66` (the old menu's colours). Collapsed
  (`settings.panel` false) it is only its header, `bottom: auto; width: auto`.
- Header: `DEBUG`, a `name="collapse"` button (`debug.set('panel', …)`), and the status line
  `[data-debug="status"]`.
- Sections are `<details open>` with a `<summary>`, in this order:

  | Section | Controls (`name`) | Calls |
  |---|---|---|
  | Where | `[data-debug="where"]`, one line per pair | `debug.where()` in `sync()` |
  | Cell | `[data-debug="cell"]`: `cell x,y = <room> (lx,ly)`, `pinned`, blocked, each tile, door, bump, seat, NPC, flag note; hint `click a cell to pin it` | `debug.cell` in `renderCell()` |
  | Teleport | text `room-filter`; `<select name="room" size="8">` of `key — name`, the current district selected; number `x`, `y` (placeholder `arrival`); button `go`; checkboxes `clickTravel` ("click teleports"), `mapTravel` ("map click travel") | `DebugManager.roomList` on `input`; `debug.teleport(room, x, y)` on `go` and on a double click of an option (blank fields pass `undefined`); `debug.set` |
  | State | number `money`, number `energy` (0-100), `<select name="job">` (`none` + `Career.JOBS` names) with number `merged`; then one row per catalogue item that is not `Shop.eatsIn`, in catalogue order: its name and number `item:<id>` (0-99) | `debug.edit` with `setMoney`, `setEnergy`, `setCareer(shop, job, merged)`, `setItem` |
  | World | `<select name="tod">` auto/day/dusk/night/dawn; date input `date` (`gameDate()`); checkboxes `grid` ("collision + flags"), `noclip`, `fastHunger` | `debug.setTod`; `setGameDate(value)` (reloads; a cleared field passes `''`, the default date); `debug.set`; `shop.energyDrain = on ? Energy.DEBUG_FACTOR : 1` |
  | Flags | checkbox `flagKeys` ("N/E/X keys"); buttons `note`, `export`, `clear`; the last four flags | `debug.set`, `addNote`, `exportCSV`, `clearFlags` |

- `sync()`: rewrites Where and the flag lines, and sets each State and World field from the game unless that
  field is `document.activeElement`. `renderCell()` rewrites Cell. `status(text)` sets the status line; every
  call that returns a string goes through it, and `addNote` / `exportCSV` / `clearFlags` set `debug.info` as
  today, which `sync()` shows there.
- Events, delegated on the root:
  - `keydown`, `keyup`, `keypress` from an `INPUT`, `SELECT` or `TEXTAREA`: `stopPropagation()`. `Enter` in a
    text, number or date input commits (blur); `Escape` puts the game's value back and blurs.
  - `focusin` on those: `scene.input.keyboard.disableGlobalCapture()`; `focusout`: `enableGlobalCapture()`.
  - `change` commits the field. After a `change` on a checkbox or select, and after any button `click`,
    `document.activeElement.blur()`.
- `destroy()`: removes the root (the style may stay) and calls `enableGlobalCapture()`.
- Text goes in with `textContent`, never `innerHTML` (flag notes and room names are data).

### Other files

- **`src/systems/InputHandler.js`**: delete the "Priority 0.5" debug-menu block. Add `this.free = false` in the
  constructor; `handleInput()` sets `this.free = false` before `routeInput()`; `routeInput()` sets
  `this.free = true` on the line before its final `this.handlePlayerMovement()`. `free` is "this frame's input
  went to the player": nothing else owned it.
- **`src/systems/CollisionSystem.js`** (line 67): `this.scene.debugManager.on('noclip')`.
- **`src/GameScene.js`** (`showMap`, line 1050): `this.debugManager && this.debugManager.on('mapTravel')`.
- **`index.html`**: `'src/DebugPanel.js',` after `'src/DebugManager.js',`.
- **`tools/test_game.js`**: add `'DebugManager.js'` to the list of sources it loads.
- **`tools/browser/regress.js`**: the `debug-mode` check (Tests). **`tools/browser/README.md`**: name it in the
  list of what the regression covers.
- **Docs**: `docs/hud-input-touch.md`, the "Hidden debug menu" item becomes "Debug mode": the switch, the
  chord, the panel's sections, that saved toggles act only in the mode, that keys typed in the panel do not
  reach the game; its map-click-travel sentences stay. `CLAUDE.md` "Useful URL params": add `?debug`.
  `docs/architecture.md` File Structure: `src/DebugManager.js` and `src/DebugPanel.js`.
  `docs/shop-and-economy.md` ("the debug menu's `fast hunger` row") and `docs/progression.md` (two mentions of
  `debugManager.settings.mapTravel` and the "Debug menu: a row" line): reword to the panel and
  `debugManager.on('mapTravel')`. `docs/title-intro-dialogue.md` stays true (the chord is still ignored under
  the title and the intro).

One commit: `gamev2: debug mode — ?debug opens a panel with where you are, the cell under the mouse, a room
teleport and editors for the wallet, energy, items and the job; the hidden menu's rows move into it (#555)`.

## Data and interfaces

- URL: `?debug` / `?debug=1` on, `?debug=0` off. No other parameter changes.
- `localStorage.gamev2_debug_settings` gains `clickTravel` (false) and `panel` (true); `grid`, `flagKeys`,
  `mapTravel`, `tod`, `noclip` keep their meaning. No new key (`docs/online.md`'s key table is unchanged).
  `gamev2_debug_flags` and `gamev2_shop` are unchanged in shape; the setters write only values `Shop.load`
  already accepts.
- `scene.debugManager.settings.<key>` is no longer what other code reads: `scene.debugManager.on('<key>')`.
- `scene.inputHandler.free` (boolean, new).
- No config, map, art or build change. The deploy bundle gains one script through the script list.

## Tests

New `tools/tests/debug.test.js` (`D = game('DebugManager')`):

1. `requested`: true for `?debug`, `?debug=1`, `?notitle=1&debug`; false for `''`, `?debug=0`, `?debugger=1`;
   and true for `'?' + new URLSearchParams('?debug&date=2025-11-18').toString()` (what a date hop leaves).
2. `target` on `realConfig()`: for every room, the arrival cell is inside `roomCells`; the start room's is
   `config.player.startX/Y`; a room entered by a door gets that door's `targetX/Y`; a given cell is clamped
   (`-5, 9999` lands on an edge) and `given`; an unknown room is null.
3. `roomList`: every room once, sorted; `'devhouse'` finds the Devhouse floors; a room's display name finds its
   key; no match is `[]`.
4. Setters with `shopWith`: `setMoney('12,500')` gives 12500 and `'x'` returns false and leaves the wallet;
   `setEnergy` clamps 150 to 100 and -5 to 0 and refuses `'x'`; `setItem` adds a count, caps at 99, deletes at
   0, gets off a ridden bicycle whose count goes to 0, refuses an unknown id and a ramen bowl; `setCareer`
   makes a record whose `Career.levelOf` title matches the count, keeps another job's record and its own
   `shifts` / `earned`, and `''` clears it. After `shop.save()` each survives a `shopWith(saved())` reload.
5. `on`: on `Object.create(D.prototype)` with `settings.noclip` true, false while `enabled` is false.
6. Wiring, from the sources: `index.html` lists `DebugPanel.js` right after `DebugManager.js`; `InputHandler.js`
   has no `debugManager`; `CollisionSystem.js` and `GameScene.js` have no `debugManager.settings`.

Browser regression, one check `debug-mode` in `desktop()` (its own `boot` of `?notitle=1&nointro=1&debug`, with
`gamev2_debug_settings` `{ "noclip": true }` in storage; screenshot `debug-mode.png`):

- `#debug-panel` is there; Where names `roomManager.currentRoom` and the player's cell.
- Type `12345` into `money` and press Enter: `shop.money === 12345`, the HUD text has `¥12,345`, the player has
  not moved (the digits and Enter did not reach the game), and one step with a real key afterwards still moves
  them.
- Set `item:<a gear or drink id>` to 3: `shop.items[id] === 3`.
- Pick a room in another town in `room` (the option whose value is `Sapporo`) and click `go`: wait for
  `currentDistrict() === 'Sapporo'` and no transition; the player's cell is not blocked.
- Move the mouse over a cell beside the player: Cell shows that cell's coordinates.
- Boot the same storage without `debug`: no `#debug-panel`, and `debugManager.on('noclip')` is false.

Run, from `gamev2/`: `node tools/test_game.js debug` while working; once before the commit
`node tools/test_game.js`, `node tools/play.js check`, `python3 tools/check_generators.py`,
`python3 tools/sync_cities.py --check`, `python3 tools/test_blog_to_npc.py`, and
`node tools/browser/regress.js` (in the Workshop container with `REGRESS_TIME_SCALE`, see
`tools/browser/README.md`). Then play it at 1920x1080 and at 1440x900 (`serve.js start`, stop it after): each
panel control once, a teleport into a stitched city district and into an interior, the chord off and on, and
the game without `?debug`. Save the screenshots to `/work/media/`.

## Risks and open questions

- **The chord still opens debug on the live site, as it does today, and `?debug` now does too.** Everything it
  edits is the player's own browser storage. If the owner wants it closed to players, dropping the chord is
  one listener; hiding `?debug` in the deploy build would be a follow-up. The accounts plan (#543) should
  treat a wallet as untrusted either way.
- **"Properties"** is read as energy and the job. If it meant stamps, achievements or something else, each is
  one more setter and one more row in State.
- **A saved noclip, map travel or time-of-day pin stops applying without the mode.** Deliberate; whoever relied
  on it adds `?debug` or presses the chord.
- **Narrow windows**: under 1920 px wide the panel covers the canvas's right edge (the energy meter and the
  HUD's `menu` word at 1280 px). Collapse it; moving the canvas over was not worth touching `Viewport`.
- **Teleport lands where `findWalkableNear` says**: within 8 cells of the aim, else the aimed cell itself, which
  may be closed in. Noclip walks out. A room whose only way in is a lift or a ride is entered without the ride.
- **Phaser internals**: the key handling leans on Phaser listening for keys on `window` in the bubble phase,
  which the creator's name input already relies on.
