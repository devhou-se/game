# 515: Zuihoden's door opens into a worship room of black lacquer and gold (Sendai)

Part 1 of 4 of #499. All paths are under `gamev2/`; commands run from `gamev2/`. Commit the implementation as
`gamev2: ... (#515)`.

**Written against `origin/master` at `ebe4f720`, not against this branch's base.** When the design was written
the branch stood 30 commits behind master, and this design builds on what those commits hold: `build_arcade`
(a shop room that sells nothing), `kanazawa-whisky-bar.test.js` and `arcade.test.js` (the test templates), the
never-in-the-way check, and the boot fix #532 (without it the game does not start in a browser:
`baseOf is not defined`). First thing: `git merge-base --is-ancestor origin/master HEAD || git merge origin/master`
(local, no push). Line numbers below are master's and are hints; find each place by the name given.

Read from the code. One in-memory call of `find_houses` with the new rows (the door is found and not skipped)
and two `play.js render`s were run; nothing was built. Pictures: `/work/media/515-before-zuihoden-front.png`
(the shut front, its door cell 50,12 over the landing), `515-reference-two-row-wall-room.png` (the karaoke bar:
the shop floor's shell with a two-row wall, which this room uses).

## Context

`sendai-zuihoden` (7x5, stamped at Sendai 47,8 by `tools/generate_sendai.py`; its prefab's door point is cell
(3, 4), so the door is 50,12, the red-framed leaves in the middle of the front) is solid:
`tools/shopfronts.py` declares it `shut=LANDMARK`. The rule since #436/#498 is that a landmark opens like any
front. The cell in front, 50,13, is the landing: free, walked to, nobody stands on it on any date, and the blog
spot `Zuihoden` is 49,14 (Damian, 27 Oct 2025), which is neither the door nor its front.

Outcome: walk up the steps and through the door into `Zuihoden · Sendai`: a dim hall of black lacquer under
gilt beams and painted brackets, the seated statue of Date Masamune behind open gilt doors on the back wall, the
offering box before him with a candle either side, a glass case of what was buried with him, and his armour
with the crescent helmet. Nothing is sold. At night the room dims and the candles and the altar glow.

## Approach

- **The shopfront mechanism of #453/#498, as it is**: a `roomgen.SHOP_DOORS` row, a `SHOP_TYPES` row, the
  `FRONTS` row from `shut` to `interior='zuihoden'`, then `generate_houses.py --shops Sendai`.
- **A room of its own (`SHOP_BUILDERS['zuihoden'] = build_zuihoden`), not a `SHOP_LAYOUTS` row**: `build_shop`
  always sets a `shopMenu`, and this room sells nothing. It is `build_arcade`'s shape (master): the shop floor's
  size, origin and door column (`SW` x `SH` = 7x5 at 6,5, door column 3), a two-row back wall inside the
  boundary, `it.room(name, shopEnabled=False, ...)` with no `shopMenu`, nobody on staff.
- **The room** (floor cell (0,0) = room cell (6,5)):

  ```
  wall  w C Z z z C w     2 rows. w lacquer wall   C the same with the Date crest   Zzz the altar (3x2):
  wall  | | | | | | |       the seated statue behind open gilt doors
    0   L . . S . . L     S the offering box   L a candle on its stand (1x2, its top over the wall)
    1   . . . . . . .
    2   R r . . . . K     Rr the case of relics (2x1)   K the armour on its chest (1x2, its helmet over row 1)
    3   . . . . . . .
    4   . . . . . . .
              ^ mat, room (9,10); you arrive on (9,9); straight up is the offering box
  ```

  29 free cells, all reached from the door. The statue is bumped from (2,0) or (4,0), beside the box.
- **Lantern light**, as every worship hall (shrine, temple, pagoda, palace): `lanternLight: true`, and two rows
  in `Glows.SPRITES` (the candle stand, the altar). No other flag.
- **The offering box is the temple's rule**, as the pagoda's is: `zuihoden-in-saisen` joins the pattern of the
  `offering` / `temple` rule, so a bump takes ¥5 and says a blessing (`TempleVisit`), palms together, no bell.
  An offering is not a sale. The statue, the case and the armour say a line (`flavour`). No new JS file or key.
- **Art: seven `zuihoden-in-*` sprites in `tools/generate_house_art.py`**, where every room built by
  `generate_houses.py` has its art and the house-look helpers (`hl`, `f`, `dot`, `lit`, the ramps, `LACQUER`)
  already are. Not `generate_sendai_art.py`: it draws town pieces with `ImageDraw` in the older style.
  `temple-in-*` and `pagoda-in-*` pieces are not reused: `temple.test.js` forbids another generator naming them.
- **Reused as they are**: `izakaya-in-floor-a` / `-b` (dark boards, as the ramen and whisky bars lay them; the
  black-and-gold pieces and the player read against them) and `lobby-mat_0_0` on the way out.
- **`generate_sendai.py` changes in comments only.** The prefab already has the door point; the stamp seals
  it, the `SHOP_DOORS` row opens it and `roomgen.OWNED_DOORS` keeps it through a town rebuild, as the pub's.
- **The room key is whatever the generator prints** for door (50, 12): `ShopSendai1` today, `ShopSendai_50_12`
  once #487 (at its merge stage) is in. Sendai has no other shop room, so **no existing room is renamed either
  way**; say so in the commit or summary, as the ticket asks. Never write the key in a test or a doc: find the
  room by its marker, name it `Zuihoden · Sendai`.

## Changes

### `tools/generate_house_art.py`

A new section after the Nakamise one, before `SPRITES` (L3813), headed
`# ---- Zuihoden's worship room, Sendai (issue #515; tools/generate_houses.py ZUIHODEN) ----`. Builders return
the half-size image (32px a cell); `main()` doubles and registers. Use `hl.*`, `f`, `dot`, `lit`, `LACQUER`
(L2697: `ST[0]`, `ST[1]`), and the ramps `CR RD OR GD GN BL ST NT`; rectangles, single pixels, `hl.pixmap` /
`hl.stamp`. No `ImageDraw`, no text.

Rules, held by the test: every opaque colour a `house_look.RAMPS` tone, a `TIMBER` tone or `hl.INK` (none a
`SWAP` key; so not `GLARE`: glass glare is `NT[4]`); never `f3d890` (gold is `GD[0..2]`, glints `CR[2]` /
`CR[3]`); alpha 0 or 255; `hl.outline(im)` on the four free-standing pieces; the three wall pieces fill their
cells and have no outline; no colour over half a sprite's opaque pixels (lacquer is always two tones in
alternate rows, `hl.scanlines(.., ST[0], NT[3])`, with an `ST[1]` sheen); light from the upper left.

One helper draws the courses the three wall pieces share, so they join: a gilt beam (rows 0-3: `GD[2]`,
`GD[1]` x2, `GD[0]`), the front's band of painted brackets (rows 4-11 on `NT[2]`: blocks 3 wide, 5 tall, pitch
4, cycling `RD[2]`, `GN[4]`, `BL[3]`, `CR[2]`, each with a lighter top row), a gilt rail (rows 12-13), and a
plinth (rows 58-63: `NT[2]` under a `GD[0]` line). `kuyo(im, cx, cy)` draws the Date nine-star crest: a 3x3
gold disc ringed by eight 2x2 dots, 11px across (`GD[2]`, `GD[1]` on the lower right).

| key | cells | what (composition to keep; tune the pixels on a contact sheet) | colours |
|---|---|---|---|
| `zuihoden-in-wall_0_0` | 1x2 | the courses; between them (rows 14-57) lacquer boards 8px wide in scanlines, a seam column `NT[2]`, a sheen column `ST[1]` down the upper half of each board, gilt nail heads (single `GD[2]` pixels) near top and bottom, a gilt strap at rows 36-37. Period 8px, so it tiles sideways | 6-16 |
| `zuihoden-in-wall-crest_0_0` | 1x2 | the same drawing (one function, a flag) with `kuyo` at (16, 29) | 6-16 |
| `zuihoden-in-shrine_0_0` | 3x2 | the courses across the top and foot; a gilt door leaf folded back at each side (x 6-19, 76-89: `GD[1]`, lattice lines `GD[2]`, shade `GD[0]`, lacquer frame); between them a dark recess (`NT[2]`) under a red brocade valance with a gold fringe (rows 14-19) and a curtain each side; in it the statue, centred, about 20px wide, rows 20-45: black court cap with its upright tail, a pale face with **two** eyes, dark court robes with a white collar and a crest dot on each sleeve, hands on a flat sceptre, the hem spread wide; under him a green mat with a red-and-gold border (rows 46-48); the altar across the foot (x 26-69, rows 49-57: lacquer, a gilt edge) with a vase of flowers at each end and a small gilt burner in the middle | 10-24 |
| `zuihoden-in-saisen_0_0` | 1x1 | the offering box (x 3-28): a slatted top seen from above (rows 7-15: gilt slats over dark gaps in a lacquer rim), a lacquer front (rows 16-27) with gilt corner plates and a small gilt roundel, feet | 6-16 |
| `zuihoden-in-shokudai_0_0` | 1x2 | a candle stand: round lacquer base with a gilt rim (rows 56-60), a thin lacquer stem with two gilt rings, a gilt drip pan (rows 23-25), a white candle (rows 12-22, `CR[3]` / `CR[2]`), a flame at rows 5-11 (`OR[3]` round `GD[2]`, one `CR[3]` core pixel). The flame is at 0.25 cells down: the glow spot's place | 5-16 |
| `zuihoden-in-case_0_0` | 2x1 | a display case as the kit's counters are seen (top face, then front): under glass on a cream lining (rows 5-16) a sword in its scabbard with gilt fittings, a small lacquer writing box, a pipe, a pencil; two slanted `NT[4]` glare strokes; a steel frame; a lacquer body (rows 17-27) with a gilt top edge and a cream label card; short legs | 8-24 |
| `zuihoden-in-armour_0_0` | 1x2 | Masamune's armour seated on its chest, the armour of `generate_sendai_town_art.kabuto_stand()` (L1792) without the screen and the stone base: a thin gold crescent across the top, lopsided, the right horn higher; a ribbed black helmet bowl and flared neck guard; a dark mask; a cuirass of five lacquer plates; shoulder guards and a skirt of lames with gold lacing pixels; the lacquer chest under it (rows 44-59) with a `kuyo` and corner plates | 8-16 |

Add the seven to `SPRITES` after the Nakamise rows (label = key without `_0_0`) and a paragraph to the
docstring's list. Look at them beside the front before building the room:
`python3 tools/house_look.py --sheet /work/media/515-sprites.png --scale 3 assets/sprites/sendai-zuihoden_0_0.png assets/sprites/zuihoden-in-*.png assets/sprites/izakaya-in-floor-a_0_0.png`.

### `tools/roomgen.py`

`SHOP_DOORS`: add `'sendai-zuihoden_0_0': [(3, 4)]`, written exactly so; name Zuihoden and #515 in the comment
above it.

### `tools/shopfronts.py`

The Sendai row becomes `'sendai-zuihoden': dict(interior='zuihoden'),`. No other row changes.

### `tools/generate_houses.py`

- After `CHAYA_FLAVOUR` (L601), before `KINDS`:

  ```python
  # Zuihoden, Date Masamune's mausoleum in Sendai (issue #515): a room of its own on the shop's floor (SW x SH,
  # the same door column). Nothing is sold: the offering box takes a coin (the temple's rule), the statue, the
  # relics and the armour say a line. At night it dims and the candles and the altar glow (lanternLight).
  #   wall:  w black lacquer under gilt beams and painted brackets   C the same with the Date crest
  #          Zzz the altar (3x2): the seated statue behind its open gilt doors
  #   floor: . free   S the offering box   L a candle stand (1x2: it stands on this cell, its top over the wall)
  #          Rr the case of relics (2x1)   K the armour on its chest (1x2: its helmet over the row above)
  ZUIHODEN = dict(wall='wCZzzCw',
                  floor=['L..S..L',
                         '.......',
                         'Rr....K',
                         '.......',
                         '.......'],
                  door=3)
  ZUIHODEN_WALL = {'w': ('zuihoden-in-wall_0_0', 1), 'C': ('zuihoden-in-wall-crest_0_0', 1),
                   'Z': ('zuihoden-in-shrine_0_0', 3)}
  ZUIHODEN_FURNITURE = {'S': ('zuihoden-in-saisen_0_0', 1), 'R': ('zuihoden-in-case_0_0', 2)}
  ZUIHODEN_STANDS = {'L': 'zuihoden-in-shokudai_0_0', 'K': 'zuihoden-in-armour_0_0'}
  # the armour answers a bump too, but it stands on the floor: play.js lint (flavour-no-front) holds its front
  ZUIHODEN_FLAVOUR = ('zuihoden-in-shrine', 'zuihoden-in-saisen', 'zuihoden-in-case')
  ```
- After `build_chaya`, `build_zuihoden(name, host, front, family)`: `build_arcade`'s body with the tables
  above, the floor `ground = lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0"` (also the doorway's
  `mat=ground`), `lobby-mat_0_0` on Over Floor at `(ZUIHODEN['door'], SH)`,
  `it.back_wall([...], 2, view=True)`, `room = it.room(name, shopEnabled=False, lanternLight=True)` and
  `check_interior(name, it, flavour=ZUIHODEN_FLAVOUR, wide=())`.
- `SHOP_BUILDERS`: add `'zuihoden': build_zuihoden`.
- `SHOP_TYPES`: `'sendai-zuihoden': ('Zuihoden', 'zuihoden', None),   # a room of its own (ZUIHODEN); sells nothing (#515)`.
  The label makes the room `Zuihoden · Sendai`; the second field is only the marker's `type`.
- Module docstring: add Zuihoden to the list of fronts of "A THIRD KIND, THE SHOP" and one sentence to the
  rooms-of-their-own paragraph.

### `src/utils/Interactions.js`

- The temple's offering rule (L62): pattern `/^(temple|pagoda|zuihoden)-in-saisen/`; extend its comment.
- After the arcade's four flavour rules (L111), under a comment (Zuihoden's worship room in Sendai, #515):

  ```js
  { kind: 'masamune-statue', group: 'flavour', pattern: /^zuihoden-in-shrine/, footprint: true, say: 'date masamune, seated in court dress. the one-eyed dragon, carved with two eyes: he asked for that' },
  { kind: 'zuihoden-relics', group: 'flavour', pattern: /^zuihoden-in-case/, footprint: true, say: 'from his grave: a sword, a writing box, a pipe, and one of the oldest pencils in japan' },
  { kind: 'zuihoden-armour', group: 'flavour', pattern: /^zuihoden-in-armour/, footprint: true, say: 'black lacquer, five plates, a gold crescent on the helmet. you would know him a battlefield away' },
  ```

### `src/utils/Glows.js`

After the whisky bar's rows (L265-274), under a comment (Zuihoden's worship room in Sendai, issue #515, art:
`tools/generate_house_art.py`; the room is `lanternLight`):

```js
// 1x2: a candle on a tall stand (it breathes)
'zuihoden-in-shokudai_0_0': [
    { x: 0.5, y: 0.25, r: 1.3, color: 0xffd890, pulse: { period: 2300, depth: 0.3 } },
],
// 3x2: the gilt altar, catching the candles
'zuihoden-in-shrine_0_0': [
    { x: 1.5, y: 1.1, r: 1.8, ry: 1.2, color: 0xffc070, a: 0.6 },
],
```

### `tools/generate_sendai.py` (comments only)

The docstring's `NE` paragraph (L20-22) and the comment over `ZUIHODEN` (L233): its door (50, 12) is opened by
`generate_houses.py --shops Sendai` (`roomgen.SHOP_DOORS`) and kept through a rebuild. Add
`python3 tools/generate_houses.py --shops Sendai` to the "Run from gamev2/" list after `generate_konbinis.py`.

### Map data (rooms touched: `Sendai`, the new shop room; say so in the summary)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Sendai      # prints: built    <KEY> "Zuihoden · Sendai" - sendai-zuihoden, door (50, 12), ...
python3 tools/config_to_tiled.py <KEY> Sendai
node tools/play.js lint <KEY>; node tools/play.js lint Sendai
node tools/play.js render <KEY> /work/media/515-room.png
```

Expect in `git diff --stat`: `config.json`, seven new PNGs, `tiled/<key>.tmj` new, `tiled/sendai.tmj`. In
`config.json`: seven keys appended to `tilePalette`, seven entries each in `spriteMetadata` and `tileNames`, the
new room, and in `Sendai` only the collider on 50,12 gone and one transporter appended (50,12 -> the room, 9,9).
Every other Sendai transporter, every other room and `devhouse.world` are unchanged: if not, stop and find out
why. If `generate_house_art.py` leaves other PNGs modified with the same pixels (another zlib), restore them
with `git checkout`. `check_generators.py` says if `assets/map` is stale (not expected: nothing outdoors
moves); only then run `python3 tools/make_worldmap.py --pil`.

### Tests

**New `tools/tests/zuihoden.test.js`**, on the pattern of `kanazawa-whisky-bar.test.js` (found by marker, the
layers, the night, the art) and `arcade.test.js` (nothing sold). The room:
`Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Sendai')`, exactly one, `[KEY, room]`.

1. `zuihoden: the mausoleum has a door - its prefab, its shopfronts row and its cell in Sendai (#515)`: the
   prefab `tiled/prefabs/sendai-zuihoden.tmj` has one `kind=door` point, at (224, 288); `shopfronts.py`
   includes `'sendai-zuihoden': dict(interior='zuihoden'),`; `roomgen.py` includes
   `'sendai-zuihoden_0_0': [(3, 4)]`; `generate_houses.py` matches
   `/SHOP_BUILDERS = \{[^}]*'zuihoden': build_zuihoden/` and not `/SHOP_LAYOUTS = \{[^}]*zuihoden/`. In
   `Sendai`: no collider on `50,12` or `50,13`; a hidden transporter on 50,12 into `KEY` at 9,9; `47..49,12`,
   `51..53,12` and x 47..53 on rows 8..11 solid; the town's door cells, sorted, are exactly
   `5,33 17,33 22,33 23,20 26,44 27,33 28,20 35,9 39,20 50,12` (no other door moved).
2. `zuihoden: a worship room of its own - the statue on the back wall, the offering box, two candles, the relics and the armour (#515)`:
   name `Zuihoden · Sendai`; `interior === true`, `shopEnabled === false`, no `shopMenu`,
   `lanternLight === true`, no `daylight`, `npcs` empty; `shop` is
   `{ host: 'Sendai', door: [50, 12], type: 'zuihoden' }`; boundary
   `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; transporters
   `[[9, 10, 'Sendai', 50, 13, true]]`. Layers, exactly:
   - Collidables: `6,3` and `12,3` wall; `7,3` and `11,3` wall-crest; `8,3` shrine; `6,4` and `12,4` shokudai;
     `9,5` saisen; `6,7` case; `12,6` armour (10 tiles).
   - Over Floor: `9,10` `lobby-mat_0_0`. Other and Tops empty.
   - Floor: on x 6..12, y 5..9 and on `9,10`, `izakaya-in-floor-` + `'ab'[(x - 6 + y - 5) % 2]` + `_0_0`; the
     void elsewhere.
   - Colliders: x 6..12 on rows 3 and 4, `6,5`, `9,5`, `12,5`, `6,7`, `7,7`, `12,7` (20 cells).
   - Every tile of the room is the void, an `izakaya-in-floor-`, `lobby-mat_0_0` or a `zuihoden-in-` sprite,
     and no `zuihoden-in-` sprite is in any other room.
3. `zuihoden: the offering box takes a coin as a temple's does, and the statue, the relics and the armour say a line (#515)`:
   `Interactions.match('zuihoden-in-saisen_0_0', room)` is `{ kind: 'offering', group: 'temple', footprint: true }`,
   and `temple-in-saisen_0_0` and `pagoda-in-saisen_0_0` still are; the three flavour kinds above for `shrine`,
   `case`, `armour`, with and without `Shop.VENUES`, each `say` lower-case and 1..100 characters; `null` for
   `wall`, `wall-crest`, `shokudai`; nothing in the room is of group `shop`. Played (`worldWith(false)`):
   `world.enter('Sendai', 50, 13)`, `step('n')` is transported to `KEY` and `world.here()` is 9,9; three steps
   north reach 9,6; `step('n')` does not move, its interaction is `offering` / `temple` and
   `world.describe(interaction)` starts `makes an offering`; from `enter(KEY, 8, 5)` north is
   `masamune-statue`; from 6,8 north `zuihoden-relics`; from 12,8 north `zuihoden-armour`; from 9,9 `step('s')`
   is transported to `Sendai` at 50,13.
4. `zuihoden: at night the room dims and the candles and the altar glow (#515)`: the whisky bar's night test with
   `zuihoden-in-shokudai_0_0` (one spot, with a `pulse`) and `zuihoden-in-shrine_0_0` (one spot); integer
   colours, `r <= 2.5`.
5. `zuihoden: its seven sprites are drawn in the house look's colours (#515)`: the whisky bar's art test with
   `SPRITES = { wall: [1, 2, 6, 16], 'wall-crest': [1, 2, 6, 16], shrine: [3, 2, 10, 24], saisen: [1, 1, 6, 16],
   shokudai: [1, 2, 5, 16], case: [2, 1, 8, 24], armour: [1, 2, 8, 16] }`; `wall`, `wall-crest` and `shrine`
   fill their cells and skip the silhouette check, the other four have an ink silhouette; the `spriteMetadata`
   keys starting `zuihoden-in-` are exactly the seven; the two walls differ in at least one pixel and are the
   same in rows 0..13 and 58..63 of the half-size picture (they join).

**`tools/tests/sendai.test.js`**, the roof test (L81-105): a third kind of doorway. Beside `interior`, add
`shopDoor(cx, cy)`: a hidden transporter on the cell into a room whose `shop` marker has `host === 'Sendai'`
and `door` equal to that cell; in `doorway`, `/^sendai-zuihoden/.test(key) ? shopDoor(cx, cy)` before the
machiya case; extend the comment (Zuihoden's door, #515). Every other cell of the building stays unwalkable.

**`tools/tests/temple.test.js`** L46: the assertion stays; its message becomes `'Senso-ji only'`.

`shopfronts.test.js` needs no edit (its survey test fails until the docs row is removed, below).

### Docs

- `docs/landmarks-and-towns.md`:
  - "Sealed landmarks": delete the `sendai-zuihoden` row (L184); add Zuihoden to "Already open" beside
    "Sendai's pub and kiln".
  - "Sendai" layout bullet (L340): Zuihoden's door (50,12) opens into `Zuihoden · Sendai` (see Shop floors).
  - "Shop floors" (L1368-1392): **And to Sendai** (#515): Zuihoden's door, `Zuihoden · Sendai`, the ZUIHODEN
    room, no list.
  - the "A room of its own" bullet (L1494-1520), after the arcade's sentences: `ZUIHODEN`, built by
    `build_zuihoden` on the same floor, origin and door column; the plan above; seven `zuihoden-in-*` sprites by
    `generate_house_art.py` in the house look; the Izakaya's boards; nothing sold; `lanternLight` with two
    `Glows.SPRITES` rows; the offering box is the temple's rule; the statue, the case and the armour say a line.
  - "The temple's main hall", the paragraph "**Senso-ji only, for now.**" (L1847): Zuihoden no longer waits;
    it is a room of its own on the shop floor (see Shop floors), not a second `generate_temple.py` hall.
  - "Pagodas", "Something to do" (L2396): the pattern is now `/^(temple|pagoda|zuihoden)-in-saisen/`.
- `docs/buildings-and-street-props.md` L154: add the two glow rows to the list of lantern-lit rooms' lights.
- `docs/generators-and-checks.md`, end of "House look": the seven `zuihoden-in-*` sprites are drawn in the look
  by `generate_house_art.py` and held by `tools/tests/zuihoden.test.js`.

## Data and interfaces

- `config.json`: `tilePalette` +7 (appended), `spriteMetadata` +7, `tileNames` +7. Anchors: 1x1 `0.5, 0.5`;
  1x2 `0.5, 0.25`; 2x1 `0.25, 0.5`; 3x2 `1/6, 0.25`.
- A new room (key from the generator): `name: 'Zuihoden · Sendai'`, `interior: true`, `shopEnabled: false`,
  `lanternLight: true`, no `shopMenu`, `shop: { host: 'Sendai', door: [50, 12], type: 'zuihoden' }`, the
  boundary above, one hidden transporter 9,10 -> Sendai 50,13. `rooms.Sendai`: the collider on 50,12 removed, a
  hidden transporter 50,12 -> the room 9,9. No room is renamed.
- `roomgen.SHOP_DOORS`, `SHOP_TYPES`, `SHOP_BUILDERS`: one entry each; `FRONTS`: one row from `shut` to
  `interior='zuihoden'`.
- `Interactions`: the temple offering pattern takes `zuihoden-in-saisen`; three `flavour` rules.
  `Glows.SPRITES`: two rows. No save field, no `Shop.VENUES` row, no key binding.

## Tests

While working: `node tools/test_game.js zuihoden sendai shopfronts temple pagoda`. Once, before committing:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check                   # includes the never-in-the-way check (see below)
python3 tools/check_generators.py          # includes `shopfronts`, generate_sendai and generate_houses rebuilding the same world
python3 tools/sync_cities.py --check
node tools/browser/regress.js              # nothing in it enters this room; run it unchanged
```

`play.js check` and Damian: he wanders from 49,14 and is on `tools/wanderers_known.json` as
`"Sendai 49,14 Damian": "shuts the way through 48,13"`. The new door makes 50,12 and the four cells round it
doorway cells, which wanderers keep off, so his reason should not change (worked out by hand: no other cell of
his box cuts the landing). If `check` reports him with another reason, do not edit the known list to suit:
report it in the summary.

`python3 tools/shopfronts.py` must list `Sendai  sendai-zuihoden  door (50, 12)  open -> <KEY> (zuihoden)` and
end `0 problem(s)`. `node tools/play.js lint <KEY>` and `lint Sendai` report nothing.

In `play.js`: `goto Sendai 50 13`, `move n` (in, at 9,9), `move n` three times, `move n` again makes the
offering; `move s` back to the mat walks out to Sendai 50,13. `play.js reset` afterwards.

In a browser (`node tools/browser/serve.js start`, `?notitle=1&nointro=1`), desktop and a phone size (`?touch=1`,
upright and on its side), with real keys and touches: from the foot of the steps (Sendai 50,20) walk up to the
door and in; make an offering (the wallet drops ¥5); bump the statue from beside the box, the case and the
armour; walk behind the armour's helmet on (12,6) and see the player is not lost; walk out. Once more with
`?tod=night`: the room is dim, the candles breathe, the statue can still be made out. Screenshots to
`/work/media/`: the door from the landing, the room by day and by night at desktop size, the room on the phone
both ways. `node tools/browser/serve.js stop` before finishing.

## Risks and open questions

- **The branch must hold master** (top of this file). Without #532 nothing can be checked in a browser.
- **#487 changes the key's form**, not this design: the tests, docs and summary never name the key. If #487
  lands after this, its rename script covers the room like any other.
- **#516 to #518 (the other parts of #499) edit the same tables** (`SHOP_DOORS`, `FRONTS`, `SHOP_TYPES`,
  `SHOP_BUILDERS`, the flavour rules, the survey table). After a merge of master, re-run the map commands above
  instead of merging `config.json` or `tiled/` by hand (palette indices are appended in landing order).
- **A dark room at night.** Black lacquer under the lantern-night grade may leave the statue hard to see. Tune
  the altar's glow (`a` up to 0.8, `r` up to 2.2) on the night screenshot before touching the art; the test
  bounds allow it.
- **The art is specified, not drawn.** Lacquer must stay under the half rule (two tones in alternate rows); the
  statue is about 20px wide at half size, so if it does not read as a seated man in a cap, narrow the door
  leaves and give him the room. The crescent must stay inside the armour's one cell.
- **The floor is the Izakaya's boards.** If the room reads as a bar on the screenshots, the fix is a
  `zuihoden-in-floor-a` / `-b` pair of dark polished boards in the same section and one line of the builder
  (and of tests 2 and 5); not done up front, since the boards are what gives the black pieces their contrast.
- **The offering shares the temple's blessings** ("Safe travels, wherever the next train goes."). That is the
  pagoda's choice too; lines of its own would need a `TempleVisit` change and are left out.
- **Portrait phone after a shop door**: #509 (open) shrinks the game to a band there. If it is still open when
  this is checked, the upright phone screenshot inside the room shows that bug, not this change: say so, and
  check the room on the phone's side.
- **Sendai's rebuild (#219)** may move the hall. The door is found by its sprite, so
  `generate_houses.py --shops Sendai` after the rebuild reopens it wherever it stands; test 1's cells then move
  with it.
