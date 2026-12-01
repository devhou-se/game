# 562: Karuizawa's three shops get the inside of their own building

Paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as `gamev2: ... (#562)`.
Written for `origin/master` at `b610cbc2`. Read from the code; the three rooms and the fronts were rendered
(`/work/media/562-design-before-*.png`), nothing was built.

Rooms touched: **`ShopKaruizawa_18_32`, `ShopKaruizawa_22_32`, `ShopKaruizawa_26_32`** only. `Karuizawa`
itself, its doors, the room keys, names, lists and staff rows do not change.

## Context

Kyu-Karuizawa Ginza's bakery, jam shop and cocktail lounge all open into the plain `SHOP` floor (`FRONTS`
says `interior='generic'`): white wall, two posters, office shelves, a desk with a till, two plants. Only the
shelf sprite differs. The fronts are three very different buildings: a half-timbered boulangerie with a brick
chimney, a white clapboard cottage with windows of jam jars, and a dark-boarded lounge on a stone dado with a
stone chimney, a brass lantern, a barrel and stacked firewood.

Outcome: each door opens into a room that is that building's inside, as Tanukikoji's, Shinsekai's and
Kanazawa's shops already are: its own wall, floor, counter and furniture, things that answer a bump, and in
the lounge seats, a fire and lamp light at night.

## Approach

- **Three `SHOP_LAYOUTS` rows built by `build_shop`** (`BOULANGERIE`, `JAMSHOP`, `LOUNGE`), the #477 / #478
  pattern. `build_shop` already does everything needed (two-row wall inside the boundary, wall pieces, `kit`,
  `ground`, `hung`, `flags`, `clerk` on closed floor): **no generator code changes, only data**. Same 7x5
  floor, origin (6,5), door column 3, so the arrival cell (9,9), the mat (9,10) and the doors in `Karuizawa`
  stay as they are.
- **Art in `tools/generate_karuizawa_art.py`**, not `generate_house_art.py`: Karuizawa's tool holds its own
  sheet-colour palette (#317) and the fronts' colours are already named there, so each inside is drawn in its
  front's colours (as `gassho-in-*` and `biwa-keep-in-*` live in their town's tool). 21 new sprites,
  `karuizawa-(bakery|jam|lounge)-in-*`. Reused: `home-wood-floor`, `izakaya-in-floor-a/-b`, `lobby-mat`,
  `whisky-in-stool` (oxblood leather and brass: the lounge's door and lantern) and `whisky-in-cask` (the barrel
  on the lounge's step), with their existing seat rule and line.
- **What each room is built round** follows the front. Bakery: the chimney is on the east slope, so the brick
  oven is in the east of the back wall; the baker stands behind a pastry case with the wall of loaves behind
  them. Jam shop: the back wall is shelves of jars, cornice to skirting (the bookshop's idea), a tasting
  table, a postcard rack. Lounge: the chimney is on the west slope, so a stone fireplace fills the west of the
  back wall with two armchairs on a rug under it; a short bar with a back-bar of bottles in the east; the room
  is `lanternLight` (dims at night, the fire, the lanterns and the bottles glow).
- **Lists, names, staff and their lines stay** (`bakery`, `souvenirs`, `lounge`; `SHOP_TYPES`, `SHOP_CLERKS`
  rows untouched but for a comment). The baker and the bartender move behind a closed counter (a bump on the
  counter says their lines as the list opens, #540); the shopkeeper stays on open floor behind hers.

## Changes

### `tools/generate_houses.py`

After `NAKAMISE` (floor cells: `c` column, `r` row; a lower-case letter places nothing):

```python
# Kyu-Karuizawa Ginza's three (issue #562), each the inside of its own front; art: generate_karuizawa_art.py.
# The boulangerie: the wall of loaves behind the baker, who stands on closed boards behind the pastry case (the
# till); the brick oven in the east of the wall, under the front's chimney; a table of baskets; trays and tongs
BOULANGERIE = dict(wall='SsswOow',
                   floor=['___....',
                          'Kkk....',
                          '....Bb.',
                          '.......',
                          'Y......'],
                   door=3, clerk=(1, 0, 'Kk'), back='karuizawa-bakery-in-wall_0_0',
                   ground=lambda c, r: 'karuizawa-bakery-in-floor_0_0',
                   kit={'S': ('karuizawa-bakery-in-wall-shelves_0_0', 3, 2), 'O': ('karuizawa-bakery-in-wall-oven_0_0', 2, 2),
                        'K': ('karuizawa-bakery-in-counter_0_0', 3), 'B': ('karuizawa-bakery-in-breads_0_0', 2),
                        'Y': ('karuizawa-bakery-in-trays_0_0', 1)})
# The jam shop: the back wall is the shelves of jars, two bays alternating; the tasting table, the counter (the
# till) with the shopkeeper behind it, a rack of postcards (1x2, walked behind) and a crate of apples
JAMSHOP = dict(wall='wJwJwJw',
               floor=['.......',
                      '.Tt....',
                      '....Kk.',
                      '.......',
                      'R.....A'],
               door=3, clerk=(5, 1, 'Kk'), back='karuizawa-jam-in-wall-a_0_0',
               ground=lambda c, r: 'home-wood-floor_0_0',
               kit={'J': ('karuizawa-jam-in-wall-b_0_0', 1, 2), 'T': ('karuizawa-jam-in-table_0_0', 2),
                    'K': ('karuizawa-jam-in-counter_0_0', 2), 'R': ('karuizawa-jam-in-postcards_0_0', 1, 2),
                    'A': ('karuizawa-jam-in-apples_0_0', 1)})
# The cocktail lounge: the stone fireplace in the west of the wall, under the front's chimney, two armchairs
# (seats) and a low table on a rug below it; in the east the back-bar, the bartender on closed boards behind the
# bar (the till), two stools and a place to stand; a cask in each front corner; two lanterns over the bar
LOUNGE = dict(wall='FffwBbb',
              floor=['....___',
                     'ATA.Kkk',
                     '....HH.',
                     '.......',
                     'Q.....Q'],
              door=3, clerk=(5, 0, 'Kk'), back='karuizawa-lounge-in-wall_0_0',
              ground=lambda c, r: 'karuizawa-lounge-in-rug_0_0' if c <= 2 and r <= 2
              else f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
              kit={'F': ('karuizawa-lounge-in-wall-fireplace_0_0', 3, 2), 'B': ('karuizawa-lounge-in-wall-backbar_0_0', 3, 2),
                   'K': ('karuizawa-lounge-in-counter_0_0', 3), 'A': ('karuizawa-lounge-in-armchair_0_0', 1),
                   'T': ('karuizawa-lounge-in-table_0_0', 1), 'H': ('whisky-in-stool_0_0', 1), 'Q': ('whisky-in-cask_0_0', 1)},
              hung=[('karuizawa-lounge-in-lantern_0_0', 4, -1), ('karuizawa-lounge-in-lantern_0_0', 6, -1)],
              flags=dict(lanternLight=True))
```

- `SHOP_LAYOUTS`: add `'boulangerie': BOULANGERIE, 'jamshop': JAMSHOP, 'lounge': LOUNGE`. The comment above it:
  `generic` is today's **five** fronts.
- `SHOP_TYPES`: the three Karuizawa rows keep their values; add `# its layout has no S` to each and `#562` to
  the comment.
- `SHOP_FLAVOUR`: add `'karuizawa-bakery-in-counter', 'karuizawa-bakery-in-wall-oven', 'karuizawa-bakery-in-breads',
  'karuizawa-jam-in-counter', 'karuizawa-jam-in-wall', 'karuizawa-jam-in-table', 'karuizawa-lounge-in-counter',
  'karuizawa-lounge-in-wall-fireplace', 'karuizawa-lounge-in-table'`. Not `karuizawa-bakery-in-wall` (it would
  match the shelves, whose front is closed).
- Module docstring, the third-kind paragraph: a sentence each for `BOULANGERIE`, `JAMSHOP`, `LOUNGE`.

What that builds, in room cells (wall rows 3-4, floor (6..12, 5..9), mat and exit (9,10), boundary
`[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]` for all three; `Other` empty; `Over Floor` only
`lobby-mat_0_0` at (9,10)). Sprite names are short for `karuizawa-<room>-in-<name>_0_0`:

| Room | `Collidables` (tile at) | Other layers | `Colliders` | Staff |
|---|---|---|---|---|
| `_18_32` bakery | `wall-shelves` (6,3); `wall` (9,3), (12,3); `wall-oven` (10,3); `counter` (6,6); `breads` (10,7); `trays` (6,9) | `Floor`: `floor` on the 35 cells and (9,10) | rows 3-4; (6..8, 5); (6..8, 6); (10..11, 7); (6,9): 23 | Baker (7,5), tends (7,6) |
| `_22_32` jam | `wall-a` (6 \| 8 \| 10 \| 12, 3); `wall-b` (7 \| 9 \| 11, 3); `table` (7,6); `counter` (10,7); `postcards` (6,8); `apples` (12,9) | `Floor`: `home-wood-floor_0_0` | rows 3-4; (7..8, 6); (10..11, 7); (6,9); (12,9): 20 | Shopkeeper (11,6), tends (11,7) |
| `_26_32` lounge | `wall-fireplace` (6,3); `wall` (9,3); `wall-backbar` (10,3); `armchair` (6,6), (8,6); `table` (7,6); `counter` (10,6); `whisky-in-stool_0_0` (10,7), (11,7); `whisky-in-cask_0_0` (6,9), (12,9) | `Floor`: `rug` on (6..8, 5..7), else `izakaya-in-floor-{'ab'[(x - 6 + y - 5) % 2]}`, (9,10) is `-a`; `Tops`: `lantern` (10,4), (12,4) | rows 3-4; (10..12, 5); (6..8, 6); (10..12, 6); (10..11, 7); (6,9); (12,9): 27 | Bartender (11,5), tends (11,6) |

### `tools/shopfronts.py`

`'karuizawa-shop-bakery': dict(interior='boulangerie')`, `'karuizawa-shop-jam': dict(interior='jamshop')`,
`'karuizawa-shop-lounge': dict(interior='lounge')`.

### `tools/generate_karuizawa_art.py`

A section after `shop_lounge()`, "inside the Ginza's three (issue #562)": 21 builders, 21 `SPRITES` rows
(scale 2, label = the key without `_0_0`), three `GLOW` rows, the docstring's list. `main()` is unchanged.
The tool's rules hold (`karuizawa-art.test.js` reads the source): keep the two import lines as they are; every
`rgb('...')` is a GuttyKreum sheet colour (every `house_look.RAMPS` tone is one; `904a37` and `f6a583` are,
for the terracotta); 32px a cell on `canvas(w, h)`, doubled; light from the upper left; at most 32 colours a
sprite and none over half of it; none of `f6dc8c fff4d6 f9c22e f0a843 ffd27a`. Prefer rectangles, straight
lines and points (a curve can differ between Pillow versions); reuse `loaf`, `stone_course`, `lettering`,
`pane`, and the jar of `jam_shelves` and the bottle of `shop_lounge` (pull each into a small helper, the
fronts' pixels unchanged).

**fill** = fills its cells, no clear pixel, no outline, tiles with its neighbours. **stands** = drawn on a clear
ground and finished with `outline(im, INK)`. In one room every wall piece carries the plain wall's top beam and
skirting on the same rows, so the pieces join (the oven's and the fireplace's chimney breasts run over them).

| key (`karuizawa-…_0_0`) | cells | what it is |
|---|---|---|
| `bakery-in-floor` | 1x1 fill | terracotta quarry tiles, four to a cell, two face tones alternating tile by tile (`ce6a42`, `d16b56`), joints `aa4d31`, a worn fleck `f6a583` |
| `bakery-in-wall` | 1x2 fill | the front's half-timbering from inside: a `TIMBER` beam, cream `PLASTER` in two tones, a post on the left seam, a rail, a boarded dado, a skirting |
| `bakery-in-wall-shelves` | 3x2 fill | the same wall carrying three timber shelves of bread: boules and batards (`loaf`), a basket of upright baguettes, an apple pie as in the front's window |
| `bakery-in-wall-oven` | 2x2 fill | a `BRICK` chimney breast in courses (the front's chimney), a stone lintel over an arched mouth, an iron door ajar on embers (`EMBER`, `RED_HI`), a peel leaning beside it |
| `bakery-in-counter` | 3x1 stands | a pastry case: timber frame, a glazed front with croissants and tarts on two shelves (drawn over `pane`, as the front's window), a pale top, a small brass till on its east end |
| `bakery-in-breads` | 2x1 stands | a trestle table: a basket of baguettes standing, a basket of round loaves, a chalk price card |
| `bakery-in-trays` | 1x1 stands | a stand with a stack of trays and a jar of tongs |
| `jam-in-wall-a`, `-b` | 1x2 fill | one builder, `jam_wall(which)`: a `MOSS` cornice, white-painted uprights on the seam, four shelves of jars on boards, a `MOSS_LO` skirting. `a`: small jars cycling `JAMS`, white and gold lids. `b`: tall jars, bottles of juice, cream tins, a hanging price tag |
| `jam-in-counter` | 2x1 stands | white clapboard front under a timber top with `MOSS` trim; a roll of wrapping paper, a ribboned jar, the till on the east half |
| `jam-in-table` | 2x1 stands | the tasting table: a red-and-white checked cloth (2px squares), open jars with spoons in them, a plate of crackers |
| `jam-in-apples` | 1x1 stands | the front's crate of apples |
| `jam-in-postcards` | 1x2 stands | a wire spinner rack on a round foot, rows of cards as small blocks of blue (the falls), gold (the larches) and green |
| `lounge-in-wall` | 1x2 fill | the front from inside: a dark beam, upright `DUSK` boards with a seam every 4px, the stone dado (`stone_course`) from about row 44, a skirting |
| `lounge-in-wall-fireplace` | 3x2 fill | a stone chimney breast the height of the wall over the middle two cells, a timber mantel with two brass candlesticks, the hearth dark with logs and a fire (`EMBER`, `RED_HI`, `GOLD`, `GOLD_HI` tips), split logs stacked in a niche at one side, the lounge wall either side |
| `lounge-in-wall-backbar` | 3x2 fill | a timber frame round a dark mirror (`pane`), two shelves of bottles (the front's bottles: green, red, indigo, gold glass, cream labels), upturned cocktail glasses (`ICE`), cupboards at the dado's height |
| `lounge-in-counter` | 3x1 stands | a dark timber bar: a lit top edge, a panelled front, a brass foot rail; on it a shaker, the front's cocktail glass with its cherry, a small brass till at the east end |
| `lounge-in-armchair` | 1x1 stands | a wing chair seen from the front in `OXBLOOD` leather, brass studs, dark feet; the proportions of `devhouse-armchair_0_0` so the same pose sits in it |
| `lounge-in-table` | 1x1 stands | a low round timber table: a candle in a glass, a dish of nuts |
| `lounge-in-rug` | 1x1 fill | an oxblood weave in alternating rows of two reds with a small `GOLD_LO` motif |
| `lounge-in-lantern` | 1x2, hung | the front's brass lantern on a chain from the top edge (x 15-16) to its cage on rows 38-52, nothing below row 54; outlined |

`GLOW` (the room is `lanternLight`, so only the lounge's show; move a spot if the art moved, keep it on the
sprite and `r` at most 2.5):

```python
'karuizawa-lounge-in-wall-fireplace_0_0': [{'x': 1.5, 'y': 1.45, 'r': 1.4, 'ry': 1.0, 'color': 0xff9a4a, 'a': 0.7,
                                            'pulse': {'period': 2600, 'depth': 0.25}}],
'karuizawa-lounge-in-lantern_0_0': [{'x': 0.5, 'y': 1.45, 'r': 1.4, 'color': GLOW_AMBER, 'a': 0.6}],
'karuizawa-lounge-in-wall-backbar_0_0': [{'x': 1.5, 'y': 0.8, 'r': 1.6, 'ry': 0.8, 'color': WARM, 'a': 0.45}],
```

Look at every sprite in its room (`play.js render`) and beside its front (`--preview`), and redraw until it
reads: the tests hold the recipe, not the taste.

### `src/utils/Interactions.js`, `src/utils/Seats.js`

- A venue rule beside the whisky bar's, under a `#562` comment:
  `{ kind: 'venue', group: 'shop', pattern: /^karuizawa-(bakery|jam|lounge)-in-counter/, footprint: true, room: 'venue' }`.
- Flavour rules beside Karuizawa's (`footprint: true`; lower case, at most 100 characters):

| kind | pattern | say |
|---|---|---|
| `bakery-oven` | `/^karuizawa-bakery-in-wall-oven/` | `the oven door ticks as it cools. the first loaves went in at four this morning` |
| `bakery-breads` | `/^karuizawa-bakery-in-breads/` | `baguettes, boules, a walnut loaf still warm. the crust crackles if you listen close` |
| `bakery-trays` | `/^karuizawa-bakery-in-trays/` | `a stack of trays and a jar of tongs. you click the tongs twice. everybody does` |
| `jam-shelves` | `/^karuizawa-jam-in-wall/` | `strawberry, blueberry, apricot, rhubarb, and one labelled only mountain. you want them all` |
| `jam-tasting` | `/^karuizawa-jam-in-table/` | `open jars and very small spoons. you try the apricot. then, to be fair, the others` |
| `jam-apples` | `/^karuizawa-jam-in-apples/` | `apples from down the valley, cold and sharp. next month they are jam` |
| `jam-postcards` | `/^karuizawa-jam-in-postcards/` | `postcards: the falls, the larches, a chapel in the woods. none of the corn stall` |
| `lounge-fire` | `/^karuizawa-lounge-in-wall-fireplace/` | `larch logs, split small. the fire ticks and settles. your face is warm, your back is not` |
| `lounge-table` | `/^karuizawa-lounge-in-table/` | `a dish of nuts and a candle between the armchairs. nobody is in a hurry here` |

  No rule for the plain walls, the bakery's shelves or the back-bar (no side of them can be walked to: lint
  `flavour-no-front`).
- `Seats.RULES`: the armchair row becomes `/^(devhouse|karuizawa-lounge-in)-armchair_/` (kind `armchair`,
  `face: 'down'`, `dy: -8`), its comment naming the lounge. Look at the pose in the browser; give the lounge
  its own row only if `dy` must differ.

### Regenerate (in this order)

```bash
python3 tools/generate_karuizawa_art.py
python3 tools/generate_houses.py --shops Karuizawa      # built ShopKaruizawa_18_32 / _22_32 / _26_32
python3 tools/config_to_tiled.py Karuizawa ShopKaruizawa_18_32 ShopKaruizawa_22_32 ShopKaruizawa_26_32
node tools/play.js lint Karuizawa ShopKaruizawa_18_32 ShopKaruizawa_22_32 ShopKaruizawa_26_32   # 0 errors, 0 warnings
node tools/play.js render ShopKaruizawa_18_32 /work/media/562-bakery.png                       # and the other two
```

Expected `git status`: `config.json`, the three `tiled/shopkaruizawa_*.tmj`, 21 new PNGs, the hand edits. In
`config.json` only the three rooms, 21 `spriteMetadata` / `tileNames` entries and the tail of `tilePalette`
change; `rooms.Karuizawa` and `tiled/karuizawa.tmj` show no diff, and neither does an existing PNG (restore
one that changed in bytes only). Nothing outdoors moves, so the world map is not rebuilt unless
`check_generators.py` says `make_worldmap` drifted (`python3 tools/make_worldmap.py --pil`).

### Docs and comments

- `docs/landmarks-and-towns.md`: Karuizawa (the Ginza table and its paragraph: what is behind each door; the
  art tool draws the insides too) and "Shop floors" (the "And to Karuizawa" sentence names the three floors;
  the layouts bullet gains `BOULANGERIE`, `JAMSHOP`, `LOUNGE` with their sprites, bumps, seats and the
  lounge's `lanternLight`; the staff-cells sentence: the baker (1,0) and the bartender (5,0) on closed floor).
- `docs/shop-and-economy.md` L25: the three counters among the shop-floor counters.
- `docs/generators-and-checks.md` L136: "the five fronts".
- `docs/buildings-and-street-props.md`, the indoor glow sentence (L156): the lounge's fire, lanterns and back-bar.
- `tools/check_generators.py` L125 comment and `tools/tests/karuizawa-art.test.js` header: the tool also draws
  the three insides (#562).

## Data and interfaces

- `config.json`: the three rooms rebuilt under the same keys, names, `shopMenu` and `shop` markers; the lounge
  gains `lanternLight: true`; 21 `spriteMetadata` (three with `glow`) and `tileNames` entries; new keys
  appended to `tilePalette`, nothing reordered.
- New layout keys `boulangerie`, `jamshop`, `lounge`; nine interaction kinds; one widened seat pattern. No new
  item, venue, save key or source file.

## Tests

New `tools/tests/karuizawa-shops.test.js` (model: `kanazawa-whisky-bar.test.js`, `bookshop.test.js`):

1. **Tables.** The three `FRONTS` rows and `SHOP_LAYOUTS` keys as above; none in `SHOP_BUILDERS`.
2. **Rooms.** For each: name, `interior`, `shopEnabled === false`, `shopMenu`, marker, the boundary, one
   transporter `[9, 10, 'Karuizawa', x, 33, hidden]`; `Collidables`, `Tops`, `Other`, `Over Floor`, the 36
   non-void `Floor` tiles and `Colliders` exactly as the table; the staff's cell, `tends`, `staff`,
   `stationary`. `lanternLight === true` only in the lounge. No `office-` key but the void in any of them.
3. **Bumps and seats.** Each counter matches `{kind: <menu>, group: 'shop', footprint: true}` in its room and
   `null` in `Karuizawa`; the nine flavour kinds, each line lower case and at most 100 characters; the plain
   walls, the bakery's shelves and floor, the back-bar, the rug, the lantern and the armchair match nothing.
   `Seats.match('karuizawa-lounge-in-armchair_0_0')` is `armchair`, `face: 'down'`; each stool has a counter
   cell above and a free cell below; each armchair a free cell above and below.
4. **Played** (the world model, as `shop-clerks.test.js` walks a shop): in from (x,33), every free cell of each
   room is reached; a bump from below on each counter is its `shop/<menu>`; in the lounge a step onto a stool
   then north is `shop/lounge`.
5. **Light.** `DayNight.gradeFor(lounge, 'night')` is `LANTERN_NIGHT`, `null` by day, and `null` at night for
   the other two; `Glows.spotsFor` gives the fireplace, the lantern and the back-bar one spot each.
6. **Art.** The `spriteMetadata` keys matching `/^karuizawa-(bakery|jam|lounge)-in-/` are exactly the 21. Each:
   size (64px a cell), `frameCount`, anchors `1 / (2w)`, `1 / (2h)`, `tileNames`, pixel-doubled, alpha 0 or
   255, every colour a GuttyKreum sheet colour (the `sheets()` loader of `karuizawa-art.test.js`), at most 32
   colours, none over half, none of the five lit yellows. The ten fills have no clear pixel; on the other
   eleven every opaque pixel beside a clear one is `0a1627`.

Edit:

- `karuizawa.test.js` (~L418): the counter bumped is each room's own key, not `office-counter2_0_0`.
- `shopfronts.test.js` L134: `onGeneric` loses the three Karuizawa fronts (five remain).
- `shop-clerks.test.js`: `Bakery · Karuizawa` and `Lounge · Karuizawa` move from `CLERKS` to the `STAFF`
  additions (`[['Baker', 'sam']]`, `[['Bartender', 'xander']]`: behind a closed counter they are not walked up
  to); `serverRow` (L148) uses `family="heiwa-shop-sake"`, a front still on the plain floor.
- `seats.test.js`: `['karuizawa-lounge-in-armchair_0_0', 'armchair', 'down', false]` in `families`.
- Anything else the full run shows pinning these rooms: fix the pin, never loosen it.

While working: `node tools/test_game.js karuizawa shop seats glows houses extras whisky`. Once, before the commit:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # the art tool, generate_houses, config_to_tiled, shopfronts
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # tools/browser/README.md, "A slow machine"
```

In a browser (`node tools/browser/serve.js start`, a throwaway script on `tools/browser/browser.js`,
`serve.js stop` after), at 1280x720 with keys and at 844x390 and 390x844 with touch
(`?notitle=1&nointro=1&date=2025-11-02` is a Karuizawa day; the Ginza's doors are (18 | 22 | 26, 32)): walk in
through each door; bump every counter from the floor (the staff's lines, then BAKERY / OMIYAGE / LOUNGE; buy
one thing in each), the oven, the bread table, the trays, the jar wall, the tasting table, the apples, the
postcards, the fire, the low table and a cask; sit in each armchair; get on a stool and press up; leave by
each mat onto (x,33). Once more in the lounge with `&tod=night`: the room is dimmer, the fire swells, the
lanterns and bottles glow. Save a screenshot of each room at each size, a seat, an open list and the night
lounge to `/work/media/` and look at them: wall pieces join, staff read as behind their counters, the seated
player sits in the chair, nothing is cut off, each room reads as its front.

## Risks and open questions

- **The art is the bulk** (21 sprites, about as many as three earlier single-room tickets) and is judged by
  eye. If time runs short, draw less on a sprite rather than dropping one: the layouts, tests and lines name
  all 21.
- **Phones**: a two-row wall inside the boundary makes the room taller than a landscape phone's view, so the
  camera follows the player and the wall shows whole only from the upper rows (#481, as in the whisky bar).
  Report what the screenshots show; do not work round it here.
- **A held key from the street** walks column 3 to the back wall: in the jam shop that reads the jar line (as
  the bookshop's wall does); the other two end on plain wall.
- **Map data is serial.** Another change that rebuilds Karuizawa's shops or appends to `tilePalette` conflicts
  in `config.json`: whichever lands second re-runs the "Regenerate" block instead of merging by hand.
- **Not changed on purpose**: what each shop sells (the bakery's list is shared with Asahikawa's) and the room
  name `Souvenirs · Karuizawa`. Either is a one-line follow-up if the owner wants it.
- No open question blocks this.
