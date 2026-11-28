# Osaka: fronts, Tsutenkaku, labels, districts and dated posts on the new ground (#397)

## Context

Part 2 of 3 of #277. Part 1 (#396) rebuilt Osaka's ground (`gamev2/tools/generate_osaka.py`, 50x46, the
town of the stitched `KansaiCity`): grey brick to row 16, boardwalk rows 17-19, canal 20-22, quay 23,
Canal-side Avenue 24-28 with one signalled crossing on columns 23-26, retro paving 29-43. On it stand only
the station, the office block, the Devhouse, Don Takote, the arch, the wheel and the placeholder tower;
Shinsekai is an empty square. `generate_osaka_art.py` already draws Osaka's own fronts and props
(`assets/sprites/osaka-*.png`), but only the two ground families are registered and none is on the map.

Outcome: Dotonbori's north bank is a row of fronts with a railed boardwalk and a boat pier; the Shinsekai
gate stands at the south end of the crossing; Tsutenkaku is the house-look `osaka-tsutenkaku_0_0`; a row
of fronts stands either side of it over a lantern-lit plaza. Three new labels, two districts that follow
the ground, and Dylan's posts 590 and 681 re-homed off cells that fronts now take. **The ground, the
avenue, the canal and the seams of #396 do not change.** Front doors are stamped sealed: the shop rooms
are part 3 (#398). Room touched: `Osaka` only.

The source is Stage E of `docs/workshop/219-city-redesign-plan-from-the-210-audit-ne.md` as amended by
`gamev2/docs/landmarks-and-towns.md` ("Osaka (#277): a browse": the avenue stays, the south-bank row of
fronts has no site, Shinsekai is rows 29-44, "#277's design picks which south-side sprites fit").

## Approach

Edit the placement blocks of `generate_osaka.py`, give each placed piece a prefab, register the placed
families from the art tool, and regenerate. Everything below was built as a blockout in a scratch copy and
looked at in headless Chromium, day and night, desktop and phone (pictures on the pull request). There:
the five checks pass (587 unit tests, **no existing test edited**), `play.js lint Osaka` 0 errors 0
warnings, `rehearse_blog.py` 313/313, the browser regression 39/39, `check_distinct.py` Kansai
0.06 / 0.25 / 72% (today 0.07 / 0.31 / 58%), no city worse.

Decisions, where the ticket and the ground of #396 disagree (the ticket's cells are Stage E's, written
before the amendments):

1. **South-side picks.** `osaka-gyoza-izakaya` and `osaka-dragon-ramen` (part 3 wires it to the venue
   `ramen`) join Shinsekai's row; `osaka-sign-tower-a` book-ends the north bank at (45,10), where two shrubs
   stood. `osaka-sprinter-billboard` (6 wide) and `osaka-sign-tower-b` have no site and stay unplaced.
2. **No takoyaki stand.** `tests/roads-waterways.test.js` (#241) and `tests/views.test.js` (#242) hold the
   wheel's 12x12 box to the colliders of its legs and gondola, cells (37..40,16..19) open and (39,17)
   reachable; the stand at (37,13) is solid on (37..40,16). The ticket places it "only if a cell can be
   spared": none can. `osaka-takoyaki-stand` stays unplaced.
3. **The pier is at (11,17), not (14,17)**: at (14,17) its BOAT sign covers Don Takote's door front
   (15,17). Wherever it stands on the three-row boardwalk, its sign row (row 17) is the only way past it
   (rows 18-19 are its booth, row 19 the rail elsewhere): at (11,17) the walk-behind cells (11..13,17) are
   the one way from the street to the Devhouse door (10,16) and the office block's (5,17). The occlusion
   fade shows the player through the booth there (checked in the browser, by day); the test and the walk
   below hold that way open. Label stand `(3,1)` -> (14,18), in the open beside the gate (13,19); the
   ticket's `(2,1)` is inside the pier's own box, which `find_spots` rejects as behind the sprite.
4. **The rail's gap is columns 32-44**, not 33-44: the gondola is solid on (33..34,17..18), so column 32 of
   row 19 is the boardwalk's only way east past it.
5. **The gate** is at the ticket's (22,25): posts (22,28), (26,28), gateway (23..25,28), its sign over the
   crossing. Its label stands at `(-2,4)` -> (20,29), on Shinsekai's paving, not at the ticket's (24,24):
   a label belongs to the district that holds its stand, and (24,24) is the head of the crossing.
6. **Districts follow the paving**: `dotonbori` (2,9,47,28) stand (31,18); `shinsekai` (2,29,47,44) stand
   (20,40). The ticket's split at rows 30/31 was for a south-bank row of fronts that no longer exists; the
   avenue (24-28) goes to Dotonbori so nobody on it is in no district.
7. Posts 754 and 764 are Himeji's and Nara's now (`dates-trips.test.js` already says so): only 590 and
   681 are re-homed. `generate_tsutenkaku` stays in `ART_TOOLS`: the placeholder PNG and
   `landmark-placeholders.test.js` stay.

## Changes

All paths under `gamev2/`.

### `tools/generate_osaka_art.py`

- `PLACED` gains the 25 families placed below: `osaka-crab-restaurant`, `-okonomiyaki-front`,
  `-sign-tower-a`, `-gyoza-izakaya`, `-dragon-ramen`, `-oni-kushikatsu`, `-retro-arcade`,
  `-shogi-parlour`, `-shooting-gallery`, `-tachinomi`, `-shinsekai-arch`, `-tsutenkaku`, `-boat-pier`,
  `-canal-rail`, `-canal-rail-post`, `-neon-lanterns`, `-shinsekai-lanterns`, `-queue-rope`, `-menu-board`,
  `-beer-crates`, `-lucky-idol`, `-fugu-lantern`, `-fugu-sign`, `-gacha-row`, `-gacha-single`.
- `main()` registers by family name and passes the night glows the pieces already carry:
  ```python
  art_register.register({k: im for k, im in built.items() if art_register.name_of(k) in PLACED},
                        {k: m['lit'] for k, m in META.items() if m.get('lit')})
  ```
  (`rsplit('_', 1)[0]` does not match a `_0_0` key; the `-lanterns` keys get DayNight's halo through
  `art_register.LAMP`, no spots.)
- `LOOK_UP = {'osaka-tsutenkaku': 0}`, written after `register` the way `generate_fukuoka_art.py:761` does
  (`cfg['game']['lookUp']['sprites'].update(LOOK_UP)`, `indent=2, sort_keys=True`). The old `tsutenkaku: 0`
  entry stays.
- Docstring: the placed families, that prefabs now exist, that `tsutenkaku_0_0` is no longer on the map.
- The tool re-encodes every `osaka-*.png` with the same pixels: after running it,
  `git checkout -- assets/sprites` (no PNG changes in this ticket).

### `tools/make_prefabs.py` (Osaka section, by `'tsutenkaku'`)

- `'tsutenkaku'`: its sprite becomes `'osaka-tsutenkaku_0_0'`; `w`, `h`, colliders unchanged.
- New prefabs, colliders as the art tool's manifest (`building(w, h, door, roof)` is one `<name>_0_0` on
  Collidables, solid below the top `roof` rows, door on the bottom row):

  | Prefab | Spec |
  |---|---|
  | `osaka-crab-restaurant`, `osaka-gyoza-izakaya`, `osaka-dragon-ramen` | `building(4, 5, door=1)` |
  | `osaka-oni-kushikatsu` | `building(4, 5, door=2)` |
  | `osaka-retro-arcade` | `building(4, 5, door=2)` (not the manifest's `roof=3`: see Review 1) |
  | `osaka-okonomiyaki-front`, `osaka-shogi-parlour`, `osaka-tachinomi` | `building(3, 4, door=1)` |
  | `osaka-sign-tower-a` | `building(3, 7, door=1)` (not the manifest's `roof=4`: see Review 1) |
  | `osaka-shooting-gallery` | 3x4, solid rows 2-3, no door |
  | `osaka-boat-pier` | 3x3, solid (0,1), (1,1), (0,2), (1,2) |
  | `osaka-shinsekai-arch` | 5x4, solid (0,3), (4,3) |
  | `osaka-neon-lanterns` | 1x3, solid (0,2) |
  | `osaka-shinsekai-lanterns`, `osaka-gacha-single` | 1x2, solid (0,1) |
  | `osaka-gacha-row` | 2x2, solid (0,1), (1,1) |
  | `osaka-lucky-idol` | 2x3, solid (0,2), (1,2) |
  | `osaka-fugu-lantern` | 2x3, solid (0,2) |

  The dict ones are `dict(w=, h=, sprites=[('Collidables', 0, 0, '<name>_0_0')], colliders=[...], doors=[])`.
  The 1x1 pieces need no prefab (`b.prop`).

### `tools/generate_osaka.py`

Unchanged: everything #396 wrote (ground, road, crossing, signals, canal, deck, fingerposts, seams,
garden, fence), the station, `highrise-blue` (3,7), `devhouse-osaka` (9,10), `discount-store` (13,9),
`dotonbori-arch` (21,12), `WHEEL`, `BOARDING` and its `b.prop` line (a test greps both), the arch and
bridgehead `lantern-red`, `scooter-grey` (18,17), `TOWER = (21, 23 + S)` and `b.stamp('tsutenkaku', *TOWER)`.

Removed: `lantern-red` (8,16), (12,16); `vending-white` (18,13), `vending-red` (19,13); `lamp-blue`
(11,18), (16,18), (31,18), (46,18); `shrub-small` (46,10), (46,13); `bicycle-blue` (13,17),
`bicycle-orange` (14,17); `utility-pole` (19,16); the plaza's `lantern-red` (19, 35+S), (30, 35+S) and
its four `lamp-blue` (`for x in (8, 13, 36, 41)`).

Added (stamp cell = top-left; every front `seal=True`, the default):

| Piece | Cell | Notes |
|---|---|---|
| `osaka-neon-lanterns` | (8,14), (12,14) | feet row 16, where the red lanterns stood |
| `osaka-okonomiyaki-front` | (18,13) | door (19,16) |
| `osaka-crab-restaurant` | (29,12) | door (30,16) |
| `osaka-sign-tower-a` | (45,10) | door (46,16) |
| `lamp-blue` | (9,18), (47,18) | none between the crab and the wheel: (32,17..19) is the way east |
| `osaka-menu-board_0_0` (`b.prop`) | (20,17), (18,37) | |
| `osaka-boat-pier` | (11,17) | gate cell (13,19) open |
| canal rail (`b.prop`, row 19) | cols 2-10, 14-20, 29-31, 45-47 | per run: `osaka-canal-rail-post_0_0` on the first cell, every third and the last, else `osaka-canal-rail_0_0`; none on the pier (11-13), the deck (21-28) or under the wheel (32-44) |
| `osaka-shinsekai-arch` | (22,25) | feet row 28 |
| `osaka-oni-kushikatsu` | (4,33) | door (6,37) |
| `osaka-beer-crates_0_0` (`b.prop`) | (8,37), (43,37) | |
| `osaka-shogi-parlour` | (9,34) | door (10,37) |
| `osaka-gacha-row` | (12,36) | |
| `osaka-gyoza-izakaya` | (14,33) | door (15,37) |
| `osaka-retro-arcade` | (32,33) | door (34,37) |
| `osaka-gacha-single` | (36,36) | |
| `osaka-shooting-gallery` | (37,34) | |
| `osaka-tachinomi` | (40,34) | door (41,37) |
| `osaka-fugu-sign_0_0` (`b.put('Tops', ...)`) | (42,35) | hangs off the tachinomi, no collider |
| `osaka-dragon-ramen` | (44,33) | door (45,37) |
| `osaka-queue-rope_0_0` (`b.prop`) | (46,38), (47,38) | beside the ramen door front (45,38) |
| `osaka-shinsekai-lanterns` | y=30: x 10, 18, 31, 39; y=41: x 8, 13, 19, 30, 36, 41 | feet rows 31 and 42 |
| `osaka-lucky-idol` | (10,39) | feet row 41 |
| `osaka-fugu-lantern` | (38,39) | feet row 41 |

Shinsekai's fronts have their feet on row 37 (`FEET = 37`, stamp y = `FEET - h + 1`): west block columns
4-18, east block 32-47, the tower's walks on columns 18-21 and 28-31, the plaza rows 38-43. Update the
docstring (the fronts are here; the regeneration list below).

### `tools/blog_to_npc.py` (`LANDMARKS`, Osaka rows)

```python
('osaka-tsutenkaku_', 'Tsutenkaku Tower', (5, 14)),      # the plaza in front of it   (was 'tsutenkaku_')
('osaka-boat-pier_', 'the Dotonbori boat pier', (3, 1), {'rooms': ('Osaka',)}),
('osaka-shinsekai-arch_', 'the Shinsekai gate', (-2, 4), {'rooms': ('Osaka',)}),
('osaka-crab-restaurant_', 'the crab sign', (0, 5), {'rooms': ('Osaka',)}),
```
The arch, wheel and discount-store rows are unchanged.

### `tools/districts.py`

Osaka: `dotonbori` bounds `(2, 9, 47, 28), stand=(31, 18)`; `shinsekai` `(2, 29, 47, 44), stand=(20, 40)`.
Descriptions: Dotonbori names the boat pier and the crab sign and drops "ramen queues" (the ramen front is
in Shinsekai); Shinsekai names its gate, gyoza and ramen. `UNCOVERED` keeps post 636 (#382).

### `tools/check_distinct.py`

`LANDMARK_ART` (it is used with `.match`, so `tsutenkaku` does not cover the new key): after `tsutenkaku|`
add `osaka-(tsutenkaku|crab-restaurant|okonomiyaki-front|sign-tower-|gyoza-izakaya|dragon-ramen|oni-kushikatsu|retro-arcade|shogi-parlour|tachinomi|shooting-gallery|shinsekai-arch|boat-pier)|`
— building prefixes only, as Asahikawa's comment there says. Do not run `--update`.

`tools/check_generators.py:115`: the comment on `generate_osaka_art` (it registers the placed families now).

### Regenerate (from `gamev2/`, in this order)

```bash
python3 tools/generate_osaka_art.py && git checkout -- assets/sprites
python3 tools/make_prefabs.py
python3 tools/generate_osaka.py
python3 tools/districts.py
python3 tools/blog_to_npc.py --rehome Dylan 2025-11-03 "Osaka · the Dotonbori boat pier" \
                             --rehome Dylan 2025-11-07 "Osaka · Dotonbori (area)"
python3 tools/districts.py
python3 tools/config_to_tiled.py Osaka
python3 tools/make_worldmap.py --pil
```

Expected: 590 (17,35) -> (14,18); 681 (30,17) -> (31,18). Run `--dry-run` first. **If #382 has landed**
(fetch `origin/master`), the posts it moved to Lake Biwa are no longer Osaka's: skip their re-home and
their assertions; if it has not, #382 re-checks these cells.

### Tests: new `tools/tests/osaka.test.js`

Same shape as `roads-waterways.test.js` (`module.exports = ({ test, assert, game, realConfig }) => …`):

1. **No road or sakura beyond the avenue**: every `road-*` / `crossing-*` tile of `rooms.Osaka` is on rows
   25-27; exactly two `traffic-light_0_0`; no key matching `^sakura|^house-|^highrise-(apartment|glass)|^osaka-(wheel-mall|takoyaki-stand)`;
   `tsutenkaku_0_0` is not placed and `osaka-tsutenkaku_0_0` is at (21,29); `game.lookUp.sprites['osaka-tsutenkaku'] === 0`.
2. **Fronts on their rows**: each front of the table above has its sprite at its cell and its door cell in
   Colliders (sealed); the feet of the north fronts are on row 16, Shinsekai's on row 37.
3. **The rail and its gaps**: row 19 holds a rail or post on exactly columns 2-10, 14-20, 29-31, 45-47;
   (13,19) and (32..44,19) are open; with (29,17) and (31,18) taken as occupied (the two posts that can
   stand there), (39,19) is reached from (28,18) through rows 17-19 only.
4. **Nothing walkable behind the tower**: (22..27, 30..37), the garden of #396, are all in Colliders; the
   gateway (23..25,28) is open. **No deep pockets**: every building front placed here walks behind at most
   its top two rows (for the sign tower, (45..47,12..16) and for the arcade (32..35,35..37) are Colliders).
5. **The way west past the pier**: (10,17) and (5,18) are reached from the main street (24,17) through
   rows 9-19 without the road; (11..13,17) are open.
6. **Posts** (`Trips.membersByRoom`, as `dates-trips.test.js:344`): Dylan `Osaka 14,18` on 2025-11-03 and
   `Osaka 31,18` on 2025-11-07; `Osaka 39,19` on 2025-11-02 and -04, `Osaka 14,6` on 2025-11-05; no dated
   Osaka state stands on a collider.
7. **Districts and labels**: `config.districts.Osaka` has the two bounds and stands above, `dotonbori`'s
   `spots` are the store, the arch, the pier, the wheel and the crab sign, `shinsekai`'s are
   `Tsutenkaku Tower` and `the Shinsekai gate`.

`tools/test_blog_to_npc.py`: next to the Osaka label checks, assert `find_spots` gives
`Osaka · Tsutenkaku Tower` (26,43), `· the Dotonbori boat pier` (14,18), `· the Shinsekai gate` (20,29),
`· the crab sign` (29,17), `· the Dotonbori ferris wheel` (39,19).

`roads-waterways.test.js:22`: the assertions pass as they are; correct its comment (the gate's east post
(26,28) now stands beside the signal on (27,28); the way round both is still row 29).

### Docs (`gamev2/docs/`)

- `landmarks-and-towns.md`: the landmark table (Tsutenkaku is `osaka-tsutenkaku_0_0`, by
  `generate_osaka_art.py`; the placeholder is drawn but unplaced; add the gate, the pier, the crab sign);
  the Osaka bullet ("the fronts on it come with #397" becomes what stands where); "Osaka (#277): a
  browse" (the picks and the seven decisions above; part 2 built); the posts table (590, 681 done).
- `buildings-and-street-props.md`: the Osaka fronts and props (keys, sizes, cells), that the street
  vending machines, bikes and pole went, the rail and its gaps; `Glows` for the lit fronts.
- `ambient-traffic.md`: the pier and the rail stand on the bank (rows 17-19); the canal's cells are still
  all water and nothing is moored.
- `generators-and-checks.md`: what `generate_osaka_art.py` registers (and `LOOK_UP`); `generate_tsutenkaku`
  stays an art tool for the unplaced placeholder; Kansai's numbers.
- `blog-pipeline.md` (re-homing history): 590 and 681. `hud-input-touch.md:203` needs no edit.

## Data and interfaces

- `config.json`: `tilePalette` appended (25 keys; nothing reordered; `tsutenkaku_0_0`, `vending-*`
  etc. stay as entries); `spriteMetadata` / `tileNames` for the registered `osaka-*` keys (with `glow`
  where the art has it); `game.lookUp.sprites['osaka-tsutenkaku'] = 0`; `rooms.Osaka` layers;
  `districts.Osaka`; Dylan's two dated states. `tiled/osaka.tmj`, `tiled/prefabs/*.tmj` (18 new, 1
  changed), `assets/map`.
- No change to room size, transporters, seams, `waterways`, `stations`, `cities`, `devhouse.world`,
  `tools/kansai.py`, any interior, any `src/` file, or any PNG.
- For #398, the sealed door cells: okonomiyaki (19,16), crab (30,16), sign tower (46,16), kushikatsu
  (6,37), shogi (10,37), gyoza (15,37), arcade (34,37), tachinomi (41,37), ramen (45,37).

## Tests

From `gamev2/`, all green before returning:

```bash
node tools/test_game.js && python3 tools/test_blog_to_npc.py && node tools/play.js check
python3 tools/check_generators.py && python3 tools/sync_cities.py --check
node tools/play.js lint Osaka          # 0 errors, 0 warnings
python3 tools/rehearse_blog.py
python3 tools/check_distinct.py        # Kansai not worse than the baseline; no --update
python3 tools/districts.py --coverage  # only post 636 in no district
node tools/play.js render Osaka /work/media/osaka.png   # look at it
REGRESS_TIME_SCALE=4 PORT=<port> node tools/browser/regress.js   # 39/39 (tools/browser/README.md)
```

Then play it in the browser (`?notitle=1&nointro=1&date=2025-11-16`, day and `&tod=night`) at 1280x960,
844x390 and 390x844 with real keys and touches: station -> arch -> along the boardwalk past the crab to
the wheel and a turn on it -> back west along the boardwalk behind the pier's sign to the Devhouse
door and the office block's (the booth fades over the player) -> back, over the bridge and the crossing, through the gate -> round the tower
both sides -> every front's door bumped (sealed) -> Himeji and Nara seams. Talk to Dylan on 2025-11-03
(pier) and 2025-11-07 (by the crab), Bailey on 2025-11-16 (tower). Screenshots to `/work/media/`.

## Risks and open questions

- **#382** re-homes 568, 590, 615, 636, 681 to Lake Biwa; whichever lands second re-checks the cells (see
  Regenerate). **#296 / #300 / #347** redraw sprites with keys and sizes kept: no conflict beyond a rebase.
- Map data is serial: `config.json`, `tiled/osaka.tmj`, `tiled/prefabs/`, `assets/map`. Generator, config,
  tmj, `check_distinct.py`, the re-homes and the tests land in one commit.
- Row 35 behind the two-row roofs of the 3x4 fronts, and (12..13,36) behind the gacha row, are walkable;
  the occlusion fade covers it (`docs/occlusion.md`). If it reads badly in the browser, close them with
  `b.solid`, not by moving fronts.
- The gate's sign hangs over the crossing's south half and fades over the player; the look-up at the tower
  now also runs for `osaka-tsutenkaku`. Both looked right in the blockout; check them on the phone sizes.
- The deviations from the ticket's literal cells (decisions 2-6) are the design's; the owner can ask for
  the ticket's cells for the gate label and the district split without anything else moving.

## Review

Design review (#397). I rebuilt the design as a blockout in a scratch worktree, exactly as written above, and
its claims hold. After the regenerate steps: `play.js lint Osaka` gave 0/0, `test_game.js` 587 passed,
`test_blog_to_npc.py` ok, `play.js check` clean, `check_generators.py` all ok, `sync_cities.py --check` in
sync. The re-homes moved 590 to (14,18) and 681 to (31,18). The districts' spots are as test 7 says, and
`districts.py --coverage` puts only post 636 in no district. I also checked the prefab specs against the art
tool's manifest (`META` solid/door/walk and the PNG sizes), and the tower's box for walkable cells drawn
over (columns 21 and 28 are transparent).

1. **The sign tower and the arcade hid the player in deep pockets.** The table took the art manifest's
   `roof=4` for `osaka-sign-tower-a` and `roof=3` for `osaka-retro-arcade`. That left (45..47,10..13), a
   3x4 block behind a fully opaque sprite reached from (44,10..13), and (32..35,33..35), a 4x3 block
   reached from row 32, open. `building()`'s own docstring explains why the house convention is two rows:
   deeper pockets hid the player. Both sprites are opaque at rows 2-3 (alpha 0.84-1.0), so colliders there
   are not invisible walls. **Fix:** plain `building(...)`, two-row roof, and test 4 holds it. **Adopted:**
   re-run on the blockout with lint 0/0, 587 passed, `play.js check` clean and `check_generators` ok.
   Nothing else moves: the alleys at columns 36 and 44 stay open.
2. **Decision 3's reason did not hold.** The pier was moved off (14,17) because its sign covered a door
   front, but at (11,17) the sign covers (11..13,17). That is the only way from the street to the Devhouse
   door and the office block's door: row 18 there is the booth, row 19 the rail, row 16 the fronts. No cell
   on the three-row boardwalk avoids this. I considered (11,16), with the sign over the fronts' feet and the
   rail opened in front of it. It hides the bottom of the Devhouse and of Don Takote, and the neon lantern
   at (12,14) has to go. I also considered (6,17), over the office block's base, but then the office door
   is reached only by the alley down column 2. **Fix:** keep (11,17), state the reason honestly, hold the
   way open in a test (new test 5) and walk it in the browser. **Adopted.** In the browser at 1280x960, by
   day, with the player at (12,17), the booth fades and the player shows through it
   (`/work/media/osaka-review-pier-fade.png`).
3. **The gate's sign over the crossing.** The player is drawn behind it on rows 25-26 of the crossing
   (alpha up to 0.9), the same fade as the arch over the main street. Osaka has no ambient cars (the avenue
   is walkable floor, `ambient-traffic.md`), so nothing else passes under it. **No change**, beyond the phone
   check already in Risks.
4. **The ticket's 754/764 re-homes and its `dates-trips.test.js` edits.** I checked them:
   `dates-trips.test.js:364-365` already has 754 at Himeji (12,8) and 764 at Nara (35,10), so decision 7
   stands. **No change.**
5. **Shinsekai's stand moves from (22,40) to (20,40).** This fixes an existing fault: (22,40) is one of the
   tower's colliders (row 11 of the prefab, columns 1-6). **No change**; worth a line in the doc edit.
6. **The (22,38) and (27,38) corners of the tower's deck.** They are open and drawn over at alpha 0.16, the
   edge of the deck's skirt. That is too faint to hide a player, and it is unchanged from #396. **No change.**
