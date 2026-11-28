# Sapporo Don Takote: its own discount-store stock and interior (#373)

Part 4 of 4 of #363. Checked against `origin/master` at `c0cd1480`; paths are under `gamev2/`.

## Context

`DonTakoteSapporo` is a konbini in all but its sign: `tools/generate_discount_stores.py` fills it with the
konbini's `office-*` shelves, freezers and counter, and because the room is `interior` with no `shopMenu`,
`src/utils/Interactions.js` sells the whole konbini catalogue over its counter and the drinks and food off its
shelves. The ticket wants a discount store: stacked goods, a bargain bin and a checkout drawn in the house
look, and a short stock list of its own with one new item. `shopTitle` stays `DON TAKOTE`. The Tanukikoji shops
(`ShopSapporo1`-`3`) and the karaoke bar (`ShopSapporo4`) are not touched.

Outcome: walking into Sapporo's Don Takote shows a tiled sales floor of packed gondolas, four bargain wagons,
pallets of tea and one checkout; bumping the checkout opens a `DON TAKOTE` list of five items, one of them sold
nowhere else; a purchase is saved and stamps the card as before.

## Approach

All of this was built as a blockout on a scratch copy of master and passed every check (see Tests); the
pictures are on the ticket. The appendix holds the blockout's generator and drawing code: start from it.

1. **Sapporo only, by a per-host switch.** `generate_discount_stores.py` gets `OWN_HOSTS = {'Sapporo'}`; a
   store whose host is in it is laid by a new `build_own()` from a text grid, the others by the existing
   `furnish()`. `DonTakoteMarket` and `DonTakoteOsaka` stay byte-identical. The fixed plan does not move: same
   27x19 room, same box, back wall, sign and POP cards, same mat cells and `ARRIVE` (13, 13), so
   `generate_sapporo.py`'s door wiring, the room's boundary and its three transporters are unchanged and the
   `Sapporo` room is not rebuilt.
2. **Eight new sprites** in `tools/generate_discount_art.py`, drawn with `tools/house_look.py` only (half size,
   doubled, ramps and ink): a floor tile, three gondola cells (snacks, home, toys), a pallet, a bargain wagon,
   a checkout and a stack of baskets. Sapporo's store then uses no `office-*` furniture at all.
3. **Stock is a venue.** `Shop.VENUES.discount` and `shopMenu: 'discount'` on the room, opened by the checkout
   through the existing `venue` rule (the izakaya and bar pattern), so no new mechanism. The room keeps
   `interior` without `shopEnabled: false`, so it is still a store: `Stamps.placeFor` stamps a purchase there
   whatever the kind, and `buys: true` keeps fish selling. The list: Green Tea, Canned Coffee, Melon Pan,
   **Dagashi** (new), Fishing Rod.
4. **The goods are flavour.** With the konbini shelves gone there are no `drinks` / `snacks` lists in this room;
   gondolas, wagons and pallets each say one line. The baskets say nothing.

The bargain bin's key is `don-takote-wagon`, not `-bin`: `tools/world-model.js` `BIN_RE` reports any key with
`bin` between separators as `rubbish-bin`.

## Changes

- **`src/Shop.js`**
  - `DEFAULT_ITEMS`, before `// --- gear ---`:
    ```js
    // --- the discount store's own (issue #373): sold at Don Takote in Sapporo and nowhere else ---
    { id: 'dagashi',       name: 'Dagashi',       price: 120, where: 'discount', category: 'food', energy: 30,
      icon: { shape: 'sweets', colors: { a: '#e8534a', b: '#b23a2e', c: '#ffe14a', d: '#f6efd8' } },
      desc: 'a fistful of penny sweets. speed +10% for 60s, on top of a drink.', effect: { speed: 1.1, secs: 60 } },
    ```
    Energy must be 30 or more (`energy.test.js`: any food beats any drink) and `desc` 66 characters or fewer
    (`career.test.js`).
  - `VENUES`, before the airport pub's row:
    ```js
    // Sapporo's Don Takote (issue #373; the room's `shopMenu`, tools/generate_discount_stores.py): the discount
    // store's own short list over its checkout. Still a store: a purchase stamps the card, and it buys fish
    discount: { title: 'DON TAKOTE', sells: i => i.where === 'discount' || ['green-tea', 'canned-coffee', 'melon-pan', 'fishing-rod'].includes(i.id), buys: true },
    ```
- **`src/ItemIcons.js`**: shape `sweets`, before `rod` (a boiled sweet in a twist of paper; `c` the stripe, `d`
  the paper). Rows 1-3 and 14-16 are sixteen dots:
  ```
  .....oooooo.....
  ....oawaacao....
  oo.oaaaaccaao.oo
  odooaaaccaaaoodo
  oddoaaccaaaboddo
  oddoaccaaabboddo
  odooccaaaabboodo
  oo.oaaaaabbbo.oo
  ....oaaabbbo....
  .....oooooo.....
  ```
- **`src/utils/Interactions.js`** (`RULES` only; `match()` is unchanged)
  - add `don-takote-till` to the `venue` rule's alternation (on master
    `/^(office-counter2|izakaya-in-bar)/` becomes `/^(office-counter2|izakaya-in-bar|don-takote-till)/`; keep
    whatever else is in it by then, #370 adds `crabshop-counter`).
  - three flavour rules, before the Devhouses block:
    ```js
    // Sapporo's Don Takote (issue #373): the gondolas, the bargain wagons and the pallets of stock sell nothing
    { kind: 'stacked-goods', group: 'flavour', pattern: /^don-takote-goods/, footprint: true, say: 'stacked to the ceiling: socks, rice cookers, a horse mask. somewhere in here is what you came for' },
    { kind: 'bargain-wagon', group: 'flavour', pattern: /^don-takote-wagon/, footprint: true, say: 'the bargain wagon. everything in it is 99 yen and none of it is what you came in for' },
    { kind: 'pallet', group: 'flavour', pattern: /^don-takote-pallet/, footprint: true, say: 'cases of tea on a pallet, still in their wrap. cheaper by the twenty-four' },
    ```
- **`tools/generate_discount_art.py`**: the eight draw functions and their `ART` rows (appendix). In `main()`
  `depthBias: 1` goes only to `don-takote-sign`, `don-takote-pop-yen` and `don-takote-pop-sale` (today it goes
  to everything not named `don-takote-wall*`, which would bias the floor furniture). Docstring: the sales
  floor's sprites.

  | key (`_0_0`) | px | cells | what |
  |---|---|---|---|
  | `don-takote-floor` | 64x64 | 1 | four vinyl tiles, pale steel and snow by turns; a Floor tile, no outline |
  | `don-takote-goods-snacks` / `-home` / `-toys` | 64x64 | 1 | a gondola cell: cartons piled on top, three shelves of packs in two ramps (red and gold / blue and cream / purple and pink), red price rails |
  | `don-takote-pallet` | 128x64 | 2x1 | twelve wrapped green cases on a pallet, a `安` price card |
  | `don-takote-wagon` | 128x64 | 2x1 | the bargain wagon: a red wire cart on casters heaped with goods, a `SALE` card |
  | `don-takote-till` | 128x64 | 2x1 | the checkout: register, belt and a basket on a steel top, a red front lettered `レジ` |
  | `don-takote-baskets` | 64x64 | 1 | five stacked shopping baskets |

  Anchors are the tool's own (`32 / width`, `32 / height`). Each object stays within the recipe in
  `docs/generators-and-checks.md`: 16 colours or fewer, no colour over half the sprite, ink outline. Compare
  them with the sheets on a contact sheet (`python3 tools/house_look.py --sheet`) and refine the drawing
  freely; keep keys and sizes.
- **`tools/generate_discount_stores.py`**: the eight keys join `KEYS`; `OWN_HOSTS`, `FLOOR`, `OWN_FLOOR`,
  `OWN_KEYS` and `build_own()` (appendix); `build_interior()` starts with
  `if store['host'] in OWN_HOSTS: return build_own(store)`. `main()` is not edited (`houses.test.js` matches
  its first lines as text). Docstring: Sapporo's own floor and that its checkout sells the `discount` list.
  The floor, fy 0 at the back wall to fy 9 on the door's row; floor cell (0, 0) is room cell (4, 4):
  ```
  sshhhttP>sP>tthhhss      s h t  gondola: snacks, home, toys
  ...................      P>     pallet
  .sshhttss.tthhsstt.      W>     bargain wagon
  ...................      T>     checkout (room cells (5,10)-(6,10), bumped from (5,11) or (6,11))
  .ttss.hhh.sss.hhtt.      B      baskets
  ...................      .      free
  .T>.W>.W>.W>.W>.P>.
  ...................
  P>P>...........P>P>
  .......B...B.......
  ```
- **Regenerated, not hand-edited**: `config.json` (the room `DonTakoteSapporo`; eight `spriteMetadata`, eight
  `tileNames` and eight appended `tilePalette` entries), `tiled/dontakotesapporo.tmj`, eight PNGs in
  `assets/sprites/`. From `gamev2/`:
  ```bash
  python3 tools/generate_discount_art.py
  python3 tools/generate_discount_stores.py Sapporo
  python3 tools/config_to_tiled.py DonTakoteSapporo
  node tools/play.js lint DonTakoteSapporo
  node tools/play.js render DonTakoteSapporo /tmp/don.png    # and look at it
  ```
  `git diff --stat` must then show no other room and no other `.tmj`. The world map is not affected (an
  interior).
- **Docs**: `docs/shop-and-economy.md` (the bump table: Sapporo's checkout opens `discount`, its goods are
  flavour, the `office-*` rows are Market's and Osaka's; the Don Takote bullet; Dagashi in the item list),
  `docs/landmarks-and-towns.md` (Hokkaido: "Don Takote keep the `office-*` furniture" is no longer true of
  Sapporo's), `docs/generators-and-checks.md` (the sales floor among the house-look sprites and its test).

## Data and interfaces

- Room `DonTakoteSapporo`: gains `shopMenu: 'discount'`; keeps `shopTitle: 'DON TAKOTE'`, `interior: true`, no
  `shopEnabled`; boundary and transporters as today.
- `Shop.VENUES.discount`; item `dagashi` (`where: 'discount'`); icon shape `sweets`.
- Interaction kinds `stacked-goods`, `bargain-wagon`, `pallet` (flavour); `don-takote-till` opens the room's
  venue.
- Sprite keys as in the table; `tilePalette` grows by eight at the end (append only).
- The save blob is unchanged: `dagashi` is one more id in `items` / `used`. Taste Tester's total (every
  consumable) grows by one.

## Tests

New `tools/tests/don-takote.test.js` (shop test pattern: `game()`, `shopWith`, as `shop.test.js` and
`energy.test.js`; the appendix has a first test that passed on the blockout, covering the list, the bump and
the purchase):

- **the list**: `DEFAULT_ITEMS.filter(VENUES.discount.sells)` ids are exactly `green-tea`, `canned-coffee`,
  `melon-pan`, `dagashi`, `fishing-rod`; `dagashi` is sold by no other venue and by neither `vending` nor
  `counter`; its icon shape is `sweets`; `titleFor('discount', room)` and `titleFor('counter', room)` are both
  `DON TAKOTE`.
- **the bump**: with `config.json`'s room, `Interactions.match('don-takote-till_0_0', room, Shop.VENUES)` is a
  shop of kind `discount`; goods, wagon and pallet keys match their flavour kinds with a `say` of 100
  characters or fewer; `don-takote-baskets_0_0` matches nothing; in `DonTakoteOsaka` `office-counter2_0_0` is
  still `counter`.
- **a purchase is saved**: a shop in `DonTakoteSapporo` with kind `discount` buys `dagashi`: money down 120,
  `items.dagashi === 1`, both in `saved()`, the toast ends with the stamp, `saved().stamps.DonTakoteSapporo`
  is 1.
- **the room**: `shopMenu`, `shopTitle`, the boundary
  `[[4,4],[23,4],[23,14],[15,14],[15,15],[12,15],[12,14],[4,14]]`, three transporters at (12..14, 14) to
  `Sapporo` (18, 19); no `office-*` key in any layer; exactly one till, four wagons, at least 40 gondola
  cells; `DonTakoteMarket` and `DonTakoteOsaka` have no `shopMenu`, no `don-takote-floor` and an
  `office-counter2`.
- **the art**: each of the eight PNGs has its size, anchor and no `depthBias`; every opaque pixel is a colour
  of the sheets in `art-source/GuttyKreum` (walk them as `house-look.test.js` does); the seven objects have 8
  to 16 colours, none over half the opaque pixels, and `0a1627` on the silhouette; the floor tile is fully
  opaque.

Existing tests: `shop.test.js` `consumables().length` goes up by one (15 to 16 on master). Nothing else needs
an edit: the #136 title test, the #152 fixture count (needs over 150; 253 after this) and the sealed-floor
lint over every store in `map-data.test.js`, `shop-art.test.js` (the five wall sprites keep their
`depthBias`) and `stale-interiors.test.js` (runs this generator for Sapporo in a scratch copy) all passed on
the blockout.

Run, from `gamev2/`: `node tools/test_game.js` (about eleven minutes in the Workshop container: run it once,
to a file), `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py`,
`python3 tools/sync_cities.py --check`, then `tools/browser/regress.js` and a played check at desktop and
phone size: in from Sapporo's door at (18, 18), bump each kind of fixture, buy a Dagashi at the checkout,
reload and see it in the bag. On the blockout: 612 tests passed, the other three checks and the lint were
clean, and the room and its list opened in Chromium at 1280x800, 844x390 and 390x844 with no console errors.

## Risks and open questions

- **Base.** The Workshop branch was cut 52 commits before the master this was checked on (no ramen venues,
  `consumables()` 12, the `venue` pattern `/^office-counter2/`). Apply the changes relative to what is there:
  one more alternative, one more consumable.
- **Siblings #370-#372** also add to `Shop.js` items and venues, the `venue` pattern, `ItemIcons.js` and the
  `consumables()` count. Each conflict is two additions side by side: keep both and add the counts.
- **"Sells through the counter"** is read as: one list at the checkout, titled `DON TAKOTE`. The kind is the
  venue `discount`, not `counter`, because `counter` means the whole konbini catalogue. Prices are the
  catalogue's; nothing is discounted.
- **Market and Osaka keep the konbini floor.** The sprites and `build_own()` are not Sapporo-specific: adding a
  host to `OWN_HOSTS` moves it over. Left for the owner to ask for.
- **The sign from the door.** At 1280x800 and on a phone the back wall is off the top of the screen from the
  door and comes into view a few steps in, as on master (the boundary is unchanged). Not changed here.
- Rooms touched: `DonTakoteSapporo` only (`config.json` and its `.tmj`).

## Appendix: the blockout's code

`tools/generate_discount_stores.py`, before `build_interior()`:

```python
# ---- a floor of its own (issue #373): hosts whose store is laid from OWN_FLOOR instead of furnish() ----
OWN_HOSTS = {'Sapporo'}
FLOOR = 'don-takote-floor_0_0'
# the floor, fy 0 (against the back wall) to fy 9 (the door's row), 19 columns: a letter is a sprite's
# first cell, `>` the second cell of a two-cell one, `.` free
OWN_FLOOR = [
    'sshhhttP>sP>tthhhss',
    '...................',
    '.sshhttss.tthhsstt.',
    '...................',
    '.ttss.hhh.sss.hhtt.',
    '...................',
    '.T>.W>.W>.W>.W>.P>.',
    '...................',
    'P>P>...........P>P>',
    '.......B...B.......',
]
OWN_KEYS = {'s': 'don-takote-goods-snacks_0_0', 'h': 'don-takote-goods-home_0_0', 't': 'don-takote-goods-toys_0_0',
            'P': 'don-takote-pallet_0_0', 'W': 'don-takote-wagon_0_0', 'T': 'don-takote-till_0_0',
            'B': 'don-takote-baskets_0_0'}


def build_own(store):
    """The discount store's own floor (issue #373): the same box, wall, sign, mat and arrival cell."""
    assert len(OWN_FLOOR) == BOTTOM - TOP + 1 and all(len(r) == RIGHT - LEFT + 1 for r in OWN_FLOOR)
    it = Interior(RIGHT - LEFT + 1, BOTTOM - TOP + 1, ox=LEFT, oy=TOP, w=ROOM_W, h=ROOM_H)
    it.floor(lambda fx, fy: FLOOR)
    for fx in range(it.fw):
        it.prop('don-takote-wall-top_0_0', fx, -2)
        it.prop('don-takote-wall_0_0', fx, -1)
    it.b.put('Other', MID - 2, Y0, 'don-takote-sign_0_0')
    for i, x in enumerate((LEFT + 1, LEFT + 4, RIGHT - 4, RIGHT - 1)):
        it.b.put('Other', x, Y0 + 1, POPS[i % 2])
    for fy, row in enumerate(OWN_FLOOR):
        for fx, ch in enumerate(row):
            if ch in OWN_KEYS:
                it.prop(OWN_KEYS[ch], fx, fy, *rg.sprite_cells(OWN_KEYS[ch]))
    inside = it.doorway(MAT[0] - LEFT, store['host'], store['front'], n=len(MAT), mat=FLOOR)
    for i, x in enumerate(MAT):
        it.b.paver(x, MAT_Y, i)
    assert inside[1] == ARRIVE, 'the town generators wire their door to ARRIVE'
    return it.room(store['name'], shopTitle='DON TAKOTE', shopMenu='discount')
```

`tools/generate_discount_art.py`, before `ART` (whose eight new rows are `floor`, `goods('snacks')`,
`goods('home')`, `goods('toys')`, `pallet`, `wagon`, `till`, `baskets` under the keys in the table):

```python
# ---- the sales floor (issue #373): tools/house_look.py only ------------------------------
import house_look as hl

T = hl.tone
STOCK = {
    # what a gondola carries: its three shelves, each a run of packs, (width, ramp, tone). Two ramps a kind,
    # so a cell stays inside the recipe's 16 colours
    'snacks': ([(3, 'red', 2), (3, 'gold', 3), (2, 'red', 2), (4, 'gold', 3)],
               [(4, 'gold', 3), (4, 'red', 2)],
               [(2, 'gold', 3), (3, 'red', 2), (3, 'gold', 3), (3, 'red', 2)]),
    'home':   ([(2, 'blue', 3), (2, 'cream', 2), (3, 'blue', 3), (2, 'cream', 2)],
               [(4, 'cream', 2), (4, 'blue', 3)],
               [(3, 'blue', 3), (2, 'cream', 2), (2, 'blue', 3), (3, 'cream', 2)]),
    'toys':   ([(5, 'purple', 3), (4, 'pink', 2)],
               [(3, 'pink', 2), (3, 'purple', 3), (2, 'pink', 2), (4, 'purple', 3)],
               [(4, 'purple', 3), (5, 'pink', 2), (3, 'purple', 3)]),
}


def _carton(im, box):
    """A cardboard carton: lit top and left, a tape line down the middle."""
    x0, y0, x1, y1 = box
    hl.fill(im, box, T('gold', 2))
    hl.bevel(im, box, hl.material('gold', 2))
    hl.fill(im, ((x0 + x1) // 2, y0, (x0 + x1) // 2, y1), T('cream', 2))


def _run(im, x0, x1, y0, y1, run):
    """A shelf of goods from x0 to x1: packs of the run's widths, each lit on top, a gap of the back between."""
    hl.fill(im, (x0, y0, x1, y1), T('night', 3))
    x, i = x0, 0
    while x <= x1:
        w, ramp, t = run[i % len(run)]
        w = min(w, x1 - x + 1)
        hl.fill(im, (x, y0 + 1, x + w - 1, y1), T(ramp, t))
        hl.fill(im, (x, y0 + 1, x + w - 1, y0 + 1), T(ramp, t + 1))
        if w > 1:
            hl.fill(im, (x + w - 1, y0 + 2, x + w - 1, y1), T(ramp, t - 1))
        x, i = x + w, i + 1


def goods(kind):
    """One cell of gondola, packed: cartons piled on its top, three shelves of stock behind red price rails."""
    def draw():
        im = hl.canvas(32, 32)
        rows = STOCK[kind]
        hl.fill(im, (1, 8, 30, 30), T('steel', 2))                       # the frame
        hl.fill(im, (1, 8, 1, 30), T('steel', 4)); hl.fill(im, (30, 8, 30, 30), T('steel', 1))
        for x0, x1, y0 in ((2, 12, 2), (14, 21, 4), (23, 29, 1)):         # the pile on top
            _carton(im, (x0, y0, x1, 8))
        for i, run in enumerate(rows):
            y = 10 + i * 6
            _run(im, 2, 29, y, y + 4, run)
            hl.fill(im, (2, y + 5, 29, y + 5), T('red', 2))               # the price rail
            for x in range(4, 29, 6):
                hl.fill(im, (x, y + 5, x + 2, y + 5), T('gold', 3))
        hl.fill(im, (1, 28, 30, 30), T('steel', 1)); hl.fill(im, (1, 28, 30, 28), T('steel', 4))
        hl.outline(im)
        return hl.double(im)
    return draw


def pallet():
    """Cases of tea on a pallet, three high in their wrap, a price card stuck on the front."""
    im = hl.canvas(64, 32)
    for x in (2, 22, 42):                                               # the pallet's blocks and deck
        hl.fill(im, (x, 27, x + 19, 30), T('gold', 0))
    hl.fill(im, (1, 25, 62, 26), T('gold', 1)); hl.fill(im, (1, 25, 62, 25), T('gold', 2))
    for row, y in enumerate((17, 9, 1)):
        for col in range(4):
            x = 2 + col * 15 + (row % 2) * 1
            hl.shade(im, (x, y, x + 13, y + 7), hl.material('green', 3), part=4)
            hl.fill(im, (x, y + 3, x + 13, y + 4), T('cream', 3))           # the label band
            hl.fill(im, (x + 2, y + 3, x + 6, y + 3), T('green', 1))
            hl.fill(im, (x + 13, y, x + 13, y + 7), T('green', 1))
    px = im.load()
    for i in range(7):                                                  # the wrap catches the light
        px[6 + i, 14 - i] = T('snow', 3); px[36 + i, 20 - i] = T('snow', 3)
    hl.fill(im, (24, 10, 39, 22), T('cream', 3)); hl.bevel(im, (24, 10, 39, 22), hl.material('cream', 2))
    hl.text(im, 26, 11, '安', T('red', 1))
    hl.outline(im)
    return hl.double(im)


def wagon():
    """The bargain wagon: a wire cart on casters heaped with odds and ends, a card on a pole over it."""
    im = hl.canvas(64, 32)
    for x in (5, 56):                                                   # legs and casters
        hl.fill(im, (x, 22, x + 1, 28), T('steel', 3))
        hl.fill(im, (x - 1, 28, x + 2, 30), T('steel', 1)); hl.fill(im, (x, 29, x + 1, 29), T('steel', 4))
    hl.shade(im, (2, 12, 61, 22), hl.material('red', 1))                # the bin's panel
    hl.fill(im, (2, 11, 61, 11), T('steel', 5)); hl.fill(im, (2, 12, 61, 12), T('red', 3))
    for x in range(6, 60, 6):                                           # its wires
        hl.fill(im, (x, 13, x, 22), T('red', 0))
    hl.fill(im, (18, 13, 45, 21), T('gold', 3)); hl.fill(im, (18, 21, 45, 21), T('gold', 2))   # the card on its front
    hl.text(im, 20, 14, 'SALE', T('red', 0))
    heap = [(3, 7, 9, 'blue', 3), (10, 5, 15, 'gold', 3), (16, 8, 21, 'red', 2), (22, 6, 28, 'blue', 3),
            (29, 4, 34, 'gold', 3), (35, 7, 41, 'red', 2), (42, 5, 47, 'blue', 3), (48, 8, 53, 'gold', 3),
            (54, 6, 60, 'red', 2)]
    for x0, y0, x1, ramp, t in heap:
        hl.fill(im, (x0, y0, x1, 10), T(ramp, t))
        hl.fill(im, (x0, y0, x1, y0), T(ramp, t + 1)); hl.fill(im, (x1, y0 + 1, x1, 10), T(ramp, t - 1))
    hl.outline(im)
    return hl.double(im)


def till():
    """The checkout: a register and a belt on a steel top, the lane's red front with its sign."""
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 9, 62, 14), T('steel', 4)); hl.fill(im, (1, 9, 62, 9), T('steel', 5))
    hl.fill(im, (1, 14, 62, 14), T('steel', 2))
    hl.scanlines(im, (26, 10, 60, 13), T('night', 3), T('night', 2))    # the belt
    hl.fill(im, (44, 5, 57, 11), T('gold', 3)); hl.bevel(im, (44, 5, 57, 11), hl.material('gold', 2))   # a basket on it
    for x in range(46, 57, 3):
        hl.fill(im, (x, 7, x, 10), T('gold', 1))
    hl.fill(im, (5, 1, 20, 10), T('steel', 2)); hl.bevel(im, (5, 1, 20, 10), hl.material('steel', 2))   # the register
    hl.fill(im, (7, 3, 14, 6), T('night', 3)); hl.fill(im, (8, 4, 12, 4), T('blue', 4))
    for x in (16, 18):
        for y in (3, 5, 7):
            im.putpixel((x, y), T('steel', 5))
    hl.shade(im, (2, 15, 61, 30), hl.material('red', 1))                # the front
    hl.fill(im, (2, 15, 61, 15), T('red', 0))
    hl.fill(im, (2, 27, 61, 28), T('gold', 2)); hl.fill(im, (2, 27, 61, 27), T('gold', 3))
    hl.text(im, 20, 16, 'レジ', T('cream', 3), T('red', 0))
    hl.outline(im)
    return hl.double(im)


def baskets():
    """The shopping baskets by the door: a stack of five, gold plastic, the top one's handles up."""
    im = hl.canvas(32, 32)
    for i in range(5):
        y = 24 - i * 4
        hl.fill(im, (5, y, 26, y + 5), T('gold', 2))
        hl.fill(im, (4, y, 27, y), T('gold', 3)); hl.fill(im, (4, y + 1, 27, y + 1), T('gold', 1))
        for x in range(7, 26, 3):
            hl.fill(im, (x, y + 2, x, y + 4), T('gold', 0))
    hl.fill(im, (6, 29, 25, 30), T('gold', 0))
    hl.fill(im, (9, 3, 10, 7), T('steel', 3)); hl.fill(im, (21, 3, 22, 7), T('steel', 3))
    hl.fill(im, (9, 2, 22, 3), T('steel', 4)); hl.fill(im, (9, 2, 22, 2), T('steel', 5))
    hl.outline(im)
    return hl.double(im)


def floor():
    """The sales floor: four vinyl tiles a cell, cream and grey by turns, lit top and left, a seam bottom and right."""
    im = hl.canvas(32, 32)
    for ty in range(2):
        for tx in range(2):
            a, hi, lo = ((T('steel', 5), T('snow', 3), T('steel', 4)) if (tx + ty) % 2 == 0
                         else (T('snow', 2), T('snow', 3), T('snow', 1)))
            x, y = tx * 16, ty * 16
            hl.fill(im, (x, y, x + 15, y + 15), a)
            hl.fill(im, (x, y, x + 15, y), hi); hl.fill(im, (x, y, x, y + 15), hi)
            hl.fill(im, (x, y + 15, x + 15, y + 15), lo); hl.fill(im, (x + 15, y, x + 15, y + 15), lo)
    return hl.double(im)
```

`tools/tests/don-takote.test.js`, a first test (extend it with the room and the art):

```js
// Sapporo's Don Takote (issue #373): its own short list over the checkout, a purchase saved and stamped
module.exports = ({ test, assert, fs, path, GV2, game, load, shopWith }) => {
    const config = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
    test('don takote sapporo: the checkout opens the discount list and a purchase is saved and stamped (#373)', () => {
        const VENUES = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        assert.deepStrictEqual(items.filter(VENUES.discount.sells).map(i => i.id), ['green-tea', 'canned-coffee', 'melon-pan', 'dagashi', 'fishing-rod']);
        const dagashi = items.find(i => i.id === 'dagashi');
        assert.deepStrictEqual(Object.keys(VENUES).filter(v => VENUES[v].sells(dagashi)), ['discount']);
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');   // once: other tests load it too
        const room = config.rooms.DonTakoteSapporo, I = game('Interactions'), match = (...a) => I.match(...a);
        const hit = match('don-takote-till_0_0', room, VENUES);
        assert.deepStrictEqual([hit.group, hit.kind], ['shop', 'discount']);
        assert.strictEqual(match('don-takote-goods-toys_0_0', room, VENUES).kind, 'stacked-goods');
        assert.strictEqual(match('don-takote-baskets_0_0', room, VENUES), null);
        assert.strictEqual(match('office-counter2_0_0', config.rooms.DonTakoteOsaka, VENUES).kind, 'counter');
        assert.strictEqual(game('Shop.titleFor')('discount', room), 'DON TAKOTE');
        const s = shopWith({ v: 4, money: 2000, items: {}, energy: 50 });
        s.shop.scene.config = config;
        s.shop.scene.roomManager = { currentRoom: 'DonTakoteSapporo', currentDistrict: () => 'DonTakoteSapporo' };
        Object.assign(s.shop, { visible: true, mode: 'buy', kind: 'discount', selected: 0, qty: 1 });
        s.shop.refreshStock();
        s.shop.selected = s.shop.stock.findIndex(i => i.id === 'dagashi');
        s.shop.buy(false);
        const toast = s.toasts.pop();
        assert.ok(/stamp 1 on your card$/.test(toast), toast);
        assert.strictEqual(s.saved().money, 1880);
        assert.strictEqual(s.saved().items.dagashi, 1);
        assert.strictEqual(s.saved().stamps.DonTakoteSapporo, 1);
    });
};
```
