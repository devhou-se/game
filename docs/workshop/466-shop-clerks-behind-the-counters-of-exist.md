# Design: shop clerks behind the counters of existing shop interiors (#466)

All paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code and from
`play.js render` pictures of the committed rooms; nothing was built. The branch was fast-forwarded to
`origin/master` (06c7d987) before this was written: line numbers and room keys are that commit's.

**Shop room keys renumber when a front is opened (#482, #487).** Code, tests and the regression must find a
shop by its `shop` marker and display `name` ("Bakery · Asahikawa"), never by `ShopAsahikawa3`. The keys below
are today's, for the reader only.

## Context

Every generated shop floor (`Shop<Town><n>`, `tools/generate_houses.py --shops`) is empty: `npcs: []`. The
tower lobbies got a receptionist in #468: a **staff NPC** (#492: `staff: true`, `stationary: true`, no
`states`), written by `roomgen.make_npc(..., staff=True, stationary=True)` and handed to
`Interior.room(npcs=)`. This ticket does the same for the shops that have a counter: one clerk, facing the
customer, with a short greeting, declared in the layout's data and written by the generator.

What fixes where a clerk can stand:

- **A bump on the NPC's own cell is the talk** (`NPCManager.checkInteraction`); nothing reaches over a
  counter. The counter keeps opening the shop list and the clerk only greets, as the receptionist and the desk.
- **`play.js check` fails an NPC that "cannot be walked up to"** (no reachable cell beside it) or that stands
  on a collider (`world-model.js` `survey`). So a clerk needs a free floor cell with a free neighbour: a cook
  shut in behind a closed counter is not possible without changing that rule.
- A character sprite is exactly one cell (64 px, anchored at its centre), so "behind the counter" is the free
  cell on the row above it, as the receptionist's is.
- The clerk's cell is taken: whatever could only be bumped from it can no longer be bumped.

## Approach

**Twelve rooms get a clerk**: the shops that existed when the ticket was written and have a cell for one.

| Layout | Fronts (sprite family) | Rooms today | Clerk's floor cell | Why there |
|---|---|---|---|---|
| `SHOP` (generic) | `heiwa-shop-sake`, `heiwa-shop-bakery`, `heiwa-shop-woodcraft`, `karuizawa-shop-bakery`, `karuizawa-shop-jam`, `karuizawa-shop-lounge`, `osaka-oni-kushikatsu`, `osaka-tachinomi` | ShopAsahikawa2-4, ShopKaruizawa1-3, ShopOsaka3, ShopOsaka8 | (2, 1) | behind the till half of the counter `Cc` (1..2, 2) |
| `OMIYAGE` | `tanukikoji-shop-souvenir` | ShopSapporo1 | (2, 1) | behind the till half of `Kk` (1..2, 2) |
| `CRAB` | `tanukikoji-shop-crab`, `osaka-crab-restaurant` | ShopSapporo2, ShopOsaka2 | (2, 1) | behind `Kk` (1..2, 2) |
| `DRUGSTORE` | `tanukikoji-shop-drug` | ShopSapporo3 | (5, 1) | the counter `Kkk` (2..4, 1) stands against the dispensary cabinet, so there is no cell behind it: the pharmacist stands at its till end, on its row |

Floor cell (c, r) is room cell (6 + c, 5 + r): (8, 6), and (11, 6) in the drugstore.
`/work/media/466-design-clerk-cells-sketch.png` shows the four layouts with a sprite pasted on the cell (a
sketch on the renders, not the game).

The drugstore's cell has one cost, accepted: the first-aid shelf at (5, 0) can only be bumped from (5, 1), so
that shelf goes quiet. Its twin at (6, 0) says the same line (`first-aid`) and is still bumped from (6, 1).
The west end, (1, 1), would cost the same for the tonics shelf; the east end is the till's. In the other
three layouts the cell takes nothing away (traced: the racks, tanks, signs and row 0 are all still reached).

**The karaoke bar gets nobody** (the ticket left this to us). Its bar stands against the bottle wall, so
there is no cell behind it, and the only cell at its end, floor (3, 0), is the head of the door's column: a
player walking straight in would run into the bartender, the ticket's "never a walkway", and
`regress.js` `phone-landscape-room-foot` (#481) holds ▲ up that column to that cell. A bartender needs `BAR`
relaid, which is its own change.

**Skipped, named for the summary:**

- The karaoke bar, ShopSapporo4 (above).
- The ramen bars, `ramen-shoyu-front` ShopAsahikawa5 and `osaka-dragon-ramen` ShopOsaka9: excluded by the
  ticket (#440, #441, #443; #443 is still redrawing them). Their cook's side is closed floor, where a clerk
  fails `play.js check`.
- Every shop opened since the ticket was written by #470-#478 (the children of #455, #456 and #458), none of
  which added a clerk: okonomiyaki (ShopOsaka1), shogi parlour (ShopOsaka4), gyoza izakaya (ShopOsaka5), arcade
  (ShopOsaka6), shooting gallery (ShopOsaka7), the four teahouses and the whisky bar (ShopKanazawa1-5) and the
  bookshop (ShopAsahikawa1). The bookshop and the shooting gallery have a free cell behind their counter and
  would take only a `clerk=` entry, a `SHOP_CLERKS` row and edits to their own test files; the rest have no
  walkable staff cell (a closed cook's side, a back-bar, a desk in a corner, a counter on the wall, a low
  table). Left out to keep this change to the rooms the ticket lists; reported as follow-up work.

**Two pieces of data and one helper.** Where the clerk stands belongs to the layout (the ticket's "through the
layout's data"); who they are belongs to the front, because eight different shops share `SHOP`:

- a layout entry **`clerk=(column, row, counter letters)`**, e.g. `clerk=(2, 1, 'Cc')`;
- a table **`SHOP_CLERKS`**: sprite family -> `(name, sprite base, [greetings])`.

`build_shop` turns the two into the NPC. A layout with no `clerk` has nobody (every skipped layout, and
`build_bar` / `build_arcade` / `build_chaya` rooms). A layout with `clerk` whose front has no `SHOP_CLERKS` row
is an error, so a new front on a clerked layout cannot be forgotten.

**Two guards, each where it can see.** The generator refuses a cell that is not free floor at the counter, is
in the door's column, or shuts any free cell off from the door; and it runs `check_interior` with the clerk's
cell taken, which covers the tills and the pieces in `SHOP_FLAVOUR`. The generator does not know the game's
whole bump table (`Interactions.js` has more flavour rules than `SHOP_FLAVOUR`: racks, shelves, baskets), so a
unit test on the real table holds the rest: every kind of bump reachable in the room without the clerk is
still reachable with them.

**Sprites: the three interim sets** `khoi`, `sam`, `xander` (no new art; `staff` makes any set safe: never the
cast, there whoever the player plays). Not `james` (the default player would meet a twin in every shop) and
not the four hand-drawn members. Neighbouring shops get different sets. The name over the head and on the
dialogue plate is a trade ("Baker"), never a person's name.

Not chosen: a fourth field in `SHOP_TYPES` (a 3-tuple unpacked in the generator and read by tests); making
`Interior.room` treat every stationary NPC as taken (a dozen other generators hand it carried-over NPCs, the
Izakaya's two stationary ones included: too wide for this ticket).

## Changes

### `tools/generate_houses.py`

1. Layout entries: `clerk=(2, 1, 'Cc')` on `SHOP` (line 286); `clerk=(2, 1, 'Kk')` on `OMIYAGE` (305) and
   `CRAB` (327); `clerk=(5, 1, 'Kk')` on `DRUGSTORE` (315). In the layout comment block above `SHOP`
   (line ~270) add: "`clerk` (issue #466), (column, row, the counter's letters): the free cell the shop's
   clerk stands on, behind the counter (the row above it) or, where the counter stands against the wall, at
   its end on its row; never in the door's column".
2. After `SHOP_TYPES` (ends line ~453). The wording may be polished; keep two lines each, each under 60
   characters, ASCII, the second pointing at the counter, and each true of what that counter sells
   (`Shop.VENUES`: `omiyage`, `crab`, `drugstore`, `standbar`, `bakery`, `souvenirs`, `lounge`, `kushikatsu`):

   ```python
   # who works a shop floor (issue #466): the front's sprite family -> (the name over their head, a sprite
   # set, what they say). Staff, not the cast (#492); they stand on the layout's `clerk` cell, facing the customer
   SHOP_CLERKS = {
       'tanukikoji-shop-souvenir': ('Shopkeeper', 'sam', ['Irasshaimase! Sweets to take home?',
                                                          'Everybody asks for the Butter Sand. Pay at the counter.']),
       'tanukikoji-shop-crab': ('Fishmonger', 'khoi', ['Irasshai! The crab came in this morning.',
                                                       'Look in the tanks, then order at the counter.']),
       'tanukikoji-shop-drug': ('Pharmacist', 'xander', ['Welcome. Long night in Susukino?',
                                                         'The tonic is at the counter. It helps.']),
       'heiwa-shop-sake': ('Bartender', 'khoi', ["Welcome in. Cold out there, isn't it?",
                                                 'Order at the counter. The karaage is hot.']),
       'heiwa-shop-bakery': ('Baker', 'xander', ['Welcome! The melon pan is still warm.',
                                                 'Take your pick at the counter.']),
       'heiwa-shop-woodcraft': ('Shopkeeper', 'sam', ['Welcome. Everything is carved here in Asahikawa.',
                                                      'Have a look. Snacks for the road are at the counter.']),
       'karuizawa-shop-bakery': ('Baker', 'sam', ['Welcome! Bread for a walk in the woods?',
                                                  'Order at the counter.']),
       'karuizawa-shop-jam': ('Shopkeeper', 'khoi', ['Welcome. The jam is made just up the road.',
                                                     'Snacks and drinks are at the counter.']),
       'karuizawa-shop-lounge': ('Bartender', 'xander', ['Welcome. Take your time.',
                                                         'The list is at the counter.']),
       'osaka-crab-restaurant': ('Chef', 'xander', ['Maido! Crab is what we do.',
                                                    'Order at the counter.']),
       'osaka-oni-kushikatsu': ('Cook', 'khoi', ['Irasshai! One rule: no double dipping.',
                                                 'Order at the counter.']),
       'osaka-tachinomi': ('Bartender', 'sam', ['Maido! Standing room only.',
                                                'Drinks are at the counter.']),
   }
   ```

3. Two functions beside `check_interior` (line ~806):

   ```python
   def shop_clerk(name, layout, family, cell_of):
       """[the clerk] of a shop floor whose layout says where one stands (`clerk`), else []: staff (#492),
       standing still, facing the customer, saying the front's greeting (SHOP_CLERKS)."""
       if 'clerk' not in layout:
           return []
       c, r, counter = layout['clerk']
       at = lambda cc, rr: layout['floor'][rr][cc] if 0 <= cc < SW and 0 <= rr < SH else ' '
       assert at(c, r) == '.', f'{name}: the clerk at {(c, r)} is not on free floor'
       assert any(at(*cell) in counter for cell in ((c, r + 1), (c - 1, r), (c + 1, r))), \
           f'{name}: the clerk at {(c, r)} is not behind the counter or at its end'
       assert c != layout['door'], f'{name}: the clerk at {(c, r)} stands in line with the door'
       assert family in SHOP_CLERKS, f'{name}: {family} has a clerk cell and no row in SHOP_CLERKS'
       who, sprite, lines = SHOP_CLERKS[family]
       return [rg.make_npc(who, sprite, *cell_of(c, r), list(lines), staff=True, stationary=True)]


   def stand_clear(name, it, npcs):
       """Hold a finished room to the people standing still in it: every other free cell is still walked to
       round them. Their cells leave `it.reached`, so check_interior, called after this, also holds that
       nothing it knows to be bumped has lost its front cell."""
       taken = {(n['gridX'], n['gridY']) for n in npcs}
       left = it.reached - taken
       still = interiors.reachable(left, [(t['gridX'], t['gridY']) for t in it.exits])
       assert still == left, f'{name}: somebody standing still shuts off {sorted(left - still)}'
       it.reached = left
   ```

   (`' '` for a cell off the floor, not `''` or `None`: `'' in 'Cc'` is true and `None in 'Cc'` raises.
   `cell_of` is `it.cell`.)
4. `build_shop` (lines 660-715): `staff = shop_clerk(name, layout, family, it.cell)` before `it.room(...)`;
   pass `npcs=staff` to `it.room`; `stand_clear(name, it, staff)` between `it.room` and `check_interior`.
   Nothing else in the file's builders changes.
5. Module docstring: one sentence in the SHOP paragraph (a clerk stands at the counter of the plain floor,
   the souvenir shop, the crab shops and the drugstore, `SHOP_CLERKS`, issue #466; the counter still sells,
   the clerk only greets). Line 61, "Nobody works there yet.", has been untrue of lobbies since #468: replace
   it with "A receptionist stands behind the desk (RECEPTIONIST, issue #468)."

### `config.json` (generated, never by hand)

`python3 tools/generate_houses.py --dry-run --shops Sapporo Asahikawa Karuizawa Osaka`, then without
`--dry-run`. Expected diff: exactly twelve rooms' `npcs` go from `[]` to one NPC; no layer, transporter,
boundary, host town or room key changes (if anything else moves, stop and find out why). `tiled/*.tmj` hold
no NPCs (`config_to_tiled.py` writes none), so no map is re-seeded and the world map is not rebuilt.

### `tools/tests/shop-clerks.test.js` (new) and `tools/browser/regress.js`

See Tests.

### Docs

- `docs/landmarks-and-towns.md`, "Shop floors" (line 1315 on), a bullet after "A few layouts": who stands
  where (the table above, in a sentence), `clerk` and `SHOP_CLERKS`, that they are staff NPCs
  (`maps-and-rooms.md`), talk is the greeting and the counter is the till, the drugstore's quiet shelf, the
  guards, which floors have nobody and why (karaoke bar, ramen bars, the floors opened by #470-#478), and how
  to give a layout one (a `clerk=` entry on a free cell with a free neighbour, off the door's column; a
  `SHOP_CLERKS` row per front; regenerate).
- `docs/shop-and-economy.md`, the generated-counter row (line 23) or the paragraph under the table: the
  clerk at a generated shop's counter only talks; the counter is the till.
- `docs/generators-and-checks.md`, "Shopfronts", step 1 of adding a front (line ~104): a `SHOP_CLERKS` row
  when its layout has a `clerk`.

## Data and interfaces

- `generate_houses.py`: new optional layout key `clerk`, new table `SHOP_CLERKS`, new functions `shop_clerk`
  and `stand_clear`. No command-line change.
- No new config field. The NPC is today's shape (keys are written sorted), e.g. a generic shop's:

  ```json
  {"autoFlip": {"horizontal": true, "vertical": false}, "dialogue": ["...", "..."],
   "directionalSprites": {"down": "xander_front", "left": "", "right": "xander_side", "up": "xander_back"},
   "gridOffsetX": 0, "gridOffsetY": 0, "gridX": 8, "gridY": 6, "name": "Baker", "sprite": "xander_front",
   "staff": true, "stationary": true}
  ```

- No `src/` change, no palette entry, no art, no `index.html` change.

## Tests

### New: `tools/tests/shop-clerks.test.js`

Rooms are found by `r.shop`; the expected clerks are a table in the test keyed by the room's display `name`
(twelve rows: name -> [clerk name, sprite base]).

1. **Who and where.** Each of the twelve has exactly one NPC: `staff === true`, `stationary === true`, no
   `states`, no `trip`, `sprite` `<base>_front` with base in khoi / sam / xander and all three
   `directionalSprites` in `spriteMetadata`, the name and base of the table, `dialogue` two non-empty strings
   of at most 60 characters. Its cell: a Floor tile that is not void, no collider, not in the column of the
   room's transporter, and the cell below it or the cell west or east of it is a till
   (`world.interactionAt(...)` in group `shop`, with `worldWith(false)`). The clerks of one town whose doors
   (`shop.door`) are on one row of the host all wear different sprite bases. **Every other room with a `shop`
   marker has `npcs: []`**, by name, so the follow-up changes this list on purpose.
2. **You can walk in, talk to the clerk and still buy** (the shape of `lobbies.test.js:213-250`). For each of
   the twelve, in `worldWith(false)`: enter by the door from the host (`world.step('n')` from the cell in
   front of `shop.door`), flood the free cells from the arrival cell with the clerk's cell left out, and
   require every one reached; collect `group/kind` of `world.interactionAt` on every neighbour of a reached
   cell. It includes `npc/npc` with the clerk's name and dialogue, and a `shop` till. Then the same flood in
   `worldWith(false, edit)` with the shop rooms' `npcs` emptied: the two sets of kinds are equal but for
   `npc/npc` (the clerk takes no kind of bump away; the drugstore's `first-aid` is still there through the
   other shelf).
3. **The generator refuses a bad cell** (a Python snippet run with `spawnSync('python3', ['-c', ...])`, the
   way `generator-blocks.test.js` does; `import generate_houses as gh`, swap `gh.SHOP_LAYOUTS['generic']` for
   `dict(gh.SHOP, clerk=...)` or a changed floor, call `gh.build_shop('T', 'Asahikawa', (0, 0), 'heiwa-shop-bakery')`
   and collect the `AssertionError` text): a furniture cell `(1, 2, 'Cc')` -> "not on free floor"; a cell away
   from the counter `(4, 3, 'Cc')` -> "not behind the counter"; the door's column, with the floor changed so
   a counter is beside it -> "in line with the door"; a floor where the clerk's cell is the only gap in a
   row of counter (e.g. row 2 `'CcBbBb.'`, `clerk=(6, 2, 'CcBb')`) -> "shuts off"; `SHOP_CLERKS` without the
   family -> "no row in SHOP_CLERKS"; and the unchanged layout builds with one NPC at room cell (8, 6).
4. **A layout without `clerk` builds nobody**: in the same snippet, `gh.build_shop` for `ramen-shoyu-front`
   returns a room with `npcs == []`.

### Existing tests

A sweep of `tools/tests/`, `tools/test_blog_to_npc.py` and `regress.js` found nothing that breaks: no test
asserts a shop room's `npcs` empty, floods a listed room, or walks through (8, 6) or (11, 6); `castOn`,
`districts.py`, the blog pipeline and the regression's talk and trip checks all skip `staff`;
`npcs.test.js:145-150` already holds every staff NPC to having no `states`. If the full run shows otherwise,
update that assertion strictly (the #468 commit, 1dbe8eec, shows the pattern).

### Browser regression: one new check in `tools/browser/regress.js`

`shop-clerk`, in the desktop profile near `konbini-shop`: find the shop room named "Bakery · Asahikawa" by
its `shop` marker, `__t.place` the player on the cell above its mat, read the staff NPC from `__t.npcs()`
(`n.staff`, at the cell above the till's east half, `n.stationary`), walk with real key presses (`step`) to
the cell west of the clerk and press east: the dialogue opens with the clerk's name and first line within
two frames of the bump; close it; the clerk has not moved; walk to the cell in front of the counter and press
north: the shop list opens (BAKERY). Add its line to the list in `tools/browser/README.md`.

### What to run (from `gamev2/`)

- While working: `node tools/test_game.js shop-clerks shop houses lobbies npcs`.
- Once, before committing: `node tools/test_game.js`; `python3 tools/test_blog_to_npc.py`;
  `node tools/play.js check`; `python3 tools/check_generators.py`; `python3 tools/sync_cities.py --check`;
  `node tools/browser/regress.js` (in a Workshop container with `REGRESS_TIME_SCALE`, see
  `tools/browser/README.md`).
- `node tools/play.js lint` on the twelve rooms, and `node tools/play.js npcs` (or `goto` a shop and `look`)
  to see each clerk listed.
- By hand in a browser (`node tools/browser/serve.js start`, stop it after), `?notitle=1&nointro=1`: walk
  from the street into Asahikawa's bakery with the keys, bump the clerk from the side and from behind, buy
  at the counter; the same at a landscape phone size with the d-pad and A (`?touch=1`); look at the
  drugstore (the pharmacist beside the counter) and one crab shop. Screenshots of the bakery at desktop and
  phone size, and of the drugstore, go to `/work/media/`. (A portrait phone after a shop door is #509, not
  this change.)

## Risks and open questions

- **Keys move.** #487 and any newly opened front renumber `Shop<Town><n>`; nothing here may depend on a key.
- **Other work regenerating shops** (#443's ramen art, new fronts): conflicts are confined to `npcs` lines of
  twelve rooms in `config.json` and to `generate_houses.py`; after a merge, re-run the generator rather than
  resolving `config.json` by hand.
- **The drugstore's first-aid shelf at (5, 0) goes quiet** (above). If the owner would rather keep every
  shelf, drop `clerk` from `DRUGSTORE` and its row and test entry: the drugstore then has nobody.
- **The clerk can be walked round**: in the three layouts with a free row behind the counter the player can
  stand behind it too, as today. Not changed.
- **The look is only sketched.** The name label sits over the shelf row behind the clerk and the clerk's feet
  are a few pixels above the counter's top edge, as the receptionist's are: check both in the browser pass.
- **Greeting wording** is ours to polish; nothing reads it but the dialogue panel.
- Open, for the owner, not blocking: whether the shops opened since (the bookshop and the shooting gallery
  at once, the others after a layout decision) and the karaoke bar should get their clerks in a follow-up.
