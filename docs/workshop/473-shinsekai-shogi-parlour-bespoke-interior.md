# 473: the Shinsekai shogi parlour opens into a tatami room of boards (ShopOsaka4)

Part 3 of 3 of #455. All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at
`f8a9338e` (master with #472 and #474 in). Read from the code; one in-memory call of `find_houses`, one
`hl.text_mask('王将')` and three `play.js render`s of existing rooms were run, nothing was built or prototyped.
Commit the implementation as `gamev2: ... (#473)`.

Pictures: `/work/media/473-before-shogi-front.png` (the shut front, its door cell 10,37 and the owl below it),
`473-reference-home-kit.png` (a house: the tatami, cushions and view this room reuses),
`473-reference-gallery-floor.png` (the shooting gallery, the nearest shop floor: one-row wall with hung pieces).

## Context

`osaka-shogi-parlour` (3x4, stamped at Osaka 9,34 by `tools/generate_osaka.py` L288; its prefab's door point is
cell (1, 3), so the door is 10,37) has a solid door: `tools/shopfronts.py` L89 declares it
`shut='no interior yet (#455)'`. It gets a shop floor of its own in the house look by the mechanism of #453,
exactly as #472 and #474 did: a `roomgen.SHOP_DOORS` row, a `SHOP_TYPES` row, a layout under a new key, and its
`FRONTS` row naming that key.

Outcome: walk up from the plaza cell 10,38 into `Shogi parlour · Osaka`: tatami under a plaster-and-post wall,
three low boards with a game on each and a cushion either side of every board, the club's name tags and a
framed `王将` on the wall, the keeper's desk (the till) and a shelf of boards in the back corners.

## Approach

- **A `SHOP_LAYOUTS` row built by `build_shop`, no `SHOP_BUILDERS` row.** `build_shop` lacks one thing: a piece
  laid flat on the floor and walked over (the cushions). It gains a `flat` table, three lines; a builder would
  be a copy of the rest.
- **Layout key `shogi`**, constant `SHOGI`, sprite prefix `shogi-in-`, `Shop.VENUES` id `shogi`.
- **The room, on the shop floor's 7x5 cells** (floor cell (0,0) = room cell (6,5); door column 3):

  ```
  wall  N n n w F f w     N the name-tag board (3)   F the framed 王将 (2): hung, layer Other   w bare wall
    0   D . . . . . H     D the keeper's desk (the till)   H a shelf of folding boards and piece boxes
    1   . y . y . y .     y home-zabuton-indigo, flat (Over Floor, walked over)
    2   . A . G . A .     A / G a board on its legs, two games (board-a, board-b)
    3   . z . z . z .     z home-zabuton-red, flat
    4   . . . . . . .     boards (home-wood-floor): the strip inside the door; rows 0-3 are tatami
              ^ mat, room (9,10); you arrive on (9,9); straight up is a cushion (9,8), then the middle board
  ```

  Every cushion has a free cell behind it (row 0 or row 4), so each is walked onto towards its board. Nothing is
  closed off: 30 free cells, all reached from the door.
- **Reused as they are**: `home-tatami-green_w` / `_e` (laid as a home's), `home-wood-floor_0_0`,
  `home-zabuton-indigo_0_0` / `-red_0_0`, `lobby-mat_0_0`. New: seven `shogi-in-*` sprites.
- **A one-row wall of its own tile** (as the crab shop, the gallery and the okonomiyaki house), not the home's
  two-row wall: a two-row wall is inside the boundary and is cut off on a phone held sideways (#481).
- **Sitting needs no rule here.** #488 (at its merge stage when this was written) adds
  `{ kind: 'cushion', pattern: /^home-zabuton-/, open: true, ... }` to `Seats.js`: a cushion is sat on where
  you stop. This room uses those cushions, so they are seats the day that rule is on the branch.
  **Do not edit `Seats.js`.** Check with `grep -n home-zabuton src/utils/Seats.js`: if the rule is there, add
  the seat assertions below; if not, leave them out and say in the summary that the cushions are floor until
  #488 lands.
- **The desk is the till** (every shop floor has one; `check_interior` and the Osaka tests expect it): a new
  list off the existing catalogue, tea over a long game. The boards, the name tags, the frame and the shelf each
  say a line. No poster, so no Time Travel clock.
- **The room is `ShopOsaka4`, and three rooms move up one.** Shop rooms are numbered in door order (y, then x);
  with the door added `find_houses` gives: okonomiyaki `1`, crab `2`, kushikatsu `3`, **shogi `4`**, shooting
  gallery `5` (was 4), tachinomi `6` (was 5), dragon ramen `7` (was 6). The door is not skipped (10,38 is free,
  walked to, nobody and no blog spot on it). Tests, comments and docs that name the old numbers change here.
  If #470, #471 or #487 landed first the numbers (or the key's form) differ: **take the key from what
  `generate_houses.py --shops Osaka` prints for door (10, 37)** and read "ShopOsaka4..7" below accordingly.
- **`generate_osaka.py` changes in comments only.** No front is wired there: its stamp seals every door, and the
  `SHOP_DOORS` row is what opens this one (`generate_houses.py --shops`) and keeps it open through a rebuild
  (`roomgen.OWNED_DOORS`), as for the ramen front.

## Changes

### `tools/generate_house_art.py`

A new section between the okonomiyaki house's and `SPRITES` (L2230), headed
`# ---- the shogi parlour of Shinsekai, Osaka (issue #473; tools/generate_houses.py SHOGI) ----`. Builders
return the half-size image (32px a cell); `main()` doubles and registers. Use `hl.*`, `f`, `dot`, `lit`,
`TIMBER` (below `W`) and the ramp names `CR RD GD GN ST NT` (L853-857); rectangles, single pixels,
`hl.pixmap` / `hl.stamp` for hand-set pictures, `hl.text` for the kanji. No `ImageDraw`.

Rules, held by the test below: every opaque colour a `house_look.RAMPS` tone, `hl.INK` or a `TIMBER` tone (none
is a `SWAP` key); never `f3d890`; alpha 0 or 255; `hl.outline(im)` on every sprite but the wall tile; no colour
over half a sprite's opaque pixels; colour counts as in the table. Light from the upper left; a face is boarded,
lined or shaded, never flat. The timber is the front's: dark boards, pale kaya for the boards and tags.

| key | cells | what (composition to keep; tune the pixels on a contact sheet) | colours |
|---|---|---|---|
| `shogi-in-wall_0_0` | 1x1 | fills its cell, tiles sideways, no outline: a beam (rows 0-3: `W[2]` / `W[1]` / `W[0]`), sand plaster (rows 4-17: `CR[2]`, the beam's shadow row `CR[1]`, a few flecks `CR[1]` and `CR[3]`), a dark boarded wainscot (rows 18-31: a rail `W[3]`, boards `W[1]`, a seam `W[0]` every 8px, foot `W[0]`), and one post at x 0-2 from row 4 down (`W[3]` / `W[2]` / `W[1]`) so posts stand a cell apart | 4-16 |
| `shogi-in-nameboard_0_0` | 3x1 | hung: a timber board in a lit frame (x 2..93, y 2..29, ground `W[1]`), two rails of upright name tags (each about 4x9, pitch 5): pale wood (`W[5]`, lit edge `CR[2]`), two or three ink strokes down each (`NT[2]`), every sixth tag's strokes red (`RD[1]`), one peg on the lower rail empty | 8-24 |
| `shogi-in-frame_0_0` | 2x1 | hung: a dark frame (about x 6..57, y 3..28, `W[1]` lit `W[3]` / `W[0]`), a wide `CR[2]` mount, `CR[3]` paper in the middle with `王将` centred (`hl.text(..., '王将', NT[2])`, 23x11 px), a red seal 3x3 (`RD[1]` / `RD[2]`) at the paper's lower right. The mount is what keeps paper and mount each under half | 6-16 |
| `shogi-in-board-a_0_0` | 1x1 | `shogi_board(game)`: a thick kaya board on stub legs, seen as the kit's furniture is (top face, then its front edge): top face about x 6..24, y 4..22 (`W[5]`, grid lines `W[4]` every 2px each way: 9 files, 9 ranks), front edge 3 rows (`W[3]`, foot `W[2]`), two legs under it (`W[1]`), a small piece stand either side (`W[3]`, about 4x4, lower left and upper right). Pieces are single pale pixels (`CR[3]`) on the squares. Game a, the start: ranks 1 and 9 full, the two big pieces on ranks 2 and 8, pawns across ranks 3 and 7; stands empty | 6-16 |
| `shogi-in-board-b_0_0` | 1x1 | the same drawing, game b, a middle game: about 26 pieces, a castle in each player's own left corner, the centre broken open, two promoted pieces (`RD[2]`), three pieces on each stand. Same silhouette as board-a | 6-16 |
| `shogi-in-desk_0_0` | 1x1 | the keeper's desk from the customers' side (x 2..29): a timber top (rows 9-14: `W[4]`, back edge `W[5]`, nosing `W[3]`), boards under it (`W[2]`, seams `W[1]`) with a cream fee card (three red strokes); on top a steel cash tin with a slot (`ST`), an iron teapot (`NT[3]` / `ST[1]`) and two cups of tea (`CR[3]`, `GN[3]`), an open ledger (`CR[3]`, lines `ST[2]`) | 8-24 |
| `shogi-in-shelf_0_0` | 1x1 | a low open timber cabinet (x 2..29, y 7..29, `W[2]` lit): upper shelf folding boards stood on edge (`W[5]` / `W[4]`, a hinge line), lower shelf stacked piece boxes (`W[1]`, cream labels); on its top a chess clock (a `ST` case, two `CR[3]` dials, two buttons) | 8-24 |

Add the seven to `SPRITES` after the okonomiyaki house's (L2323), label = key without `_0_0`, and a paragraph
to the docstring's list after the okonomiyaki house's (L77-87): the shogi parlour of Shinsekai, issue #473,
`tools/generate_houses.py SHOGI`; the frame's `王将` is PixelMplus12; the two boards are one drawing.

Look at them beside the front and the kit they join before building the room:
`python3 tools/house_look.py --sheet /work/media/473-sprites.png --scale 3 assets/sprites/osaka-shogi-parlour_0_0.png assets/sprites/home-zabuton-red_0_0.png assets/sprites/home-tatami-green_w.png assets/sprites/shogi-in-*.png`.

### `tools/roomgen.py`

`SHOP_DOORS` (L73-82): add `'osaka-shogi-parlour_0_0': [(1, 3)]`, written exactly so (`osaka.test.js` reads it
as text); name the parlour and #473 in the comment above (L67-72).

### `tools/shopfronts.py`

Replace L89 with `'osaka-shogi-parlour': dict(interior='shogi'),`, moved up beside Osaka's other `interior`
rows. No other row changes.

### `tools/generate_houses.py`

- The layout comment (L237-241): add `flat`, a character -> sprite laid on the floor and walked over (Over
  Floor: a cushion).
- After `GALLERY` (L311-320):

  ```python
  # Shinsekai's shogi parlour (issue #473): tatami under a plaster-and-post wall hung with the club's name tags
  # and a framed 王将, the keeper's desk (the till) and a shelf of boards in the back corners, three boards on
  # their legs with a cushion either side of each (a home's zabuton: sat on where you stop), boards inside the door
  SHOGI = dict(wall='NnnwFfw',
               floor=['D.....H',
                      '.y.y.y.',
                      '.A.G.A.',
                      '.z.z.z.',
                      '.......'],
               door=3, back='shogi-in-wall_0_0',
               ground=lambda c, r: 'home-wood-floor_0_0' if r >= 4 else f"home-tatami-green_{'we'[(c + r) % 2]}",
               kit={'N': ('shogi-in-nameboard_0_0', 3), 'F': ('shogi-in-frame_0_0', 2), 'D': ('shogi-in-desk_0_0', 1),
                    'H': ('shogi-in-shelf_0_0', 1), 'A': ('shogi-in-board-a_0_0', 1), 'G': ('shogi-in-board-b_0_0', 1)},
               flat={'y': 'home-zabuton-indigo_0_0', 'z': 'home-zabuton-red_0_0'})
  ```
- `SHOP_LAYOUTS` (L322): add `'shogi': SHOGI`.
- `SHOP_TYPES`, with Osaka's rows (after L346):
  `'osaka-shogi-parlour': ('Shogi parlour', 'shogi', 'office-shelf-drinks_0_0'),    # its layout has no S (#473)`.
- `SHOP_FLAVOUR` (L348): add `'shogi-in-desk'`, `'shogi-in-board'`, `'shogi-in-shelf'` (`check_interior` then
  holds each to a free cell below it).
- `build_shop` (L508): `flat = layout.get('flat', {})` beside `kit` (L515); in the floor loop, after the
  `if ch in kit:` branch (L530-535), `elif ch in flat: it.put('Over Floor', c, r, flat[ch])`. Nothing else.
- Module docstring (L67-93): add the shogi parlour to the list of Osaka's fronts and one sentence on `SHOGI`
  after `GALLERY`'s.

### `src/Shop.js`

- `Shop.VENUES`, after `shateki` (L1013):

  ```js
  // Shinsekai's shogi parlour (ShopOsaka4, a Shop<Town><n> room's `shopMenu`, issue #473): tea over a long
  // game, off the catalogue, at the keeper's desk - no stamp, no fish bought
  shogi: { title: 'SHOGI PARLOUR', sells: i => ['green-tea', 'canned-coffee', 'onigiri'].includes(i.id) },
  ```
- Comments: L996 `ShopOsaka5` -> `6` (tachinomi), L1002 `ShopOsaka6` -> `7` (ramen), L1011 `ShopOsaka4` -> `5`
  (gallery).

### `src/utils/Interactions.js`

- After the okonomiyaki `venue` rule (L36), under a comment naming the parlour, `SHOGI` and #473:
  `{ kind: 'venue', group: 'shop', pattern: /^shogi-in-desk/, footprint: true, room: 'venue' },`
- After the shooting gallery's four (L111), under a comment (Shinsekai's shogi parlour, issue #473):

  ```js
  { kind: 'shogi-board', group: 'flavour', pattern: /^shogi-in-board/, footprint: true, say: 'a game left mid-move. the rook is in trouble, and it is somebody else\'s turn' },
  { kind: 'shogi-ranks', group: 'flavour', pattern: /^shogi-in-nameboard/, footprint: true, say: 'wooden name tags in order of rank. the top row has not changed in thirty years' },
  { kind: 'shogi-osho', group: 'flavour', pattern: /^shogi-in-frame/, footprint: true, say: 'osho: the king. shinsekai still sings about the man who played here' },
  { kind: 'shogi-shelf', group: 'flavour', pattern: /^shogi-in-shelf/, footprint: true, say: 'folding boards, pieces worn smooth, and a clock that ticks louder than anyone talks' },
  ```

`src/utils/Seats.js`: no change (see Approach).

### `tools/generate_osaka.py` (comments only)

L85 (`ShopOsaka1..7`, add #473), L188-192 (seven are opened; Shinsekai's are the kushikatsu counter, the shogi
parlour, the shooting gallery, the stand bar and the dragon ramen shop, `ShopOsaka3..7`), L278-281 (the same,
#473 added). `# door (10, 37)` at L288 stays.

### Map data (rooms touched: `Osaka`, `ShopOsaka4` to `ShopOsaka7`; say so in the summary)

In this order:

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Osaka
python3 tools/config_to_tiled.py ShopOsaka4 ShopOsaka5 ShopOsaka6 ShopOsaka7 Osaka
for r in ShopOsaka4 ShopOsaka5 ShopOsaka6 ShopOsaka7 Osaka; do node tools/play.js lint $r; done
node tools/play.js render ShopOsaka4 /work/media/473-room.png
```

The generator prints `built    ShopOsaka4 "Shogi parlour · Osaka" - osaka-shogi-parlour, door (10, 37), the
shogi shop floor` and six more `built` lines. Expect in `git diff --stat`: `config.json`, seven new PNGs,
`tiled/shoposaka4.tmj` to `shoposaka6.tmj` changed, `tiled/shoposaka7.tmj` new, `tiled/osaka.tmj`. In
`config.json`: seven keys appended to `tilePalette`, seven entries each in `spriteMetadata` and `tileNames`;
rooms `ShopOsaka4..7`; in `Osaka` only the collider on 10,37 gone, three transporters retargeted (39,37 ->
`ShopOsaka5`, 41,37 -> `6`, 45,37 -> `7`) and one appended (10,37 -> `ShopOsaka4` 9,9). `ShopOsaka5..7` must
be the old `ShopOsaka4..6` but for their key, and `ShopOsaka1..3` unchanged: if a layer of theirs differs, or
anything else in `Osaka` or another room changes, stop and find out why. `roomRenames` stays `{}` (a shift
cannot be written there: the old keys are still rooms). `devhouse.world` does not change. `check_generators.py`
says if `assets/map` is stale (not expected: nothing outdoors moves); only then run
`python3 tools/make_worldmap.py --pil`.

### Tests

**New `tools/tests/shogi-parlour.test.js`**, on the pattern of `shooting-gallery.test.js`, but finding the room
by its door so a later renumbering does not touch it:
`const [key, room] = Object.entries(cfg.rooms).find(([, r]) => r.shop && r.shop.host === 'Osaka' && String(r.shop.door) === '10,37')`.

1. `the shogi parlour's door is open: its prefab, its shopfronts row and its cell in Osaka (#473)`: the
   prefab's door points are `[[96, 224]]`; `shopfronts.py` includes
   `'osaka-shogi-parlour': dict(interior='shogi'),` and not `'osaka-shogi-parlour': dict(shut=`;
   `generate_houses.py` includes `'shogi': SHOGI` and `SHOP_BUILDERS` has no `shogi`; in `Osaka` no collider on
   `10,37`, a hidden transporter there into `key` at 9,9; `9,37`, `11,37`, `9,36`, `10,36`, `11,36` solid.
2. `the shogi parlour is three boards on tatami, a cushion either side of each, the desk and the shelf at the back (#473)`:
   name `Shogi parlour · Osaka`; `interior`, `shopEnabled === false`, `shopMenu === 'shogi'`;
   `shop` `{ host: 'Osaka', door: [10, 37], type: 'shogi' }`; boundary
   `[[6,5],[13,5],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters
   `[[9, 10, 'Osaka', 10, 38, true]]`. Layers, exactly:
   - Collidables: `shogi-in-wall_0_0` on `6,4`..`12,4`; `6,5` desk; `12,5` shelf; `7,7` and `11,7` board-a;
     `9,7` board-b (12 tiles).
   - Other: `6,4` nameboard, `10,4` frame. Tops empty.
   - Over Floor: `7,6`, `9,6`, `11,6` `home-zabuton-indigo_0_0`; `7,8`, `9,8`, `11,8` `home-zabuton-red_0_0`;
     `9,10` `lobby-mat_0_0`.
   - Floor: for x 6..12, y 5..8 `home-tatami-green_` + `'we'[(x - 6 + y - 5) % 2]`; `home-wood-floor_0_0` on
     x 6..12, y 9 and on `9,10`; the void elsewhere.
   - Colliders, exactly: x 6..12 on row 4, `6,5`, `12,5`, `7,7`, `9,7`, `11,7` (12 cells): every cushion cell
     is free.
   - No sprite of another shop's kit (`office-` but the void, `crabshop-`, `karaoke-in-`, `omiyage-in-`,
     `drugstore-in-`, `shateki-in-`, `okonomiyaki-in-`), and no `shogi-in-` sprite in any other room.
3. `in the parlour the desk opens SHOGI PARLOUR and the boards, name tags, frame and shelf say a line (#473)`:
   `Interactions.match('shogi-in-desk_0_0', room, venues)` is `{ kind: 'shogi', group: 'shop', footprint: true }`
   and `null` in `cfg.rooms.Osaka`; the four flavour kinds above for `board-a`, `board-b`, `nameboard`, `frame`,
   `shelf`, each `say` 1..100 characters; `null` for the wall, both cushions and a tatami tile. The list:
   ids sorted `['canned-coffee', 'green-tea', 'onigiri']`, title `SHOGI PARLOUR`, no `buys`, no `grills`.
   Played (`worldWith(false)`, as `osaka.test.js` L232-246): `world.enter(key, 9, 9)`; `step('n')` moves to 9,8
   (a plain step: the cushion is floor); `step('n')` does not move and its `interaction.kind` is `shogi-board`;
   from `enter(key, 6, 6)`, `step('n')` does not move and `world.describe(interaction)` matches
   `/^opens the SHOGI PARLOUR shop: /`. **Only if `Seats.js` has the `home-zabuton-` rule**: for each of the six
   cushion cells `world.seatAt(x, y)` is kind `cushion`, key `home-zabuton-…`, not `solid`; `seatAt(9, 7)` is
   `null`.
4. `the shogi parlour's seven sprites are drawn in the house look's colours (#473)`: the gallery's art test
   (L74-101) with `SPRITES = { wall: [1, 4, 16], nameboard: [3, 8, 24], frame: [2, 6, 16], 'board-a': [1, 6, 16],
   'board-b': [1, 6, 16], desk: [1, 8, 24], shelf: [1, 8, 24] }`, plus: no `f3d890`;
   `Object.keys(cfg.spriteMetadata)` starting `shogi-in-` are exactly the seven; the two boards have the same
   alpha (one silhouette) and differ in at least one opaque pixel.

**`tools/tests/osaka.test.js`**: `SHOPS` (L35-42) gains
`ShopOsaka4: ['osaka-shogi-parlour', 10, 37, 'Shogi parlour · Osaka', 'shogi', 'shogi-in-desk_0_0']` and the
gallery, tachinomi and ramen rows become `ShopOsaka5..7` (key order); its comment and the two test names that
say "six" (L59, L130) say seven and name the parlour and #473 (names stay unique); `r6 = cfg.rooms.ShopOsaka6`
(L156) -> `ShopOsaka7`. The loops over `SHOPS` then cover the new door (open cell, name, flags, marker, till,
the walk in and out stitched and not, the `SHOP_DOORS` / `SHOP_TYPES` text).

**`tools/tests/shooting-gallery.test.js`** L5, L24, L28: `ShopOsaka4` -> `ShopOsaka5`.
**`tools/tests/ramen-bar.test.js`** L1, L12, L45: `ShopOsaka6` -> `ShopOsaka7`.
`shopfronts.test.js` needs no edit. After regenerating, `grep -rn "ShopOsaka[4-7]" src tools docs` and read each
hit; if the full run shows another test naming a room by number, update the number, not what it asserts.

### Docs

- `docs/landmarks-and-towns.md`:
  - the Osaka bullet (L98-102): six open in Shinsekai's sentence become seven overall, the shogi parlour (10,37)
    listed between the kushikatsu counter and the shooting gallery, `ShopOsaka3..7`, #473 added; **the shut-doors
    sentence** becomes "sign tower A, the gyoza izakaya and the arcade stay shut". If #470 or #471 is already on
    the branch (its `FRONTS` row says `interior`), drop that front too, and if both are, reread the whole
    sentence, `buildings-and-street-props.md` L113-116 and the `generate_osaka.py` comments so they say what
    is true: every Shinsekai front with a door opens, the gacha fronts have no door, sign tower A is not placed.
  - L663-665 (`ShopOsaka1..7`, #473); "Shop floors" L1245-1252 (the parlour, `Shogi parlour · Osaka`, list
    `shogi`, the SHOGI floor; `ShopOsaka3..7`; opening it moved the three after it up one); the layouts bullet,
    after `GALLERY`'s sentences (L1284-1288): `SHOGI`, the plan above, its seven `shogi-in-*` sprites in the
    house look, the home's tatami and `home-zabuton` cushions (seats by the home cushion's rule), the desk is
    the till, the boards, name tags, frame and shelf each say a line, and the new `flat` table beside `kit` in
    the sentence that explains `ground` / `back` / `kit` (L1263-1268); L1306: add `shogi` to the `shopMenu` list.
- `docs/buildings-and-street-props.md` L113-116: the same seven doors and room numbers.
- `docs/shop-and-economy.md` L23: add `shogi-in-desk`, `"shopMenu": "shogi"`, issue #473, and its list (SHOGI
  PARLOUR, Shinsekai's shogi parlour, `ShopOsaka4`: Green Tea, Canned Coffee, Onigiri); `ShopOsaka5` -> `6`
  (stand bar), `ShopOsaka4` -> `5` (shateki); L25 `ShopOsaka6` -> `ShopOsaka7`.
- `docs/generators-and-checks.md`, end of "House look" (after L523): the shogi parlour's seven `shogi-in-*`
  sprites are drawn in the look by the section after the okonomiyaki house's and held by
  `tools/tests/shogi-parlour.test.js`.

## Data and interfaces

- `config.json`: `tilePalette` +7 (appended), `spriteMetadata` +7, `tileNames` +7. Anchors: 1x1 `0.5, 0.5`;
  2x1 `0.25, 0.5`; 3x1 `1/6, 0.5`.
- `rooms.ShopOsaka4`: `name: 'Shogi parlour · Osaka'`, `interior: true`, `shopEnabled: false`,
  `shopMenu: 'shogi'`, `shop: { host: 'Osaka', door: [10, 37], type: 'shogi' }`, the shop floor's boundary, one
  hidden transporter 9,10 -> Osaka 10,38. `rooms.Osaka`: a hidden transporter 10,37 -> `ShopOsaka4` 9,9.
- Room keys: the shooting gallery, tachinomi and ramen shop become `ShopOsaka5..7`.
- A shop layout may carry `flat` (character -> sprite on Over Floor, walkable).
- `Shop.VENUES.shogi` (new); `Interactions`: one `venue` rule, four `flavour` rules; `Seats`: unchanged.
- `tools/shopfronts.py FRONTS`: one row from `shut` to `interior='shogi'`; `roomgen.SHOP_DOORS`, `SHOP_TYPES`,
  `SHOP_LAYOUTS`: one entry each; `SHOP_FLAVOUR`: three.

## Tests

While working: `node tools/test_game.js shogi osaka shopfronts shooting ramen seats`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # includes `shopfronts`: no problem line for this front
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # nothing in it enters a Shop room; run it unchanged
```

`python3 tools/shopfronts.py` must list `Osaka  osaka-shogi-parlour  door (10, 37)  open -> ShopOsaka4 (shogi)`.
`node tools/play.js lint Osaka ShopOsaka4` reports nothing unreachable.

In `play.js`: `goto Osaka 10 38`, `move n` (in, at 9,9), `move n` (on the cushion), `move n` says the board's
line; `move s` twice walks out to Osaka 10,38. `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), desktop and a phone size
(`?touch=1`, upright and on its side), with real keys and touches: walk from the station through the gate to the
front; the door is in view from the plaza and not hidden by the owl; in; onto a cushion on each side of a
board (sat low if #488's rule is in); bump a board, the name tags, the frame and the shelf; open the list at the
desk and buy a tea; walk out; then into the shooting gallery and the ramen shop to see they are the rooms they
were. Screenshots to `/work/media/`: the room at both sizes, the open list, the front's door from the street.
`node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **Room numbers move again.** A browser's saved "Paint the board" cells for `ShopOsaka4..6` now sit against the
  room one earlier in door order; `roomRenames` (#486) cannot carry a shift. #487 (keys that do not depend on
  neighbours) ends this; it is not needed first. #470 and #471 each insert a Shinsekai door too and edit the
  same lines of `generate_houses.py`, `shopfronts.py`, `osaka.test.js`, `Shop.js` comments and the docs: after a
  merge of master, re-run the map commands above instead of merging `config.json` or `tiled/` by hand (palette
  indices are appended in landing order), then renumber by the generator's `built` lines.
- **Sitting depends on #488.** Without its rule the cushions are floor, as in every house today; the room and
  its tests are complete either way, and nothing here changes when it lands. If the owner would rather the
  parlour not wait on it, the alternative is this ticket adding the same one-line rule and the edit to
  `seats.test.js` L69-72 (it lists `home-zabuton-red_0_0` as not a seat): not chosen, because two branches
  would then change the same lines.
- **Tea, not a game.** The ticket asks for the interior and the door. Playing shogi, or a fee for a seat, is a
  separate change; the boards' flavour rule is where it would start.
- **The art is specified, not drawn.** The table gives composition and colours; the counts and the half rule
  are the test's. The boards are the risk: at 32px a cell a 9x9 grid is a line every other pixel, so the pieces
  are single pixels and the two games must differ enough to tell apart at a glance. If the grid reads as noise,
  draw the lines every 4px (a 5x5 suggestion of a board) and keep the pieces on them; keep both boards on one
  silhouette. If the frame's paper or the wall's plaster passes half, widen the mount or the wainscot.
- **Hung pieces sit on the wall row outside the boundary**, as the gallery's targets do. Check the top of the
  name tags and the frame is on screen at the phone sizes.
- **`flat` is new in `build_shop`**: a flat piece is not checked by `check_interior` (it blocks nothing) and no
  other layout uses it, so the other shop floors rebuild byte for byte (`check_generators.py` holds that).
