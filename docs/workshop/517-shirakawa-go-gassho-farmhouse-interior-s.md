# 517: the big gassho farmhouse by the bridge opens into a farmhouse museum (Shirakawa-go)

Part 3 of 4 of #499. All paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as
`gamev2: ... (#517)`.

The branch was fast-forwarded to `origin/master` (`96c64d32`) before this was written, so it holds #487 (rooms
keyed by door cell), #515 (Zuihoden, the nearest precedent) and the boot fix #532. Line numbers are at that
commit and are hints; find each place by the name given. Read from the code. One in-memory call of
`find_houses` with the new rows, one `generate_houses.py --dry-run --shops` and a few `play.js render`s were run;
nothing was built.

Pictures in `/work/media/`: `517-before-shirakawago.png` (the town), `517-before-two-gassho-colliders.png` (the
two big houses with blocked cells washed: the first door over the lane, the second against the tree line),
`517-reference-hearth-house.png` (a house with the hearth on boards: the look this room takes),
`517-reference-zuihoden-room.png` (the shop floor's shell with a two-row wall, which this room uses),
`517-reference-reused-kit.png` and `517-reference-way-out.png` (the sprites reused).

## Context

`shirakawa-gassho` (5x5, its prefab's door point is cell (2, 4)) is stamped twice by
`tools/generate_shirakawago.py`: at (17,6), door (19,10), over the lane; and at (18,23), door (20,27), against
the south border's trees. Both are solid: `tools/shopfronts.py` L95 declares the family `shut=LANDMARK`. Since
#436/#498 a landmark opens like any front.

Outcome: from the lane cell (19,11) you walk north into `Farmhouse · Shirakawa-go`: boards under a wall of
earth between smoke-dark posts, the sunken hearth with four cushions round it, farm tools and a straw raincoat
hung on the wall, a roped-off ladder up into the loft's hatch, a rack of silkworm trays and a stack of rice
bales. Nothing is sold; six things say a line. **The second big house stays shut**, with its reason declared
and held by a test.

## Approach

- **The shopfront mechanism as it is**: a `roomgen.SHOP_DOORS` row, a `SHOP_TYPES` row, the `FRONTS` row from
  `shut` to `interior='gassho'`, then `generate_houses.py --shops Shirakawago`. In memory this gives
  `ShopShirakawago_19_10`, front (19,11), not skipped: nobody stands on (19,10) or (19,11) on any date, the
  blog spots are (20,11) and (19,12).
- **A room of its own (`SHOP_BUILDERS['gassho'] = build_gassho`), not a `build_shop` layout.** The ticket says
  "a `SHOP_LAYOUTS` key"; the key it means is the `FRONTS` layout key, which is either table's. `build_shop`
  always sets a `shopMenu` and cannot place a 2x2 solid piece (the hearth); "Adding a building", item 5, in
  `docs/generators-and-checks.md` says a room that sells nothing is a builder. It is `build_zuihoden`'s shape:
  the shop floor's size, origin and door column, a two-row back wall inside the boundary, no `shopMenu`, nobody
  on staff, no light flag.
- **The room** (floor cell (0,0) = room cell (6,5); the wall is room rows 3-4):

  ```
  wall  w H T t w M w     w earth between posts   H the same with the loft's hatch   Tt farm tools on pegs (2x2)
  wall  | | | | | | |     M a straw raincoat and a sedge hat
    0   S L . z . . .     S a rack of silkworm trays, L the ladder (each 1x2: it stands on this cell, its top
    1   . z I i z . .       over the wall's lower half; the ladder under the hatch)
    2   . . i i . . .     Ii the hearth, home-irori (2x2, solid)   z a home's cushion (flat, walked over, a seat)
    3   . . . z . . .
    4   . . . . . . B     B rice bales
              ^ doormat, room (9,10); you arrive on (9,9); a held key goes on to the cushion (9,8), then bumps the hearth
  ```

  28 free cells, all reached from the door. The ladder is furniture: a `stand` with a rope across it, no
  transporter.
- **Reused as they are**: `home-irori_0_0` (and its `hearth` line), `home-wood-floor_0_0`,
  `home-zabuton-red_0_0` / `-indigo_0_0` (seats by the `home-zabuton` rule already in `Seats.js`),
  `home-agari_0_0`, `home-genkan_0_0`, `home-doormat_0_0` (the way out as the teahouses lay it). New: seven
  `gassho-in-*` sprites in `tools/generate_hokuriku_art.py`, as the ticket asks, in that file's own colours.
- **Room name `Farmhouse · Shirakawa-go`.** The label is 9 characters, so it counts down on both phone bars
  and `hud-phone-layout.test.js` needs no edit (a label over 11 would).
- **The second house, door (20,27), stays shut.** The cell in front, (20,28), is a maple of the south border
  and nothing walkable touches it; freeing it means re-seeding the border's woods (the trees after it move,
  the world map with them) for a second, identical museum 17 rows from the first. `find_houses` already skips
  it ("the cell in front of its door (20, 28) cannot be stood on"). Two things have to learn that:
  - **The audit.** `shopfronts.problems` fails every shut copy of a family declared `interior`. New table
    `SEALED` in `shopfronts.py`: `(room, door cell) -> why`, for a copy of an opened front that cannot open.
    The audit passes that copy and fails a `SEALED` row whose front has opened, whose family is not an
    `interior`, or that names no front in a room the world has.
  - **The name.** `find_houses` numbers a labelled front when its town has several of the label, skipped ones
    counted: the room would be `Farmhouse · Shirakawa-go 1` with no 2. A skipped front now takes no number
    and is not counted. No shop front is skipped anywhere today (the dry run prints none), so no name changes.
- **`generate_shirakawago.py` changes in comments only.** Its stamp seals the door; the `SHOP_DOORS` row opens
  it and `roomgen.OWNED_DOORS` keeps it through a town rebuild, as Zuihoden's.

## Changes

### `tools/generate_hokuriku_art.py`

A new section after `port_tower()` (L1004), before `SPRITES` (L1062), headed
`# ---- inside the gassho farmhouse (issue #517; tools/generate_houses.py GASSHO) ----`. Builders return the
half-size image (32px a cell; `canvas(cw, ch)`), `main()` doubles and registers. Use `R`, `timber_post`,
`timber_rail`, `stepped`, `speck`, `_ka().disc` and the `K_*` colours only (`K_TB*`, `K_EARTH`, `K_STRAW`,
`K_SOOT`, `K_IRON`, `K_BLACK`, `K_STEEL`, `K_GLASS_LO`, `K_PAPER*`, `K_SNOW`, `K_RED*`, `K_TEAL`).

Rules, held by `hokuriku-art.test.js` once the keys are in its table: sheet colours only, at most 24, none over
half a sprite's opaque pixels (the ink line counts), no `f3d890`, alpha 0 or 255, rectangles and pixels only,
ink on every silhouette pixel that is not on the canvas edge. So: `hl.outline(im)` on the three free-standing
pieces; the four wall pieces fill their box and have no outline. Light from the upper left.

`farm_wall(im, x0)` draws one cell's width of wall (32x64) from column `x0`, so every wall piece joins:
a smoke-dark beam (rows 0-6: `K_TB_LO`, five of `K_TB_DK`, `K_SOOT`); earth (rows 7-37: `K_EARTH[1]`, the
beam's shadow row `K_EARTH[3]`, every fourth row `K_EARTH[2]`, `speck` flecks of `K_EARTH[0]`); a post at
`x0..x0+3` from row 7 down (`timber_post`); a board wainscot (rows 38-63: a `timber_rail`, boards `K_TB` with a
`K_TB_DK` seam every 7px, a `K_TB_DK` foot). Earth must stay under half: that is why the wainscot starts at 38.

| key | cells | what (composition to keep; tune the pixels on a contact sheet) |
|---|---|---|
| `gassho-in-wall_0_0` | 1x2 | `farm_wall` alone |
| `gassho-in-wall-hatch_0_0` | 1x2 | `farm_wall`, then the loft's hatch cut through the beam: a timber frame about x 5..26, y 0..33 (lit west jamb, shaded east, a sill on rows 32-33), a dark opening x 7..24, y 0..31 (`K_SOOT`, `K_GLASS_LO` on alternate rows of its lower third), and in it the ladder running on up, dim: rails x 8..11 and 20..23, rungs x 12..19 on rows 5-7, 13-15, 21-23, 29-31 |
| `gassho-in-ladder_0_0` | 1x2, a `stand` | the ladder from the hatch's sill to the floor: rails x 8..11 and 20..23, rows 0..59 (lit west column, shaded east), rungs x 12..19 three rows deep from row 5 at a pitch of 8 (so they carry on the hatch's), dark feet; a red rope across it at about row 25 with a small paper tag hanging from it. Rails four wide and rungs three deep keep the ink line under half. The rails touch the top edge (no ink there: they join the hatch's) |
| `gassho-in-wall-tools_0_0` | 2x2 | `farm_wall` at 0 and 32, then, all between rows 8 and 37: a peg rail, and hung from it a hoe (timber handle, iron blade), a sickle (a stepped steel crescent), a two-man saw (a long steel blade, teeth along its lower edge, a timber grip) and a pair of round snowshoes (straw rings with lashings); a paper label card |
| `gassho-in-wall-mino_0_0` | 1x2 | `farm_wall`, then between rows 8 and 37: a sedge hat on a peg (a flat straw cone, stepped) over a straw raincoat in three ragged tiers of strands (`K_STRAW[1..4]`) |
| `gassho-in-trays_0_0` | 1x2, a `stand` | a timber rack about x 3..28, y 6..60: two posts, five shelves, on each a round bamboo tray seen from above and in front (straw rim, mulberry leaves in `K_TEAL`, white silkworms as single `K_SNOW[0]` pixels) |
| `gassho-in-bales_0_0` | 1x1 | three straw rice bales, two under one, each lying on its side: a lit top row, three rope bands, a shaded underside, about x 2..29, y 5..29 |

Add the seven to `SPRITES` after `shirakawa-bear-sign_0_0` (label = key without `_0_0`, scale 2) and to the
docstring's Shirakawa-go list. Look at them beside what they join before building the room:
`python3 tools/house_look.py --sheet /work/media/517-sprites.png --scale 3 assets/sprites/shirakawa-gassho_0_0.png assets/sprites/home-irori_0_0.png assets/sprites/home-wood-floor_0_0.png assets/sprites/gassho-in-*.png`.

### `tools/roomgen.py`

`SHOP_DOORS` (L94): add `'shirakawa-gassho_0_0': [(2, 4)]`, written exactly so; name the farmhouse and #517 in
the comment above it (L75).

### `tools/shopfronts.py`

- `FRONTS` L95: `'shirakawa-gassho': dict(interior='gassho'),` under a comment: the house by the bridge is a
  farmhouse museum (#517); its second copy cannot open, see `SEALED`. The `shirakawa-gassho-small` row stays.
- After `FRONTS`:

  ```python
  # A copy of an opened front that cannot open: (room, its first door cell) -> why. generate_houses.py skips
  # such a door by its own rules and prints why on every run; this row is what accounts for it here.
  SEALED = {
      ('Shirakawago', (20, 27)): 'nobody can stand in front of its door: (20, 28) is a tree of the south border; '
                                 'the house is looked at from the path (#517)',
  }
  ```
- `problems(cfg, doors, fronts=None, sealed=None)` (L189), `sealed` defaulting to `SEALED`. For a front `f`
  with `why = sealed.get((f['room'], f['doors'][0]))`:
  - shut, its row an `interior`, `why` set: no problem (today's failure 2 otherwise);
  - `why` set and the front leads somewhere, or its row is not an `interior`: one line naming the front, saying
    it has a `SEALED` row to take out, and why (it leads into `<room>` / its family is not opened);
  - after the loop, a line for each `sealed` key whose room is in `cfg['rooms']` and matched no front (a row
    for a room the world does not have is not looked at: the tests' small worlds).
- `table_problems(fronts=None, sealed=None)` (L210): a line for a `SEALED` row that is not
  `(str, (int, int)) -> non-empty str`.
- `main` (L235): a sealed copy prints `shut: <its SEALED reason>` instead of `shut: (no row)`.
- Module docstring: a paragraph on `SEALED` and the three new failures in "The audit fails on".

### `tools/generate_houses.py`

- After `ZUIHODEN_FLAVOUR` (L612), before `KINDS`:

  ```python
  # The big gassho farmhouse of Shirakawa-go, kept as a museum (issue #517): a room of its own on the shop's
  # floor (SW x SH, the same door column). Nothing is sold: the hearth, the tools, the straw coat, the ladder,
  # the silkworm trays and the rice bales say a line.
  #   wall:  w earth between timber posts   H the same with the loft's hatch   Tt farm tools on pegs (2 wide)
  #          M a straw raincoat and a sedge hat
  #   floor: . free   z a cushion (flat, walked over: a seat)   Ii the sunken hearth (2x2, a home's)   B rice bales
  #          against the wall, on the first row (1x2: it stands on this cell, its top over the wall's lower half):
  #          S a rack of silkworm trays   L the ladder to the loft, under the hatch: furniture, not a way up
  GASSHO = dict(wall='wHTtwMw',
                floor=['SL.z...',
                       '.zIiz..',
                       '..ii...',
                       '...z...',
                       '......B'],
                door=3, cushions=('home-zabuton-red_0_0', 'home-zabuton-indigo_0_0'))   # the first, at the hearth's head, is red
  GASSHO_WALL = {'w': ('gassho-in-wall_0_0', 1), 'H': ('gassho-in-wall-hatch_0_0', 1),
                 'T': ('gassho-in-wall-tools_0_0', 2), 'M': ('gassho-in-wall-mino_0_0', 1)}
  GASSHO_FURNITURE = {'I': ('home-irori_0_0', 2, 2), 'B': ('gassho-in-bales_0_0', 1, 1)}
  GASSHO_STANDS = {'S': 'gassho-in-trays_0_0', 'L': 'gassho-in-ladder_0_0'}
  # the hearth and the bales answer a bump too, but stand on the floor: play.js lint (flavour-no-front) holds their fronts
  GASSHO_FLAVOUR = ('gassho-in-wall-tools', 'gassho-in-wall-mino', 'gassho-in-ladder', 'gassho-in-trays')
  assert GASSHO['wall'][GASSHO['floor'][0].index('L')] == 'H', 'the ladder does not stand under the hatch'
  ```
- After `build_zuihoden` (L920), `build_gassho(name, host, front, family)`, its body `build_zuihoden`'s with
  these differences: the floor is `home-wood-floor_0_0` on every cell, then
  `it.put('Floor', GASSHO['door'], SH - 1, 'home-agari_0_0')` (the step board, as `build_chaya`);
  `it.back_wall([(c, *GASSHO_WALL[ch]) for c, ch in enumerate(GASSHO['wall']) if ch in GASSHO_WALL], 2, view=True)`;
  in the floor loop `z` puts `GASSHO['cushions'][min(n, 1)]` on Over Floor (`n` counts cushions in reading
  order), a `GASSHO_FURNITURE` letter is `it.prop(key, c, r, w, h)`, a `GASSHO_STANDS` letter is
  `it.stand(key, c, r)` and must be on row 0; the way out is
  `it.doorway(GASSHO['door'], host, front, n=1, mat='home-genkan_0_0')` with `home-doormat_0_0` on Over Floor at
  `(GASSHO['door'], SH)`; `room = it.room(name, shopEnabled=False)`;
  `check_interior(name, it, flavour=GASSHO_FLAVOUR, wide=('gassho-in-wall-tools',))`.
- `SHOP_BUILDERS` (L943): add `'gassho': build_gassho`.
- `SHOP_TYPES` (after L497):
  `'shirakawa-gassho': ('Farmhouse', 'gassho', None),   # a room of its own (GASSHO); sells nothing (#517)`.
- `find_houses`, the `labels` branch (L1084-1088): a front with `skipped` is not counted in `several`, does
  not advance `ordinal`, and is named without a number; reword the comment ("...several of that type that
  open"). The `else` branch (houses, lobbies) is untouched.
- Module docstring: the farmhouse in the list of fronts of "A THIRD KIND, THE SHOP" (L79-82) and one sentence
  after Zuihoden's (L131-133).

### `src/utils/Interactions.js`

After Zuihoden's three flavour rules (L116), under a comment (the gassho farmhouse museum of Shirakawa-go,
issue #517, `tools/generate_houses.py` GASSHO: nothing is sold; the hearth is a home's and says its line):

```js
{ kind: 'farm-tools', group: 'flavour', pattern: /^gassho-in-wall-tools/, footprint: true, say: 'a hoe, a sickle, a two-man saw and snowshoes, hung where the last hands left them' },
{ kind: 'straw-coat', group: 'flavour', pattern: /^gassho-in-wall-mino/, footprint: true, say: 'a straw raincoat and a sedge hat. the winter coat, for a valley that gets three metres of snow' },
{ kind: 'loft-ladder', group: 'flavour', pattern: /^gassho-in-ladder/, footprint: true, say: 'a ladder up to the loft where the silkworms were kept. roped off, and steeper than it looks' },
{ kind: 'silkworm-trays', group: 'flavour', pattern: /^gassho-in-trays/, footprint: true, say: 'trays for silkworms. the roof is this steep to make room for floors of them' },
{ kind: 'rice-bales', group: 'flavour', pattern: /^gassho-in-bales/, footprint: true, say: 'rice bales in woven straw. sixty kilos each, carried in on one shoulder' },
```

No change to `Seats.js`, `Glows.js` or `Shop.js`.

### Comments only

`tools/generate_shirakawago.py`: the docstring's "Nobody gets lost behind a farmhouse" paragraph and the
comment at `GASSHO` (L91) and at the second stamp (L95) say that the first house's door (19,10) is sealed by
the stamp and opened by `generate_houses.py --shops Shirakawago`, and that the second's (20,27) faces the tree
line and stays shut (`shopfronts.SEALED`); add that command to "Run from gamev2/".
`tools/generate_kanazawa.py` L50: add `python3 tools/generate_houses.py --shops Shirakawago` to the region's
order.

### Map data (rooms touched: `Shirakawago`, new `ShopShirakawago_19_10`; say so in the summary)

```bash
python3 tools/generate_hokuriku_art.py
python3 tools/generate_houses.py --shops Shirakawago
python3 tools/config_to_tiled.py ShopShirakawago_19_10 Shirakawago
node tools/play.js lint ShopShirakawago_19_10; node tools/play.js lint Shirakawago
node tools/play.js render ShopShirakawago_19_10 /work/media/517-room.png
```

The generator prints `built    ShopShirakawago_19_10 "Farmhouse · Shirakawa-go" - shirakawa-gassho, door (19, 10), the gassho shop floor`
and `skipped  ShopShirakawago_20_27 (shirakawa-gassho, door (20, 27)) - the cell in front of its door (20, 28) cannot be stood on`.
Expect in `git diff --stat`: `config.json`, seven new PNGs, `tiled/shopshirakawago_19_10.tmj` new,
`tiled/shirakawago.tmj`. In `config.json`: seven keys appended to `tilePalette`, seven entries each in
`spriteMetadata` and `tileNames`, the new room, and in `Shirakawago` only the collider on 19,10 gone and one
transporter appended (19,10 -> the room, 9,9). Every other room, `roomRenames` and `devhouse.world` are
unchanged: if not, stop and find out why. If the art tool leaves other PNGs modified with the same pixels,
restore them with `git checkout`. `check_generators.py` says if `assets/map` is stale (not expected: nothing
outdoors moves); only then run `python3 tools/make_worldmap.py --pil`.

### Tests

**New `tools/tests/gassho-farmhouse.test.js`**, on the pattern of `zuihoden.test.js` (its helpers `name`,
`layer`, `named`, `cells`, `interactions`). The room is found by its marker, never by its key:
`Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Shirakawago')`, exactly one, `[KEY, room]`.

1. `gassho farmhouse: the big house by the bridge has a door - its prefab, its shopfronts row and its cell in Shirakawa-go (#517)`:
   `tiled/prefabs/shirakawa-gassho.tmj` has one `kind=door` point, at (160, 288); `shopfronts.py` includes
   `'shirakawa-gassho': dict(interior='gassho'),`; `roomgen.py` includes `'shirakawa-gassho_0_0': [(2, 4)]`;
   `generate_houses.py` matches `/SHOP_BUILDERS = \{[^}]*'gassho': build_gassho/`. In `Shirakawago`: no
   collider on `19,10` or `19,11`; a hidden transporter on 19,10 into `KEY` at 9,9; x 17..21 on rows 6..9 and
   `17,10`, `18,10`, `20,10`, `21,10` solid; the town's transporter cells, sorted, are exactly
   `0,10 0,11 0,12 19,10 24,0 25,0` (no other door).
2. `gassho farmhouse: the second big house stays shut and SEALED says why (#517)`: in `Shirakawago` every cell
   of x 18..22, y 23..27 is solid and no transporter stands on one. One python snippet (as
   `shopfronts.test.js` runs them): `sf.SEALED` has `('Shirakawago', (20, 27))` and its reason includes
   `(20, 28)`; `sf.audit('.')` is `[]`; `sf.problems(cfg, sf.door_sprites(), sf.FRONTS, {})` is one line with
   `Shirakawago`, `shirakawa-gassho`, `(20, 27)` and `declares the interior`;
   `(20, 28) not in blog_to_npc.reachable_cells(cfg, 'Shirakawago')`; `generate_houses.find_houses(cfg,
   'Shirakawago', 'shop')` is two fronts, the first named `Farmhouse · Shirakawa-go` with no `skipped`, the
   second `skipped` with `(20, 28)` in its reason.
3. `gassho farmhouse: a museum room - the hearth on boards, tools on the wall, the ladder under the loft's hatch (#517)`:
   name `Farmhouse · Shirakawa-go`; `interior === true`, `shopEnabled === false`, no `shopMenu`, no
   `lanternLight`, `npcs` empty; `shop` is `{ host: 'Shirakawago', door: [19, 10], type: 'gassho' }`; boundary
   `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters
   `[[9, 10, 'Shirakawago', 19, 11, true]]`. Layers, exactly (`g(k)` = `gassho-in-<k>_0_0`):
   - Collidables: `6,3`, `10,3`, `12,3` `g('wall')`; `7,3` `g('wall-hatch')`; `8,3` `g('wall-tools')`; `11,3`
     `g('wall-mino')`; `6,4` `g('trays')`; `7,4` `g('ladder')`; `8,6` `home-irori_0_0`; `12,9` `g('bales')`.
   - Over Floor: `9,5` `home-zabuton-red_0_0`; `7,6`, `10,6`, `9,8` `home-zabuton-indigo_0_0`; `9,10`
     `home-doormat_0_0`. Other and Tops empty.
   - Floor: `home-wood-floor_0_0` on x 6..12, y 5..9 but `9,9`, which is `home-agari_0_0`; `9,10`
     `home-genkan_0_0`; the void elsewhere.
   - Colliders: x 6..12 on rows 3 and 4, `6,5`, `7,5`, `8,6`, `9,6`, `8,7`, `9,7`, `12,9` (21 cells).
   - No `gassho-in-` sprite in any other room.
4. `gassho farmhouse: nothing is sold, and the hearth, the tools, the coat, the ladder, the trays and the bales say a line (#517)`:
   `Interactions.match` of the five new keys is the five kinds above, group `flavour`, `footprint`, with and
   without `Shop.VENUES`, each `say` lower-case and 1..100 characters; `home-irori_0_0` is `hearth`; `null` for
   `g('wall')` and `g('wall-hatch')`; nothing on Collidables is of group `shop`. Played (`worldWith(false)`):
   `world.enter('Shirakawago', 19, 11)`, `step('n')` is transported to `KEY` and `world.here()` is 9,9;
   `step('n')` moves to 9,8 and `world.seatAt(9, 8)` is kind `cushion`; `step('n')` does not move and its
   interaction is `hearth`; bumps north from 8,5 `farm-tools`, from 11,5 `straw-coat`, from 7,6 `loft-ladder`,
   from 6,6 `silkworm-trays`; south from 12,8 `rice-bales`; from 9,9 `step('s')` is transported to
   `Shirakawago` at 19,11.
5. `gassho farmhouse: the wall pieces join, and the ladder runs on into the hatch (#517)`: decoded with
   `tools/png`: `wall`, `wall-mino` and each half of `wall-tools` are the same as `wall` in half-size rows 0..6
   and 38..63; `wall-hatch` is the same as `wall` in rows 38..63 and differs above; in the ladder's top row the
   opaque columns are two runs, and those columns of the hatch's row 31 are not the colour of its opening.

**`tools/tests/shopfronts.test.js`**: one new test,
`shopfronts: a copy that cannot open is passed by its SEALED row, and a stale SEALED row fails (#517)`, in the
first test's small world with a second `x-shop` at `13,4` (door (14, 7)) and rows
`{"x-shop": {"interior": "generic"}}`, the first front open: no `sealed` rows, one line naming `(14, 7)` and
`declares the interior`; `{("Town", (14, 7)): "no cell in front"}`, none; the same with (14, 7) opened too, one
line naming `(14, 7)` and `SEALED`; a second row `("Town", (1, 1))`, one line naming `(1, 1)`; a row for room
`"Nowhere"`, none; the family's row `shut` and no door open, one line naming `(14, 7)` and `SEALED`;
`sf.table_problems(sealed={("Town", (1, 1)): " "})` has a line. Its header comment gains #517.

**`tools/tests/hokuriku-art.test.js`**: the seven keys in `SPRITES` (`wall`, `wall-hatch`, `wall-mino`,
`ladder`, `trays` `[1, 2]`; `wall-tools` `[2, 2]`; `bales` `[1, 1]`), and the count in the header comment and
the three test names goes up by seven (21 to 28 on master; names stay unique).

**`tools/tests/kanazawa.test.js`**: L171, a door of Shirakawa-go or Toyama may lead into a shop room too:
`/^(House|Shop)/`, comment and message to match (#517). L239: `shopDoor` also holds for
`/^shirakawa-gassho_/` on `cx === x + 2`; `opened` (L255) gains `'Shirakawago shirakawa-gassho_0_0 19,10'`. Every
other cell of both big houses stays unwalkable.

### Docs

- `docs/landmarks-and-towns.md`:
  - "Sealed landmarks" (L186): delete the `shirakawa-gassho` row (the `-small` row stays); add the farmhouse
    by the bridge (#517) to "Already open" (L208); add the second house, Shirakawago (18,23), to the "Nobody can
    walk up to its front" bullet (L219) with `shopfronts.SEALED`.
  - the Shirakawa-go bullet (L457): the house by the bridge opens at (19,10) into `Farmhouse · Shirakawa-go`
    (see Shop floors); the one at (18,23) faces the tree line and is only looked at.
  - "Shop floors" (after "And to Sendai", L1448): **And to Shirakawa-go** (#517), in that paragraph's form:
    the door, the `SHOP_DOORS` and `FRONTS` rows, `ShopShirakawago_19_10`, the GASSHO room, no list.
  - the "A room of its own" bullet, after Zuihoden's sentences (L1574): `GASSHO`, `build_gassho`, the plan
    above, seven `gassho-in-*` sprites by `generate_hokuriku_art.py`, the home's hearth, boards and cushions,
    nothing sold, six lines, the ladder furniture; and in "Named by what the front sells" (L1585): a front
    that is skipped takes no number.
  - "Build order" (L481): `generate_houses.py --shops Kanazawa Shirakawago`, and the new room in the
    `config_to_tiled.py` list.
- `docs/generators-and-checks.md`:
  - "Shopfronts": `SEALED` in the paragraph on the table; failure 2 "unless `SEALED` accounts for that copy";
    a failure 7 (a `SEALED` row whose front is open, whose family is not an `interior`, or that names no
    front); "Adding a building" item 6: a copy of an opened front that `generate_houses.py` prints as `skipped`
    gets a `SEALED` row and a test that holds its reason to the world.
  - "House look" (L562): "All 28 sprites", and that seven of them are the farmhouse's inside (#517).

## Data and interfaces

- `config.json`: `tilePalette` +7 (appended), `spriteMetadata` +7, `tileNames` +7. Anchors `32 / width`,
  `32 / height`: 1x1 `0.5, 0.5`; 1x2 `0.5, 0.25`; 2x2 `0.25, 0.25`.
- `rooms.ShopShirakawago_19_10`: `name: 'Farmhouse · Shirakawa-go'`, `interior: true`, `shopEnabled: false`,
  no `shopMenu`, `shop: { host: 'Shirakawago', door: [19, 10], type: 'gassho' }`, the boundary above, one hidden
  transporter 9,10 -> Shirakawago 19,11. `rooms.Shirakawago`: the collider on 19,10 removed, a hidden
  transporter 19,10 -> the room 9,9. No room is renamed.
- `roomgen.SHOP_DOORS`, `SHOP_TYPES`, `SHOP_BUILDERS`: one entry each; `FRONTS`: one row from `shut` to
  `interior='gassho'`.
- New: `shopfronts.SEALED` (`(room, door cell) -> reason`); `problems` and `table_problems` take `sealed`.
- `find_houses`: a skipped labelled front is not numbered or counted.
- `Interactions`: five `flavour` rules. No save field, no `Shop.VENUES` row, no key binding.

## Tests

While working: `node tools/test_game.js gassho shopfronts kanazawa hokuriku`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # includes `shopfronts`, generate_shirakawago and generate_houses rebuilding the same world
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # nothing in it enters this room; run it unchanged
```

`python3 tools/shopfronts.py` must list `Shirakawago  shirakawa-gassho  door (19, 10)  open -> ShopShirakawago_19_10 (gassho)`,
the second copy as `shut:` with its `SEALED` reason, and end `0 problem(s)`. Both lints report nothing.

In `play.js`: `goto Shirakawago 19 11`, `move n` (in, at 9,9), `move n` (on the cushion), `move n` says the
hearth's line; `move s` twice walks out to Shirakawago 19,11. `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), desktop and a phone size
(`?touch=1`, upright and on its side), with real keys and touches: over the footbridge and along the lane to
(19,11), north through the door; sit on each cushion; bump the hearth, the tools, the coat, the ladder (from
7,6 and from 8,5), the trays and the bales; walk out; then walk the path at row 22 past the second house and
see it reads as a house whose front faces the trees. Screenshots to `/work/media/`: the door from the lane,
the room at both sizes, the second house. `node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **The second house stays shut**, by the ticket's own option: say so, and why, in the commit message and the
  summary. If the owner wants it open, the change is in `generate_shirakawago.py` (free (20,28) and join it to
  (23,27), which moves the border's trees and the world map), then delete the `SEALED` row and re-run
  `--shops Shirakawago`: it becomes `Farmhouse · Shirakawa-go 2`, and the first gains a `1`.
- **#516 and #502 are at their merge stage and edit the same places** (`SHOP_DOORS`, `FRONTS`, `SHOP_TYPES`,
  `SHOP_BUILDERS`, the flavour rules, `generate_hokuriku_art.py`'s `SPRITES` and docstring, the counts in
  `hokuriku-art.test.js`, `kanazawa.test.js` L171 and `shopDoor`, the survey table). After a merge of master:
  keep both sides' rows, recount the art test, and re-run the map commands above instead of merging
  `config.json` or `tiled/` by hand. #516 hands a builder the room's key: give `build_gassho` the signature the
  other builders have by then. #502 adds `sells=False` to `build_shop`; this room stays a builder (the hearth).
- **The player's start beside Damian.** The room's exit is a new arrival cell for `Trips.standNear` in
  Shirakawa-go. Worked out by hand the starts stay (21,11) and (31,5); `kansai.test.js` L1087 holds them. If
  one moves, report it; do not edit the expectation to suit.
- **Wanderers.** (19,11) and the door become doorway cells, which wanderers keep off; Damian's home (19,12) is
  two cells from the door and is not one. `play.js check` should report nobody new; if it does, report it, do
  not add to `wanderers_known.json`.
- **The art is specified, not drawn.** The ladder is the risk: thin timber inside an ink line can put ink over
  half (widen the rails before anything else), and its rails must meet the hatch's. If the ladder does not
  read as going up through the wall, deepen the hatch's frame; keep it a `stand` so its feet are on the boards.
  The tools must read at 32px a cell: four big shapes, not eight small ones.
- **A two-row wall on a landscape phone**: the room is eight rows tall, so the camera follows the player and
  stops at the door (#481), as in Zuihoden. Check the hatch and the tools are on screen from row 0.
- **Portrait phone**: if the upright phone shrinks to a band after a key press, that is #509, not this change:
  say so.
