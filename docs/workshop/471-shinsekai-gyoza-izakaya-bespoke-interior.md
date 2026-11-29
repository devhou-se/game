# 471: the Shinsekai gyoza izakaya opens into a counter of its own

Part 2 of 3 of #455. All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at
`42f497b7` (the branch was fast-forwarded to `origin/master`, so #441's `build_shop` is in it). Read from the
code; one in-memory call of `find_houses`, a font lookup and three `play.js render`s of existing rooms were
run, nothing was built or prototyped. Commit the implementation as `gamev2: ... (#471)`.

Pictures: `/work/media/471-before-izakaya-front.png` (the shut front; its door is the blue noren),
`471-reference-ramen-bar-shoposaka4.png` (the ramen bar, the nearest existing room: this one must not look
like it).

## Context

`osaka-gyoza-izakaya` (stamped at Osaka 14,33 by `tools/generate_osaka.py` L290; prefab door `(1, 4)`, so the
door is 15,37) has a solid door: `tools/shopfronts.py` L88 declares it `shut='no interior yet (#455)'`. It
gets a shop floor of its own in the house look, by the mechanism of #453: a `roomgen.SHOP_DOORS` row, a
`SHOP_TYPES` row, a layout under the key `izakaya`, and its `FRONTS` row naming that key.

Outcome: walk up from the plaza cell 15,38 into `Gyoza izakaya · Osaka`: a timber counter the width of the
room with plates of gyoza on it, five stools in front of it, and behind it a small gyoza grill, a back shelf
and the way to the kitchen under a blue `餃子` noren. A bump on the counter (from a stool, or on foot at either
end) opens a short list.

## Approach

- **A `SHOP_LAYOUTS` row built by `build_shop`; no `SHOP_BUILDERS` row.** `build_shop` already takes a
  layout's own floor, wall and `kit`, hangs kit pieces on the wall, closes floor with `_` and places
  `izakaya-stool` for `T`. The room needs nothing more, so a builder would be a copy.
- **Layout key `izakaya`** (the ticket's), constant `IZAKAYA`, sprite prefix `gyoza-in-` (`izakaya-in-` is the
  Tokyo Izakaya's kit).
- **The room, on the shop floor's 7x5 cells** (floor cell (0,0) = room cell (6,5); door column 3):

  ```
  wall  w w M m m N n     hung, layer Other: M menu strips and two red lanterns (3)   N the 餃子 noren (2)
    0   G g S s s _ _     G the gyoza grill (2)   S the back shelf (3)   _ closed floor: the cook's way to the back
    1   A a B b b A a     the counter, wall to wall: A an end with the condiments (2)   B plates of gyoza and beer (3)
    2   . T T T T T .     T izakaya-stool, a seat
    3   . . . . . . .
    4   . . . . . . X     X osaka-beer-crates (the street's own prop)
              ^ mat, room (9,10); you arrive on (9,9), and straight up is the middle stool
  ```

  Rows 0 and 1 are all colliders, so there is no sealed floor. The customer's side has 15 free cells; the
  counter's ends are reached on foot from (0,2) and (6,2), the rest from a stool. The ramen bar (two kitchen
  rows, six stools, casks) and this room share only the stools and the boards.
- **A one-row wall** (a 1x1 tile, as the crab shop's), so the boundary is the floor's and #481 (two-row walls
  on a phone in landscape) does not apply. The grill's steam is drawn inside its own cell.
- **The whole counter is the till**: one `venue` rule for `gyoza-in-counter*`. Nothing behind it can be
  reached, so nothing there has a line (a flavour rule would fail `flavour-no-front`). No poster, so no Time
  Travel clock.
- **Stools: `izakaya-stool_0_0`, as it is.** Its `Seats.js` rule (L34, `kind: 'stool'`, `dy: -14`, facing the
  way you came, so up when you step on from below) already covers it: `src/utils/Seats.js` is not edited, and
  a test holds the seats.
- **The list** is a new `Shop.VENUES` row, `gyoza`, selling the izakaya's four things (`where: 'izakaya'`, as
  `taproom` does): no new item, icon or effect (see Risks). Not the `izakaya` venue: that one buys and grills
  fish.
- **Reused as they are**: `izakaya-in-floor-a/-b_0_0` (the Izakaya's boards, as a chequer), `izakaya-stool_0_0`,
  `lobby-mat_0_0`, `osaka-beer-crates_0_0`. **New**: seven `gyoza-in-*` sprites in `generate_house_art.py`.
- **The street does not change to the eye.** The front already draws its entrance (the noren over the slatted
  door at 15,37); opening it removes one collider and adds a hidden transporter.
- **The room is `ShopOsaka3`, and the two after it move up one.** Shop rooms are numbered in door order (y,
  then x): crab house `1`, kushikatsu `2`, **izakaya `3`**, tachinomi `3 -> 4`, dragon ramen `4 -> 5`
  (confirmed with `find_houses`; the door is not skipped). If a sibling (#470, #472, #473, #474) or #487
  (keys from the front, not the order) has landed first, the numbers or keys differ: take them from
  `python3 tools/generate_houses.py --dry-run --shops Osaka` and use those wherever this design says
  `ShopOsaka3..5`. The new tests find the room by its marker, not its key.

## Changes

### `tools/generate_house_art.py`

A new section between the crab shop's (L1571) and `SPRITES` (L1743), headed
`# ---- Shinsekai's gyoza izakaya (issue #471) ----`. Builders return the half-size image (32px a cell);
`main()` doubles and registers. Draw with `hl.*`, `f`, `dot`, `lit`, `TIMBER` and the ramp names
`CR PK RD OR GD GN BL ST NT` (L832-836), `omiyage_lantern` (L914), `hl.pixmap` / `hl.stamp` for hand-set
pictures and `hl.text` for the kanji. Rectangles and single pixels only; no `ImageDraw`.

Rules, held by the test below: every opaque colour a GuttyKreum sheet colour (a `house_look.RAMPS` tone,
`hl.INK` or a `TIMBER` tone; none is a `SWAP` key); none of `f3d890 f2c66a fbe6a4 f9c22e f0943a e8623a`;
alpha 0 or 255; `hl.outline(im)` (ink `0a1627`) last on every sprite but the wall tile; no colour over half a
sprite's opaque pixels; colour counts as in the table. Light from the upper left; no flat face (scanline,
board or `hl.shade` it).

| key | cells | what (keep the composition; tune the pixels on a contact sheet) | colours |
|---|---|---|---|
| `gyoza-in-wall_0_0` | 1x1 | fills its cell, tiles sideways, no outline: a timber beam (rows 0-3: `TIMBER[4]`, `[3]`, `[3]`, `[0]`), a band of pink-cream plaster (rows 4-12: `PK[3]`, rows 4 and 12 and a few specks `CR[2]`), a rail (rows 13-14: `TIMBER[4]`, `[2]`), dark upright boards 8px wide (rows 15-31: body `TIMBER[1]`, lit left column `TIMBER[2]`, seam column `TIMBER[0]`, row 31 `TIMBER[0]`): the front's ground floor under its plaster storey | 4-16 |
| `gyoza-in-menu_0_0` | 3x1 | hung: an `omiyage_lantern` at x 0 and x 88 (unlit red); between them a `TIMBER` rail on rows 1-2 and four paper strips 14px wide hanging from it to row 30 (`CR[3]`, right and bottom edge `CR[2]`), each with two kanji set with `hl.text(..., vertical=True, pitch=12)`: `餃子` in `RD[1]`, then `炒飯`, `麦酒`, `枝豆` in `NT[2]`; clear between the strips | 8-24 |
| `gyoza-in-noren_0_0` | 2x1 | hung: the way to the kitchen, as `crab_noren` at two cells: a dark opening (`NT[2]` / `NT[3]` scanlines) in a `TIMBER` frame, a `GD` pole on rows 4-5, four blue panels 13px wide from x 5, 19, 33 and 47 on rows 6-23 (`hl.shade` with `hl.material('blue', 1)`, the front's noren), `餃` and `子` in `CR[3]` with a `BL[0]` shadow on the two middle panels, a small hand-set gyoza (below) on each end panel | 8-24 |
| `gyoza-in-grill_0_0` | 2x1 | the small grill: a steel range (`ST`: top rows 10-13 lit, front `hl.shade(material('steel', 2))`, two knobs, a row of `BL[3]` / `BL[4]` flame dots under each pan); on it two round iron pans, hand-set (about 22x9: rim `NT[2]`, inside `ST[0]`): the left open with a ring of six gyoza (pale `CR[2]` / `CR[3]`, browned on top `OR[2]` / `GD[1]`, as the plate on the front's roof), the right under a `TIMBER` lid with a knob; steam in `ST[5]` / `CR[3]` pixels rising to row 1 above the lid | 8-24 |
| `gyoza-in-shelf_0_0` | 3x1 | the back shelf: a `TIMBER` dresser with two boards: brown beer bottles with cream labels and blue-banded sake flasks above (the front's window), stacked plates and bowls below; on its right third a stack of three bamboo steamers (`GD[1]` / `GD[2]` bands, a lid) with a wisp of steam | 8-24 |
| `gyoza-in-counter-a_0_0` | 2x1 | counter (below), on it: a tray with a soy bottle (`NT[2]`, red cap), a vinegar bottle (cream) and a jar of chili oil (`RD[1]`), a pot of chopsticks, a stack of dipping saucers | 8-24 |
| `gyoza-in-counter-b_0_0` | 3x1 | counter, on it: two white plates with a blue rim line (`BL[2]`), five browned gyoza in a row on each, two mugs of beer (`GD[2]`, a `CR[3]` head, an `ST[5]` handle), a dipping saucer | 8-24 |

**The counter is one drawing**, `gyoza_counter(w)`, that both lengths start from, so `A B A` joins with no ink
between the lengths: drawn edge to edge (x 0..w-1), the top on rows 8-17 (back edge `TIMBER[5]`, top
`TIMBER[4]` with a few grain dashes, nosing `TIMBER[3]`), its shadow on row 18 (`TIMBER[1]`), the front in
boards on rows 19-28 (`TIMBER[2]`, a seam every 8px from x 0, so any two lengths meet on the pattern), a foot
on rows 29-30 (`TIMBER[0]`). What stands on it stays within x 3..w-4. `hl.outline` then inks only above and
below. The gyoza is one hand-set `hl.pixmap` (a crescent about 9x5) used on the grill, the plates and the
noren.

Add the seven to `SPRITES` after the crab shop's (L1821), label = key without `_0_0`, and a paragraph to the
docstring after the crab shop's (L59-66): Shinsekai's gyoza izakaya, issue #471, the seven keys with their
sizes; the kanji are PixelMplus12.

Look at them beside the front and the stool before building the room:
`python3 tools/house_look.py --sheet /work/media/471-sprites.png --scale 3 assets/sprites/osaka-gyoza-izakaya_0_0.png assets/sprites/izakaya-stool_0_0.png assets/sprites/gyoza-in-*.png`.
Check that `餃` is a real glyph (the font reports a 12x12 mask for it) and reads at this size.

### `tools/roomgen.py`

`SHOP_DOORS` (L72-79): add `'osaka-gyoza-izakaya_0_0': [(1, 4)]` to the Osaka lines, written exactly so
(`osaka.test.js` reads it as text); name the izakaya and #471 in the comment above (L66-71).

### `tools/shopfronts.py`

Replace L88 with `'osaka-gyoza-izakaya': dict(interior='izakaya'),`, moved up beside Osaka's other `interior`
rows (after L86). No other row changes.

### `tools/generate_houses.py`

- After `CRAB` (L279-288):

  ```python
  # Shinsekai's gyoza izakaya (issue #471): the cook's side shut behind a counter the width of the room - the
  # gyoza grill, the back shelf under the menu strips, the way to the kitchen under the 餃子 noren - five stools
  # at the counter, and the customer's side open
  IZAKAYA = dict(wall='wwMmmNn',
                 floor=['GgSss__',
                        'AaBbbAa',
                        '.TTTTT.',
                        '.......',
                        '......X'],
                 door=3, back='gyoza-in-wall_0_0',
                 ground=lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
                 kit={'M': ('gyoza-in-menu_0_0', 3), 'N': ('gyoza-in-noren_0_0', 2), 'G': ('gyoza-in-grill_0_0', 2),
                      'S': ('gyoza-in-shelf_0_0', 3), 'A': ('gyoza-in-counter-a_0_0', 2),
                      'B': ('gyoza-in-counter-b_0_0', 3), 'X': ('osaka-beer-crates_0_0', 1)})
  ```
- `SHOP_LAYOUTS` (L290): add `'izakaya': IZAKAYA`.
- `SHOP_TYPES` (L307-310), with Osaka's rows:
  `'osaka-gyoza-izakaya': ('Gyoza izakaya', 'gyoza', 'office-shelf-drinks_0_0'),    # its layout has no S`.
- `SHOP_FLAVOUR` (L312): add `'gyoza-in-counter'` (so `check_interior` holds each length to a cell in front,
  or a stool with one).
- `build_shop`, `SHOP_BUILDERS`, `check_interior` and `apply` are not changed. Module docstring (L67-93): add
  the gyoza izakaya to the list of Osaka's fronts and one sentence on `IZAKAYA` after `CRAB`'s.

### `src/Shop.js`

- `Shop.VENUES`, after `kushikatsu` (L1007):

  ```js
  // Shinsekai's gyoza izakaya (a Shop<Town><n> room's `shopMenu`, issue #471): the izakaya's drinks and food
  // over its counter - no stamp, no fish bought, nothing grilled
  gyoza: { title: 'GYOZA IZAKAYA', sells: i => i.where === 'izakaya' },
  ```
- The comments that name moved rooms: L996 `ShopOsaka3` -> `ShopOsaka4`, L1002 `ShopOsaka4` -> `ShopOsaka5`.

### `src/utils/Interactions.js`

After the CoCo `venue` rule (L33):
`{ kind: 'venue', group: 'shop', pattern: /^gyoza-in-counter/, footprint: true, room: 'venue' },` under a
comment naming the gyoza izakaya, `tools/generate_houses.py IZAKAYA` and #471: bumped from its stools or from
the floor at either end.

### `tools/generate_osaka.py` (comments only)

L85 (`ShopOsaka1..5`, #398 and #471), L187-192 (five are opened; Shinsekai's are `ShopOsaka2..5`), L276-280
(the kushikatsu counter's, the gyoza izakaya's, the tachinomi's and the dragon ramen shop's are opened;
`ShopOsaka2..5`, issues #398 and #471). The `front(...)` call at L290 does not change: the stamp still seals
the door, and `roomgen.OWNED_DOORS` keeps it open through a rebuild once the `SHOP_DOORS` row is there.

### Map data (rooms touched: `Osaka`, `ShopOsaka3`, `ShopOsaka4`, `ShopOsaka5`; say so in the summary)

In this order:

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --dry-run --shops Osaka     # five `built` lines; note the keys
python3 tools/generate_houses.py --shops Osaka
python3 tools/config_to_tiled.py ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4 ShopOsaka5 Osaka
node tools/play.js lint Osaka ShopOsaka3 ShopOsaka4 ShopOsaka5
node tools/play.js render ShopOsaka3 /work/media/471-room.png  # look at it
```

The generator prints `built    ShopOsaka3 "Gyoza izakaya · Osaka" - osaka-gyoza-izakaya, door (15, 37), the
gyoza shop floor`. Expect in `git status`: `config.json`, seven new PNGs, `tiled/osaka.tmj`,
`tiled/shoposaka3.tmj` and `shoposaka4.tmj` changed, `tiled/shoposaka5.tmj` new. In `config.json`: seven keys
appended to `tilePalette` and seven entries each in `spriteMetadata` and `tileNames`; in `rooms.Osaka` only
the collider on 15,37 gone, one transporter appended (15,37) and two retargeted (41,37 and 45,37).

**The other shop floors must be the rooms they were** (the ticket: only the izakaya's floor changes; ramen,
arcade and shogi are not touched). The palette is append-only, so compare layers as they are:

```bash
python3 - <<'E'
import json, subprocess
old = json.loads(subprocess.check_output(['git', 'show', 'HEAD:gamev2/config.json']))['rooms']
new = json.load(open('config.json'))['rooms']
for o, n in (('ShopOsaka1', 'ShopOsaka1'), ('ShopOsaka2', 'ShopOsaka2'), ('ShopOsaka3', 'ShopOsaka4'), ('ShopOsaka4', 'ShopOsaka5')):
    assert old[o]['layers'] == new[n]['layers'] and old[o]['name'] == new[n]['name'], (o, n)
changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
assert changed == ['Osaka', 'ShopOsaka3', 'ShopOsaka4', 'ShopOsaka5'], changed
E
```

If it fails, stop and find out why. `config.json` `roomRenames` stays `{}` (see Risks). `devhouse.world` and
`assets/map` should not change (nothing outdoors moves to the eye); run `make_worldmap.py --pil` only if
`check_generators.py` says the map is stale.

### Tests

**`tools/tests/osaka.test.js`**

- `SHOPS` (L33-38) becomes five rows in key order, its comment "the five fronts":
  `ShopOsaka3: ['osaka-gyoza-izakaya', 15, 37, 'Gyoza izakaya · Osaka', 'gyoza', 'gyoza-in-counter-b_0_0']`,
  the tachinomi under `ShopOsaka4`, the ramen shop under `ShopOsaka5`. Its loops then hold the new door (open
  cell, door and mat, name, flags, marker, till, the walk in and out stitched and not, the `SHOP_DOORS` /
  `SHOP_TYPES` text).
- L152: the ramen stools are read from `cfg.rooms.ShopOsaka5`. Reword the comment at L25 and the two test
  names that say "four" (L55, L126; names stay unique).

**`tools/tests/ramen-bar.test.js`**: `ShopOsaka4` -> `ShopOsaka5` (L1, L12, L45). A key change only.

**New `tools/tests/gyoza-izakaya.test.js`** (helpers as `ramen-bar.test.js` L5-11). The room is found by its
marker: the one room with `shop.host === 'Osaka'` and `shop.door` `[15, 37]`; its key is `KEY`.

1. `gyoza izakaya: a counter the width of the room, five stools, a grill and a noren behind it (#471)`
   - Collidables, exactly: `gyoza-in-wall_0_0` on `6,4`..`12,4`; `6,5` grill, `8,5` shelf; `6,6` and `11,6`
     counter-a, `8,6` counter-b; `7,7`..`11,7` `izakaya-stool_0_0`; `12,9` `osaka-beer-crates_0_0`.
   - Other, exactly: `8,4` menu, `11,4` noren. Tops empty. Over Floor `{ '9,10': 'lobby-mat_0_0' }`.
   - Floor: 36 cells that are not the void, each `izakaya-in-floor-${'ab'[(x - 6 + y - 5) % 2]}_0_0`
     (the 35 floor cells and `9,10`).
   - Colliders, exactly: x 6..12 on rows 4, 5 and 6, the five stools, `12,9` (27 cells).
   - Boundary `[[6,5],[13,5],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters
     `[{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Osaka', targetX: 15, targetY: 38 }]`;
     `name === 'Gyoza izakaya · Osaka'`; `interior === true`, `shopEnabled === false`, `shopMenu === 'gyoza'`,
     no `lanternLight`; `shop` is `{ host: 'Osaka', door: [15, 37], type: 'gyoza' }`.
   - No sprite of another kit in it but the void (`office-`, `crabshop-`, `karaoke-in-`, `omiyage-in-`,
     `drugstore-in-`, `home-`), and no `gyoza-in-` sprite in any other room.
   - In `rooms.Osaka`: no collider on `15,37`; a hidden transporter there to `KEY` at 9,9.
2. `gyoza izakaya: the counter is the till, the stools are seats, and you walk in, sit, order and walk out (#471)`
   - `Interactions.match` of both counter keys in the room with `Shop.VENUES` is
     `{ kind: 'gyoza', group: 'shop', footprint: true }`, and `null` in `rooms.Osaka`; `null` in the room for
     every other sprite placed in it.
   - `Seats.match('izakaya-stool_0_0').kind === 'stool'`; each of `7,7`..`11,7` is solid with free floor
     below it.
   - The list: `items.filter(venues.gyoza.sells)` ids sorted are `['edamame', 'highball', 'karaage', 'nama-beer']`;
     `Shop.titleFor('gyoza', room) === 'GYOZA IZAKAYA'`; no `buys`, no `grills`.
   - Played (`worldWith(false)`): `world.enter('Osaka', 15, 38)`; `step('n')` is transported to `KEY` at 9,9;
     `world.interactions()` kinds are all `gyoza`; `step('n')` moves to 9,8; `step('n')` moves onto 9,7 with
     `seat.kind === 'stool'`; `step('n')` does not move, its interaction is `gyoza` / `shop`, and
     `world.describe` of it matches `/^opens the GYOZA IZAKAYA shop: /`. `world.enter(KEY, 6, 8)`: `step('n')`
     moves to 6,7, `step('n')` bumps the counter on foot the same way, `step('e')` moves onto the stool at
     7,7. From 9,9, `step('s')` is transported to Osaka 15,38.
   - `world.lint(KEY)` has no errors and no warnings; `world.lint('Osaka').errors` is `{}`.
3. `gyoza izakaya: its seven sprites are in the house look, and the counter is one piece (#471)`, on the
   pattern of `sapporo-shops.test.js` L101-150 (sheet colours read from `../art-source/GuttyKreum`): for each
   of the seven, 64px a cell and 64 high, `spriteMetadata` `{ frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }`,
   `tileNames` = key without `_0_0`, in `tilePalette`; every 2x2 block one colour; alpha 0 or 255; every
   colour in a sheet; none of the six lit yellows above; the colour counts of the table; no colour over half
   the opaque pixels; the wall has no clear pixel; on the other six every opaque pixel with a clear
   4-neighbour inside the image is `0a1627`. The keys of `spriteMetadata` starting `gyoza-in-` are exactly
   the seven. The counter: the first and last pixel columns of both lengths are the same four columns, and
   each is one opaque run with `0a1627` only at its two ends.

`tools/tests/shopfronts.test.js` needs no edit (the front is not on `generic`; its three rows keep the tables
in step). If another test names an Osaka shop room by number, the full run shows it: change the number, not
what the assertion means.

### Docs

- `docs/landmarks-and-towns.md`: the Osaka bullet (L98-102: five open; in Shinsekai the kushikatsu counter
  (6,37), the gyoza izakaya (15,37), the tachinomi (41,37) and the dragon ramen shop (45,37) into
  `ShopOsaka2..5`; take the gyoza izakaya out of the "stay shut" sentence, which keeps the okonomiyaki front,
  sign tower A, the shogi parlour and the arcade); L663 (`ShopOsaka1..5`, #471); "Shop floors" (L1243-1247:
  add `Gyoza izakaya · Osaka`, list `gyoza`, the IZAKAYA floor, #471; `ShopOsaka2..5`), a sentence for
  `IZAKAYA` after `CRAB`'s in the layouts bullet (the plan above, its seven sprites, the whole counter is the
  till, reached from the stools or on foot at the ends, the stools are the Izakaya's seats), and `gyoza` in
  the `shopMenu:` list.
- `docs/buildings-and-street-props.md` L113-115: five doors, the izakaya's (15,37), `ShopOsaka2..5`.
- `docs/shop-and-economy.md` L23: add `gyoza-in-counter*` / `"shopMenu": "gyoza"` (issue #471) and its list
  (GYOZA IZAKAYA: Highball, Nama Beer, Edamame, Karaage; no stamp, buys no fish); STAND BAR names
  `ShopOsaka4`. L25: the ramen bar is `ShopOsaka5`.
- `docs/generators-and-checks.md`, the house-look paragraph that names the `crabshop-*` sprites (L516): the
  gyoza izakaya's seven `gyoza-in-*` sprites are `generate_house_art.py`'s too, held by
  `tools/tests/gyoza-izakaya.test.js`.

## Data and interfaces

- `config.json`: `tilePalette` +7 (appended), `spriteMetadata` +7, `tileNames` +7. Anchors: 1x1 `0.5, 0.5`;
  2x1 `0.25, 0.5`; 3x1 `1/6, 0.5`.
- `rooms.ShopOsaka3`: as test 1. `rooms.Osaka`: a hidden transporter 15,37 -> `ShopOsaka3` 9,9.
- Room keys: the tachinomi becomes `ShopOsaka4`, the dragon ramen shop `ShopOsaka5`.
- `Shop.VENUES.gyoza` (new); `Interactions`: one `venue` rule; `Seats`: unchanged.
- `tools/shopfronts.py FRONTS`: one row from `shut` to `interior='izakaya'`; `roomgen.SHOP_DOORS`,
  `SHOP_TYPES`, `SHOP_LAYOUTS`, `SHOP_FLAVOUR`: one entry each.

## Tests

While working: `node tools/test_game.js osaka gyoza ramen-bar shopfronts seats shop`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # includes `shopfronts`: no SHUT line for this front
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # nothing in it enters an Osaka shop room; run it unchanged
```

`python3 tools/shopfronts.py` must list `Osaka  osaka-gyoza-izakaya  door (15, 37)  open -> ShopOsaka3 (izakaya)`.

In `play.js`: `goto Osaka 15 38`, `move n` (in, at 9,9), `move n`, `move n` (on the stool), `move n` prints
`opens the GYOZA IZAKAYA shop: ...`; `move s` three times walks out to Osaka 15,38. `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), at desktop size and a phone size
(`?touch=1`), with real keys and touches: walk from the Shinsekai gate to the front (the noren door is in
view from the plaza, nothing stands in front of it), in, sit on a stool, open the list from the stool and on
foot at an end, buy one thing, walk out; then into the tachinomi and the ramen shop to see they are the
rooms they were. Screenshots to `/work/media/`: the front from the street and the room at both sizes, the
open list. On the phone, check the top of the noren and the menu strips is on screen.
`node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **Room numbers move.** `ShopOsaka3` and `ShopOsaka4` now name different rooms, so a browser that saved
  "Paint the board" cells for the tachinomi or the ramen bar holds them against the room one earlier in door
  order. `roomRenames` (#486) cannot say it: its old keys must no longer be rooms, and here they still are.
  #487 (keys from the front) ends this; until it lands each sibling shifts the numbers again, and all of
  them edit the same lines of `osaka.test.js`, `ramen-bar.test.js`, the `Shop.js` comments and the docs. Land
  one at a time; after a rebase, re-run the map commands instead of merging `config.json` by hand (palette
  indices are appended in landing order).
- **No gyoza on the list.** The ticket asks for the interior and the door, so the counter sells the izakaya's
  four things already in the catalogue, as the kushikatsu counter and the pub do. A plate of gyoza (an item,
  an icon, an effect) is a separate change; the `gyoza` venue row is where it would go.
- **The art is specified, not drawn.** The table gives composition and colours; the counts and the half rule
  are the test's. The grill and the middle counter carry the most detail: if one passes 24 colours, drop
  detail, not the rule. Both counter lengths must stay on `gyoza_counter`'s rows or the join test fails. The
  kanji strips are two glyphs each so they fit a cell's height; if the kanji are unreadable at 12px, keep
  `餃子` on the noren only and draw each strip as three dashes and a seal dot instead.
- **Like the okonomiyaki room (#472) in plan**: both tickets ask for a counter, stools and a grill behind.
  This one differs by five stools, the grill at the side, the noren and strips, and the Izakaya's boards.
- **Phone**: the boundary is the other one-row-wall shop floors', so the camera behaves as in the crab house;
  the hung pieces sit on the wall row outside the boundary as the crab shop's noren does.
