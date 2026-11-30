# 521: Okayama Castle's keep gets a landing and opens into a display floor and a lookout

Part 3 of 5 of #501. All paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as
`gamev2: ... (#521)`.

**Written against `origin/master` at `c57db114`**; the branch was fast-forwarded to it (it stood 42 commits
behind, before #487's door-cell keys). First thing: `git merge-base --is-ancestor origin/master HEAD || git merge origin/master`
(local, no push). Line numbers are that commit's and are hints: find each place by the name given.

Read from the code. Run for facts only: `play.js render Okayama`, `inspect` of nine cells, `wanderers Okayama`, a
scan of the GuttyKreum sheets for three colours. Nothing was built. Pictures:
`/work/media/521-before-keep-and-bank.png` (the keep, the bank and the bridge today) and
`/work/media/521-plan-landing-cells.png` (the same with the cells this design changes marked).

## Context

`okayama-keep` (8x7, stamped at Okayama (14,12) by `tools/generate_okayama.py`) is solid all over and
`shut=LANDMARK` in `tools/shopfronts.py`. Its door is drawn on row 17, 26px wide, centred on the line between
columns 17 and 18, above a stone base that fills row 18. Row 19 is the river's north row (`pond-autotile_edge-n`,
solid), rows 20-21 the rest of it; the court is (22..33, 14..18) and the Tsukimi bridge (2x4 at (22,19)) is the
only open water. So nobody can stand in front of the door cells (17,18), (18,18).

Outcome: from the court you step onto the bridge's first cell, turn west along a stone quay at the foot of the
keep, climb steps cut in its base and are in `Castle · Okayama`: a dark timber hall with a lord's palanquin, a
suit of armour, a gilded roof fish and a rack of spears. A steep stair in its back wall goes up to
`Lookout · Okayama`, whose wall is four open windows over Korakuen. Nothing is sold.

## Approach

- **The landing is two flat sprites over the river, as the bridge is, stamped as one prefab at (17,19).**
  The quay (5x1) lies on (17..21,19): those five cells lose their collider and keep their `Water` tile, exactly
  as the bridge's cells do, so the keep still stands "at the water" for the tests and the moat's data is whole.
  It is reached from the bridge's north cell (22,19); no other cell touches it. The steps (2x1) lie on (17,20),
  (18,20): boat steps going down into the river.
- **Why the steps: a held key.** A room change does not let go of a held key (`generate_devhouses.py`, "THE
  HELD-KEY RULE"). You leave the keep walking south and arrive on (17,19) still pressing south; the next cell
  would be river, and a bump on a `pond-autotile` cell casts a fishing line or toasts "you need a fishing rod"
  (`Fishing.checkStart`), on every exit. So (17,20) and (18,20) carry **no `Water` tile** and a collider: a
  bump on them answers nothing. The river is still fished from the quay's other three cells ((19..21,19) facing
  south), from the bridge and from the garden's bank. The steps sprite paints its own lower half in the pond's
  flat water colour (`425faa`, a sheet colour), so the river is pinched by half a cell there, not a whole one.
- **Two small redraws so the way in reads**, both in `tools/generate_kansai_art.py`: a flight of steps cut in
  the keep's stone base under its door (the door cells are those steps), and the bridge's west girder starting
  one cell south, so its first cell is open to the quay instead of being stepped over a rail. Nothing else in
  the town changes.
- **The shopfront mechanism of #453/#498**, as Zuihoden (#515) used it: a `roomgen.SHOP_DOORS` row (a pair of
  doors), a `SHOP_TYPES` row, the `FRONTS` row from `shut` to `interior='okayama-keep'`, a builder in
  `SHOP_BUILDERS` (`build_shop` always sets a `shopMenu`, and this is not the 7x5 shop floor, so not a
  `SHOP_LAYOUTS` row), then `generate_houses.py --shops Okayama`.
- **Two things `apply()` lacks on master, both built by #516 (Toyama, at its merge stage) and one by #502**:
  a shop front with a pair of doors must list both in its marker (`roomgen.owned_door` keeps only `door`
  through a town rebuild otherwise, and `check_generators.py` fails on `generate_okayama`), and a builder that
  makes a second room is handed the room's key and returns the rooms up from it. **If master has them when you
  start** (`grep -n "build_port_tower\|\['doors'\] = " tools/generate_houses.py`), use them as they landed and
  skip "`apply()`" below. If not, add them in the shape given there, which is #516's, so the two merge.
- **The stair is `build_lobby`'s way up** (master L710-739): a wall piece whose top row is solid and whose lower
  row is walked into going north; the way down is a hatch in the lookout's front edge, walked onto going south.
  Both ends of the flight stand on room column 11, and the step repeated after the fade lands on plain floor.
- **Keys and names**: `ShopOkayama_17_18` (#487: the front's first door cell, so no door order to depend on and
  no room renamed) and `ShopOkayama_17_18Up`. Take them from what the generator prints; tests find the rooms by
  marker. Names `Castle · Okayama` and `Lookout · Okayama`: both first parts are 11 characters or fewer, so
  neither joins a list in `hud-phone-layout.test.js`.
- **Art**: the outdoor pieces in `generate_kansai_art.py` (the town's own tool and rules); the eleven
  `okayama-keep-in-*` interior sprites in `generate_house_art.py`, where every room `generate_houses.py` builds
  has its art (as `zuihoden-in-*`). Reused as they are: `izakaya-in-floor-a` / `-b` (dark boards, both rooms)
  and `lobby-mat_0_0`. Not reused: `zuihoden-in-armour` (its test forbids it in another room), the `deck-in-*`
  kit and the `deck` marker (Fukuoka's ride), `devhouse-stairs-*`.

The cells (Okayama's own):

```
row 17   . . . D D . . .        the door as drawn, on the line between columns 17 and 18
row 18   k k k S S k k k | c    k keep (solid)   S (17,18) (18,18): the steps in the base, the two door cells   c court (22,18)
row 19   ~ ~ ~ Q Q Q Q Q | B    Q quay (17..21,19): open, Water tile kept   B bridge (22,19), its west rail opened
row 20   ~ ~ ~ G G ~ ~ ~ | B    G boat steps (17,20) (18,20): solid, no Water tile
row 21   ~ ~ ~ ~ ~ ~ ~ ~ | B
col      14    17 18    21  22
```

The rooms (floor cells; both rooms 20x15, floor rows from room row 5 as a shop floor's):

```
Castle (the display floor): 9x5, floor (0,0) = room (5,5), floor izakaya-in-floor-a/-b
wall   w R r w w w U w w      two rows, inside the boundary. w wall   Rr the weapon rack (2x2)
       | | | | | | ^ | |      U the stair (1x2): its top cell solid, its lower cell, room (11,4), walked into
  0    . . . . . . . . .
  1    A . . N n n . . S      A the armour, S the roof fish: 1x2, foot here, top over row 0 (walked behind)
  2    . . . . . . . . .      Nnn the palanquin: 3x2, foot here, top over row 0
  3    . . . . . . . . .
  4    . . . . . . . . .
               ^ lobby-mat on room (9,10); you arrive on (9,9); straight up the room, three cells on, is the palanquin

Lookout: 8x3, floor (0,0) = room (6,5), the same boards, `daylight`
wall   1 1 2 2 3 3 4 4        two rows, inside the boundary: okayama-keep-in-window-1..4, 2x2 each
  0    . . . . . . . .
  1    . . . . . . . .
  2    . . . . . . . .
                 ^            okayama-keep-in-stair-down (1x1, Over Floor) on room (11,8): the way down
```

Stair wiring: Castle (11,4) -> Lookout (11,7); Lookout (11,8) -> Castle (11,5). A key held from the street
stops at the palanquin (door column 4, stair column 6); held into the stair it carries on up the lookout to the
window, which says its line; held down the hatch it walks down the hall's free column 6.

## Changes

### `tools/generate_kansai_art.py`

Its rules (`kansai-art.test.js`): sheet colours only, rectangles and pixels, alpha 0 or 255, no colour on more
than half a sprite's opaque pixels, at most 24 colours, every opaque pixel beside a clear one is ink. Tune pixels
on a contact sheet (`--preview`); keep the compositions. Half-size coordinates (32px a cell).

- `crow_keep()` (L505): after the door, before the gold tile ends, cut the steps in the base (base rows
  197..222, `cx` 128): x 116..139, six treads of four rows from y 197 (`ST_HI` lip, two rows `ST[2]`, a
  `ST_LO` riser), rows 221-222 a slab of `ST[1]`; a cheek of `ST_JOINT` on x 114..115 and 140..141, column 139
  `ST_LO` (the east cheek's shade). No new colour.
- `tsukimi_bridge()` (L529): the west girder (`x0 == 2`), its rivets and posts start at y 36 (posts at 36, 68,
  100); for y < 36 the deck plates run from x 0 (`range(0 if y < 36 else 5, 59)`), flush with the sprite's west
  edge. The east rail is unchanged. "The decks are whole" still holds.
- New `landing()`, 5x1 (160x32), fills its box: fitted flags seen from above, `stonework(im, 1, 0, 159, 26, 4, ch=9)`
  (three courses); rows 27-28 a kerb (`ST_HI`, `ST_LO`); rows 29-31 its face in shade (`ST_JOINT`, `ST_DK`,
  `STEEL[1]`); column 0 `INK` (its west end, against the bank's stones).
- New `landing_steps()`, 2x1 (64x32), fills its box: three treads of six rows over the full width (row 0 of
  each a lit lip, four rows of tread, a riser row; the treads `ST[0]`, `ST[1]`, `ST_LO` going down, wet), `INK`
  on columns 0 and 63 of rows 0..17 (the cheeks); rows 18..31 water `rgb('425faa')` with a broken lapping line
  of `rgb('8ec2fa')` on row 18 and a few `STEEL[1]` pixels under the last tread. Water must stay under half.
- `SPRITES` (L1064): `'okayama-landing_0_0': (landing, 2, 'okayama-landing')` and
  `'okayama-landing-steps_0_0': (landing_steps, 2, 'okayama-landing-steps')` after the bridge; `FLAT` (L1095):
  both `-200`. Docstring: the two under Okayama; the keep's line gains "steps in the base to its door"; the
  bridge's "its north cell open to the west".

### `tools/make_prefabs.py`

After `okayama-bridge` (L552), under a comment (the keep's landing, issue #521: flat, walked on; the steps'
two cells are solid):

```python
'okayama-landing':        dict(w=5, h=2, sprites=[('Non-Collidables', 0, 0, 'okayama-landing_0_0'),
                                                  ('Non-Collidables', 0, 1, 'okayama-landing-steps_0_0')],
                               colliders=[(0, 1), (1, 1)], doors=[]),
```

The keep's prefab gets no door point: its `SHOP_DOORS` row is what the audit and the generator read.

### `tools/generate_okayama.py`

- `LANDING = (17, REACH[1])` beside `BRIDGE`, with a comment (5x2: the quay (17..21, 19) under the keep's
  door, boat steps (17..18, 20)); `assert LANDING[0] == KEEP[0] + 3 and LANDING[0] + 5 == BRIDGE[0]`.
- The river loop (L100): `QUAY = rect(LANDING[0], ry0, LANDING[0] + 4, ry0)`,
  `STEPS = rect(LANDING[0], ry0 + 1, LANDING[0] + 1, ry0 + 1)`; a cell of `STEPS` is skipped (no `Water` tile:
  say why, the held key); a cell of `QUAY` is laid and not made solid.
- After the keep's stamp (L109): `b.stamp('okayama-landing', *LANDING)`. No water piece round the landing
  changes, and no `corner-nw` is added: the blog spot `the pond` anchors on the room's only one.
- Comments only: the docstring's `north` line, the river paragraph ("solid but for the bridge's two columns and
  the quay") and L31-35 ("There is no building with a door here" becomes: the keep's pair of doors is opened by
  `generate_houses.py --shops Okayama` (`roomgen.SHOP_DOORS`, #521) and kept through a rebuild); add that
  command to "Run from gamev2/".

### `tools/roomgen.py`

`SHOP_DOORS` (L94): add `'okayama-keep_0_0': [(3, 6), (4, 6)]`, written exactly so; name Okayama's keep and #521
in the comment above it.

### `tools/shopfronts.py`

`'okayama-keep': dict(interior='okayama-keep'),` under its own comment (`# Okayama: the keep, a pair of doors up
steps from its landing (issue #521)`), out of the "no door point in their prefabs" group. No other row changes.

### `tools/generate_houses.py`

- After `ZUIHODEN_FLAVOUR` (L612), before `KINDS`, with a comment (what the two rooms are, the legend above,
  #521, the held-key rule for the stair):

  ```python
  KW, KH = 9, 5                           # the display floor: the shop floor's rows, two columns wider
  KEEP = dict(wall='wRrwwwUww',
              floor=['.........',
                     'A..Nnn..S',
                     '.........',
                     '.........',
                     '.........'],
              door=4)
  KEEP_WALL = {'w': ('okayama-keep-in-wall_0_0', 1), 'R': ('okayama-keep-in-wall-rack_0_0', 2)}
  KEEP_STANDS = {'A': ('okayama-keep-in-armour_0_0', 1), 'S': ('okayama-keep-in-shachi_0_0', 1),
                 'N': ('okayama-keep-in-palanquin_0_0', 3)}
  UW, UH = 8, 3                           # the lookout up its stair
  KEEP_TOP = dict(floor=['........', '........', '........'], stair=5, panes=4)
  ```
- After `build_zuihoden`, `build_okayama_keep(name, host, front, family, key)` ->
  `(room, arrive, {f'{key}Up': lookout})`:
  - `low = Interior(KW, KH, oy=SY, w=ROOM_W, h=ROOM_H)`, `high = Interior(UW, UH, oy=SY, w=ROOM_W, h=ROOM_H)`
    (centred: `ox` 5 and 6); `stair = KEEP['wall'].index('U')`, `hatch = KEEP_TOP['stair']`, `up = f'{key}Up'`;
    `ground = lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0"`.
  - Assert the layouts fit; `stair != KEEP['door']`; column `stair` of every row of `KEEP['floor']`,
    `KEEP['floor'][KH - 1][KEEP['door']]` and `KEEP_TOP['floor'][UH - 2][hatch]` are `.`;
    `low.cell(stair, 0)[0] == high.cell(hatch, 0)[0]` (one stairwell, one column).
  - Hall: `low.floor(ground)`; `low.back_wall([(c, *KEEP_WALL[ch]) for c, ch in enumerate(KEEP['wall']) if ch in KEEP_WALL], 2, view=True)`;
    `low.prop('okayama-keep-in-stair-up_0_0', stair, -2, 1, 1)` and `low.view.add(low.cell(stair, -2))`; each
    `KEEP_STANDS` character `low.stand(key, c, r, w)`. **The street doorway first** (`transporters[0]` is the
    mat): `(arrive,) = low.doorway(KEEP['door'], host, front, n=1, mat=ground)`,
    `low.put('Over Floor', KEEP['door'], KH, 'lobby-mat_0_0')`; then
    `(below,) = low.doorway(stair, up, [high.cell(hatch, UH - 1)], n=1, fy=-1, inward=1)` (no mat: the stair
    sprite fills the cell, as the lobby's lift does).
  - Lookout: `high.floor(ground)`;
    `high.back_wall([(n * 2, f'okayama-keep-in-window-{n + 1}_0_0', 2) for n in range(KEEP_TOP['panes'])], 2, view=True)`;
    `(above,) = high.doorway(hatch, key, [below], n=1, mat=ground)`;
    `high.put('Over Floor', hatch, UH, 'okayama-keep-in-stair-down_0_0')`; assert
    `above == high.cell(hatch, UH - 1)`.
  - `room = low.room(name, shopEnabled=False)`;
    `check_interior(name, low, flavour=('okayama-keep-in-wall-rack',), wide=('okayama-keep-in-wall-rack',))`
    (the three standing pieces are held by `play.js lint`'s `flavour-no-front`, as Zuihoden's armour is);
    `lookout = high.room(interiors.named(rg._cfg, 'Lookout', host), shopEnabled=False, daylight=True)`;
    `check_interior(lookout['name'], high, flavour=('okayama-keep-in-window',), wide=('okayama-keep-in-window',))`.
- `SHOP_BUILDERS` (L943): add `'okayama-keep': build_okayama_keep`.
- `SHOP_TYPES` (after L497): `'okayama-keep': ('Castle', 'okayama-keep', None),   # two rooms of its own (KEEP, KEEP_TOP); sells nothing (#521)`.
- **`apply()`** (L1111), the shop branch, **only if master lacks it** (see Approach):
  - every `SHOP_BUILDERS` builder and `build_shop` takes a fifth parameter `key=None` (unused by the others);
    the call becomes `interior, arrive, *above = build(h['name'], host, h['front'], h['family'], h['key'])`;
  - `if len(h['all_doors']) > 1: interior[marker]['doors'] = [list(d) for d in h['doors']]` (existing rooms
    stay byte for byte: no other shop front has a pair);
  - for each `(up_key, room)` of `above[0]` when given: `room[marker] = {'host': host, 'of': h['key'], 'type': <the same type>}`
    (no `door`: nobody's kept door, as a Devhouse's upper floors), `cfg['rooms'][up_key] = room`, `up_key`
    appended to `built` after `h['key']` (so it is not dropped as stale and is printed), and a
    `built    <up_key> "<name>" - up from <key>` line.
- Module docstring: Okayama's keep in the list of fronts of "A THIRD KIND, THE SHOP", a sentence on `KEEP` and
  `KEEP_TOP`, and (if added here) that a builder is handed the room's key and may return the rooms up from it.

### `tools/generate_house_art.py`

A new section after Zuihoden's, before `SPRITES` (L4091), headed
`# ---- inside Okayama Castle's keep (issue #521; tools/generate_houses.py KEEP, KEEP_TOP) ----`. Zuihoden's
rules apply and the test holds them: `hl.*`, `f`, `dot`, `lit`, the ramps `CR RD OR GD GN BL ST NT` and `TIMBER`
only; no `f3d890` (gold is `GD[0..2]`, glints `CR[3]`); alpha 0 or 255; `hl.outline(im)` on the three
free-standing pieces; the eight that fill their cells have none; no colour over half a sprite. Black boards are
the keep's own outside: `ST[0]` and `NT[2]` in alternate rows with an `ST[1]` lip every fourth.

One helper, `keep_courses(im)`, draws what the wall, the rack and the stair share so they join: a beam (rows
0-3, `TIMBER[1]`, `TIMBER[2]` x2, `TIMBER[0]`), a band of white plaster (rows 4-19, `CR[3]`, row 4 `CR[2]`, the
last row `CR[2]`), black boards to row 57, a skirting (rows 58-63, `TIMBER[2]`, `TIMBER[1]`, foot `TIMBER[0]`),
and a 4px post of `TIMBER[2]` / `TIMBER[3]` on x 0..3 of every 32.

| key (`okayama-keep-in-..._0_0`) | cells | what (keep the composition; tune the pixels) | colours |
|---|---|---|---|
| `wall` | 1x2 | `keep_courses`. Fills, tiles sideways | 6-16 |
| `wall-rack` | 2x2 | `keep_courses`, and on the boards two timber rails (y 26, 46) holding three upright spears (shaft `TIMBER[4]`, blade `ST[4]` / `ST[5]`, a red tassel) and two matchlocks slanted across (stock `TIMBER[2]`, barrel `ST[2]`, brass `GD[1]`). Fills | 8-24 |
| `stair-up` | 1x2 | `keep_courses`, then over rows 20..63 a dark opening (`NT[1]`, `NT[2]`) between posts (x 0..3, 28..31) with a steep timber stair seen from in front: treads every five rows from y 63 up to y 26, each a `TIMBER[5]` lip over `TIMBER[4]` and a `TIMBER[2]` riser, the upper ones darker (`TIMBER[3]`, then `[1]`) into the dark. Fills | 6-16 |
| `stair-down` | 1x1 | the hatch in the floor from above: a timber frame (`TIMBER[2]`, lit `TIMBER[4]` on its north and west), in it treads going down to the south, lightest at the top (`TIMBER[4]`) to `TIMBER[1]` and `NT[2]` at the bottom. Fills | 5-16 |
| `armour` | 1x2 | a suit of armour seated on its box: gold horns (kuwagata) on a ribbed black helmet, a dark mask, a cuirass and skirt laced in dark blue (`BL[1]`, `BL[0]`), shoulder guards, on a plain timber box (`TIMBER[2..4]`) with iron corners. Not Zuihoden's drawing: no crescent, no crest | 8-16 |
| `shachi` | 1x2 | a gilded roof fish on a stone plinth: the plinth in the foot cell (x 6..25, y 40..61, `ST[4]` top, `ST[3]` front, a label card); the fish head down on it, body arched, tail fin spread at the top (y 6..12): `GD[2]` lit, `GD[1]`, shade `GD[0]`, scales as dots, one `CR[3]` glint | 6-16 |
| `palanquin` | 3x2 | a lord's palanquin on a low timber dais (x 2..93, y 50..61): the long black carrying pole across the top (y 12..15, gilt caps), the cabin hung under its middle (x 26..69, y 16..50): black lacquer in two tones with a sheen, a low curved roof edged in gold, gilt corner fittings, a gold roundel, its sliding door half open on a red cushion, a bamboo blind in the window | 10-24 |
| `window-1` .. `-4` | 2x2 each | one view, `keep_view()`, drawn once 256x64 and cut in four (`keep_window(n)` returns the builder). Over each pane the beam (rows 0-3), a timber sill over black boards (rows 54-63) and half a post at each side (x 0..2, 61..63). The view, rows 4..53, looking south, so **east is on the left**: sky (`BL[5]`, a band of `BL[4]`, one flat cloud); the far wood in autumn (rows 14-19: `GN[1]`, `GN[2]`, clumps of `RD[1]`, `OR[2]`); Korakuen's lawn (rows 20-43, `GN[3]` with patches of `GN[4]`, neither over half); the river along the bottom (rows 44-53, `BL[2]` with `BL[3]` glints, the bank's white stones on row 44). Pane 1: the Tsukimi bridge crossing the river (`ST[3]`, `ST[4]`) and the river's bend running away south. Panes 2-3: the cranked gravel path (`CR[1]`, `CR[2]`) from the bridge, two cranes (white marks, a red dot), maples. Panes 3-4: the garden's pond (`BL[2]`, a pale rim) far off. Pane 4: Yuishinzan, a bell of `GN[4]` / `GN[2]` with a pale path up it. No glass, no glare. Fills | 8-24 |

Add the eleven to `SPRITES` after Zuihoden's rows (label = key without `_0_0`) and a paragraph to the
docstring's list. Look at them beside what they join before building the rooms:
`python3 tools/house_look.py --sheet /work/media/521-sprites.png --scale 3 assets/sprites/okayama-keep_0_0.png assets/sprites/okayama-bridge_0_0.png assets/sprites/okayama-landing*.png assets/sprites/okayama-keep-in-*.png assets/sprites/izakaya-in-floor-a_0_0.png`.

### `src/utils/Interactions.js`

After Zuihoden's three flavour rules (L116), under a comment (Okayama Castle's keep, issue #521;
`tools/generate_houses.py` KEEP, KEEP_TOP; nothing is sold):

```js
{ kind: 'keep-palanquin', group: 'flavour', pattern: /^okayama-keep-in-palanquin/, footprint: true, say: "a lord's palanquin, black lacquer and gold. four bearers, one passenger, no legroom" },
{ kind: 'keep-armour', group: 'flavour', pattern: /^okayama-keep-in-armour/, footprint: true, say: 'a suit of armour on its box, laced in dark blue. it has outlasted everyone who wore it' },
{ kind: 'keep-shachi', group: 'flavour', pattern: /^okayama-keep-in-shachi/, footprint: true, say: 'a gilded roof fish, tail in the air. gold on a black keep: they called it the golden crow' },
{ kind: 'keep-rack', group: 'flavour', pattern: /^okayama-keep-in-wall-rack/, footprint: true, say: 'spears and matchlocks, tagged and dusted. the order to take them down never came' },
{ kind: 'keep-view', group: 'flavour', pattern: /^okayama-keep-in-window/, footprint: true, say: 'korakuen across the river: the lawn, the pond, the little hill. laid out to be seen from here' },
```

No other `src/` change.

### Map data (rooms touched: `Okayama`, new `ShopOkayama_17_18`, `ShopOkayama_17_18Up`; say so in the summary)

```bash
python3 tools/generate_kansai_art.py
python3 tools/generate_house_art.py
python3 tools/make_prefabs.py
python3 tools/generate_okayama.py
python3 tools/generate_houses.py --shops Okayama     # prints: built    <KEY> "Castle · Okayama" - okayama-keep, door (17, 18), ... and its Up room
python3 tools/config_to_tiled.py Okayama <KEY> <KEY>Up
python3 tools/make_worldmap.py --pil
node tools/play.js lint Okayama <KEY> <KEY>Up KansaiCity
node tools/play.js render Okayama /work/media/521-okayama.png; node tools/play.js render <KEY> /work/media/521-castle.png; node tools/play.js render <KEY>Up /work/media/521-lookout.png
```

Expect in `git diff --stat`: `config.json`; 13 new PNGs and 2 changed (`okayama-keep`, `okayama-bridge`);
`tiled/prefabs/okayama-landing.tmj` new; `tiled/okayama.tmj`; two new `tiled/shopokayama_17_18*.tmj`;
`assets/map`. In `config.json`: 13 keys appended to `tilePalette`, 13 entries each in `spriteMetadata` (the two
landing sprites with `depthBias: -200`) and `tileNames`; the two rooms; in `Okayama` only: the two landing
sprites on `Non-Collidables` at `17,19` and `17,20`, the `Water` tiles of `17,20` and `18,20` gone, colliders
gone from `17,18`, `18,18` and `17..21,19`, two hidden transporters appended (17,18 and 18,18 -> the hall at
9,9). The five seams, the NPCs, every other room and `devhouse.world` are unchanged: if not, stop and find out
why. If an art tool leaves other PNGs modified with the same pixels, restore them with `git checkout`.
Okayama cells to name in the summary: (17,18), (18,18), (17..21,19), (17,20), (18,20); redrawn in place, the
keep (its base under the door) and the bridge (its north-west rail).

### Tests

**New `tools/tests/okayama-keep.test.js`**, on `zuihoden.test.js`'s pattern. The hall is the one room with
`r.shop && r.shop.host === 'Okayama' && r.shop.door`: `[KEY, hall]`; the lookout the one whose `shop.of === KEY`.

1. `okayama keep: its pair of doors, up steps from a landing on the river (#521)`: `roomgen.py` includes
   `'okayama-keep_0_0': [(3, 6), (4, 6)]`; `shopfronts.py` includes `'okayama-keep': dict(interior='okayama-keep'),`;
   `generate_houses.py` matches `/SHOP_BUILDERS = \{[^}]*'okayama-keep': build_okayama_keep/`. In `Okayama`:
   `okayama-landing_0_0` on `Non-Collidables` at `17,19` and `okayama-landing-steps_0_0` at `17,20`, both
   `depthBias` -200; no collider on `17,18`, `18,18` or `17..21,19`; `17..21,19` still carry
   `pond-autotile_edge-n` on `Water`; `17,20` and `18,20` are solid with no `Water` tile; `16,19`, `19..21,20`
   and every other cell of the keep's footprint solid; a hidden transporter on `17,18` and on `18,18`, both
   into `KEY` at 9,9. Markers, exactly: hall
   `{ host: 'Okayama', door: [17, 18], doors: [[17, 18], [18, 18]], type: 'okayama-keep' }`, lookout
   `{ host: 'Okayama', of: KEY, type: 'okayama-keep' }`, and its key is `KEY + 'Up'`. `Interactions.find` on
   Okayama (17,20) and (18,20) is null and on (19,20) is kind `pond`.
2. `okayama keep: a display floor - the palanquin, the armour, the roof fish, the rack, the stair (#521)`: name
   `Castle · Okayama`; `interior`, `shopEnabled === false`, no `shopMenu`, no `daylight`, `npcs` empty; boundary
   `[[5,3],[14,3],[14,10],[10,10],[10,11],[9,11],[9,10],[5,10]]`; transporters, in order,
   `[[9, 10, 'Okayama', 17, 19, true], [11, 4, KEY + 'Up', 11, 7, true]]`. Collidables, exactly: wall on `5,3`,
   `8,3`, `9,3`, `10,3`, `12,3`, `13,3`; rack `6,3`; stair-up `11,3`; armour `5,5`; shachi `13,5`; palanquin
   `8,5`. Over Floor `[['9,10', 'lobby-mat_0_0']]`; Other and Tops empty. Floor: `izakaya-in-floor-` +
   `'ab'[(x - 5 + y - 5) % 2]` + `_0_0` on x 5..13, y 5..9 and on `9,10` (as `ground(4, 5)`), the void
   elsewhere. Colliders, exactly: x 5..13 on rows 3 and 4 but `11,4`; `5,6`, `8,6`, `9,6`, `10,6`, `13,6` (22).
3. `okayama keep: the lookout is four windows over Korakuen (#521)`: name `Lookout · Okayama`,
   `daylight === true`, `shopEnabled === false`; boundary `[[6,3],[14,3],[14,8],[12,8],[12,9],[11,9],[11,8],[6,8]]`;
   transporters `[[11, 8, KEY, 11, 5, true]]`; Collidables exactly `window-1..4` on `6,3`, `8,3`, `10,3`,
   `12,3`; Over Floor `[['11,8', 'okayama-keep-in-stair-down_0_0']]`; the boards
   (`'ab'[(x - 6 + y - 5) % 2]`) on x 6..13, y 5..7 and `11,8`;
   colliders exactly x 6..13 on rows 3-4. Every tile of both rooms is the void, an `izakaya-in-floor-`,
   `lobby-mat_0_0` or an `okayama-keep-in-` sprite; no `okayama-keep-in-` sprite is in any other room; neither
   room carries `deck`.
4. `okayama keep: walked from the court, up the stair and back; a held key never rides back and casts no line (#521)`
   (`worldWith(false)`, as `zuihoden.test.js` test 3): `world.enter('Okayama', 22, 18)`; `step('s')`, four
   `step('w')` reach 18,19; `step('n')` is transported into `KEY` at 9,9; two `step('n')` reach 9,7 and the
   next does not move, its interaction `keep-palanquin`. From `enter(KEY, 11, 5)`: `step('n')` is transported
   to the lookout at 11,7; two more reach 11,5; the next does not move and is `keep-view`. Back at 11,7,
   `step('s')` is transported to `KEY` at 11,5 and four more `step('s')` reach 11,9 with no `transported`.
   From `enter(KEY, 9, 9)`, `step('s')` lands on Okayama 17,19 and a further `step('s')` does not move and has
   no interaction. From `enter(KEY, 6, 6)` west is `keep-armour`; from 12,6 east is `keep-shachi`; from 6,5
   north is `keep-rack`. `world.lint(key)` is clean for both rooms.
5. `okayama keep: five things say a line, nothing is a till or the job (#521)`: `Interactions.match` gives the
   five kinds above (group `flavour`, `footprint`, `say` lower case, 1..100 characters) for `palanquin`,
   `armour`, `shachi`, `wall-rack`, `window-1..4`; null for `wall`, `stair-up`, `stair-down`; nothing in either
   room is of group `shop` or `career`.
6. `okayama keep: its eleven sprites are drawn in the house look's colours (#521)`: Zuihoden's art test with
   `SPRITES = { wall: [1, 2, 6, 16], 'wall-rack': [2, 2, 8, 24], 'stair-up': [1, 2, 6, 16], 'stair-down': [1, 1, 5, 16], armour: [1, 2, 8, 16], shachi: [1, 2, 6, 16], palanquin: [3, 2, 10, 24], 'window-1': [2, 2, 8, 24], ... 'window-4': [2, 2, 8, 24] }`;
   `FILLED` is all but `armour`, `shachi`, `palanquin`; the `spriteMetadata` keys starting `okayama-keep-in-`
   are exactly the eleven; `wall`, `wall-rack` and `stair-up` are the same in half-size rows 0..19 of their
   first 32 columns (they join); the four panes differ from each other.

**`tools/tests/kansai.test.js`** (Okayama's three tests, L473-680), each changed strictly:
- the keep test: every cell of the footprint is unwalkable **but (17,18) and (18,18)**, which carry the two
  doors; the rest as it is (the `Water` row under the keep still passes).
- the river test: `river.length` is `33 * 3 + 4 * 18 - 2` (the boat steps); the open cells are
  `17,19 18,19 19,19 20,19 21,19 22,19 22,20 22,21 23,19 23,20 23,21`, and `17..21,20` are solid (the quay
  crosses nothing: the bridge is still the only way over); message updated.
- the plaza test (L666): Okayama has five seams into Himeji and two hidden doors into a room whose `shop.host`
  is `Okayama`, nothing else; add `okayama-landing` and `okayama-landing-steps` to the list of its own sprites.

**`tools/tests/kansai-art.test.js`**: `ALL` gains `'okayama-landing_0_0': [5, 1]` and
`'okayama-landing-steps_0_0': [2, 1]`, `FLAT` both; "25" becomes "27" in the header and the test names, with
#521 named. Add to the gateway / deck test: the keep's steps are drawn (half-size (120..135, 197) is `fafcfd`,
(128, 199) is not `0a1627`) and the bridge's north-west corner is deck (half-size (0..4, 10) opaque; (3, 50) is
`575f79`, the girder).

**`tools/tests/shopfronts.test.js`**: in "the committed world passes", add `out["keep"] = doors["okayama-keep_0_0"]`
and assert `[[3, 6], [4, 6]]` (a landmark's pair of doors comes from `SHOP_DOORS`). The survey test passes once
the docs row is gone.

**`tools/tests/interior-keys.test.js`**, only if the `of` marker is added here: a room whose marker has `of`
and no `door` is `c.rooms[m.of]`'s upper room: assert `key === m.of + 'Up'` and the same `host`, and `continue`.

If the full run shows another test that counts Okayama's doors, sprites or rooms, update the count, not what
it asserts.

### Docs

- `docs/landmarks-and-towns.md`: delete the `okayama-keep` row of "Sealed landmarks" (L192) and correct the
  sentence under the table ("the two flagged"); add Okayama Castle (#521) to "Already open". The Okayama bullet
  (L585-612): the river is solid but for the bridge and the quay; the keep's door, the steps in its base, the
  landing (`okayama-landing` 5x1 at (17,19), `okayama-landing-steps` 2x1 at (17,20), flat, why the steps carry
  no water) and the bridge's opened rail, in place of "the keep is scenery" and "No terrace, wall or steps".
  L789 ("no door"): but the keep's, since #521. Build order (L719-726): `generate_houses.py --shops Okayama`
  after `generate_okayama.py`, the two rooms in the `config_to_tiled.py` and lint lists. "Shop floors": an
  "And to Okayama (#521)" sentence after Sendai's (L1448); in "A room of its own" (L1550) the builder, the two
  plans, the eleven sprites, the five lines, the stair and its held-key rule, and (if added here) the builder's
  fifth argument, its optional third return value and the `doors` / `of` marker fields ("It sells", L1588).
- `docs/generators-and-checks.md`: L567 and L577, "25" becomes 27, naming the landing's two and #521; after
  Zuihoden's paragraph (L599) one on the eleven `okayama-keep-in-*` sprites, held by `okayama-keep.test.js`;
  "Shopfronts", the builder's signature, if changed here.

## Data and interfaces

- `config.json`: `tilePalette` +13 (appended), `spriteMetadata` +13 (`anchorX = 32 / width`,
  `anchorY = 32 / height`; the two landing sprites `depthBias: -200`), `tileNames` +13.
- Rooms: `ShopOkayama_17_18` (`name: 'Castle · Okayama'`, `interior`, `shopEnabled: false`,
  `shop: { host: 'Okayama', door: [17, 18], doors: [[17, 18], [18, 18]], type: 'okayama-keep' }`) and
  `ShopOkayama_17_18Up` (`name: 'Lookout · Okayama'`, `daylight: true`,
  `shop: { host: 'Okayama', of: 'ShopOkayama_17_18', type: 'okayama-keep' }`). No room is renamed.
- `rooms.Okayama`: two hidden transporters, seven colliders fewer, two `Water` tiles fewer, two sprites.
- A `shop` marker may carry `doors` (a pair) or `of` (a room up from a front's room, no `door`); a
  `SHOP_BUILDERS` builder is called `(name, host, front, family, key)` and returns `(room, arrive)` or
  `(room, arrive, {key: room})` (#516's, added here only if it has not landed).
- `roomgen.SHOP_DOORS`, `SHOP_TYPES`, `SHOP_BUILDERS` +1 each; `FRONTS`: one row from `shut` to `interior`;
  one prefab; `Interactions`: five `flavour` rules. No save field, key binding, overlay or `Shop.VENUES` row.

## Tests

While working: `node tools/test_game.js okayama kansai shopfronts interior-keys`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py     # generate_okayama and generate_houses must be no-ops: both doors kept
python3 tools/sync_cities.py --check
python3 tools/shopfronts.py           # Okayama  okayama-keep  door (17, 18)  open -> <KEY> (okayama-keep); 0 problem(s)
python3 tools/check_distinct.py       # Kansai must not get worse (two more sprites of its own)
node tools/browser/regress.js         # nothing in it enters these rooms; run it unchanged
```

`node tools/play.js reach Okayama` lists `17,19`..`21,19` and the two door cells;
`node tools/play.js wanderers Okayama` still prints nobody (Stroller's box stops at row 22).
In `play.js`: `goto Okayama 18 19`, `move n` (in, at 9,9), `goto` 11 5 and `move n` (up), `move n 3` (the
window's line), back down and out; `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), with real keys at desktop size, then
`?touch=1` at 667x375 and 375x667 with touches: from the plaza walk across the court, onto the bridge's first
cell and west along the quay with the key held (the player is drawn on the quay, not under it, and the keep
does not hide them); stop under the door and look that the steps, the door and the quay read as one way in; go
in by each of the two door cells; bump the palanquin, the armour (from the east and from below), the roof fish
and the rack; walk behind the armour's helmet and the palanquin's pole; up the stair with the key held (it
stops at the window and says the line); down with the key held; out with the key held: **no fishing line is
cast and no toast shows**; then, on the quay at (20,19), face south and press into the river: the rod's toast
or a cast, as on any bank. Once more at `?tod=night` (the lookout dims with the street, the hall does not).
Screenshots to `/work/media/`: the approach from the court, the door from the quay, the hall and the lookout,
each at desktop and both phone sizes, and the lookout at night. `node tools/browser/serve.js stop` before
finishing.

## Risks and open questions

- **#516 / #502 and `apply()`**: whichever of the three lands last must take the builder signature and marker
  fields that are on master. `interior-keys.test.js` (#487) fails on an `...Up` room with no `door` until it
  is told about `of`; if #516 landed that differently, follow it.
- **The other Kansai landmark tickets (#519, #520, #522, #523) edit the same files**: `generate_kansai_art.py`,
  the "25" of `kansai-art.test.js`, `kansai.test.js`, the `SHOP_*` tables, the survey table. After a merge,
  re-run the map commands instead of merging `config.json`, `tiled/` or `assets/map` by hand (palette indices
  are appended in landing order), and recount the art test's number. #520 and #523 are keeps too and may draw
  their own armour and stair: nothing here is shared with them on purpose (no common key to collide on).
- **Two redraws of standing art** (the keep's base, the bridge's rail) go beyond "a landing" in pixels, not in
  cells. If the owner wants the bridge untouched, drop that edit: the quay still works, entered over the rail.
- **Water painted in a sprite.** The steps sprite's lower half is `425faa` so the river is not pinched to one
  row; it joins only while `pond-autotile_center` stays flat `425faa`. Check the join by day and at night.
- **The river loses two fishing cells** ((17,20), (18,20)) and gains a quay to fish from. If the owner would
  rather keep every water cell, the alternative is to leave them water and accept a cast or a toast on every
  exit with a key held.
- **The art is specified, not drawn.** Likeliest failures: the half rule on the boards (keep the two tones in
  alternate rows), on a pane's lawn and on the steps' water; the palanquin reading as one object at 96px; the
  view reading as a garden. Tune on the contact sheet before building rooms.
- **The camera's look-up** (`game.lookUp`, the keep is a landmark) acts on the quay, one row under the keep:
  check on the landscape phone that the player and the door stay on screen there.
- **Portrait phone after a door**: #509 (if still open) shrinks the game to a band after a key press there;
  an upright-phone screenshot inside the rooms would show that bug, not this change. Say so if it does.
