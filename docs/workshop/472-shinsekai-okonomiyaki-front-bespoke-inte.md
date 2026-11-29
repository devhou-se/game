# 472: the okonomiyaki front opens into a teppan counter of its own (ShopOsaka1)

Part 1 of 3 of #456. All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at
`bb7ae310`. Read from the code; one in-memory call of `find_houses` and three `play.js render`s of existing
rooms were run, nothing was built or prototyped. Commit the implementation as `gamev2: ... (#472)`.

Pictures: `/work/media/472-before-okonomiyaki-front.png` (the shut front and its door cell),
`472-reference-ramen-floor-shoposaka4.png` (the ramen floor, the nearest existing layout).

## Context

`osaka-okonomiyaki-front` (stamped at Osaka 18,13 by `tools/generate_osaka.py` L195; prefab door `(1, 3)`, so
the door is 19,16) has a solid door: `tools/shopfronts.py` L89 declares it `shut='no interior yet (#456)'`.
It gets a shop floor of its own, in the house look, by the mechanism of #453: a `roomgen.SHOP_DOORS` row, a
`SHOP_TYPES` row, a layout under a new key, and its `FRONTS` row naming that key. Never the `generic` floor.

Outcome: walk up from the boardwalk cell 19,17 into `Okonomiyaki · Osaka`: a timber counter the width of the
room with an iron teppan set in it, three stools at the teppan, the cook's side shut behind the counter and
the customer's side open floor. A bump on the counter (from a stool, or on foot at either end) opens a short
list.

## Approach

- **A `SHOP_LAYOUTS` row built by `build_shop`, no `SHOP_BUILDERS` row.** `build_shop` already takes a
  layout's own floor, wall and `kit` (`OMIYAGE`, `DRUGSTORE`, `CRAB`) and places `izakaya-stool` for `T`
  (`RAMEN`). Nothing in this room needs code it lacks, so a builder would be a copy of it. (The ticket's
  bullet names both tables; the sibling tickets say "a `SHOP_BUILDERS` entry if it needs its own builder".)
- **Layout key `okonomiyaki`**, layout constant `OKONOMIYAKI`, sprite prefix `okonomiyaki-in-`.
- **The room, on the shop floor's 7x5 cells** (floor cell (0,0) = room cell (6,5); door column 3):

  ```
  wall  N n H h h M m     N the お好み焼 sign (2)   H the copper hood (3)   M the menu plaques (2): hung, layer Other
    0   D d R r r D d     D a dresser (2)   R the back range (3): the cook's side, every cell solid
    1   A a G g g K k     the counter, wall to wall: A sauces (2)   G the teppan (3)   K the till (2)
    2   . . T T T . .     T izakaya-stool, a seat, at the teppan
    3   . . . . . . .
    4   . . . . . . X     X osaka-beer-crates (the street's own prop), the one thing on the customer's side
              ^ mat, room (9,10); you arrive on (9,9), and straight up is the middle stool
  ```

  The counter closes the cook's side (rows 0 and 1 are all colliders, so no sealed floor); the customer's side
  is open: 17 free cells, the counter's ends reached on foot from (0,2), (1,2), (5,2), (6,2), the teppan from
  the stools.
- **The whole counter is the till**: one `venue` rule for `okonomiyaki-in-counter*`, as the ramen counter's
  three lengths all sell. The pieces behind it cannot be reached, so they have no line. No poster, so no Time
  Travel clock (as the crab shop).
- **The list** is a new `Shop.VENUES` row off the existing catalogue, as #398's `kushikatsu` is: no new item,
  icon or effect (see Risks).
- **Art**: nine sprites in a new section of `generate_house_art.py`, with `house_look` and the #371 section's
  helpers and `TIMBER`, in sheet colours that `SWAP` leaves alone. Reused as they are: `home-wood-floor_0_0`
  (the floor, as `OMIYAGE`), `izakaya-stool_0_0`, `lobby-mat_0_0`, `osaka-beer-crates_0_0`.
- **The room is `ShopOsaka1`, and Osaka's other four shop rooms move up one.** Shop rooms are numbered in door
  order (y, then x) and 19,16 sorts first: crab house -> `ShopOsaka2`, kushikatsu -> `3`, tachinomi -> `4`,
  dragon ramen -> `5` (confirmed with `find_houses`; the door is not skipped: 19,17 is free, reachable, and
  nobody and no blog spot stands on it). This is what the generator writes; tests, comments and docs that name
  the old numbers are updated here.

## Changes

### `tools/generate_house_art.py`

A new section between the crab shop's and `SPRITES`, headed `# ---- the okonomiyaki house of Osaka (issue #472) ----`.
Builders return the half-size image (32px a cell); `main()` doubles and registers. Use `hl.*`, `f`, `dot`,
`lit`, `glass`, `TIMBER` and the ramp names `CR PK RD OR GD GN BL ST NT` (L799-803); rectangles, single
pixels, `hl.pixmap` / `hl.stamp` for the hand-set pictures and `hl.text` for the sign. No `ImageDraw`.

Rules, held by the test below: every opaque colour a GuttyKreum sheet colour (a `house_look.RAMPS` tone,
`hl.INK` or a `TIMBER` tone); never `f3d890` or the old lit yellows; alpha 0 or 255; `hl.outline(im)` (ink
`0a1627`) on every sprite but the wall tile; no colour over half a sprite; colour counts as in the table.
Light from the upper left; a face is scanlined, boarded or shaded, never flat.

| key | cells | what (composition to keep; tune the pixels on a contact sheet) | colours |
|---|---|---|---|
| `okonomiyaki-in-wall_0_0` | 1x1 | fills its cell, tiles sideways, no outline: a timber beam (rows 0-3, `TIMBER[3]` / `[2]` / `[0]`), charred upright boards 4px wide (rows 4-27: lit edge `ST[1]`, body `ST[0]`, seam `NT[1]`), a copper skirting (rows 28-31, `OR[2]` / `OR[1]` / `OR[0]`) | 4-16 |
| `okonomiyaki-in-sign_0_0` | 2x1 | hung: a `TIMBER` frame round a green board (`GN[1]` / `GN[2]` scanlines, the front's sign), `お好み焼` centred with `hl.text` in `CR[3]`, shadow `GN[0]`; clear outside the frame | 8-16 |
| `okonomiyaki-in-hood_0_0` | 3x1 | hung: a copper canopy widening downward in whole-pixel steps (`OR[2]`, lit `OR[3]`, lower third `OR[1]` through one dithered row, lip `OR[0]`), rivets, verdigris flecks `GN[3]` / `GN[4]`, a dark filter slot `NT[2]` / `NT[3]`, a steel duct up the middle to the top edge | 8-24 |
| `okonomiyaki-in-menu_0_0` | 2x1 | hung: a timber rail and seven plaques hanging from it, cream (`CR[2]`, lit `CR[3]`, shade `CR[1]`) and the fourth red (`RD` ramp), three strokes and a seal dot on each: the front's plaques | 8-16 |
| `okonomiyaki-in-range_0_0` | 3x1 | the back range: a steel bench with doors (`ST`), on it a stockpot on a gas ring, a heap of shredded cabbage (`GN[3]` / `GN[4]`, cream), a bowl of batter, a tray of eggs | 8-24 |
| `okonomiyaki-in-dresser_0_0` | 2x1 | a `TIMBER` dresser, two shelves: stacked plates and blue bowls above, sauce tins and brown beer bottles with cream labels below | 8-16 |
| `okonomiyaki-in-counter-sauce_0_0` | 2x1 | counter (below), on it: a sauce pot and brush, a mayonnaise bottle (cream, red cap), two shaker tins (green, gold), a standing menu card | 8-24 |
| `okonomiyaki-in-counter-teppan_0_0` | 3x1 | counter, its top an iron plate inside a timber rim (`ST[0]`, sheen `ST[1]`, glints `ST[2]`): one finished okonomiyaki (brown sauce, a lattice of cream mayonnaise, green laver flecks: the front's sign), one cooking (pale batter, cabbage flecks, pork), two steel turners with timber handles | 8-24 |
| `okonomiyaki-in-counter-till_0_0` | 2x1 | counter, on it: a till (steel, a `glass()` window, cream keys, as `omiyage_counter`'s), a pot of chopsticks, a stack of small plates | 8-24 |

**The counter is one drawing**, `okonomi_counter(w)`, that the three lengths start from, so they join with no
ink between them: drawn edge to edge (x 0..w-1), the top on rows 8-17 (`TIMBER[4]`, back edge `TIMBER[5]`,
nosing `TIMBER[3]`, a few grain dashes), its shadow on row 18 (`TIMBER[1]`), the front in boards on rows 19-26
(`TIMBER[2]`, a seam every 8px so any two lengths meet on the pattern), a copper kick rail on rows 27-29
(`OR[2]` / `OR[1]` / `OR[0]`). What stands on it keeps 2px clear of the left and right edges. `hl.outline`
then inks only above and below.

Add the nine to `SPRITES` after the crab shop's, label = key without `_0_0`, and to the docstring's list
(a paragraph like the crab shop's: the okonomiyaki house of Osaka, issue #472; the sign's `お好み焼` is
PixelMplus12).

Look at them beside the front and the stool before building the room:
`python3 tools/house_look.py --sheet /work/media/472-sprites.png --scale 3 assets/sprites/osaka-okonomiyaki-front_0_0.png assets/sprites/izakaya-stool_0_0.png assets/sprites/okonomiyaki-in-*.png`.

### `tools/roomgen.py`

`SHOP_DOORS` (L72-79): add `'osaka-okonomiyaki-front_0_0': [(1, 3)]` to the Osaka line, written exactly so
(`osaka.test.js` reads it as text); name it and #472 in the comment above.

### `tools/shopfronts.py`

Replace L89 with `'osaka-okonomiyaki-front': dict(interior='okonomiyaki'),`, moved up beside Osaka's other
`interior` rows.

### `tools/generate_houses.py`

- After `CRAB` (L258):

  ```python
  # Osaka's okonomiyaki house (issue #472): the cook's side shut behind a counter the width of the room - a
  # dresser either side of the back range, under the sign, the copper hood and the menu plaques - an iron
  # teppan in the middle of the counter with three stools at it, and the customer's side open
  OKONOMIYAKI = dict(wall='NnHhhMm',
                     floor=['DdRrrDd',
                            'AaGggKk',
                            '..TTT..',
                            '.......',
                            '......X'],
                     door=3, ground=lambda c, r: 'home-wood-floor_0_0', back='okonomiyaki-in-wall_0_0',
                     kit={'N': ('okonomiyaki-in-sign_0_0', 2), 'H': ('okonomiyaki-in-hood_0_0', 3),
                          'M': ('okonomiyaki-in-menu_0_0', 2), 'D': ('okonomiyaki-in-dresser_0_0', 2),
                          'R': ('okonomiyaki-in-range_0_0', 3), 'A': ('okonomiyaki-in-counter-sauce_0_0', 2),
                          'G': ('okonomiyaki-in-counter-teppan_0_0', 3), 'K': ('okonomiyaki-in-counter-till_0_0', 2),
                          'X': ('osaka-beer-crates_0_0', 1)})
  ```
- `SHOP_LAYOUTS` (L261): add `'okonomiyaki': OKONOMIYAKI`.
- `SHOP_TYPES` (L277-281), with Osaka's rows:
  `'osaka-okonomiyaki-front': ('Okonomiyaki', 'okonomiyaki', 'office-shelf-drinks_0_0'),    # its layout has no S`.
- `SHOP_FLAVOUR` (L283): add `'okonomiyaki-in-counter'` (so `check_interior` holds each length to a cell in
  front, or a stool with one).
- `build_shop` is not changed. Module docstring (L62-89): add the okonomiyaki house to the list of Osaka's
  fronts and one sentence on `OKONOMIYAKI` after `CRAB`'s.

### `src/Shop.js`

- `Shop.VENUES`, after `kushikatsu` (L990):

  ```js
  // Osaka's okonomiyaki house (ShopOsaka1, a Shop<Town><n> room's `shopMenu`, issue #472): what is drunk at the
  // teppan, off the catalogue - no stamp, no fish bought
  okonomiyaki: { title: 'OKONOMIYAKI', sells: i => ['nama-beer', 'highball', 'ramune', 'edamame'].includes(i.id) },
  ```
- The comments at L973, L979, L985, L989: `ShopOsaka1` -> `2`, `3` -> `4`, `4` -> `5`, `2` -> `3`.

### `src/utils/Interactions.js`

After the CoCo `venue` rule:
`{ kind: 'venue', group: 'shop', pattern: /^okonomiyaki-in-counter/, footprint: true, room: 'venue' },` under a
comment naming the okonomiyaki house, `tools/generate_houses.py OKONOMIYAKI` and #472: bumped from its stools or
from the floor at either end.

### `tools/generate_osaka.py` (comments only)

L85 (`ShopOsaka1..5`, #398 and #472), L188-195 (five are opened: the okonomiyaki house `ShopOsaka1`, the crab
house `ShopOsaka2`, Shinsekai's three `ShopOsaka3..5`; `# door (19, 16)` stays), L279 (`ShopOsaka3..5`). The
stamp still seals the door; `roomgen.OWNED_DOORS` keeps it open through a rebuild once the `SHOP_DOORS` row is
there.

### Map data (rooms touched: `Osaka`, `ShopOsaka1` to `ShopOsaka5`; say so in the summary)

In this order:

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Osaka
python3 tools/config_to_tiled.py ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4 ShopOsaka5 Osaka
for r in ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4 ShopOsaka5 Osaka; do node tools/play.js lint $r; done
node tools/play.js render ShopOsaka1 /work/media/472-room.png
```

The generator prints `built    ShopOsaka1 "Okonomiyaki · Osaka" - osaka-okonomiyaki-front, door (19, 16), the
okonomiyaki shop floor` and four more `built` lines. Expect in `git diff --stat`: `config.json`, nine new
PNGs, `tiled/shoposaka1.tmj` to `shoposaka4.tmj` changed, `tiled/shoposaka5.tmj` new, `tiled/osaka.tmj`. In
`config.json`: nine keys appended to `tilePalette`, nine entries each in `spriteMetadata` and `tileNames`;
rooms `ShopOsaka1..5`; in `Osaka` only the collider on 19,16 gone, four transporters retargeted and one
appended. `ShopOsaka2..5` must be the old `ShopOsaka1..4` but for their key: if their layers differ, or
anything else in `Osaka` or another room changes, stop and find out why. `devhouse.world` has no interior
rooms and should not change. `check_generators.py` says if `assets/map` is stale (not expected: nothing
outdoors moves); only then run `python3 tools/make_worldmap.py --pil`.

### Tests: `tools/tests/osaka.test.js`

- `SHOPS` (L33-38) becomes five rows, in key order, and its comment "the five fronts":
  `ShopOsaka1: ['osaka-okonomiyaki-front', 19, 16, 'Okonomiyaki · Osaka', 'okonomiyaki', 'okonomiyaki-in-counter-till_0_0']`,
  then the four existing rows as `ShopOsaka2..5`. `FRONTS` already has the front. The loops over `SHOPS` then
  cover the new door (sealed-but-open cells, door and mat, name, flags, marker, till, the walk in and out
  stitched and not, the `SHOP_DOORS` / `SHOP_TYPES` text).
- In the #398 test: `cfg.rooms.ShopOsaka2` -> `ShopOsaka3` (kushikatsu title), `r4 = cfg.rooms.ShopOsaka4` ->
  `ShopOsaka5` (the ramen stools). Reword the two test names and comments that say "four" (names must stay
  unique).
- New test `Osaka: the okonomiyaki house is a teppan counter with three stools, the customer's side open (#472)`,
  on `cfg.rooms.ShopOsaka1` (helpers as `karaoke-bar.test.js` L6-9):
  - Collidables, exactly: `okonomiyaki-in-wall_0_0` on `6,4`..`12,4`; `6,5` and `11,5` dresser, `8,5` range;
    `6,6` counter-sauce, `8,6` counter-teppan, `11,6` counter-till; `8,7`, `9,7`, `10,7` `izakaya-stool_0_0`;
    `12,9` `osaka-beer-crates_0_0`.
  - Other, exactly: `6,4` sign, `8,4` hood, `11,4` menu. Tops empty. Over Floor `{ '9,10': 'lobby-mat_0_0' }`.
    Floor: `home-wood-floor_0_0` on the 35 floor cells and `9,10`, the void elsewhere.
  - Colliders, exactly: x 6..12 on rows 4, 5 and 6, the three stools, `12,9` (25 cells). So every counter
    cell is solid, every cell behind it is solid, and rows 8 and 9 are free but for the crates.
  - Boundary `[[6,5],[13,5],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters
    `[{ gridX: 9, gridY: 10, hidden: true, targetRoom: 'Osaka', targetX: 19, targetY: 17 }]`; no sprite of
    another shop's kit in it (`office-`, `crabshop-`, `karaoke-in-`, `omiyage-in-`, `drugstore-in-`), and no
    `okonomiyaki-in-` sprite in `ShopOsaka2..5`.
  - `Interactions.match` of each of the three counter keys with `Shop.VENUES` is
    `{ kind: 'okonomiyaki', group: 'shop', footprint: true }`, and `null` in `cfg.rooms.Osaka`; `null` in the
    room for the wall, sign, hood, menu, range, dresser, stool and crates.
  - The list: `items.filter(venues.okonomiyaki.sells)` ids sorted are
    `['edamame', 'highball', 'nama-beer', 'ramune']`; `Shop.titleFor('okonomiyaki', room) === 'OKONOMIYAKI'`;
    no `buys`, no `grills`.
  - Played (`worldWith(false)`, as `izakaya.test.js` L206-213 and `seats.test.js` L165-168):
    `world.enter('ShopOsaka1', 9, 9)`; `step('n')` moves to 9,8; `step('n')` moves onto 9,7 with
    `seat.kind === 'stool'`; `step('n')` does not move and `world.describe(r.interaction)` matches
    `/^opens the OKONOMIYAKI shop: /`. From `enter('ShopOsaka1', 6, 7)` and from `(12, 7)`, `step('n')` does the
    same on foot.
- New test `Osaka: the okonomiyaki house's nine sprites are in the house look, and the counter is one piece (#472)`,
  on the pattern of `sapporo-shops.test.js` L101-150 (sheet colours read from `../art-source/GuttyKreum`):
  for each of the nine, size 64 a cell, `spriteMetadata` `{ frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }`,
  `tileNames` = key without `_0_0`, in `tilePalette`; every 2x2 block one colour; alpha 0 or 255; every colour
  in a sheet; none of `f3d890 f2c66a fbe6a4 f9c22e f0943a e8623a`; the colour counts of the table; no colour
  over half the opaque pixels; the wall has no clear pixel; on the other eight every opaque pixel with a clear
  4-neighbour inside the image is `0a1627`. And `Object.keys(cfg.spriteMetadata)` starting `okonomiyaki-in-`
  are exactly the nine. The counter: for the three lengths, pixel column 0 is the same in all three and the
  last column is the same in all three, and each of those columns is one opaque run with ink only at its two
  ends (the lengths meet with no outline between them).

`tools/tests/shopfronts.test.js` needs no edit (the front is not on `generic`; its three rows keep the tables
in step). If another test counts Osaka's shop rooms or names one by number, the full run shows it: update the
number, not the assertion's meaning.

### Docs

- `docs/landmarks-and-towns.md`: the Osaka bullet (L98-102: five open, the okonomiyaki front 19,16 into
  `ShopOsaka1`, the crab house `ShopOsaka2`, Shinsekai's `ShopOsaka3..5`; take the okonomiyaki front out of
  the "stay shut" list); L661 (`ShopOsaka1..5`, #472); "Shop floors" (L1223-1227: the same, `Okonomiyaki ·
  Osaka`, list `okonomiyaki`, the `OKONOMIYAKI` floor) and a sentence for `OKONOMIYAKI` after `CRAB`'s in the
  layouts bullet (the plan above, its nine sprites, the whole counter is the till, reached from the stools or
  on foot at the ends).
- `docs/buildings-and-street-props.md` L113-115: the same five doors and room numbers.
- `docs/shop-and-economy.md` L23-25: add `okonomiyaki-in-counter*` / `"shopMenu": "okonomiyaki"` and its list
  (OKONOMIYAKI: Nama Beer, Highball, Ramune, Edamame; no stamp, buys no fish) to the shop-floor row;
  `ShopOsaka1` -> `ShopOsaka2` (crab house), `ShopOsaka4` -> `ShopOsaka5` (ramen).
- `docs/generators-and-checks.md`, end of "House look": the okonomiyaki house's nine `okonomiyaki-in-*`
  sprites are drawn in the look by `generate_house_art.py` and held by `tools/tests/osaka.test.js`.

## Data and interfaces

- `config.json`: `tilePalette` +9 (appended), `spriteMetadata` +9, `tileNames` +9. Anchors: 1x1 `0.5, 0.5`;
  2x1 `0.25, 0.5`; 3x1 `1/6, 0.5`.
- `rooms.ShopOsaka1`: `name: 'Okonomiyaki · Osaka'`, `interior: true`, `shopEnabled: false`,
  `shopMenu: 'okonomiyaki'`, `shop: { host: 'Osaka', door: [19, 16], type: 'okonomiyaki' }`, the shop floor's
  boundary, one hidden transporter 9,10 -> Osaka 19,17. `rooms.Osaka`: a hidden transporter 19,16 ->
  `ShopOsaka1` 9,9.
- Room keys: the crab house, kushikatsu counter, tachinomi and ramen shop become `ShopOsaka2..5`.
- `Shop.VENUES.okonomiyaki` (new); `Interactions`: one `venue` rule; `Seats`: unchanged (`izakaya-stool`).
- `tools/shopfronts.py FRONTS`: one row from `shut` to `interior='okonomiyaki'`; `roomgen.SHOP_DOORS`,
  `SHOP_TYPES`, `SHOP_LAYOUTS`, `SHOP_FLAVOUR`: one entry each.

## Tests

While working: `node tools/test_game.js osaka shopfronts seats shop`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # includes `shopfronts`: no SHUT line for this front
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # nothing in it enters a Shop room; run it unchanged
```

`python3 tools/shopfronts.py` must list `Osaka  osaka-okonomiyaki-front  door (19, 16)  open -> ShopOsaka1 (okonomiyaki)`.

In `play.js`: `goto Osaka 19 17`, `move n` (in, at 9,9), `move n`, `move n` (on the stool), `move n` prints
`opens the OKONOMIYAKI shop: ...`; `move s` three times walks out to Osaka 19,17. `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), desktop and a phone size
(`?touch=1`), with real keys and touches: walk from the station to the front, in, sit on each stool, open the
list from a stool and on foot at the till, buy one thing, walk out; then into the crab house and the ramen
shop to see they are the rooms they were. Screenshots to `/work/media/`: the room at both sizes, the open
list, the front's door from the street. `node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **Room numbers move.** A browser that saved "Paint the board" progress for `ShopOsaka1..4` now holds it
  against the room one earlier in door order (same floor shape, different furniture). The siblings #470,
  #471, #473 and #474 each insert a door too and will move the numbers again, and all of them edit the same
  lines of `osaka.test.js`, `Shop.js` comments and the docs: land one at a time and, after a rebase, re-run
  the map commands above instead of merging `config.json` by hand (palette indices are appended in landing
  order).
- **No okonomiyaki on the list.** The ticket asks for the interior and the door, so the counter sells four
  things already in the catalogue, as the kushikatsu counter does. A dish of its own (an item, an icon, an
  effect, eaten at the stool like the ramen) is a separate change; the venue row is where it would go.
- **The art is specified, not drawn.** The table gives composition and colours; the counts and the half-rule
  are the test's. The teppan length and the range carry the most detail: if one passes 24 colours, drop
  detail, not the rule. The three counter lengths must stay on `okonomi_counter`'s rows or the join test
  fails.
- **The hood hangs on the back wall, over the range**, not over the teppan: a 1-row wall is the only place a
  hung piece fits in this view. Accepted.
- **Phone**: the boundary is the other shop floors', so the camera behaves as in the crab house; the hung
  pieces sit on the wall row outside the boundary as the crab shop's noren does. Check the top of the sign and
  hood is on screen at the phone size.
