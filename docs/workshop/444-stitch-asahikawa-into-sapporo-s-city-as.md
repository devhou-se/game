# Hokkaido: Sapporo and Asahikawa become one stitched city (#444; part 1 of #439)

## Context

Asahikawa is a room of its own, reached only by the day-trip train from Sapporo. The owner wants it walked to
from Sapporo instead (#439). This ticket makes the two rooms districts of a fourth stitched city, the way
Hokuriku and Kansai are built (`gamev2/docs/stitched-city.md`, "Hokuriku" and "Kansai" in
`gamev2/docs/landmarks-and-towns.md`): placed side by side in `devhouse.world`, listed in `config.cities`, a
walkable path across the seam, hidden seam transporters for `?stitch=0`. The AsahikawaStation train stays as
it is (#446 removes it; #447 writes the full docs).

Outcome: `HokkaidoCity` (98x51 cells) is the room the game plays for both towns; you walk from Sapporo
Station down the avenue, east along Minami-Odori to its end, and along a trodden path into Asahikawa's
south bank; one railway runs across the top of both.

All paths below are under `gamev2/` unless they start with `../`. Cells are district-local.
`/work/media/444-design-layout.png` and `444-design-seam.png` are the two committed renders put side by side
at the chosen placement, with the changes outlined (a picture, nothing was built).

## Approach

**Stitched, the gap cannot be walked** (`RoomManager.checkBoundary` admits district cells only, the backdrop
is scenery), so the 8-cell gap goes: Asahikawa moves west to touch Sapporo's east edge. It also moves **4 rows
up, to Sapporo's top row** (`asahikawa.tmj` x 3840, y -3776; was 4352, -3520). Why:

- Both generators lay the same rail corridor on the same rows (fence 2, gravel 3-5, track 4, fence 6). With
  the tops level it is one line from Sapporo's west edge to Asahikawa's east edge, and the passing train
  (`AmbientTrains`, which runs only the topmost track row of a room) crosses both towns with no code change.
  At the ticket's 4-row offset the two lines would stop dead at the seam four rows apart, Sapporo's train
  would fade out at the seam and Asahikawa would lose its train.
- Asahikawa's trodden path (rows 28-29) then meets Sapporo's east edge on rows 28-29, beside the TV Tower's
  plaza and one row above Minami-Odori's east end. The crossing is that path, two cells wide, carried west
  to Asahikawa's edge and two cells into Sapporo; Minami-Odori is run on to Sapporo's edge and capped, so the
  path leaves from the end of the boulevard.
- Sapporo is the union's top-left, so a city cell is a Sapporo cell: nothing that names Sapporo cells shifts.

The close alternative, kept out: leave the 4-row offset, where Minami-Odori (rows 31-33) would run straight
into Asahikawa rows 27-29. A wider crossing, but the split railway and the lost train above need a change to
`AmbientTrains` to mend; the path crossing needs none.

Nothing in `src/` changes. The city key is **`HokkaidoCity`**, name `Hokkaido`: the region, as `HokurikuCity`
and `KansaiCity` are, and a name that is not a town's, so `check_distinct.py` does not judge the merged city
against Sapporo's old row (see Risks: the ticket wrote `SapporoCity`, "name to confirm").

## Changes

**`tools/hokkaido.py`** (new; docstring in the form of `hokuriku.py`'s: the two districts, where they meet,
what the seam transporters are for). It builds nothing. Write `AT = {` and `SIZE = {` on one line each with
single spaces: the test reads them as text.

```python
import roomgen as rg

AT = {'Sapporo': (0, 0), 'Asahikawa': (56, 0)}        # city cells; world cell = AT + (4, -59)
SIZE = {'Sapporo': (56, 51), 'Asahikawa': (42, 32)}
CITY = 'HokkaidoCity'
S_PATH = (28, 29)                        # Sapporo: the rows of the path east, at x = 55
A_PATH = tuple(y + AT['Sapporo'][1] - AT['Asahikawa'][1] for y in S_PATH)   # Asahikawa: 28-29, at x = 0
RAIL = (3, 4, 5)                         # the rail corridor's rows in both: gravel, track, gravel
# a seam transporter lands this many cells inside the district it leads into: Sapporo's two are the
# plaza's east strip (column 53; column 52 is the TV Tower's base)
IN = {'Sapporo': 2, 'Asahikawa': 3}


def seams(district):
    """The hidden seam transporters of a district (for ?stitch=0)."""
    sw, t = SIZE['Sapporo'][0], rg.transporter
    if district == 'Sapporo':
        return [t(sw - 1, sy, 'Asahikawa', IN['Asahikawa'], ay, hidden=True) for sy, ay in zip(S_PATH, A_PATH)]
    return [t(0, ay, 'Sapporo', sw - 1 - IN['Sapporo'], sy, hidden=True) for sy, ay in zip(S_PATH, A_PATH)]
```

So Sapporo (55,28) → Asahikawa (3,28), (55,29) → (3,29); Asahikawa (0,28) → Sapporo (53,28), (0,29) → (53,29).

**`tools/generate_sapporo.py`** (`import hokkaido as hk`; `assert (W, H) == hk.SIZE['Sapporo']`):

1. Rail corridor. After the gravel autotile, the east end is straight, not rounded:
   `b.put('Floor', W - 1, y, 'gravel-snow-autotile_' + role)` for (3, `edge-n`), (4, `center`), (5, `edge-s`).
   The north fence runs to the edge: `for x in range(1, W)`. The three cap shrubs are stamped at `x = 0` only
   (the three at `W - 1` go: they would stand on the line in mid-city). The track row, the south fence and
   the shrub on (55,6) stay.
2. Minami-Odori: `hroad(MINAMI, 2, W - 1)`, then cap column 55: Floor (55,31) `road-corner-ne_0_0`,
   (55,32) `road-edge-right_0_0`, (55,33) `road-corner-se_0_0`. Kita-Odori stays at 53.
3. The path stub, after the TV Tower plaza's paving: `b.autotile('dirt-snow-autotile', rect(W - 2,
   hk.S_PATH[0], W - 1, hk.S_PATH[1]))`, then Floor (55,28) → `dirt-snow-autotile_edge-n`, (55,29) →
   `_edge-s`. Column 54 keeps the autotile's rounded cap (the path ends against the plaza); (54..55,30) stays
   plain snow, open, between the path and the road's end.
4. East hedge: in the border loop the `shrub-large-snow` at `W - 2` is skipped for y in (27, 29, 31, 33)
   (the west side is unchanged), and `shrub-small-snow` is stamped on (54,27), (55,27), (54,34), (55,34).
   Open cells of columns 54-55 are then exactly rows 28-33.
5. Transporters: `+ hk.seams('Sapporo')` at the end of the list given to `rg.kept_order`.
6. Docstring and the "isolated: the ONLY way out" comment: reachable by train and on foot from Asahikawa;
   name `tools/hokkaido.py` and the seam.

**`tools/generate_asahikawa.py`** (`import hokkaido as hk`; assert the size the same way):

1. Rail corridor, mirrored: Floor (0,3) `gravel-snow-autotile_edge-n`, (0,4) `_center`, (0,5) `_edge-s`;
   north fence `for x in range(0, W - 1)`; cap shrubs at `x = W - 1` only. The shrub on (0,6) stays.
2. The path: `rect(4, 28, 37, 29)` becomes `rect(0, 28, 37, 29)`, then Floor (0,28) → `dirt-snow-autotile_edge-n`,
   (0,29) → `_edge-s`.
3. West hedge: skip the `shrub-large-snow` at (0,28) (`y != hk.A_PATH[0]`, west side only). (0,26) and the
   small shrubs on row 30 stay, so the open cells of columns 0-1 are exactly rows 28-29.
4. Transporters: `+ hk.seams('Asahikawa')` at the end of the `rg.kept_order` list.
5. Docstring and the "isolated" comment, as Sapporo's. Leave "a day trip up the line" wording about the
   train to #446.

**`../devhouse.world`**: `asahikawa.tmj` → `"x": 3840, "y": -3776`. Nothing else moves; keep the formatting.

**`config.json`** `cities.HokkaidoCity`, written with `json.dumps(cfg, indent=2, sort_keys=True)` (what
`sync_cities.py` and `roomgen.save_config` write), then `python3 tools/sync_cities.py` (expect Sapporo 4,-59
and Asahikawa 60,-59):

```json
"HokkaidoCity": {
  "backdrop": {
    "extend": "^(train-track|tram-rail-h|road-edge-(top|bottom))",
    "extendClear": 2,
    "floor": "snow-autotile_center",
    "shrub": "shrub-small-circle-snow_0_0",
    "tree": { "base": "tree-3-base-shadow-snow_0_0", "top": "tree-3-top-snow_0_0" }
  },
  "name": "Hokkaido",
  "rooms": [ { "room": "Sapporo", "x": 4, "y": -59 }, { "room": "Asahikawa", "x": 60, "y": -59 } ]
}
```

The void is one block, city x 56-97, y 32-50 (south of Asahikawa, east of Sapporo): snow and the snow
variants of the wood's tree and shrub (same sizes as the grass ones the other cities use). No `edges` (no
road kerb faces the void from the east) and no `extendStop` (nothing ends inside the city). `extend` carries
Susukino's tram street (Sapporo rows 47-49 at column 55: `road-edge-top`, `tram-rail-h`, `road-edge-bottom`)
across the void to the city's east edge, so the streetcar still comes in from and leaves off the map
(`AmbientTrams.line` reads the rails of every layer of the room; without this its east end would be a
terminus at Sapporo's hedge and the car would fade there). No track tile touches the void, so `train-track`
in the pattern does nothing today.

**Generated files** (by the tools, not by hand): `config.json` rooms `Sapporo` and `Asahikawa`,
`tiled/sapporo.tmj`, `tiled/asahikawa.tmj`, `assets/map/world-map.png` / `.json`,
`tools/distinct_baseline.json`.

**Build order** (from `gamev2/`, a python3 with Pillow for the last two):

```bash
python3 tools/generate_sapporo.py && python3 tools/generate_asahikawa.py   # run both twice: the second run changes nothing
# edit ../devhouse.world, add cities.HokkaidoCity
python3 tools/sync_cities.py
python3 tools/config_to_tiled.py Sapporo Asahikawa
node tools/play.js lint Sapporo Asahikawa HokkaidoCity
node tools/play.js render HokkaidoCity /work/media/444-city.png            # look at it
python3 tools/make_worldmap.py --pil
python3 tools/check_distinct.py            # Hokkaido: "NOT in the baseline"; no other city WORSE
python3 tools/check_distinct.py --update   # once; in the diff Sapporo and Asahikawa go, Hokkaido comes, no other row gets worse
```

In the render, check: the rail, its gravel and both fences run straight through the seam; the path reads as
one from Minami-Odori's end to Asahibashi; the tram street runs on through the wood. The seam is two hedges
back to back (four columns of shrubs, as at Kansai's seams): leave it, and say so in the summary if it reads
as a wall.

**Docs** (the minimum that stops them being wrong; #447 writes the sections): `docs/landmarks-and-towns.md`
"Hokkaido": the opening paragraph (no longer "reachable only by train", "detached") and one "Layout and
seam" bullet (`tools/hokkaido.py`, the placement, the path rows, the seam transporters, the shared railway,
the tram street carried east, the build order above); `docs/stitched-city.md`: drop Sapporo and Asahikawa
from "were always single maps" and add a "fourth city" bullet after the third; `docs/generators-and-checks.md`:
the baseline bullet (Hokkaido's numbers, Sapporo's and Asahikawa's rows gone).

## Data and interfaces

- New `cities.HokkaidoCity` (above). The runtime room for both towns is `HokkaidoCity`, 98x51, depth scale 1;
  authored coordinates stay district-local, and Sapporo's equal the city's.
- `Sapporo` gains two hidden transporters to `Asahikawa`, `Asahikawa` two to `Sapporo` (21 and 12 in all).
- `devhouse.world`: Asahikawa at cell (60, -59). `config.places`, `stations`, `trips`, `districts`: unchanged
  (Sapporo and Asahikawa stay two dots on the Map; a room that is its own place wins over its city).
- `tools/distinct_baseline.json`: key `Hokkaido` replaces `Sapporo` and `Asahikawa`.
- No save-data change, no new sprite, no palette entry expected.

## Tests

**New `tools/tests/hokkaido.test.js`**, built like the first tests of `kansai.test.js` / `kanazawa.test.js`
(`AT`, `SIZE` read from `hokkaido.py`'s text; `worldWith(stitch)` for the walk):

1. The city: `cities.HokkaidoCity.rooms` is `['Sapporo', 'Asahikawa']`, name `Hokkaido`; offsets are `AT` +
   (4, -59) and sizes `SIZE`, in config, in `devhouse.world` and (`cells`) in `world-map.json`; no other map
   of `devhouse.world` lies in the city's box; no room is in two cities; the backdrop's floor, tree and shrub
   are the snow ones named above; stitched, the room is 98x51 with depth scale 1.
2. The seam: the four transporters are exactly those listed under `hokkaido.py`, hidden, on open cells,
   landing on open cells, each with one back from the cell across the edge; Floor is the same tile on both
   sides of rows 28-29 (`dirt-snow-autotile_edge-n`, `_edge-s`) and of rows 3-5 (`gravel-snow-autotile_edge-n`,
   `_center`, `_edge-s`); `train-track_0_0` is on Sapporo (55,4) and Asahikawa (0,4) and no shrub stands on
   Sapporo (55,3..5) or Asahikawa (0,3..5); both rails are city row 4.
3. Closed elsewhere: in each district's own map, the edge cells that can be walked to from its doors are the
   seam cells, plus Sapporo (55,30..33) (the road's end, where a step east does not move the player, stitched
   or not); no cell of rows 0-5 can be reached in either.
4. The walk, for `stitch` true and false: enter at Sapporo (28,11) (outside the station), walk to Asahikawa
   (32,10) (outside its station) and back. Stitched: the room is `HokkaidoCity` throughout, 0 fades, 2
   district changes. `?stitch=0`: 2 fades, landing on Asahikawa (3,28|29) and Sapporo (53,28|29).
5. Traffic, stitched (`AmbientTrams` loaded as `studio-editor.test.js` does): the streetcar's line in
   `HokkaidoCity` is row 48 from 0 to 97, open at both ends.

**Existing tests that change** (expected; fix each to the new truth, do not loosen):

- `sapporo.test.js`: the door kinds list gains `Asahikawa`; "closed all round" becomes: of columns 0, 1, 54,
  55 only (54..55, 28..33) can be reached; the transporter counts 11 → 13 and 19 → 21.
- `kanazawa.test.js`: "all three cities are stitched" 3 → 4.
- `studio-editor.test.js` ("Sapporo's streetcar passes through"): ask `world.tramways('HokkaidoCity')` if the
  stitched world no longer answers for `'Sapporo'`.
- `asahikawa.test.js`: any count of the room's transporters or claim that the west hedge is whole.
- `test_blog_to_npc.py` `test_distinct`: passes once the baseline is re-recorded.
- Grep the tests for Sapporo or Asahikawa used as "a town that is not stitched" (a played room key, not
  config data) and use `Sendai` there, as #255 did for Osaka. `check-generators.test.js` picks the city with
  the fewest rooms for its world-map case: that is now `HokkaidoCity`, and it must pass as it is.

**Run** from `gamev2/`, all passing: the area tests while working (`node tools/test_game.js hokkaido sapporo
asahikawa`), then once each: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py` (Pillow python: it covers the world map),
`python3 tools/sync_cities.py --check`, `python3 tools/check_distinct.py`, `python3 tools/rehearse_blog.py`
(a Hokkaido map changed), `node tools/play.js lint Sapporo Asahikawa HokkaidoCity`, and the browser
regression `node tools/browser/regress.js` (its `seam-stitched` / `seam-unstitched` checks are generic and
may pick this seam).

**Play it** (Playwright through `tools/browser/serve.js`, 1280x800 with keys and 390x844 with `?touch=1` and
the d-pad, `?notitle=1&nointro=1&date=2027-02-20`; screenshots to `/work/media/`, looked at):

- From Sapporo Station's door walk the avenue, Minami-Odori to its end, the path into Asahikawa, over
  Asahibashi to Asahikawa Station: no fade, the HUD name turns from Sapporo to Asahikawa on the seam, and
  back again. The same with `?stitch=0`: one fade each way.
- Take the train Sapporo → Asahikawa and back: unchanged.
- Stand by the seam near the top of Sapporo's Clock Tower block and wait for a passing train: it crosses
  the seam without fading. Stand at the east end of Susukino's tram street: the streetcar runs out through
  the hedge and on, it does not fade at the hedge.
- Look at the wood south of Asahikawa from its south bank and from Minami-Odori's end, by day and with
  `?tod=night`; open the Map: two dots, the ring on the district you stand in.

## Risks and open questions

- **Map data is serial.** This rebuilds `Sapporo` and `Asahikawa`, moves Asahikawa in `devhouse.world`, and
  touches `config.cities`, both Tiled maps, the world map and the distinctness baseline. It must not run
  beside another change to either town. A later Sapporo or Asahikawa redesign must keep rows 3-5 (rail) and
  28-29 (path) at the shared edge, and Asahikawa's top level with Sapporo's.
- **The placement differs from the ticket's sketch** (4 rows up as well as 8 cells west). That is the
  "move Asahikawa" option, chosen for the railway; Asahikawa is still north-east of Sapporo by map centres,
  which `map-data.test.js` asserts.
- **City name.** `HokkaidoCity` / `Hokkaido` instead of the ticket's `SapporoCity`. If the owner wants
  `SapporoCity`, rename the key and keep `name` off `Sapporo` (or accept that `check_distinct` then compares
  the merged city with Sapporo's old row). #446 and #447 name no key.
- **The tram street through the wood** is the one part with no precedent (a `Backdrop Floor` layer; Tokyo's
  rail is `Backdrop Over Floor`). If it lints, renders or plays badly, drop the two tram alternatives from
  `extend` and say so in the summary: the streetcar then fades in and out at Sapporo's east hedge, which is
  `AmbientTrams`' documented terminus behaviour, not a bug.
- **Sapporo's seam landing is 2 cells in, not 3**: the TV Tower's base is the third. The new test pins it;
  the Kansai and Hokuriku tests check only their own cities.
- **A one-row gap of snow** (54..55,30) lies between the path's end and the road's kerb. If it reads as
  unfinished in the browser, lay the path on those two cells as well (`_edge-w`, `_edge-e`) and make (55,29)
  `_center`; then the seam test compares families on row 29, not exact tiles.
- The rail corridor's cells at the seam become open gravel once the cap shrubs go. They cannot be reached
  (fences on rows 2 and 6, the stations) and test 3 holds that.
- Not in this ticket: the day-trip train and the departures board (#446); the full docs and any further
  test tidy-up (#447); a signpost at the seam.
