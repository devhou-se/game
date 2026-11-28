# 372: Susukino's karaoke bar gets its own bar interior (ShopSapporo4)

Part 3 of 4 of #363. Commit the implementation as `gamev2: ... (#372)`. Rooms touched: `ShopSapporo4` only.

**Base.** This is written for, and was run on, `origin/master` at `462b4e71`. The Workshop branch was cut 44
commits before that (`435c43da`), and the generated `config.json` cannot be merged across them: this change
appends to the tail of `tilePalette`, which master has grown by 54 since. So implement on current master:
if `git merge-base --is-ancestor origin/master HEAD` fails, bring the branch up to it first
(`git merge origin/master`; only this file is ahead of the old base, so it merges clean), and if a sibling
lands while you work, merge again and re-run the generated-files block instead of merging `config.json` by
hand. If you may not do that, the design still applies to the old base with two differences (the venue rule
there is `/^office-counter2/`; `generate_house_art.py` rewrites the bytes of all 45 existing PNGs, not one);
say in your summary that the generated files must be rebuilt on master.

## Context

`ShopSapporo4` (`Karaoke bar · Sapporo`, behind `susukino-karaoke` at Sapporo (39,42), door (40,46)) is the
shared shop floor of `tools/generate_houses.py` (`SHOP`): a white konbini wall, two drinks shelves, an office
counter, two plants (`/work/media/372-design-before.png`). Nothing in it says bar or karaoke.

It becomes a dark bar: a wall of bottles over a counter with a stool, a karaoke screen, a microphone stand, a
speaker, a low table and a sofa, drawn in the house look (`tools/house_look.py`; "House look: GuttyKreum" in
`gamev2/docs/generators-and-checks.md`). What stays exactly as it is: the room key, its name, `interior`,
`shopEnabled: false`, `shopMenu: 'bar'`, its `shop` marker `{host: 'Sapporo', door: [40, 46], type: 'bar'}`,
its one hidden exit `(9,10) -> Sapporo (40,47)`, the list (`Shop.VENUES.bar`: Highball, Nama Beer, Edamame),
the room `Sapporo`, and `ShopSapporo1..3`. No catalogue change.

**A prototype of this whole design was built and played in a scratch copy of master; it is the target.** Look
at it first, in `/work/media/`: `372-design-prototype-room.png` (the room), `-sprites.png` (the 12 sprites),
`-desktop.png`, `-desktop-list.png`, `-phone-portrait.png`, `-phone-landscape-list.png` (in the browser),
`-seat-stool.png`, `-seat-sofa.png` (sitting). The generator code and the art builders below are the
prototype's, verbatim; with them every check listed under Tests passed.

## Approach

- **A room of its own, `BAR`, beside the layouts `SHOP` and `RAMEN`**, built by `build_bar` and chosen per
  shopfront family (`SHOP_BUILDERS`). Not a third row of `SHOP_LAYOUTS`: those are keyed by list and all
  built by `build_shop` from konbini furniture on a one-row white wall, and this room shares none of that
  (and the siblings' rooms cannot be keyed by list: three fronts sell `souvenirs`). It keeps the shop floor's
  size (`SW` x `SH` = 7x5), origin (`SX`, `SY` = 6, 5) and door column (3), so the exit cell, the arrival
  cell and the street door are the ones already in `Sapporo`: the host room is rewritten byte for byte the
  same. `SHOP`, `RAMEN`, `SHOP_LAYOUTS`, `SHOP_TYPES` and `build_shop` are not edited.
- **A back wall two rows deep, inside the boundary** (`back_wall(..., 2, view=True)`, as the konbinis do), so
  a phone shows the bottles and the screen instead of cutting them off.
- **12 new sprites, prefix `karaoke-in-`** (the `izakaya-in-` / `palace-in-` convention), drawn by
  `tools/generate_house_art.py` (where the ticket puts them) with `house_look` helpers only. Palette: the
  sheets' night, purple and steel for the room, their wood for the bar, pink (`d78bc1`) and cyan (`76cae3`)
  as the only bright accents (the neon tube under the cornice, the lyric on the screen), dim gold `c6a663`
  for brass and the drinks. **No `f3d890`** (the lit yellow). The silhouette is the recipe's ink
  (`hl.outline`, `0a1627`), as in `generate_izakaya_art.py`, not this file's `outline(im, NAVY)`. The room
  is not graded: no `lanternLight`, no `daylight`, no `Glows` rows.
- **The counter is the till**: `karaoke-in-bar` joins the `room: 'venue'` rule in `Interactions.js` (as
  `izakaya-in-bar` did), so the list still comes from the room's `shopMenu`.
- **Two things answer a bump with a line**: the screen and the microphone. The bottle wall does not (the
  counter stands in front of all of it, so it would fail `flavour-no-front`).
- **The stool and the sofa are seats** (`Seats.js`), as the Izakaya's and the ramen shop's stools and the
  lobby's sofas are: up from the stool bumps the counter and opens the list; the sofa, seen from behind, is
  got on from either end and faces the screen.

## Changes

### `gamev2/tools/generate_houses.py`

After `SHOP_FLAVOUR`, add:

```python
# Susukino's karaoke bar (issue #372): a room of its own on the shop's floor (SW x SH, the same door column):
#   wall:  Bbb the wall of bottles (3x2)   Ss the karaoke screen (2x2)   w padded wall
#   floor: . free   Ccc the bar (3x1: tap, glasses, the till)   T a stool (a seat)   M the microphone stand   K a speaker
#          (both 1x2: they stand on this cell, their top over the row above)   Ll the low table   Ff the sofa, from behind (a seat)
BAR = dict(wall='BbbwSsw',
           floor=['Ccc...K',
                  '.T..M..',
                  '.......',
                  '....Ll.',
                  '....Ff.'],
           door=3)
BAR_WALL = {'B': ('karaoke-in-wall-bottles_0_0', 3), 'w': ('karaoke-in-wall_0_0', 1), 'S': ('karaoke-in-wall-screen_0_0', 2)}
BAR_FURNITURE = {'C': ('karaoke-in-bar_0_0', 3), 'T': ('karaoke-in-stool_0_0', 1), 'L': ('karaoke-in-table_0_0', 2),
                 'F': ('karaoke-in-sofa_0_0', 2)}
BAR_STANDS = {'K': 'karaoke-in-speaker_0_0', 'M': 'karaoke-in-mic_0_0'}
# the microphone answers a bump too, but it stands on the floor: play.js lint (flavour-no-front) holds its front
BAR_FLAVOUR = ('karaoke-in-bar', 'karaoke-in-wall-screen')
```

After `build_shop` (before `check_interior`), add:

```python
def build_bar(name, host, front, family):
    """(room, arrival cell) for the karaoke bar: the layout BAR, on the shop's floor."""
    _, menu, _ = SHOP_TYPES[family]
    it = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)
    it.floor(lambda c, r: f"karaoke-in-floor-{'ab'[(c + r) % 2]}_0_0")
    assert len(BAR['wall']) == SW and len(BAR['floor']) == SH, 'the bar does not fit its floor'
    it.back_wall([(c, *BAR_WALL[ch]) for c, ch in enumerate(BAR['wall']) if ch in BAR_WALL], 2, view=True)
    for r, row in enumerate(BAR['floor']):
        assert len(row) == SW, row
        for c, ch in enumerate(row):
            if ch in BAR_FURNITURE:
                key, w = BAR_FURNITURE[ch]
                it.prop(key, c, r, w)
            elif ch in BAR_STANDS:
                it.stand(BAR_STANDS[ch], c, r)
    (arrive,) = it.doorway(BAR['door'], host, front, n=1, mat='karaoke-in-floor-a_0_0')
    it.put('Over Floor', BAR['door'], SH, 'karaoke-in-mat_0_0')
    room = it.room(name, shopEnabled=False, shopMenu=menu)
    check_interior(name, it, flavour=BAR_FLAVOUR, wide=('karaoke-in-wall-screen',))
    return room, arrive


# a shopfront with a room of its own: the sprite family -> what builds it instead of build_shop
SHOP_BUILDERS = {'susukino-karaoke': build_bar}
```

In `apply()`, the shop branch's first line (`interior, arrive = build_shop(...)`) becomes:

```python
build = SHOP_BUILDERS.get(h['family'], build_shop)
interior, arrive = build(h['name'], host, h['front'], h['family'])
```

(the marker and `said` lines under it stay). In the module docstring's paragraph "A THIRD KIND, THE SHOP",
after "(and the Izakaya's stools).", add: one shopfront has a room of its own instead (`SHOP_BUILDERS`):
Susukino's karaoke bar is `BAR` (issue #372), a dark bar on the same floor and door, its `karaoke-in-*` art
drawn by `generate_house_art.py`.

What that places, in room cells (floor (6..12, 5..9), wall rows 3 and 4, exit (9,10)):

| Piece | Sprite | Size | Tile at | Solid |
|---|---|---|---|---|
| wall of bottles | `karaoke-in-wall-bottles_0_0` | 3x2 | (6,3) | (6..8, 3..4) |
| padded wall | `karaoke-in-wall_0_0` | 1x2 | (9,3), (12,3) | (9, 3..4), (12, 3..4) |
| karaoke screen | `karaoke-in-wall-screen_0_0` | 2x2 | (10,3) | (10..11, 3..4) |
| the bar (the till) | `karaoke-in-bar_0_0` | 3x1 | (6,5) | (6..8, 5) |
| stool (a seat) | `karaoke-in-stool_0_0` | 1x1 | (7,6) | (7,6) |
| microphone stand | `karaoke-in-mic_0_0` | 1x2 | (10,5) | (10,6) only: you walk behind its head |
| speaker | `karaoke-in-speaker_0_0` | 1x2 | (12,4) | (12,5) (and the wall behind its top) |
| low table | `karaoke-in-table_0_0` | 2x1 | (10,8) | (10..11, 8) |
| sofa, from behind (a seat) | `karaoke-in-sofa_0_0` | 2x1 | (10,9) | (10..11, 9) |
| carpet | `karaoke-in-floor-a_0_0` / `-b_0_0` | 1x1 | Floor, chequered; (9,10) is `-a` | - |
| mat | `karaoke-in-mat_0_0` | 1x1 | Over Floor (9,10) | - |

All furniture is on `Collidables`; 24 collider cells; boundary
`[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`. The bar is reached from (6,6), (8,6), (9,5) and
the stool; the screen from (10,5) and (11,5); the microphone from (9,6), (11,6), (10,7) and (10,5); the stool
from (6,6), (8,6) and (7,7); the sofa from (9,9) and (12,9).

### `gamev2/tools/generate_house_art.py`

- Add `import house_look as hl` above the `generate_hokkaido` import.
- Paste the Appendix's builders between `SWAP` and `SPRITES = {`, and its 12 rows at the end of `SPRITES`.
  The names are prefixed (`K_`, `karaoke_`) because the module already has a `WOOD`, `GOLD`, `RED`... of
  other values. `main()` is unchanged: it doubles, saves and registers them like the rest
  (`anchorX/Y = 32 / size`, `tileNames` = the label in the row). Its `repaint(im, SWAP)` leaves them as
  drawn, because every colour here is already a sheet's and none is a key of `SWAP`: add nothing to `SWAP`.
- Docstring: add a block `the karaoke bar (issue #372): house_look.py's helpers and ink outline, sheet colours
  as drawn (nothing of it goes through SWAP)` listing the 12 sprites with sizes like the lobby block, and
  change "(no source image, no font)" to say the karaoke screen's lyric is set in the game's own
  `fonts/PixelMplus12-Grid.ttf` through `house_look`. Change the final print to
  `home, lobby and bar sprites written`.

If a sprite is adjusted, keep to the recipe and to the numbers the test holds (Tests): only colours of the
sheets, no `f3d890`, sizes in whole cells, ink silhouette on everything but the floors and wall pieces.

### `gamev2/src/utils/Interactions.js`

The venue rule's pattern `/^(office-counter2|izakaya-in-bar)/` becomes
`/^(office-counter2|izakaya-in-bar|karaoke-in-bar)/`.

With the flavour rules, above the comment `// the Izakaya in Tokyo (issue #286)`:

```js
// Susukino's karaoke bar (issue #372): the screen on its back wall, and the microphone stand
{ kind: 'karaoke-screen', group: 'flavour', pattern: /^karaoke-in-wall-screen/, footprint: true, say: 'next up: a ballad about a snowy night in susukino. the last singer scored 62' },
{ kind: 'karaoke-mic', group: 'flavour', pattern: /^karaoke-in-mic/, footprint: true, say: 'you tap the microphone. it is on. the whole bar now knows you are here' },
```

### `gamev2/src/utils/Seats.js`

In `RULES`, after the `devhouse-sofa` row:

```js
// Susukino's karaoke bar (issue #372): a stool at the bar, and the sofa seen from behind, facing the screen
{ kind: 'stool', pattern: /^karaoke-in-stool_/, pose: { face: 'up', dy: -10 } },
{ kind: 'sofa', pattern: /^karaoke-in-sofa_/, pose: { face: 'up', dy: -28, cover: [0, 0, 128, 64] } },
```

The poses were set by eye in the prototype (`372-design-prototype-seat-*.png`); look again in the browser
and move `dy` if the art changed.

### Generated files (run from `gamev2/`, in this order)

```bash
python3 tools/generate_house_art.py --preview /tmp/house-art.png
git checkout -- assets/sprites/home-*.png assets/sprites/lobby-*.png   # see Risks: rewritten bytes, same pixels
python3 tools/generate_houses.py --shops Sapporo
python3 tools/config_to_tiled.py ShopSapporo4
node tools/play.js lint ShopSapporo4                       # 0 errors, 0 warnings
node tools/play.js render ShopSapporo4 /work/media/372-room.png
```

Expected `git status`: `config.json`, `tiled/shopsapporo4.tmj`, 12 new `assets/sprites/karaoke-in-*.png`,
plus the hand edits. `/work/media/372-room.png` should be the same picture as
`372-design-prototype-room.png`. If `tiled/sapporo.tmj`, `tiled/shopsapporo1..3.tmj`, `rooms.Sapporo` or
`rooms.ShopSapporo1..3` show a diff, something is wrong: stop and find out why. No world-map rebuild
(interiors are not on it; `check_generators.py` confirms).

### Tests: `gamev2/tools/tests/karaoke-bar.test.js` (new) and `sapporo.test.js`

See Tests.

### Docs

- `gamev2/docs/landmarks-and-towns.md`, "Shop floors": after the "Two layouts" bullet, a bullet for the room
  of its own (`SHOP_BUILDERS`: sprite family -> builder; `BAR` / `build_bar`): what is in the karaoke bar,
  that it keeps the floor size and door so the host does not change, the `karaoke-in-*` art from
  `generate_house_art.py` in the house look, what answers a bump, the two seats, and that a further
  shopfront gets its own room the same way. In the Susukino paragraph, "a shop floor, `ShopSapporo4`, whose
  counter is a bar" becomes its own bar interior (see Shop floors).
- `gamev2/docs/shop-and-economy.md`, the table row for a shop floor's counter: `office-counter2*`, or
  `karaoke-in-bar*` in the karaoke bar.

## Data and interfaces

- `config.json`: `rooms.ShopSapporo4` rewritten (layers, boundary; every flag, the marker and the
  transporter unchanged); 12 keys appended to `tilePalette` (append only; 1100 entries on master today, a
  sibling landing first shifts the numbers, which is fine); 12 new `spriteMetadata` and `tileNames` entries.
- `tiled/shopsapporo4.tmj` re-seeded. No file added or removed in `tiled/`.
- `Interactions.RULES`: the venue pattern, two flavour kinds (`karaoke-screen`, `karaoke-mic`).
  `Seats.RULES`: two rows.
- No change to `Shop.js`, the save blob, `Glows.js`, `index.html`, `firebase.json`.

## Tests

New file `tools/tests/karaoke-bar.test.js` (helpers `test, assert, fs, path, vm, GV2, game, realConfig,
shopWith`; `Interactions` is loaded into a `vm` context the way `sapporo.test.js` does; `game('Seats')` and
`game('Shop.VENUES')` work), four tests:

1. **The room**: `Collidables` of `ShopSapporo4` is exactly the table above (key and cell); `Over Floor` is
   the mat at (9,10); the 36 non-void `Floor` tiles are the chequer (`'ab'[(x - 6 + y - 5) % 2]`, (9,10)
   `-a`); every placed key is `karaoke-in-*` or the void (nothing of `office-*` / `lobby-*`); `Colliders` is
   exactly the 24 cells; the boundary above; no `lanternLight` / `daylight`; name, marker, flags and the
   transporter as in Context. `ShopSapporo1..3` still have `office-counter2_0_0` and no `karaoke-in-*`.
2. **Bumps and seats**: `Interactions.match('karaoke-in-bar_0_0', bar, Shop.VENUES)` is
   `{ kind: 'bar', group: 'shop', footprint: true }`, and `null` in the room `Sapporo`; the screen and the
   microphone match a `flavour` rule with `footprint: true`, `say` lower case and at most 100 characters; the
   bottle wall, plain wall, stool, sofa, table, speaker and mat match nothing. `Seats.match` gives the stool
   kind `stool`, `face: 'up'`, and the sofa kind `sofa`, `face: 'up'`, with a `cover`; in the room the stool
   has a counter cell above it and free floor below, and the sofa free floor at both ends.
3. **A purchase is saved** (the pattern of `energy.test.js`, "stamp card: buying in the shop..."):
   `shopWith({ v: 4, money: 2000, items: {}, energy: 50 })`, `scene.config = realConfig()`,
   `scene.roomManager = { currentRoom: 'ShopSapporo4', currentDistrict: () => 'Sapporo' }`, open with
   `kind: 'bar'`: the stock ids are `['highball', 'nama-beer', 'edamame']`; buy the highball: the toast has
   no "stamp", `shop.money === 1500`, `saved().money === 1500`, `saved().items.highball === 1`, no stamps.
4. **The look** (the method of `house-look.test.js`, PNGs decoded with `tools/png`): the `karaoke-in-*` keys
   of `spriteMetadata` are exactly the 12; each PNG is its size in cells x 64, its metadata
   `{ frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }`, its `tileNames` label the key without `_0_0` (and
   without `-a` / `-b`), and it is in `tilePalette`; every pixel is a 2x2 block, fully opaque or clear; every
   colour is in a sheet under `../art-source/GuttyKreum` (not `preview*`) and none is `f3d890`; the floors
   and the three wall pieces have no clear pixel, every other sprite's silhouette is `0a1627`; colours per
   sprite: floors 3 to 4, mat 4 to 8, the bottle wall, screen and bar 8 to 24, the rest 8 to 16; no colour
   on more than half the opaque pixels except in the floors and the mat (small, flat, lying down).
   Prototype counts: floors 3, mat 5, wall 13, bottles 20, screen 19, bar 23, stool 8, mic 10, speaker 8,
   sofa 8, table 15.

`tools/tests/sapporo.test.js`, the Susukino test: `I.match('office-counter2_0_0', bar, { bar: {} })` becomes
`I.match('karaoke-in-bar_0_0', bar, { bar: {} })`, and its comment "the shop floor, its counter a bar"
"its own bar (#372)". Nothing else there changes (the `ShopSapporo1..3` plan assertion must still pass).

Run, from `gamev2/`: `node tools/test_game.js` (593 passed on the prototype: master's 589 and these four),
`python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py`,
`python3 tools/sync_cities.py --check`, then the browser regression (`tools/browser/regress.js`, see
`tools/browser/README.md`; it names neither this room nor its sprites, so no assertion of it should change).

Play it in a browser, desktop (1280x960) and phone (390x844 and 844x390, `?touch=1`): walk in from
Susukino's door at Sapporo (40,46) (or `roomManager.switchRoomInstant('ShopSapporo4', 9, 9)`); the whole
wall is on screen on the phone; bump the bar from (8,6): KARAOKE BAR opens with the three items; buy one,
reload, the wallet and the item are kept; step up onto the stool from (7,7) and press up again: the list
opens; step onto the sofa from (9,9); bump the screen from (10,5) and the microphone from (9,6): each says
its line; walk behind the microphone's head at (10,5); leave by the mat to Sapporo (40,47). Save the
screenshots to `/work/media/` and look at them.

Verified on the prototype (master with this design applied): the five checks, `lint` 0/0, the four new
tests, every bump, both seats and the way out in `play.js`, and in Chromium the room at the three sizes, the
list opening on a real ArrowUp into the bar (from the floor and from the stool), the two seats on desktop, no
console errors. Not done in a browser: buying, the two lines, the seats at phone size, `regress.js`.

## Risks and open questions

- **Merge conflicts with #370, #371, #373** (same shop code in `generate_houses.py`, `Interactions.js`, the
  tail of `tilePalette`, the Shop floors docs). Map data is serial: see Base. If a sibling has already added
  a per-family builder table, use theirs instead of adding `SHOP_BUILDERS`.
- **`generate_house_art.py` rewrites `home-doormat_0_0.png`** with other bytes and the same pixels on master
  (all 45 existing PNGs on the old base). Restore as shown; commit only the 12 new PNGs.
- **The tool gains a font dependency** (`fonts/PixelMplus12-Grid.ttf`, in the repository, the one
  `generate_ads.py` uses): it stays checked wherever Pillow is.
- **The bar sprite is at 23 colours** of the 24 allowed: adding a detail means dropping one.
- **#366 redraws the karaoke bar's front** in the same night / purple / pink / cyan family; nothing here
  depends on it, but if its palette moves, the room should follow.
- No open question blocks this.

## Appendix: the art builders (the prototype's, paste as they are)

Between `SWAP` and `SPRITES = {` in `tools/generate_house_art.py`:

```python
# night / walls
K_N0, K_N1, K_N2, K_N3 = hl.rgb('080d16'), hl.rgb('0a1627'), hl.rgb('191c2a'), hl.rgb('2c2d51')
K_P0, K_P1, K_P2, K_P3, K_P4 = hl.rgb('2a233b'), hl.rgb('3c396d'), hl.rgb('444679'), hl.rgb('8f72b6'), hl.rgb('bfabd7')
K_CLAD = hl.rgb('5c527d')
K_S0, K_S1, K_S2, K_S3, K_S4, K_S5 = hl.rgb('2a2636'), hl.rgb('47485d'), hl.rgb('575f79'), hl.rgb('848295'), hl.rgb('a4b0b5'), hl.rgb('dae2e4')
K_MESH = hl.rgb('bcc7cc')
K_NEON, K_NEON_HI, K_NEON_LO, K_NEON_DK = hl.rgb('d78bc1'), hl.rgb('ffe2e0'), hl.rgb('bb6479'), hl.rgb('83374f')
K_CYAN, K_CYAN_HI = hl.rgb('76cae3'), hl.rgb('bbe9ff')
K_GOLD, K_GOLD_LO = hl.rgb('c6a663'), hl.rgb('a7843b')
K_WOOD, K_WOOD_HI, K_WOOD_LO, K_WOOD_DK = hl.rgb('86624f'), hl.rgb('bb8971'), hl.rgb('7f513b'), hl.rgb('594b45')
K_GLARE = hl.rgb('4b6396')
K_RED, K_GREEN, K_GREEN_HI, K_BLUE, K_CREAM, K_WHITE = hl.rgb('d16b56'), hl.rgb('6c8e7f'), hl.rgb('93c297'), hl.rgb('5a86de'), hl.rgb('e4cecc'), hl.rgb('fafcfd')

K_PAD = (K_P0, K_P1, K_N2, K_N1)          # the padded wall: base, hi, lo, line
K_FRONT = (K_CLAD, K_P3, K_P2, K_P1)      # the bar's front, the sofa


def karaoke_floor(which):
    def build():
        im = hl.canvas(32, 32)
        ground, fleck, dot = (K_P1, K_P2, K_P0) if which == 'a' else (K_N3, K_P1, K_N2)
        hl.fill(im, (0, 0, 31, 31), ground)
        px = im.load()
        for y in range(32):
            for x in range(32):
                if (x + y) % 8 == 0 and (x - y) % 8 == 0:
                    px[x, y] = fleck                      # a lattice of points, 8 apart
                elif (x + y) % 8 == 4 and (x - y) % 8 == 4:
                    px[x, y] = dot
        return im
    return build


def karaoke_ground(w):
    """The bar's back wall, `w` px wide and 64 high: cornice, the neon tube under it,
    padded panels 16 wide, a brass rail, the wainscot, the skirting."""
    im = hl.canvas(w, 64)
    hl.fill(im, (0, 0, w - 1, 0), K_S1)
    hl.fill(im, (0, 1, w - 1, 1), K_S0)
    hl.fill(im, (0, 2, w - 1, 2), K_N2)
    hl.fill(im, (0, 3, w - 1, 3), K_NEON)
    hl.fill(im, (0, 4, w - 1, 4), K_NEON_DK)
    px = im.load()
    for x in range(1, w, 4):
        px[x, 3] = K_NEON_HI
    for x0 in range(0, w, 16):
        hl.shade(im, (x0, 5, x0 + 15, 43), K_PAD, part=5)
        hl.fill(im, (x0, 5, x0, 43), K_P1)
        hl.fill(im, (x0 + 15, 5, x0 + 15, 43), K_N2)
        for y in (13, 25):
            px[x0 + 4, y] = px[x0 + 11, y] = K_P2            # the buttons of the padding
        px[x0 + 8, 19] = K_P2
    hl.fill(im, (0, 44, w - 1, 44), K_GOLD)
    hl.fill(im, (0, 45, w - 1, 45), K_GOLD_LO)
    hl.fill(im, (0, 46, w - 1, 46), K_N2)
    for x0 in range(0, w, 16):
        hl.fill(im, (x0, 47, x0 + 15, 60), K_S1)
        hl.bevel(im, (x0 + 2, 49, x0 + 13, 58), (K_S1, K_S2, K_S0, K_N2))
    hl.fill(im, (0, 61, w - 1, 61), K_S0)
    hl.fill(im, (0, 62, w - 1, 62), K_N2)
    hl.fill(im, (0, 63, w - 1, 63), K_N1)
    return im


def karaoke_wall():
    return karaoke_ground(32)


K_BOTTLES = [K_RED, K_GOLD, K_GREEN, K_BLUE, K_CREAM]


def karaoke_bottles():
    im = karaoke_ground(96)
    # the back bar: a dark wood frame round a mirror, two shelves, the cupboards under them
    hl.fill(im, (0, 6, 95, 62), K_WOOD_DK)
    hl.bevel(im, (0, 6, 95, 62), (K_WOOD_DK, K_WOOD, K_N2, K_N1))
    for x0 in (3, 33, 63):
        hl.scanlines(im, (x0, 8, x0 + 28, 45), K_N3, K_N2)                    # the mirror, dark
        px = im.load()
        for i in range(7):                                                # its glare
            px[x0 + 20 + i, 15 - i] = K_GLARE
            px[x0 + 3 + i, 40 - i] = K_GLARE
        for shelf, y in enumerate((20, 33, 45)):                          # bottles stand on each board
            for n in range(5):
                x = x0 + 2 + n * 5 + (shelf % 2)
                c = K_BOTTLES[(n * 2 + shelf * 3 + x0) % 5]
                tall = 8 + (n + shelf + x0) % 3
                hl.fill(im, (x, y - tall + 3, x + 2, y - 1), c)
                hl.fill(im, (x + 1, y - tall, x + 1, y - tall + 2), c)
                px[x + 1, y - tall] = K_S5                                  # the cap
                px[x, y - tall + 3] = K_NEON_HI                             # light on the shoulder
                hl.fill(im, (x, y - 4, x + 2, y - 3), K_S5 if c != K_CREAM else K_NEON_LO)   # the label
        for y in (20, 33):
            hl.fill(im, (x0, y, x0 + 28, y), K_WOOD_HI)
            hl.fill(im, (x0, y + 1, x0 + 28, y + 1), K_WOOD)
        hl.fill(im, (x0, 46, x0 + 28, 46), K_GOLD)                          # the counter's edge
        hl.fill(im, (x0, 47, x0 + 28, 47), K_N2)
        hl.fill(im, (x0, 48, x0 + 28, 60), K_WOOD)
        hl.bevel(im, (x0 + 1, 49, x0 + 13, 59), (K_WOOD, K_WOOD_HI, K_WOOD_DK, K_N2))
        hl.bevel(im, (x0 + 15, 49, x0 + 27, 59), (K_WOOD, K_WOOD_HI, K_WOOD_DK, K_N2))
        px[x0 + 12, 54] = px[x0 + 16, 54] = K_GOLD
    return im


def karaoke_screen():
    im = karaoke_ground(64)
    hl.fill(im, (5, 8, 58, 41), hl.INK)
    hl.fill(im, (6, 9, 57, 40), K_S2)
    hl.bevel(im, (6, 9, 57, 40), (K_S2, K_S3, K_S1, K_S0))
    hl.scanlines(im, (7, 10, 56, 39), K_N2, K_N3)
    px = im.load()
    for i in range(5):
        px[50 + i, 15 - i] = K_GLARE
    # the lyric: the part already sung in cyan
    line = hl.text_mask('すすきの')
    x = 7 + (50 - line.width) // 2
    im.paste(K_S5, (x, 13), line)
    im.paste(K_CYAN, (x, 13), line.crop((0, 0, 23, line.height)))
    hl.text(im, x, 27, 'のよるに', K_S3)
    # the machine under it
    hl.fill(im, (19, 47, 44, 59), hl.INK)
    hl.fill(im, (20, 48, 43, 58), K_S0)
    hl.fill(im, (20, 48, 43, 48), K_S2)
    hl.fill(im, (22, 51, 35, 52), K_N0)
    px[38, 51] = K_CYAN
    px[41, 51] = K_NEON
    hl.fill(im, (22, 55, 41, 55), K_S1)
    return im


def karaoke_bar():
    im = hl.canvas(96, 32)
    hl.scanlines(im, (1, 9, 94, 15), K_WOOD, K_WOOD_LO)
    hl.fill(im, (1, 9, 94, 9), K_WOOD_HI)
    hl.fill(im, (1, 16, 94, 16), K_GOLD)
    hl.fill(im, (1, 17, 94, 17), K_P0)
    hl.shade(im, (1, 18, 94, 28), K_FRONT)
    for x in (24, 48, 72):
        hl.fill(im, (x, 19, x, 28), K_P1)
    hl.fill(im, (1, 29, 94, 30), K_S0)
    # the beer tap
    hl.fill(im, (14, 12, 20, 13), K_S2)
    hl.fill(im, (16, 3, 18, 12), K_S4)
    hl.fill(im, (16, 3, 16, 12), K_S5)
    hl.fill(im, (18, 3, 18, 12), K_S2)
    hl.fill(im, (19, 5, 21, 5), K_S3)
    hl.fill(im, (21, 6, 21, 7), K_S3)
    hl.fill(im, (16, 1, 18, 2), K_RED)
    # a highball and a beer
    hl.fill(im, (30, 7, 33, 12), K_GOLD)
    hl.fill(im, (30, 7, 33, 7), K_CYAN_HI)
    hl.fill(im, (30, 8, 30, 12), K_S5)
    hl.fill(im, (32, 9, 32, 9), K_WHITE)
    hl.fill(im, (38, 6, 42, 12), K_GOLD)
    hl.fill(im, (38, 6, 42, 7), K_WHITE)
    hl.fill(im, (43, 8, 43, 10), K_S5)
    # edamame
    hl.fill(im, (50, 12, 59, 13), K_S5)
    hl.fill(im, (51, 13, 58, 13), K_S4)
    px = im.load()
    for x in range(51, 59):
        px[x, 11] = K_GREEN_HI if x % 2 else K_GREEN
    for x in range(52, 58):
        px[x, 10] = K_GREEN if x % 2 else K_GREEN_HI
    # the till
    hl.fill(im, (70, 3, 84, 13), K_S1)
    hl.fill(im, (70, 3, 84, 3), K_S2)
    hl.fill(im, (72, 5, 82, 7), K_N2)
    hl.fill(im, (74, 6, 80, 6), K_CYAN)
    for x in range(72, 83, 2):
        px[x, 9] = px[x, 11] = K_S4
    hl.outline(im)
    return im


K_STOOL = ['....hhhhhhhh....',
         '..hhpppppppppl..',
         '.hpppppppppppll.',
         '.pppppppppppppl.',
         '.lpppppppppppll.',
         '..llllllllllll..',
         '....sdddddds....',
         '.......gd.......',
         '.......gd.......',
         '.......gd.......',
         '.....sgggdds....',
         '.......gd.......',
         '.......gd.......',
         '.......gd.......',
         '....ssssssss....',
         '...dddddddddd...']


def karaoke_stool():
    im = hl.canvas(32, 32)
    art = hl.pixmap(K_STOOL, {'h': hl.rgb('ff9b92'), 'p': K_NEON_LO, 'l': K_NEON_DK, 's': K_S3, 'd': K_S2, 'g': K_S4})
    hl.fill(im, (10, 28, 21, 28), K_P0)                       # its shadow on the carpet
    hl.stamp(im, art, 8, 11)
    hl.outline(im)
    return im


K_MIC = ['..hmhm...',
       '.hmgmgm..',
       '.mgmgmd..',
       '.gmgmdd..',
       '..mdddk..',
       '...dkkc..',
       '....kcck.',
       '.....kkk.',
       '......kk.']


def karaoke_mic():
    im = hl.canvas(32, 64)
    hl.fill(im, (15, 14, 16, 55), K_S4)                       # the pole
    hl.fill(im, (16, 14, 16, 55), K_S2)
    hl.fill(im, (14, 32, 17, 34), K_S1)                       # its clutch
    hl.fill(im, (14, 12, 17, 13), K_S1)                       # the clip
    hl.stamp(im, hl.pixmap(K_MIC, {'h': K_S5, 'm': K_MESH, 'g': K_S3, 'd': K_S2, 'k': K_S0, 'c': K_CYAN}), 9, 3)
    hl.fill(im, (9, 56, 22, 57), K_S3)                        # the round base
    hl.fill(im, (8, 58, 23, 59), K_S2)
    hl.fill(im, (9, 60, 22, 60), K_S1)
    px = im.load()
    for x, y in [(18, 12), (19, 13), (20, 14), (20, 15), (21, 16)]:
        px[x, y] = K_N2                                       # the lead, off down the pole
    hl.outline(im)
    return im


K_WOOFER = ['....rrrrrr....',
          '..rrccccccrr..',
          '.rcccccccccdr.',
          '.rccccccccccr.',
          'rcccchhhcccccr',
          'rccchppphccccr',
          'rccchppphccccr',
          'rccchppphccccr',
          'rcccchhhcccccr',
          'rccccccccccccr',
          '.rccccccccccr.',
          '.rdcccccccccr.',
          '..rrccccccrr..',
          '....rrrrrr....']


def karaoke_speaker():
    im = hl.canvas(32, 64)
    hl.scanlines(im, (6, 8, 25, 57), K_S0, K_N2)
    hl.bevel(im, (6, 8, 25, 57), (K_S0, K_S1, K_N0, K_N0))
    hl.fill(im, (13, 12, 18, 17), K_S2)                       # the tweeter
    hl.fill(im, (14, 13, 17, 16), K_N2)
    hl.fill(im, (15, 14, 16, 15), K_S3)
    cone = {'r': K_S2, 'c': K_N2, 'd': K_S1, 'h': K_S1, 'p': K_S3}
    hl.stamp(im, hl.pixmap(K_WOOFER, cone), 9, 22)
    hl.stamp(im, hl.pixmap(K_WOOFER, cone), 9, 39)
    px = im.load()
    px[22, 55] = K_NEON                                       # it is on
    hl.fill(im, (8, 58, 10, 59), K_S1)
    hl.fill(im, (21, 58, 23, 59), K_S1)
    hl.outline(im)
    return im


def karaoke_sofa():
    im = hl.canvas(64, 32)
    hl.shade(im, (2, 5, 61, 25), K_FRONT)
    hl.fill(im, (2, 5, 61, 5), K_P4)
    for x in (16, 31, 46):
        hl.fill(im, (x, 7, x, 25), K_P1)
    hl.fill(im, (2, 9, 5, 25), K_P2)                          # the arms, from behind
    hl.fill(im, (58, 9, 61, 25), K_P2)
    hl.fill(im, (2, 9, 5, 9), K_P3)
    hl.fill(im, (58, 9, 61, 9), K_P3)
    hl.fill(im, (5, 26, 8, 28), K_S0)
    hl.fill(im, (55, 26, 58, 28), K_S0)
    hl.fill(im, (9, 26, 54, 26), K_N2)
    hl.outline(im)
    return im


K_TAMBOURINE = ['..gggggg..',
              '.gwwwwwwg.',
              'jwwwwwwwwj',
              'gwwwwwwwwg',
              'gwwwwwwwwg',
              'jwwwwwwwwj',
              '.gwwwwwwg.',
              '..gggggg..']


def karaoke_table():
    im = hl.canvas(64, 32)
    hl.scanlines(im, (3, 7, 60, 17), K_S1, K_S0)
    hl.fill(im, (3, 7, 60, 7), K_S2)
    hl.fill(im, (3, 18, 60, 18), K_GOLD_LO)
    hl.fill(im, (3, 19, 60, 20), K_S0)
    hl.fill(im, (5, 21, 7, 27), K_S0)
    hl.fill(im, (56, 21, 58, 27), K_S0)
    hl.fill(im, (5, 21, 5, 27), K_S1)
    hl.fill(im, (56, 21, 56, 27), K_S1)
    # the song book
    hl.fill(im, (7, 9, 19, 15), K_CREAM)
    hl.fill(im, (7, 9, 19, 10), K_NEON)
    hl.fill(im, (9, 12, 17, 12), hl.rgb('be9e8c'))
    hl.fill(im, (9, 14, 15, 14), hl.rgb('be9e8c'))
    hl.stamp(im, hl.pixmap(K_TAMBOURINE, {'g': K_GOLD, 'w': K_WHITE, 'j': K_S5}), 24, 8)
    # the remote, its screen lit
    hl.fill(im, (39, 9, 50, 15), K_N2)
    hl.fill(im, (40, 10, 46, 14), K_CYAN)
    hl.fill(im, (41, 11, 45, 11), K_CYAN_HI)
    hl.fill(im, (48, 11, 49, 11), K_NEON)
    hl.fill(im, (48, 13, 49, 13), K_S4)
    # a glass
    hl.fill(im, (54, 10, 56, 14), K_GOLD)
    hl.fill(im, (54, 10, 56, 10), K_CYAN_HI)
    hl.outline(im)
    return im


def karaoke_mat():
    im = hl.canvas(32, 32)
    hl.scanlines(im, (4, 8, 27, 24), K_NEON_DK, hl.rgb('8a3a22'))
    hl.bevel(im, (4, 8, 27, 24), (K_NEON_DK, K_NEON_LO, K_P0, K_P0))
    hl.bevel(im, (6, 10, 25, 22), (K_NEON_DK, K_NEON_LO, K_NEON_LO, K_P0))
    hl.outline(im)
    return im
```

At the end of `SPRITES`:

```python
    'karaoke-in-floor-a_0_0': (karaoke_floor('a'), 'karaoke-in-floor'),
    'karaoke-in-floor-b_0_0': (karaoke_floor('b'), 'karaoke-in-floor'),
    'karaoke-in-mat_0_0': (karaoke_mat, 'karaoke-in-mat'),
    'karaoke-in-wall_0_0': (karaoke_wall, 'karaoke-in-wall'),
    'karaoke-in-wall-bottles_0_0': (karaoke_bottles, 'karaoke-in-wall-bottles'),
    'karaoke-in-wall-screen_0_0': (karaoke_screen, 'karaoke-in-wall-screen'),
    'karaoke-in-bar_0_0': (karaoke_bar, 'karaoke-in-bar'),
    'karaoke-in-stool_0_0': (karaoke_stool, 'karaoke-in-stool'),
    'karaoke-in-mic_0_0': (karaoke_mic, 'karaoke-in-mic'),
    'karaoke-in-speaker_0_0': (karaoke_speaker, 'karaoke-in-speaker'),
    'karaoke-in-sofa_0_0': (karaoke_sofa, 'karaoke-in-sofa'),
    'karaoke-in-table_0_0': (karaoke_table, 'karaoke-in-table'),
```
