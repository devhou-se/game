# Shinsekai shooting gallery: a door on the front and a range behind it (#474)

Part 2 of 3 of #456. All paths under `gamev2/`. Read from the code and checked with one dry run of the
door rules; nothing was drawn or built.

## Context

`osaka-shooting-gallery` (3x4, stamped at (37,34), feet on row 37) is a stall with no door: its open front
fills all three cells, its prefab has no door point, and `tools/shopfronts.py` declares it
`shut='no door drawn (#456)'`. The outcome: a door drawn at the east end of its counter, cell (2,3) of the
sprite, which opens at (39,37) into a room of its own, a cork-gun range in the house look, and you leave
onto (39,38).

## Approach

1. **The door goes in the sprite's east cell (2,3)**, beside the counter at the keeper's end. The stall
   narrows to the two west cells (prizes, the keeper moved 24px west, the counter), and the east cell
   becomes glass leaves under a red noren, the recipe of the shogi parlour's and the tachinomi's doors.
   West would do as well; east keeps the keeper by the door and matches the interior, whose counter is
   open at the east end.
2. **The front stays at 24 colours** (the house look's cap, held by `osaka-shinsekai-art.test.js`). It
   has exactly 24 today, and the door adds the glass `2c2d51` and its glare `4b6396`, so the two rarest
   go: `SK_GOLD_HI` (11 px: the bulbs' glints, the bullseye's highlight) becomes `SK_OCHRE`, and
   `SK_CREAM_MID` (the keeper's face) becomes `SK_CREAM`. `pane()`'s third colour, its shaded head, is
   hidden under the lintel and the noren's rod, and the rod takes `SK_WOOD_MID`, not the default
   `SK_WOOD_LO`.
3. **The interior is a layout row, `SHOP_LAYOUTS['shateki'] = GALLERY`, built by `build_shop`; no builder
   is added to `SHOP_BUILDERS`.** The ticket asks for both, but `build_shop` already builds everything
   this room needs from a layout's `ground`, `back` and `kit`, as it does the crab shop;
   `SHOP_BUILDERS` is for a room it cannot express (the karaoke bar). A key in both tables would be dead
   code.
4. **A one-row back wall**, as the crab shop's, not the karaoke bar's two rows: a two-row wall is cut off
   at phone landscape until #481 is fixed, and here the wall is the room.
5. **The counter is a till**, like every other shop floor: the tables require it (`SHOP_TYPES` is
   label, `Shop.VENUES` id, shelf; `shopfronts.test.js` holds a `SHOP_TYPES` row for every open front).
   One new list, `shateki`, titled SHATEKI: three prizes off the existing catalogue. No new item, no
   minigame. The targets, the prizes, the rifle rack and the crates each say a line.
6. **Rooms are numbered in door order, so the gallery becomes `ShopOsaka3`** and the two east of it move
   up: the tachinomi `ShopOsaka3` -> `ShopOsaka4`, the dragon ramen shop `ShopOsaka4` -> `ShopOsaka5`.
   The generator does this by itself (checked: `find_houses` gives the five rooms below, none skipped,
   with the door on any of the three columns). Nothing saves a room key (no position in localStorage),
   so only tests, comments and docs follow.

| Room | Front | Door, you leave onto | Name | `shopMenu` | Floor |
|---|---|---|---|---|---|
| `ShopOsaka1` | crab house | (30,16), (30,17) | unchanged | `crab` | unchanged |
| `ShopOsaka2` | kushikatsu | (6,37), (6,38) | unchanged | `kushikatsu` | unchanged |
| **`ShopOsaka3`** | **shooting gallery** | **(39,37), (39,38)** | **`Shooting gallery · Osaka`** | **`shateki`** | **`GALLERY`** |
| `ShopOsaka4` | tachinomi | (41,37), (41,38) | `Stand bar · Osaka` | `standbar` | as `ShopOsaka3` today |
| `ShopOsaka5` | dragon ramen | (45,37), (45,38) | `Ramen · Osaka` | `ramenya` | as `ShopOsaka4` today |

## Changes

### 1. The front: `tools/generate_osaka_art.py`

`shooting_gallery()`, in art pixels (96x128). The roof, the rifle, the target, the mint courses and
their shaded strip, the sign and the step are untouched apart from the one colour swap.

| What | Today | Becomes |
|---|---|---|
| bullseye highlight (`r == 0 and x < 26 and y < 20`) | `SK_GOLD_HI` | `SK_OCHRE` |
| the stall's dark and its top band | x 8..87 | x 8..61 |
| the bulbs' cord; the bulbs | x 9..86; `range(11, 86, 6)`, glint `SK_GOLD_HI` | x 9..60; `range(11, 60, 6)`, glint `SK_OCHRE` |
| shelf `j` | `10 + j*2 .. 66 - j*2` | `10 + j*2 .. 44 - j*2` |
| its prizes | `range(13 + j*2, 61 - j*2, 7)` | `range(13 + j*2, 39 - j*2, 7)` |
| the keeper (hat, face, eyes, apron) | x 72..82 | every x less 24 (apron 48..58); face `SK_CREAM` |
| the counter (three rectangles) | x 5..90 | x 5..62 |
| rifles laid ready | `for x in (12, 36)` | `x = 12` only |
| the dish of corks | x 62..70, corks at 63, 66, 68 | x 34..42, corks at 35, 38, 40 |
| upright boards under the counter | `sk_boards(d, 5, 108, 90, 121, ...)` and the strip `[85, 108, 90, 121]` | `sk_boards(d, 5, 108, 62, 121, ...)`; the strip line goes (the courses already drawn show east of x 62) |
| stars | x in (17, 45, 73) | x in (17, 45) |

Then, before `sk_step`, the door:

```python
    # ---- the door (cell 2, 3): glass leaves under a red noren, a notice over it ----------------------
    d.rectangle([65, 93, 88, 121], fill=SK_WOOD_MID)                                 # the frame
    pane(d, 66, 96, 76, 121); pane(d, 78, 96, 87, 121)
    d.rectangle([77, 96, 77, 121], fill=SK_WOOD)
    d.rectangle([65, 93, 88, 96], fill=SK_WOOD_MID); d.rectangle([65, 93, 88, 93], fill=SK_WOOD)   # the lintel, over the panes' head
    sk_noren(d, 66, 98, 87, 108, SK_RED, SK_RED_HI, SK_RED_LO, n=2, rod=SK_WOOD_MID)
    d.rectangle([69, 72, 83, 86], fill=SK_CREAM); d.rectangle([69, 72, 83, 72], fill=SK_WHITE)     # a notice
    d.rectangle([83, 73, 83, 86], fill=SK_CREAM_LO)
    hl.stamp(im, SK_STAR, 73, 76, SK_RED)
```

Look at the result at 3x beside the tachinomi and the shogi parlour
(`python3 tools/house_look.py --sheet OUT.png --scale 3 assets/sprites/osaka-shooting-gallery_0_0.png ...`).
A pixel may be moved to make it read; what must hold is the tests' rules: 24 colours at most, pack
colours only, navy outline, more than 500 file px of `2c2d51` in cell (2,3), rectangles and pixels only.

Also in this file:
- the `PIECES` row: add `door=[[2, 3]]`; `lit` becomes
  `[L(1.5, 1.72, G_PAPER, 1.3, 0.35, ry=0.4), L(1.1, 2.75, G_WARM, 1.1, 0.6, ry=0.7), L(2.4, 3.45, G_WARM, 0.7, 0.55), L(0.8, 0.62, G_RED, 0.7, 0.3)]`
  (the stall's glow recentred on the narrower stall, one for the door as the tachinomi's); the
  description says the stall is the two west cells, the keeper at its east end, and glass doors under a
  parted red noren in the third cell, in place of "A stall: no door.";
- the docstring's line for the sprite, the function's docstring, and the manifest note "The takoyaki
  stand and the shooting gallery are counters with no door" (the takoyaki stand only).

### 2. The prefab: `tools/make_prefabs.py`

`'osaka-shooting-gallery': building(3, 4, door=2),` with the other fronts (the same colliders as today,
rows 2 and 3, plus the door point). `python3 tools/make_prefabs.py` rewrites
`tiled/prefabs/osaka-shooting-gallery.tmj`.

### 3. The interior's art: `tools/generate_house_art.py`

Six sprites in a block of their own after the crab shop's, drawn as the crab shop's and the souvenir
shop's are: `hl.canvas` at 32px a cell, `f` / `lit` / `dot` / `gift` / `hl.shade` / `hl.scanlines` /
`hl.pixmap` + `hl.stamp`, rectangles and single pixels only (rings by integer distance a pixel at a time,
as the roof target in `shooting_gallery()`; no ellipse, no line), every colour a tone of `hl.RAMPS` or
`TIMBER`, lit from the upper left, nothing lit yellow, no colour over half a sprite. All but the wall end
with `hl.outline(im)`. The colours are the front's: mint boards (`green`), red and cream, timber, steel.

| Key, `SPRITES` label = key less `_0_0` | Cells | Colours | What |
|---|---|---|---|
| `shateki-in-wall_0_0` | 1x1 | 4-16 | The wall, fills its cell and tiles sideways: a dark timber beam (rows 0-2), mint boards in 5px courses as the front's (lit top row, joint under), a timber skirting (rows 26-31). |
| `shateki-in-targets_0_0` | 3x1 | 8-24 | Hung on the wall: a timber-framed dark backboard (about x 2..93, y 2..29) with three round paper targets of radius 10 at x 16, 48, 80: red and white rings and a gold bull, as the roof's; cork dents round the edges, a cork stuck in one. |
| `shateki-in-prizes_0_0` | 2x1 | 8-24 | Hung on the wall: two stepped timber shelves on a dark ground, boxes (`gift`) and soft toys in red, mint, cream and gold, as the stall's shelves on the front; a cream number tag under each shelf. |
| `shateki-in-rack_0_0` | 2x1 | 8-16 | Hung on the wall: a timber board with pegs and four cork rifles lying across it, timber stock and steel barrel, a cream cork in one muzzle. |
| `shateki-in-counter_0_0` | 6x1 | 8-24 | The counter, seen from the customers' side: a timber top (about rows 9-14) with three rifles laid ready, a white dish of corks, a cream price card and a steel cash tin (the till) near the east end; the front (rows 15-29) in mint upright boards with three red stars, as under the front's counter. |
| `shateki-in-crate_0_0` | 1x1 | 8-16 | A timber crate of spare prizes: a soft toy's head and two boxes showing over its rim, a red star stamped on its side. |

Add them to `SPRITES` and to the docstring's list ("the shooting gallery of Shinsekai, Osaka (issue #474;
tools/generate_houses.py GALLERY)"). Look at them with `--preview` before generating the room.

### 4. The door and the layout tables

- **`tools/roomgen.py`** `SHOP_DOORS`: add `'osaka-shooting-gallery_0_0': [(2, 3)]`; name it in the
  comment above (issue #474).
- **`tools/shopfronts.py`** `FRONTS`: `'osaka-shooting-gallery': dict(interior='shateki'),`, moved up
  beside Osaka's other open fronts. The docstring's "A front with no door drawn" stays (the gacha
  machines).
- **`tools/generate_houses.py`**:

  ```python
  # Shinsekai's shooting gallery (issue #474): the targets, the prizes and the rifle rack on the back wall, two
  # rows of lane, the counter (the till) across the room with the keeper's east end open, crates by the door
  GALLERY = dict(wall='PpTttRr',
                 floor=['.......',
                        '.......',
                        'Kkkkkk.',
                        '.......',
                        'X.....X'],
                 door=3, ground=lambda c, r: 'home-wood-floor_0_0', back='shateki-in-wall_0_0',
                 kit={'P': ('shateki-in-prizes_0_0', 2), 'T': ('shateki-in-targets_0_0', 3), 'R': ('shateki-in-rack_0_0', 2),
                      'K': ('shateki-in-counter_0_0', 6), 'X': ('shateki-in-crate_0_0', 1)})
  ```

  `SHOP_LAYOUTS` gains `'shateki': GALLERY`. `SHOP_TYPES` gains, under `# Osaka (issue #474)`,
  `'osaka-shooting-gallery': ('Shooting gallery', 'shateki', 'office-shelf-snacks_0_0'),    # its layout has no S`.
  `SHOP_FLAVOUR` gains `'shateki-in-counter'` (only the counter: `check_interior` asks for the cell below,
  and a crate stands on the last row). The docstring's shop paragraph names the front and the layout.
  `build_shop`, `SHOP_BUILDERS` and `apply` are not touched. (If #441 has landed, `build_shop` takes the
  wall's depth from the `back` tile: a 1x1 tile is still one row, and the row above needs no change.)

### 5. The game: `src/Shop.js`, `src/utils/Interactions.js`

- `Shop.VENUES`, after `kushikatsu`, with a comment (Shinsekai's shooting gallery, `ShopOsaka3`, a
  `Shop<Town><n>` room's `shopMenu`, issue #474: the prizes off its shelves; no stamp, no fish bought):
  `shateki: { title: 'SHATEKI', sells: i => ['ramune', 'melon-pan', 'zone-energy'].includes(i.id) },`
  Renumber the rooms named in the comments on `standbar` (`ShopOsaka4`) and `ramenya` (`ShopOsaka5`).
- `Interactions.RULES`: add `shateki-in-counter` to the first `venue` rule's pattern
  (`/^(office-counter2|izakaya-in-bar|karaoke-in-bar|crabshop-counter|don-takote-till|shateki-in-counter)/`),
  and after the crab shop's two flavour rules, under a comment naming the issue:

  ```js
  { kind: 'shateki-targets', group: 'flavour', pattern: /^shateki-in-targets/, footprint: true, say: 'paper targets, peppered round the edges. every bullseye is as good as new' },
  { kind: 'shateki-prizes', group: 'flavour', pattern: /^shateki-in-prizes/, footprint: true, say: 'the big prizes stand at the back and a cork has never moved one. the caramels fall easily' },
  { kind: 'shateki-rack', group: 'flavour', pattern: /^shateki-in-rack/, footprint: true, say: 'cork rifles, each bent a little its own way. that, you are told, is the game' },
  { kind: 'shateki-crate', group: 'flavour', pattern: /^shateki-in-crate/, footprint: true, say: 'spare prizes in a crate: caramels, a soft toy, more caramels' },
  ```

### 6. Generate, from `gamev2/`, in this order

```bash
python3 tools/generate_osaka_art.py                      # the front's PNG, its glow in spriteMetadata
python3 tools/generate_house_art.py                      # the six shateki-in sprites
python3 tools/make_prefabs.py                            # the prefab's door point
python3 tools/generate_osaka.py                          # expect config.json unchanged (same colliders, door sealed)
python3 tools/generate_houses.py --dry-run --shops Osaka # the five rows of the table above, none skipped
python3 tools/generate_houses.py --shops Osaka
python3 tools/generate_osaka.py                          # expect no change again: the door is kept
python3 tools/config_to_tiled.py Osaka ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4 ShopOsaka5
node tools/play.js lint Osaka ShopOsaka3 ShopOsaka4 ShopOsaka5
node tools/play.js render ShopOsaka3 /tmp/gallery.png    # look at it
python3 tools/make_worldmap.py --pil                     # the front's picture changed
```

Writes `config.json` (the six sprites' metadata, names and palette slots; the front's `glow`; `ShopOsaka3`
rebuilt as the gallery, `ShopOsaka4`, new `ShopOsaka5`; in `rooms.Osaka` the collider off (39,37), one
transporter appended, two retargeted), `tiled/osaka.tmj`, `tiled/shoposaka3.tmj`, `shoposaka4.tmj`, new
`shoposaka5.tmj`, the prefab, seven PNGs and `assets/map/world-map.*`. `devhouse.world` is expected not
to change (interiors are not in it): do not edit it by hand. If the dry run skips a door or numbers the
rooms otherwise, stop and find out why; move nothing to make it fit.

### 7. Comments and docs that the change makes false

Grep `ShopOsaka[2345]`, `shooting gallery` and `no door` under `gamev2/` and fix each hit; today's are:

- `tools/generate_osaka.py`: the run list (`ShopOsaka1..5`), the two comment blocks (five opened; the
  gallery's `ShopOsaka3`, `ShopOsaka2..5` in Shinsekai), `front('osaka-shooting-gallery', 37, 4)` gets
  `# door (39, 37)`.
- `docs/landmarks-and-towns.md`: the Osaka bullet (the gallery opens at (39,37); no longer "has no
  door"; `ShopOsaka2..5`), build-order item 3 (`ShopOsaka1..5`), "Shop floors" ("And to Osaka": the
  gallery, `Shooting gallery · Osaka`, list `shateki`, the GALLERY floor, #474, and the two renumbered
  rooms), the layouts bullet (one sentence on `GALLERY` and its six `shateki-in-*` sprites), the
  `shopMenu` list in "It sells".
- `docs/buildings-and-street-props.md`: line 18's list of shop floors and lines ~112-115 (five doors).
- `docs/shop-and-economy.md`: the shop-floor row gains `shateki-in-counter`, `"shateki"` and SHATEKI
  (Zone Energy, Ramune, Melon Pan; `ShopOsaka3`); STAND BAR names `ShopOsaka4`; the `ramenya` row
  `ShopOsaka5`.
- `docs/generators-and-checks.md`: "with no door drawn (Osaka's gacha machines and shooting gallery)"
  loses the gallery; the Shinsekai paragraph (~line 459) says the gallery has a door.

The wider Shinsekai shopfront write-up is #476's.

## Data and interfaces

- `config.json` `rooms.ShopOsaka3`: `name: 'Shooting gallery · Osaka'`, `interior: true`,
  `shopEnabled: false`, `shopMenu: 'shateki'`, `shop: { host: 'Osaka', door: [39, 37], type: 'shateki' }`,
  20x15 cells, boundary `[[6,5],[13,5],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`, one hidden
  transporter (9,10) -> Osaka (39,38); you arrive on (9,9). Room cells: wall tiles (6..12,4) with, on
  `Other`, prizes (6,4), targets (8,4), rack (11,4); counter (6,7), six cells wide, (12,7) open; crates
  (6,9), (12,9); `home-wood-floor_0_0` on the 35 floor cells and (9,10); `lobby-mat_0_0` on (9,10).
- `rooms.Osaka.transporters`: a hidden door (39,37) -> `ShopOsaka3` (9,9), appended; (41,37) now leads to
  `ShopOsaka4`, (45,37) to `ShopOsaka5`.
- `Shop.VENUES.shateki`: title `SHATEKI`; no `buys`, no `grills`; no stamp. No new item, icon or save field.
- `tilePalette`: six keys appended by the generator. `spriteMetadata` / `tileNames`: the six sprites;
  `osaka-shooting-gallery_0_0`'s `glow` changes.
- `roomgen.SHOP_DOORS`, `generate_houses.SHOP_LAYOUTS` / `SHOP_TYPES`, `shopfronts.FRONTS`: one row each.

## Tests

**`tools/tests/osaka-shinsekai-art.test.js`**: add `['osaka-shooting-gallery_0_0', [2, 3]]` to the list of
"the doors are dark glass with glare". The size, colour-cap, outline, lamp-gold and rectangles-only tests
already cover the sprite and must pass unchanged.

**`tools/tests/osaka.test.js`**: `FRONTS` gains `['osaka-shooting-gallery', 37, 34, 3, 4, 39]`; `SHOPS`
becomes the five rows of the table (`ShopOsaka3: ['osaka-shooting-gallery', 39, 37, 'Shooting gallery · Osaka', 'shateki', 'shateki-in-counter_0_0']`,
the tachinomi under `ShopOsaka4`, the ramen shop under `ShopOsaka5`); the stools are read from
`cfg.rooms.ShopOsaka5`; the titles and comments say five. Its loops then hold the gallery's door open,
its other cells solid, nobody in the doorway, the walk in and out stitched and with `?stitch=0`, and the
`SHOP_DOORS` / `SHOP_TYPES` rows. If #441 has landed, `ramen-bar.test.js` names `ShopOsaka4` for Osaka's
ramen bar: `ShopOsaka5`.

**New `tools/tests/shooting-gallery.test.js`** (the shape of `crab-shop.test.js`):

1. *the front has a door*: `tiled/prefabs/osaka-shooting-gallery.tmj` has one `kind=door` point, at
   (160, 224); `shopfronts.py` has `'osaka-shooting-gallery': dict(interior='shateki')` and no
   `no door drawn (#456)`; `generate_houses.py` has `'shateki': GALLERY` and no `shateki` in
   `SHOP_BUILDERS`' line; in `rooms.Osaka` (39,37) has no collider and a hidden transporter to
   `ShopOsaka3`, and (37,37), (38,37), (37..39,36) are solid.
2. *`ShopOsaka3` is the range*: everything under Data and interfaces, exactly: name, flags, marker,
   boundary, transporter; `Collidables` is seven walls, one counter at `6,7`, two crates and nothing
   else; `Other` is the three wall pieces at their cells; `Tops` empty; the floor and the mat; the
   colliders are the 15 cells (row 4, (6..11,7), the crates), so (12,7) and rows 5-6 are open: the
   keeper's end and the lane.
3. *bumps*: `Interactions.match('shateki-in-counter_0_0', room, venues)` is
   `{ kind: 'shateki', group: 'shop', footprint: true }`; the four other pieces are `flavour` with their
   kinds and a `say` of 1 to 100 characters; the wall tile matches nothing.
4. *the list*: `Shop.VENUES.shateki` sells exactly `['melon-pan', 'ramune', 'zone-energy']` (sorted),
   title `SHATEKI`, no `buys`, no `grills`.
5. *the art*: the six PNGs are 64 px a cell at the sizes above, registered (`spriteMetadata`
   `{ frameCount: 1, anchorX: 32 / w, anchorY: 32 / h }`, `tileNames`), pixel-doubled, alpha 0 or 255,
   only tones of `house_look.RAMPS`, `TIMBER` (both read from the sources) and the ink `0a1627`, within
   the colour counts of the table, no colour over half; the wall fills its cell; the other five have
   ink on every silhouette pixel.

`shopfronts.test.js` needs no edit (its three tables stay in step; `onGeneric` is unchanged).

Run, from `gamev2/`: while working `node tools/test_game.js shooting osaka shopfronts`; once before
committing `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py` (covers `shopfronts`, the art tools, the prefab and the world map),
`python3 tools/sync_cities.py --check`; then `node tools/browser/regress.js` (no assertion changes
expected).

Play it (`node tools/browser/serve.js start`, `stop` when done; screenshots to `/work/media/`, looked
at), at 1280x960 with keys and at 844x390 and a portrait phone with `?touch=1` and touches: Shinsekai's
plaza to (39,38), up into the gallery, the whole back wall on screen; bump the counter and buy from
SHATEKI; round the east end into the lane; bump the targets, the prizes, the rack, a crate; out by the
mat onto (39,38); into the stand bar and the ramen shop next door (their doors were retargeted). Once by
night (`?tod=night`) for the front's glow, and a look at the door on the street by day.

## Risks and open questions

- **Not prototyped.** The pixel plan for the front is read off the drawing code; the implementer looks
  at it and may nudge it within the tests' rules. The six interior sprites are briefs, not pixels.
- **No builder, against the ticket's wording** (Approach 3). If the owner wants a room of its own, it is
  a `build_gallery` beside `build_bar` and the key moved to `SHOP_BUILDERS`; the room would come out the
  same.
- **The counter sells three catalogue items as prizes.** A shooting gallery that sells is a stand-in for
  one you play; a cork-gun game is a ticket of its own. Dropping the list instead means changing the
  shape of `SHOP_TYPES` and the room marker, which this ticket does not.
- **Renumbering.** Every Shinsekai front opened west of the tachinomi shifts the rooms after it, and
  #470 to #473 each open one: whichever lands later regenerates on top and edits `osaka.test.js`'s table
  again. #441 (`ramen-bar.test.js`) and #481's text name `ShopOsaka4` as the ramen bar.
- **Shared files.** #470 to #473, #475, #477 and #478 add blocks to `generate_house_art.py`,
  `generate_houses.py`, `shopfronts.py`, `Interactions.js` and `config.json`: keep this ticket's
  additions in their own lines so a rebase is a regenerate, not a hand merge.
- **Map data is serial.** This rewrites `rooms.Osaka` (one door), `ShopOsaka3..5`, `tiled/osaka.tmj` and
  the world map: say so in the summary.
