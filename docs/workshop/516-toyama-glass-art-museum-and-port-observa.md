# 516: Toyama's Glass Art Museum and port observation tower open (a gallery; a lobby, a lift and a lookout)

Part 2 of 4 of #499. All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `aa268db2`.
Read from the code; run for facts only: `play.js render` of Toyama and three existing rooms, `find_houses` /
`find_spots` in memory, `shopfronts.py`, `play.js wanderers Toyama`. Nothing was built or prototyped.
Commit the implementation as `gamev2: ... (#516)`.

Pictures: `/work/media/516-before-toyama-tower-and-museum.png` (both fronts today, doors shut),
`/work/media/516-reference-rooms.png` (a shop floor, a tower lobby and Fukuoka's deck: the sizes and manner the
three new rooms follow).

## Context

`toyama-port-tower` (3x7 at 36,2; prefab door 37,8) and `toyama-glass-museum` (6x6 at 35,13; prefab doors 37,18
and 38,18) are `shut=LANDMARK` in `tools/shopfronts.py` L86-87. Both open by #453's mechanism, as #498 says a
landmark does: a `roomgen.SHOP_DOORS` row, a `SHOP_TYPES` row, a `FRONTS` row naming a key, and a builder in
`SHOP_BUILDERS` under that key (both rooms sell nothing and are not the 7x5 shop floor, so neither is a
`SHOP_LAYOUTS` row).

Outcome: from the pavement (37,19) or (38,19) into `Glass Art Museum · Toyama`, a gallery under cedar louvres
with a boat of glass floats, glass reeds, two works on plinths and a reception desk; from the quay (37,9) into
`Port tower · Toyama`, a small lobby whose lift goes up to `Lookout · Toyama`, a room that is all window over
the port, the bay and the Tateyama range.

## Approach

- **`generate_toyama.py` changes in comments only.** Both prefabs already carry their door points; the town's
  stamp seals them and the `SHOP_DOORS` rows are what open them (`generate_houses.py --shops Toyama`) and keep
  them open through a town rebuild (`roomgen.OWNED_DOORS`), as for every shopfront.
- **Keys**: layout keys `port-tower` and `glass-museum`. Rooms by door order: `ShopToyama1` (tower, door 37,8),
  `ShopToyama2` (museum, door 37,18), and the lookout `ShopToyama1Up`. **Take the keys from what the generator
  prints**; #524 (the ramen front, door 28,14) or #487 would change them, so tests find the rooms by door.
- **Nothing is sold** (no glass item in the catalogue): no `shopMenu`, no `Shop.VENUES` row, `shopEnabled: false`.
  Six flavour lines instead.
- **Not `lobby-desk`, `lobby-lift` or `lobby-directory`**: `Interactions.js` L71-75 makes those the job (Career)
  by sprite, in any room. **Not the `deck-in-*` kit**: `tools/tests/interiors.js` L189-191 holds that no other
  `generate_*.py` names it. **Not the `deck` marker**: it makes the door Fukuoka's ride (`view-fukuoka`, 123 m).
  The lift here is a plain hidden transporter with the room fade. Reused freely: `lobby-floor_a/_b`,
  `lobby-mat`, `lobby-plant`, `lobby-sofa-back` (a seat by `Seats.js` L47), `home-wood-floor`.
- **The held-key rule** (`generate_devhouses.py` L30-37: a held key repeats the step after a fade). The lobby's
  lift is on its back wall and entered going north (`build_office`'s way, L508-521); the lookout's is a sill in
  its front edge, entered going south (Fukuoka's deck's way). So the repeated step lands on plain floor at
  both ends and nobody rides straight back.
- **Two things `apply()` lacks, both small**: a builder that makes a second room (it is handed the room's key and
  may return the rooms above), and a shop with a pair of doors (its marker must list both, or
  `roomgen.owned_door` L168-176 keeps only the first through a town rebuild and `check_generators.py` fails on
  `generate_toyama`).
- **Art in `tools/generate_hokuriku_art.py`** (the ticket's "Toyama art generator"), 14 sprites, with that
  file's `K_*` colours and helpers only. Its test's rerun copies only its own sprites to a scratch folder
  (`hokuriku-art.test.js` L158-160), so no builder may read another PNG: the tower's wall is its own tile.

The rooms (floor cells; `^` the way out):

```
Glass Art Museum: the lobby's shell (LW x LH = 11x6, LX, LY = 4, 4), floor lobby-floor_a/_b
wall   w w w w w w w w w w w     two rows of toyama-museum-in-wall, inside the boundary (view=True)
  0    . A . . F f f . . B .     A work-a, B work-b: 1x2, foot here, the glass over the wall's lower row
  1    . . . . f f f . . . .     Fff the boat of glass floats, 3x2, solid
  2    . . R . . . . . R . .     R the reeds: 1x2, foot here, top over row 1 (walked behind)
  3    . . . . . . . . . . .
  4    . D d . . . . S s . .     Dd the reception desk   Ss lobby-sofa-back (a seat, facing the boat)
  5    P . . . . . . . . . P     P lobby-plant
                 ^ lobby-mat on room (9,10); you arrive on (9,9); straight up the room is the boat

Port tower, the lobby: 6x3, room cell of floor (0,0) = (7,6), floor lobby-floor_a/_b
wall   p B L l p p               two rows, inside the boundary: p toyama-tower-in-wall, B -board,
  0    P . . . . P               Ll -lift (2x2: its top row solid, its lower row, the open doors, walked into)
  1    . . . . . .
  2    . . . . . .
             ^ lobby-mat on room (10,9); arrive (10,8); the lift's doors are room (9,5), (10,5)

The lookout: 8x4, room cell of floor (0,0) = (6,6), floor home-wood-floor, `daylight`
wall   1 1 2 2 3 3 4 4           three rows, inside the boundary: toyama-tower-in-window-1..4, 2x3 each
  0    . . . . . . . .
  1    . . . . . . . .
  2    . S s . . S s .           lobby-sofa-back, facing the glass
  3    . . . . . . . .
             ^ ^                 toyama-tower-in-sill (2x1, Over Floor) on room (9,10), (10,10): the lift down
```

Lift wiring: lobby (9,5) -> lookout (9,9); (10,5) -> (10,9); lookout sill (9,10) -> lobby (9,6); (10,10) -> (10,6).

## Changes

### `tools/generate_hokuriku_art.py`

A new section after `port_tower()` (L1004-1059), headed `# ---- inside the Glass Art Museum and the port tower
(issue #516; tools/generate_houses.py MUSEUM, TOWER, LOOKOUT)`. Builders return the half-size image (32 px a
cell, `canvas(cw, ch)`); `main()` doubles and registers as it does the rest. Add the 14 to `SPRITES` (L1062)
after `toyama-port-tower_0_0`, scale 2, label = key without `_0_0`, and to the docstring's Toyama list.

Rules (held by `hokuriku-art.test.js` once the keys are in its table): `K_*` / `T_*` constants and `ka.C_*`
only (all sheet colours); `R()`, pixel access, `ka.disc`, `ka.stonework`, `speck`, `stepped`, `hl.text`: no
`.line(`, `.ellipse(`, `.polygon(`; at most 24 colours a sprite; **no colour on more than half of a sprite's
opaque pixels**; `f3d890` (`K_LAMP_HI`, `K_GINKGO[1]`) under 3%; alpha 0 or 255; `hl.outline(im)` on every
sprite that does not fill its box. Light from the upper left. Tune the pixels on a contact sheet; keep the
compositions.

| key (`_0_0`) | cells | what |
|---|---|---|
| `toyama-museum-in-wall` | 1x2 | fills its box, tiles sideways (every pattern's period divides 32), no outline: a steel head (rows 0-2, `K_STEEL[3]`, lit row `K_STEEL[1]`); cedar louvres to row 55 on a `K_GLASS` ground, drawn as the facade's atrium slot draws them (L820-824: one row `K_TB_HI`, two `K_TB`, one `K_TB_LO`, two of ground), each board broken by a 2 px gap that moves 13 px a course; a pale skirting (rows 56-63: `K_STEEL[0]`, `K_STEEL[1]`, foot `K_STEEL[3]`) |
| `toyama-museum-in-boat` | 3x2 | Chihuly's float boat: a low black gloss dais (about x 2..93, y 22..61: `K_SOOT` top with a few `K_GLARE` reflections, front edge `K_BLACK`); on it a long wooden rowing boat seen from above and in front, bow east (hull `K_TB`, gunwale `K_TB_HI`, inside `K_TB_DK`); heaped in it glass floats, discs of radius 2-4 (`ka.disc`) in `K_MGLASS`, `K_TEAL`, `K_RED*`, `K_GINKGO[0,2,3]` and `K_SNOW`, each with a lit pixel upper left and its dark tone lower right; four or five floats rolled onto the dais, a reflection pixel under each |
| `toyama-museum-in-reeds` | 1x2 | a cedar log lying in the foot cell (x 3..28, y 48..60, `K_TB*`, end-grain rings at its west end) and nine to eleven glass spears rising from it to different heights (tops y 4..30), each 2 px wide (`K_MGLASS[1]` lit, `K_MGLASS[2]` shaded, tip `K_MGLASS[0]`), two or three leaning a pixel (`stepped`) |
| `toyama-museum-in-work-a` | 1x2 | one helper `plinth(im)` for both works: a white plinth in the foot cell (x 6..25, y 40..61: top face `K_SNOW[0]`, front `K_SNOW[1]`, east side `K_SNOW[2]`, a label card with two `K_INK` strokes). On it a tall vase, amber to red (`K_GINKGO[0,2,3]`, `K_RED*`), y 10..40, a glare pixel run down its west side |
| `toyama-museum-in-work-b` | 1x2 | the same plinth; a wide fluted sea-form bowl in `K_TEAL` and `K_MGLASS` with a white lip (`K_SNOW[0]`), y 20..40 |
| `toyama-museum-in-desk` | 2x1 | the reception desk from the visitors' side (x 2..61): a white top (rows 8-13, `K_SNOW[0]`, back edge `K_SNOW[1]`), a front of upright cedar slats (rows 14-29, `K_TB_HI` / `K_TB` / `K_TB_LO`, pitch 4); on top a stack of floor guides (`K_PAPER`), a dark plate reading `INFO` (`hl.text`, `K_STEEL[0]` on `K_GLASS`) and a small blue glass vase |
| `toyama-tower-in-wall` | 1x2 | one helper `tower_wall(im, w)` shared by the wall, the board and the lift so they join: fills its box, tiles sideways: a dark beam (rows 0-3, `K_TB_LO` / `K_TB` / `K_TB_DK`); the shaft's plaster (rows 4-33, `K_PAPER_HI`, a `K_PAPER_LO` course every 8 rows as L1018-1023, flecks of `K_PAPER` by `speck`); the podium's stone as a dado (rows 34-61, `ka.stonework`, lit top row `ka.C_ST_HI`, a joint on the tile's edge), foot rows 62-63 `ka.C_ST_DK`. The dado is that tall so the plaster stays under half |
| `toyama-tower-in-board` | 1x2 | `tower_wall`, and on the plaster a framed notice (x 4..27, y 8..30: `K_TB` frame, `K_PAPER` sheet): a small picture of the tower (white shaft, dark cap), an up arrow in `K_RED`, three `K_INK` lines |
| `toyama-tower-in-lift` | 2x2 | `tower_wall(im, 64)`, and a steel frame (x 8..55, y 6..63, `K_STEEL[3]`) with its doors open: a leaf showing at each side (x 10..15, 48..53: `K_STEEL[1]`, lit edge `K_STEEL[0]`, shaded `K_STEEL[2]`), the cabin between them (back panels `K_STEEL[2]`, a handrail `K_STEEL[0]` at y 40, a ceiling light `K_SNOW[0]` at y 14..16, its floor rows 52-63 `K_STEEL[0]`), an indicator in the frame's head (a `K_IRON` plate, an up arrow in `K_LAMP` pixels), a call button on the plaster at x 58..61. Fills its box |
| `toyama-tower-in-sill` | 2x1 | the lift's doorway from inside the lookout, fills its box: a grooved steel sill (rows 0-7: `K_STEEL[2]`, lit row `K_STEEL[0]`, groove `K_STEEL[3]`), the cabin's lit floor (rows 8-17 `K_STEEL[0]`, 18-31 `K_SNOW[0]`, one dithered row between, a few `K_STEEL[1]` studs), a door post at each end (x 0..4, 59..63: `K_STEEL[2]`, lit `K_STEEL[1]`, shaded `K_STEEL[3]`) |
| `toyama-tower-in-window-1` .. `-4` | 2x3 each | one view, `tower_view()`, drawn once 256x96 and cut in four (`tower_window(n)` returns the builder, as `gassho(cw, ch)` does). The view, rows 6..83: sky in three flat bands joined by a dithered row (`K_MGLASS[1]`, `K_MGLASS[0]`, `K_WATER`), one or two flat clouds (`K_SNOW[0]`, underside `K_SNOW[1]`); the Tateyama range across the whole width, its ridge a table of points walked with `stepped` (as `RIDGE` / `ridge_top`, L666-675), tops between rows 14 and 30: snow `K_SNOW[0]` on west faces, `K_SNOW[1]` / `K_SNOW[2]` on east faces, rock below the snow line `K_ROCK[1]` / `K_ROCK[2]`, haze `K_SNOW[3]` at its foot; the far shore (rows 40-42, `K_TEAL[2]` / `K_TEAL[3]`); the bay in four bands, pale to deep (`K_MGLASS[0..3]`), short `K_SNOW[0]` glints by `speck`; the port at the bottom: pane 1 the concrete quay (`K_ROCK[0]`, `K_STONE`) and a crane, pane 2 a moored freighter (hull `K_RED` / `K_RED_LO`, waterline `K_SOOT`, white bridge, a funnel), pane 3 open water, a fishing boat and the highest peaks, pane 4 the breakwater and its red light. Over each pane: the wall's beam (rows 0-5), a plaster sill (rows 84-95: `K_PAPER_HI` top, `K_PAPER`, foot `K_PAPER_LO`), half a mullion at each side (x 0..1, 62..63, `K_IRON`, inner column `K_BLACK`), two short slanted glares (each pixel moved one step lighter within its own ramp). Fills its box. If a pane passes 24 colours, drop the cloud's underside, then the far shore's second tone |

Look at them beside what they join before building the rooms:
`python3 tools/house_look.py --sheet /work/media/516-sprites.png --scale 3 assets/sprites/toyama-glass-museum_0_0.png assets/sprites/toyama-port-tower_0_0.png assets/sprites/lobby-floor_a.png assets/sprites/lobby-sofa-back_0_0.png assets/sprites/toyama-museum-in-*.png assets/sprites/toyama-tower-in-*.png`.

### `tools/roomgen.py`

`SHOP_DOORS` (L73-82): add `'toyama-port-tower_0_0': [(1, 6)], 'toyama-glass-museum_0_0': [(2, 5), (3, 5)]`
(the prefabs' own door cells: `shopfronts.door_sprites` asserts they match); name Toyama's two landmarks and
#516 in the comment above (L65-72).

### `tools/shopfronts.py`

L86-87 become `'toyama-glass-museum': dict(interior='glass-museum'),` and
`'toyama-port-tower': dict(interior='port-tower'),`. `toyama-ramen` stays as it is.

### `tools/generate_houses.py`

- After `BAR_FLAVOUR` (L386), the three plans above as data, with a comment each (what the room is, the legend,
  issue #516, and for the tower the held-key rule):

  ```python
  MUSEUM = dict(floor=['.A..Fff..B.',
                       '....fff....',
                       '..R.....R..',
                       '...........',
                       '.Dd....Ss..',
                       'P.........P'],
                door=5)
  MUSEUM_STANDS = {'A': 'toyama-museum-in-work-a_0_0', 'B': 'toyama-museum-in-work-b_0_0', 'R': 'toyama-museum-in-reeds_0_0'}
  MUSEUM_FURNITURE = {'F': ('toyama-museum-in-boat_0_0', 3, 2), 'D': ('toyama-museum-in-desk_0_0', 2, 1),
                      'S': ('lobby-sofa-back_0_0', 2, 1), 'P': ('lobby-plant_0_0', 1, 1)}
  TW, TH, TY = 6, 3, 6                    # the tower's lobby: its floor, and the room row of its first floor row
  TOWER = dict(wall='pBLlpp', floor=['P....P', '......', '......'], door=3)
  TOWER_WALL = {'p': 'toyama-tower-in-wall_0_0', 'B': 'toyama-tower-in-board_0_0'}
  UW, UH, UY = 8, 4, 6                    # the lookout up its lift
  LOOKOUT = dict(floor=['........', '........', '.Ss..Ss.', '........'], lift=3, panes=4)
  ```
- `build_shop` and `build_bar` take a fifth parameter `key=None` (unused; say so in their docstrings).
- `build_museum(name, host, front, family, key=None)` -> `(room, arrive)`, on `build_bar`'s pattern:
  `Interior(LW, LH, ox=LX, oy=LY, w=ROOM_W, h=ROOM_H)`; `it.floor` the lobby's chequer (L481);
  `it.back_wall([(c, 'toyama-museum-in-wall_0_0', 1) for c in range(LW)], 2, view=True)`; per floor character
  `it.stand(MUSEUM_STANDS[ch], c, r)` or `it.prop(key, c, r, w, h)`; the lobby's doorway and mat (L493-494) on
  `MUSEUM['door']`; `it.room(name, shopEnabled=False)`;
  `check_interior(name, it, flavour=('toyama-museum-in-desk',), wide=())` (the standing pieces and the boat are
  held by `play.js lint`'s `flavour-no-front`, as the karaoke bar's microphone is).
- `build_port_tower(name, host, front, family, key)` -> `(lobby, arrive, {f'{key}Up': lookout})`:
  - `low = Interior(TW, TH, oy=TY, w=ROOM_W, h=ROOM_H)`, `high = Interior(UW, UH, oy=UY, w=ROOM_W, h=ROOM_H)`
    (both centred: `ox` 7 and 6); `lift = TOWER['wall'].index('L')`, `sill = LOOKOUT['lift']`.
  - Lobby: the lobby's chequer; `low.back_wall([(c, TOWER_WALL[ch], 1) ...], 2, view=True)` for `p` and `B`;
    `low.prop('toyama-tower-in-lift_0_0', lift, -2, 2, 1)` and
    `low.view |= {low.cell(lift + i, -2) for i in (0, 1)}`; the palms. **The street doorway first** (so
    `transporters[0]` is the mat): `(arrive,) = low.doorway(TOWER['door'], host, front, n=1, mat='lobby-floor_a')`
    and `lobby-mat_0_0` on Over Floor; then
    `below = low.doorway(lift, up, [high.cell(sill + i, UH - 1) for i in (0, 1)], n=2, fy=-1, inward=1, mat='lobby-floor_a')`.
  - Lookout: `high.floor(lambda c, r: 'home-wood-floor_0_0')`;
    `high.back_wall([(n * 2, f'toyama-tower-in-window-{n + 1}_0_0', 2) for n in range(LOOKOUT['panes'])], 3, view=True)`;
    the two sofas as `prop(..., 2, 1)`; `above = high.doorway(sill, key, below, n=2, mat='home-wood-floor_0_0')`;
    `high.put('Over Floor', sill, UH, 'toyama-tower-in-sill_0_0')`.
  - Assert `above == [high.cell(sill + i, UH - 1) for i in (0, 1)]`, that `TOWER['floor'][0][lift:lift + 2]`
    and `LOOKOUT['floor'][UH - 2][sill:sill + 2]` are `..` (the held-key rule), and that the lobby's door
    column's arrival cell is free.
  - `room = low.room(name, shopEnabled=False)`;
    `check_interior(name, low, flavour=('toyama-tower-in-board',), wide=())`;
    `lookout = high.room(interiors.named(rg._cfg, 'Lookout', host), shopEnabled=False, daylight=True)`.
- `SHOP_BUILDERS` (L606): `{'bar': build_bar, 'glass-museum': build_museum, 'port-tower': build_port_tower}`.
- `SHOP_TYPES` (after L366), under a comment (Toyama's landmarks, #516: rooms of their own that sell nothing; the
  second field is the marker's `type` only, there is no `Shop.VENUES` row):
  `'toyama-glass-museum': ('Glass Art Museum', 'glass-museum', None),` and
  `'toyama-port-tower': ('Port tower', 'port-tower', None),`.
- `apply()`, the shop branch (L762-766):
  - `interior, arrive, *above = build(h['name'], host, h['front'], h['family'], h['key'])`;
  - the marker gains `doors` **only when the front has more than one open door**
    (`if len(h['doors']) > 1: interior[marker]['doors'] = [list(d) for d in h['doors']]`), so every existing
    shop room stays byte for byte;
  - for each `(up_key, up)` of `above[0]` (when given): `up[marker] = {'host': host, 'of': h['key'], 'type': <the same type>}`
    (no `door`: it is nobody's kept door, as a Devhouse's upper floors), `cfg['rooms'][up_key] = up`, and
    `up_key` appended to `built` after `h['key']` (so it is not dropped as stale, and is printed for
    `config_to_tiled`).
- Module docstring (L68-105): Toyama's two landmarks in the list of fronts; one paragraph on `MUSEUM`, `TOWER` and
  `LOOKOUT`; a builder is handed the room's key and may return the rooms up from it.

### `src/utils/Interactions.js`

After the shogi parlour's four (L118), under a comment (Toyama's Glass Art Museum and port tower, issue #516;
`tools/generate_houses.py` MUSEUM, TOWER, LOOKOUT; nothing is sold):

```js
{ kind: 'glass-boat', group: 'flavour', pattern: /^toyama-museum-in-boat/, footprint: true, say: 'a wooden boat heaped with glass floats, every colour the bay has ever been. it is not for rowing' },
{ kind: 'glass-reeds', group: 'flavour', pattern: /^toyama-museum-in-reeds/, footprint: true, say: 'blue glass reeds growing out of a cedar log, taller than you. they do not sway' },
{ kind: 'glass-work', group: 'flavour', pattern: /^toyama-museum-in-work/, footprint: true, say: 'blown glass under its own small spotlight. the card says: look with your eyes' },
{ kind: 'museum-desk', group: 'flavour', pattern: /^toyama-museum-in-desk/, footprint: true, say: 'a floor guide in four languages. the garden of glass is straight ahead, it says, and it is' },
{ kind: 'port-view', group: 'flavour', pattern: /^toyama-tower-in-window/, footprint: true, say: 'the port below, the bay beyond it, and the tateyama range standing white across the water' },
{ kind: 'tower-board', group: 'flavour', pattern: /^toyama-tower-in-board/, footprint: true, say: 'port observation tower. free. the lift takes its time, and so may you' },
```

No other `src/` change: no `Shop.js`, `Seats.js`, `Glows.js` or `RoomManager.js` edit.

### `tools/generate_toyama.py` (comments only)

The docstring's NE and middle lines (L13-20) and the two stamps (L78-79, L107-108): the tower opens into a lobby
and a lookout, the museum into its gallery, by `generate_houses.py --shops Toyama` (`roomgen.SHOP_DOORS`, #516).

### `tools/wanderers_known.json`

Julia's line (`"Toyama 35,8 Julia"`) names 37,9, which becomes a doorway cell no wanderer steps on, so her
reason changes. After the build run `node tools/play.js wanderers Toyama` and set the line to the reason it
prints, exactly (expected `shuts the way through 35,9 36,9`); if she is no longer listed, take the line out.
Nobody else should appear: if Damian (36,19) or anyone new does, stop and report it rather than adding a line.

### Map data (rooms touched: `Toyama`, new `ShopToyama1`, `ShopToyama1Up`, `ShopToyama2`; say so in the summary)

```bash
python3 tools/generate_hokuriku_art.py
python3 tools/generate_houses.py --shops Toyama
python3 tools/config_to_tiled.py ShopToyama1 ShopToyama1Up ShopToyama2 Toyama
node tools/play.js lint ShopToyama1 ShopToyama1Up ShopToyama2 Toyama HokurikuCity
for r in ShopToyama1 ShopToyama1Up ShopToyama2; do node tools/play.js render $r /work/media/516-$r.png; done
```

The generator prints `built    ShopToyama1 "Port tower · Toyama" - toyama-port-tower, door (37, 8), ...` and
`built    ShopToyama2 "Glass Art Museum · Toyama" - toyama-glass-museum, door (37, 18), ...`. Expect in
`git diff --stat`: `config.json`, 14 new PNGs, three new `tiled/*.tmj`, `tiled/toyama.tmj`. In `config.json`:
14 keys appended to `tilePalette`, 14 entries each in `spriteMetadata` and `tileNames`; the three rooms; in
`Toyama` only the colliders on 37,8, 37,18 and 38,18 gone and three transporters appended (37,8 ->
`ShopToyama1` 10,8; 37,18 and 38,18 -> `ShopToyama2` 9,9). `HouseToyama1..3`, every other room and
`devhouse.world` do not change: if anything else does, stop and find out why. `check_generators.py` says if
`assets/map` is stale (not expected); only then run `python3 tools/make_worldmap.py --pil`.

### Tests

**New `tools/tests/toyama-landmarks.test.js`** (on `shogi-parlour.test.js`'s pattern). Find the rooms by door:
`find = (door) => Object.entries(cfg.rooms).find(([, r]) => r.shop && r.shop.host === 'Toyama' && String(r.shop.door) === door)`
for `'37,8'` (tower) and `'37,18'` (museum); the lookout is the room whose `shop.of` is the tower's key.

1. `Toyama's glass museum and port tower open: their SHOP_DOORS and shopfronts rows and their cells in Toyama (#516)`:
   `roomgen.py` includes both `SHOP_DOORS` rows as written above; `shopfronts.py` includes both `interior` rows
   and neither family with `dict(shut=`; `generate_houses.py` matches
   `/SHOP_BUILDERS = \{[^}]*'glass-museum': build_museum[^}]*'port-tower': build_port_tower/`. In `Toyama`: no
   collider on `37,8`, `37,18`, `38,18`; a hidden transporter on each (tower key at 10,8; museum key at 9,9
   twice); `36,8`, `38,8`, `37,7`, `36,18`, `39,18`, `37,17`, `38,17` solid. Markers, exactly:
   museum `{ host: 'Toyama', door: [37, 18], doors: [[37, 18], [38, 18]], type: 'glass-museum' }`, tower
   `{ host: 'Toyama', door: [37, 8], type: 'port-tower' }`, lookout
   `{ host: 'Toyama', of: <tower key>, type: 'port-tower' }` and its key is the tower's + `Up`. The blog stands
   36,19 and 35,8 are neither a door nor the cell south of one.
2. `the glass museum is a gallery: louvres, the float boat, reeds, two works, a desk and a sofa (#516)`: name
   `Glass Art Museum · Toyama`; `interior`, `shopEnabled === false`, no `shopMenu`, no `daylight`; boundary
   `[[4,2],[15,2],[15,10],[10,10],[10,11],[9,11],[9,10],[4,10]]`; transporters
   `[[9, 10, 'Toyama', 37, 19, true]]`. Collidables, exactly: the wall on `4,2`..`14,2`; `5,3` work-a; `13,3`
   work-b; `6,5` and `12,5` reeds; `8,4` boat; `5,8` desk; `11,8` `lobby-sofa-back_0_0`; `4,9` and `14,9`
   `lobby-plant_0_0`. Over Floor `[['9,10', 'lobby-mat_0_0']]`; Other and Tops empty. Floor: `lobby-floor_` +
   `'ab'[(x - 4 + y - 4) % 2]` on x 4..14, y 4..9, `lobby-floor_a` on `9,10`. Colliders, exactly: x 4..14 on
   rows 2-3; `5,4`, `13,4`, `6,6`, `12,6`; x 8..10 on rows 4-5; `5,8`, `6,8`, `11,8`, `12,8`; `4,9`, `14,9`.
3. `the port tower is a lobby with a lift up to a lookout that is all window (#516)`: lobby: name
   `Port tower · Toyama`, no `shopMenu`, no `daylight`; boundary
   `[[7,4],[13,4],[13,9],[11,9],[11,10],[10,10],[10,9],[7,9]]`; transporters, in order,
   `[[10, 9, 'Toyama', 37, 9], [9, 5, up, 9, 9], [10, 5, up, 10, 9]]`, all hidden; Collidables exactly `7,4`,
   `11,4`, `12,4` wall, `8,4` board, `9,4` lift, `7,6` and `12,6` plant; colliders exactly x 7..12 on row 4,
   `7,5`, `8,5`, `11,5`, `12,5`, `7,6`, `12,6` (the lift's doors `9,5`, `10,5` are open). Lookout: name
   `Lookout · Toyama`, `daylight === true`, `shopEnabled === false`; boundary
   `[[6,3],[14,3],[14,10],[11,10],[11,11],[9,11],[9,10],[6,10]]`; transporters
   `[[9, 10, lobby, 9, 6], [10, 10, lobby, 10, 6]]`; Collidables exactly `window-1..4` on `6,3`, `8,3`, `10,3`,
   `12,3` and the sofas on `7,8`, `11,8`; Over Floor `[['9,10', 'toyama-tower-in-sill_0_0']]`; boards on
   x 6..13, y 6..9 and on `9,10`, `10,10`; colliders exactly x 6..13 on rows 3-5 and `7,8`, `8,8`, `11,8`,
   `12,8`. No `lobby-lift`, `lobby-desk`, `lobby-directory` or `deck-in-` sprite in any of the three rooms, and
   none of the three carries `deck`.
4. `the tower's lift is ridden both ways and a held key never rides back; the museum's door leads out (#516)`
   (`worldWith(false)`, as `osaka.test.js` L234-246): `world.enter(lobbyKey, 10, 8)`; two `step('n')` move to
   10,6; the third is `transported` into the lookout at 10,9; a fourth moves to 10,8 with no `transported`.
   Then `step('s')` to 10,9, `step('s')` is transported to the lobby at 10,6, and the next `step('s')` moves to
   10,7 with no `transported`. From `enter(lobbyKey, 10, 8)`, `step('s')` lands in Toyama at 37,9 (say it in
   the district's own cells, as that test does) and a further `step('s')` does not move. From
   `enter(museumKey, 9, 9)`: three `step('n')` reach 9,6 and the fourth does not move and its interaction is
   `glass-boat`; `step('s')` from 9,9 lands on Toyama 37,19. `world.seatAt` on each sofa cell of the museum and
   the lookout is kind `sofa`. `world.lint(key)` is `[{}, {}]` (errors, warns) for all three rooms.
5. `in the museum and up the tower six things say a line and nothing is the job or a till (#516)`:
   `Interactions.match` gives the six kinds above, group `flavour`, `footprint`, `say` lower case and 1..100
   characters, for `boat`, `reeds`, `work-a`, `work-b`, `desk`, `window-1..4`, `board`; `null` for
   `toyama-museum-in-wall_0_0`, `toyama-tower-in-wall_0_0`, `toyama-tower-in-lift_0_0`,
   `toyama-tower-in-sill_0_0` and `lobby-sofa-back_0_0`; no hit in any of the three rooms has group `shop` or
   `career` (`Interactions.all(room, room, { venues })`).

**`tools/tests/hokuriku-art.test.js`**: add the 14 keys to `SPRITES` (L11-19) with their cells (`wall` [1,2],
`boat` [3,2], `reeds`, `work-a`, `work-b` [1,2], `desk` [2,1]; tower `wall`, `board` [1,2], `lift` [2,2],
`sill` [2,1], `window-1..4` [2,3]); "21" becomes "35" in the header comment and the three test names that say
it, with #516 named. Every rule there then holds the new sprites; none is in `SMALL` or `FLAT`.

**`tools/tests/kanazawa.test.js`**: L171, a Toyama door may also lead into a `Shop` room
(`/^(House|Shop)/`, comment naming #516). L239-250, the museum's two door cells are now walked onto: add a
`shopDoor` clause beside `lobbyDoor` (on the building's bottom row, the street in front, a hidden transporter
into a room whose `shop.host` is the district) that pushes to `opened`, and add
`'Toyama toyama-glass-museum_0_0 37,18'` and `'... 38,18'` to the expected list.

`shopfronts.test.js` needs no edit once the two rows leave the docs table (below). If the full run shows
another test that counts Toyama's doors or sprites, update the count, not what it asserts.

### Docs

- `docs/landmarks-and-towns.md`: delete the two Toyama rows of "Sealed landmarks" (L149-150; the test fails
  otherwise). The Toyama bullet (L365-373): the tower's door (37,8) opens into `Port tower · Toyama`, a lobby
  whose lift goes up to `Lookout · Toyama`, and the museum's pair of doors into `Glass Art Museum · Toyama`
  (#516, see Shop floors). Build order (L383-387): `generate_houses.py --shops Toyama` after the houses, and the
  three rooms in the `config_to_tiled.py` list. "Shop floors" (L1295-1387): an "And to Toyama (#516)" sentence
  after Osaka's; in "A room of its own" the two builders, the three plans in a sentence each, the 14
  `toyama-museum-in-*` / `toyama-tower-in-*` sprites (drawn by `generate_hokuriku_art.py`), the six lines, why the
  lobby kit's desk, lift and directory and the `deck` marker are not used, the held-key rule for the lift, and
  that a builder is handed the room's key and may return the rooms up from it; in "It sells" that these rooms
  have no `shopMenu`, and that the marker is `{host, door, type}`, plus `doors` for a pair, and
  `{host, of, type}` on a room up a lift.
- `docs/generators-and-checks.md`: L500 "All 21 sprites" becomes 35, naming the interiors' 14 and #516;
  "Shopfronts", item 5 (L114-116): the builder's signature `(name, host, front, family, key)` and its optional
  third return value.

## Data and interfaces

- `config.json`: `tilePalette` +14 (appended), `spriteMetadata` +14 (`anchorX = 32 / width`,
  `anchorY = 32 / height`), `tileNames` +14.
- Rooms: `ShopToyama1` (`shop: {host, door: [37, 8], type: 'port-tower'}`), `ShopToyama1Up`
  (`shop: {host, of: 'ShopToyama1', type: 'port-tower'}`, `daylight: true`), `ShopToyama2`
  (`shop: {host, door: [37, 18], doors: [[37, 18], [38, 18]], type: 'glass-museum'}`); all `interior: true`,
  `shopEnabled: false`, no `shopMenu`. `Toyama`: three hidden transporters, three colliders fewer.
- A `shop` marker may carry `doors` (a pair) or `of` (a room up from a front's room, no `door`).
- A `SHOP_BUILDERS` builder is called `(name, host, front, family, key)` and returns `(room, arrive)` or
  `(room, arrive, {key: room})`.
- `roomgen.SHOP_DOORS` +2, `SHOP_TYPES` +2, `SHOP_BUILDERS` +2, `FRONTS`: two rows from `shut` to `interior`;
  `Interactions`: six `flavour` rules. No save field, key binding or overlay.

## Tests

While working: `node tools/test_game.js toyama hokuriku kanazawa shopfronts interactions`. Once, before
committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py     # generate_toyama and generate_houses must be no-ops: both museum doors kept
python3 tools/sync_cities.py --check
node tools/browser/regress.js         # nothing in it enters these rooms; run it unchanged
```

`python3 tools/shopfronts.py` lists `Toyama  toyama-port-tower  door (37, 8)  open -> ShopToyama1 (port-tower)`
and the museum `open -> ShopToyama2 (glass-museum)`, 0 problems.

In `play.js`: `goto Toyama 37 9`, `move n` (in the lobby at 10,8), `move n 3` (up, in the lookout), `move n`
until the window says its line, back down and out; `goto Toyama 38 19`, `move n` (in the museum at 9,9),
`move n 4` (the boat's line); `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`; the debug map's travel to Toyama
lands on its south road), with real keys, then `?touch=1` at 667x375 and 375x667 with touches: walk to the quay
and in at the tower's door with the key held (lobby, lift, lookout in one press, stopping at the glass); look
that the player is drawn in the lift's open doors and on the sill, not under them; sit on a sofa; bump a pane
and the board; ride down and walk out; walk to the museum, in by each leaf, bump the boat, the reeds, both
works and the desk, walk behind a reed, sit, walk out. Check both rooms at `?tod=night` (the lookout dims with
the street; the lobby and museum do not). Screenshots to `/work/media/`: each door from the street, the three
rooms at desktop and both phone sizes, the lookout at night. `node tools/browser/serve.js stop` before
finishing.

## Risks and open questions

- **A lift, not the stair** the survey row proposed: the ticket asks for a lobby with a lift. The real tower
  is climbed by stairs; a stair is the same wiring with a different sprite if the owner prefers it.
- **No ride picture.** The lift fades like a door. Fukuoka's ride is tied to its own pictures
  (`ViewRide.RIDES.lift`); a ride per tower is a separate change that #519 and the TV tower would share.
- **The lookout at night** is graded as the street is and has nothing lit in it (no `Glows.js` row was added).
  If it reads too dark in the night screenshot, drop `daylight` (the view then stays a day view) and say so;
  do not add glow rows here.
- **The art is specified, not drawn.** The half rule is the likeliest failure: the tower wall's plaster, the
  sill's lit floor and a pane's sky are each kept under half by the bands and the dado given above. The
  panes' 24-colour limit is tight (about 23 as listed).
- **Keys move with later doors**: #524's ramen door (28,14) would make the museum `ShopToyama3`; #487 changes
  the form. The new test finds rooms by door; `roomRenames` cannot carry a shift (#473's note).
- **Shared lines with #515, #517, #518** (the other parts of #499): each adds rows to `SHOP_DOORS`,
  `SHOP_TYPES`, `SHOP_BUILDERS`, `FRONTS` and may want a room that sells nothing. Whichever lands second
  re-runs its map commands after merging instead of merging `config.json` by hand, and uses the builder
  signature and marker fields that are on master by then.
- **A pair of doors, one mat**: both museum leaves arrive on 9,9 and the mat lets you out on 37,19, as a glass
  tower's lobby does.
- **Wanderers**: opening the tower's door changes Julia's known reason (above). `play.js check` fails until the
  line is updated; it must not gain a new name.
