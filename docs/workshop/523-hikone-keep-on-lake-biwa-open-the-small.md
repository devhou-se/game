# 523: Hikone's keep opens through a gate in its base into a small hall and a lookout over the lake

Part 5 of 5 of #501. All paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as
`gamev2: ... (#523)`.

**Written against `origin/master` at `55b99643`**; the branch was fast-forwarded to it (it stood 50 commits
behind, before #487's door-cell keys and the two-room builder of #516). First thing:
`git merge-base --is-ancestor origin/master HEAD || git merge origin/master` (local, no push). Line numbers are
that commit's and are hints: find each place by the name given.

Read from the code. Run for facts only: `play.js render LakeBiwa`, `play.js wanderers LakeBiwa`, and three
in-memory Python checks with the new `SHOP_DOORS` row and the two doors opened (nothing written): the front is
found, not skipped, key `ShopLakeBiwa_35_11`, name `Hikone keep · Lake Biwa`, both doors pass;
`blog_to_npc.wanders_in_way` at (34,12) turns from true to false; a second `--rehome` of Dylan's 4 Nov post
leaves him on (34,12). Nothing was built. Pictures: `/work/media/523-before-keep-and-apron.png` (the keep
today) and `/work/media/523-plan-door-cells.png` (red: the door cells; yellow: the gate to draw; blue: the
cells in front; green: the blog spot (34,12)).

## Context

`biwa-hikone-keep` (6x6, stamped at LakeBiwa (33,6) by `tools/generate_lakebiwa.py`) is solid over all 36
cells, has no door drawn and is `shut=LANDMARK` in `tools/shopfronts.py`. Its bottom row, row 11, is the foot
of the stone base; the paved apron (34..37, 12) lies under it, at the head of the one flight of steps
(35..36, 13..17). Since #436/#498 a landmark opens like any front.

Outcome: a timber gate is drawn in the base. Walk into either of its cells, (35,11) or (36,11), and you are in
`Hikone keep · Lake Biwa`: bare boards, white plaster between posts, one great bent beam, the Ii clan's red
armour under it, their banner, a gun port and a steep stair. The stair goes up to `Lookout · Lake Biwa`: three
bell-shaped windows over the lake. Nothing is sold.

## Approach

- **The shopfront mechanism as it is on master**, as Toyama's port tower (#516) uses it: a `roomgen.SHOP_DOORS`
  row (a pair), a `SHOP_TYPES` row, the `FRONTS` row from `shut` to `interior='hikone-keep'`, a builder in
  `SHOP_BUILDERS` that returns the hall and the room up from it, then `generate_houses.py --shops LakeBiwa`.
  `apply()` already hands a builder its key, writes `doors` for a pair and marks the upper room
  `{host, of, type}`: no generator plumbing changes. `generate_lakebiwa.py` changes in comments only: its stamp
  seals the keep and `roomgen.save_config` (`keep_house_doors`) reopens both doors on every rebuild.
- **Keys** (#487 is on master, so nothing depends on door order and no room is renamed): `ShopLakeBiwa_35_11`
  and, as the port tower names its own, `LookoutLakeBiwa_35_11` (`'Lookout' + key[len(rg.SHOP_PREFIX):]`;
  `interior-keys.test.js` needs no change). Tests find the rooms by marker.
- **Names**: `Hikone keep · Lake Biwa` and `Lookout · Lake Biwa`. `Castle · Lake Biwa` would name the wrong
  thing; `Hikone keep` is 11 characters, so it joins no list in `hud-phone-layout.test.js`.
- **Small, and not the other keeps**: the hall is the shop floor's 7x5 shell (Okayama's and Himeji's are 9x5)
  on pale bare boards (`home-wood-floor_0_0`; theirs are the dark Izakaya boards), the lookout 6x3 with three
  bell windows, the three the top tier shows outside. The armour is all red with two tall gold horns. No
  sprite, constant or test is shared with #520 / #521.
- **The stair is the port tower's lift, one cell wide**: a wall piece whose top cell is solid and whose lower
  cell is walked into going north; the way down is a hatch in the lookout's front edge, walked onto going
  south. Both ends are on room column 11, the street door on column 9, so a held key
  (`generate_devhouses.py`, "THE HELD-KEY RULE") never lands on another exit: from the street you stop at the
  armour, up the stair you stop at the window, down it you walk the hall's free column, out of the door you
  walk on down the steps.
- **Art in `tools/generate_lakebiwa_art.py`**, the town's own tool, as Toyama's tower interior is in
  `generate_hokuriku_art.py`: the gate drawn into `hikone_keep()` and ten `biwa-keep-in-*` sprites.
  `lakebiwa-art.test.js` then holds them to the sheets' colours with no new rule, and the file is no other
  ticket's. (Not `biwa-hikone-keep-in-*`: the outdoor keep's bump rule is `/^biwa-hikone-keep/`.)
- **A wanderer stops being in the way.** Dylan's stand on 4 Nov, (34,12), is on `tools/wanderers_known.json`
  ("shuts the way through 35,12 36,12"). With doors on (35,11) and (36,11) those two cells are doorways, which
  nobody wanders onto, so he keeps to his cell and the finding goes: its line is taken out (the test fails on
  a stale line). The blog spot stays where it is: (34,12) is neither a door nor in front of one.

The rooms (both 20x15; floor rows from room row 5, as a shop floor's):

```
Hikone keep: 7x5, floor (0,0) = room (6,5), floor home-wood-floor
wall   L w B b b U w      two rows, inside the boundary. w plaster bay   L the same with a gun port
       | | | | | ^ |      Bbb the bent beam (3x2)   U the stair (1x2): top cell solid, lower cell, room (11,4), walked into
  0    . N . A . . .      N the banner, A the armour: 1x2, foot here against the wall, top over the wall's lower row
  1    . . . . . . .
  2    . . . . . . .
  3    . . . . . . .
  4    . . . . . . .
             ^ lobby-mat on room (9,10); you arrive on (9,9); straight up, three cells on, is the armour

Lookout: 6x3, floor (0,0) = room (7,5), the same boards, `daylight`
wall   1 1 2 2 3 3        two rows, inside the boundary: biwa-keep-in-window-1..3, 2x2 each
  0    . . . . . .
  1    . . . . . .
  2    . . . . . .
               ^          biwa-keep-in-stair-down (1x1, Over Floor) on room (11,8): the way down
```

Stair wiring: hall (11,4) -> lookout (11,7); lookout (11,8) -> hall (11,5).

## Changes

### `tools/generate_lakebiwa_art.py`

Its rules stay: sheet colours only, rectangles and pixels, alpha 0 or 255, half size (32px a cell) and doubled,
light from the upper left, `hl.outline` on free-standing pieces only. Add beside `T`:
`TIMBER = [hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split()]` (the Izakaya's timber, the
six `generate_house_art.py` uses; all six are sheet colours: checked). Coordinates below are half-size; keep
the compositions and tune pixels on the contact sheet (`--preview`).

- **The gate, in `hikone_keep()`** after `stone_base(...)`, under a comment (issue #523: the door
  `roomgen.SHOP_DOORS` opens, cells +(2,5) and +(3,5), x 64..127 of row y 160..191). With `cx = 96`: a lintel
  x 73..118, y 162..166 (`TIMBER[2]`, row 162 `TIMBER[4]`, row 166 `TIMBER[0]`); a post each side, x 75..77
  and 114..116, y 167..190 (`TIMBER[3]`, west column `TIMBER[4]`, east `TIMBER[1]`); the opening x 78..113,
  y 167..190 in `night` 2, row 167 `night` 0; a leaf folded back inside each post (x 78..82 and 109..113,
  y 168..190: `TIMBER[1]`, a `TIMBER[2]` stile, a `steel` 3 stud every 6 rows); a stone sill on row 190 between
  the leaves (`steel` 5). Each door cell shows 18px of opening. Nothing else of the keep changes.
- **`keep_courses(im)`**, what the four wall pieces share so they join (any width, 64 rows): the head beam
  (row 0 `TIMBER[4]`, rows 1-3 `TIMBER[3]`, rows 4-5 `TIMBER[1]`); white plaster rows 6-43 (`cream` 3, row 6
  `cream` 2); a tie rail rows 44-46 (`TIMBER[4]`, `[3]`, `[1]`); plaster in shade rows 47-57 (`cream` 2); a
  skirting rows 58-63 (`TIMBER[3]`, row 58 `TIMBER[4]`, row 63 `TIMBER[0]`); last, a post on x 0..3 of every
  32 over rows 6-57 (`TIMBER[3]`, x 0 `TIMBER[4]`, x 3 `TIMBER[1]`).

| key (`biwa-keep-in-..._0_0`) | cells | what |
|---|---|---|
| `wall` | 1x2 | `keep_courses`. Fills, tiles sideways |
| `wall-loophole` | 1x2 | `keep_courses`, and in the white band a square gun port, x 12..21, y 22..31: a `TIMBER[2]` frame lit `TIMBER[4]` on its top and west, a `night` 2 recess, a 4x4 plaster plug (`cream` 1) at its back. Fills |
| `wall-beam` | 3x2 | `keep_courses` 96 wide, then one pine trunk left in its own curve, in front of the white band from the west post to the east edge: 8px thick, its centre line through (4,36) (20,27) (36,20) (48,18) (62,21) (78,29) (95,34), straight between them; top row `TIMBER[5]`, then `TIMBER[4]`, body `TIMBER[3]` over `TIMBER[2]`, under edge `TIMBER[0]`, a `cream` 2 shadow two rows below it; two knots (`TIMBER[1]`, 2x2), adze ticks (`TIMBER[4]`) every 9px; two 3px struts (`TIMBER[3]`) from its back up to the head beam at x 30 and x 64. Fills |
| `stair-up` | 1x2 | `keep_courses`, then a dark opening x 4..27, y 14..63 (`night` 1 at the top, `night` 2) with a steep stair seen from in front: nine treads every 5 rows from y 63 up to y 23, each a `TIMBER[5]` lip over two rows of `TIMBER[4]` and a `TIMBER[2]` riser, a pixel narrower each side per tread, the top three darker (`TIMBER[3]`, `[1]`); a rope rail of `cream` 1 dots up its east side. Fills |
| `stair-down` | 1x1 | the hatch from above: a 3px timber frame (`TIMBER[2]`, its north and west inner edge `TIMBER[4]`), in it five treads going down to the south, `TIMBER[4]` at the top to `TIMBER[1]` and `night` 2 at the bottom. Fills |
| `armour` | 1x2 | the Ii clan's red armour seated on its box, outlined. The box x 5..26, y 44..61: red lacquer (`red` 1, top edge `red` 2, east column and foot `red` 0), gold corner fittings, a gold well-curb (井: verticals at x 13 and 18, horizontals at y 51 and 54, `gold` 2). On it, y 22..43: a cuirass and skirt of red lames (`red` 2 and `red` 1 in alternate rows, a `red` 3 sheen column), shoulder guards laced `gold` 1; a dark mask (`night` 3) y 20..25; a ribbed red helmet bowl y 14..20, its peak `gold` 2; and the two horns that make it Hikone's: flat gold blades 3px wide from the helmet's sides (x 8..10, x 21..23, y 18) up to y 2, leaning out a pixel every 6 rows, `gold` 2 with a `gold` 3 west column and `gold` 1 east. No crescent, no crest disc |
| `banner` | 1x2 | the Ii banner on a stand, outlined: a timber foot (x 10..21, y 56..61), a pole x 15..16 from y 4, a cross-bar y 5..6 over x 6..25, the cloth x 7..24, y 8..46 (`red` 2, fold columns `red` 1 at x 12 and 19, sheen `red` 3 at x 8, hem `red` 0), a gold well-curb in its upper half (x 10..21, y 12..25, strokes 2px, `gold` 2 shaded `gold` 1) |
| `window-1` .. `-3` | 2x2 each | one view, `keep_view()`, drawn once 192x64 and cut in three (`keep_window(n)` returns the builder, as `tower_view` / `tower_window` in `generate_hokuriku_art.py`). Each pane: the head beam on rows 0-3, white plaster, half a post at each side (x 0..1, 62..63), the hall's skirting on rows 58-63, and a bell-shaped opening in a 2px black frame (`night` 2, a `steel` 1 sheen inside its top and west): straight sides x 10..53 from y 22 to a sill at y 50 (a timber sill, rows 51-53, x 8..55), closing above y 22 to a point at x 31..32, y 8 (half widths from y 8 down: 1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 19, 20, 21, 22). Through the three, looking west, **south on the left**: sky (`blue` 4 over `blue` 5, two flat clouds); the Hira range (rows 20-27, `steel` 3, lit faces `steel` 4, 3 to 8px high); the far shore (row 28, `green` 2); the lake (rows 29-43: `blue` 3 for three rows, then `blue` 2 with short `blue` 4 glints); the near shore (rows 44-50: grass `green` 3, the Biwaichi's gravel on rows 45-46 in `cream` 1 with a `cream` 2 edge, pine tops `green` 0 / `green` 1 rising to row 40 at x 4..16, 60..70, 120..130, 176..188). Pane 1: a white lake boat (x 20..31, y 34..36) and its wake. Pane 2: a cyclist on the path at x 96 (two wheel dots, a body, a head). Pane 3: Shirahige's torii standing in the water (x 150..156, y 27..32, `red` 2, a `blue` 5 ripple) and a wooded island (x 170..182, y 26..29). No glass, no glare. Fills |

Add the ten to `SPRITES` after the fingerpost; `LOOK_UP` is unchanged. Docstring: the ten under a heading
"inside the keep (issue #523; tools/generate_houses.py HIKONE, HIKONE_TOP)", the keep's line gains "a timber
gate in the base, its pair of doors", and "colours ... (house_look.RAMPS and the Izakaya's timber)".

### `tools/roomgen.py`

`SHOP_DOORS` (L81): add `'biwa-hikone-keep_0_0': [(2, 5), (3, 5)]`, written exactly so.

### `tools/shopfronts.py`

`'biwa-hikone-keep': dict(interior='hikone-keep'),` under its own comment (`# Lake Biwa: Hikone's keep, a gate
in its stone base (issue #523)`), out of the "no door point in their prefabs" group (L124-128). The ticket says
"remove the row from `FRONTS`": the `shut` row goes, but an opened front needs its `interior` row
(`table_problems`).

### `tools/generate_houses.py`

- Before `KINDS` (L710), with a comment (the two rooms, the legend above, #523, the held-key rule):

  ```python
  HIKONE = dict(wall='LwBbbUw',
                floor=['.N.A...',
                       '.......',
                       '.......',
                       '.......',
                       '.......'],
                door=3)
  HIKONE_WALL = {'w': ('biwa-keep-in-wall_0_0', 1), 'L': ('biwa-keep-in-wall-loophole_0_0', 1),
                 'B': ('biwa-keep-in-wall-beam_0_0', 3)}
  HIKONE_STANDS = {'A': 'biwa-keep-in-armour_0_0', 'N': 'biwa-keep-in-banner_0_0'}
  HIKONE_FLAVOUR = ('biwa-keep-in-wall-beam', 'biwa-keep-in-wall-loophole', 'biwa-keep-in-armour', 'biwa-keep-in-banner')
  HIKONE_TOP = dict(size=(6, 3), hatch=4, panes=3)      # the lookout up its stair
  ```
- After `build_port_tower` (L979), `build_hikone_keep(name, host, front, family, key)` ->
  `(room, arrive, {up: lookout})`, on that function's pattern:
  - `low = Interior(SW, SH, ox=SX, oy=SY, w=ROOM_W, h=ROOM_H)`; `uw, uh = HIKONE_TOP['size']`;
    `high = Interior(uw, uh, oy=SY, w=ROOM_W, h=ROOM_H)` (centred: `ox` 7);
    `up = 'Lookout' + key[len(rg.SHOP_PREFIX):]`; `stair = HIKONE['wall'].index('U')`;
    `hatch = HIKONE_TOP['hatch']`; `boards = 'home-wood-floor_0_0'`. Do not reuse the port tower's `UW`, `UH`.
  - Assert: the layout fits `SW` x `SH`; `stair != HIKONE['door']`; column `stair` of every floor row and the
    door column of rows 1.. are `.`; `low.cell(stair, 0)[0] == high.cell(hatch, 0)[0]` (one stairwell).
  - Hall: `low.floor(lambda c, r: boards)`; `low.back_wall([(c, *HIKONE_WALL[ch]) for c, ch in enumerate(HIKONE['wall']) if ch in HIKONE_WALL], 2, view=True)`;
    `low.prop('biwa-keep-in-stair-up_0_0', stair, -2, 1, 1)` and `low.view.add(low.cell(stair, -2))`; each
    `HIKONE_STANDS` character, on row 0 only (assert), `low.stand(sprite, c, 0)`. **The street doorway first**
    (the room's first transporter is its mat): `(arrive,) = low.doorway(HIKONE['door'], host, front, n=1, mat=boards)`,
    `low.put('Over Floor', HIKONE['door'], SH, 'lobby-mat_0_0')`; then
    `(below,) = low.doorway(stair, up, [high.cell(hatch, uh - 1)], n=1, fy=-1, inward=1, mat=boards)`.
  - Lookout: `high.floor(lambda c, r: boards)`;
    `high.back_wall([(n * 2, f'biwa-keep-in-window-{n + 1}_0_0', 2) for n in range(HIKONE_TOP['panes'])], 2, view=True)`;
    `(above,) = high.doorway(hatch, key, [below], n=1, mat=boards)`;
    `high.put('Over Floor', hatch, uh, 'biwa-keep-in-stair-down_0_0')`; assert `above == high.cell(hatch, uh - 1)`.
  - `room = low.room(name, shopEnabled=False)`; `check_interior(name, low, flavour=HIKONE_FLAVOUR, wide=())`
    (not `wide`: the beam's middle cell has the armour in front of it);
    `lookout = high.room(interiors.named(rg._cfg, 'Lookout', host), shopEnabled=False, daylight=True)`;
    `check_interior(lookout['name'], high, flavour=('biwa-keep-in-window',), wide=('biwa-keep-in-window',))`.
- `SHOP_BUILDERS` (L1188): add `'hikone-keep': build_hikone_keep`.
- `SHOP_TYPES` (after L539):
  `'biwa-hikone-keep': ('Hikone keep', 'hikone-keep', None),   # two rooms of its own (HIKONE, HIKONE_TOP); sells nothing (#523)`.
- Module docstring: Hikone's keep in the list of fronts of "A THIRD KIND, THE SHOP" (L78), and a sentence
  after Toyama's (L141) on the two rooms and where their art is drawn.

### `src/utils/Interactions.js`

After the `station-sign` rule of Lake Biwa (L234), under a comment (inside Hikone's keep, issue #523;
`tools/generate_houses.py` HIKONE, HIKONE_TOP; nothing is sold):

```js
{ kind: 'hikone-armour', group: 'flavour', pattern: /^biwa-keep-in-armour/, footprint: true, say: "red lacquer from horns to shins: the ii clan's armour. the red devils of hikone, all dressed alike" },
{ kind: 'hikone-banner', group: 'flavour', pattern: /^biwa-keep-in-banner/, footprint: true, say: 'the ii banner: a gold well-curb on red. it went first into the fight at sekigahara' },
{ kind: 'hikone-beam', group: 'flavour', pattern: /^biwa-keep-in-wall-beam/, footprint: true, say: 'a pine trunk used as it grew, bend and all. no two beams in this keep are the same shape' },
{ kind: 'hikone-loophole', group: 'flavour', pattern: /^biwa-keep-in-wall-loophole/, footprint: true, say: 'a gun port, plastered over on the outside. from the foot of the hill the wall looks blind' },
{ kind: 'lake-view', group: 'flavour', pattern: /^biwa-keep-in-window/, footprint: true, say: 'lake biwa, shore to shore. the hira range beyond the water, and a red torii standing in it' },
```

No other `src/` change.

### `tools/wanderers_known.json`

Take out the line `"LakeBiwa 34,12 Dylan": ...` (L4).

### Comments only

- `tools/generate_lakebiwa.py`: the docstring's "the keep is solid over all 36 cells" and "There is no
  building here" become: solid but for its two door cells, (35,11) and (36,11), the gate in its base, opened
  by `generate_houses.py --shops LakeBiwa` (`roomgen.SHOP_DOORS`, #523) and kept through a rebuild of this
  room; the comment at `k.solid_rect(33, 6, 38, 11)` says the same in a line; add that command to "Run from
  gamev2/".
- `tools/make_prefabs.py` (`biwa-hikone-keep`): its doors are `roomgen.SHOP_DOORS`', not a door point. The
  prefab is unchanged; do not run `make_prefabs.py`.

### Map data (rooms touched: `LakeBiwa`, new `ShopLakeBiwa_35_11`, `LookoutLakeBiwa_35_11`; say so in the summary)

```bash
python3 tools/generate_lakebiwa_art.py --preview /work/media/523-sprites.png    # look at it before going on
python3 tools/generate_houses.py --shops LakeBiwa    # built ShopLakeBiwa_35_11 "Hikone keep · Lake Biwa" - biwa-hikone-keep, door (35, 11), ... and LookoutLakeBiwa_35_11 up from it
python3 tools/generate_lakebiwa.py                   # a no-op on config.json: both doors kept
python3 tools/config_to_tiled.py LakeBiwa ShopLakeBiwa_35_11 LookoutLakeBiwa_35_11
python3 tools/make_worldmap.py --pil
node tools/play.js lint LakeBiwa ShopLakeBiwa_35_11 LookoutLakeBiwa_35_11 KansaiCity
node tools/play.js render LakeBiwa /work/media/523-lakebiwa.png    # and each of the two rooms
```

Expect in `git diff --stat`: `config.json`; ten new PNGs and `biwa-hikone-keep_0_0.png` changed;
`tiled/lakebiwa.tmj`; `tiled/shoplakebiwa_35_11.tmj` and `tiled/lookoutlakebiwa_35_11.tmj` new; `assets/map`.
In `config.json`: ten keys appended to `tilePalette`, ten entries each in `spriteMetadata` and `tileNames`;
the two rooms; in `LakeBiwa` only the colliders on `35,11` and `36,11` gone and two hidden transporters
appended (both into the hall at 9,9). The two seams, the NPCs, every other room and `devhouse.world` are
unchanged: if not, stop and find out why. If the art tool leaves other PNGs modified with the same pixels,
restore them with `git checkout`.

### Docs

- `docs/landmarks-and-towns.md`: delete the `biwa-hikone-keep` row of "Sealed landmarks" (L190) and add
  Hikone's keep (#523, `ShopLakeBiwa_35_11`) to "Already open" (L202). The Hikone Castle bullet (L663): "all
  36 cells solid" becomes solid but for the gate's two cells, with the door, the two rooms and their keys.
  L681: "no door ... no building" becomes one building, the keep, whose pair of doors is the room's only
  door. Build order (L725): `generate_houses.py --shops LakeBiwa` after `generate_lakebiwa.py`, the two rooms
  in the `config_to_tiled.py` list. After Toyama's paragraph in "A room of its own" (L1650-1660): one on
  `build_hikone_keep` (the two plans, the ten sprites and where they are drawn, the five lines, the stair and
  its held-key rule, the lookout `daylight`).
- `docs/generators-and-checks.md` (L666): "eight" becomes eighteen: the eight outdoors and the ten
  `biwa-keep-in-*` of #523, drawn with `house_look.py`'s ramps and the Izakaya's timber.

### Tests

**New `tools/tests/hikone-keep.test.js`**, on `toyama-landmarks.test.js`'s pattern and helpers. The hall is
the one room with `r.shop && r.shop.host === 'LakeBiwa' && r.shop.door`: `[KEY, hall]`; the lookout the one
whose `shop.of === KEY`: `[UP, lookout]`.

1. `hikone keep: a gate in its base, a pair of doors off the apron (#523)`: `roomgen.py` includes
   `'biwa-hikone-keep_0_0': [(2, 5), (3, 5)]`; `shopfronts.py` includes
   `'biwa-hikone-keep': dict(interior='hikone-keep'),` and no `'biwa-hikone-keep': dict(shut=`;
   `generate_houses.py` matches `/SHOP_BUILDERS = \{[^}]*'hikone-keep': build_hikone_keep/`. In `LakeBiwa`: no
   collider on `35,11`, `36,11`, `35,12`, `36,12`; every other cell of (33..38, 6..11) solid; a hidden
   transporter on each door cell into `KEY` at 9,9. Markers, exactly: hall
   `{ host: 'LakeBiwa', door: [35, 11], doors: [[35, 11], [36, 11]], type: 'hikone-keep' }`, lookout
   `{ host: 'LakeBiwa', of: KEY, type: 'hikone-keep' }`, and `UP === KEY.replace(/^Shop/, 'Lookout')`. The
   blog stand (34,12) is neither a door nor the cell under one. `wanderers_known.json` has no key starting
   `LakeBiwa `.
2. `hikone keep: a small hall - bare boards, the bent beam, the red armour, the banner, a gun port, the stair (#523)`:
   name `Hikone keep · Lake Biwa`; `interior`, `shopEnabled === false`, no `shopMenu`, no `daylight`, `npcs`
   empty; boundary `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters, in order,
   `[[9, 10, 'LakeBiwa', 35, 12, true], [11, 4, UP, 11, 7, true]]`. Collidables, exactly: `wall-loophole`
   `6,3`; `wall` `7,3` and `12,3`; `wall-beam` `8,3`; `stair-up` `11,3`; `banner` `7,4`; `armour` `9,4`. Over
   Floor `[['9,10', 'lobby-mat_0_0']]`; Other and Tops empty. Floor: `home-wood-floor_0_0` on x 6..12,
   y 5..9, on `9,10` and on `11,4`, the void elsewhere. Colliders, exactly: x 6..12 on rows 3 and 4 but
   `11,4`; `7,5`; `9,5` (15).
3. `hikone keep: the lookout is three bell windows over the lake (#523)`: name `Lookout · Lake Biwa`,
   `daylight === true`, `shopEnabled === false`; boundary `[[7,3],[13,3],[13,8],[12,8],[12,9],[11,9],[11,8],[7,8]]`;
   transporters `[[11, 8, KEY, 11, 5, true]]`; Collidables exactly `window-1..3` on `7,3`, `9,3`, `11,3`;
   Over Floor `[['11,8', 'biwa-keep-in-stair-down_0_0']]`; the boards on x 7..12, y 5..7 and `11,8`;
   colliders exactly x 7..12 on rows 3-4. Every tile of both rooms is the void, `gk_blank`,
   `home-wood-floor_0_0`, `lobby-mat_0_0` or a `biwa-keep-in-` sprite; no `biwa-keep-in-` sprite is in any
   other room; neither room carries `deck`.
4. `hikone keep: walked in by either door, up the stair and back; a held key never rides back (#523)`
   (`worldWith(false)`): `world.enter('LakeBiwa', 35, 13)`; `step('n')` moves to 35,12; `step('n')` is
   transported into `KEY` at 9,9; three `step('n')` reach 9,6 and the next does not move, its interaction
   `hikone-armour`. From `enter('LakeBiwa', 36, 12)`, `step('n')` is transported into `KEY` at 9,9. From
   `enter(KEY, 11, 5)`: `step('n')` is transported to `UP` at 11,7; two more reach 11,5; the next does not
   move and is `lake-view`. Back at 11,7, `step('s')` is transported to `KEY` at 11,5 and four more
   `step('s')` reach 11,9 with no `transported`. From `enter(KEY, 9, 9)`, `step('s')` lands on LakeBiwa 35,12
   and a further `step('s')` moves to 35,13 with no interaction. From `enter(KEY, 7, 6)` north is
   `hikone-banner`; from 6,5 north `hikone-loophole`; from 8,5 and from 10,5 north `hikone-beam`; from 12,5
   north nothing. `world.lint(key)` is clean for both rooms. Once with `worldWith(true)`:
   `enter('LakeBiwa', 36, 12)`, `step('n')` is transported to `KEY` (the door works in the stitched city).
5. `hikone keep: five things say a line, nothing is a till or the job (#523)`: `Interactions.match` gives the
   five kinds above (group `flavour`, `footprint`, `say` lower case, 1..100 characters) for `armour`,
   `banner`, `wall-beam`, `wall-loophole`, `window-1..3`; null for `wall`, `stair-up`, `stair-down`; nothing
   in either room is of group `shop` or `career`.

**`tools/tests/lakebiwa-art.test.js`**: `ART` gains the ten (`wall`, `wall-loophole`, `stair-up`, `armour`,
`banner` `[1, 2]`; `wall-beam` `[3, 2]`; `stair-down` `[1, 1]`; `window-1..3` `[2, 2]`), so its three tests hold
them as they are (the third's title says "seven landmarks": reword to "its own art"). One new test,
`Lake Biwa art: the keep's gate is drawn in both door cells, and the hall's wall pieces join (#523)`: in
`biwa-hikone-keep_0_0`, pixels (176,356) and (208,356) are a `night` tone and (120,356) a `steel` tone; rows
0..11 of `wall`, `wall-loophole`, `stair-up` and of each 64px third of `wall-beam` are identical (the head
beam); the three panes differ from each other; `armour` and `banner` have clear pixels, the other eight none.

**`tools/tests/kansai.test.js`**, each changed strictly:
- L854 (rename: "... no bin, one building, the keep ..."): the transporters are the two hidden seams into
  `Nara` and two hidden doors, on (35,11) and (36,11), into the room whose `shop.host` is `LakeBiwa`; nothing
  else. The rest as it is.
- L898: every cell of the keep is solid and not walked onto **but (35,11) and (36,11)**, which carry the
  doors; the rest as it is.

**`tools/tests/shopfronts.test.js`**: in "the committed world passes", add
`out["hikone"] = doors["biwa-hikone-keep_0_0"]` and assert `[[2, 5], [3, 5]]`. The survey test passes once the
docs row is gone.

If the full run shows another test that counts Lake Biwa's doors, sprites or rooms, update the count, not what
it asserts.

## Data and interfaces

- `config.json`: `tilePalette` +10 (appended), `spriteMetadata` +10, `tileNames` +10.
- Rooms: `ShopLakeBiwa_35_11` (`name: 'Hikone keep · Lake Biwa'`, `interior`, `shopEnabled: false`,
  `shop: { host: 'LakeBiwa', door: [35, 11], doors: [[35, 11], [36, 11]], type: 'hikone-keep' }`) and
  `LookoutLakeBiwa_35_11` (`name: 'Lookout · Lake Biwa'`, `daylight: true`,
  `shop: { host: 'LakeBiwa', of: 'ShopLakeBiwa_35_11', type: 'hikone-keep' }`). No room is renamed.
- `rooms.LakeBiwa`: two hidden transporters, two colliders fewer.
- `roomgen.SHOP_DOORS`, `SHOP_TYPES`, `SHOP_BUILDERS` +1 each; `FRONTS`: one row from `shut` to `interior`;
  `Interactions`: five `flavour` rules; `wanderers_known.json`: one line fewer. No save field, key binding,
  overlay, NPC or `Shop.VENUES` row.

## Tests

While working: `node tools/test_game.js hikone "Lake Biwa" shopfronts wanderers interior`. Once, before
committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py     # Dylan's 4 Nov stand is off the known list: a second --rehome must leave him on (34,12)
node tools/play.js check              # no wanderer of LakeBiwa reported
python3 tools/check_generators.py     # generate_lakebiwa, generate_lakebiwa_art and generate_houses are no-ops
python3 tools/sync_cities.py --check
python3 tools/shopfronts.py           # LakeBiwa  biwa-hikone-keep  door (35, 11)  open -> ShopLakeBiwa_35_11 (hikone-keep); one more open than before, 0 problem(s)
node tools/browser/regress.js         # nothing in it enters these rooms; run it unchanged (a failing career check is #537's, open)
```

`node tools/play.js wanderers LakeBiwa` prints nobody. In `play.js`: `goto LakeBiwa 35 12`, `move n` (in, at
9,9), `move n 4` (the armour's line), `goto` 11 5 and `move n` (up), `move n 3` (the view's line), back down
and out; `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1&date=2025-11-04`), with real keys at
desktop size, then `?touch=1` at 667x375 and 375x667 with touches: climb the steps with the key held and walk
straight in (the gate reads as a way in from the foot of the steps, and with the camera looking up on the
apron); go in by each door cell; Dylan stands on (34,12), can be talked to from (35,12), and does not step in
front of the door; inside, the held key stops at the armour and it says its line; bump the banner, the beam
(either side of the armour) and the gun port; up the stair with the key held (it stops at the window and says
the line); down with the key held; out with the key held (you carry on down the steps). On the landscape
phone the hall is taller than the view with its wall inside the outline (the #481 case): check that the wall
and the armour's horns come into view as you walk up, that no void shows under the mat at the door, and that
the lookout is held whole. Once more at `?tod=night` (the lookout dims with the street, the hall does not).
Screenshots to `/work/media/`: the door from the apron, the hall and the lookout, each at desktop and both
phone sizes, and the lookout at night. `node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **The other Kansai landmark tickets (#519-#522) edit the same tables**: `SHOP_DOORS`, `SHOP_TYPES`,
  `SHOP_BUILDERS`, the Kansai group of `FRONTS`, the survey table, `shopfronts.test.js`, `kansai.test.js`.
  After a merge, re-run the map commands instead of merging `config.json`, `tiled/` or `assets/map` by hand
  (palette indices are appended in landing order).
- **The art is specified, not drawn.** Likeliest failures: the bent beam reading as a beam and not a stain on
  the plaster (keep its dark under edge and cast shadow); the horns at 3px; the bell arch at 64px; the view
  reading as a lake from above. Tune on the contact sheet before building the rooms.
- **A pair of doors, one mat**: both door cells lead to the hall's one mat and the mat leads out to (35,12),
  as Toyama's museum does. A two-cell mat would need an even floor; not done.
- **Dylan on 4 Nov no longer wanders** (his cell is a pocket beside the doorway cells). He was on the known
  list for shutting the head of the steps, so this is the better state; if the owner wants him to move, the
  `LANDMARKS` stand of `Hikone Castle` moves, and that re-homes a shipped placement.
- **The name** `Hikone keep · Lake Biwa` is this design's choice over `Castle · Lake Biwa` (the form Himeji
  and Okayama take). `Hikone Castle` (13 characters) would add the room to the 667x375 list of
  `hud-phone-layout.test.js`.
- **The torii in the view** is the room's own, a row off the far shore; the real one cannot be seen from
  Hikone. It is there so the view is of the lake you walked round.
