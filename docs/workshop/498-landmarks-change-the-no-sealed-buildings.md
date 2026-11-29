# 498: landmarks open too — the rule, the survey of the sealed ones, and a landmark as a front like any other

All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `ebf342c9`. Read from the
code; the survey below was counted on the committed `config.json` with a throwaway script and
`node tools/play.js reach` / `inspect`, and the sprites were looked at. Nothing was prototyped.

## Context

The owner answered #436: every landmark opens, each into an interior that fits it. Three things still say
the opposite: the standing rule in `docs/working-on-issues.md:62-63` ("except landmarks, which stay
sealed"), sentences in `docs/landmarks-and-towns.md`, and `LANDMARK` in `tools/shopfronts.py:47` ("looked
at, not entered"), which six `FRONTS` rows use as a lasting reason.

Outcome of this part (1 of 5): the rule and the docs say landmarks open; one table in
`docs/landmarks-and-towns.md` lists every landmark building that is still shut, with its room, door cells
and a proposed interior, for #499-#502 to work from; `FRONTS` holds every one of them as "no interior yet",
and a landmark's row turns into `interior='<key>'` exactly as a shop's does. Nothing is opened: no
`config.json` or `tiled/` change.

## Approach

**Nothing in the audit knows what a landmark is**, so there is no special case to remove: `survey`,
`problems`, `table_problems` and `generate_houses.py --shops` treat a `FRONTS` family by its row alone.
`LANDMARK` is only a reason string. So "accept a landmark with `interior=`" is three small things:

1. `LANDMARK` stops being a lasting reason and becomes a waiting one (`no interior yet: ...#436`), which is
   the documented form for a front waiting for its interior (`docs/generators-and-checks.md:106-107`).
2. The landmarks the audit cannot see (no door point in their prefab) get the by-hand row the docstring
   asks for (`shopfronts.py:23-26`), so `shut=LANDMARK` rows are the code's list of sealed landmarks, and a
   test holds the docs table to it.
3. One gap is closed. A later part may open a landmark with a generator of its own instead of a shop floor
   (a lift to a deck, as `roomgen.DECK_DOORS` does for Fukuoka Tower). Its sprite then joins
   `roomgen.OWNED_DOORS`, `survey` stops looking at it (`OTHER_KINDS`), and a left-over `shut=LANDMARK` row
   would pass unnoticed. `table_problems` gets a line for a row whose sprite is in `OTHER_KINDS`.

A landmark that opens through `--shops` needs what any front needs (`SHOP_DOORS`, `SHOP_TYPES`, a layout or
a builder, the `FRONTS` row). No generator change is needed for one that sells nothing: a `SHOP_BUILDERS`
builder makes the room itself and may leave `shopMenu` out (`build_bar`, `generate_houses.py:560-579`, is
the shape; only `build_shop` uses the list). The docs say so.

**The table is a to-do list**: a row leaves it in the change that opens its landmark (the test fails
otherwise). The permanent list of landmarks stays the "Featured locations" table.

`asahikawa-station-front` is a landmark building too (a `LANDMARKS` row, a hall with two drawn doors). It
is in the table, but its `FRONTS` row keeps #446's reason: this ticket does not overrule that one (see
Risks).

## Changes

### `tools/shopfronts.py`

- `LANDMARK = 'no interior yet: a landmark, interior due in #436'`.
- Docstring: in the `dict(shut=...)` paragraph (lines 19-22) take `LANDMARK` out of the lasting reasons
  ("what the building is (a sign tower, no door drawn), or `no interior yet` and the issue that gives it
  one; `LANDMARK` is that for a landmark, #436"). Add to the "audit fails on" list: a row whose sprite is
  another kind of interior's (`roomgen.OWNED_DOORS`). One sentence: a landmark is a front like any other,
  the ones still shut are listed in `docs/landmarks-and-towns.md` "Sealed landmarks".
- `FRONTS`: the six existing `shut=LANDMARK` rows stay as they are. Add ten by-hand rows, each
  `dict(shut=LANDMARK)`, in the file's by-town grouping: `sapporo-tv-tower` (Sapporo),
  `shirakawa-gassho-small` (Shirakawa-go), `osaka-tsutenkaku` (Osaka), and new comment groups for
  `tokyo-tower` (Tokyo), `himeji-keep`, `okayama-keep`, `nara-daibutsuden`, `biwa-hikone-keep` (Kansai),
  `sfb-pyramid`, `sfb-spire` (San Franbourne). Comment on the new ones: no door point in the prefab, so the
  audit cannot see them. `asahikawa-station-front` is not touched.
- `table_problems`: after the two `SHOP_DOORS` lines, add
  `f'{family}: has a row, but its door is another kind of interior\'s (roomgen.OWNED_DOORS): take the row out'`
  for each `family in fronts` with `f'{family}_0_0' in OTHER_KINDS`. (No committed row is in `OTHER_KINDS`
  today: checked.)

### `docs/working-on-issues.md` (lines 62-63)

Replace the bullet with: "Only real places. No sealed buildings: every building a player can walk up to
opens into something, landmarks included (#436): each gets an interior that fits it (a shop floor, a lobby,
an exhibit room). The landmarks still shut are listed in `landmarks-and-towns.md`, "Sealed landmarks"."

### `docs/landmarks-and-towns.md`

- Line 429 (Himeji) and line 464 (Okayama): "the keep is looked at, not entered" becomes "the keep is
  still shut (see "Sealed landmarks")". Lines 1366-1368 (Tower lobbies): landmark towers "are landmarks and
  stay sealed - but Fukuoka Tower..." becomes "are not towers here: each gets an interior of its own, as
  Fukuoka Tower has (...), and the ones still shut are in "Sealed landmarks"". Then
  `grep -n -i "looked at\|stay sealed\|stays sealed\|not entered" docs/*.md` and fix any other sentence
  that states the old rule for a landmark.
- A new section, placed just before "### Districts" (line 135):
  `### Sealed landmarks: the survey (issues #436, #498)`. Content, in this order:
  1. Two sentences: the rule changed (#436); this table is every landmark building still shut, and what
     #499-#502 work from. A row leaves the table in the change that opens its landmark; `FRONTS` in
     `tools/shopfronts.py` holds the same list (`shut=LANDMARK`), and `shopfronts.test.js` holds the two
     together.
  2. The table below. The test parses it: the first cell is exactly one backticked sprite family, the
     second exactly one backticked room key.
  3. "How it was made" (so it can be re-run): the `shut=LANDMARK` rows of `python3 tools/shopfronts.py`;
     every `LANDMARKS` row of `tools/blog_to_npc.py`, by what its sprite is; and, for every outdoor room,
     every sprite two cells by three or larger on its layers, whether a transporter stands on or under it,
     and whether the cell in front of its door can be walked to (`node tools/play.js reach <Room>`,
     `inspect <x> <y>`). Coordinates are the room's own; `+(dx,dy)` is from the sprite's top-left cell and
     survives a town rebuild.
  4. "Looked at and left out", the list below.

| Sprite | Room | Building, at | Door cells | Door today | Proposed interior | Part |
|---|---|---|---|---|---|---|
| `sapporo-akarenga` | `Sapporo` | the red-brick government hall, 7x6 at (2,11) | (5,16) `+(3,5)` | prefab door | the hall inside: a red-carpet stair, portraits, a Hokkaido history exhibit; nothing sold | #499 |
| `sapporo-clock-tower` | `Sapporo` | 5x8 at (37,11) | (39,18) `+(2,7)` | prefab door. The blog spot `the Sapporo Clock Tower` stands in front of it, (39,19): move the `LANDMARKS` cell `(2, 8)` aside first, or `generate_houses.py` skips the door | the clock museum: the clockwork in a case, exhibit boards, the hall's benches | #499 |
| `sapporo-tv-tower` | `Sapporo` | 6x13 at (47,17) | (49,29), (50,29) `+(2,12)`, `+(3,12)` | drawn, no door point. The blog spot `the Sapporo TV Tower` stands at (50,30), in front: move it | a lift up to an observation deck over Odori Park (as Fukuoka Tower's `Deck`), a souvenir counter | #499 |
| `sendai-zuihoden` | `Sendai` | 7x5 at (47,8) | (50,12) `+(3,4)` | prefab door | Date Masamune's mausoleum: black lacquer and gold, his seated statue, an offering box; nothing sold | #499 |
| `toyama-glass-museum` | `Toyama` | 6x6 at (35,13) | (37,18), (38,18) `+(2,5)`, `+(3,5)` | prefab doors (a pair) | a gallery: a timber-louvred atrium, glass works on plinths, a reception desk | #499 |
| `toyama-port-tower` | `Toyama` | 3x7 at (36,2) | (37,8) `+(1,6)` | prefab door | a stair up to a lookout room over the port and the Tateyama range | #499 |
| `shirakawa-gassho` | `Shirakawago` | 5x5 at (17,6) and (18,23) | (19,10); (20,27) `+(2,4)` | prefab door. The second has no cell in front: (20,28) is a maple of the south border, so it needs a town edit or stays the one house that is only looked at | a farmhouse museum: an irori hearth on boards, farm tools, the ladder to the silkworm loft | #499 |
| `shirakawa-gassho-small` | `Shirakawago` | 4x4 at (17,15), (26,7), (28,14) | (18,18) or (19,18); (27,10) or (28,10); (29,17) or (30,17) `+(1,3)` or `+(2,3)` | drawn across the two middle cells, no door point (also a doorless building for #479's sweep) | a lived-in farmhouse: a home round an irori (`home-irori`) | #499 |
| `asahikawa-station-front` | `Asahikawa` | the glass hall, 10x5 at (28,5) | (32,9), (33,9) `+(4,4)`, `+(5,4)` | prefab doors (a pair). Its `FRONTS` reason is #446's (no train stops), not `LANDMARK` | a concourse with no platform: benches, a shut ticket gate, a kiosk, a board with no departures | #502 |
| `tokyo-tower` | `Palace` | 8x15 at (8,6); its bottom three rows are Park's rows 0-2 (`tokyo-tower-feet`) | Palace (11,18), (12,18) `+(3,12)`, `+(4,12)`, which are Park (11,0), (12,0): the waist between the legs | not drawn. A road runs under the legs (Park row 1), and #504 moves the tower: take the cells from its new site | a lift up to the main deck and a gift room (#500) | #500 |
| `osaka-tsutenkaku` | `Osaka` | 8x13 at (21,29) | (24,40), (25,40) `+(3,11)`, `+(4,11)`: the back of the archway, entered from (24,41), (25,41) under it | not drawn (the archway is see-through: `landmark-placeholders.test.js`) | a lift up to the deck, Billiken on it to bump | #501 |
| `himeji-keep` | `Himeji` | 10x8 at (8,0) | (13,7), (14,7) `+(5,7)`, `+(6,7)`, under the main keep | not drawn (the stone base) | the keep's ground floor: a dark timber hall, armour and weapon racks, a stair to a lookout | #501 |
| `okayama-keep` | `Okayama` | 8x7 at (14,12) | (17,18), (18,18) `+(3,6)`, `+(4,6)` | drawn across the two, no door point. No cell in front: row 19 is the moat's bank (solid, a fishing cell), the court is east of the keep, (22..23, 14..20): it needs a landing or a town edit | a display floor (armour, a palanquin) and a stair to a lookout over Korakuen | #501 |
| `nara-daibutsuden` | `Nara` | 12x8 at (31,2) | (36,9), (37,9) `+(5,7)`, `+(6,7)`, at the head of the steps | drawn (three doors), no door point | the Great Buddha on his dais, an incense burner, the pillar with the hole, an offering box | #501 |
| `biwa-hikone-keep` | `LakeBiwa` | 6x6 at (33,6) | (35,11), (36,11) `+(2,5)`, `+(3,5)`, above the steps | not drawn | a small keep: bare boards under curved beams, the Ii clan's red armour, a stair to a lookout over the lake | #501 |
| `sfb-pyramid` | `SanFranbourne` | 4x12 at (35,16) | (36,27), (37,27) `+(1,11)`, `+(2,11)` | not drawn | an office tower's lobby (the Tower lobbies kind fits: a `TOWER_DOORS` row) | #502 |
| `sfb-spire` | `SanFranbourne` | 4x11 at (41,17) | (42,27), (43,27) `+(1,10)`, `+(2,10)` | drawn, no door point | the arts centre's foyer: posters, a box office, the doors to a theatre | #502 |

Every door cell above is solid today and, but for the two flagged, the cell south of it can be walked to
and carries no blog spot other than the two named (checked with `blog_to_npc.reachable_cells` /
`find_spots`).

Looked at and left out (write as a short list in the doc):

- **Already open**: Tokyo Station, Senso-ji, the palace (its hall and shrine), every shrine and pagoda,
  the izakaya, Dan Takote, Sapporo Station, the Susukino tenant building, Sendai's pub and kiln, Fukuoka
  Tower, Canal City, Dazaifu's hall (`ShrineFukuoka2`), Hakata Station, the station with the clocks, the
  airport terminal. Fukuoka has no sealed landmark.
- **Gateways you walk through, not buildings**: the Kaminarimon (Market), the Imperial Palace gate, the
  Dotonbori arch, the Shinsekai gate, the Tanukikoji and ramen-alley gates, the Nagamachi gate
  (`sendai-gate`), Kanazawa's Ishikawa gate, Himeji's gatehouse and Koko-en gate, the Nandaimon, the Biwa
  tunnel.
- **The Asahiyama Zoo gate** (`zoo-gate`, Asahikawa (29,22)): a gateway that is solid one cell in
  ((30..32,24)); there is no zoo behind it. Not a building, so not in the table; a zoo would be a room of
  its own and the owner's call.
- **Nobody can walk up to its front**: Himeji's corner turret (`himeji-turret`, its foot is the castle
  wall), San Franbourne's painted ladies (`sfb-lady-*`, standing on the street-art wall).
- **Not buildings**: statues, snow sculptures, stalls and counters (they answer a bump), bridges and their
  towers, torii, the Yamakasa float, the ferris wheel (boarded for a turn), piers and boats.
- **Not landmarks**: shut shopfronts and houses are #458's and #479's.

### `docs/generators-and-checks.md` ("Shopfronts")

- The numbered failure list (after item 5): "6. a row whose sprite is another kind of interior's door
  (`roomgen.OWNED_DOORS`): its own generator opens it, so the row is stale."
- "Adding a building", item 2: the lasting reasons are "a sign tower, no door drawn"; `LANDMARK` is the
  waiting reason for a landmark (#436). Add an item: "A landmark is a front like any other. It opens by
  item 1 (for a room that sells nothing, a `SHOP_BUILDERS` builder that sets no `shopMenu`; its
  `SHOP_TYPES` list is then unused) or by a generator of its own (item 3, and its `FRONTS` row is taken
  out). Either way its row leaves the "Sealed landmarks" table of `landmarks-and-towns.md` in the same
  change."

### Other text

- `tools/generate_houses.py` docstring, lines 51-52: "Landmark towers (...) are not towers here and stay
  sealed" becomes "are not towers here: each gets an interior of its own (tools/shopfronts.py)". Comment
  only; no generated output changes.
- `CLAUDE.md` (gamev2), index row of `landmarks-and-towns.md`: add "Sealed landmarks (the survey)" to its
  Covers cell.

### `tools/tests/shopfronts.test.js` (three tests added; the file's `python` helper as is)

1. **`shopfronts: a landmark is a front like any other (#498)`**. On the committed world, take the first
   front of `sf.survey(cfg, sf.door_sprites())` whose row is `shut == sf.LANDMARK` (if none is left, the
   test ends there: every landmark has opened). With `rows = {**sf.FRONTS, family: {'interior': 'x'}}` and
   `rg.SHOP_DOORS` patched with that sprite's door cells: `sf.table_problems(rows)` is `[]`;
   `sf.problems(cfg, doors, rows)` is one line per standing copy naming the family and "declares the
   interior"; after appending a transporter on each copy's first door cell it is `[]`, and with the
   committed `sf.FRONTS` instead it is the "declared shut but it leads into" line.
2. **`shopfronts: a row for a building another generator opens is stale (#498)`**.
   `sf.table_problems({'fukuoka-tower': {'shut': sf.LANDMARK}})` has a line starting `fukuoka-tower:` that
   names `OWNED_DOORS`; `sf.table_problems()` is still `[]`.
3. **`landmarks: the survey table and FRONTS list the same sealed landmarks, and the rule says they open (#498)`**.
   In JS, cut `docs/landmarks-and-towns.md` from the line starting `### Sealed landmarks` to the next
   `### `, and read each row matching ``/^\| `([a-z0-9-]+)` \| `([A-Za-z]+)` \|/`` as `[family, room]`. From
   Python: `sf.LANDMARK`, the `shut == LANDMARK` families, all `shut` families, and for each `[family,
   room]` whether `<family>_0_0` is on a layer of `cfg['rooms'][room]`. Assert: the section exists; no
   family twice; every `shut=LANDMARK` family is a row; every row's family has a `shut` row in `FRONTS`
   (so an opened landmark must leave the table); every row's sprite stands in its room; `sf.LANDMARK`
   starts `no interior yet` and names `#436`. And `docs/working-on-issues.md`, with whitespace collapsed,
   has "No sealed buildings", has no "except landmarks", and names `landmarks-and-towns.md`.

## Data and interfaces

No schema, config or map change. `shopfronts.LANDMARK` keeps its name and changes its text;
`shopfronts.table_problems` reports one more kind of line. `FRONTS` grows by ten `shut` rows for sprites
with no door point, which the audit already accepts ("no door drawn" in `python3 tools/shopfronts.py`).

## Tests

While working: `node tools/test_game.js shopfront landmark`, `python3 tools/shopfronts.py` (expect
`36 front(s) open, 20 shut, 0 problem(s)` and the ten new rows listed as `no door drawn`),
`python3 tools/check_generators.py shopfronts`.

Check each table row once against the world before committing (`node tools/play.js`, `warp <Room> ...`,
`inspect <door cell>` and the cell south of it): the door cell is blocked and carries the sprite anchored
where the row says; correct the row if the room moved since `ebf342c9`.

Once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`;
and `git diff --stat origin/master -- gamev2/config.json gamev2/tiled devhouse.world` must be empty. No
browser regression: nothing a player can see changes.

## Risks and open questions

- **Asahikawa Station's hall** keeps #446's reason in `FRONTS` and is in the table for #502. If the owner
  means #446's "shut" to stand, #502 drops the row; nothing here depends on it.
- **The zoo gate** is left out as a gateway. If the owner counts it as a sealed landmark it is one more
  row (and a zoo room is larger than an interior).
- **Three rows cannot open as the town stands**: the second gassho farmhouse and Okayama's keep have no
  cell in front, and Tokyo Tower stands over a road and is about to move (#504). The table says so; the
  parts decide.
- **Doorless landmarks need art** (a doorway drawn into the keep bases, the towers' feet): that is the
  parts' work, and the proposed cells are where the drawing has, or has room for, a door.
- **A docs table read by a test**: the row format (two backticked cells first) is fixed by the test; a
  reworded row that breaks it fails loudly, not silently.
- #502's text names Dazaifu's hall as sealed; it already opens into `ShrineFukuoka2`.
