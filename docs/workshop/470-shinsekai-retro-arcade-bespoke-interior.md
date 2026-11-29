# 470: the Shinsekai retro arcade gets its own interior and an open door

All paths are under `gamev2/`; commands run from `gamev2/`. Written against `origin/master` at `5b667910`
(the branch was fast-forwarded to it: the ramen bar #441, the office floor #463 and `roomRenames` #486 are in).
Read from the code; nothing was built or prototyped. The art below is described, not drawn.

## Context

`osaka-retro-arcade` (4x5, stamped at (32,33) by `tools/generate_osaka.py`, door cell (34,37), door offset
`(2, 4)` in its prefab) is declared `shut='no interior yet (#455)'` in `tools/shopfronts.py`. Its front already
draws glass doors under an OPEN sign on the door cell, so the entrance is visible from the street today; the
door is just solid. The cell in front, (34,38), is free paving, walked to, with no NPC on any date and no blog
spot, so `find_houses` will open it.

Outcome: the door leads into `Arcade · Osaka`, a room of its own in the house look on the shop floor's 7x5
footprint: a prize counter under shelves of prizes, three upright cabinets under a GAME marquee, two crane
machines in the back corner, two table cabinets with a stool each to sit at. Nothing is sold. No other front
changes; the front's own sprite is not redrawn.

## Approach

**A room of its own, built like the karaoke bar** (`BAR` / `build_bar`): a layout `ARCADE`, a builder
`build_arcade`, `SHOP_BUILDERS['arcade']`. Not a `SHOP_LAYOUTS` row: `build_shop` hangs every wall piece on the
wall's lower row, lays `lobby-mat` and always sets `shopMenu`; the arcade needs wall pieces two rows tall and 2
and 3 cells wide, its own mat and no list. It keeps the shop floor's size, origin and door column (`SW`, `SH`,
`SX`, `SY`, door column 3), so you arrive on (9,9) and leave by (9,10) as in every other shop room.

**The door is opened the way every declared front is**: a `roomgen.SHOP_DOORS` row, a `SHOP_TYPES` row and
`FRONTS['osaka-retro-arcade'] = dict(interior='arcade')`. `generate_osaka.py` keeps sealing every front and
`generate_houses.py --shops Osaka` opens this one; `roomgen.OWNED_DOORS` keeps the door through a rebuild of
Osaka. Only comments change in `generate_osaka.py`.

**Nothing is sold.** The prize counter, the cabinets, the cranes and the table cabinets each say one line
(`Interactions.js` `flavour` rules). No `shopMenu`, no `Shop.VENUES` row, no `Shop.js` logic change.

**Room keys.** Shop rooms are numbered in door order (y, then x), so today the arcade (34,37) becomes
`ShopOsaka3` and two rooms are re-keyed with their content byte-identical: the tachinomi `ShopOsaka3` ->
`ShopOsaka4`, the ramen bar `ShopOsaka4` -> `ShopOsaka5`. That is the generator's existing behaviour; #487 (open)
replaces it with keys that do not move. This design works either way: **if #487 has landed when this is built,
the arcade takes whatever key the generator gives it, no other room moves, and every "re-key" edit below is
skipped.** The new tests find the arcade by its `shop` marker (`host: 'Osaka'`, `door: [34, 37]`), never by key.
`config.json` `roomRenames` stays empty: a shift cannot be written in it (`ShopOsaka3` and `ShopOsaka4` are
still rooms, which `room-renames.test.js` forbids, and a chain 3 -> 4 -> 5 would be followed to the end). See
Risks.

## Changes

### `tools/generate_house_art.py`: fifteen `arcade-in-*` sprites

A new section after the crab shop's, `# ---- Shinsekai's retro arcade (issue #470) ----`, its sprites added to
the module docstring's list and to `SPRITES` (labels under Data). Drawn like the karaoke bar's: at half size
(32px a cell) on `hl.canvas`, with `hl.fill / shade / bevel / scanlines / pixmap / stamp / text`, `glass()`
(this file's dark glass with a glare) and pixel access only; `hl.outline(im)` last on everything that stands;
`main()` doubles and registers them as it does the rest. Colours: the karaoke section's `K_*` constants and
`hl.RAMPS` tones, plus these sheet hexes the front is drawn in (name them `A_*`): pink `ff9b92`, mint
`b1dfdc 93c297 6c8e7f 508582 395050`, blue `7db9fa 425faa 314b8e`, red `e78d7b d16b56 aa4d31`, violet `5c527d`.
Never `f3d890` (lit yellow); bulbs and buttons are `c6a663`. Use no colour that is a key of `SWAP`.

The front's three colourways (pink, blue, mint: its window's three cabinets, left to right) carry inside:
`TONES = {'pink': (ff9b92, bb6479, 83374f), 'blue': (7db9fa, 425faa, 314b8e), 'mint': (93c297, 6c8e7f, 395050)}`
(light, mid, dark).

| Key (`arcade-in-…_0_0`) | Cells | Builder | Picture (half-size pixels) |
|---|---|---|---|
| `floor-a`, `floor-b` | 1x1, fills | `arcade_floor(which)` | arcade carpet: ground `K_P0` (a) / `K_N2` (b), a few hand-placed 2-3px confetti marks in pink, mint and blue (a squiggle, a triangle, a dot), different per tile. 3 to 6 colours |
| `mat` | 1x1, flat | `arcade_mat()` | `karaoke_mat`'s box (4,8)-(27,24) in violet (`K_P2` / `K_P1`) with a pink (`bb6479`) inner border; outlined |
| `wall` | 1x2, fills | `arcade_wall()` = `arcade_ground(32)` | `arcade_ground(w)`, w x 64, the shared back wall as `karaoke_ground` is: rows 0-1 a steel cornice (`K_S1`, `K_S0`), 2 `K_N2`, 3 a pink neon tube (`ff9b92`, a `ffe2e0` glint every 4px), 4 `83374f`; rows 5-11 the front's band of pink and mint chevrons on `K_P1`; rows 12-43 violet cladding in panels 16 wide (`5c527d`, left column `K_P3`, right column `K_P1`, a `K_P2` course every 8 rows); 44-45 a pink rail (`bb6479`, `83374f`); 46-60 a dark wainscot (`K_P0`, panel lines `K_P1`); 61-63 skirting (`K_S0`, `K_N2`, `K_N1`) |
| `wall-sign` | 3x2, fills | `arcade_wall_sign()` | `arcade_ground(96)`; in the upper cell a marquee (6,7)-(89,29): ink frame, steel housing, a dark scanlined board (`K_N2` / `K_S0`), unlit `c6a663` bulbs every 4px along its top and bottom, `GAME` set with `hl.text` in `ff9b92` with an `83374f` shadow, centred, a pink heart left of it and a blue invader right of it (the two pixmaps in `generate_osaka_art.retro_arcade`, copied, not imported). The lower cell is plain wall: the cabinets stand over it |
| `wall-prizes` | 2x2, fills | `arcade_wall_prizes()` | `arcade_ground(64)`; from row 7 to 60 a shelf unit (3..60 wide): `K_S0` frame, dark back (`K_N3`, a few `K_GLARE` pixels), three boards (`K_S3` over `K_S2`) carrying plush toys (7x7 round pixmaps with two ink eyes, in pink, mint, blue, `c6a663`, cream) and boxed figures (a coloured box with a cream window) |
| `counter` | 2x1 | `arcade_counter()` | the prize counter: a steel top (1,8)-(62,13), a violet front (1,14)-(62,28) with two `glass()` panes and small prizes behind them; on the top a cream plush bear, a roll of pink tickets, a capsule jar. No till |
| `cabinet-pink`, `-blue`, `-mint` | 1x2 | `arcade_cabinet(tone)` | an upright cabinet from the front, body x 6..25: a marquee head (rows 6-13) in the tone with a cream glyph; a dark screen surround (14-33) and a screen (9,16)-(22,30) on `K_N2` showing a small game in the tone's light colour (an invader; a maze and dots; falling blocks: one each); a steel control panel (4,34)-(27,39) with a red ball-top stick and two buttons (`c6a663`, mint); a char lower body (40-59) with a coin door, its right 3px in shade; feet |
| `crane-pink`, `-mint` | 1x2 | `arcade_crane(tone)` | a crane machine as on the front, x 4..27: a cap in the tone (rows 4-9), a `glass()` box (5,10)-(26,37) with the rail, a steel claw hanging and a heap of plush balls at the bottom, steel posts, a control deck (38-43) with a stick and a button, a base in the tone (`hl.shade`, 44-59) with the dark prize chute |
| `table` | 1x1 | `arcade_table()` | a table cabinet: a char top (3,6)-(28,17) with a glass (6,8)-(25,15) and a game glowing under it (rows of mint invader marks, a pink shot, a glare), a steel control strip (18-20) with a red stick at each end, a wood-grain body (`K_WOOD` / `K_WOOD_LO` scanlines, 21-27), dark feet |
| `stool-w`, `stool-e` | 1x1 | `arcade_stool()` for both | `karaoke_stool` with the seat in red vinyl: `hl.pixmap(K_STOOL, {h: e78d7b, p: d16b56, l: aa4d31, s: K_S3, d: K_S2, g: K_S4})` at (8,11) over the shadow row; the two keys are one picture, named for the side of the table they stand on |

Rules every one must meet (the art test holds them): whole cells, pixel-doubled, alpha 0 or 255, sheet colours
only, no `f3d890`; the five that fill their cells have no clear pixel, the others have an ink (`0a1627`)
silhouette; 8 to 16 colours (floors 3 to 6, mat 4 to 8, `wall-sign` and `wall-prizes` 8 to 24); no colour on
more than half of a sprite's opaque pixels (floors and mat excepted). Look at them beside the front:
`python3 tools/house_look.py --sheet /tmp/arcade.png --scale 2 assets/sprites/arcade-in-*.png assets/sprites/osaka-retro-arcade_0_0.png`.

### `tools/generate_houses.py`

After the `BAR` tables:

```python
# Shinsekai's retro arcade (issue #470): a room of its own on the shop's floor (SW x SH, the same door column).
# Nothing is sold: the counter, the cabinets, the cranes and the tables say a line.
#   wall:  Pp the shelves of prizes (2x2)   Sss the GAME marquee (3x2)   w cladding
#   floor: . free   Cc the prize counter (2x1)   A B D an upright cabinet (pink, blue, mint) and K L a crane machine
#          (pink, mint): each 1x2, standing on this cell, its top over the wall   T a table cabinet
#          W E the stool west / east of a table (a seat, facing it)
ARCADE = dict(wall='PpSssww',
              floor=['CcABDKL',
                     '.......',
                     '.WT.TE.',
                     '.......',
                     '.......'],
              door=3)
ARCADE_WALL = {'P': ('arcade-in-wall-prizes_0_0', 2), 'S': ('arcade-in-wall-sign_0_0', 3), 'w': ('arcade-in-wall_0_0', 1)}
ARCADE_FURNITURE = {'C': ('arcade-in-counter_0_0', 2), 'T': ('arcade-in-table_0_0', 1),
                    'W': ('arcade-in-stool-w_0_0', 1), 'E': ('arcade-in-stool-e_0_0', 1)}
ARCADE_STANDS = {'A': 'arcade-in-cabinet-pink_0_0', 'B': 'arcade-in-cabinet-blue_0_0', 'D': 'arcade-in-cabinet-mint_0_0',
                 'K': 'arcade-in-crane-pink_0_0', 'L': 'arcade-in-crane-mint_0_0'}
ARCADE_FLAVOUR = ('arcade-in-counter', 'arcade-in-cabinet', 'arcade-in-crane', 'arcade-in-table')
```

`build_arcade(name, host, front, family)` after `build_bar`, the same body with these differences: the floor
is `f"arcade-in-floor-{'ab'[(c + r) % 2]}_0_0"`; `it.back_wall([... ARCADE_WALL ...], 2, view=True)`; a
character of `ARCADE_FURNITURE` is `it.prop(key, c, r, w)`, one of `ARCADE_STANDS` is `it.stand(key, c, r)`; the
doorway's `mat='arcade-in-floor-a_0_0'` and `arcade-in-mat_0_0` on `Over Floor`; `it.room(name, shopEnabled=False)`
with **no** `shopMenu`; `check_interior(name, it, flavour=ARCADE_FLAVOUR, wide=())`. Then
`SHOP_BUILDERS = {'bar': build_bar, 'arcade': build_arcade}`.

`SHOP_TYPES` (Osaka group): `'osaka-retro-arcade': ('Arcade', 'arcade', None),   # a room of its own (ARCADE); sells nothing`.
The second field is only the marker's `type` and the run's report here; the third is unused by a builder.

Module docstring: Osaka's fronts gain the retro arcade; the `SHOP_BUILDERS` sentence names a second room of
its own (ARCADE, issue #470, its `arcade-in-*` art by `generate_house_art.py`).

`check_interior` and `build_shop` are not changed: every flavour piece has free floor on the cell it is checked
from (cabinets and cranes from row 1, the counter from (0,1), each table from the cell below it).

### `tools/roomgen.py`

`SHOP_DOORS` gains `'osaka-retro-arcade_0_0': [(2, 4)]` on the Osaka line (exactly that text:
`osaka.test.js` reads it), and the comment above names the retro arcade (issue #470).

### `tools/shopfronts.py`

`'osaka-retro-arcade': dict(interior='arcade'),` in place of the `shut` row. The shogi parlour's and the gyoza
izakaya's rows stay.

### `tools/generate_osaka.py` (comments only)

The header's run list (`# ShopOsaka1..4 (issue #398)`), the comment above the neon poles ("four are opened")
and the one above `FEET` ("the kushikatsu counter's, the tachinomi's and the dragon ramen shop's"): five fronts
are opened, the arcade's (34,37) among Shinsekai's (#470); say "the shop rooms" instead of key ranges. The
`front('osaka-retro-arcade', 32, 5)` line is untouched.

### `src/utils/Interactions.js`

Four rules after the karaoke bar's, under one comment (Shinsekai's retro arcade, issue #470: nothing is sold):

```js
{ kind: 'arcade-cabinet', group: 'flavour', pattern: /^arcade-in-cabinet/, footprint: true, say: 'insert coin, the screen says. every high score belongs to somebody called aaa' },
{ kind: 'crane-machine', group: 'flavour', pattern: /^arcade-in-crane/, footprint: true, say: 'the claw lifts the plush, carries it almost to the chute, and lets go. one more go' },
{ kind: 'table-cabinet', group: 'flavour', pattern: /^arcade-in-table/, footprint: true, say: 'a game under the glass of a table. the invaders come down one more row' },
{ kind: 'prize-counter', group: 'flavour', pattern: /^arcade-in-counter/, footprint: true, say: 'prizes under glass, priced in tickets. the big bear is 9,999. you have none' },
```

### `src/utils/Seats.js`

After the karaoke bar's rows:

```js
// Shinsekai's retro arcade (issue #470): a stool either side of a table cabinet, named for its side, facing the game
{ kind: 'stool', pattern: /^arcade-in-stool-w_/, pose: { face: 'right', dy: -10 } },
{ kind: 'stool', pattern: /^arcade-in-stool-e_/, pose: { face: 'left', dy: -10 } },
```

A press towards the table from the stool is a bump on it, so its line is said from the seat.

### `src/Shop.js` (comments only, re-key)

The two `Shop.VENUES` comments that name `ShopOsaka3` (tachinomi) and `ShopOsaka4` (ramen): drop the room key,
keep the issue.

### Generated data (commit all of it)

```bash
python3 tools/generate_house_art.py                 # 15 PNGs in assets/sprites/, spriteMetadata + tileNames
python3 tools/generate_houses.py --dry-run --shops Osaka    # expect: built ShopOsaka3 "Arcade · Osaka" - osaka-retro-arcade, door (34, 37), the arcade shop floor
python3 tools/generate_houses.py --shops Osaka
python3 tools/config_to_tiled.py Osaka ShopOsaka3 ShopOsaka4 ShopOsaka5     # the keys the run printed
```

Expected diff: `config.json` (15 keys appended to `tilePalette`, their `spriteMetadata` / `tileNames`, the
arcade room, the two re-keyed rooms, Osaka's collider on `34,37` gone and a hidden transporter there, the
tachinomi's and ramen's transporters retargeted), `tiled/osaka.tmj`, `tiled/shoposaka3.tmj`, `shoposaka4.tmj`,
new `shoposaka5.tmj`. `devhouse.world` and `assets/map` should not change (nothing outdoors moves to the eye);
if `check_generators.py` reports the world map stale, run `python3 tools/make_worldmap.py --pil`.

### Docs

- `docs/landmarks-and-towns.md`, the Osaka bullet (the "fronts' doors are sealed but for four" sentence): five
  open; the arcade (34,37) opens into `Arcade · Osaka`, a room of its own (see Shop floors); the shut list is
  the okonomiyaki front, sign tower A, the shogi parlour and the gyoza izakaya. Same file, "Shop floors": the
  "And to Osaka" paragraph gains the arcade and today's keys; the "A room of its own" bullet gains ARCADE /
  `build_arcade` (layout, the fifteen `arcade-in-*` sprites, the four lines, the two stool seats, no list, same
  floor, origin and door column); "It sells" notes the arcade has no `shopMenu`; the build log line
  "`ShopOsaka1..4` behind four of the fronts" notes the arcade (#470).
- `docs/buildings-and-street-props.md`, the Osaka street paragraph ("door sealed, but for four"): five, with the
  arcade (34,37).
- `docs/shop-and-economy.md`, the ramen bars' row: `ShopOsaka4` -> the ramen bar's key (re-key).

## Data and interfaces

- Layout key `arcade` (`FRONTS`, `SHOP_BUILDERS`); `SHOP_DOORS['osaka-retro-arcade_0_0'] = [(2, 4)]`.
- The room (room cells; floor cell (c, r) is (6 + c, 5 + r)): name `Arcade · Osaka`, `interior: true`,
  `shopEnabled: false`, no `shopMenu`, not graded, `shop: {host: 'Osaka', door: [34, 37], type: 'arcade'}`,
  boundary `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`, one transporter
  `{gridX: 9, gridY: 10, hidden: true, targetRoom: 'Osaka', targetX: 34, targetY: 38}`. Osaka's door (34,37)
  leads to (9,9).
  - `Collidables`: `6,3` wall-prizes, `8,3` wall-sign, `11,3` and `12,3` wall; `6,5` counter; `8,4` / `9,4` /
    `10,4` cabinet-pink / -blue / -mint; `11,4` crane-pink, `12,4` crane-mint; `7,7` stool-w, `8,7` and `10,7`
    table, `11,7` stool-e. `Over Floor`: `9,10` mat. `Other`, `Tops`: empty.
  - `Colliders`: every cell of rows 3 to 5, columns 6 to 12, and `7,7`, `8,7`, `10,7`, `11,7` (25 cells).
    Walkable: 25 cells, all reached from the mat.
- `tileNames` labels: `arcade-in-floor` (both), `arcade-in-cabinet` (three), `arcade-in-crane` (two),
  `arcade-in-stool` (two); every other key its own name less `_0_0`.
- Under today's numbering: `ShopOsaka3` arcade, `ShopOsaka4` tachinomi, `ShopOsaka5` ramen bar.
- No change to `Shop.VENUES`, the save blob, `roomRenames`, `devhouse.world` or any other town.

## Tests

New `tools/tests/arcade.test.js`, modelled on `karaoke-bar.test.js` (same helpers). The room is
`Object.entries(cfg.rooms).find(([, r]) => r.shop && r.shop.host === 'Osaka' && r.shop.door[0] === 34 && r.shop.door[1] === 37)`.

1. **The room**: exactly the layers, colliders, boundary, name, marker, flags and transporter under Data; the
   floor is 36 cells of the a/b chequer (`'ab'[(x - 6 + y - 5) % 2]`, the doorway `a`); every tile but the void
   and the colliders is `arcade-in-*`; no other room uses an `arcade-in-*` key; Osaka has a hidden transporter on
   (34,37) to this room's (9,9) and no collider there.
2. **Bumps and seats**: `Interactions.match` gives group `flavour` with a line (lower case, at most 100
   characters) for the counter, the three cabinets, the two cranes and the table, and `null` for the three wall
   pieces, the stools, the floors and the mat, also with `Shop.VENUES` passed (nothing opens a list).
   `Seats.match`: `stool-w` is a stool facing right, `stool-e` left, neither with a cover; the table is no seat.
   On `worldWith(true)`: enter the room at (9,9), walk to (6,7), `step('e')` moves onto the stool (a seat),
   `step('e')` again does not move and returns the `table-cabinet` flavour; from (8,6) `step('n')` bumps the
   `arcade-cabinet`, from (11,6) the `crane-machine`, from (6,6) the `prize-counter`.
3. **Art**: `karaoke-bar.test.js`'s art test for the fifteen keys, with the sizes in the table above, the labels
   under Data, the five filling pieces as `FLAT`, and the colour ranges and rules listed under the art table.

`tools/tests/osaka.test.js`:
- `SHOPS`: re-key the tachinomi and the ramen bar (and `r4`); keep the four rows as the fronts that sell.
- Add `const ARCADE = ['osaka-retro-arcade', 34, 37]` and its key, found by the marker. `OPEN` includes `34,37`;
  `keys(/^ShopOsaka/)` equals the four `SHOPS` keys plus the arcade's, sorted; the walk in and out
  (stitched and `?stitch=0`, arriving on `[key, 9, 9]`) also goes through the arcade's door; the
  `SHOP_DOORS` / `SHOP_TYPES` text check also covers the arcade, and the "keeps a sealed door" loop leaves it out.
  Test names say five fronts.

`tools/tests/ramen-bar.test.js`: `ShopOsaka4` -> the ramen bar's new key (three places). `shopfronts.test.js`,
`karaoke-bar.test.js`, `seats.test.js`, `room-renames.test.js` need no edit and must stay green.

Run:

```bash
node tools/test_game.js arcade osaka ramen shopfronts seats karaoke houses stale room-renames   # while working
python3 tools/shopfronts.py                                   # the arcade: open -> its room (arcade); 0 problems
node tools/play.js lint Osaka ShopOsaka3 ShopOsaka4 ShopOsaka5    # 0 errors, no unreachable cells
node tools/play.js warp Osaka 34 38; node tools/play.js move n; node tools/play.js where   # in the arcade at 9,9
node tools/play.js move s; node tools/play.js where           # back on Osaka 34,38
node tools/play.js render ShopOsaka3 /tmp/arcade-room.png     # look at it
python3 tools/check_generators.py                             # once: every generator and art tool ok, shopfronts ok
node tools/test_game.js                                       # once, before committing
python3 tools/test_blog_to_npc.py; node tools/play.js check; python3 tools/sync_cities.py --check
REGRESS_TIME_SCALE=3 node tools/browser/regress.js            # a player sees this; not beside the unit tests
```

Browser check (`node tools/browser/serve.js start`, a script on `./browser`, `serve.js stop` after), at desktop
and at a portrait phone (`open({ touch: true, mobile: true, width: 390, height: 844 })`), screenshots to
`/work/media/`: the front from the street with the player on (34,38); walk in with a real key press; the room
(does it read as an arcade: marquee, cabinets, cranes, prize counter); sit on a stool and press towards the
table for its line; bump a cabinet; walk out. Look at each screenshot.

## Risks and open questions

- **Re-keyed rooms and saved progress.** Until #487, opening this door moves the tachinomi and the ramen bar to
  the next key. A returning player's "Paint the board" cells saved under `ShopOsaka3` / `ShopOsaka4` are then
  counted in the wrong small room, and `roomRenames` cannot carry a shift. Accepted here as the generator's
  present behaviour (the ticket was sized to land before or after its siblings); #487 owns the fix. Rooms
  touched, for the summary: `Osaka` (one door), `ShopOsaka3..5`.
- **The ramen bar is re-keyed, not changed**: its layers must be byte-identical before and after
  (`ramen-bar.test.js` holds its content). The gyoza izakaya and the shogi parlour stay shut.
- **Siblings (#471 to #474) and #487 edit the same lines**: `FRONTS`, `SHOP_DOORS`, `SHOP_TYPES`,
  `SHOP_BUILDERS`, the Osaka comments and doc sentences, `osaka.test.js`, and `config.json`'s positional
  `tilePalette`. Whoever lands second re-runs `generate_house_art.py`, `generate_houses.py --shops Osaka` and
  `config_to_tiled.py` instead of merging `config.json` or the maps by hand, and fixes the keys in the tests.
- **Phone landscape** (#481, open): a room with a two-row wall inside its boundary can have that wall off the
  top of a landscape phone's view. The arcade is such a room, as the karaoke bar and the ramen bars are; #481's
  fix covers it. Check portrait here and say what landscape shows.
- **The art is specified in words.** The colour-count and half-coverage rules may need a tone added or a face
  broken up (the cladding, a cabinet's char body); change the picture, not the rule. If the room does not read
  as an arcade in the browser, redraw rather than add pieces: the floor has no spare row.
- **Seat lint**: the stools stand beside the tables, not between a flavour piece and the floor it is bumped from,
  so `check_interior` and `play.js lint` (`flavour-no-front`) need no change. Moving a stool in front of a
  cabinet would need both changed; do not.
