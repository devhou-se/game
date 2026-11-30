# 522: the Great Buddha Hall opens — up its steps into a hall with the Great Buddha in it (Nara)

Part 4 of 5 of #501. All paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as
`gamev2: ... (#522)`.

**Written against `origin/master` at `4d7f4d98`**; the branch was fast-forwarded to it (it stood 47 commits
behind, before #487's door-cell keys and Zuihoden, the model for this room). First thing:
`git merge-base --is-ancestor origin/master HEAD || git merge origin/master` (local, no push). Places are named,
not numbered: find each by its name.

Read from the code. Run for facts only: `play.js render` of Nara and of Zuihoden's room, `play.js wanderers`,
one in-memory `find_houses` with the new rows (both doors found, neither skipped, key `ShopNara_36_9`, name
`Daibutsuden · Nara`). Nothing was built. Pictures: `/work/media/522-before-hall-front.png` (the hall today: red
the two door cells, blue the cells in front of them, yellow the blog spot), `522-reference-zuihoden-room.png`
(Zuihoden: the nearest room, same generator and look).

## Context

`nara-daibutsuden` (12x8, stamped at Nara (31,2) by `tools/generate_nara.py`, one sprite on Collidables) is solid
all over and `shut=LANDMARK` in `tools/shopfronts.py`. Its sprite draws three doors on its seventh row and, in
its bottom row, the stone base with a flight of steps on the two middle cells: (36,9) and (37,9), `+(5,7)` and
`+(6,7)`. Those two are the door cells; the court cells in front, (36,10) and (37,10), are open gravel on the
axis. The prefab has no door point. The blog spot `the Great Buddha Hall` is (35,10): beside the fronts, on
neither.

Outcome: from the court you walk up the steps and are in `Daibutsuden · Nara`: a stone-floored hall under
timber beams, the Great Buddha against the back wall, five cells wide and four tall, on his lotus dais; an
offering box in front of him, an incense burner on the way up, four great pillars, one with the hole in its
foot. Nothing is sold. The hall's sprite is not redrawn.

## Approach

- **The shopfront mechanism of #453/#498, as Zuihoden (#515) and the #502 pair-of-door landmarks use it**: a
  `roomgen.SHOP_DOORS` row with both cells, a `SHOP_TYPES` row, the `FRONTS` row from `shut` to
  `interior='daibutsuden'`, a builder in `SHOP_BUILDERS`, then `generate_houses.py --shops Nara`. No prefab
  change (the audit reads `SHOP_DOORS`), no `generate_nara.py` code change: its `solid_rect` seals the cells on
  a rebuild and `roomgen.keep_house_doors` reopens both (the marker lists `doors`, as `apply()` writes for a
  pair).
- **"Wire the entry to the cells above" is read as the two cells the ticket names**, (36,9) and (37,9): each
  loses its collider and gets a hidden transporter, like every front whose door is on its sprite's bottom row.
  You are drawn on the steps as you climb (a character on row 9 sorts in front of a sprite that ends on row 9).
- **A room of its own (`build_daibutsuden`), on the lobby's floor** (`LW` x `LH` = 11x6 at (4,4), as
  `build_concourse`), not the 7x5 shop floor: this is one of the largest timber halls there is. One mat on the
  door column 5; both outside cells lead to the one arrival cell and the mat leads out to (36,10), as the
  concourse's pair does. Mat (9,10) and arrival (9,9) are the cells every shop room has.
- **A back wall three rows deep, inside the boundary** (`back_wall(..., 3, view=True)`), and the Buddha one
  sprite, 5x4: a wall piece whose fourth row, the dais on its stone platform, lies on floor row 0 (those five
  cells get a collider). So the statue is one drawing and one bump target.

  ```
          c: 0 1 2 3 4 5 6 7 8 9 10       floor cell (0,0) = room cell (4,4)
  wall -3    w w w B b b b b w w w        w plaster between timber posts, under the beams (1x3)
  wall -2    | | | | | | | | | | |        Bbbbb the Great Buddha (5x4): halo, figure, lotus dais
  wall -1    | P | | | | | | | H |        (the back pillars' tops reach this row, in front of the wall)
    0        . . . b b b b b . . .        b his platform: solid, part of the same sprite
    1        . P . . . S . . . H .        S the offering box   P a great pillar, H the one with the hole
    2        . . . . . . . . . . .          (1x3: foot here, the top over the two rows above, walked behind)
    3        . . . . . J . . . . .        J the incense burner
    4        . P . . . . . . . P .
    5        . . . . . . . . . . .
                       ^ mat, room (9,10); you arrive on (9,9); two cells up is the burner, then the box
  ```

  55 free cells, all reached from the door. A key held from the court walks in and wafts the smoke once.
- **The temple's two rules, no new code**: the box is the `offering` rule (¥5, a blessing, palms together), the
  burner the `incense` rule (the smoke, free), both `TempleVisit`, by one more name in each pattern. The Buddha,
  the pillar with the hole and the plain pillars say a line (`flavour`).
- **Lantern light**, as every worship hall: `lanternLight: true` and two `Glows.SPRITES` rows (the halo, the
  burner's embers).
- **The camera looks up at him on a phone**: `daibutsuden-in-buddha` joins `game.lookUp.sprites` (rows `0`),
  written by the art tool as the mall's and the station's walls are. A landscape phone's view is 7.5 rows and
  the room is 10: without it the ordinary camera never shows his face; with it, the four cells before the dais
  show all of him (`LandmarkView.aim` run on the plan's cells: offset 52px, the view's top 4px above his). On
  desktop the room is the whole view, the camera's bounds hold it and nothing moves.
- **Art: seven `daibutsuden-in-*` sprites in `tools/generate_house_art.py`** (where every room of
  `generate_houses.py` has its art, with the house-look helpers), `lobby-mat_0_0` reused. No `temple-in-*` or
  `pagoda-in-*` piece: those rooms' art stays theirs, as Zuihoden's design held.
- **Name `Daibutsuden · Nara`**: the hall's real name, and 11 characters, so it counts down on both phone bars
  and joins no list in `hud-phone-layout.test.js` ("Great Buddha Hall" is 17). Key `ShopNara_36_9` (#487: the
  first door cell; Nara has no other shop room and nothing is renamed). Tests find the room by its marker.

## Changes

### `tools/generate_house_art.py`

A new section after Zuihoden's, before `SPRITES`, headed
`# ---- the Great Buddha Hall of Todaiji, Nara (issue #522; tools/generate_houses.py DAIBUTSUDEN) ----`.
Builders return the half-size image (32px a cell); `main()` doubles and registers. Use `hl.*`, `f`, `dot`, `lit`,
`TIMBER` and the ramps `CR RD OR GD GN ST NT`; rectangles, single pixels, `hl.pixmap` / `hl.stamp` for hand-set
parts. No `ImageDraw`, no text.

Rules, held by the test: every opaque colour a `house_look.RAMPS` tone, a `TIMBER` tone or `hl.INK` (none a
`SWAP` key); never `f3d890` (gold is `GD[0..2]`, glints `CR[2]` / `CR[3]`); alpha 0 or 255; `hl.outline(im)` on
the four free-standing pieces; the wall, the Buddha and the floor fill their cells, no outline; no colour over
half a sprite's opaque pixels (but the floor); light from the upper left. Bronze is the `GN` ramp (`GN[0..3]`,
as the hall's roof and Senso-ji's burner), its deepest shade `NT[3]`.

`daibutsu_courses(im)` draws what the wall and the Buddha share across their top, so they join: a head beam
(rows 0-3: `TIMBER[3]`, `[2]`, `[2]`, `[0]`), a band of bracket blocks on `NT[2]` (rows 4-11: a block 5 wide, 6
tall every 8px, `TIMBER[2]` with a `TIMBER[4]` top row and a `TIMBER[1]` right column), a lintel (rows 12-15:
`TIMBER[4]`, `[2]`, `[2]`, `[0]`). Period 8, so it tiles.

| key | cells | what (composition to keep; tune the pixels on a contact sheet) | colours |
|---|---|---|---|
| `daibutsuden-in-wall_0_0` | 1x3 | the courses; a post at x 0-3 from row 16 down (`TIMBER[4]`, `[2]`, `[2]`, `[1]`) so posts stand a cell apart; an upper panel of white plaster (rows 16-51: `CR[3]`, `CR[2]` under the lintel and beside the post); a tie beam (rows 52-55, as the lintel); a lower panel in shade (rows 56-87: `CR[2]`, `CR[1]` under the beam, a few `CR[3]` flecks); a sill (rows 88-95: `TIMBER[3]`, `[1]`, foot `[0]`). The outside's white plaster and brown posts, seen from inside | 6-16 |
| `daibutsuden-in-buddha_0_0` | 5x4 (160x128) | **Rows 0-95, over the wall.** The courses; under them a dark recess (`NT[2]`, a faint `NT[3]` board line every 8px), with the wall's post at x 0-3 and x 156-159. Columns 0-31 and 128-159 of rows 0-15 are the wall's, pixel for pixel. **The halo**: a pointed gold aureole behind him, stepped in from rectangles, about x 42..117 at its widest, its tip rising over the lintel and brackets to row 6, its foot at row 86: `GD[1]`, a `GD[2]` line 2px inside its edge, `GD[0]` down its lower right, eight small seated buddhas round the rim (each about 5x6: `GD[2]`, a `CR[2]` head pixel). **The figure**, bronze, centred on x 80: the hair a cap of dark curls (`NT[3]` dotted `ST[1]`) with the bump on top (rows 16-27); the face (about x 70..89, rows 28-45: `GN[2]`, lit left `GN[3]`, shaded right `GN[1]`; long ears; eyes two downcast `NT[1]` lines; a gold dot between the brows; nose and mouth a few `GN[0]` pixels), hand-set as an `hl.pixmap`; three neck folds; broad shoulders and chest (to about x 50..109, rows 49-76): the robe `GN[1]` with `GN[0]` folds falling from his left shoulder, the bare chest `GN[2]`; **his right hand raised, palm out** (the viewer's left, about x 48..59, rows 50-66, `GN[3]`, finger lines); his left hand open on his knee (the viewer's right, rows 76-82); crossed legs about x 34..125, rows 74-90, lit tops. **The lotus dais** under him (about x 28..131, rows 88-103): two tiers of bronze petals, the upper pointing up, the lower down, `GN[1]` with `GN[3]` rims. **Rows 96-127, the floor row**: a stone platform the full width (top face `ST[4]` rows 96-103 where the lotus leaves it, front `ST[3]` in courses with `ST[2]` joints, foot `ST[1]`), and on it at each end (about x 6..23, 136..153) a tall bronze vase of gilt lotus (`GN`, `GD[1]` / `GD[2]`) rising to about row 52. Keep the top 16 rows and the halo's tip free of anything that matters: a phone's HUD bar covers them | 12-28 |
| `daibutsuden-in-pillar_0_0` | 1x3 | `daibutsu_pillar(hole)`: a round column of timber staves, free-standing: a capital block (x 6..25, rows 2-5), the shaft x 8..23, rows 6-88 shaded across (`TIMBER[4]` 3px, `[3]`, `[2]`, `[1]` 2px), two stave seams (`TIMBER[1]`), three iron hoops (`ST[1]`, a `ST[3]` glint, at rows 18-20, 42-44, 64-66), a stone base (x 5..26, rows 89-94: `ST[3]`, top `ST[4]`, shade `ST[2]`) | 6-16 |
| `daibutsuden-in-pillar-hole_0_0` | 1x3 | the same drawing with the hole through the foot of the shaft: a square opening x 11..20, rows 72-87, dark (`NT[2]`, `NT[3]`), its inner left wall `TIMBER[1]`, the floor seen through its lowest rows (`ST[2]`), its edge worn pale (`TIMBER[5]`). Same silhouette as the plain pillar | 6-16 |
| `daibutsuden-in-saisen_0_0` | 1x1 | the offering box, timber (x 3..28): a slatted top seen from above (rows 7-15: `TIMBER[4]` slats over `NT[2]` gaps in a `TIMBER[1]` rim), a boarded front (rows 16-27: `TIMBER[2]`, seams `[1]`), iron corner straps (`ST[1]`), a small gilt roundel, feet | 6-16 |
| `daibutsuden-in-jokoro_0_0` | 1x1 | the incense burner: a bronze bowl on three legs (bowl x 5..26, rows 12-22: `GN[1]`, a `GN[3]` rim, a gilt boss; legs rows 23-29), pale ash across its top (`ST[3]`), five sticks standing in it (`RD[1]`, glowing tips `OR[3]`). No smoke drawn: outlined wisps read as lumps; at night the embers glow (`Glows`) | 6-16 |
| `daibutsuden-in-floor_0_0` | 1x1 | fills its cell, tiles both ways: `nakamise_floor`'s flags (two courses of 16px slabs, the lower half a slab along) two tones darker: face `ST[2]`, lit edges `ST[3]`, joints `ST[1]` | 3-8 |

Add the seven to `SPRITES` after Zuihoden's (label = key without `_0_0`) and a paragraph to the docstring's
list. After `SPRITES`:

```python
# Worth looking up at, from the floor in front of him (config game.lookUp.sprites, see "Looking up at
# landmarks" in hud-input-touch.md): a landscape phone's view is shorter than the room (issue #522)
LOOK_UP = {'daibutsuden-in-buddha': 0}
```

and in `main()`, before the `json.dump`: `cfg['game'].setdefault('lookUp', {}).setdefault('sprites', {}).update(LOOK_UP)`.

Look at them beside the hall before building the room:
`python3 tools/house_look.py --sheet /work/media/522-sprites.png --scale 3 assets/sprites/nara-daibutsuden_0_0.png assets/sprites/daibutsuden-in-*.png`.

### `tools/roomgen.py`

`SHOP_DOORS`: add `'nara-daibutsuden_0_0': [(5, 7), (6, 7)]`, written exactly so; name the hall and #522 in the
comment above it (a landmark with a pair of doors, at the head of its steps).

### `tools/shopfronts.py`

Take `'nara-daibutsuden': dict(shut=LANDMARK),` out of the Kansai group and add, under a comment
`# Nara: the Great Buddha Hall, a pair of doors at the head of its steps (issue #522)`,
`'nara-daibutsuden': dict(interior='daibutsuden'),`. No other row changes.

### `tools/generate_houses.py`

- After the `GASSHO` block, before `KINDS`:

  ```python
  # The Great Buddha Hall of Todaiji, Nara (issue #522): a room of its own on the lobby's floor (LW x LH, the
  # same door column) under a back wall three rows deep. Nothing is sold: the offering box takes a coin and the
  # incense burner gives its smoke (the temple's rules), the Great Buddha and the pillars say a line. At night
  # it dims and the halo and the burner's embers glow (lanternLight).
  #   wall:  w plaster between timber posts, under the beams   Bbbbb the Great Buddha (5x4): a wall piece whose
  #          fourth row, his dais on its platform, lies on the first floor row
  #   floor: . free   b the platform under him (solid, nothing placed)   S the offering box   J the incense burner
  #          P a great pillar, H the one with the hole (1x3: it stands on this cell, its top over the two rows above)
  DAIBUTSUDEN = dict(wall='wwwBbbbbwww',
                     floor=['...bbbbb...',
                            '.P...S...H.',
                            '...........',
                            '.....J.....',
                            '.P.......P.',
                            '...........'],
                     door=5, depth=3)
  DAIBUTSUDEN_WALL = {'w': ('daibutsuden-in-wall_0_0', 1), 'B': ('daibutsuden-in-buddha_0_0', 5)}
  DAIBUTSUDEN_FURNITURE = {'S': 'daibutsuden-in-saisen_0_0', 'J': 'daibutsuden-in-jokoro_0_0'}
  DAIBUTSUDEN_STANDS = {'P': 'daibutsuden-in-pillar_0_0', 'H': 'daibutsuden-in-pillar-hole_0_0'}
  # the Buddha and the pillars answer a bump too, but not from the cell check_interior looks at (a wall three
  # rows deep, a piece standing on the floor): play.js lint (flavour-no-front) holds their fronts
  DAIBUTSUDEN_FLAVOUR = ('daibutsuden-in-saisen', 'daibutsuden-in-jokoro')
  ```
- After `build_gassho`, `build_daibutsuden(name, host, front, family)`, `build_concourse`'s shell with
  `build_zuihoden`'s body:
  - `it = Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)`; assert the layout is `LW` x `LH`;
    `ground = lambda c, r: 'daibutsuden-in-floor_0_0'`; `it.floor(ground)`;
  - `it.back_wall([(c, *DAIBUTSUDEN_WALL[ch]) for c, ch in enumerate(spec['wall']) if ch in DAIBUTSUDEN_WALL], spec['depth'], view=True)`;
  - over the floor rows: `b` -> assert it is row 0 under a `B` / `b` of the wall, then `it.solid(c, r)`; a
    furniture character -> `it.prop(key, c, r)`; a stand character -> `it.stand(key, c, r, 1, 3)`;
  - `(arrive,) = it.doorway(spec['door'], host, front, n=1, mat=ground)`;
    `it.put('Over Floor', spec['door'], LH, 'lobby-mat_0_0')`;
  - `room = it.room(name, shopEnabled=False, lanternLight=True)`;
    `check_interior(name, it, flavour=DAIBUTSUDEN_FLAVOUR, wide=())`; return `room, arrive`.
- `SHOP_BUILDERS`: add `'daibutsuden': build_daibutsuden`.
- `SHOP_TYPES`: `'nara-daibutsuden': ('Daibutsuden', 'daibutsuden', None),   # a room of its own (DAIBUTSUDEN); sells nothing`
  under a comment `# Nara (issue #522): the Great Buddha Hall of Todaiji`.
- Module docstring: add the hall to the fronts listed under "A THIRD KIND, THE SHOP" and one sentence to the
  rooms-of-their-own paragraph, after Zuihoden's.

`apply()` needs nothing: it already writes `doors` on a pair's marker and opens each door.

### `src/utils/Interactions.js`

- The temple's `incense` rule: pattern `/^(temple|daibutsuden)-in-jokoro/`; its `offering` rule:
  `/^(temple|pagoda|zuihoden|daibutsuden)-in-saisen/`; extend the comment over them (the Great Buddha Hall in
  Nara, `tools/generate_houses.py DAIBUTSUDEN`, issue #522).
- After the gassho farmhouse's flavour rules, under a comment (the Great Buddha Hall in Nara, issue #522):

  ```js
  { kind: 'great-buddha', group: 'flavour', pattern: /^daibutsuden-in-buddha/, footprint: true, say: 'the great buddha, fifteen metres of bronze. one hand says fear not, the other gives. you feel small' },
  { kind: 'pillar-hole', group: 'flavour', pattern: /^daibutsuden-in-pillar-hole/, footprint: true, say: 'a hole through the pillar, the size of his nostril. squeeze through and the next life goes well' },
  { kind: 'hall-pillar', group: 'flavour', pattern: /^daibutsuden-in-pillar_/, footprint: true, say: 'a pillar of cypress staves bound in iron hoops. no single tree was big enough' },
  ```

The outdoor rule `great-buddha-hall` (`/^nara-daibutsuden/`) and its line stay: the rest of the front still
answers a bump.

### `src/utils/Glows.js`

After Zuihoden's rows, under a comment (the Great Buddha Hall in Nara, issue #522, art:
`tools/generate_house_art.py`; the room is `lanternLight`):

```js
// 5x4: the gilt halo behind the Great Buddha, catching what light there is
'daibutsuden-in-buddha_0_0': [
    { x: 2.5, y: 1.3, r: 2.4, ry: 1.8, color: 0xffc070, a: 0.6 },
],
// 1x1: the embers in the incense burner (they breathe)
'daibutsuden-in-jokoro_0_0': [
    { x: 0.5, y: 0.35, r: 1.0, color: 0xff9860, pulse: { period: 2600, depth: 0.3 } },
],
```

### `tools/generate_nara.py` (comments only)

The docstring's "Nobody gets lost behind anything" paragraph: the hall is solid over its footprint but for its
two door cells, (36,9) and (37,9), the steps, which `generate_houses.py --shops Nara` opens
(`roomgen.SHOP_DOORS`, #522) and a rebuild keeps; there are two buildings with a door, the hall and the shrine.
The comment on `k.solid_rect(HALL...)` says the same. Add `python3 tools/generate_houses.py --shops Nara` to
"Run from gamev2/".

### Map data (rooms touched: `Nara`, the new `ShopNara_36_9`; say so in the summary)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Nara     # built    ShopNara_36_9 "Daibutsuden · Nara" - nara-daibutsuden, door (36, 9), ...
python3 tools/config_to_tiled.py ShopNara_36_9 Nara
node tools/play.js lint ShopNara_36_9; node tools/play.js lint Nara
node tools/play.js render ShopNara_36_9 /work/media/522-room.png
```

Expect in `git diff --stat`: `config.json`, seven new PNGs, `tiled/shopnara_36_9.tmj` new, `tiled/nara.tmj`. In
`config.json`: seven keys appended to `tilePalette`, seven entries each in `spriteMetadata` and `tileNames`, one
in `game.lookUp.sprites`, the new room, and in `Nara` only the colliders on 36,9 and 37,9 gone and two
transporters appended (each -> `ShopNara_36_9` 9,9). Every other room and `devhouse.world` are unchanged: if
not, stop and find out why. If the art tool leaves other PNGs modified with the same pixels (another zlib),
restore them with `git checkout`. `check_generators.py` says if `assets/map` is stale (not expected: nothing
outdoors is redrawn); only then run `python3 tools/make_worldmap.py --pil`.

### Tests

**New `tools/tests/daibutsuden.test.js`**, `zuihoden.test.js` copied and changed (same helpers). The room:
`Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Nara')`, exactly one, `[KEY, room]`.

1. `daibutsuden: the hall has a door - its two step cells, its shopfronts row and its tables (#522)`:
   `shopfronts.py` includes `'nara-daibutsuden': dict(interior='daibutsuden'),` and no
   `'nara-daibutsuden': dict(shut=`; `roomgen.py` includes `'nara-daibutsuden_0_0': [(5, 7), (6, 7)]`;
   `generate_houses.py` matches `/SHOP_BUILDERS = \{[^}]*'daibutsuden': build_daibutsuden/` and not
   `/SHOP_LAYOUTS = \{[^}]*daibutsuden/`. In `Nara`: no collider on `36,9`, `37,9`, `36,10`, `37,10`; a hidden
   transporter on each of 36,9 and 37,9 into `KEY` at 9,9; every other cell of x 31..42, y 2..9 solid; the
   room's transporters, as `x,y`, sorted, are exactly the five Osaka seams `0,18`..`0,22`, `23,0`, `24,0`,
   `36,9`, `37,9`, `44,30`.
2. `daibutsuden: a hall of its own - the Great Buddha on the back wall, the offering box, the burner and four pillars (#522)`:
   name `Daibutsuden · Nara`; `interior === true`, `shopEnabled === false`, no `shopMenu`,
   `lanternLight === true`, no `daylight`, `npcs` empty; `shop` is
   `{ host: 'Nara', door: [36, 9], type: 'daibutsuden', doors: [[36, 9], [37, 9]] }`; boundary
   `[[4,1],[15,1],[15,10],[10,10],[10,11],[9,11],[9,10],[4,10]]`; transporters
   `[[9, 10, 'Nara', 36, 10, true]]`. Layers, exactly:
   - Collidables (13): wall on `4,1` `5,1` `6,1` `12,1` `13,1` `14,1`; buddha `7,1`; pillar `5,3`, `5,6`,
     `13,6`; pillar-hole `13,3`; saisen `9,5`; jokoro `9,7`.
   - Over Floor: `9,10` `lobby-mat_0_0`. Other and Tops empty.
   - Floor: `daibutsuden-in-floor_0_0` on x 4..14, y 4..9 and on `9,10`; the void elsewhere.
   - Colliders (44): x 4..14 on rows 1..3; `7,4`..`11,4`; `5,5`, `13,5`, `5,8`, `13,8`; `9,5`; `9,7`.
   - Every tile is the void, `lobby-mat_0_0` or a `daibutsuden-in-` sprite, and no `daibutsuden-in-` sprite is
     in any other room.
3. `daibutsuden: the box takes a coin and the burner gives its smoke as a temple's do, and the Buddha and the pillars say a line (#522)`:
   `I.match('daibutsuden-in-saisen_0_0', room)` is `{ kind: 'offering', group: 'temple', footprint: true }`
   and `daibutsuden-in-jokoro_0_0` is `{ kind: 'incense', group: 'temple', footprint: true }`; the temple's,
   the pagoda's and Zuihoden's own keys still match as they did; `buddha` -> `great-buddha`, `pillar-hole` ->
   `pillar-hole`, `pillar` -> `hall-pillar`, with and without `Shop.VENUES`, each `say` lower-case, 1..100
   characters; `null` for `wall` and `floor`; nothing in the room is of group `shop`; `nara-daibutsuden_0_0`
   in `cfg.rooms.Nara` is still `great-buddha-hall`. Played (`worldWith(false)`): from `enter('Nara', 36, 10)`
   and again from `(37, 10)`, `step('n')` is transported to `KEY` at 9,9; `step('n')` moves to 9,8; `step('n')`
   does not move, its interaction is `incense` / `temple` and `world.describe` starts `wafts the incense`; from
   `enter(KEY, 9, 6)` north is `offering` / `temple` (`makes an offering`); from 8,5 north and from 6,4 east
   `great-buddha`; from 13,6 north `pillar-hole`; from 5,6 north `hall-pillar`; from 9,9 `step('s')` is
   transported to `Nara` at 36,10.
4. `daibutsuden: at night the hall dims and the halo and the burner glow (#522)`: Zuihoden's night test with
   `daibutsuden-in-buddha_0_0` (one spot) and `daibutsuden-in-jokoro_0_0` (one spot, with a `pulse`); integer
   colours, `r <= 2.5`.
5. `daibutsuden: on a phone the camera looks up at the Great Buddha from the cells before his dais (#522)`:
   `game.lookUp.sprites['daibutsuden-in-buddha'] === 0`, and `generate_house_art.py` contains
   `LOOK_UP = {'daibutsuden-in-buddha': 0}` and the `.update(LOOK_UP)` line. With `G = 64` and
   `[mark] = LandmarkView.index([{ key: 'daibutsuden-in-buddha_0_0', left: 7 * G, top: G, width: 320, height: 256 }], look.sprites, G)`
   (the sprite's cell and size read from the room and the PNG), `mark.feet === 5 * G`. On the landscape phone
   (`{ viewH: 480, bar: 46, deadzone: 128, foot: 188 }`, as `kansai.test.js`), from each of the cells 7,5 8,5
   10,5 11,5: `aim` has `weight === 1`, `offset > 0`, and `y - offset - 240 <= G` (the view reaches his top:
   52 and 60 today). On desktop the look-up is not what decides: `room.worldWidth === 1280` and
   `room.worldHeight === 960`, the whole view, so the camera's bounds hold the room still.
6. `daibutsuden: its seven sprites are drawn in the house look's colours (#522)`: Zuihoden's art test with
   `SPRITES = { wall: [1, 3, 6, 16], buddha: [5, 4, 12, 28], pillar: [1, 3, 6, 16], 'pillar-hole': [1, 3, 6, 16],
   saisen: [1, 1, 6, 16], jokoro: [1, 1, 6, 16], floor: [1, 1, 3, 8] }`; `wall`, `buddha` and `floor` fill
   their cells and skip the silhouette check; the half rule skips `floor`; the `spriteMetadata` keys starting
   `daibutsuden-in-` are exactly the seven. And: the two pillars have the same alpha and differ in an opaque
   pixel; rows 0..15 (half-size) of the Buddha's columns 0..31 and 128..159 equal the wall's rows 0..15.

**`tools/tests/kansai.test.js`**, the two Nara tests that say the hall is shut (names unchanged):
- "the Great Buddha Hall stands over its court ...": the footprint loop becomes, as #521 does for Okayama's
  keep, `const door = (x, y) => y === hy + 7 && (x === hx + 5 || x === hx + 6)` and
  `assert.strictEqual(walkable(x, y), door(x, y), ...)`, with a comment (its two step cells, #522).
- "... answer a bump; it is walked to ...": the transporter assertion allows, beside `Osaka`, `LakeBiwa` and
  `ShrineNara_44_30`, a target whose room has `shop.host === 'Nara'`; the comment above it names the hall's
  door (#522). The bump at `[4, 7]` (cell 35,9) stays as it is.

**`tools/tests/shopfronts.test.js`**, "the committed world passes; ...": add
`'out["hall"] = doors["nara-daibutsuden_0_0"]'` and
`assert.deepStrictEqual(out.hall, [[5, 7], [6, 7]], 'a landmark\'s pair of doors comes from SHOP_DOORS (#522)')`.
The survey test in the same file fails until the docs row is removed (below).

If the full run shows another test that counts Nara's doors or rooms, change what it counts, not what it holds.

### Docs

- `docs/landmarks-and-towns.md`:
  - "Sealed landmarks": delete the `nara-daibutsuden` row; add "Nara's Great Buddha Hall (#522)" to "Already
    open".
  - the **Nara** bullet: the hall is solid over its footprint but for its two door cells (36,9), (37,9), the
    steps, which open into `Daibutsuden · Nara` (see Shop floors); and its last sentences: no building with a
    door but the hall and the shrine.
  - "Shop floors", after "And to Sendai": **And to Nara** (#522): the hall's pair of doors (a `SHOP_DOORS` row
    `[(5, 7), (6, 7)]`, `FRONTS['nara-daibutsuden'] = dict(interior='daibutsuden')`) opens into
    `Daibutsuden · Nara`, the DAIBUTSUDEN room of its own, no list; `ShopNara_36_9`, found by its marker.
  - the "A room of its own" bullet, after Zuihoden's sentences: `DAIBUTSUDEN`, built by `build_daibutsuden` on
    the lobby's floor and door column; the plan above; the three-row wall inside the outline and the Buddha a
    5x4 wall piece whose last row is solid floor; seven `daibutsuden-in-*` sprites by `generate_house_art.py`;
    nothing sold; `lanternLight` with two `Glows.SPRITES` rows; the box and the burner are the temple's rules;
    the Buddha and the pillars say a line; the Buddha is in `game.lookUp.sprites`.
  - "Pagodas", "Something to do": the offering pattern is now
    `/^(temple|pagoda|zuihoden|daibutsuden)-in-saisen/`.
- `docs/buildings-and-street-props.md`, the list of lantern-lit rooms' lights: add the halo and the burner
  (`daibutsuden-in-buddha`, `daibutsuden-in-jokoro`, #522).
- `docs/hud-input-touch.md`, "Looking up at landmarks": add the Great Buddha in Nara's hall (#522) to the
  indoor ones.
- `docs/generators-and-checks.md`, end of "House look": the seven `daibutsuden-in-*` sprites (#522) are drawn
  in the look by `generate_house_art.py`, the wall and the Buddha from one set of courses, held by
  `tools/tests/daibutsuden.test.js`; the tool also writes `LOOK_UP`.

## Data and interfaces

- `config.json`: `tilePalette` +7 (appended), `spriteMetadata` +7, `tileNames` +7; `game.lookUp.sprites` +1
  (`daibutsuden-in-buddha: 0`). Anchors: 1x1 `0.5, 0.5`; 1x3 `0.5, 1/6`; 5x4 `0.1, 0.125`.
- `rooms.ShopNara_36_9`: `name: 'Daibutsuden · Nara'`, `interior: true`, `shopEnabled: false`,
  `lanternLight: true`, no `shopMenu`,
  `shop: { host: 'Nara', door: [36, 9], type: 'daibutsuden', doors: [[36, 9], [37, 9]] }`, the boundary above,
  one hidden transporter 9,10 -> Nara 36,10. `rooms.Nara`: the colliders on 36,9 and 37,9 removed, two hidden
  transporters appended. No room is renamed.
- `roomgen.SHOP_DOORS`, `SHOP_TYPES`, `SHOP_BUILDERS`: one entry each; `FRONTS`: one row from `shut` to
  `interior='daibutsuden'`.
- `Interactions`: the temple's `incense` and `offering` patterns take `daibutsuden-in-`; three `flavour`
  rules. `Glows.SPRITES`: two rows. No save field, no `Shop.VENUES` row, no key binding, no new JS file.

## Tests

While working: `node tools/test_game.js daibutsuden kansai shopfronts temple zuihoden interior`. Once, before
committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check                   # includes the never-in-the-way check
python3 tools/check_generators.py          # shopfronts, generate_nara and generate_houses rebuild the same world
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # nothing in it enters this room; run it unchanged
```

`python3 tools/shopfronts.py` must list `Nara  nara-daibutsuden  door (36, 9)  open -> ShopNara_36_9 (daibutsuden)`
and end `0 problem(s)`. `node tools/play.js lint ShopNara_36_9` and `lint Nara` report nothing.
`node tools/play.js wanderers Nara` still says nobody can get in the way: Damian (14 Nov 2025) stands on 35,10,
two steps from either door, and wanderers keep off the cells round a door (worked out by hand; if `check`
reports him, do not add him to `wanderers_known.json`: move the `LANDMARKS` cell `(4, 8)` one west and say so).

In `play.js`: `goto Nara 36 10`, `move n` (in, at 9,9), `move n` twice (the second wafts the smoke), walk round
to 9,6 and `move n` (the offering); `goto` 8 5, `move n` (the Buddha); out by the mat to Nara 36,10. `play.js
reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), desktop and a phone size
(`?touch=1`, upright and on its side), with real keys and touches: from the Nandaimon walk up the court and up
the steps by each of the two cells (you are drawn on the steps, not under the hall); with the key held you
walk in and stop at the burner; make an offering (the wallet drops ¥5); bump the Buddha, the pillar with the
hole and a plain pillar; walk behind a pillar (it fades) and into the corners beside the dais; walk out and
keep walking south down the court. On the phone on its side, stand on 8,5: the camera lifts and his face is
under the HUD bar, not behind it. Once more with `?tod=night`: the room is dim, the halo and the embers glow,
he can still be made out. Screenshots to `/work/media/`: the steps and the door from the court, the room by
day and by night at desktop size, the room on the phone both ways. `node tools/browser/serve.js stop` before
finishing.

## Risks and open questions

- **"The cells above"** is read as the cells the ticket lists, (36,9) and (37,9). If the owner meant the row of
  the drawn doors, (36,8) and (37,8): those are behind the sprite's stone base and cannot be walked to without
  redrawing the hall, which the ticket rules out.
- **The art is specified, not drawn**, and the Buddha is the whole room. The face is 20px wide at half size:
  if it does not read as calm and downcast, simplify (two eye lines, the dot, a shadow under the nose) before
  adding. If the recess passes half the sprite, widen the halo or lighten the board lines. If the pale wall
  beside the dark recess looks cut out, carry a `CR[1]` shadow column down the wall pieces' inner edges.
- **A landscape phone sees his face only from the four cells before the dais** (the look-up is capped so the
  player keeps `foot` px below them). From the offering cell 9,6 it shows him from the shoulders down. If that
  disappoints on the screenshot, lower the figure in the sprite (a taller halo above a smaller head) before
  touching the camera.
- **One mat for two doors**: in by the east leaf, out in front of the west one, a cell aside, as at the
  concourse and the foyer.
- **Stone floor, white walls**: the room is lighter than Senso-ji's. If it reads as a street by day, the fix is
  the floor's tones (`ST[1]` / `ST[2]`), one line of `daibutsu_floor`.
- **The other landmark tickets edit the same tables** (#516, #519, #520, #521, #523: `SHOP_DOORS`, `FRONTS`,
  `SHOP_TYPES`, `SHOP_BUILDERS`, `SPRITES`, the flavour rules, the survey table, the `out[...]` lines of
  `shopfronts.test.js`). After a merge of master, re-run the map commands above instead of merging
  `config.json` or `tiled/` by hand (palette indices are appended in landing order).
- **The browser regression**: #537 (open) records its career lift checks failing on master. A failure there
  that this change cannot explain is that ticket's; say so in the summary.
- **Nothing to do but look, give and waft.** Crawling through the pillar is a line, not a mechanic; a souvenir
  stall or a monk is a later ticket.
