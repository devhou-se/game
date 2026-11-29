# 475: Kanazawa, a teahouse room behind each Higashi Chaya door

All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `663e8ade`. Read from the
code; the four doors were confirmed to open with a read-only call of `find_houses`, nothing was built.

## Context

Kanazawa's teahouse row is four buildings, `kanazawa-chaya-a`, `-b`, `-a`, `-b` at (4,15), (8,15), (12,15),
(16,15) (`generate_kanazawa.py` L130-132), doors at (5,18), (9,18), (13,18), (17,18) over the paved lane (row 19).
All four are shut: `tools/shopfronts.py` `FRONTS` says `no interior yet (#458)` for both families, and neither
has a `roomgen.SHOP_DOORS` row. The prefabs already carry the door (`make_prefabs.py` L470-471,
`building(4, 4, door=1)`: cell (1, 3) of the sprite, under the noren).

Outcome: each of the four doors opens into a teahouse room in the house look: tatami, a low table with
cushions round it, a sunken hearth with its kettle under a tea shelf, a gold folding screen, a shamisen. Not
the `SHOP` floor. Station, Nagamachi and the castle are not touched: the town generator is not edited and
`generate_kanazawa.py` is not run.

## Approach

**A room of its own on the shop floor's shell**, as Susukino's karaoke bar is (`build_bar`, `SHOP_BUILDERS`):
`build_shop`'s kit cannot lay cushions (flat, walked over), a two-row wall or a piece that stands against it.
One builder, `build_chaya`, on `SW`x`SH` (7x5) at the same origin and door column, with a two-row back wall
inside the boundary (`view=True`).

**Two layout keys, one each**: `kanazawa-chaya-b` (cream noren, red crest) is `chaya-bengara`, the red-walled
room on green tatami; `kanazawa-chaya-a` (indigo noren) is `chaya-gunjo`, the ultramarine room on gold tatami,
the same room mirrored. Both colours are what Higashi Chaya's guest rooms are painted. One shared key would
put four identical rooms side by side; with two the row reads blue, red, blue, red, as the noren do outside.
Say so in the commit.

**Reuse the home kit where a teahouse has the same thing, draw what it does not have.** Tatami, cushions,
the tokonoma, the shoji, the paper lamp, the entry stone, the step board and the doormat are
`generate_house_art.py`'s `home-*` sprites, already in the house look. Seven new `chaya-in-*` sprites are
drawn in the same tool with `house_look`: the two earthen walls, the gold screen, the tea shelf, the hearth,
the lacquer table, the shamisen. The new walls take the home kit's `wall_frame` (beam, rail, skirting), so
they join the tokonoma and the shoji.

**The table serves tea.** Every `Shop<Town><n>` room has a `shopMenu`, and `SHOP_TYPES` needs a list id for
the room's marker. New list `teahouse` (TEAHOUSE): Green Tea, the one tea in the catalogue, bought by a bump
on the low table (precedent: `tasting`, a Highball and nothing else; MOS's tables). No new catalogue item: a
matcha of its own means an icon, an effect and the energy balance, which this ticket does not ask for. The
hearth, the screen and the shamisen each say a line. Cushions stay flat and are not seats
(`docs/architecture.md`: "the kotatsu, tables and zabuton are deliberately not seats").

## Changes

### `tools/generate_house_art.py`

A section after the crab shop, "the Higashi Chaya teahouses of Kanazawa (issue #475)", seven builders and
seven `SPRITES` rows; the module docstring lists them. Drawn at 32px a cell with `hl` helpers, rectangles and
pixels only, in `hl.RAMPS` tones and `TIMBER` (none is a `SWAP` key, so the save leaves them), lit from the
upper left, no `f3d890`. Everything that stands keeps the outer pixel free and ends with `hl.outline(im)`.

| key (`_0_0`) | cells | what it is | `tileNames` |
|---|---|---|---|
| `chaya-in-wall-bengara` | 1x2 | earthen wall: `hl.scanlines` of two neighbouring red-brown tones (`aa4d31`, `904a37`), a row of `8a3a22` under the beam and under the rail, then `wall_frame(d)`. Flat, fills its cells, no outline | `chaya-in-wall` |
| `chaya-in-wall-gunjo` | 1x2 | the same function in blue (`314b8e` with a neighbouring tone, `172459` for the shadow rows) | `chaya-in-wall` |
| `chaya-in-byobu` | 2x2 | a four-panel folding screen standing in a zigzag: gold ground in `a7843b` / `c6a663` (alternate panels, for the folds), a pine bough and a red sun painted across it, a dark lacquer frame. Its foot is the lower row | `chaya-in-byobu` |
| `chaya-in-shelf` | 1x2 | the tea shelf: timber, lacquer caddies, tea bowls, a bamboo whisk and ladle, a water jar at its foot | `chaya-in-shelf` |
| `chaya-in-ro` | 1x1 | the hearth cut into the tatami: a black lacquer frame, ash, charcoal glowing in red tones, an iron kettle on it, a wisp of steam | `chaya-in-ro` |
| `chaya-in-table` | 2x1 | a low lacquer table, black with a vermilion edge: two bowls of matcha, a plate of sweets | `chaya-in-table` |
| `chaya-in-shamisen` | 1x2 | a shamisen upright on its stand: pegs and neck in the upper cell, the skin-covered body and the plectrum in the lower | `chaya-in-shamisen` |

The walls use `canvas(1, 2)` (it returns `im, d`) so `wall_frame(d)` can be drawn over the `hl` face.
`PLASTER`, `SWAP` and the shared constants are not changed (`generate_devhouse_art.py` draws with them).
Look at the result beside the home kit: `--preview out.png`, and the rooms with `play.js render`.

### `tools/generate_houses.py`

After `BAR_FLAVOUR` (L300), the layouts, read like `BAR`:

```python
# wall:  w the earthen wall (the layout's `earth`)   Aa the tokonoma (2 wide)   s a shoji
# floor: . free   z a cushion (flat, walked over)   Tt the low table (2x1, the till)   R the hearth   L a paper lamp
#        against the wall, on the first row (the top over the wall's lower half): S the tea shelf   Bb the gold screen (2 wide)
#        M the shamisen (1x2: it stands on this cell, its top over the row above)
CHAYA = {
    'chaya-bengara': dict(wall='wAawwsw', floor=['S..Bb.L', 'R.zz...', '.zTtz.M', '..zz...', '.......'], door=3,
                          earth='chaya-in-wall-bengara_0_0', tatami='home-tatami-green',
                          cushions=('home-zabuton-indigo_0_0', 'home-zabuton-green_0_0')),
    'chaya-gunjo': dict(wall='wswwAaw', floor=['L.Bb..S', '...zz.R', 'M.zTtz.', '...zz..', '.......'], door=3,
                        earth='chaya-in-wall-gunjo_0_0', tatami='home-tatami-gold',
                        cushions=('home-zabuton-red_0_0', 'home-zabuton-green_0_0')),
}
CHAYA_WALL = {'A': ('home-tokonoma_0_0', 2), 's': ('home-wall-shoji_0_0', 1)}
CHAYA_FURNITURE = {'T': ('chaya-in-table_0_0', 2), 'R': ('chaya-in-ro_0_0', 1), 'L': ('home-andon_0_0', 1)}
CHAYA_AT_WALL = {'S': ('chaya-in-shelf_0_0', 1), 'B': ('chaya-in-byobu_0_0', 2)}
CHAYA_STANDS = {'M': 'chaya-in-shamisen_0_0'}
# the shamisen answers a bump too, but it stands on the floor: play.js lint (flavour-no-front) holds its front
CHAYA_FLAVOUR = ('chaya-in-table', 'chaya-in-ro', 'chaya-in-byobu')
```

`build_chaya(name, host, front, family)`, after `build_bar`, same shape:

- `spec = CHAYA[shopfronts.interior(family)]`; `Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)`; assert the
  wall and floor fit.
- Floor: `f"{spec['tatami']}_{'w' if (c + r) % 2 == 0 else 'e'}"` (as `build_interior`), then
  `it.put('Floor', door, SH - 1, 'home-agari_0_0')`: the step board on the arrival cell.
- Wall: walk `spec['wall']` left to right, a piece per upper-case letter or `w`
  (`CHAYA_WALL.get(ch, (spec['earth'], 1))`, skipping the cells a wide piece covers), then
  `it.back_wall(pieces, 2, view=True)`.
- Floor rows: `z` -> `it.put('Over Floor', c, r, spec['cushions'][i % 2])`, `i` counting cushions in reading
  order; `CHAYA_FURNITURE` -> `it.prop(key, c, r, w)`; `CHAYA_AT_WALL` (assert `r == 0`) ->
  `it.stand(key, c, 0, w)`; `CHAYA_STANDS` -> `it.stand(key, c, r)`.
- Way out: `it.doorway(door, host, front, n=1, mat='home-genkan_0_0')`, then
  `it.put('Over Floor', door, SH, 'home-doormat_0_0')` (the houses' sign for the way out).
- `it.room(name, shopEnabled=False, shopMenu=menu)`; `check_interior(name, it, flavour=CHAYA_FLAVOUR, wide=())`.

Tables:

- `SHOP_BUILDERS = {'bar': build_bar, 'chaya-bengara': build_chaya, 'chaya-gunjo': build_chaya}`.
- `SHOP_TYPES`: `'kanazawa-chaya-a'` and `'kanazawa-chaya-b'`, both
  `('Teahouse', 'teahouse', 'office-shelf-drinks_0_0')` (the shelf is unused, as the bar's), under a
  `# Kanazawa (issue #475)` comment. Four of one type in the town, so they are named "Teahouse · Kanazawa 1..4".
- Module docstring, the third-kind paragraph: add Kanazawa's teahouses to the list of fronts and one sentence on
  the two `CHAYA` rooms beside the `BAR` one.

### `tools/roomgen.py`, `tools/shopfronts.py`

- `SHOP_DOORS` (L72): add `'kanazawa-chaya-a_0_0': [(1, 3)], 'kanazawa-chaya-b_0_0': [(1, 3)]`. They match the
  prefab doors; `shopfronts.door_sprites()` asserts it. Being in `OWNED_DOORS`, the doors are kept through a
  rebuild of the town by `save_config`, as the houses' are.
- `FRONTS`: `'kanazawa-chaya-a': dict(interior='chaya-gunjo')`, `'kanazawa-chaya-b': dict(interior='chaya-bengara')`.
  The whisky bar's row stays.

### `src/utils/Interactions.js`, `src/Shop.js`

After the CoCo `venue` rule (L33), with a comment naming #475:

```js
{ kind: 'venue', group: 'shop', pattern: /^chaya-in-table/, footprint: true, room: 'venue' },
{ kind: 'tea-hearth', group: 'flavour', pattern: /^chaya-in-ro/, footprint: true, say: 'the iron kettle murmurs over the charcoal. the old name for that sound is wind in the pines' },
{ kind: 'gold-screen', group: 'flavour', pattern: /^chaya-in-byobu/, footprint: true, say: 'a folding screen in kanazawa gold leaf, beaten so thin a breath would carry it off' },
{ kind: 'shamisen', group: 'flavour', pattern: /^chaya-in-shamisen/, footprint: true, say: 'a shamisen on its stand, tuned and waiting. the geiko is out. you leave it be' },
```

`Shop.VENUES` (after `lounge`): `teahouse: { title: 'TEAHOUSE', sells: i => i.id === 'green-tea' }`, with a
comment (the Higashi Chaya teahouses, a `Shop<Town><n>` room's `shopMenu`, over the low table; no stamp, no
fish bought).

### Regenerate (in this order)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Kanazawa
python3 tools/config_to_tiled.py ShopKanazawa1 ShopKanazawa2 ShopKanazawa3 ShopKanazawa4 Kanazawa
node tools/play.js lint Kanazawa ShopKanazawa1 ShopKanazawa2 ShopKanazawa3 ShopKanazawa4
```

Expected from the second: four `built` lines, `ShopKanazawa1` (5,18) and `3` (13,18) the gunjo room, `2` (9,18)
and `4` (17,18) the bengara room, none skipped. Nothing outdoors changes to the eye, so the world map should
not need a rebuild; if `check_generators.py` says `make_worldmap` drifted, run `make_worldmap.py --pil`.

### Tests

- New `tools/tests/kanazawa-teahouses.test.js`, on the model of `karaoke-bar.test.js`:
  1. **Rooms.** The rooms whose `shop` marker is `{host: 'Kanazawa', type: 'teahouse'}` are exactly
     `ShopKanazawa1..4` (found by marker, so the whisky bar's room of #477 does not break it), named
     "Teahouse · Kanazawa 1..4", `interior`, `shopEnabled === false`, `shopMenu === 'teahouse'`, marker door =
     the four doors in order. Each: boundary `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`, one
     transporter `(9,10)` hidden to `Kanazawa (door x, 19)`; Kanazawa has a hidden transporter on the door to
     `(9,9)` and no collider there. For room 1 (gunjo) and room 2 (bengara): the whole `Collidables` map, the
     `Over Floor` map (six cushions alternating the layout's two colours, the doormat at `9,10`), the colliders,
     the floor (36 cells: tatami `_w`/`_e` by `(x + y)` parity from (6,5), `home-agari_0_0` at `9,9`,
     `home-genkan_0_0` at `9,10`), and every non-void tile is `chaya-in-*` or `home-*`. Rooms 3 and 4 have the
     layers of 1 and 2.
  2. **Bumps.** `chaya-in-table_0_0` matches `{kind: 'teahouse', group: 'shop', footprint: true}` in the room and
     `null` on the street (`cfg.rooms.Kanazawa`); the hearth, screen and shamisen are `flavour` with a
     lower-case line of at most 100 characters; the walls, the shelf, `home-andon`, `home-tokonoma`, a cushion
     and the doormat match nothing; `Seats.match` is `null` for every `chaya-in-*` key.
  3. **The list.** `VENUES.teahouse` sells `['green-tea']`, title `TEAHOUSE`; a Green Tea bought with
     `shopWith` in `ShopKanazawa1` costs 160, is saved, and gives no stamp.
  4. **Art.** The `chaya-in-*` keys of `spriteMetadata` are the seven; each PNG has the size above x64, metadata
     `{frameCount: 1, anchorX: 32 / w, anchorY: 32 / h}`, its `tileNames` label, a palette slot; pixels doubled,
     alpha 0 or 255, every colour in a GuttyKreum sheet, no `f3d890`, no colour over half the opaque pixels.
     The two walls have no clear pixel and 4 to 12 colours; the other five have an ink (`0a1627`) silhouette
     and 8 to 16 colours (the screen 8 to 24).
  5. **Tables.** `shopfronts.py` text has the two `interior=` rows; `roomgen.py` text has the two door rows.
- `tools/tests/kanazawa.test.js`, "buildings are solid" (L225-249): a third exception beside `doorway` and
  `lobbyDoor`, a teahouse's door: key `/^kanazawa-chaya/`, the cell `(x + 1, y + h - 1)`, the lane walkable below
  it, a hidden transporter there into a room whose `shop.host` is this room; push it to `opened`, and extend the
  expected list with the four (`Kanazawa kanazawa-chaya-a_0_0 5,18`, `... 13,18`, `kanazawa-chaya-b_0_0 9,18`,
  `... 17,18`), compared sorted. The comment above it says so.
- `shopfronts.test.js` and `hud-phone-layout.test.js` need no edit ("Teahouse" is 8 characters and counts down
  on both phones); they must still pass.

### Docs

- `docs/landmarks-and-towns.md`: the Kanazawa bullet (L291-303: the four teahouses are entered,
  `ShopKanazawa1..4`, `generate_houses.py --shops Kanazawa`, which room is which); the Hokuriku build order
  (L326-330: the `--shops` run and the four rooms in the `config_to_tiled.py` list); "Shop floors" (L1211-):
  an "And to Kanazawa (#475)" sentence, and in "A room of its own" the two `CHAYA` rooms, their keys, the
  reused home kit, the seven sprites, what the table, hearth, screen and shamisen do.
- `docs/shop-and-economy.md`: a row in the bump table for the teahouse's low table and its `teahouse` list,
  and the three pieces that say a line.

## Data and interfaces

- `config.json`: four new rooms `ShopKanazawa1..4` (marker `shop: {host, door, type: 'teahouse'}`), four hidden
  transporters and four colliders fewer in `Kanazawa`, seven `spriteMetadata` / `tileNames` entries, and the
  new keys appended to `tilePalette` (by `roomgen`, as they are first placed; nothing reordered).
- `tiled/shopkanazawa1..4.tmj` new, `tiled/kanazawa.tmj` re-seeded; seven PNGs in `assets/sprites/`.
- New layout keys `chaya-bengara`, `chaya-gunjo`; new list id `teahouse`; new interaction kinds `tea-hearth`,
  `gold-screen`, `shamisen`. No save-file change (Green Tea is an existing item).
- Rooms touched, for the summary: `Kanazawa` (doors only), `ShopKanazawa1..4`.

## Tests

While working: `node tools/test_game.js teahouses kanazawa shopfronts karaoke hud-phone stale-interiors`.
Once, before the commit:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # includes shopfronts; needs the image's Pillow
python3 tools/sync_cities.py --check
node tools/play.js lint Kanazawa ShopKanazawa1 ShopKanazawa2 ShopKanazawa3 ShopKanazawa4
node tools/browser/regress.js              # REGRESS_TIME_SCALE=3 in the container (tools/browser/README.md)
```

In a browser (`node tools/browser/serve.js start`, a throwaway script on `tools/browser/browser.js`, `stop`
after): at 1280x720 with keys, and at 844x390 and 390x844 with touch, stand on the lane under each of the
four doors, walk up through it, walk every free cell's row, bump the table (TEAHOUSE opens, buy a tea), the
hearth, the screen and the shamisen, walk behind the shamisen's neck, leave by the mat and land on the lane.
Look at a screenshot of each dress at each size (saved to `/work/media/`): the walls join the tokonoma and
shoji with no seam, the screen and shelf sit on the wall, nothing is cut off, the HUD reads "Teahouse".

## Risks and open questions

- **Phone landscape**: a two-row wall inside the boundary does not show at 844x390 while the player is on the
  lower rows. That is the open #481 (the karaoke bar has it too); this room inherits it and its fix. Report
  what the screenshot shows, do not work round it here.
- **Room keys**: #477 opens the whisky bar (door (10,28)) in the same town. The teahouses sort first, so they
  are `ShopKanazawa1..4` whichever lands first and the bar is `5`; if #477 lands first as `ShopKanazawa1`,
  this ticket's regeneration renames it and its tests and docs need the new key (#482 / #487 are about that).
- **Blog spot**: "the Higashi Chaya teahouse row" is (14,19), beside the cell you step out on from the third
  door (13,19), not on it; Damian stands there on 2025-11-07. `find_houses` does not skip the door for it, and
  `test_blog_to_npc.py` must still pass; if it objects, move the landmark's offset, not the door.
- **Art is the bulk.** The seven sprites are judged by eye against the home kit and the sheets; the tests hold
  only the recipe. If the mixed kit reads wrong in the room (the home wall frame against the new earth
  colours), adjust the new sprites, not the home kit.
- **Green Tea is a bottle** in the list's icon. Accepted here; a matcha item is a follow-up for the owner to ask for.
