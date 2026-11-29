# #441 Ramen shop floors: bar seating and a small kitchen, from the existing kit

## Context

The two `ramenya` shop floors, `ShopAsahikawa4` (Ramen · Asahikawa) and `ShopOsaka4` (Ramen · Osaka), are built
by `build_shop` in `gamev2/tools/generate_houses.py` from the `RAMEN` layout: seven konbini drinks shelves against
a white wall, three lengths of `office-counter2` with a till, six `izakaya-stool`s, three pot plants, on the
konbini's warm chequer. It reads as the generic shop with stools (`/work/media/441-before-ShopAsahikawa4.png`).

Wanted: a ramen bar. A bar with a stool at every place, a small kitchen behind it, nothing but floor on the
customers' side; drawn only with sprites the game already has; the `ramenya` list still sold from a stool.
#443 draws the bar's own art afterwards and swaps it into this layout.

## Approach

Rewrite `RAMEN` as five rows on the same 7x5 floor, same door column, so the host towns, the door, the arrival
cell `(9, 9)`, the room names, markers and `shopMenu` do not change. Only the two shop rooms are rebuilt.

```
room x   6 7 8 9 10 11 12
y=3,4    w w w w w  w  w     two rows of the Izakaya's plaster-and-timber wall (izakaya-in-wall), in the boundary
y=5      K k O O K  k  R     the kitchen, heads over wall row 4: sink and hob, two stock pots, sink and hob, fridge
y=6      _ _ _ _ _  _  _     the cook's aisle: floor nobody walks (colliders, nothing placed)
y=7      N n n n n  n  Q     the bar (izakaya-in-bar, 6x1, the till), closed by a stack of sake casks
y=8      T T T T T  T  .     a stool at every place
y=9      . . . . .  .  .     the customers' side, open
y=10           mat           (9,10): the way out, as now
```

- **Kit, all existing sprites**: `home-kitchen_0_0` (2x2), `ramen-stockpot_0_0` (1x2, Asahikawa's steaming pot),
  `home-fridge_0_0` (1x2), `izakaya-in-bar_0_0`, `izakaya-in-casks_0_0` (1x2), `izakaya-in-wall_0_0` (1x2),
  `izakaya-stool_0_0`, `lobby-mat_0_0`. Floor: `crabshop-floor_0_0` (pale steel tile) under the kitchen and
  the aisle, the Izakaya's boards (`izakaya-in-floor-a` / `-b`) from the bar's row down and on the doorway cell.
  All are in `tilePalette` already: the palette, `spriteMetadata` and every PNG stay as they are.
  A sketch pasted together from those PNGs (not the built room): `/work/media/441-design-sketch-ramen-bar.png`.
- **The till** is the bar: `izakaya-in-bar` is already in `Interactions.js`' `venue` rule, so in a room with
  `shopMenu: 'ramenya'` a bump on any of its six cells opens RAMEN SHOP. No `Interactions.js` change. Nothing in
  the kitchen matches a rule (and nothing with a `flavour` rule may stand there: lint's `flavour-no-front`).
- **The aisle** is made solid rather than listed in `Interior.room(pockets=)`: free floor nobody can reach is
  lint's `shop-sealed-floor`, and a bare collider that no walkable cell touches is not `stray-collision`.
- **Seats: no new rule.** The ticket points at `Seats.js`, but `izakaya-stool` is already a seat there
  (`{ kind: 'stool', pattern: /^(izakaya-stool|…)_/, pose: { dy: -14 } }`), which is how today's counter and CoCo's
  are sat at. Its row has no `face` and cannot be given one: the same sprite stands north of tables in the Izakaya
  and CoCo. Got on from the floor below, the player already faces the bar, and Up from the stool bumps it. A
  row with `face: 'up'` (the model the ticket names) belongs to #443's own stool sprite.
  `Seats.js` is not edited; a test holds that each stool is a seat and orders.
- **Lighting unchanged**: no `lanternLight`; a ramen shop keeps its lights on, as CoCo does. No hung lanterns.

`build_shop` needs three small generalisations, none of which changes another shop room:

1. The wall is as many rows deep as its tile is tall (`rg.sprite_cells(back)[1]`: 1 for the three walls in use, 2
   for `izakaya-in-wall`), and a wall of two rows goes inside the boundary (`view=True`), as the karaoke bar's.
2. A `kit` entry may be `(sprite, cells wide, rows tall)`: a tall piece is named by its FOOT cell and placed with
   `it.stand` (drawn from `rows - 1` above, only the foot row solid).
3. A floor character `_`: a collider and nothing else.

## Changes

All paths under `gamev2/`.

**`tools/generate_houses.py`**
- `RAMEN` becomes (comment: a ramen bar, issues #367 and #441; one comment per row as in the plan above):
  ```python
  RAMEN = dict(wall='wwwwwww',
               floor=['KkOOKkR',
                      '_______',
                      'NnnnnnQ',
                      'TTTTTT.',
                      '.......'],
               door=3, back='izakaya-in-wall_0_0',
               ground=lambda c, r: 'crabshop-floor_0_0' if r < 2 else f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
               kit={'K': ('home-kitchen_0_0', 2, 2), 'O': ('ramen-stockpot_0_0', 1, 2), 'R': ('home-fridge_0_0', 1, 2),
                    'N': ('izakaya-in-bar_0_0', 6), 'Q': ('izakaya-in-casks_0_0', 1, 2)})
  ```
- `build_shop`:
  - `back = layout.get('back', 'office-wall-white_0_0')`, `depth = rg.sprite_cells(back)[1]`,
    `it.back_wall([(c, back, 1) for c in range(SW)], depth, view=depth > 1)`.
  - in the floor loop, `if ch in kit:` unpacks `key, w, *tall = kit[ch]` and calls
    `it.stand(key, c, r, w, tall[0])` when `tall`, else `it.prop(key, c, r, w)` as now; add
    `elif ch == '_': it.solid(c, r)`.
  - the wall loop (posters, wall-hung kit pieces on row -1) is unchanged.
- `SHOP_FLAVOUR`: add `'izakaya-in-bar'` (`check_interior` then holds that the bar is reached from a stool).
- Legend comment above `SW, SH`: `_`, the three-part `kit` entry, the wall's depth. Module docstring, "A THIRD
  KIND, THE SHOP": replace the RAMEN sentence ("shelves wall to wall … reuse the konbini's furniture") with the
  bar: the Izakaya's wall, bar, casks and stools, a home's kitchen and fridge, Asahikawa's stock pots, the crab
  shop's tile; a counter reached only from a stool (#367, #441).

**Regenerate** (from `gamev2/`): `python3 tools/generate_houses.py --shops Asahikawa Osaka`, then
`python3 tools/config_to_tiled.py ShopAsahikawa4 ShopOsaka4`. Expected diff: `config.json` only inside
`rooms.ShopAsahikawa4` and `rooms.ShopOsaka4` (layers and `boundary`), and `tiled/shopasahikawa4.tmj`,
`tiled/shoposaka4.tmj`. If anything else in `config.json` or `tiled/` changes, stop and find out why. The world
map is the overworld only and is not rebuilt.

**`tools/tests/ramen-bar.test.js`** (new; see Tests). **`tools/tests/asahikawa.test.js`**: delete the test
"Asahikawa: the ramen shop is a counter you sit at - six stools, and no counter cell with floor in front (#367)";
its checks move to the new file, for both rooms. **`tools/tests/osaka.test.js`**: `SHOPS.ShopOsaka4`'s till
becomes `'izakaya-in-bar_0_0'`; the six stools after "the ramen shop is the counter you sit at" are on row 8
(`'10,8', '11,8', '6,8', '7,8', '8,8', '9,8'`).

**`tools/browser/regress.js`** ("Asahikawa's ramen shop: from the floor up onto a stool"): place the player at
`("ShopAsahikawa4", 9, 9)` and expect the seat at `x === 9 && y === 8`. Nothing else in that check changes.

**Docs**
- `docs/landmarks-and-towns.md`, Shop floors, "A few layouts": rewrite the `RAMEN` sentences for the plan above
  (#441), and say that a `kit` entry may carry rows (a tall piece stands on its foot cell), that `_` is closed
  floor, and that a two-row `back` tile makes a two-row wall inside the boundary. In the Asahikawa "Ramen alley"
  bullet, "a counter with stools" becomes "a ramen bar: a kitchen behind a bar with six stools".
- `docs/shop-and-economy.md`, the `ramenya` row of the table: "the bar (`izakaya-in-bar`, any of its six cells) of
  Asahikawa's and Osaka's ramen bars (…, reached only from one of its six stools, issues #367, #398, #441)"; in
  the `izakaya-in-bar` row add that the same sprite is the ramen bars' till, where it opens `ramenya`.
- `docs/buildings-and-street-props.md`, the shop-floor sentence in "Generic city buildings": "the shoyu ramen
  counter" / "ramen shop" are ramen bars (a kitchen behind a bar with stools, #441; see Shop floors).

## Data and interfaces

- No schema, palette, sprite, `Shop.VENUES`, `Interactions.js` or `Seats.js` change.
- Both rooms, in room coordinates (they are identical but for name, marker and transporter target):
  - `Collidables`: `izakaya-in-wall_0_0` at `6..12,3`; `home-kitchen_0_0` at `6,4` and `10,4`;
    `ramen-stockpot_0_0` at `8,4` and `9,4`; `home-fridge_0_0` at `12,4`; `izakaya-in-casks_0_0` at `12,6`;
    `izakaya-in-bar_0_0` at `6,7`; `izakaya-stool_0_0` at `6..11,8`.
  - `Floor` (besides the void): `crabshop-floor_0_0` on `6..12, 5..6`; `izakaya-in-floor-a` / `-b` on
    `6..12, 7..9` and `9,10` (`a` where `(x - 6) + (y - 5)` is even). `Over Floor`: `lobby-mat_0_0` at `9,10`.
    `Other` and `Tops`: empty.
  - `Colliders`: every cell of `6..12, 3..7` and `6..11, 8` (41 cells). Free: `12,8`, `6..12, 9`, `9,10`.
  - `boundary`: `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]` (the karaoke bar's).
  - Unchanged: `name`, `shop`, `shopMenu: 'ramenya'`, `shopEnabled: false`, `interior`, the transporter at
    `(9,10)`, no `lanternLight`.

## Tests

`tools/tests/ramen-bar.test.js`, modelled on `karaoke-bar.test.js` (tiles) and `coco.test.js` (the walk); every
tile test runs over both rooms:

1. *the two ramen shops are one bar* — the layers listed under Data, exactly (Collidables map, Floor keys, Over
   Floor, empty `Other` / `Tops`, the Colliders set, the boundary); flags, name, marker and transporter as before;
   no `office-*` key in either room but the void; the two rooms' layers are deep-equal.
2. *the bar is the till, reached only from a stool* — `Interactions.match('izakaya-in-bar_0_0', room, VENUES)` is
   `{ kind: 'ramenya', group: 'shop', footprint: true }`; every other key placed in the room matches no rule;
   `Seats.match('izakaya-stool_0_0').kind === 'stool'`; each bar cell `x,7` has a stool at `x,8` with a collider
   and free floor at `x,9`; no cell beside the bar or the kitchen is free.
3. *you walk in, sit, order and walk out* — `worldWith(false)`: enter Asahikawa at `(5,15)`, north twice into
   `ShopAsahikawa4` at `(9,9)`; `world.interactions()` is one `ramenya`; north is onto a stool (`seat.kind ===
   'stool'`), north again does not move and its interaction is `ramenya` / `shop`, described as RAMEN SHOP with
   Shoyu Ramen first; south, south is back in Asahikawa at `(5,14)`; `world.lint` of the room has no errors and
   no warnings, and Asahikawa no errors. Lint `ShopOsaka4` the same way.

Run, from `gamev2/`:
- while working: `node tools/play.js lint ShopAsahikawa4 ShopOsaka4`, `node tools/play.js render ShopAsahikawa4
  <file>.png` (look at it), `node tools/test_game.js houses ramen asahikawa osaka shop`;
- once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js
  check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `python3
  tools/rehearse_blog.py` (a Hokkaido room changed), `node tools/browser/regress.js`.
- In a browser (`node tools/browser/serve.js start`, and `stop` when done), desktop and a phone in both
  orientations, both rooms: walk in from the street (Asahikawa door `(5,13)`, Osaka door `(45,37)`), get on a
  stool, Up opens RAMEN SHOP, order a Shoyu Ramen, slide along the stools, get off, leave. Look at: the whole
  two-row wall on screen on the phone, the player drawn in front of the stool and below the bar, the kitchen
  and casks sorted behind the bar, the d-pad not covering the stools. Screenshots to `/work/media/`.

## Risks and open questions

- **Stools do not turn you to the bar** when you slide onto one sideways from another stool (no `face` on
  `izakaya-stool`'s row; see Approach). Arriving from the floor and ordering both face the bar. Left to #443.
- **The stock pot is an outdoor sprite**: six pixels of snow lie at its foot. On the pale kitchen tile it barely
  shows; if it reads as wrong in the browser, say so in the summary rather than redrawing it (#443 draws the range).
- **Two identical kitchen units** flank the pots; the kit has no second range. Acceptable until #443.
- **One row of customer floor** behind the stools (row 9): narrow on purpose, and the door arrives on it. If
  the phone check shows the d-pad or the HUD in the way of getting on a stool, report it; do not move the door.
- `rg.sprite_cells(back)[1]` must leave the other shop floors as they are: `check_generators.py` and the
  re-run tests in `houses.test.js` prove it (their walls are 64px tiles).
- Rooms touched (map data, serial): `ShopAsahikawa4`, `ShopOsaka4`. Asahikawa and Osaka themselves are not.
