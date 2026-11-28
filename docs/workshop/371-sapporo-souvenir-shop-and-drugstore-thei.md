# 371: Sapporo's souvenir shop and drugstore get their own floors and lists

Commit the implementation as `gamev2: ... (#371)`. Paths below are under `gamev2/`.
Rooms touched: **`ShopSapporo1`** and **`ShopSapporo3`** only. `ShopSapporo2` (#370) and `ShopSapporo4`
(#372) must come out of the generator byte for byte as they are.

## Context

Both shops are the one generic shop floor of `tools/generate_houses.py` (`SHOP`): a white office wall with
two posters, four shelves, an office desk with a till, two plants. Only the shelf sprite differs.
(`/work/media/371-design-souvenir-today-and-blockout.png`, `371-design-drugstore-today-and-blockout.png`,
left halves.)

| Room | Today |
|---|---|
| `ShopSapporo1`, "Souvenirs · Sapporo" | `shopMenu: souvenirs` = `Shop.VENUES.souvenirs`, titled OMIYAGE: Melon Pan, Ramune, Green Tea. None is a Hokkaido thing. The same list is `ShopAsahikawa3`'s (woodcraft) and `ShopKaruizawa2`'s (jam), pinned by `karuizawa.test.js`. |
| `ShopSapporo3`, "Drugstore · Sapporo" | `shopMenu: drugstore`: Zone Energy, Green Tea, Canned Coffee. |

Wanted: each shop reads as what its front says (`371-design-storefronts.png`: a timber OMIYAGE board, pink
plaster and gift boxes; a gold クスリ sign with green crosses, bottles, pink sale cards and wire baskets),
and sells its own stock. Door, `shop` marker's host and door, room size, `shopEnabled: false` stay.

## Approach

1. **A shop layout can bring its own floor, wall and furniture.** `SHOP_LAYOUTS` rows gain three optional
   keys (`ground`, `back`, `kit`); `build_shop` reads them and falls back to today's values, so `SHOP` and
   `RAMEN` build exactly what they build now. Two new rows, `OMIYAGE` and `DRUGSTORE`.
2. **Twelve new sprites** in `tools/generate_house_art.py`, drawn in sheet colours. Floors are reused:
   `home-wood-floor_0_0` (boards) for the souvenir shop, the konbini's pale chequer for the drugstore.
3. **The souvenir shop gets its own venue, `omiyage`**, selling three new Hokkaido sweets. `souvenirs`
   is left alone, because two other towns' shops use it. Melon pan, ramune and green tea are not Hokkaido
   picks, so none is kept.
4. **The drugstore keeps its three and adds one drink**, Ukon Tonic.
5. The new counters open the venue through the one bump table; six other pieces say a line.

Checked on a scratch copy with placeholder sprites: the generator's own asserts pass, only the two rooms
change in `config.json`, `play.js lint` is clean on both, the counters open the right lists from the text
client, `check_generators.py`, `sync_cities.py --check` and `play.js check` pass (no world-map rebuild
needed), and the unit tests fail only where Tests below says to edit them. The real art is not drawn yet.

## Changes

### `tools/generate_houses.py`

Next to `RAMEN`:

```python
OMIYAGE = dict(wall='wwNnnww',
               floor=['Rr...Rr',
                      '.......',
                      '.Kk.XY.',
                      '.......',
                      'Y.....X'],
               door=3, ground=lambda c, r: 'home-wood-floor_0_0', back='omiyage-in-wall_0_0',
               kit={'N': ('omiyage-in-sign_0_0', 3), 'R': ('omiyage-in-rack_0_0', 2), 'K': ('omiyage-in-counter_0_0', 2),
                    'X': ('omiyage-in-crates_0_0', 1), 'Y': ('omiyage-in-boxes_0_0', 1)})
DRUGSTORE = dict(wall='wwNnnww',
                 floor=['DDMmmAA',
                        '..Kkk..',
                        '.......',
                        '.......',
                        'G.....G'],
                 door=3, ground=lambda c, r: f"konbini-floor-{'ab'[(c + r) % 2]}_0_0",
                 kit={'N': ('drugstore-in-sign_0_0', 3), 'D': ('drugstore-in-shelf-drinks_0_0', 1),
                      'A': ('drugstore-in-shelf-aid_0_0', 1), 'M': ('drugstore-in-cabinet_0_0', 3),
                      'K': ('drugstore-in-counter_0_0', 3), 'G': ('drugstore-in-basket_0_0', 1)})
SHOP_LAYOUTS = {'ramenya': RAMEN, 'omiyage': OMIYAGE, 'drugstore': DRUGSTORE}
```

- `kit`: layout character -> (sprite, cells wide). On `wall` it hangs on the wall
  (`it.put('Other', c, -1, key)`); on `floor` it is a prop (`it.prop(key, c, r, wide)`). Lower-case
  letters only show the cells a wide piece covers and place nothing.
- `SHOP_TYPES['tanukikoji-shop-souvenir']` becomes `('Souvenirs', 'omiyage', 'office-shelf-snacks_0_0')`
  (the shelf is unused by a layout with no `S`; keep the tuple shape). No other row changes.
- `SHOP_FLAVOUR = ('office-counter2', 'omiyage-in-counter', 'drugstore-in-counter')`: each till must be
  reachable from the cell below. Do not add the other pieces: the corner ones have the void below them.
- `build_shop`:
  ```python
  ground = layout.get('ground', lambda c, r: 'office-warm-autotile_center')
  kit = layout.get('kit', {})
  it.floor(ground)
  it.back_wall([(c, layout.get('back', 'office-wall-white_0_0'), 1) for c in range(SW)], 1)
  for c, ch in enumerate(layout['wall']):
      if ch == 'p': it.put('Other', c, -1, posters.pop(0))
      elif ch in kit: it.put('Other', c, -1, kit[ch][0])
  # floor loop: a new first branch
  if ch in kit: it.prop(kit[ch][0], c, r, kit[ch][1])
  elif ch == 'S': ...                                  # the rest as today
  (arrive,) = it.doorway(layout['door'], host, front, n=1, mat=ground)   # mat takes a key or key_of(fx, fy)
  ```
- Update the module docstring ("THE SHOP FLOOR is one of two layouts", "reuse the konbini's furniture")
  and the layout-character comment.

Resulting room cells (floor is x 6..12, y 5..9; wall row y 4; mat and exit (9,10), unchanged):

| | `ShopSapporo1` | `ShopSapporo3` |
|---|---|---|
| wall (y 4) | `omiyage-in-wall` x7; sign on `Other` at (8,4), over (8..10,4) | `office-wall-white` x7; sign on `Other` at (8,4) |
| back row (y 5) | racks at (6,5) and (11,5), 2 wide; (8..10,5) free, so the sign can be bumped | drinks shelves (6,5) (7,5); cabinet (8,5), 3 wide; first-aid shelves (11,5) (12,5) |
| counter | (7,7), 2 wide; served from (7,8) or (8,8) | (8,6), 3 wide; served from (8..10,7) |
| other | crates (10,7), boxes (11,7); boxes (6,9), crates (12,9) | baskets (6,9), (12,9) |

Neither has posters, the office desk, the register or plants. (The posters stood over shelves and could not
be bumped, so no reachable clock is lost.)

### `tools/generate_house_art.py`

A new section "shop floors (issue #371)" with twelve builders added to `SPRITES` (label = the key without
`_0_0`), listed in the module docstring, and the count in `main()`'s print reworded ("home, lobby and shop
sprites"). Same method as the file: `canvas(cw, ch)` at 32px a cell, doubled on save. Rules
(`docs/generators-and-checks.md`, House look):

- Colours only from `house_look.RAMPS` and the izakaya timber tones
  (`3f210f 5a3827 71412a 7f513b aa775f bb8971`); none of these is a `SWAP` key, so `repaint` leaves them
  alone (verified). Glass is `2c2d51` with a `4b6396` slanted glare. Nothing lit: no
  `f2c66a fbe6a4 f9c22e f0943a e8623a`; gold is `c6a663` at brightest.
- Lit from the upper left, no flat faces (a highlight and a shade tone on every surface).
  8 to 16 colours on a 1-cell piece, at most 24 on a 2 or 3-cell piece.
- Every piece except the wall tile ends with `outline(im, NAVY)` (silhouette `172459`).
- Text with `house_look.text` (PixelMplus12), dark on light, no shadow.

| Key | Cells | What |
|---|---|---|
| `omiyage-in-wall_0_0` | 1x1, tiles sideways, fills the cell, no outline | timber beam on top, pink-cream plaster (`ffe2e0` / `e4cecc`), timber wainscot: the front's wall |
| `omiyage-in-sign_0_0` | 3x1, clear around it | cream board in a timber frame, `北海道みやげ` in `8a3a22`, an unlit dark-red lantern at each end |
| `omiyage-in-rack_0_0` | 2x1 | stepped timber rack of boxed sweets in the three items' colours (cream-and-blue, red, orange-and-green), cream price cards |
| `omiyage-in-counter_0_0` | 2x1 | timber counter: a sample tray and a wrapped box on the left cell, an old till on the right |
| `omiyage-in-crates_0_0` | 1x1 | two stacked wooden crates, a red star stamp, the top one open |
| `omiyage-in-boxes_0_0` | 1x1 | cardboard cartons with a blue-and-white and a pink gift box on top, as by the front's door |
| `drugstore-in-sign_0_0` | 3x1, clear around it | the front's sign: dim gold panel, `クスリ` in `8a3a22`, a green cross each side, a red band under, steel housing |
| `drugstore-in-cabinet_0_0` | 3x1 | dispensary cabinet: rows of small drawers, dark-glass doors, a green cross |
| `drugstore-in-counter_0_0` | 3x1 | white counter with a green band and a cross plate, a till on the right cell, a tray and a paper medicine bag |
| `drugstore-in-shelf-drinks_0_0` | 1x1 | white shelves: brown tonic bottles, purple cans, brown cans, green bottles, one pink sale card |
| `drugstore-in-shelf-aid_0_0` | 1x1 | boxes with red and green crosses, bandage rolls, blue bottles, tissue packs, one dim-gold price card |
| `drugstore-in-basket_0_0` | 1x1 | the front's wire basket heaped with pink, cyan and green packs, a pink sale card |

Run it before `generate_houses.py`. Look at `--preview` beside the storefronts and the izakaya kit before
committing; redraw anything that reads as flat or as a different game.

### `src/Shop.js`

- `VENUES` (and its comment: the souvenir shop and drugstore of Tanukikoji now have stock of their own):
  ```js
  omiyage:   { title: 'SAPPORO OMIYAGE', sells: i => i.where === 'omiyage' },     // new row; `souvenirs` stays as it is
  drugstore: { title: 'DRUGSTORE',  sells: i => i.where === 'drugstore' || ['zone-energy', 'canned-coffee', 'green-tea'].includes(i.id) },
  ```
  The title is 15 characters, the length of `VENDING MACHINE`, so it clears the wallet on a phone.
- `DEFAULT_ITEMS`: the drink directly after `canned-coffee`, the three foods directly after `karaage`
  (catalogue order is list order). `where` values no other venue sells:
  ```js
  { id: 'ukon-tonic', name: 'Ukon Tonic', price: 350, where: 'drugstore', category: 'drink', energy: 15,
    icon: { shape: 'tonic', colors: { a: '#8a5630', b: '#5c371d', c: '#f1dfb0', d: '#e2b23a' } },
    desc: 'turmeric, for the liver: nomikai showdown winnings +30%. 3 min.', effect: { prizeBonus: 1.3, secs: 180 } },
  { id: 'shiroi-biscuit', name: 'Shiroi Biscuit', price: 360, where: 'omiyage', category: 'food', energy: 35,
    icon: { shape: 'biscuit', colors: { a: '#e3b877', b: '#b5802c', c: '#f6dca6' } },
    desc: 'omiyage for the office: 8s more on the work clock. 3 min.', effect: { focus: 8, secs: 180 } },
  { id: 'butter-sand', name: 'Butter Sand', price: 380, where: 'omiyage', category: 'food', energy: 45,
    icon: { shape: 'box', colors: { a: '#c8402f', b: '#8f2a20', c: '#e9c46a' } },
    desc: 'raisins and butter cream: speed +10% for 4 min, over any drink.', effect: { speed: 1.1, secs: 240 } },
  { id: 'melon-jelly', name: 'Melon Jelly', price: 420, where: 'omiyage', category: 'food', energy: 30,
    icon: { shape: 'jelly', colors: { a: '#f2a24a', b: '#cf7a2a', c: '#f3f7e6', d: '#5f9a35' } },
    desc: 'yubari melon: no old boots, triple the rare fish. 90s.', effect: { fishLuck: 3, secs: 90 } },
  ```
  These satisfy the existing tests: every food's energy >= every drink's, `desc` <= 66 characters, effect
  kinds already in `Shop.EFFECT_KINDS`. No new effect code.

### `src/ItemIcons.js`

Three shapes added to `SHAPES` (`box` exists and no catalogue item uses it yet):

```js
biscuit: ['................', '................', '................', '..oooooooooooo..', '..oaaaaaaaaaao..', '..oacaaaaaacao..',
          '..oaaaaaaaaaao..', '..oaaaaaaaabbo..', '..owwwwwwwwwwo..', '..owwwwwwwwweo..', '..oaaaaaaaaabo..', '..obbbbbbbbbbo..',
          '..oooooooooooo..', '................', '................', '................'],
jelly:   ['................', '................', '..oooooooooooo..', '..occccccccddo..', '..oooooooooooo..', '...owaaaaaabo...',
          '...owaaaaaabo...', '...oawaaaaabo...', '....oaaaaabo....', '....oaaaaabo....', '....oaaaabbo....', '.....oabbbo.....',
          '.....oooooo.....', '................', '................', '................'],
tonic:   ['................', '................', '......oooo......', '......oddo......', '......oddo......', '.....oooooo.....',
          '....oaaaaaao....', '....owaaaabo....', '....occcccco....', '....ocddddco....', '....occcccco....', '....owaaaabo....',
          '....oaaaabbo....', '.....oooooo.....', '................', '................'],
```

Write them one row a line, as the file does.

### `src/utils/Interactions.js`

- A venue rule on its own line under the existing one (its own line so #370 and #372 merge cleanly):
  `{ kind: 'venue', group: 'shop', pattern: /^(omiyage|drugstore)-in-counter/, footprint: true, room: 'venue' },`
- Flavour rules after the home group, each `{ kind, group: 'flavour', pattern, footprint: true, say }`:

  | kind | pattern | say |
  |---|---|---|
  | `omiyage-sign` | `/^omiyage-in-sign/` | hokkaido omiyage: one box for the office, one for the neighbours, one for the train |
  | `omiyage-rack` | `/^omiyage-in-rack/` | every box says hokkaido only. so does every box in every shop in hokkaido |
  | `omiyage-boxes` | `/^omiyage-in-(crates\|boxes)/` | boxes packed for the flight home. somebody has drawn a bear on the top one |
  | `tonics` | `/^drugstore-in-shelf-drinks/` | small brown bottles, each promising to fix a different part of tomorrow morning |
  | `first-aid` | `/^drugstore-in-shelf-aid/` | plasters, eye drops, heat packs for your pockets. sapporo in february, sorted |
  | `sale-basket` | `/^drugstore-in-basket/` | the sale basket. everything in it is 10% off something |

  No rule for `drugstore-in-sign` or `drugstore-in-cabinet`: neither has a side you can stand at, and lint
  fails a flavour piece nobody can reach (`flavour-no-front`).

### Regenerate (from `gamev2/`, in this order)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Sapporo
python3 tools/config_to_tiled.py ShopSapporo1 ShopSapporo3
node tools/play.js lint ShopSapporo1 && node tools/play.js lint ShopSapporo3
```

Then `git diff --stat`: in `config.json` only rooms `ShopSapporo1` and `ShopSapporo3`, twelve keys appended
to `tilePalette`, and the twelve `spriteMetadata` / `tileNames` entries; in `tiled/` only those two maps;
twelve new PNGs. If `ShopSapporo2`, `ShopSapporo4` or any other room moved, stop and find out why.

### Docs

- `docs/landmarks-and-towns.md`: "Shop floors" (layouts are no longer two and no longer "no new art"; the
  `shopMenu` list gains `omiyage`; the optional `ground` / `back` / `kit` keys) and the Sapporo paragraph.
- `docs/shop-and-economy.md`: the bump-table row for shop-floor counters (the two new counter sprites, the
  SAPPORO OMIYAGE and DRUGSTORE lists), the four items and three icon shapes where it lists them.

## Data and interfaces

- `ShopSapporo1`: `shopMenu` and `shop.type` change from `souvenirs` to `omiyage`. Nothing in `src/` reads
  `souvenirs` except the `VENUES` row, which stays for Asahikawa and Karuizawa.
- `Shop.VENUES.omiyage` is new; four item ids are new save keys (`ukon-tonic`, `shiroi-biscuit`,
  `butter-sand`, `melon-jelly`). No save migration: unknown ids simply start at zero.
- `Shop.consumables()` goes from 15 to 19, so the "try every food and drink" achievement needs four more
  (all bought in Tanukikoji), as #367's bowls raised it.
- `tilePalette` grows by twelve, appended.
- A `SHOP_LAYOUTS` row may now carry `ground` (key_of(c, r)), `back` (wall tile key) and `kit`.

## Tests

Edit:

- `tools/tests/sapporo.test.js`, "Tanukikoji: no sealed building ..." (#219): `ShopSapporo1`'s menu is
  `omiyage`; for rooms 1 and 3 the till is their own counter sprite (one of it, matched to a `venue` hit
  with that menu; no `office-counter2`, no `office-register`), `lobby-mat_0_0` still present; check the list
  through `Shop.VENUES[menu].sells` over `DEFAULT_ITEMS` in place of the source regex for these two; drop
  the "all three plans are identical" line. Leave what it says about `ShopSapporo2` as it is (#370 edits the
  same test).
- `tools/tests/shop.test.js:108`: `consumables().length` 15 -> 19.

Add `tools/tests/sapporo-shops.test.js` (a new file keeps clear of the siblings; names unique repo-wide),
using the shared helpers (`realConfig`, `game`, `shopWith`, `ctx.Interactions`, `tools/png`):

1. **Floors**: for each room, the cells in the table above hold those keys on those layers; the floor
   tiles are boards / the a-b chequer; no `office-*` furniture or poster in `ShopSapporo1`, none but the
   white wall in `ShopSapporo3`; name, `shopEnabled === false`, `shopMenu`, `shop` marker and door as before.
2. **Lists**: `omiyage` sells exactly Shiroi Biscuit, Butter Sand, Melon Jelly in that order; `drugstore`
   exactly Zone Energy, Green Tea, Canned Coffee, Ukon Tonic; each new item is sold by no other venue;
   `souvenirs` still sells its three.
3. **A purchase is saved**, once per venue, by the pattern at `shop.test.js` "buy & use":
   `shopWith({ v: 4, money: 2000, items: {}, energy: 0 })`, set `visible`, `mode: 'buy'`, `kind`,
   `selected: 0`, `qty: 1`, `refreshStock()`, `buy(false)`; then the money is down by the price,
   `items[id] === 1`, and the blob from `saved()` holds both.
4. **Bumps**: each counter key gives `kind` = the room's menu; the six flavour keys give their line, each
   <= 100 characters; `drugstore-in-sign_0_0` and `drugstore-in-cabinet_0_0` give null.
5. **Art**: the twelve sprites, by the checks of `house-art.test.js` (copy its helpers; do not touch its
   count of 45): size `cw*64 x ch*64`, anchor `32/w, 32/h`, label, 2x2 blocks, no half-clear pixel, every
   colour in a GuttyKreum sheet, none lit yellow, navy silhouette on all but the wall tile, colour count
   within the budget above.

Run, from `gamev2/`: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
the lint above, `node tools/play.js render <Room> out.png` for both, and the browser regression
(`tools/browser/regress.js`; nothing in it names these rooms). Then play both in a browser at desktop and
phone size: walk in from Tanukikoji, bump every piece, buy one thing at each counter, reload, and find it
still in Items; screenshots of both floors and both lists to `/work/media/`.

## Risks and open questions

- **Merge conflicts with #370, #372, #373** in `SHOP_LAYOUTS` / `SHOP_TYPES` / `build_shop`, `Shop.js`
  (`VENUES`, catalogue), the #219 test, the `consumables()` count, `Interactions.js`, `tilePalette`
  appends, `SPRITES`, and the two docs. Whoever lands second re-runs the generators after rebasing rather
  than merging `config.json` by hand; the count in `shop.test.js` is the sum of everyone's new items.
- **Art quality** is the part not prototyped: 3-cell pieces one cell high are small canvases. Judge them on
  the preview sheet and in the room render, next to the fronts.
- The three sweets are look-alikes of real Hokkaido omiyage under generic names, as the fronts' signs are.
- The achievement total grows by four; anyone who had finished it is short again, as after #367.
