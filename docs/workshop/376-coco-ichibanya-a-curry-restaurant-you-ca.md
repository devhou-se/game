# 376 — CoCo Ichibanya: a curry restaurant you can sit in and buy from

Designed against `origin/master` after #396 (this branch's base is older: rebase or merge first). Paths are
under `gamev2/`. Cells are `(x, y)`.

## Context

Part 2 of 3 of #369 (well known chains). A Curry House CoCo Ichibanya stands on a street in Osaka; the player
walks in, sits at the counter, orders a curry and eats it there. The sit-and-eat mechanic is #367's and is in
master (`eatIn` items, `Shop.eatsIn`, `Shop.buyLabels`, stools in `Seats.RULES`, the `venue` bump rule): this
ticket adds a room, its art and a menu, and no second mechanic.

Rooms touched (map data is serial): **`Osaka`** (one building added in the station row), **`CocoOsaka1`**
(new), and the `KansaiCity` world map picture, which re-renders because Osaka changed.

## Approach

**One interior found by its sprite, on the distillery pattern** (`tools/generate_distillery.py`): the town
generator stamps a sealed prefab and knows nothing of the door; a new `tools/generate_coco.py` finds the
building by its sprite (`rg.sprite_doors`), builds the room from the shared `Interior` blocks, wires the door
(`rg.open_door`), and `roomgen.OWNED_DOORS` keeps that door through a rebuild of Osaka. A town redirect later
is then one `HOST` constant and one stamp.

**Site: Osaka, the station row east of the station house.** The front is 3x4 cells with its top-left at
`(30, 6)`: it replaces three cells of the row-6 fence and stands on the grass rows 6–8 and the grey brick's
north edge, row 9. Door `(31, 9)`, cell in front `(31, 10)`. It is the first thing east of the arch as you
leave the station, beside the ferris wheel (from column 33). It keeps clear of columns 20–29 (the station
house and the #219 plan's station front), the arch lantern `(29, 10–11)`, the wheel and every cell #397's
design fills. Checked with a blockout (a 7-Eleven standing in, `/work/media/376-osaka-site-blockout.png`):
`play.js lint Osaka KansaiCity` is clean and the fence closes with its end pieces at 29 and 33.

**Interior**: a counter the full width of the room under a kitchen hatch, a stool at every counter cell, two
tables with stools. The counter is the only till. Because it spans wall to wall with a stool on every cell in
front, it is only ever bumped from a stool, which is what #367 intends. Stools are the existing
`izakaya-stool_0_0`, so `Seats.js` does not change. Blockout with stand-in sprites
(`/work/media/376-interior-layout-blockout.png`) lints clean.

**Menu**: three curries defined exactly as #367's bowls (`eatIn: true`, `energy: 100`, 3–5 minute effect),
sold through a new `curry` venue.

**Art** in the house look (`tools/house_look.py`: half size doubled, rectangles and points only, sheet
colours, navy outline, dark glass with a slanted glare, gold only as the dim `c6a663`/`e3c587`), one new tool
for the front and a seven-sprite interior kit. The real name and sign are used, as the 7-Eleven's are.

## Changes

### New: `tools/generate_coco_art.py`
Modelled on `generate_izakaya_art.py` (a `SPRITES` dict, `main` saves `assets/sprites/<key>.png`, `--sheet
out.png`, ends with `art_register.register(built)`). Draws:

| key | cells | what |
|---|---|---|
| `coco-ichibanya_0_0` | 3x4 (192x256) | the front, laid out as `generate_seven_eleven_art.py` lays out its store: a roof seen from above on the upper part, a fascia in the gold ramp carrying `CoCo壱番屋` (`hl.text`, PixelMplus12, about 60px wide at half size) in the red ramp's dark tone, a dark-glass shopfront, the door on the middle bottom cell, a step |
| `coco-in-floor-a_0_0`, `coco-in-floor-b_0_0` | 1x1 | two tones of a cream tile floor, chequered |
| `coco-in-wall_0_0` | 1x2 | plain back wall with a dado |
| `coco-in-wall-menu_0_0` | 2x2 | the wall with a menu board (photo squares, price strips) |
| `coco-in-wall-pass_0_0` | 4x2 | the wall with the kitchen pass: a dark hatch, a shelf, pots |
| `coco-in-counter_0_0` | 2x1 | counter top seen from the stools' side, a spoon stand and a water jug |
| `coco-in-table_0_0` | 2x1 | a table for four |

### `tools/make_prefabs.py`
Add `'coco-ichibanya'` in the shape of `'seven-eleven'`: `w=3, h=4`, the one sprite on `Collidables` at
`(0, 0)`, **every cell solid except the door `(1, 3)`**, `doors=[(1, 3)]`. Do not use `building(3, 4, …)`:
its two walk-behind roof rows would open the row-6 fence onto the rail ballast.

### `tools/generate_osaka.py`
- The south fence loop skips `x in (30, 31, 32)` on row 6.
- After the discount-store stamp: `b.stamp('coco-ichibanya', 30, 6)` (sealed, the default; no transporter is
  added here). A line in the docstring's "north" paragraph, and `generate_coco_art.py` / `generate_coco.py`
  in its run list.

### `tools/roomgen.py`
Beside the distillery's rows: `COCO_DOORS = {'coco-ichibanya_0_0': [(1, 3)]}`, `COCO_PREFIX = 'Coco'`, and
`COCO_PREFIX: ('coco', COCO_DOORS)` in `OWNED_DOORS`.

### New: `tools/generate_coco.py`
A copy of `generate_distillery.py` in structure (`rg.cli`, `load_config`, `sprite_doors`, exactly one door
asserted, `open_door`, `save_config`). `HOST = 'Osaka'`, `KEY = 'CocoOsaka1'`, `it = Interior(8, 7)` (the
20x15 room, floor at cells x 6–13, y 3–9). In floor coordinates:

```
      fx  0 1 2 3 4 5 6 7
wall      W M M P P P P W    back_wall(pieces, 2, view=True): wall 1x2, wall-menu 2x2, wall-pass 4x2, wall 1x2
fy 0      C C C C C C C C    four coco-in-counter (2x1) at fx 0, 2, 4, 6
fy 1      s s s s s s s s    izakaya-stool_0_0 on all eight
fy 2      . . . . . . . .
fy 3      . s s . . s s .    stools
fy 4      . T T . . T T .    coco-in-table (2x1) at fx 1 and fx 5
fy 5      . s s . . s s .    stools
fy 6      . . . D D . . .    it.doorway(3, HOST, front, mat='coco-in-floor-a_0_0')
```

Floor: `floor-a` where `(fx + fy)` is even, else `floor-b`. Side and front walls as the distillery builds
them. The room: `it.room(interiors.named(cfg, 'CoCo Ichi', HOST), npcs=<kept from the existing room>,
coco={'host': HOST, 'doors': [list(door)]}, shopEnabled=False, shopMenu='curry')`. No `lanternLight` (a lit
room). The name is "CoCo Ichi · Osaka": its short form must be 11 characters or fewer to count down on the
phone HUD (`hud-phone-layout.test.js`), which "CoCo Ichibanya" is not; the full name is on the sign and the
shop title.

### `tools/check_generators.py`
`'generate_coco'` in `GENERATORS` after `'generate_distillery'` (it must sit after `generate_temple` and
before the `districts` line); `ART_TOOLS += ['generate_coco_art']  # the CoCo Ichibanya front and interior
(issue #376)` before the world map.

### `src/Shop.js`
- `VENUES`: `curry: { title: 'COCO ICHIBANYA', sells: i => i.where === 'curry' }`.
- `DEFAULT_ITEMS`, after the three ramen rows, all `where: 'curry', category: 'food', energy: 100,
  eatIn: true, icon: { shape: 'plate', colors }`:

| id | name | price | effect | desc | icon colours (a curry, c rice, b plate, d topping) |
|---|---|---|---|---|---|
| `katsu-curry` | Katsu Curry | 1050 | `{ focus: 10, speed: 1.1, secs: 300 }` | `a cutlet on top. 10s more on the work clock, speed +10%. 5 min.` | a `#7a4a1e`, c `#fbf7ea`, b `#e8eaee`, d `#d9a441` |
| `cheese-curry` | Cheese Curry | 900 | `{ steady: true, fishWindow: 1.5, secs: 300 }` | `mild and melted: no wobble, fishing strike window +50%. 5 min.` | a `#8a5a22`, d `#ffd966`, b and c as above |
| `level-6-curry` | Level 6 Curry | 950 | `{ speed: 1.4, scramble: 0.15, secs: 180 }` | `tried it and lost. speed +40% for 3 min. your legs disagree.` | a `#6e2a16`, d `#d8342a`, b and c as above |

(The level 6 is the blog's: post 625, "Tried a level 6 curry at Curry House CoCo with Yashuk and lost.
Badly." Every desc is under the 66-character limit.)

### `src/ItemIcons.js`
A new shape `plate` in `SHAPES` (16 rows of 16; 128 drawn pixels):

```
................
................
................
....oooooooo....
..ooeeeeeeeeoo..
.oebccccaaaabeo.
.oeccccdaaaaaeo.
oebcccddaaaaabeo
oebccccddaaaabeo
.oeccccdaaaaaeo.
.oebccccaaaabeo.
..ooeeeeeeeeoo..
....oooooooo....
................
................
................
```

### `src/utils/Interactions.js`
One new row after the existing venue row (a new line, not an edit of its regex, so #371's row merges cleanly):
`{ kind: 'venue', group: 'shop', pattern: /^coco-in-counter/, footprint: true, room: 'venue' }`, with a
comment naming `tools/generate_coco.py` and #376.

### Generated output (commit with the code)
Run from `gamev2/`, in this order:

```
python3 tools/generate_coco_art.py
python3 tools/make_prefabs.py
python3 tools/generate_osaka.py
python3 tools/generate_coco.py
python3 tools/districts.py
python3 tools/config_to_tiled.py Osaka CocoOsaka1
node tools/play.js lint Osaka CocoOsaka1 KansaiCity
python3 tools/make_worldmap.py --pil
```

Then whatever `check_generators.py` still reports as stale (the Kansai pieces follow Osaka). If an art tool
rewrites PNG bytes of sprites this ticket did not change (#411), `git checkout --` those files.

### Docs
- `docs/shop-and-economy.md`: a row in the bump table (`coco-in-counter*`, bumped from the stools → `curry`,
  COCO ICHIBANYA), the three curries in the eat-in table, and the consumables count 15 → 18.
- `docs/landmarks-and-towns.md`: a short section under Osaka on the pattern of the distillery's (who owns the
  door, the room, the art, the build order).
- `docs/generators-and-checks.md`: the two tools in the generated-rooms and art-tool lists.
- `docs/buildings-and-street-props.md`: the `coco-ichibanya` prefab (solid to the roof, and why).

## Data and interfaces

- `config.json`: new room `rooms.CocoOsaka1` (`interior`, `shopEnabled: false`, `shopMenu: 'curry'`,
  `coco: { host: 'Osaka', doors: [[31, 9]] }`); `rooms.Osaka` gains the building, loses fence cells
  `(30..32, 6)` and gains a hidden door transporter at `(31, 9)` → `CocoOsaka1`; `tilePalette` is appended
  with `coco-ichibanya_0_0` and the seven `coco-in-*` keys (append-only, never reordered); `spriteMetadata`
  and `tileNames` gain the eight sprites.
- `Shop.VENUES.curry`, three catalogue items, icon shape `plate`, one `Interactions.RULES` row. No save-format
  change: eat-in items are never carried.
- No `blog_to_npc.LANDMARKS` row and no district change.

## Tests

New `tools/tests/coco.test.js`, using the shared `tools/tests/interiors.js` with `{ HOST: 'Osaka', KEY:
'CocoOsaka1', MARK: 'coco', SPRITE: 'coco-ichibanya_0_0', DOORS: [[1, 3]], PREFIX: 'coco-in-', BEHIND: 0 }`:

- `doorsOpen`, `reach`, and `plumbing({ generator: 'generate_coco', art: 'generate_coco_art', owned:
  'COCO_PREFIX', table: 'COCO_DOORS', after: 'izakaya-stool_0_0', sprites: 7 })`.
- Site: the sprite is at `(30, 6)` in Osaka; all twelve footprint cells are solid but `(31, 9)`; no fence
  sprite on `(30..32, 6)`; the fence still stands at 29 and 33; on every dated state no NPC stands on
  `(31, 9)` or `(31, 10)`.
- Name: the room's name is `CoCo Ichi · Osaka` and its short form is at most 11 characters. (The helper's
  `named` expects a bare name; assert this directly.)
- Layout (the pattern of `asahikawa.test.js`'s ramen-counter test): every counter cell `(6..13, 3)` has a
  stool on the cell south of it, no counter cell has a free walkable neighbour, each table cell has a stool
  north and south.
- Played in the world model (the helper's `walkThrough` cannot reach a counter that is only reached from a
  stool, so write the walk): enter from `(31, 10)` through the door, walk to a stool, step on, bump north; the
  hit is a shop of kind `curry` and `describe` matches `/opens the COCO ICHIBANYA shop: /`; leave by the mat
  and arrive on `(31, 10)`.
- Art: the eight PNGs have the sizes in the table and use only house-look sheet colours (the palette test the
  izakaya or chikagai kit has).

`tools/tests/shop.test.js`: a curry test beside the ramen ones (three items, `eatIn`, energy 100, every effect
key in `Shop.EFFECT_KINDS`, sold at `curry` and nowhere else, list order katsu, cheese, level 6, title matches
`/^[A-Z ]+$/`, order-and-eat spends the price, restores energy, starts the effect and adds nothing to the
bag), and `consumables().length` 15 → 18. The existing icon tests cover `plate` (over 40 pixels, no two items
alike: the three differ by colour).

Run, from `gamev2/`: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js
check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, and the browser
regression `node tools/browser/regress.js` (`tools/browser/README.md`) at desktop and phone size. Then play
it in a browser at both sizes with real keys and touches: out of Osaka station, east to `(31, 10)`, in, onto
a stool, bump the counter, order a Katsu Curry, see the yen fall, the energy fill and the effect start, stand
up, leave. Look at screenshots of the front by day and night and of the interior, and save them to
`/work/media/`.

## Risks and open questions

- **Town.** Osaka is the ticket's default and is used. The blog's own CoCo visit (post 625, 2025-11-04) was
  in Tokyo; if the owner prefers Tokyo, the change is `HOST`, the stamp and the room key.
- **Other work in Osaka.** #397 (Osaka's fronts) and #398 edit `generate_osaka.py` and regenerate the same
  map data; #374 (Family Mart) and #377 (MOS Burger) also default to Osaka and had no design committed when
  this was written. This design claims cells `(30..32, 6..9)` and the front cell `(31, 10)` only. Whoever
  lands second rebases, re-runs the generators above and re-seeds, rather than merging `config.json` by hand.
  The room is `CocoOsaka1`, so shop numbering (`ShopOsaka<n>`) is unaffected.
- **The fence gap** is the one edit to existing Osaka cells. If a later Osaka moves the station row, the
  stamp and the skip move together; the site test will say so.
- **Sign legibility.** `CoCo壱番屋` at 12px is 60px wide on a 96px half-size front; if the kanji read poorly
  after doubling, use `CoCo` large with `壱番屋` beneath, still in `hl.text`.
- **Distinctness.** `tools/check_distinct.py`'s Kansai line must not get worse; the front is its own sprite,
  so it should not.
- The browser regression has been flaky under Workshop (#408, #410): a failure in a room this ticket does not
  touch is reported, not chased.
