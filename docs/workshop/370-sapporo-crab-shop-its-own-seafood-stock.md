# 370: the Sapporo crab shop sells seafood in a shop of its own (ShopSapporo2)

Part 1 of 4 of #363. Commit the implementation as `gamev2: ... (#370)`.

## Context

`ShopSapporo2` (`Crab shop · Sapporo`, behind `tanukikoji-shop-crab_0_0` at Sapporo 26,37) is the one shop
floor every shopfront shares (`SHOP` in `tools/generate_houses.py`: konbini furniture, freezers for
shelves), and its counter opens `Shop.VENUES.crab`: Onigiri and Nikuman. It should sell crab and seafood,
in a room that looks like a crab shop.

Outcome: four new seafood foods sold only here; the room rebuilt by its generator with seven new sprites
in the house look (tanks, an ice display, a seafood counter, a noren, tiled wall and floor, crates). The
room's footprint, door, mat, exit, `shopEnabled: false`, `shopMenu: 'crab'` and `shop` marker do not
change, so `Sapporo` itself is rebuilt byte-identical.

A blockout of this design was built and checked in a scratch copy (lint 0 errors, `check_generators.py`
exit 0, world map not stale, only `ShopSapporo2` and the three sprite tables changed in `config.json`).
Pictures, if you can see them: `/work/media/370-before-shopsapporo2.png`,
`370-design-shopsapporo2-blockout.png`, `370-design-sprites-blockout.png`. The drawing code of the
blockout is in the appendix: it is the composition to keep and a start to refine, not the finished art.

## Approach

- **Stock**: four items with `where: 'crab'` (the catalogue's own rule: `where` is a venue id), and the
  `crab` row becomes `sells: i => i.where === 'crab'`. No other venue's filter matches them. New ids; no
  existing id changes. Effects use four existing kinds, with numbers no stronger than the items that have
  them now: seafood costs more because it fills the meter and lasts longer.
- **Interior**: `generate_houses.py` gets `SHOP_LAYOUTS`, a table keyed by `Shop.VENUES` id of the shop
  types that have a floor of their own; `build_shop` builds from it when the type has a row and from `SHOP`
  otherwise. #371, #372 add rows to the same table (if one of them landed first with its own mechanism,
  add the crab row to that instead of a second one). Same 7x5 floor at the same place, a one-row back
  wall as now, so boundary, door and camera are unchanged.
- **The till** is a new sprite, `crabshop-counter_0_0`, at the cells the old counter had (7,7 and 8,7).
  The `venue` rule in `Interactions.js` takes it as well as `office-counter2`, so `shopMenu` still decides
  the list. The tank and the ice display each say one line (two `flavour` rules).
- **Art**: seven builders in a new section at the end of `generate_house_art.py`, drawn with
  `house_look` only (ramp tones and ink, rectangles, pixel access, 1-bit PixelMplus12), registered through
  the tool's `SPRITES` table like the rest.

## Changes

### `gamev2/src/Shop.js`

`Shop.DEFAULT_ITEMS`, after `karaage`, under a `// --- seafood: the crab shop of Tanukikoji (issue #370) ---`
line, in this order:

| id | name | price | energy | effect | desc | icon shape |
|---|---|---|---|---|---|---|
| `kani-bento` | Crab Bento | 880 | 90 | `{ fishLuck: 2, secs: 240 }` | `crab legs on rice: no old boots, double the rare fish. 4 min.` | `bento` |
| `sushi` | Sushi | 560 | 55 | `{ fishBite: 0.5, secs: 240 }` | `six pieces of nigiri: fish bite twice as fast for 4 min.` | `sushi` |
| `ika-yaki` | Grilled Squid | 420 | 50 | `{ speed: 1.2, secs: 180 }` | `on a stick, to eat walking: speed +20% for 3 min.` | `squid` |
| `kaisen-don` | Kaisen Don | 1100 | 100 | `{ steady: true, secs: 300 }` | `a bowl of the whole sea: drinks cannot make you wobble for 5 min.` | `don` |

All `where: 'crab'`, `category: 'food'`, written one item per two lines like their neighbours
(`{ id: '…',   name: …` so the tests' catalogue regex finds them). Descriptions are 66 characters or fewer
(`career.test.js` holds that).

`Shop.VENUES`: `crab: { title: 'CRAB SHOP', sells: i => i.where === 'crab' },` and move it out from between
`souvenirs` and `drugstore` to its own line below them with a comment: the crab shop's own seafood
(issue #370), over the counter; no stamp, no fish bought. Fix the comment above the three ("a short list
each off the existing catalogue") so it is true of the two that are left.

### `gamev2/src/ItemIcons.js`

Four new `ItemIcons.SHAPES` (16 rows of 16 from `.oweakbcd`, more than 40 drawn pixels, each unlike every
other icon), with a one-line comment each as the others have:

- `bento`: a lacquer box seen from above (`b` the box), white rice (`w`), crab legs across it (`a`), a
  green leaf (`d`). Colours: `a: '#d9563a'`, `b: '#3a2226'`, `d: '#5f9a35'`.
- `sushi`: two nigiri, one above and left of the other: rice `w`/`e`, toppings `a` (salmon, `c` its
  stripes) and `b` (tuna, `d` its marbling). `a: '#f08a4b'`, `c: '#f7c9a0'`, `b: '#c8323c'`, `d: '#e26a6a'`.
- `squid`: a whole grilled squid, point up, on a skewer: body `a`, grill marks `b`, tentacles `d`, the
  stick `c`. `a: '#d98b5a'`, `b: '#8f4d2a'`, `d: '#efb58a'`, `c: '#c9a36a'`.
- `don`: a bowl from the side (`b`, rim `c`) heaped with rice `w` and toppings `a` (salmon roe) and `d`
  (tuna). `b: '#27324f'`, `c: '#4a5b8a'`, `a: '#f0703a'`, `d: '#c8323c'`.

Icons are UI, not world art: they follow `ItemIcons`' own palette rules, not the house look.

### `gamev2/src/utils/Interactions.js`

- The `venue` rule's pattern becomes `/^(office-counter2|crabshop-counter)/`.
- Two rules beside the other `flavour` rows, under a comment naming the crab shop and #370:
  `{ kind: 'crab-tank', group: 'flavour', pattern: /^crabshop-tank/, footprint: true, say: 'hairy crabs, stacked three deep. one of them has seen you' }`
  and `{ kind: 'ice-display', group: 'flavour', pattern: /^crabshop-ice/, footprint: true, say: 'crab, squid and silver fish on crushed ice. the prices are by the hundred grams' }`.

### `gamev2/tools/generate_house_art.py`

A new section before `SPRITES`, `import house_look as hl`, nothing from `generate_hokkaido` or
`ImageDraw`. Builders return the half-size image (`main()` doubles and registers). Add to `SPRITES`, in
this order (it is the palette order), and to the docstring's list and its last paragraph (the crab shop's
sprites need `fonts/PixelMplus12-Grid.ttf`, read from `gamev2/`):

| key | cells | `tileNames` | what |
|---|---|---|---|
| `crabshop-floor_0_0` | 1x1 | `crabshop-floor` | a chequer of four pale steel tiles, lit top and left, grout bottom and right |
| `crabshop-wall_0_0` | 1x1 | `crabshop-wall` | white tiles, a blue band with a wave in it, a steel skirting; fills its cell, no outline |
| `crabshop-noren_0_0` | 3x1 | `crabshop-noren` | on the wall: a timber frame round a dark way through to the back, a pole, four indigo panels: crab, か, に, crab. Clear outside the frame, so the wall shows either side |
| `crabshop-tank_0_0` | 2x1 | `crabshop-tank` | a steel-framed tank on a cabinet: dark blue water, a lit surface row, gravel, four red crabs, bubbles, a glare |
| `crabshop-ice_0_0` | 2x1 | `crabshop-ice` | a plank table with a bed of crushed ice: two crabs, three fish, two squid; two price cards on the front |
| `crabshop-counter_0_0` | 2x1 | `crabshop-counter` | a plank counter: scales, two bento boxes and a till on top, a paper card with 蟹 on the front |
| `crabshop-crates_0_0` | 1x1 | `crabshop-crates` | two stacked styrofoam boxes, blue tape, a crab mark |

Rules (`docs/generators-and-checks.md`, House look): every opaque pixel a `house_look.RAMPS` tone or
`INK`; `hl.outline` on the five that stand (not floor, wall); 8 to 16 colours for one or two cells (the
ice display and the counter are at 18 and 17 in the blockout: bring them to 16), up to 24 for the noren;
no colour over half a sprite; no lit yellow (lamps and paper are `gold` tones 1 to 3 or `cream`). Compare
with the sheets on a contact sheet (`python3 tools/house_look.py --sheet OUT.png --scale 3 PNG...`).
To improve on the blockout: the floor's glints repeat on every cell (drop or thin them); the fish read as
stripes; the scales are a lump; the crates' top row touches the cell edge.

### `gamev2/tools/generate_houses.py`

After `SHOP_FLAVOUR`:

```python
# a shop type with a floor of its own (issue #370): Shop.VENUES id -> its Floor tile, its back wall piece,
# what hangs on the wall ((fx, key)), its furniture ((key, fx, fy, w)) and the key prefixes a bump answers.
# The floor's size, the door and the mat are SHOP's. A type with no row gets SHOP.
SHOP_LAYOUTS = {
    'crab': dict(floor='crabshop-floor_0_0', wall='crabshop-wall_0_0', on_wall=[(2, 'crabshop-noren_0_0')],
                 props=[('crabshop-tank_0_0', 0, 0, 2), ('crabshop-tank_0_0', 5, 0, 2),
                        ('crabshop-counter_0_0', 1, 2, 2), ('crabshop-ice_0_0', 4, 2, 2),
                        ('crabshop-crates_0_0', 0, 4, 1), ('crabshop-crates_0_0', 6, 4, 1)],
                 flavour=('crabshop-counter', 'crabshop-tank', 'crabshop-ice')),
}
```

In `build_shop`, after `it = Interior(...)`:

```python
    own = SHOP_LAYOUTS.get(menu)
    if own:
        it.floor(lambda c, r: own['floor'])
        it.back_wall([(c, own['wall'], 1) for c in range(SW)], 1)
        for c, key in own['on_wall']:
            it.put('Other', c, -1, key)
        for key, c, r, w in own['props']:
            it.prop(key, c, r, w)
        (arrive,) = it.doorway(SHOP['door'], host, front, n=1, mat=own['floor'])
        it.put('Over Floor', SHOP['door'], SH, 'lobby-mat_0_0')
        room = it.room(name, shopEnabled=False, shopMenu=menu)
        check_interior(name, it, flavour=own['flavour'], wide=())
        return room, arrive
```

(or fold the shared tail of the two paths into one; the room it writes must be the same). The plan, floor
cell (0,0) = room cell (6,5):

```
wall  w w N N N w w      N the noren (anchor column 2)
  0   T T . . . T T      T tank
  1   . . . . . . .
  2   . C C . I I .      C counter (room 7,7 and 8,7)   I ice display
  3   . . . . . . .
  4   B . . . . . B      B crates
            ^ mat, room (9,10); you arrive on (9,9)
```

Update the docstring ("THE SHOP FLOOR is one layout") and `build_shop`'s. `SHOP_TYPES`' crab row keeps its
shape (its shelf is no longer used).

### Map data (rooms touched: `ShopSapporo2`; `Sapporo` re-seeded, unchanged)

From `gamev2/`, in this order:

```bash
python3 tools/generate_house_art.py --preview /work/media/370-sprites.png
python3 tools/generate_houses.py --shops Sapporo
python3 tools/config_to_tiled.py ShopSapporo1 ShopSapporo2 ShopSapporo3 ShopSapporo4 Sapporo
node tools/play.js lint ShopSapporo2 && node tools/play.js render ShopSapporo2 /work/media/370-room.png
```

Expect in `git diff --stat`: `config.json` (room `ShopSapporo2`; seven keys appended to `tilePalette`, seven
entries each in `spriteMetadata` and `tileNames`), `tiled/shopsapporo2.tmj`, seven PNGs. If
`ShopSapporo1/3/4`, `Sapporo` or their `.tmj` change, stop and find out why. `assets/map` did not need a
rebuild in the blockout; `check_generators.py` says if it does (`tools/make_worldmap.py --pil`).

### Tests

- `tools/tests/sapporo.test.js`, the Tanukikoji test (lines 390 to 426): in the loop, the till is
  `crabshop-counter_0_0` for `crab` and `office-counter2_0_0` otherwise (the `Interactions.match` assertion
  and "exactly one"); `office-register_0_0` and the `[ids].includes` row regex with its 2-to-3 bound apply
  to the other two only; `lobby-mat_0_0` to all three. The plan assertion becomes: 1 and 3 share a plan,
  2 differs from them. Reword its comments.
- `tools/tests/shop.test.js` line 108: `consumables().length` is 16.
- New `tools/tests/crab-shop.test.js` (found by name; names must be new):
  1. *the crab shop sells four seafood foods and nothing else, and nowhere else sells them (#370)*:
     `game('Shop.VENUES')`, `game('Shop.DEFAULT_ITEMS')`; `items.filter(venues.crab.sells)` ids are exactly
     `kani-bento, sushi, ika-yaki, kaisen-don`; each is food, priced, with energy and an effect whose keys
     are `secs` and `Shop.EFFECT_KINDS` names; for every other venue `items.filter(v.sells)` holds none of
     the four; `world-model`'s wording is covered by the `play.js` step below.
  2. *bought over the crab shop's counter, seafood is in the bag, saved, and eaten for its effect (#370)*:
     the `buy` helper pattern of `energy.test.js` lines 228 to 237 (`shopWith`, `scene.config = realConfig()`,
     `roomManager.currentRoom = 'ShopSapporo2'`, `kind: 'crab'`): stock names in order; buy `kani-bento`:
     money down 880, `items['kani-bento'] === 1`, toast `/bought Crab Bento/`, `saved().items` has it, and
     no konbini stamp was given (`shopEnabled: false`); with ¥0 the buy is refused; `use('kani-bento')`
     (player, tweens and time stubs as in `shop.test.js` line 89) gives `buff('fishLuck') === 2` in the food
     slot and counts in `used`.
  3. *ShopSapporo2 is a crab shop: tanks, ice, a seafood counter that sells, a noren, the same door (#370)*:
     from `config.json`: name, flags, `shop` marker, boundary and transporter as today (values in Data
     below); Collidables hold two tanks, one counter at 7,7, one ice display, two crates and seven wall
     pieces, and nothing else; Other holds only the noren, at 8,4; Tops is empty; the Floor is
     `crabshop-floor_0_0` on the 36 walk cells; the mat is at 9,10; `Interactions.match` gives
     `{ kind: 'crab', group: 'shop', footprint: true }` for the counter with `{ crab: {} }` and the two
     flavour kinds for tank and ice.
  4. *the crab shop's sprites are drawn in the pack's colours (#370)*: with `tools/png` as
     `shop-art.test.js` does: each PNG's size (64 a cell) and `spriteMetadata` (`frameCount 1`, anchors
     `32/width`, `32/height`), `tileNames`; every pixel alpha 0 or 255; every opaque colour one of the hex
     tones in `tools/house_look.py`'s `RAMPS` or `0a1627` (read the file with a regex; no Python); every 2x2
     block one colour (pixel-doubled); 8 to 16 colours (noren up to 24; floor and wall 4 or more); no colour
     over half the opaque pixels; on the five standing sprites every opaque pixel with a clear 4-neighbour is
     `0a1627`.
- Browser regression: nothing in `tools/browser/regress.js` enters a `Shop*` room; run it unchanged.

### Docs

`docs/shop-and-economy.md` (the venue table row at line 23: the crab shop's till and its four items; the
catalogue and energy lists; `where: 'crab'`), `docs/landmarks-and-towns.md` "Shop floors" (lines 1017 to
1040: one layout, except types in `SHOP_LAYOUTS`; the crab shop's furniture and its two flavour lines; the
counter rule), `docs/generators-and-checks.md` where `generate_house_art.py` is described (the crab shop
section is in the house look and needs the font).

## Data and interfaces

- Save blob `gamev2_shop`: unchanged format; four new item ids appear as keys of `items` and `used`.
- `config.json`: `tilePalette` +7 (appended), `spriteMetadata` and `tileNames` +7, `rooms.ShopSapporo2`
  layers. Unchanged and asserted: `name: 'Crab shop · Sapporo'`, `interior: true`, `shopEnabled: false`,
  `shopMenu: 'crab'`, `shop: { host: 'Sapporo', door: [26, 37], type: 'crab' }`, boundary
  `[[6,5],[13,5],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`, one hidden transporter at 9,10 to
  Sapporo 26,38; Sapporo's door at 26,37 still targets 9,9.
- `Interactions`: one pattern widened, two `flavour` kinds (`crab-tank`, `ice-display`).
- Sprite anchors: 1x1 `0.5, 0.5`; 2x1 `0.25, 0.5`; the noren `1/6, 0.5`.

## Tests

From `gamev2/`: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py` (about two minutes), `python3 tools/sync_cities.py --check`, and the
browser regression (`tools/browser/README.md`).

In `play.js`: `warp ShopSapporo2 7 8`, `move n` must print
`opens the CRAB SHOP shop: Crab Bento ¥880, Sushi ¥560, Grilled Squid ¥420, Kaisen Don ¥1100`;
`warp ShopSapporo2 6 6`, `move n` and `warp ShopSapporo2 10 8`, `move n` say the tank's and the ice
display's lines; `goto Sapporo 26 38`, `move n` walks in from the arcade and `move s` twice walks out
(`play.js reset` afterwards).

In a browser (`?notitle=1&nointro=1`), desktop and a phone size (`?touch=1`), with real keys and touches:
walk in from Tanukikoji, bump the counter, buy one of each, open the Items screen (four new icons), eat
one and see its chip, bump the tank and the ice, walk out. Screenshots to `/work/media/`: the room at both
sizes, the open list, the Items screen.

## Risks and open questions

- **Taste Tester** counts every consumable: its total goes from 12 to 16, so a player who had it sees
  12/16 until they visit the crab shop. Accepted (the achievement is read live; nothing is lost from the
  save). #371 to #373 may add items too.
- **Balance**: Crab Bento and Sushi are the melon pan's and the onigiri's fishing effects for twice as
  long at three to five times the price; nothing is stronger than what exists. Owner may retune prices.
- **Sibling tickets** #371, #372, #373 edit `Shop.js`, `generate_houses.py`, `sapporo.test.js` and Sapporo's
  map data: land one at a time and rebase; palette indices are appended in landing order, so a rebase
  means re-running the three generator commands, not merging `config.json` by hand.
- #365 redraws the crab shop's facade outside; nothing here touches it.
- The shared floor's menu poster (`office-poster-menu_0_0` at 7,4) is a Time Travel clock (`Interactions`'
  `clock` rule). The crab shop has no poster, so no clock; the other shops and the street still have theirs.
- `check_generators.py` skips `extract_city.py` where no Japanese system font is installed; that is not
  this change.

## Appendix: the blockout's drawing code

Goes before `SPRITES` in `generate_house_art.py`; reproduces the blockout pictures exactly (colours per
sprite: floor 5, wall 9, noren 14, tank 16, ice 18, counter 17, crates 10; all in the ramps).

```python
# ---- the crab shop of Tanukikoji (issue #370): the house look, tools/house_look.py ----
import house_look as hl

_T = lambda ramp, i: hl.tone(ramp, i)
CRAB = ['r.r.....r.r',
        '.rr.rrr.rr.',
        '..rhrrrhr..',
        '.rrrrrrrrr.',
        'r.rdrrrdr.r',
        '..d.d.d.d..']
FISH = ['..bbbbb...b',
        '.bbbbbbbbbb',
        'bkbwwwwwbb.',
        '.wwwwww...b']
SQUID = ['..pp....',
         '.pppppp.',
         'ppppqppq',
         '.pppppp.',
         '..pp....']


def _crab():
    return hl.pixmap(CRAB, {'r': _T('red', 2), 'h': _T('red', 3), 'd': _T('red', 0)})


def crab_floor():
    im = hl.canvas(32, 32)
    for ty in range(2):
        for tx in range(2):
            a, b = (_T('steel', 4), _T('steel', 5)) if (tx + ty) % 2 == 0 else (_T('steel', 5), _T('cream', 3))
            x, y = tx * 16, ty * 16
            hl.fill(im, (x, y, x + 15, y + 15), a)
            hl.fill(im, (x, y, x + 15, y), b)
            hl.fill(im, (x, y, x, y + 15), b)
            hl.fill(im, (x, y + 15, x + 15, y + 15), _T('steel', 3))
            hl.fill(im, (x + 15, y, x + 15, y + 15), _T('steel', 3))
    px = im.load()
    for x, y in ((5, 6), (6, 5), (22, 25), (23, 24), (26, 9)):
        px[x, y] = _T('blue', 5)
    return im


def crab_wall():
    im = hl.canvas(32, 32)
    hl.fill(im, (0, 0, 31, 31), _T('cream', 3))
    for y in range(0, 28, 8):
        hl.fill(im, (0, y + 7, 31, y + 7), _T('steel', 5))
    for x in range(0, 32, 8):
        hl.fill(im, (x + 7, 0, x + 7, 27), _T('steel', 5))
    hl.fill(im, (0, 0, 31, 0), _T('steel', 3))
    hl.fill(im, (0, 1, 31, 1), _T('steel', 4))
    hl.fill(im, (0, 8, 31, 8), _T('blue', 4))
    hl.fill(im, (0, 9, 31, 11), _T('blue', 2))
    for x in range(0, 32, 8):      # a wave along the band
        hl.fill(im, (x + 1, 10, x + 3, 10), _T('blue', 4))
        hl.fill(im, (x + 4, 9, x + 6, 9), _T('blue', 4))
    hl.fill(im, (0, 12, 31, 12), _T('blue', 1))
    hl.fill(im, (0, 26, 31, 26), _T('steel', 4))
    hl.scanlines(im, (0, 27, 31, 31), _T('steel', 2), _T('steel', 1))
    hl.fill(im, (0, 27, 31, 27), _T('steel', 3))
    return im


def crab_noren():
    im = hl.canvas(96, 32)
    hl.scanlines(im, (16, 2, 79, 31), _T('night', 2), _T('night', 3))          # the way through to the back
    hl.fill(im, (14, 0, 81, 1), _T('gold', 1)); hl.fill(im, (14, 0, 81, 0), _T('gold', 2))
    hl.fill(im, (14, 2, 15, 31), _T('gold', 1)); hl.fill(im, (80, 2, 81, 31), _T('gold', 0))
    hl.fill(im, (12, 4, 83, 5), _T('gold', 2)); hl.fill(im, (12, 4, 83, 4), _T('gold', 3))   # the pole
    hl.fill(im, (12, 6, 83, 6), _T('night', 1))
    for i in range(4):
        x = 17 + i * 16
        hl.shade(im, (x, 6, x + 13, 23), hl.material('blue', 1))
        hl.fill(im, (x + 13, 6, x + 13, 23), _T('blue', 0))
        hl.fill(im, (x, 6, x + 13, 6), _T('blue', 2))
    hl.stamp(im, _crab(), 18, 11)
    hl.text(im, 34, 9, 'か', _T('cream', 3), _T('blue', 0))
    hl.text(im, 50, 9, 'に', _T('cream', 3), _T('blue', 0))
    hl.stamp(im, _crab(), 66, 11)
    return im


def crab_tank():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 1, 62, 23), _T('steel', 4))                      # the frame
    hl.fill(im, (1, 1, 62, 1), _T('steel', 5)); hl.fill(im, (62, 1, 62, 23), _T('steel', 2))
    hl.shade(im, (3, 3, 60, 21), hl.material('blue', 1))
    hl.fill(im, (3, 3, 60, 3), _T('blue', 4)); hl.fill(im, (3, 4, 60, 4), _T('blue', 3))
    hl.fill(im, (31, 1, 32, 23), _T('steel', 3))                     # a mullion
    for x in range(3, 61):
        if x not in (31, 32):
            im.putpixel((x, 21), _T('cream', 1) if x % 2 else _T('cream', 0))
    for x in (6, 19, 36, 48):
        hl.stamp(im, _crab(), x, 15)
    for x, y in ((10, 9), (11, 7), (25, 11), (40, 8), (41, 6), (55, 10)):
        im.putpixel((x, y), _T('blue', 5))
    for i in range(5):                                               # glare
        im.putpixel((8 + i, 12 - i), _T('blue', 3)); im.putpixel((44 + i, 13 - i), _T('blue', 3))
    hl.shade(im, (1, 24, 62, 30), hl.material('steel', 2))
    hl.fill(im, (1, 24, 62, 24), _T('steel', 1))
    hl.fill(im, (30, 26, 33, 27), _T('steel', 4))
    hl.outline(im)
    return im


def crab_ice():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 2, 62, 3), _T('steel', 4)); hl.fill(im, (1, 2, 62, 2), _T('steel', 5))
    hl.fill(im, (1, 4, 62, 17), _T('cream', 3))
    px = im.load()
    for y in range(4, 18):
        for x in range(1, 63):
            k = (x * 7 + y * 13) % 11
            if k == 0: px[x, y] = _T('blue', 5)
            elif k in (3, 8): px[x, y] = _T('steel', 5)
    hl.fill(im, (1, 17, 62, 17), _T('steel', 4))
    hl.stamp(im, _crab(), 4, 6); hl.stamp(im, _crab(), 18, 9)
    fish = hl.pixmap(FISH, {'b': _T('blue', 3), 'w': _T('steel', 5), 'k': hl.INK})
    for y in (5, 9, 13):
        hl.stamp(im, fish, 33, y)
    hl.stamp(im, hl.pixmap(SQUID, {'p': _T('pink', 2), 'q': _T('pink', 1)}), 49, 6)
    hl.stamp(im, hl.pixmap(SQUID, {'p': _T('pink', 2), 'q': _T('pink', 1)}), 51, 12)
    hl.fill(im, (1, 18, 62, 19), _T('gold', 2)); hl.fill(im, (1, 18, 62, 18), _T('gold', 3))
    hl.scanlines(im, (1, 20, 62, 30), _T('gold', 1), _T('gold', 0))
    hl.fill(im, (1, 20, 62, 20), _T('gold', 0))
    for x in (12, 44):                                               # price cards
        hl.fill(im, (x, 21, x + 8, 27), _T('cream', 3)); hl.fill(im, (x, 27, x + 8, 27), _T('cream', 2))
        hl.fill(im, (x + 2, 23, x + 6, 23), _T('red', 1)); hl.fill(im, (x + 2, 25, x + 5, 25), _T('steel', 2))
    hl.outline(im)
    return im


def crab_counter():
    im = hl.canvas(64, 32)
    hl.fill(im, (1, 8, 62, 13), _T('gold', 2)); hl.fill(im, (1, 8, 62, 8), _T('gold', 3))
    hl.fill(im, (1, 13, 62, 13), _T('gold', 1))
    hl.scanlines(im, (2, 14, 61, 30), _T('gold', 1), _T('gold', 0))
    hl.fill(im, (2, 14, 61, 14), _T('gold', 0))
    for x in range(9, 61, 10):
        hl.fill(im, (x, 15, x, 30), _T('gold', 0))
    # the scales
    hl.fill(im, (6, 3, 18, 4), _T('steel', 4)); hl.fill(im, (6, 3, 18, 3), _T('steel', 5))
    hl.fill(im, (11, 5, 13, 6), _T('steel', 3)); hl.fill(im, (8, 7, 16, 9), _T('steel', 2)); hl.fill(im, (8, 7, 16, 7), _T('steel', 3))
    # bento boxes
    for y in (2, 5):
        hl.fill(im, (24, y, 35, y + 2), _T('red', 1)); hl.fill(im, (24, y, 35, y), _T('red', 2)); hl.fill(im, (29, y, 30, y + 2), _T('gold', 3))
    hl.fill(im, (24, 8, 35, 9), _T('red', 0))
    # the till
    hl.fill(im, (42, 1, 56, 9), _T('steel', 2)); hl.fill(im, (42, 1, 56, 1), _T('steel', 4)); hl.fill(im, (56, 1, 56, 9), _T('steel', 1))
    hl.fill(im, (44, 3, 50, 5), _T('night', 3)); im.putpixel((45, 4), _T('blue', 4)); im.putpixel((47, 4), _T('blue', 4))
    for x in (52, 54):
        for y in (3, 5, 7):
            im.putpixel((x, y), _T('steel', 5))
    hl.fill(im, (44, 7, 50, 8), _T('steel', 3))
    # the card on the front
    hl.fill(im, (25, 16, 39, 30), _T('cream', 3)); hl.fill(im, (25, 30, 39, 30), _T('cream', 2)); hl.fill(im, (39, 16, 39, 30), _T('cream', 2))
    hl.text(im, 27, 18, '蟹', _T('red', 0))
    hl.outline(im)
    return im


def crab_crates():
    im = hl.canvas(32, 32)
    for (x0, y0, x1, y1) in ((3, 16, 28, 30), (5, 4, 26, 15)):
        hl.shade(im, (x0, y0, x1, y1), (_T('cream', 3), _T('cream', 3), _T('steel', 5), _T('steel', 4)))
        hl.fill(im, (x0, y0, x1, y0 + 1), _T('steel', 5)); hl.fill(im, (x0, y0 + 2, x1, y0 + 2), _T('steel', 4))
        hl.fill(im, (x1, y0, x1, y1), _T('steel', 4))
        hl.fill(im, (x0, y0 + 6, x1, y0 + 7), _T('blue', 2)); hl.fill(im, (x0, y0 + 6, x1, y0 + 6), _T('blue', 3))
    hl.stamp(im, _crab(), 10, 23)
    for x, y in ((9, 3), (14, 2), (15, 3), (21, 3)):
        im.putpixel((x, y), _T('blue', 5))
    hl.outline(im)
    return im
```
