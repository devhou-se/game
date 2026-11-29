# Sapporo/Asahikawa seam: the hedge wall goes and the crossing becomes a street (#494; part 1 of #493)

## Context

Sapporo and Asahikawa are one walkable room, `HokkaidoCity` (#444, `tools/hokkaido.py`). The join reads as
two maps pushed together (`/work/media/494-seam-before.png`): each town kept its own border hedge, so four
columns of round bushes run down the seam, the only crossing is a two-cell dirt path through a gap in them,
Minami-Odori stops dead in a cap one row south of that path, and the railway's south fence breaks into two
shrubs at the seam.

Outcome: no hedge wall. Minami-Odori turns the corner of the wood and runs on into Asahikawa as an asphalt
street, three cells wide, as far as the foot of the path to Asahibashi. The rest of the seam is a low
ploughed snowbank with open snow either side, and bushes stay only where they frame something.
`/work/media/494-design-seam-sketch.png` is the committed render with the changes pasted on from existing
sprites (a picture: nothing was built).

Paths are under `gamev2/` unless they start with `../`. Cells are district-local (a Sapporo cell is a city
cell; Asahikawa's x is the city's x - 56). Rooms rebuilt: **Sapporo, Asahikawa**. No new art, nothing in `src/`.

## Approach

**The street.** Minami-Odori is rows 31-33; Asahikawa ends at row 31 (its south fence), so the road cannot
run straight in. Its east end becomes a junction box two cells wide and six tall, Sapporo (54..55, 28..33),
laid the way `square_junctions.py` lays a box (`road-plain` inside, a kerb tile on each closed side): the road
comes in from the west on rows 31-33, turns north, and leaves east on rows 28-30. Those are the rows the dirt
path crossed on, widened by one, so `hokkaido.py`'s contract only grows from two seam rows to three. In
Asahikawa the street is an ordinary three-row road from the seam to column 22, capped there, just past the
path up to the bridge (columns 20-21): it leads somewhere, and past the cap the trodden path carries on to
the zoo as before. Existing road tiles draw every kerb of the turn (the concave corners fall on cell
corners), which the sketch confirms.

Close alternatives, not taken: growing Asahikawa three rows south so Minami-Odori runs straight in (changes
the room's size, the backdrop block, `devhouse.world` and every row-pinned test: #496's scale, not this
ticket's); paving the crossing as an extension of the TV Tower's plaza (leaves Minami-Odori a dead end and
the road grid still stopping at the seam).

**The seam elsewhere** stays closed (one crossing; opening Kita-Odori or the ramen alley across the seam is
#495 / #496), but not by hedges. Each district closes its own outermost column with `snowbank-v`, the ploughed
bank Sapporo already uses along its kerbs: low and white on snow, two cells where the hedges were four. The
inner columns (Sapporo 54, Asahikawa 1) become open snow of the block beside them. Each district still closes
on its own, so `?stitch=0` has no open edge but the street, and the "closed but for the seam" tests keep their
meaning. Large bushes are kept in three places: where the frozen river and Kita-Odori both end against the
seam (Sapporo rows 17-22, the cells they hold today), and one either side of the seam on the street's north
kerb, which marks the mouth from both towns. The railway's south fence runs straight through, as its north
fence does.

Sapporo's east hedge south of the street (rows 34-49) is unchanged: it faces the wood, not Asahikawa.

## Changes

**`tools/hokkaido.py`**

- `S_PATH` / `A_PATH` become `S_ROAD = (28, 29, 30)` / `A_ROAD` (same formula); `seams()` zips those. `IN`,
  `AT`, `SIZE`, `RAIL` unchanged. So: Sapporo (55, 28|29|30) → Asahikawa (3, same row); Asahikawa
  (0, 28|29|30) → Sapporo (53, same row). All six landing cells are open (the new road; the plaza's east strip).
- Docstring: the crossing is the street (the box at Minami-Odori's end, rows 28-30 at the edge, the road to
  the bridge path); the seam's bank and the three kept hedges; the south rail fence is one line too.

**`tools/generate_sapporo.py`**

1. Rail corridor: the south fence runs to the edge, `list(range(1, 24)) + list(range(34, W))`; no shrub on
   (55,6) (in the border loop the row-6 shrub is stamped at x = 0 only; rows 42 and `KERB` keep both ends).
   After `b.finish()`, `b.put('Collidables', W - 1, 6, rg.PICKET_MID, replace=True)` beside the row-2 line.
2. Delete the dirt stub (the `dirt-snow-autotile` call and the two `put`s after the plaza's paving).
3. Minami-Odori: `hroad(MINAMI, 2, W - 3)`, delete the cap loop, then the box on Floor (all `road-*_0_0`):

   | row | (54, row) | (55, row) |
   |---|---|---|
   | 28 | `corner-nw` | `edge-top` |
   | 29 | `edge-left` | `plain` |
   | 30 | `edge-left` | `plain` |
   | 31 | `plain` | `edge-right` |
   | 32 | `plain` | `edge-right` |
   | 33 | `edge-bottom` | `corner-se` |

   Write it from `hk.S_ROAD[0]` and `MINAMI`, not as literals.
4. East border, rows 7-34 (the west border and rows 35 and below are as they are). `shrub-large-snow` at
   (54, y) for y = 17, 19, 21 (as now), y = 26 (the street's mouth: `hk.S_ROAD[0] - 2`), and y > 33 as now.
   `snowbank-v` on (55, y) for y = 7..16 and 23..25. The small shrubs on (54..55, 27) go (the bush on row 26
   covers them); those on (54..55, 34) stay. `SEAM_GAP` goes. Column 54 is then open on rows 7-16 and 23-25.
5. Docstring and the borders comment: the street, the bank, where the hedge is kept; the transporter comment
   says three seam cells.

**`tools/generate_asahikawa.py`**

1. Rail corridor: south fence from the edge, `list(range(0, 12)) + ...`; no shrub on (0,6) (row 6 at
   x = W - 1 only; row 31 keeps both); after `b.finish()`, `PICKET_MID` on (0,6) as on (0,2).
2. The street, replacing the path west of column 23: `ROAD_END = 22`; Floor for x in 0..22 on `hk.A_ROAD`:
   `road-edge-top_0_0`, `road-div-horizontal_0_0`, `road-edge-bottom_0_0`; then column 22:
   `road-corner-ne_0_0`, `road-edge-right_0_0`, `road-corner-se_0_0`. The dirt becomes one call,
   `b.autotile('dirt-snow-autotile', rect(ROAD_END + 1, 28, 37, 29) + rect(20, 21, 21, 27))` (the bridge path
   now ends rounded on row 27 against the kerb; the path east starts rounded at column 23). The two
   `edge-n` / `edge-s` puts at x = 0 go.
3. West border (the east one is unchanged): no `shrub-large-snow` on column 0 except (0, 26)
   (`hk.A_ROAD[0] - 2`); `snowbank-v` on (0, y) for y = 7..16 and 20..25; `snowbank-pile` on (1, 13), which
   shuts the gap between the bank and the shoyu counter so the yard behind the ramen shops stays closed;
   no small shrubs on (0..1, 30) (road now); the shrub on (0, 31) and the south fence stay. Column 1 is then
   open on rows 14-16 and 20-25, and on rows 7-12 joined only to the closed yard.
4. Docstring ("south": the street from Sapporo past the houses to the bridge path, the trodden path beyond)
   and the borders comment.

**Generated, by the tools** (from `gamev2/`, a python3 with Pillow for the world map):

```bash
python3 tools/generate_sapporo.py && python3 tools/generate_asahikawa.py
python3 tools/config_to_tiled.py Sapporo Asahikawa
node tools/play.js lint Sapporo Asahikawa HokkaidoCity
node tools/play.js render HokkaidoCity /work/media/494-city.png     # look at it against the sketch
python3 tools/make_worldmap.py --pil
python3 tools/check_distinct.py      # expect no change: every sprite used is already Hokkaido's
```

Files: `config.json` (rooms `Sapporo`, `Asahikawa`), `tiled/sapporo.tmj`, `tiled/asahikawa.tmj`,
`assets/map/world-map.png` / `.json`. `../devhouse.world`, `config.cities` and
`tools/distinct_baseline.json` should not change; say so if one does. After the rebuild Sapporo has 22
transporters and Asahikawa 13, in the old order with the new seam cell last (the shop, house, lobby and
arcade doors must all still be there).

**Docs** (only what would otherwise be wrong; #447 writes the sections): `docs/landmarks-and-towns.md`
"Layout and seam" (the street, rows 28-30, three seam cells each way, the bank and kept hedges; "a redesign
keeps rows 3-5 and 28-30 at the shared edge") and Asahikawa's south-bank bullet (the street);
`docs/stitched-city.md` "the seam is a two-cell path" → a three-cell street.

## Data and interfaces

- `hokkaido.py`: `S_PATH` / `A_PATH` renamed `S_ROAD` / `A_ROAD`, three rows. Nothing else imports them.
- `Sapporo` and `Asahikawa` each gain one hidden seam transporter (row 30). No config schema change, no new
  sprite or palette entry, no save data, no `src/` change.
- For #495 / #496: the shared edge is rows 3-5 (rail), 2 and 6 (its fences) and 28-30 (the street).

## Tests

**`tools/tests/hokkaido.test.js`** (header comment too)

- Seam test: the transporter lists are the six above. Replace the dirt `across` checks and the
  Minami-Odori cap check with: the twelve box tiles of the table; Asahikawa (0, 28..30) is
  `road-edge-top` / `road-div-horizontal` / `road-edge-bottom`; Asahikawa (22, 28..30) is the cap; Floor on
  rows 28-30 of Asahikawa is `road-` for x = 0..22 and `dirt-snow-autotile` on (23, 28..29). Add: Collidables on
  Sapporo (55,6) and Asahikawa (0,6) are the same tile, `fence-garden-outside_3_5`. Rail checks unchanged.
- Closed test: `edge('Sapporo')` unchanged; `edge('Asahikawa')` is `['0,28', '0,29', '0,30']`.
- Walk test: the `?stitch=0` landings accept rows 28, 29, 30.
- New test, "the seam is a ploughed bank, hedges only at the river's head and the street's mouth": on
  Sapporo columns 54-55 rows 7-34 and Asahikawa columns 0-1, `shrub-large-circle-snow_0_0` stands exactly at
  Sapporo (54,17), (54,19), (54,21), (54,26) and Asahikawa (0,26); `snowbank-v_0_0` is on Sapporo (55, 7..16)
  and (55, 23..25) and Asahikawa (0, 7..16) and (0, 20..25); with the test's `reach`, Sapporo (54, 7..16) and
  (54, 23..25) and Asahikawa (1, 14..16) and (1, 20..25) are walked to, and Asahikawa (1, 7..12) and
  (2..10, 7..9) (the yard) are not.

**`tools/tests/sapporo.test.js`**: "closed all round": of columns 0, 1, 54, 55 the cells walked to are
(54, 7..16), (54, 23..25) and (54..55, 28..33), no others; transporter counts 13 → 14 and 21 → 22; the
comments that say "two hidden seam cells" and "the path".

**`tools/tests/asahikawa.test.js`** and any other failure in the full run: fix to the new truth, do not
loosen (nothing there was found to pin the west hedge or the path's west end).

**Run** from `gamev2/`: `node tools/test_game.js hokkaido sapporo asahikawa` while working; then once each,
all passing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`, `python3 tools/check_distinct.py`,
`python3 tools/rehearse_blog.py` (a Hokkaido map changed), `node tools/browser/regress.js`.

**Play it** (`node tools/browser/serve.js start`, stop it after; 1280x800 with keys and 390x844 with
`?touch=1` and the d-pad; `?notitle=1&nointro=1&date=2027-02-20`; screenshots to `/work/media/`, looked at):

- Walk Minami-Odori east from the avenue, round the corner and along the street to Asahibashi, and back: no
  fade, no stop, the HUD name changes on the seam. Then the same with `?stitch=0`: one fade each way.
- Screenshots of the seam at both sizes: at the street's mouth from each side, at the river's head from
  Kita-Odori's end, and along the bank from the Clock Tower block; one with `?tod=night`.
- Walk Sapporo's column 54 beside the bank and Asahikawa's column 1: nowhere to get through or behind a
  building. The stairs by the TV Tower ((52..53, 26), entered from row 27) still work.
- Wait at the seam for a passing train: it and both fences run straight through.

## Risks and open questions

- **Map data is serial**: this rebuilds Sapporo and Asahikawa. #495 and #496 build on it and must not run
  beside it.
- **The turn is two cells wide** (the wood and Asahikawa's south fence leave no more). The sketch reads as a
  road rounding a corner; if in play it reads as a block of asphalt, say so rather than widening into the
  plaza: #495 owns Minami-Odori's end.
- **Two banks side by side** (Sapporo 55, Asahikawa 0) can read as two ridges. They are kept so each district
  closes on its own; if it looks wrong in the browser, report it with a screenshot (#496 rebuilds that edge).
- **The street reaches 22 columns into Asahikawa**, more than its seam columns: a street has to arrive
  somewhere. Nobody stands on those cells today, and placed blog NPCs prefer ground that is not road, so
  `rehearse_blog.py` and `test_blog_to_npc.py` are the check that the riverbank district still has room.
- The seam still has one crossing. Kita-Odori (rows 20-22) and the ramen alley (rows 14-16) face open ground
  across the bank and are the natural next ones: #495 / #496.
