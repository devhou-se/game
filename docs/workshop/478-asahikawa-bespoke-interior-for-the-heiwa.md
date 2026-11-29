# 478: Asahikawa's Heiwa-dori bookshop gets a floor of its own

Commit the implementation as `gamev2: ... (#478)`. Paths are under `gamev2/`; commands run from `gamev2/`.
Line numbers are at `663e8ade`. Read from the code; one in-memory call of `find_houses` (nothing written)
confirmed the door opens and how the rooms are numbered. Nothing was prototyped and no art is drawn yet.

Rooms touched: **`Asahikawa`** (one door cell: its collider comes off and a transporter is added; no tile
moves) and **`ShopAsahikawa1..5`** (the bookshop is new; the other four keep their content under a new key).

## Context

`heiwa-shop-books` (3x3 at (15,7) on Heiwa-dori, door cell (17,9); `/work/media/478-design-before-heiwa-dori.png`)
is the one Heiwa-dori front you cannot enter: `tools/shopfronts.py` `FRONTS` says
`shut='no interior yet: nothing in the catalogue is a book (#458)'`. The front is a slate-tiled second-hand
bookshop with a teal awning, a book cart and an OPEN card on its door.

Wanted: the door opens into a bespoke shop floor in the house look (shelves of books along the wall, a reading
table, a till counter), and the audit, lint and the other checks pass. Asahikawa's layout, placement and
station do not change (`devhouse.world` holds no interior, so it is not touched).

## Approach

1. **It sells, and what it sells is item data only.** A new venue `books` (titled `USED BOOKS`) and three books
   in `Shop.DEFAULT_ITEMS` with `category: 'gear'`, `permanent: true` and no `effect`: the fishing rod's kind of
   item. Bought once each ("you already have one"), kept, and "used" from Items they say their line
   (`Shop.use`'s existing `permanent` branch). They are not consumables, so Taste Tester, the energy meter and
   the effect slots are untouched. One new icon shape, `book`. A consumable book was rejected: it would be
   "eaten" with the gulp animation and would raise Taste Tester's total. A browsing room was rejected: a till
   that sells nothing reads as broken. **Say in the commit: the floor sells three books as keepsakes, item data
   only.**
2. **A `SHOP_LAYOUTS` row, `BOOKS`, built by `build_shop`** (the OMIYAGE / CRAB pattern: `ground`, `back`,
   `kit`), under the layout key `books`. No builder of its own: it keeps the 7x5 floor, the one-row wall, the
   door column and the arrival cell every shop floor has, so the phone camera behaves as in the crab shop (#481
   is about two-row walls). One small extension: `back` may be a function of the column, so the wall can
   alternate two tiles.
3. **The back wall is the shelves.** The wall tile itself is a bookcase from cornice to skirting (two bays,
   alternating), so the row in front of it stays free to browse along, and a bump on it says a line. Two
   free-standing stacks, the reading table with a stool at it (the Izakaya's stool, already a seat), the till
   counter and a box of 100-yen paperbacks stand on a sage carpet that echoes the front's awning.
4. **Seven new sprites** in `tools/generate_house_art.py`, prefix `bookshop-in-`, drawn with `house_look` in
   ramp and timber tones, ink outline (as the crab shop's).
5. **The rooms renumber**, because shop rooms are numbered in door order per town and the bookshop's door is
   the westernmost on row 9: bookshop `ShopAsahikawa1`, sake 2, bakery 3, woodcraft 4, ramen 5. This is the
   generator's rule (konbinis and discount stores renumber the same way); tests, docs and one line of
   `regress.js` follow.

## Changes

### `tools/roomgen.py`

`SHOP_DOORS` (L72) gains `'heiwa-shop-books_0_0': [(2, 2)]` (the prefab's door point; `shopfronts.door_sprites`
asserts the two agree). Name the bookshop in the comment above it.

### `tools/shopfronts.py`

`'heiwa-shop-books': dict(interior='books'),` replaces the `shut=` row.

### `tools/generate_houses.py`

- After `CRAB`:

```python
# Heiwa-dori's second-hand bookshop in Asahikawa (issue #478): the back wall is the shelves, cornice to skirting,
# two bays alternating; two free-standing stacks, the reading table with a stool at it, the till counter and a
# box of 100-yen paperbacks, on a carpet
BOOKS = dict(wall='wwwwwww',
             floor=['.......',
                    'Aa..Rr.',
                    '....T..',
                    '.Kk..Aa',
                    'X......'],
             door=3, ground=lambda c, r: 'bookshop-in-floor_0_0', back=lambda c: f"bookshop-in-wall-{'ab'[c % 2]}_0_0",
             kit={'A': ('bookshop-in-shelf_0_0', 2), 'R': ('bookshop-in-table_0_0', 2), 'K': ('bookshop-in-counter_0_0', 2),
                  'X': ('bookshop-in-pile_0_0', 1), 'T': ('izakaya-stool_0_0', 1)})
```

  The stool is in the layout's own `kit` (checked before the generic `T`), so the row does not depend on what
  `build_shop` does with a bare `T`.
- `SHOP_LAYOUTS` gains `'books': BOOKS`.
- `SHOP_TYPES` gains, under the Asahikawa comment,
  `'heiwa-shop-books': ('Bookshop', 'books', 'office-shelf-snacks_0_0'),    # its layout has no S`.
- `SHOP_FLAVOUR` gains `'bookshop-in-counter', 'bookshop-in-table', 'bookshop-in-shelf'` (each is held to a
  cell in front; the table's left half has the stool, which `check_interior` already allows).
- `build_shop` (L425): `back = layout.get('back', 'office-wall-white_0_0')`, and the wall piece is
  `back(c) if callable(back) else back`. Say so in the layout legend (L207-209).
- Module docstring (L62-89): the bookshop among the fronts, `BOOKS` among the layouts.

In room cells (floor origin (6,5)) this builds: wall `bookshop-in-wall-a/b` alternating on (6..12, 4); stacks
at (6,6) and (11,8); table at (10,6); stool (10,7); counter (7,8); pile (6,9); the mat on (9,10); arrival
(9,9). Every free cell is reached from the mat; the counter is served from (7,9) and (8,9).

### `tools/generate_house_art.py`

A new section after the crab shop's, `# ---- the bookshop of Heiwa-dori, Asahikawa (issue #478) ----`, seven
`SPRITES` rows appended, and the docstring's list. Recipe: `docs/generators-and-checks.md` "House look".
`hl.canvas` at 32px a cell, `hl.fill` / `lit` / `dot` / `glass` / `hl.pixmap` / `hl.text`; only `hl.RAMPS`
tones, the six `TIMBER` tones (W0..W5) and ink (none is a `SWAP` key); `hl.outline(im)` (ink) on the four
that stand; nothing lit yellow; no colour over half a sprite; at most 16 colours on a 1x1 and 24 on a 2x1.
Books are one helper, `spines(im, x0, x1, foot, row)`: spines 2-3px wide and 5-8px tall standing on `foot`,
colour and height from index arithmetic (no `random`), from six tones (red 1, blue 2, green 2, gold 2,
cream 2, purple 3), a lighter cap on some, a gap or a leaning book at fixed places, W0 behind them.

| Key (label) | Cells | What |
|---|---|---|
| `bookshop-in-floor_0_0` | 1x1, fills its cell | sage carpet: a small weave of green 2 and green 3, thread shadows of green 1, worn flecks of green 4; tiles on all four sides |
| `bookshop-in-wall-a_0_0`, `-b_0_0` (`bookshop-in-wall`) | 1x1, fills its cell, tiles sideways | timber cornice (rows 0-3), an upright on the left seam, three shelves of spines on timber boards, a skirting (rows 28-31). `a`: novels, one leaning, one gap. `b`: runs of same-coloured volumes, a flat pile of three on the middle shelf, tall wide spines below. One builder, `bookshop_wall(which)`, as `karaoke_floor(which)` |
| `bookshop-in-shelf_0_0` | 2x1, stands | a free-standing stack from the front: a lit top board, sides and a centre upright, two shelves of taller spines, a base, a cream genre card |
| `bookshop-in-table_0_0` | 2x1, stands | the reading table: a timber top and apron on legs; on it a pile of three books, an open book (cream pages, lines of text), a desk lamp with a green shade, unlit |
| `bookshop-in-counter_0_0` | 2x1, stands | the till counter: timber top, panelled front with a cream card reading `本` (`hl.text`, as the crab counter's `蟹`); on it books waiting to be priced, a brass bell, the old till of `omiyage_counter` (steel, dark glass, keys) on the right |
| `bookshop-in-pile_0_0` | 1x1, stands | a carton of paperbacks, spines up, a price card on its front, beside a stack of five books lying flat |

Look at each on the rendered room (`node tools/play.js render ShopAsahikawa1 out.png`) and on a
`house_look.py --sheet` beside the pack, and redraw until it reads; the tests hold the recipe, not the taste.

### `src/Shop.js`, `src/ItemIcons.js`

- `Shop.VENUES`, after `lounge` or beside the other shop floors, with a comment (issue, `shopMenu` of a
  `Shop<Town><n>` room, kept not consumed, no stamp, buys no fish):
  `books: { title: 'USED BOOKS', sells: i => i.where === 'books' },`
- `Shop.DEFAULT_ITEMS`, a block before `// --- gear ---`:

| id | name | price | icon colours (a cover, b its shade, c pages, d title band) | desc |
|---|---|---|---|---|
| `used-paperback` | Used Paperback | 300 | `#c8503c` `#8f3526` `#f3e9c8` `#f1dfb0` | `a detective novel. a train ticket marks page 112.` |
| `road-atlas` | Road Atlas | 650 | `#3f6f9c` `#2a4a70` `#f3e9c8` `#e2b23a` | `every road in hokkaido. half of them are shut until april.` |
| `manga-volume` | Manga Vol. 1 | 420 | `#e9b44c` `#b5802c` `#f3e9c8` `#c8323c` | `volume one of forty-two. the shop has no volume two.` |

  Each: `where: 'books', category: 'gear', permanent: true, icon: { shape: 'book', colors: {...} }`; no
  `energy`, no `effect`.
- `ItemIcons.SHAPES.book` (16 rows of 16, characters `.oweakbcd`); a starting point, adjust by eye:

```
................
................
...ooooooooo....
..oaaaaaaaaao...
..oaaaaaaaaaoo..
..oaaddddaaaoco.
..oaaddddaaaoco.
..oaaaaaaaaaoco.
..oaaaaaaaaaoco.
..oaaaaaaaaaoco.
..oaabbbbaaaoco.
..oaaaaaaaaaoco.
..obbbbbbbbboco.
..oooooooooooo..
................
................
```

### `src/utils/Interactions.js`

- The venue rule at L31 becomes `/^(omiyage|drugstore|bookshop)-in-counter/`.
- Four flavour rules after the crab shop's (`footprint: true`, lines of at most 100 characters):

| kind | pattern | say |
|---|---|---|
| `book-wall` | `/^bookshop-in-wall/` | `paperbacks to the ceiling, two rows deep. the one you want is in the back row` |
| `book-stack` | `/^bookshop-in-shelf/` | `travel, cooking, railway timetables from 1987. filed by a system only the owner knows` |
| `reading-table` | `/^bookshop-in-table/` | `somebody left a novel open at the last page. you do not look. you look` |
| `book-box` | `/^bookshop-in-pile/` | `the hundred-yen box. every book in it was somebody's favourite once` |

No `Seats.js` change: `izakaya-stool` is a seat, and up from it bumps the table (the ramen counter's path).

### Regenerate

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Asahikawa
python3 tools/config_to_tiled.py ShopAsahikawa1 ShopAsahikawa2 ShopAsahikawa3 ShopAsahikawa4 ShopAsahikawa5 Asahikawa
node tools/play.js lint Asahikawa ShopAsahikawa1 ShopAsahikawa2 ShopAsahikawa3 ShopAsahikawa4 ShopAsahikawa5
```

Commit the seven PNGs, `config.json` and `tiled/shopasahikawa1..5.tmj` + `tiled/asahikawa.tmj`. Nothing
outdoors changes to the eye, so the world map should not need a rebuild; if `check_generators.py` says it is
stale, `python3 tools/make_worldmap.py --pil`.

### Comments, docs, the regression

- `tools/generate_asahikawa.py`: docstring L29-31 and the comment at L103 (the bookshop is opened by
  `generate_houses.py`; only the two ramen fronts stay sealed). Its output does not change.
- `tools/browser/regress.js` L1878: `ShopAsahikawa4` -> `ShopAsahikawa5`.
- `docs/landmarks-and-towns.md`: the Asahikawa bullets (L857-863: the bookshop is `ShopAsahikawa1`, sake,
  bakery and woodcraft `ShopAsahikawa2..4`, the ramen shop `ShopAsahikawa5`) and "Shop floors" (L1217-1219 the
  same; `BOOKS` among the layouts with its seven sprites and `back` as a function; `books` in the `shopMenu`
  list).
- `docs/shop-and-economy.md`: the shop-floor counter row (`bookshop-in-counter`, `"books"`: USED BOOKS), the
  ramen row (`ShopAsahikawa5`), `books` among the `where` ids (L130), and that the three books are `permanent`
  keepsakes with no effect.

## Data and interfaces

- `config.json`: `tilePalette` gains the seven keys (appended by the generator); `spriteMetadata` and
  `tileNames` gain them; `rooms.ShopAsahikawa1` is the bookshop (`name: "Bookshop · Asahikawa"`,
  `shopMenu: "books"`, `shop: {host: "Asahikawa", door: [17, 9], type: "books"}`), `ShopAsahikawa2..5` are the
  old 1..4; `rooms.Asahikawa`: no collider on `17,9`, a hidden transporter there to `ShopAsahikawa1` (9,9),
  appended after the others, whose targets are renumbered in place.
- Save data: three new item ids (`used-paperback`, `road-atlas`, `manga-volume`). No migration.
- New layout key and venue id `books`; `SHOP_LAYOUTS` rows may give `back` as `key_of(c)`.

## Tests

New `tools/tests/bookshop.test.js` (modelled on `crab-shop.test.js` and `sapporo-shops.test.js`):

1. **The list**: `VENUES.books.title === 'USED BOOKS'`; it sells exactly the three ids, in order; each is
   `gear`, `permanent`, no `effect`, no `energy`, `icon.shape === 'book'`, `desc.length <= 66`; no other venue
   sells one; `shop.consumables()` holds none of them.
2. **Buying and reading** (`shopWith`): bought for its price, in the bag, saved, no stamp; a second purchase
   toasts `you already have one` and costs nothing; `shop.use('used-paperback')` toasts
   `Used Paperback: <desc>`, the book is still owned, no effect slot is set.
3. **The room**: `ShopAsahikawa1`'s name, flags, marker, the shop floors' boundary and exit
   (`[[9, 10, 'Asahikawa', 17, 10, true]]`); wall keys alternating a/b on y=4; the six pieces at the cells
   above and 13 `Collidables` in all; `Other` and `Tops` empty; `bookshop-in-floor_0_0` on the 35 cells and
   (9,10); the mat; no `office-` key but the void. `Interactions.match`: the counter opens `books`; both wall
   tiles, the stack, the table and the pile each say a line of at most 100 characters. In `Asahikawa`: a
   transporter on (17,9) to `ShopAsahikawa1`, no collider there.
4. **The art**: per sprite its size (64px a cell), `spriteMetadata`, `tileNames`, alpha 0 or 255,
   pixel-doubled, every colour a `house_look.RAMPS` tone, a `TIMBER` tone (read from the source) or `0a1627`,
   colour counts (floor and walls 4-16, the pile 8-16, the 2x1s 8-24), no colour over half; the floor and the
   walls fill their cell; the four that stand have an ink silhouette.

Edit:

- `tools/tests/asahikawa.test.js` L56-88: the title; `shops` becomes the five rooms (`ShopAsahikawa1:
  [17, 9, 'Bookshop · Asahikawa', 'books']`, then the old four as 2..5); the "bookshop has no door" lines
  become: (15,9) and (16,9) solid with no door. L233: `ShopAsahikawa5`.
- `tools/tests/houses.test.js`: L316 and L329 (the shops' targets: existing doors keep their place with the new
  numbers, `ShopAsahikawa1` is last; assert what the generator writes); L423-450: `own` gains
  `['heiwa-shop-books_0_0', 2, 2, 'ShopAsahikawa1']` and the others renumber, the bookshop leaves the sealed
  list, 11 transporters; the title.
- Any other test the full run shows pinning these (fix the pin, never loosen it).

Run while working: `node tools/test_game.js bookshop asahikawa houses shopfronts shop`. Once before
committing: `node tools/test_game.js`; `python3 tools/test_blog_to_npc.py`; `node tools/play.js check`;
`python3 tools/check_generators.py` (includes `shopfronts`); `python3 tools/sync_cities.py --check`; the lint
line above; `node tools/browser/regress.js` (see `tools/browser/README.md`, "A slow machine").

In a browser (`node tools/browser/serve.js start`, a script on `./browser` as `regress.js`; stop the server
after), with real keys on desktop and the d-pad on a portrait and a landscape phone (`?touch=1`), screenshots
to `/work/media/` and looked at: walk up Heiwa-dori into the door at (17,9); the whole wall of books is in
view at each size; bump the wall, a stack, the pile (their lines); get on the stool and press up (the table's
line); bump the counter from below (USED BOOKS opens, buy a book, buy it again, read it from Items); leave by
the mat and arrive on (17,10). Then the sake shop next door, to see it is still the sake shop.

## Risks and open questions

- **Renumbered rooms.** `ShopAsahikawa1..4` become `2..5`. Nothing in `src/` names them and they hold no NPCs
  or stamps; an old save's painted-tile record (`gamev2_painted_tiles`, keyed by room) shifts one shop along,
  which is cosmetic. Avoiding it would mean changing how every town's interiors are numbered: out of scope.
- **Other tickets in flight touch the same data.** #497 (ramen floors) changes `generate_houses.py` and
  rebuilds the ramen room, which is `ShopAsahikawa5` after this; #494 and #444-#447 change Asahikawa itself.
  Map data is serial: whichever lands second re-runs the generators and `config_to_tiled.py` instead of merging
  `config.json`, and if the front has moved, the door cells in the tests follow it.
- **The art is specified, not drawn.** The colour budget is tight on the wall tile (five timber tones plus the
  spines); drop a spine tone before breaking the 16.
- **The carpet is darker than the other shop floors.** If the player or the timber reads badly on it, lighten
  it one tone within the green ramp; do not fall back to another shop's floor.
- No open question for the owner: the ticket leaves sale or browsing to the implementation, and this design
  takes sale (keepsakes).
