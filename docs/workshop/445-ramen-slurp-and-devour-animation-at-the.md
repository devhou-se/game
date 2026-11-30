# Ramen slurp and devour at the counter (#445)

Checked against this branch at `aa268db2`; paths are under `gamev2/` unless they start with `docs/workshop`.
Read from the code and from screenshots of the three counters as they are today. Nothing was built; the
bowl positions were tried as a paste-up on those screenshots (on the ticket: `445-design-bowl-positions-sketch.png`).

## Context

A bowl of ramen (`miso-ramen`, `shoyu-ramen`, `tonkotsu-ramen`: `eatIn` items in `Shop.DEFAULT_ITEMS`) is
ordered from the list a bump on a ramen counter opens. `Shop.buy` calls `Shop.use`, which applies the energy
and the effect, says the toast and ends with the "gulp" (the player's sprite pops and is tinted for 280 ms).
The list stays open over the player, so even the gulp is hidden behind the panel.

What the counters look like, measured:

| counter | venue | seat (`Seats.RULES`) | seat lift | counter top, px above the seat cell's top edge |
|---|---|---|---|---|
| Susukino stall (`susukino-ramen-stall-a/-b`, 3x3) | `ramen` | its middle stool, cell `[1,2]`, `face: 'up'` | -6 | 6 above to 6 below (its near edge is under the head) |
| Fukuoka yatai (`yatai-ramen`, 3x3) | `yatai` | the same rule | -6 | 12 to 4 above |
| ramen bars `ShopAsahikawa4`, `ShopOsaka7` (`izakaya-in-bar` over `izakaya-stool`) | `ramenya` | the stool, no `face` | -14 | 62 to 42 above (the bar's front face is between) |

At all of them the player faces north, back to the camera. A bar is reached only from a stool. A stall or a
yatai also opens from a bump on any other cell of it (an outer stool column, its side), standing.

The player can be any of eight cast members or a creator composite (textures built at run time), all on one
64x64 template. So per-character eating frames are out: every new picture must be independent of who eats.

Outcome: ordering a bowl closes the list; the player, on the counter's stool, leans to a bowl that has
appeared on the counter, slurps three times as the bowl goes down, wolfs the rest, and sits back as they
were, about 2.7 s in all. Money, energy, effect, toast, save and achievements are exactly as today and happen
at the moment of the order, before the first frame.

## Approach

**The pictures are the bowl and what comes off it; the player's part is the pose.** New art is a bowl in
four levels, two frames of noodles pulled taut and six of steam, lifted noodles, flecks and a sparkle.
The player keeps the back idle frame and moves by the lift `Seating` already gives a seat: a lean toward the
counter and a dip with each slurp. No frame of anybody is drawn or composed.

**Seen from behind, the noodles run from the bowl under the head.** The noodle picture hangs 32 px down
from the bowl's near rim and is drawn *below* the player, so the head always covers its end: at the bar it
crosses the bar's face from bowl to mouth, at a stall only its top shows and the head is in the bowl. The
steam, the chopsticks lifting noodles, and the flecks are drawn *above* the player but occupy only the space
over and beside the bowl. This works at any distance between head and bowl, which differs by 36 px between
the counters.

**Where the bowl stands and how far to lean is seat data**: an `eat: { lean, bowl }` on the pose in
`Seats.RULES`, beside `dy` and `face`. `Seating` adds a `lean` to the lift; a new small `src/Slurp.js` holds
the timeline (a pure table) and the three images, and sets `seating.lean` each frame.

**Ordered while standing, you take the counter's stool.** If the player is not on a seat with an `eat` pose,
the nearest such seat of the furniture that was bumped is found and the player slides onto it (one walk
tween, 200 ms), then the sequence runs. With no such seat the order is eaten as today, with the gulp.
After the sequence the player stays on the stool in its ordinary pose (the standing frame at the seat's lift),
free to walk; see Risks.

**Movement waits for the sequence; nothing else does.** While it plays, the direction keys do nothing.
Overlays, the menu and the HUD work as always. The sequence ends itself if the player is no longer on that
seat in that room (Time Travel, a debug warp).

**Only items marked `slurp: true` play it**: the three bowls. Curry and MOS burgers (`eatIn`, not slurped)
keep the gulp and the open list.

## Changes

### `src/utils/Seats.js`
- Header comment: `pose.eat` is `{ lean, bowl }`: a meal can be eaten on this seat at a counter to its
  north; `lean` is the px added to `dy` while eating (negative: toward the counter), `bowl` where the bowl's
  foot stands, in px from the cell's top edge (negative: above it), on the cell's centre column.
- Rules (starting values from the measurements; tune by eye in the browser like every pose):
  - the stall / yatai row: `pose: { face: 'up', dy: -6, eat: { lean: -4, bowl: -4 } }`;
  - a new row before the shared stool row: `{ kind: 'stool', pattern: /^izakaya-stool_/, pose: { dy: -14,
    eat: { lean: -10, bowl: -40 } } }`, and `izakaya-stool` leaves the shared row's pattern
    (`/^(devhouse-stool|devhouse-garden-seat)_/`).
- `Seats.mealSeat(index, from, at)` (pure): where a meal ordered at the furniture on cell `at` is eaten by
  someone on cell `from`. Returns `{ x, y, cell }` or `null`. Only seat cells that are `solid` and whose
  `pose.eat` is set count. The seat `from` is on wins; else, of the seat cells whose furniture footprint
  (`cell.x, cell.y, cell.w, cell.h`) covers `at`, the nearest to `from` (Manhattan, first on a tie; the
  cell's own coordinates are the index key). `at` may be null (then only the first case).

### `src/systems/RoomManager.js`
- `mealSeat(from, at)`: builds the seat index as `seatAt` does, returns `Seats.mealSeat(this.seatIndex, from, at)`.

### `src/systems/Seating.js`
- `this.lean = 0` ("px more, toward the counter, while a bowl is eaten there: Slurp sets it"), added in
  `update()`: `player.setLift(Seats.dyAt(a, b, t) + this.lean + ...)`. `onRoomChange()` zeroes it. Header
  comment gains a `lean` line.

### `src/Character.js`
- `slideTo(gridX, gridY)`: a straight move to a cell that asks no collision (the caller has a seat for it).
  Does nothing while `isMoving`. Sets `facingX/Y` and `updateDirectionSprite` from the signs of the offset,
  `isMoving`, `startGridX/Y`, `targetDeltaX/Y` (the whole offset), `speedMultiplier = 1`, then
  `playWalkAnim()` and `executeMovement()`. `Seating` and `Bicycle` already read `startGrid` and
  `getTargetPosition()`, so the lift slides in and a ridden bicycle is put away.

### `src/Slurp.js` (new; `index.html` script list after `src/Bicycle.js`)
Header comment in the manner of `Seating.js`. Loaded by `tools/test_game.js` too (add `'Slurp.js'` to its list).

- `Slurp.STEPS`: the timeline, one row a step: `{ ms, bowl, noodles?, fx?, lean, dip? }`. `bowl` 0..3 is
  the bowl's frame, `noodles` 0|1 and `fx` 0..5 a frame or absent, `lean` 0|1 the share of the seat's
  `eat.lean`, `dip` px more toward the bowl.

  | step | ms | bowl | noodles | fx | lean | dip |
  |---|---|---|---|---|---|---|
  | served | 300 | 0 | | 0 steam | 0 | |
  | leans in | 200 | 0 | | 1 steam | 1 | |
  | slurp `i` = 0, 1, 2: lift | 140 | `i` | | 2 lift | 1 | |
  | ... pull | 130 | `i` | 0 | 3 flecks | 1 | 2 |
  | ... pull | 130 | `i` | 1 | 4 flecks | 1 | 3 |
  | devour, four times | 90 | 2 | | 3, 4, 3, 4 | 1 | 3, 1, 3, 1 |
  | sits back | 450 | 3 | | 5 sparkle | 0 | |
  | done | 200 | 3 | | | 0 | |

  2710 ms. `Slurp.TOTAL` is the sum; `Slurp.at(ms)` returns the step at an elapsed time, `null` at or past
  the end (pure).
- `Slurp.LEAN_MS = 120` (the lean moves to its target linearly over this), `Slurp.NOODLES_DY = -6` (the
  noodles start this far above the bowl's foot).
- `constructor(scene)`: `active = false`; the three images are made on first use and kept, as
  `Seating.covers` are.
- `start(at)`: returns false when already `active`, the player is moving, or `rm.mealSeat(player cell, at)`
  is null. Else: remember the room (`rm.currentRoom`) and the seat's cell, `ms = 0`, `leanNow = 0`,
  `active = true`; if the seat is not the player's cell `player.slideTo(x, y)`, else turn the player north
  as `Seating.settle` turns one (`facingX/Y`, `updateDirectionSprite(0, -1)`, `setIdleFrame()`). Returns true.
- `update(delta)` (from `GameScene.update`, right after `this.seating.update()`, with `this.game.loop.delta`,
  so the browser harness's slow motion slows it too): nothing unless `active`; nothing more while
  `player.isMoving` (the slide). `stop()` if the room or the player's cell is no longer the remembered one or
  the seat there has no `pose.eat`. Then `ms += delta`; `step = Slurp.at(ms)`, `stop()` when null. Move
  `leanNow` toward `step.lean * eat.lean` by at most `|eat.lean| * delta / LEAN_MS`;
  `scene.seating.lean = Math.round(leanNow) - (step.dip || 0)` (seen on the next frame). Place, with
  `X = (x + 0.5) * GS`, `Y = y * GS + eat.bowl` and `d = player.sprite.depth`:
  - bowl `slurp-bowl-<bowl>`, origin (0.5, 1) at (X, Y), depth `d - rm.yDepth(0.5)`;
  - noodles `slurp-noodles-<noodles>`, origin (0.5, 0) at (X, Y + NOODLES_DY), depth `d - rm.yDepth(0.25)`, hidden when absent;
  - fx `slurp-fx-<fx>`, origin (0.5, 1) at (X, Y), depth `d + rm.yDepth(0.5)`, hidden when absent.
  (The half steps are `Bicycle`'s: tiles are whole steps, the player +5, so all three sort with the player,
  over the counter.)
- `stop()`: hide the images, `scene.seating.lean = 0`, `active = false`.

### `src/Shop.js`
- The three bowls in `DEFAULT_ITEMS` gain `slurp: true`. `Shop.slurps = (item) => Shop.eatsIn(item) && !!item.slurp`.
- `checkShopInteraction` remembers the cell before `showShop`: `this.bumped = { x: gridX, y: gridY }`.
- `use()`: everything up to the gulp is untouched. Before the gulp:
  `if (Shop.slurps(item) && this.scene.slurp && this.scene.slurp.start(this.bumped)) return;` (comment: a
  bowl of ramen is slurped at the counter instead).
- `buy()`: its last line becomes `if (this.scene.slurp && this.scene.slurp.active) this.hide(); else this.repaint();`
  (the list gets out of the way of the bowl).
- Header comment: one sentence on the sequence.

### `src/systems/InputHandler.js`
- In `routeInput`, after the menu-navigation branch and before the tram branch:
  `if (this.scene.slurp && this.scene.slurp.active)` sync `lastKeyState.up` / `.down` as the tram branch
  does and `return`.

### `src/GameScene.js`
- `this.slurp = new Slurp(this);` after `this.seating`; `this.slurp.update(this.game.loop.delta);` after
  `this.seating.update();`.

### `tools/generate_slurp_art.py` (new; `ART_TOOLS` in `tools/check_generators.py`)
In the manner of `generate_cooler_art.py`, drawn with `house_look.py` (`pixmap`, `stamp`, `double`, `RAMPS`,
`INK`): half size, pixel-doubled, sheet colours only, opaque pixels only, a 1 px ink edge on the bowl and
chopsticks. Writes twelve PNGs to `assets/sprites/` and registers each key in `config.json` `spriteMetadata`
as `{frameCount: 1, anchorX: 0.5, anchorY: 0.5}` with no `tileNames` entry (they are not tiles; as
`generate_tower_deck_art.register_pictures`), rewriting the file only when something changed.
`--preview OUT.png` pastes the frames of each step over a crop of a stall and of the bar, 3x.

| key | size | what |
|---|---|---|
| `slurp-bowl-0` .. `-3` | 32x24 | a white bowl with a red band, about 24x16, foot on the bottom edge, seen from the eater's side so the inside shows: full (gold broth, pale noodles, a green, a pink and a brown topping), two thirds, one third, empty (white inside, a drop or two) |
| `slurp-noodles-0`, `-1` | 16x32 | three or four pale strands top to bottom within the middle 10 px, the two frames a wiggle apart |
| `slurp-fx-0`, `-1` | 48x48 | steam: two wisps over where the bowl is (the bowl is the bottom-centre 24x16; leave it clear) |
| `slurp-fx-2` | 48x48 | chopsticks holding a bundle of noodles lifted about 24 px over the bowl, a wisp of steam |
| `slurp-fx-3`, `-4` | 48x48 | flecks of broth flying left and right of the bowl, nearer then wider |
| `slurp-fx-5` | 48x48 | two small four-point sparkles over the bowl |

Nothing in an fx frame may sit below the bowl's foot or over its middle: at a stall the head is there.

### Tests and docs
- `tools/tests/ramen-bar.test.js`: in the #497 test, `ShopOsaka6` becomes `ShopOsaka7` (the stand bar is
  6, the ramen shop 7; the test fails on this branch and on master, #527). Take the two bars from the file's
  `ROOMS` keys instead of naming them again.
- `tools/browser/regress.js` gains a check (below); `tools/browser/README.md`'s list names it.
- `docs/architecture.md`: `src/Slurp.js` in the file list; "Sitting on furniture": `pose.eat`, `Seating.lean`,
  `Seats.mealSeat`, `Character.slideTo`. `docs/shop-and-economy.md`: the `slurp` field and the sequence
  under "Eaten where it is sold", and that the list closes on a bowl. `docs/generators-and-checks.md`: the
  new art tool where the others are listed.

## Data and interfaces

- `Shop.DEFAULT_ITEMS`: `slurp: true` on three items. No save-blob change, no new localStorage key.
- `Seats.RULES`: `pose.eat = { lean, bowl }`; one row split in two.
- `config.json`: twelve `spriteMetadata` keys (`slurp-bowl-0..3`, `slurp-noodles-0..1`, `slurp-fx-0..5`).
  No `tilePalette`, room or map change; no room is touched.
- No new key binding, overlay or URL parameter.

## Tests

Unit, new `tools/tests/slurp.test.js` unless said otherwise:
- timeline: `Slurp.TOTAL` is the sum of `STEPS` and between 2500 and 3500; the first and last steps have
  `lean` 0; the last has no `noodles` or `fx`; `bowl` never goes down, starts 0, ends 3; `Slurp.at` at 0,
  at each step boundary, at `TOTAL - 1`, and null at `TOTAL`.
- art: every frame the timeline names exists at its size, is registered (`frameCount` 1, no `tileNames`),
  is whole 2x2 blocks, and every opaque colour is a `house_look.py` tone (read `RAMPS` as
  `shogi-parlour.test.js` does); the four bowls differ; no fx frame has an opaque pixel in its bottom-centre
  24x16.
- `Shop.slurps`: true for the three bowls only (false for the curries, the burgers, `kaisen-don`).
- a slurped order, with `shopWith` and a fake `scene.slurp` whose `start` records its argument and sets
  `active`: `start` got the bumped cell, no tween was added, the list is hidden; with `start` returning
  false the gulp tween is added and the list stays; in both, and with no `scene.slurp`, money, energy,
  `effects`, `used`, the toast and the saved blob are identical. A curry never calls `start`.
- `Seats.mealSeat` on the real rooms (`worldWith(false)`, `world.seats`): from a bar stool, that stool; from
  below a stall's outer column bumping it, the stall's middle stool; from beside a yatai, its stool; a konbini
  counter, null. Every ramen counter's seat (the #497 test's list) has numeric `eat.lean < 0` and `eat.bowl < 0`.
- the existing `ramen: an eat-in item is ordered one at a time...` test stays as it is and passes.

Run, from `gamev2/`: `node tools/test_game.js shop ramen seats slurp` while working; once before
committing `node tools/test_game.js`, `python3 tools/check_generators.py` (the new tool must be `ok`, and
`make_worldmap` unchanged), `node tools/play.js check`, `python3 tools/sync_cities.py --check`,
`python3 tools/test_blog_to_npc.py`.

Browser:
- `tools/browser/regress.js`, new check `ramen-slurp` in `ShopAsahikawa4` with real keys: onto a stool, bump
  the bar, ENTER on the first row. Assert: the list is closed and `slurp.active`; a held direction key does
  not move the player; the bowl image is visible above the bar cell and under the player's depth; the lift
  reaches `dy + eat.lean`; the bowl's texture ends on `slurp-bowl-3`; then `active` is false, all three
  images hidden, lift back to `dy`, energy and the food effect as a plain `use` gives, and one step south
  leaves the stool. Screenshot mid-slurp. Run the whole regression once (`REGRESS_TIME_SCALE=3` in a Workshop container).
- By hand through `tools/browser/serve.js`, desktop 1280x960 and a phone (landscape 667x375 and portrait,
  `touch`, with the d-pad and the `[ order & eat ]` button): a Susukino stall from its stool and from an
  outer column (the slide), a Fukuoka yatai, a ramen bar; as James and as a creator character. Save
  screenshots of served, a pull, the devour and the end to `/work/media/`, look at them, and tune `eat` and
  the art there. Check `?tod=night` once at a stall.

## Risks and open questions

- **"Returns the player to standing"** is read as: the sequence ends and the player is in the ordinary pose
  again, still on the stool (which shows the standing frame), able to walk. Stepping them off the stool is not
  done: at a bar the stool is the only place to order from.
- **The slide** crosses the cart's art for 200 ms when a yatai is ordered at from its side; from an outer
  stool column it is one diagonal cell. It skips collision on purpose: the target is a seat cell, which no
  NPC can stand on.
- **From behind the mouth is never seen.** The lifted noodles, the taut strands under the head, the dips and
  the bowl going down carry it; at a stall the head hides most of the strands. If review wants it plainer,
  the levers are the `eat` values and the fx art, not the structure.
- **The stall's bowl stands in front of the shelf bowls painted on the stall** (same height). It reads as
  one taken down; move `bowl` a few px if it does not.
- **One bowl drawing** serves miso, shoyu and tonkotsu.
- **No skip**: 2.7 s (2.9 with the slide) without walking. ESC still opens the menu; a room or cell change
  ends the sequence.
- A key held north when the sequence ends bumps the counter and opens the list again, as it does today
  after ESC.
- #527 (open, the same one-word test fix) is closed by this change.
