# Dan Takote: the new name, and a store that is too much (#430)

Checked against `origin/master` at `7e68f54a`; paths are under `gamev2/` unless they start with `docs/workshop`.

## Context

The ticket: "rename don quixote and make the interior have the same overwhelming and overstimulating", titled
"Dan Takote". The game's Don Quijote parody is **Don Takote**: three stores (`DonTakoteMarket`, `DonTakoteOsaka`,
`DonTakoteSapporo`) behind every `discount-store` facade. Read here as:

1. **The store is renamed Dan Takote** everywhere a player, or the blog pipeline's placement model, reads it.
2. **Its interior is as overwhelming and overstimulating as the real chain's**, in all three stores.

Today (pictures on the ticket: `before-*.png`) Market's and Osaka's stores are a konbini in gold paint: rows of
`office-*` shelves on a pale floor with aisles two cells wide. Sapporo's (#373) has its own goods, but it is a
tidy supermarket: 119 of its 190 floor cells are free (Market's: 109), every aisle runs wall to wall, three
kinds of shelf repeat, nothing moves. From the door the back wall and its sign are off the top of the screen, so what a shopper
sees is the floor: that is where the noise has to be.

Outcome: all three stores are one loud floor. Aisles one cell wide between goods two rows deep, a spine down
the middle that splits the shop into two wings, six kinds of shelf, racks to the ceiling, sale banners hanging
over every aisle, stickers on the floor, posters over the whole back wall, and red lamps, signs and wagons that
pulse and flicker at every hour. The HUD, the list over the checkout, both signs and the blog spots say Dan
Takote.

## Approach

**The rename is of the name, not of the identifiers.** `Don Takote` becomes `Dan Takote`, `DON TAKOTE`
`DAN TAKOTE`, `ドン・タコーテ` `ダン・タコーテ`. Kept as they are: the room keys `DonTakote<Host>` (a player's
stamp card is saved by room key: `gamev2_shop.stamps.DonTakoteOsaka`), the sprite keys `don-takote-*`
(`tilePalette` is positional and the PNGs are named by key), the file names (`don-takote.test.js`,
`generate_discount_*.py`), "Don Quijote" where a comment or doc names the real chain, and `docs/workshop/*`
(history). One line in `docs/shop-and-economy.md` says the keys keep the old spelling.

**One floor for every store.** `OWN_HOSTS`, `furnish()` and the konbini branch of
`tools/generate_discount_stores.py` go; every store is laid from one text plan on the fixed box (same 27x19
room, wall, sign, mat, `ARRIVE`, boundary and transporters, so no host room is rebuilt). Per store, seeded by
host and door as before, the plan is mirrored or not and the six kinds of shelf are rotated, so the three
shops are not the same picture. All three get `shopMenu: 'discount'`: one chain, one list (#373's five items)
over one checkout. Market and Osaka therefore stop selling the konbini catalogue; each has a 7-Eleven in town.

**Overstimulating with what the engine has.** No tile animation or sound exists, and none is added. What moves
is light: the glow spots of `src/utils/Glows.js` already pulse and flicker, but only where a room's lights are
on (outdoors at night, a `lanternLight` hall at night). A new room flag, `neonLight`, turns them on at every
hour; the store's sprites declare spots in `spriteMetadata` (`glow`), as Karuizawa's shops do. No pulse is
faster than two a second and each halo is a cell or two wide: busy, not a strobe.

**Height without hiding the shopper.** Banners are `Tops` tiles on aisle cells with art only in the upper 28
of 64 rows: a shopper walks under them with their head behind the card, and less than half a body is covered,
so `Occlusion` (which fades art over more than half) leaves them alone. The two-cell-tall racks are solid on
both cells, so nobody is ever behind one.

Nothing here was prototyped. The plan below was checked by a script for what the generator and the lint ask
(every free cell reached from the mat, every fixture with a reachable side, mirrored too): 87 free cells of
190, and only the row inside the door runs wall to wall.

## Changes

### 1. The rename

Replace the three spellings (and `don takote` in test names) in:

- `tools/generate_discount_stores.py`: `NAME, TITLE = 'Dan Takote', 'DAN TAKOTE'`, used by
  `interiors.named(cfg, NAME, ...)` and `shopTitle=TITLE`; the docstring.
- `src/Shop.js`: `VENUES.discount.title: 'DAN TAKOTE'`; the comments (three).
- `tools/extract_city.py`: `SIGN['text'] = 'ダン・タコーテ'` (82 px of ink against 81: it fits the face and stays
  centred) and the docstring. `generate_discount_art.py` reads the facade's lettering as a mask, so the indoor
  sign follows when it is re-run after `extract_city.py`.
- `tools/blog_to_npc.py` `LANDMARKS`: `'the Dan Takote discount store'`; `tools/districts.py` (three
  descriptions); `tools/rehearse_blog.py` (one spot id). The spot keeps its place in each district's sorted
  `spots`.
- Comments: `src/utils/Interactions.js`, `src/utils/NpcStates.js`, `tools/generate_osaka.py`,
  `tools/generate_osaka_art.py`, `tools/generate_office_art.py`, `tools/generate_discount_art.py`,
  `tools/check_generators.py`.
- Tests (strings and names): `test_blog_to_npc.py`, `tests/shop.test.js`, `tests/don-takote.test.js`,
  `tests/hud-phone-layout.test.js`, `tests/osaka.test.js`, `tests/energy.test.js`, `tests/map-data.test.js`,
  `tests/shop-art.test.js`, `tests/house-look.test.js`, `tests/office-art.test.js`.
- Docs: `CLAUDE.md` (index line), `docs/shop-and-economy.md`, `landmarks-and-towns.md`,
  `buildings-and-street-props.md`, `generators-and-checks.md`, `hud-input-touch.md`, `maps-and-rooms.md`,
  `fonts-and-japanese.md`, `blog-pipeline.md`.

Done when, from the repository root, this prints nothing:
`grep -rnE "Don Takote|DON TAKOTE|don takote|ドン・タコーテ" gamev2 --exclude-dir=node_modules`.

### 2. `src/DayNight.js`: `neonLight`

```js
DayNight.gradeFor = (roomCfg, period) => {
    if (!(roomCfg && roomCfg.interior) || roomCfg.daylight) return DayNight.GRADES[period] || null;
    if (roomCfg.neonLight) return DayNight.NEON;
    return roomCfg.lanternLight && period === 'night' ? DayNight.LANTERN_NIGHT : null;
};
/** An interior lit by its own signs ("neonLight": Dan Takote): the same at every hour, its glow spots always on. */
DayNight.NEON = { color: 0xd8d0ec, alpha: 1.0, lights: true };
```

and a sentence in the class comment beside `lanternLight` / `daylight`. `NEON.color` is a start value: the
grade multiplies, so it dims the room a little to let additive halos read on the pale floor. Tune it by eye in
the browser (`0xffffff` is no dimming); the goods must stay loud.

### 3. `tools/generate_discount_art.py`: ten new sprites and the glow spots

Drawn with `house_look` only, at half size and doubled, as the #373 pieces are; keys get `_0_0`.

| key | px | layer | what |
|---|---|---|---|
| `don-takote-goods-beauty` / `-drinks` / `-party` | 64x64 | Collidables | three more `STOCK` rows for `goods()` (start: pink 2 + green 3, blue 4 + orange 2, purple 4 + gold 3). Give `goods()` a top per kind so the six do not share the three cartons: POP cards on sticks, bottle necks, a heap of masks |
| `don-takote-goods-tower` | 64x128 | Collidables, solid 1x2 | a rack from floor to ceiling: five or six shelves of mixed packs, cartons jammed in at the top, a price card half way up |
| `don-takote-poster-geki` / `-tokka` | 128x128 | Other, `depthBias: 1` | wall posters two panels tall, built like the ad pool's boards: `激安` in red on gold with a starburst; `大特価` in cream on red over `¥99` |
| `don-takote-banner-sale` / `-yasui` | 128x64 | Tops | a card hung on two strings from the top edge: `SALE` on red; `安い!` on gold. **No opaque pixel at y >= 28** |
| `don-takote-sticker` | 64x64 | Over Floor | a floor sticker: a yellow and ink hazard-striped ring round a red `安`, worn at one edge. Flat: no outline, transparent round it |
| `don-takote-beacon` | 64x64 | Collidables | a red patrol lamp on a steel stand, a `SALE` placard under it |

- They join `ART`; the posters join `ON_WALL`. No real branding and no `驚安`.
- Recipe (`docs/generators-and-checks.md`, House look): sheet colours only, alpha 0 or 255, an ink outline on
  every object, 8 to 16 colours for one or two cells and up to 24 for a poster, no colour over half a sprite.
  Look at them on a contact sheet beside the existing pieces
  (`python3 tools/house_look.py --sheet /tmp/don.png assets/sprites/don-takote-*.png`).
- `GLOW`, written to `spriteMetadata[key]['glow']` in `main()` as `generate_karuizawa_art.py` does. Start
  values (cells from the sprite's top left; tune in the browser, keep every `period >= 500`):

  ```python
  PINK, CYAN, YELLOW, COOL, LAMP = 0xff5fa8, 0x4fe0e8, 0xffd24a, 0xbfd4ff, 0xff3020   # Glows.js names; LAMP is new
  GLOW = {
      'don-takote-sign': [{'x': x, 'y': 0.5, 'r': 1.2, 'ry': 0.6, 'color': YELLOW, 'a': 0.6, 'pulse': {'period': p, 'depth': 0.6}}
                          for x, p in ((1.2, 900), (2.5, 1100), (3.8, 1300))],
      'don-takote-poster-geki': [{'x': 1.0, 'y': 1.0, 'r': 1.1, 'color': PINK, 'a': 0.7, 'flicker': True}],
      'don-takote-poster-tokka': [{'x': 1.0, 'y': 1.0, 'r': 1.1, 'color': CYAN, 'a': 0.7, 'pulse': {'period': 700, 'depth': 0.7}}],
      'don-takote-beacon': [{'x': 0.5, 'y': 0.3, 'r': 1.2, 'color': LAMP, 'a': 0.9, 'pulse': {'period': 600, 'depth': 0.9}}],
      'don-takote-wagon': [{'x': 1.0, 'y': 0.55, 'r': 0.9, 'ry': 0.5, 'color': YELLOW, 'a': 0.5, 'pulse': {'period': 1500, 'depth': 0.5}}],
      'don-takote-till': [{'x': 0.4, 'y': 0.2, 'r': 0.5, 'color': COOL, 'a': 0.5}],
  }
  ```
  That is 18 halos a store. The existing pieces are not redrawn (the sign changes only through the facade).
- Docstring: the new pieces, and that the floor is every store's.

### 4. `tools/generate_discount_stores.py`: one plan

Delete `OWN_HOSTS`, `furnish()`, `SHELVES`, `PLANTS`, `build_own()` and the `office-*` keys of `KEYS` except
`office-void-autotile_center`; add the ten keys. `main()` is not edited (`houses.test.js` reads its first
lines). `build_interior(store)` becomes `build_own()`'s body with these differences:

```python
KINDS = 'shtbdp'      # gondolas: snacks, home, toys, beauty, drinks, party
# the floor, fy 0 (against the back wall) to fy 9 (the row inside the door). A letter is a piece's first cell,
# `>` the second cell of a two-cell one, `|` the foot of a tower, `.` free. Goods are two rows deep, the
# aisles one cell wide, and column 9 is a spine from the wall to the front aisle: two wings, joined in front
PLAN = [
    'shbP>tdpsGhP>btdpsh',      # P> pallet   W> wagon   T> checkout
    '.........|.........',      # G| tower    L beacon   B baskets
    'sbW>t.ssP>phhd.W>bt',
    'dsshh.dpsGtbbs.shhp',
    '.........|.........',
    'pb.ddsthP>bthhsd.td',
    'ts.hW>sdtbssW>pb.dp',
    '.....L.......L.....',
    '.T>.W>.B...B.W>.P>.',
    '.................P>',
]
# what hangs over the free cells and lies on them: A> Y> the two banners (Tops), * a sticker (Over Floor)
OVER = [
    '...................',
    '.A>...Y>..A>...Y>..',
    '.....*........*....',
    '...................',
    'Y>.*..A>...Y>.*..A>',
    '..*.............*..',
    '...................',
    'A>.*..Y>.A>.*..Y>..',
    '...*.....*.....*...',
    '....*....*....*....',
]
# the back wall either side of the sign (fx 7-11): (fx, row under Y0, key). Posters are 2x2, cards 1x1
WALL = [(0, 0, 'geki'), (2, 1, 'pop-yen'), (3, 0, 'tokka'), (5, 0, 'geki'),
        (12, 0, 'tokka'), (14, 0, 'geki'), (16, 1, 'pop-sale'), (17, 0, 'tokka')]   # 'don-takote-poster-<name>' / 'don-takote-<name>'


def mirrored(rows):
    """A plan seen in a mirror: each row reversed, a two-cell piece still led by its letter."""
    return [re.sub(r'>(.)', r'\1>', row[::-1]) for row in rows]
```

- `rng = random.Random(interiors.seed_of(f"don:{store['host']}:{store['door']}"))` (the old seed);
  `flip = rng.random() < 0.5`; `turn = rng.randrange(len(KINDS))`. The plan is
  `[row.translate(str.maketrans(KINDS, KINDS[turn:] + KINDS[:turn])) for row in (mirrored(PLAN) if flip else PLAN)]`,
  `OVER` is mirrored with it, and a wall piece `w` cells wide goes to `fx` or, flipped, `19 - fx - w`.
- Assert the shapes (10 rows of 19, both grids), that every `>` and `|` follows its letter, and that every
  mark of `OVER` is on a `.` of the plan. `Interior.room()` already asserts every free cell is reached.
- Solid pieces: `it.prop(key, fx, fy, *rg.sprite_cells(key))` (the tower's are 1x2). Banners:
  `it.put('Tops', fx, fy, key)`. Stickers: `it.put('Over Floor', fx, fy, key)`. Wall pieces:
  `it.b.put('Other', LEFT + fx, Y0 + row, key)`; the sign stays at `(MID - 2, Y0)`.
- `return it.room(store['name'], shopTitle=TITLE, shopMenu='discount', neonLight=True)`.
- Docstring: one floor for every host, what is seeded, `neonLight`. `tools/interiors.py`: `neonLight` in
  `room()`'s list of flags.

### 5. `src/utils/Interactions.js`

One rule after the pallet's (the tower is `stacked-goods` through `^don-takote-goods`; banners, stickers and
posters match nothing):

```js
{ kind: 'patrol-lamp', group: 'flavour', pattern: /^don-takote-beacon/, footprint: true, say: 'a red lamp going round over a sign that says SALE. the store jingle starts again. it never stopped' },
```

### 6. Regenerated, not hand-edited (from `gamev2/`, in this order)

```bash
python3 tools/extract_city.py                 # the facade's sign
python3 tools/generate_discount_art.py        # the indoor sign from it, the new sprites, the glow lists
python3 tools/generate_discount_stores.py     # the three rooms
python3 tools/districts.py                    # config `districts`: the renamed spot and descriptions
python3 tools/config_to_tiled.py DonTakoteMarket DonTakoteOsaka DonTakoteSapporo
node tools/play.js lint DonTakoteMarket DonTakoteOsaka DonTakoteSapporo
node tools/play.js render DonTakoteOsaka /tmp/don.png      # look at it; the other two as well
python3 tools/make_worldmap.py --pil          # the facade is on the map: commit assets/map if it changed
```

`git diff --stat` then shows `config.json`, the three `tiled/dontakote*.tmj`, `discount-store_0_0.png`,
`don-takote-sign_0_0.png`, ten new PNGs and perhaps `assets/map`; no host room, no other `.tmj`.
`office-boxes-*`, `office-cabinet`, `office-freezer`, `office-plant-b` and `office-floor-autotile_center` are
placed nowhere afterwards: they stay in the palette and in `generate_office_art.py` (say "unplaced" in its
docstring).

### 7. Docs

`docs/shop-and-economy.md` (bump table: the `office-*` rows lose "Market's and Osaka's Don Takote", the
checkout row is every store's; the Dan Takote bullet: one floor, the pieces, `neonLight`, the keys keep the old
spelling), `landmarks-and-towns.md` (Hokkaido: no store keeps `office-*` furniture),
`buildings-and-street-props.md` (glow spots: `neonLight` and the store's `glow` lists),
`generators-and-checks.md` (`neonLight` beside `lanternLight` / `daylight`; the sales floor's sprites and test),
`maps-and-rooms.md` if it lists room flags.

## Data and interfaces

- Room flag `neonLight: true` (new): `DayNight.gradeFor` returns `DayNight.NEON` at every period.
- `DonTakoteMarket` / `Osaka` / `Sapporo`: `name` `Dan Takote · <host>`, `shopTitle` `DAN TAKOTE`, `shopMenu`
  `discount`, `neonLight`; boundary, transporters, size and keys unchanged. Market and Osaka gain `shopMenu`
  and lose every `office-*` tile but the void.
- `Shop.VENUES.discount.title` `DAN TAKOTE`. Items, prices and the save blob are unchanged; stamps keep their
  room keys.
- Ten sprite keys appended to `tilePalette`, with `spriteMetadata` and `tileNames`; `glow` lists on six keys.
- Interaction kind `patrol-lamp` (flavour).
- Blog spot `the Dan Takote discount store` in `config.districts` of Market, Osaka and Sapporo.

## Tests

`tools/tests/don-takote.test.js` (rewrite its header and these cases; keep the list and purchase cases with
the new title):

- **every store** (`DonTakoteMarket`, `Osaka`, `Sapporo`): `[shopMenu, shopTitle, interior, neonLight,
  shopEnabled]` is `['discount', 'DAN TAKOTE', true, true, undefined]`; the name starts `Dan Takote · `; the
  boundary `[[4,4],[23,4],[23,14],[15,14],[15,15],[12,15],[12,14],[4,14]]`; three transporters at (12..14, 14)
  to its host; no `office-*` key but `office-void-autotile_center`; one till, 6 wagons, 6 pallets, 2 towers,
  2 beacons, 12 banners on `Tops`, 14 stickers on `Over Floor`, 6 posters; at least 60 gondola cells and all
  six kinds; **at most 90 of the 190 floor cells have no collider**; every banner and sticker cell has none.
- **the bump**, in each store: the till is a shop of kind `discount`; the six goods and the tower are
  `stacked-goods`, the beacon `patrol-lamp`, each `say` 100 characters or fewer; baskets, floor, banners,
  sticker and posters match nothing. Drop the `office-counter2` in `DonTakoteOsaka` assertion.
- **the art**: add the ten keys to `SPRITES` with their sizes; posters have `depthBias: 1` and 8 to 24
  colours; the sticker 3 to 8 colours and no ink requirement; a banner has no opaque pixel at `y >= 28`; the
  rest as the #373 objects.
- **the lights** (load `DayNight.js` and `utils/Glows.js` as `views.test.js` and `glows-trams.test.js` do):
  `gradeFor({ interior: true, neonLight: true }, p)` is `DayNight.NEON` with `lights` for all four periods;
  `daylight` still wins and a room that is not an interior ignores the flag; summing
  `Glows.spotsFor(key, meta[key])` over a store's placed tiles gives at least 12 halos, at least 8 of them
  `Glows.animated`, none with a `pulse.period` under 500.

Existing tests to edit: `shop.test.js` (#136: `DAN TAKOTE`), `energy.test.js` (the last purchase at
`DonTakoteOsaka` is of kind `discount`), `map-data.test.js` (#152: Market's and Osaka's 132 shelves and
counters are gone, so `fixtures > 150` becomes `> 100`; say why in its comment), `test_blog_to_npc.py`,
`hud-phone-layout.test.js`, `osaka.test.js` (strings). `glows-trams.test.js` checks the new `glow` lists
unedited; `shop-art.test.js` holds the sign to its size and colours unedited.

Run, from `gamev2/`: while working `node tools/test_game.js takote shop glows map-data energy stale hud views
house-look osaka`; before committing, once each: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`python3 tools/rehearse_blog.py`, `node tools/browser/regress.js` (no assertion should need a change).

Played in the browser (`node tools/browser/serve.js start`, then `stop`), at 1280x800, 844x390 and 390x844
with `?touch=1`, screenshots to `/work/media/`: in through each town's door; walk both wings to the back
aisle; bump a gondola, a tower, a wagon, a beacon and the checkout; buy a Dagashi and see the stamp; the HUD
and the list say Dan Takote; the street sign reads `ダン・タコーテ`; two screenshots half a second apart differ
in the halos; the player is never faded out under a banner; no console errors.

## Risks and open questions

- **The reading of the ticket.** The body's sentence stops short. "The same overwhelming and overstimulating"
  is read as "as the real Don Quijote", for all three stores, not as "copy Sapporo's floor to the other two"
  (the sizing comment's reading): Sapporo's floor is neither. If the owner meant only the port, sections 2, 3
  and 5 shrink to nothing and `PLAN` is #373's `OWN_FLOOR`.
- **The name** is taken from the title. Another spelling is a change to `NAME`, `SIGN['text']`, the venue
  title and the strings listed in section 1.
- **Market and Osaka sell the short list** instead of the konbini catalogue. Chosen because the new floor has
  no drink or snack shelves and one chain should have one list. Widening `VENUES.discount.sells` is one line
  if the owner wants more on it.
- **Unverified by eye**: the halos over a lit floor (`NEON.color`, strengths), the banners over a walking
  player, and whether the art reads as loud rather than muddy. The implementer tunes the numbers and the
  drawing; the plan's counts, the keys, sizes and layers are fixed by the tests.
- **A warren, on purpose**: the checkout is eight steps from the door and the far back corner twenty-three. If
  playing it is a chore, widen by removing goods from `PLAN`, keeping the free share at or under 90.
- **The blog pipeline** offers spot labels at run time, so the renamed spot needs no change in `www-jp`; a
  prompt there that quotes the old label would be stale. Not visible from this repository.
- **The sign from the door** is still off the top of the screen until a few steps in (as in #373); the wall's
  posters are for the back aisle. Not changed.
- Rooms touched: `DonTakoteMarket`, `DonTakoteOsaka`, `DonTakoteSapporo` (config and `.tmj`); `config.districts`.
  The facade sprite changes in Market, Osaka and Sapporo, their room data does not.
