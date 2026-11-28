# 377: MOS Burger in Osaka — walk in, sit at a table, order a burger and eat it there

Commit the implementation as `gamev2: ... (#377)`. Paths below are under `gamev2/`. Cells are measured on
master `742d89b6` (which has #367); rooms touched: **`Osaka`** and the new **`MosOsaka1`**.

## Context

The owner wants a MOS Burger "you can sit in and buy from": a front on a street of one existing town, an
interior with a counter and seats, and burgers bought and eaten on the spot with #367's mechanic (no second
mechanic). The town defaults to Osaka.

What #367 left to build on: a catalogue item with `eatIn: true` is ordered one at a time and eaten where
it is sold (`[ order & eat ]`); a venue is one row in `Shop.VENUES` and one in `Interactions.RULES`; a
seat is a row in `Seats.RULES`, and pressing from a seat towards a shop cell opens the list while seated.

Everything below was built as a throwaway blockout on master and played (stand-in art; nothing of it is
in this branch): in headless Chromium at 1280x960 and 844x390 the player walks in from Osaka (46,17), sits
on a chair, presses towards the table, the list opens seated, ENTER takes ¥480 and gives +80 energy and
the effect, nothing is carried, no console errors. `play.js lint MosOsaka1 Osaka`: 0 errors, 0 warnings;
`play.js check`: no problems. Screenshots: `/work/media/377_blockout_*.png`.

## Approach

1. **Site: the east end of Dotonbori's north bank**, a 3x4 front `mos-front` stamped at **(45,13)**
   (cells 45–47 x 13–16), door **(46,16)**, door front (46,17) on the boardwalk beside the wheel. On
   master that ground holds a shrub and, on (46,18), a lamp.
2. **A dedicated interior generator** `tools/generate_mos.py` on `interiors.Interior`, after
   `generate_pub.py`: room `MosOsaka1`, name "MOS Burger", door found by sprite and kept through an Osaka
   rebuild by an `OWNED_DOORS` row. Not `generate_houses.py --shops`: its floor is 7x5 and its
   `ShopOsaka<n>` numbers are #398's.
3. **Its own art**, in the house look, from one new tool `tools/generate_mos_art.py`: the front and a
   14-sprite `mos-in-*` kit.
4. **Three `eatIn` burgers** and one venue `mos`. The counter **and every table** are the venue's cells,
   and the chairs are seats: sit, press towards the table, order and eat. The counter also serves a
   standing player. No new game code beyond table rows and one icon shape.

### Other tickets on the same ground (read before touching `generate_osaka.py`)

#397's design (not on master at the time of writing) fills every lot in Osaka and stamps
`osaka-sign-tower-a` (3x7) at (45,10) with the same door cell (46,16), sealed for good (#398 opens other
doors). MOS Burger takes that lot:

- **#397 not on master:** apply "Changes" as written. #397 then leaves `osaka-sign-tower-a` unplaced.
- **#397 on master:** replace its `b.stamp('osaka-sign-tower-a', 45, 10)` with `b.stamp('mos-front', 45, 13)`,
  put `shrub-small` back on (46,10), keep its lamp on (47,18) and its rail on row 19, and take the tower's
  row out of whatever #397 lists it in (`tools/tests/osaka.test.js` front table, `PLACED` in
  `generate_osaka_art.py`, the Osaka table in `docs/landmarks-and-towns.md`); `sign-tower-a` is then drawn
  and unplaced like `-b`, or dropped if a test demands every drawn sprite be placed.

## Changes

### Art: `tools/generate_mos_art.py` (new)

Modelled on `tools/generate_izakaya_art.py`: `house_look` only (pack ramps, `hl.INK` outline, drawn at
32 px a cell and doubled), no other kit's PNG read, `--sheet out.png`, sprites saved to
`assets/sprites/<key>.png` and registered with `art_register.register(built, GLOW)`. A re-run is
byte-identical.

| Key (`_0_0`) | Cells | What |
|---|---|---|
| `mos-front` | 3x4 | Top row (walked behind): parapet and a roof sign box with the red M. Below: green fascia with a red M tile and `MOS BURGER` in cream (`hl.text`), a red and cream awning, cream tile wall, a dark-glass window each side, a glass door in a red frame in the **middle cell of the bottom row**. |
| `mos-in-floor-a`, `-floor-b` | 1x1 | pale tile, two tones (chequer) |
| `mos-in-side-w`, `-side-e`, `-wall-front`, `-threshold-w`, `-threshold-e` | 1x1 | the room's frame, as the izakaya's pieces of the same names, in cream and green |
| `mos-in-wall` | 1x2 | back wall: cream tile over a green band |
| `mos-in-wall-menu` | 4x2 | the same wall with three lit menu boards |
| `mos-in-counter` | 4x2 | top row: the staff's aisle, steel kit and one member of staff in a red cap; bottom row: cream top, green front with the M, a till, a tray with a burger |
| `mos-in-table` | 2x1 | a white table with a tray and a cup |
| `mos-in-chair-w`, `-chair-e` | 1x1 | a red chair, its back on the west / east side (it faces the table) |
| `mos-in-plant` | 1x2 | a potted plant |

`GLOW`: `mos-front_0_0` gets four spots (roof sign, both windows, the door; warm, `r` ≤ 0.8, `a` ≤ 0.5)
and `mos-in-wall-menu_0_0` one wide spot over the boards.

### `tools/make_prefabs.py`

`'mos-front': building(3, 4, door=1, roof=1),` beside the other Osaka fronts. Writes
`tiled/prefabs/mos-front.tmj` and changes no other prefab.

### `tools/roomgen.py`

After the pub's rows, with a comment naming the issue and `generate_mos.py`:

```python
MOS_DOORS = {'mos-front_0_0': [(1, 3)]}
MOS_PREFIX = 'Mos'                    # rooms.Mos<Host><n>
```

and `MOS_PREFIX: ('mos', MOS_DOORS)` as a row of `OWNED_DOORS` (the test greps these three strings).

### `tools/generate_osaka.py`

On master the two lines

```python
b.stamp('lamp-blue', 31, 18); b.stamp('lamp-blue', 46, 18)
b.stamp('shrub-small', 46, 10); b.stamp('shrub-small', 46, 13)
```

become

```python
b.stamp('lamp-blue', 31, 18); b.stamp('lamp-blue', 47, 18)     # off (46,18): the way to MOS Burger's door
b.stamp('shrub-small', 46, 10)
b.stamp('mos-front', 45, 13)                                   # MOS Burger (issue #377): door (46,16)
```

The lamp goes to (47,18), where #397 also puts it. Not (44,18): that cell is inside the wheel's 12x12
box and `roads-waterways.test.js` fails. The docstring gets one line for the restaurant and
`generate_mos_art.py` / `generate_mos.py` in its run order; it must not contain the string `MosOsaka1`
or `'mos-in-` (the plumbing test forbids both in any other generator).

### `tools/generate_mos.py` (new)

`generate_pub.py`'s shape: `rg.cli`, `rg.load_config`, `rg.sprite_doors(cfg, HOST, rg.MOS_DOORS)`
(assert exactly one), build, `rg.open_door`, `rg.save_config`. `HOST = 'Osaka'`,
`KEY = f'{rg.MOS_PREFIX}{HOST}1'`, `NAME = 'MOS Burger'`.

```python
FW, FH = 12, 7; DOOR_X = 5; COUNTER = 4
TABLES = ((2, 3), (2, 5), (8, 1), (8, 3), (8, 5))     # the west cell of each table, floor cells

it = Interior(FW, FH, oy=3)
s = lambda piece: f'mos-in-{piece}_0_0'
it.floor(lambda fx, fy: s('floor-a' if (fx + fy) % 2 == 0 else 'floor-b'))
it.side_walls(s('side-w'), s('side-e'), 2)
it.front_wall(s('wall-front'), (DOOR_X, DOOR_X + 1), (s('threshold-w'), s('threshold-e')))
it.back_wall([(0, s('wall-menu'), COUNTER)] + [(fx, s('wall'), 1) for fx in range(COUNTER, FW)], 2, view=True)
it.prop(s('counter'), 0, 0, COUNTER, 2)
for fx, fy in TABLES:
    it.prop(s('table'), fx, fy, 2)
    it.prop(s('chair-w'), fx - 1, fy)
    it.prop(s('chair-e'), fx + 2, fy)
it.stand(s('plant'), FW - 1, 0)
inside = it.doorway(DOOR_X, HOST, front)
room = it.room(NAME, npcs=cfg['rooms'].get(KEY, {}).get('npcs', []),
               mos={'host': HOST, 'doors': [list(door)]}, shopEnabled=False)
```

The result is a 20x15 room, floor on room cells x 4–15, y 3–9: counter (4–7, 3–4) under the menu boards,
tables on (6–7,6), (6–7,8), (12–13,4), (12–13,6), (12–13,8) with a chair either side (x 5 and 8, 11 and
14), the plant's foot on (15,3), mats (9,10) and (10,10) back to Osaka (46,17), arrival (9,9). No
`lanternLight` (lit like a konbini at any hour), no NPCs of its own, no bins.

### Game source

`src/Shop.js`, `Shop.DEFAULT_ITEMS`, after the three bowls of ramen:

```js
// --- MOS Burger (issue #377): `eatIn`, as the ramen is - eaten in the shop in Osaka, never carried ---
{ id: 'mos-burger',      name: 'MOS Burger',      price: 480, where: 'mos', category: 'food', energy: 80, eatIn: true,
  icon: { shape: 'burger', colors: { a: '#d99a4e', b: '#7a4322', c: '#c9402e', d: '#f3e9c8' } },
  desc: 'meat sauce to the wrists. speed +15% for 4 min, with any drink.', effect: { speed: 1.15, secs: 240 } },
{ id: 'teriyaki-burger', name: 'Teriyaki Burger', price: 460, where: 'mos', category: 'food', energy: 80, eatIn: true,
  icon: { shape: 'burger', colors: { a: '#d99a4e', b: '#5c2f16', c: '#7fbf4a', d: '#f6f1dc' } },
  desc: 'sweet soy and lettuce: 6s more on the work clock. 4 min.', effect: { focus: 6, secs: 240 } },
{ id: 'rice-burger',     name: 'Rice Burger',     price: 520, where: 'mos', category: 'food', energy: 90, eatIn: true,
  icon: { shape: 'burger', colors: { a: '#f4efe0', b: '#7a4322', c: '#2f5a2a', d: '#d9d2bc' } },
  desc: 'a bun of grilled rice. it sits well: no wobble for 4 min.', effect: { steady: true, secs: 240 } },
```

(`desc` is at most 66 characters: `career.test.js`.) `Shop.VENUES`:

```js
// the MOS Burger in Osaka (issue #377; a bump on its counter or on the table you sit at): eaten in - no stamp
mos: { title: 'MOS BURGER', sells: i => i.where === 'mos' || ['green-tea', 'canned-coffee'].includes(i.id) },
```

`src/utils/Interactions.js`, `RULES`, before the `drinks` row:
`{ kind: 'mos', group: 'shop', pattern: /^mos-in-(counter|table)/, footprint: true },`

`src/utils/Seats.js`: the two `chair` rows take the new sprites, poses unchanged:
`/^(devhouse|mos-in)-chair-w_/` (`face: 'right', dy: -10`) and `/^(devhouse|mos-in)-chair-e_/`
(`face: 'left', dy: -10`).

`src/ItemIcons.js`, `SHAPES`, after `bowl`: a 16x16 `burger` (`a` bun, `d` seeds, `c` the line of lettuce
or sauce above and below, `b` the patty, `o` outline): a domed bun on rows 2–6, `c` row 7, `b` rows 8–9,
`c` row 10, the bottom bun on rows 11–13.

### Regenerate (from `gamev2/`, in this order)

```bash
python3 tools/generate_mos_art.py
python3 tools/make_prefabs.py
python3 tools/generate_osaka.py
python3 tools/generate_mos.py
python3 tools/config_to_tiled.py MosOsaka1 Osaka
python3 tools/make_worldmap.py --pil
```

`tools/check_generators.py`: `'generate_mos'` in `GENERATORS` after `generate_flinders`, and
`ART_TOOLS += ['generate_mos_art']   # MOS Burger in Osaka: the front and its interior kit (issue #377)`.
`tools/check_distinct.py` is not changed (a chain's front is kit, like the 7-Eleven, not a landmark);
it must still say no city is worse than the baseline, with no `--update`.

### Docs

`docs/shop-and-economy.md` (the venue table; the `eatIn` paragraph; Taste Tester is now 18 consumables
and needs Osaka too), `docs/landmarks-and-towns.md` (Osaka's north bank; a short "MOS Burger (issue
#377)" section beside the Sendai pub's), `docs/generators-and-checks.md` (the two tools),
`docs/buildings-and-street-props.md` (the prefab), `docs/architecture.md` where it lists the seat rows,
`tools/browser/README.md` (the new checks).

## Data and interfaces

- `config.json`: `rooms.MosOsaka1` (marker `mos: {host: 'Osaka', doors: [[46,16]]}`, `shopEnabled:
  false`); in `rooms.Osaka` the front on Collidables, the lamp moved, a shrub gone, one hidden
  transporter (46,16) → `MosOsaka1` (9,9), appended **after** the ten seam transporters and kept there by
  `kept_order`; 15 keys appended to `tilePalette` / `spriteMetadata` / `tileNames`, `glow` on two.
- New files: `tiled/mososaka1.tmj`, `tiled/prefabs/mos-front.tmj`, 15 PNGs; `tiled/osaka.tmj` and
  `assets/map` change. `devhouse.world` does not (an interior).
- Catalogue: three items, 15 → 18 consumables. Saves need no migration (`eatIn` items are never stored).
- No `LANDMARKS` row in `blog_to_npc.py`, no district spot, no post re-homed (#397 pins Dotonbori's spots).

## Tests

New `tools/tests/mos.test.js` on the shared helper, as `pub.test.js` uses it:
`require('./interiors')(helpers, { HOST: 'Osaka', KEY: 'MosOsaka1', NAME: 'MOS Burger', MARK: 'mos',
SPRITE: 'mos-front_0_0', DOORS: [[1, 3]], PREFIX: 'mos-in-', BEHIND: 1 })` (no `STAND`).

1. The front stands once at (45,13), sealed except (46,16), which leads in; both mats lead back to
   (46,17) (`I.doorsOpen`). (46,18) is free and the lamp is on (47,18).
2. Nobody stands on (46,16) or (46,17) on any date (the first half of `I.nobodyInTheWay`, inline).
3. The room: floor 12x7, every floor cell reached (`I.reach`), the counter, five tables and ten chairs
   on the cells above, the menu boards glow (`I.glow(c, 'wall-menu')`), and `spriteMetadata['mos-front_0_0'].glow` has its
   four spots inside the sprite.
4. `I.walkThrough(world, config, '2025-11-15', ['mos' x 6], /opens the MOS BURGER shop: /)`.
5. Sitting: from (9,6) a step west ends on the chair (8,6), seat kind `chair`, facing left; the cell it
   faces, (7,6), answers `mos`. Every chair's seat faces a table cell of its own row.
6. The list: `Shop.VENUES.mos` sells exactly the three burgers, then Green Tea and Canned Coffee; the
   burgers are `eatIn`, sold at no other venue, and one order takes the price, raises energy, leaves
   `items` empty (the shape of #367's two ramen tests in `shop.test.js`).
7. `I.named(cfg, 'MOS Burger (in Osaka)')`.
8. `I.plumbing({ generator: 'generate_mos', art: 'generate_mos_art', owned: "MOS_PREFIX: ('mos', MOS_DOORS)",
   table: "MOS_DOORS = {'mos-front_0_0': [(1, 3)]}", after: 'mos-front_0_0', sprites: 14 })`.
9. House look, as `pub.test.js` holds its kit: every `mos-*` PNG uses pack colours only and is a
   multiple of 64 px.

Existing tests that change (all seen failing or passing in the blockout):

- `shop.test.js:108`: `consumables().length` 15 → 18.
- `kansai.test.js:82` asserts the seams are the **last** ten of Osaka's transporters; the MOS door is
  appended after them. Replace that line with: the ten transporters starting at the first one into
  `Himeji` are `OSAKA`, in order (line 80 already holds their order).
- `seats.test.js`, `energy.test.js`, `roads-waterways.test.js`, the item-icon tests: pass unchanged with
  the values above.

`tools/browser/regress.js`, modelled on the `ramen` check, with `REGRESS_TIME_SCALE` as the README says:

- `mos` (desktop): money 5000, energy 0; `__t.place('Osaka', 46, 18)`, two steps north land in
  `MosOsaka1` (9,9); from (9,6) a step west sits on (8,6) (`__t.seated()`: kind `chair`, `lift === dy <
  0`, facing `-1,0`); ArrowLeft opens the list seated (`kind === 'mos'`, first `mos-burger`,
  `[ order & eat ]`, no `[ buy ]`); ENTER: money 4520, energy above 79 and at most 80 (it drains as the check runs), nothing carried or saved, food effect
  `mos-burger`, the toast, list still open; ESC. Screenshots `regress_mos_list.png`,
  `regress_mos_seat.png`, and one of the front from (46,18).
- `phone-landscape-mos` (844x390, after `phone-landscape-seat` and in its way): the d-pad ◀ sits the
  player on (8,6), ◀ again opens the list, a tap on A (or on `[ order & eat ]`) eats; the player and the
  panel are in the window; `regress_phone_mos.png`.

Run, from `gamev2/`: `node tools/test_game.js` (about 8 minutes in this container: run it in the
background), `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`python3 tools/check_distinct.py`, then the browser regression. Then play it: desktop and a phone size,
by day and at night (`&tod=night`), looking at the front beside the wheel, the room, a seat and the list.

## Risks and open questions

- **The lot is contested** (see Approach). Whichever of #377 and #397 lands second edits the same lines
  of `generate_osaka.py` and regenerates Osaka; #398 then has one sign tower fewer to leave sealed.
  #374 (Family Mart) and #376 (CoCo Ichibanya) also default to Osaka, and after #397 no lot is free: they
  need lots of their own agreed with #397, or another town. Osaka's map data is serial: do not run
  alongside another Osaka rebuild.
- **Town**: Osaka is the ticket's default and the owner may redirect. Only `HOST`, the stamp and the
  test cells move; nothing else is Osaka-specific.
- **Real brand**: the sign reads MOS BURGER with a red M, as the ticket asks; it is a pixel rendering,
  not the trademark artwork.
- **Taste Tester** is counted live over the catalogue: it goes to 15/18 for a player who had it, until
  they eat the three burgers in Osaka (as the ramen did in #367).
- The front is 3 cells wide against a 12-wide room, as the pub and the shops are; on a phone the room
  is wider than the view and the camera follows (seen in the blockout).
- The Shop title and the room name are fixed strings; a second MOS Burger in another town would be
  `Mos<Host>1` from the same generator with `HOST` made a list, which this ticket does not build.
