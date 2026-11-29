# A bicycle you buy and ride (#438)

Checked against `master` at `ba2946db`; paths are under `gamev2/` unless they start with `docs/workshop`.
Read from the code; nothing was built or prototyped.

## Context

The ticket: "Add bicycles (that can be ridden)": "add them to items for now. idk about dismounting.
purchasable, not default".

Today the only gear is the Fishing Rod (`Shop.DEFAULT_ITEMS`, `permanent: true`): bought once, and using it
from Items only reads its description back (`Shop.use`). Nothing changes how the player moves except the
sprint and the timed `speed` effects of food and drink (`Shop.movementModifier`, read by
`InputHandler.handlePlayerMovement`). The world already has a bicycle picture: the parked `bicycle-blue_0_0`
street prop (pack art, 64x64, side view facing right, loaded at boot with every `spriteMetadata` sprite).

Outcome: a **Bicycle** is sold at every konbini counter and every Dan Takote checkout. Nobody starts with
one. Using it from Items gets you on; using it again gets you off. On it you are drawn on a bicycle and
every step is 50% faster. It is ridden outdoors only: through a door it waits outside, and you are on it
again when you come out.

## Approach

**Riding is a switch on the item, not a passive bonus.** The sizing note read the ticket as "faster while
owned, no sprite, no dismount". That is cheaper, but nothing is ridden and the speed could never be turned
off, so the design takes the title at its word. Dismounting, which the ticket leaves open, is answered with
what the game already has: Items is reachable from the menu, the wallet and the energy meter, on keys and on
touch, so **use = get on / get off** needs no key binding (the rule: no new bindings).

**Where you cannot ride, you do not have to get off.** `shop.riding` (saved) says you chose to ride.
Whether you are on it this frame, `mounted`, is one pure rule: riding, and outdoors (the room is not
`interior`), and not on a seat, and the player's sprite is shown (a streetcar hides it), and not on a train.
Off it the bicycle is not drawn and gives no speed; nothing is "parked" in the world. So a konbini, a bench,
a train and a tram all work as they do now, and you are back on the bicycle afterwards without a trip to
Items.

**The picture is one more image that follows the player**, as `Seating`'s covers are: no change to
`Character`, to collision or to the camera. Left and right use the pack's `bicycle-blue_0_0` (flipped for
left). There is no art of a bicycle seen from the front or the back, so two 64x64 textures are drawn in code
once, in that sprite's own colours and 2 px pixels (the way `ItemIcons` and `AmbientBoats` draw theirs): no
PNG, no `config.json` edit, so this is code-only work. The rider is lifted onto the saddle with
`Character.setLift`, the lift a chair uses. The walk cycle keeps playing while moving: the legs pedal.

**Speed** multiplies with everything else (`ride.speed` 1.5: 7.5 cells a second, 15 with the sprint). It
works on an empty energy meter, as speed drinks do. A cell ridden costs the energy a cell walked does.

**One bicycle, data-first.** The catalogue row carries `ride: { speed, sprite }` and the state is the item's
id, so a second colour later (`bicycle-orange_0_0` exists) is a catalogue row and a palette, not new code.
Only the blue one is added now.

## Changes

### `src/Shop.js`

- `DEFAULT_ITEMS`, under `// --- gear ---`, after the rod:

  ```js
  { id: 'bicycle', name: 'Bicycle', price: 4800, where: 'counter', category: 'gear',
    icon: { shape: 'bicycle', colors: { a: '#588cc6', b: '#2e2f54', c: '#d1e2eb', d: '#e23a3a' } },
    desc: 'use it from Items to get on or off. speed +50% outdoors.', permanent: true,
    ride: { speed: 1.5, sprite: 'bicycle-blue_0_0' } },
  ```

  `where: 'counter'` puts it on the `counter` list (konbini tills, station and airport kiosks) and on no
  shelf (`drinks` / `snacks` filter by category). Add `'bicycle'` to the id list of `VENUES.discount`.
- `load()`: `this.riding` is `raw.riding` when that id is in the catalogue, has a `ride` and is owned
  (`this.items[id]`), else `null`. `save()`: `if (this.riding) blob.riding = this.riding;` (absent until
  used, like `omikuji`; `v` stays 4).
- `use(id)`: before the `permanent` line, `if (item.ride) return this.toggleRide(item);`.
- New `toggleRide(item)`: flips `this.riding` between `item.id` and `null`, `save()`, then
  `this.toast(Bicycle.line(item, !!this.riding, Bicycle.indoors(this.scene)))`. Nothing is consumed, `used`
  is not counted, no gulp.
- New `rideSpeed()`: `item.ride.speed` when `this.riding` names a catalogue item with a `ride` and
  `this.scene.bicycle && this.scene.bicycle.mounted`; else 1.
- `movementModifier()`: returns `null` only when there is no active effect **and** `rideSpeed()` is 1;
  otherwise `speed` is the effects' product times `rideSpeed()`, and `scramble` is
  `steady ? 0 : Math.max(0, ...fx.map(...))` (the `0` matters: with no effects `Math.max()` is `-Infinity`).
  `InputHandler` does not change.
- `render()`, Items branch (`inv`): after the `sells` / `energy` cases, `else if (item.ride)` writes
  `riding` (`#66ff88`) or `parked` (`#888888`) at the row's right end, same size and place as `energy +N`.
- Header comment and the `EFFECT_KINDS` comment: one line each saying a `ride` item is switched from Items
  and read through `movementModifier`.

### `src/Bicycle.js` (new)

Header comment in the style of `Seating.js`. Pure statics (no Phaser, loaded by the tests) and a small
follower class:

- `Bicycle.LIFT = -14`, `Bicycle.LEAD = 10` (px; starting values, see Tests: tuned by eye).
- `Bicycle.isMounted({ riding, interior, seated, visible, onTrain })` -> boolean, the rule above.
- `Bicycle.indoors(scene)` -> `!!(rm && scene.config && (scene.config.rooms[rm.currentRoom] || {}).interior)`
  (DayNight's lookup: a stitched city has no config room and is outdoors).
- `Bicycle.view(ride, direction)` -> `{ key, flipX, dx, over }`:

  | `direction` | `key` | `flipX` | `dx` | `over` (drawn over the rider) |
  |---|---|---|---|---|
  | `right` | `ride.sprite` | false | `+LEAD` | false |
  | `left` | `ride.sprite` | true | `-LEAD` | false |
  | `down` | `bicycle-ride-front` | false | 0 | true |
  | `up` | `bicycle-ride-back` | false | 0 | false |

  `dx` puts the saddle (left of the sprite's middle) under the rider.
- `Bicycle.line(item, on, interior)`, the toast:
  on outdoors `Bicycle: on you get. speed +50% outdoors. use it again to get off` (the number from
  `Shop.EFFECT_KINDS.speed.describe(item.ride.speed)`); on indoors
  `Bicycle: it waits by the door. you are on it as soon as you are outside`; off
  `Bicycle: you get off. use it again to ride`. The name is `item.name`.
- `Bicycle.PALETTE` and `Bicycle.SHAPES = { front, back }`: 32 strings of 32 characters each, one character
  a 2x2 px block, `.` transparent; `Bicycle.pixels(name)` -> 32x32 grid of CSS colours or null (pure, as
  `ItemIcons.pixels`). Palette, from the pack sprite: outline `#0a1627`; frame `#588cc6`, `#556a96`,
  `#2e2f54`; tyre `#848295`, `#50577a`; basket and saddle `#d1e2eb`, `#a2a3bd`, `#78768a`, `#565c7a`,
  `#413f53`; reflector `#e23a3a`. Both maps are mirror-symmetric left to right and keep to the pack sprite's
  rows (ink in rows 8-29 only, the tyre's bottom on row 29, so all three views stand on one ground line):
  - `front`: tyre 4 columns wide in the middle (cols 14-17, rows 19-29); mudguard and fork crown in frame
    blue above it (cols 13-18, rows 17-20); a basket (cols 10-21, rows 10-17); the handlebar across the top
    (cols 6-25, rows 8-9) with dark grips at its ends.
  - `back`: the same tyre; a mudguard in frame blue (rows 17-22) with a 2x1 red reflector; the saddle
    (cols 11-20, rows 13-16); only the handlebar's two ends (cols 6-9 and 22-25, rows 8-9).
- `Bicycle.ensure(scene)`: adds the two canvas textures (`bicycle-ride-front`, `bicycle-ride-back`, 64x64)
  if missing (`textures.addCanvas`, as `ItemIcons.ensure`).
- `constructor(scene)`: `mounted = false`, `image = null`.
- `update()`, every frame: `item` = the catalogue item `scene.shop.riding` names (none: not mounted, and no
  seat lookup is made). `seated` = `rm.seatAt` of the cell stepped from or the cell stepped to (the two
  cells `Seating.update` reads). `this.mounted = Bicycle.isMounted(...)` with `visible: player.sprite.visible`
  and `onTrain: trainTravel.riding`. Not mounted: hide the image and return. Mounted: make the image on
  first use (`scene.add.image`, origin 0.5/0.5, after `Bicycle.ensure`), then from
  `Bicycle.view(item.ride, player.currentDirection)`: texture, `flipX`, position
  `(sprite.x + dx, sprite.y)`, depth `sprite.depth + rm.yDepth(over ? 0.5 : -0.5)` (tile depths are whole
  steps, the player's is `+5`; half a step stays beside the rider in the sort), visible.
- `if (typeof window !== 'undefined') window.Bicycle = Bicycle;`

### Wiring

- `src/GameScene.js`: `this.bicycle = new Bicycle(this);` after `this.shop = new Shop(this)`. In `update()`,
  `this.bicycle.update();` between `this.updateCharacterDepths()` and `this.seating.update()`.
- `src/systems/Seating.js` `update()`: the lift becomes
  `Seats.dyAt(a, b, t) + (scene.bicycle && scene.bicycle.mounted ? Bicycle.LIFT : 0)` (mounted is never true
  on a seat, so the two never add). The train branch's `setLift(0)` stays. One line in the header comment.
- `src/ItemIcons.js`: `SHAPES.bicycle`, 16x16 in the file's alphabet: side view facing right as the pack
  sprite, two wheels (`o` rim, `k` tyre), frame `a` shaded `b`, saddle and grips `o`, basket `c` / `e`, a
  `d` reflector. It must pass the icon test (16 rows of `[.oweakbcd]{16}`, over 40 inked pixels, unlike
  every other icon) and be looked at in a list.
- `index.html`: `'src/Bicycle.js',` after `'src/Shop.js'` in the `build:scripts` list.
- `tools/test_game.js`: `'Bicycle.js'` after `'Shop.js'` in the list of sources it loads.

### Docs

- `docs/shop-and-economy.md`: a "Bicycle (issue #438)" subsection (the item, where sold, the switch, the
  mounted rule, the speed, the three views, the save field, how to add a second one); `riding` in the Save
  blob bullet; Bicycle on the `counter` and `discount` rows of the bump table and in the Catalogue bullet
  (`ride`).
- `docs/architecture.md` File Structure: a `src/Bicycle.js` line. `CLAUDE.md` index: "the bicycle" in the
  `shop-and-economy.md` row.
- `tools/browser/README.md`: the new check in the first paragraph's list.

## Data and interfaces

- Catalogue: new optional item field `ride: { speed, sprite }`; new item id `bicycle` (a save-file key).
- Save blob `gamev2_shop`: optional `riding: '<item id>'`, absent when not riding and in older blobs, which
  load and save unchanged. A `riding` whose item is unknown, not a ride or not owned loads as not riding.
- Scene: `scene.bicycle` (`mounted`, `image`). Textures `bicycle-ride-front`, `bicycle-ride-back`.
- No `config.json`, map, palette, generator or key-binding change.

## Tests

Unit, new `tools/tests/bicycle.test.js` (names start `bicycle:`):

- the catalogue row: gear, permanent, `ride.speed` 1.5, `ride.sprite` a file in `assets/sprites/`, price
  4800; sold by exactly the venues `counter` and `discount`.
- `Bicycle.isMounted`: true for riding outdoors; false for each of not riding, interior, seated, hidden,
  on a train.
- `Bicycle.view`: the four rows of the table. `Bicycle.pixels`: both maps 32x32, known colours only,
  mirror-symmetric, ink only in rows 8-29 with ink on row 29, `front` and `back` differ.
- `Bicycle.line`: the three lines.
- the switch, with `shopWith({ items: { bicycle: 1 } })`: `use('bicycle')` sets `riding`, saves
  `riding: 'bicycle'`, leaves `items` and `used` as they were, toasts; again clears it and the saved blob
  has no `riding`; `use` without owning one does nothing; the Fishing Rod still toasts its description.
- loading: `riding` for an unowned bicycle, for `fishing-rod` and for an unknown id is `null`; a v4 blob
  without the field round-trips without it.
- speed: `movementModifier()` is `null` when not riding or when `scene.bicycle.mounted` is false;
  `{ speed: 1.5, scramble: 0 }` when mounted; 2.25 with Zone Energy active; with Vodka Redbull the wobble is
  still 0.2.

Existing tests to update, strictly: both pinned lists in `tools/tests/don-takote.test.js` gain `'bicycle'`
last. `shop.test.js` (icons), `energy.test.js` (gear restores nothing), `career.test.js` (desc at most 66)
and `build.test.js` (script list) must pass as they are.

Browser regression, new `cleanly('bicycle-ride', ...)` in `tools/browser/regress.js` straight after
`konbini-exit` (the player is on the street; `shopDoor` is the way back in), with real keys:
give `shop.items.bicycle = 1`, clear `shop.effects` and `shop.riding`, open Items (`shop.showInventory()`),
ArrowDown to the Bicycle row, Enter: `shop.riding === 'bicycle'`, no overlay, then `bicycle.mounted`, the
image visible and `player.lift === Bicycle.LIFT`. One step along a free cell: the step's
`player.speedMultiplier`, recorded inside the hold condition, is 1.5, and the image has the side texture,
the flip for that direction and sits `LEAD` ahead of the player; screenshot `regress_bicycle.png`.
`__t.place` into `shopDoor.room`: not mounted, image hidden, lift 0, `riding` kept; back outside: mounted
again. Items and Enter again: `riding` null, image hidden, lift 0, no `riding` in `localStorage`. Then remove
the item and save, so no later check starts on a bicycle.

Run, from `gamev2/`: while working `node tools/test_game.js bicycle shop takote energy build`; once before
committing `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, and
`REGRESS_TIME_SCALE=3 node tools/browser/regress.js` (not beside the unit tests). The script list changed, so
also the built page once: `node tools/build_dist.js`, `node tools/browser/serve.js start --dist`,
`PORT=<port> node tools/browser/smoke.js`, `node tools/browser/serve.js stop`.

By playing (`node tools/browser/serve.js start`, stop it after), with real keys, on desktop and on a
landscape phone with `?touch=1`; screenshots to `/work/media/`, looked at:

- buy it at a konbini till (the row, `owned` afterwards, "you already have one") and at a Dan Takote;
- Items -> Bicycle: the `riding` / `parked` word, the toasts;
- ride in all four directions, standing and moving, by day and `?tod=night`: the rider sits on the saddle,
  wheels on the ground, nothing floats or doubles. Tune `LIFT`, `LEAD` and the two maps here;
- behind a building and past an NPC (depth), in the stitched city and in a single-room town;
- into and out of a konbini; onto and off a station bench; a train ride and a streetcar ride: off the
  bicycle for each, back on after;
- sprint on it, and on an empty meter; reload the page while riding.

## Risks and open questions

- **The reading of "ridden"** (a switch in Items, drawn, outdoors only) is the design's, not the ticket's,
  and is larger than the sizing note's passive bonus. If the owner wants the passive one, it is the
  catalogue row plus `rideSpeed()` returning the speed whenever the item is owned; `Bicycle.js` drops out.
- **Price and shops are guesses**: ¥4,800 against a ¥5,000 starting wallet (affordable at once, at the cost
  of everything else) and sold wherever the rod is. Both are one line.
- **Front and back views are drawn by an agent in code.** They are judged by eye; if they cannot be made to
  read as a bicycle, fall back to the side sprite for all four directions (keeping the last left/right
  flip) and say so in the summary.
- **Speed stacks**: bicycle x sprint x a drink x a food reaches about 9.5x (today's ceiling is about 6.3x).
  A step cannot be shorter than a frame or two, so the real ceiling barely moves, but ride Tokyo flat out
  once and watch the chunk streaming.
- **Energy** is spent per cell, so riding empties the meter 1.5 times as fast by the clock. Left as it is.
- **Station platforms are outdoors** (`interior` is the only indoor flag), so you can ride along one.
- The ridden bicycle is the pack's parked one, basket and all; a parked bicycle prop in the street is still
  only scenery.
