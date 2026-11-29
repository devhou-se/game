# Sapporo east edge: the ramen alley runs on into the Clock Tower's square (#513; part 1 of #495)

## Context

Sapporo and Asahikawa are one walkable room, `HokkaidoCity` (`tools/hokkaido.py`). Since #494 the seam has one
crossing, the street on rows 28-30 at Minami-Odori's end; nothing stands on it and it stays as it is. North of
the river the two towns still end like separate maps (`/work/media/513-east-edge-before.png`): Asahikawa's
ramen alley (rows 14-15) stops dead at a snowbank two cells from Sapporo, and across the two banks, on the
alley's own rows, stands the flank of Sapporo's red-brick office block. To get from Sapporo Station to
Heiwa-dori you walk south to Minami-Odori's end and back up over Asahibashi.

Outcome: the ramen alley is a second street across the seam. It runs out of Asahikawa on its own rows and
into the Clock Tower block as a lane of that block's setts; the office moves two rows north, so it fronts the
lane instead of standing in it; the banks open for the lane's two rows.
`/work/media/513-design-east-edge-sketch.png` is the committed render with the change pasted on from existing
sprites (a picture: nothing was built).

Paths are under `gamev2/` unless they start with `../`. Cells are district-local (a Sapporo cell is a city
cell; Asahikawa's x is the city's x - 56). Rooms rebuilt: **Sapporo, Asahikawa (columns 0-1 on rows 13-16
only), LobbySapporo1**. No new art, nothing in `src/`.

## Approach

**What "a street into Asahikawa" is.** Asahikawa's streets that reach its west edge are the ramen alley
(rows 14-15) and the street (rows 28-30). The second is open. The first is what Sapporo's east edge blocks, in
three layers: the office (49..52, rows 9-15), Sapporo's bank (55), Asahikawa's bank (0).

**The lane.** `flat-grey-brick-autotile` (the block's setts) is laid on Sapporo (54..55, 14..15), joined to the
square at column 53, and Asahikawa's `ramen-alley-autotile` is carried west from column 2 to column 0. The two
grounds meet on the seam line with straight edge pieces, the way the rail's gravel does. Each district keeps
its own ground, so `check_distinct.py` should not move.

**The office** moves from (49,9) to (49,7): rows 7-13, door (51,13), and you stand in front of it on (51,14),
on the lane. North is the only direction that keeps its key: lobbies are numbered in (y, x) order of their
doors, and its door stays the first, so it is still `LobbySapporo1`. Its top row (7) is under the rail's fence
(6), as Asahikawa's shops are. The tree at (45,15) moves to (45,16), so its crown is off the lane's rows.
Leaving the office and bending the lane round its corner was the close alternative: it walks, but the first
thing over the seam is a wall, which is what the ticket asks to remove.

**The banks.** Each district still closes its own edge column, open only on the lane's rows, with a shovelled
heap (`snowbank-pile`) on the cell either side of the mouth (rows 13 and 16) in place of the bank piece.

**Both sides of the seam change.** A crossing is two edge cells that agree, and `hokkaido.py` is where they
agree, so this ticket opens Asahikawa's (0, 14..15) and paves (0..1, 14..15) too. Nothing else of Asahikawa
changes; its west-edge blocks are #496.

**Not changed, and why.**
- The neon corner building (33,40) and Susukino: nothing of Asahikawa is south of row 31, and the tram street
  leaves through the wood for the streetcar only. No street into Asahikawa passes them.
- The hedge on Sapporo (54..55, 17..22): rows 17-19 are the head of the frozen river. Rows 20-22 are
  Kita-Odori's end, and Kita-Odori is not a street into Asahikawa: the TV Tower stands across its roadway
  (columns 49-50) and beyond the seam is the river's south bank behind the houses' snow fence. If #496 lays a
  street there it opens these rows by the same recipe (rows in `hokkaido.py`, both edge columns).
- The Clock Tower, the TV Tower, the station, the rail corridor and its fences, the street's junction box and
  the bush on its kerb (54,26), the hedge south of the street.
- The two banks side by side north of the lane (Sapporo 55 and Asahikawa 0, rows 7-12): #496.

## Changes

**`tools/hokkaido.py`**

- `S_LANE = (14, 15)` (Sapporo: the lane's rows at x = 55) and `A_LANE` by the formula `A_ROAD` uses.
- `IN_LANE = {'Sapporo': 2, 'Asahikawa': 4}`: Asahikawa's (2..3, 14) are the shoyu counter's crates and
  stockpot, so the lane's transporters land past them, on (4, 14|15); Sapporo's land on (53, 14|15).
- `seams(district)` returns the street's three, then the lane's two, built the same way from
  (`S_ROAD`, `A_ROAD`, `IN`) and (`S_LANE`, `A_LANE`, `IN_LANE`). So Sapporo (55, 14|15) → Asahikawa (4, same
  row) and Asahikawa (0, 14|15) → Sapporo (53, same row), hidden.
- Docstring: two crossings (the street; the ramen alley running on as the Clock Tower block's lane), the heaps
  at the lane's mouth.

**`tools/generate_sapporo.py`** (write rows from `LANE = hk.S_LANE`, not literals)

1. Setts: `b.autotile(CLOCK_SETTS, rect(34, 12, 53, 18) + rect(54, LANE[0], W - 1, LANE[-1]))`, then on
   (W - 1, 14) and (W - 1, 15) put `flat-grey-brick-autotile_edge-n` / `_edge-s` over the autotile's corners
   (as the rail corridor does for its gravel).
2. `b.stamp('sapporo-office-brick', 49, LANE[0] - 7)` (was (49, 9)). The shrub on (48,13) stays.
3. `b.stamp('tree-snow', 45, 16)` (was (45, 15); trunk now on row 18).
4. East bank: `snowbank-v` on (55, y) for y = 7..12 and 23..25; `snowbank-pile` on (55, 13) and (55, 16);
   nothing on (55, 14..15). `bank(col=W - 1, cells=..., heaps=[...])` does it. Hedges unchanged.
5. Docstring (top paragraph: the second way in from Asahikawa; CLOCK TOWER BLOCK: the lane, the office on its
   north side), the Clock Tower block's comment, the borders comment, and the comment above the transporters.

**`tools/generate_asahikawa.py`**

1. `ALLEY = set(rect(0, hk.A_LANE[0], 18, hk.A_LANE[-1])) | {(12, 13)}` and
   `STREET = PAVING | ALLEY | {(-1, y) for y in hk.A_LANE}`: the cells past the edge make `street()` lay
   `edge-n` / `edge-s` on column 0 instead of rounded corners. (2, 14..15) become edge pieces on their own.
2. West border: no bank on (0, 14..15); `snowbank-pile` on (0, 13) and (0, 16); `snowbank-v` on (0, y) for
   y = 7..12 and 20..25 as now. The heap on (1,13) stays, so the yard behind the ramen shops is still closed.
3. Docstring ("west": the alley runs on over the seam into Sapporo's Clock Tower block) and the borders comment.

**Generated, by the tools** (from `gamev2/`, a python3 with Pillow for the world map):

```bash
python3 tools/generate_sapporo.py && python3 tools/generate_asahikawa.py
python3 tools/generate_houses.py --lobbies Sapporo      # the office's door moved: (51,15) -> (51,13)
python3 tools/config_to_tiled.py Sapporo Asahikawa LobbySapporo1 LobbySapporo2 LobbySapporo3
node tools/play.js lint Sapporo Asahikawa HokkaidoCity LobbySapporo1
node tools/play.js render HokkaidoCity /work/media/513-city.png     # look at it against the sketch
python3 tools/make_worldmap.py --pil
python3 tools/check_distinct.py      # expect no change; update distinct_baseline.json only if it fails
```

Files: `config.json` (rooms `Sapporo`, `Asahikawa`, `LobbySapporo1`), `tiled/sapporo.tmj`,
`tiled/asahikawa.tmj`, `tiled/lobbysapporo1.tmj` if it changes, `assets/map/world-map.png` / `.json`.
`../devhouse.world`, `config.cities`, the palette, `districts` and the other two lobbies should not change;
say so if one does. Room keys stay: `LobbySapporo1..3`, `ShopSapporo1..4`, `KonbiniSapporo1`, every Asahikawa
room. No NPC moves. `roomgen.TOWER_DOORS` and `shopfronts.py` need no edit (no front moved; the office's door
is relative to its sprite).

**Docs**

- `docs/landmarks-and-towns.md`: the Clock Tower block (the office at (49,7) on the north side of the lane
  that runs east out of the square, rows 14-15, into Asahikawa's ramen alley); "Layout and seam" (two
  crossings; the lane: rows 14-15, two seam cells each way, landings (4, 14|15) and (53, 14|15), the heaps
  at its mouth, bank rows 7-12; "a redesign keeps rows 3-5, 14-15 and 28-30 at the shared edge");
  Asahikawa's Ramen alley bullet (asphalt from the seam, open at both ends); the Tower lobbies table
  (`LobbySapporo1` door (51,13)).
- `docs/stitched-city.md`, the fourth city: the seam is a three-cell street and a two-cell lane.
- `docs/buildings-and-street-props.md` line 27: the office at (49,7).

## Data and interfaces

- `hokkaido.py` gains `S_LANE`, `A_LANE`, `IN_LANE`; `seams()` returns five transporters per district.
- `Sapporo` and `Asahikawa` each gain two hidden seam transporters. `Sapporo`'s door into `LobbySapporo1` is
  on (51,13) and the lobby's way out lands on (51,14).
- No config schema change, no new sprite or palette entry, no save data.
- For #496: the shared edge is rows 2-6 (rail and fences), 14-15 (the lane) and 28-30 (the street).

## Tests

**`tools/tests/hokkaido.test.js`** (header comment too)

- Seam test: `plain('Sapporo')` is the street's three then `[55, y, 'Asahikawa', 4, y]` for y = 14, 15;
  `plain('Asahikawa')` the street's three then `[0, y, 'Sapporo', 53, y]`. Add floors: Sapporo (54..55, 14)
  `flat-grey-brick-autotile_edge-n`, (54..55, 15) `_edge-s`, (53, 14..15) `_center`; Asahikawa (0..2, 14)
  `ramen-alley-autotile_edge-n`, (0..2, 15) `_edge-s`.
- Closed test: `edge('Sapporo')` gains `'55,14'`, `'55,15'`; `edge('Asahikawa')` gains `'0,14'`, `'0,15'`.
- Station-to-station walk: the nearest seam is now the lane, so the `?stitch=0` landings are Asahikawa
  (4, 14|15) and Sapporo (53, 14|15). Fades and crossings are unchanged.
- Bank test: `snowbank-v` on Sapporo (55, 7..12) and (55, 23..25), Asahikawa (0, 7..12) and (0, 20..25);
  `snowbank-pile` in those columns exactly on Sapporo (55,13), (55,16) and Asahikawa (0,13), (0,16), (1,13);
  bushes unchanged; Sapporo (54, 7..16) and Asahikawa (1, 14..16) still walked to; the yard still closed.
- New test, "Hokkaido: both streets are walked over the seam and back on their own ground, nothing standing
  on them (#513)", stitched and `?stitch=0`, written like the station walk:
  - the street: from Sapporo (55,33), the corner of Minami-Odori's end, to Asahikawa (5,29) and back;
    stitched, every cell stood on has a `road-` floor;
  - the lane: from Sapporo (47,15) to Asahikawa (5,15) and back; stitched, every cell stood on is on row 14
    or 15 and its floor is `flat-grey-brick-autotile` in Sapporo, `ramen-alley-autotile` in Asahikawa. (If
    somebody stands on an end cell on the test world's date, take the next free cell of the same row.)
  - each leg: every step moves; stitched, one crossing and no transporter; `?stitch=0`, the walk goes to the
    nearest seam cell of that street (not of the other), fades once there, and lands on the cell
    `hokkaido.py` gives (Sapporo's (53, 28..30) are the plaza's strip, so no floor rule with `?stitch=0`).
  - no tile on `Collidables`, `Tops` or `Colliders` on Sapporo (43..55, 14..15) and (54..55, 28..33), nor on
    Asahikawa (0..1, 14..15) and (0..22, 28..30).

**`tools/tests/sapporo.test.js`**

- The office is at `[[49, 7]]`; its box in the walk-behind check is `[49, 7, 4, 7]`; `LobbySapporo1` is
  `{ host: 'Sapporo', door: [51, 13], doors: [[51, 13]] }` (the loop below it then checks the door is open,
  (51,14) is walked to and the lobby leads back there).
- Ground test: add (54,14), (55,15) and (51,14) to the setts cells.
- "closed all round": the cells walked to in columns 54-55 are also (55, 14..15); comment.
- Susukino's door count: 14 → 16 and 22 → 24; the two comments that say three seam cells say five.

**`tools/tests/asahikawa.test.js`**: in the ramen alley test, (0..1, 14..15) are `ramen-alley-autotile` and
walked to; the loop over x = 2..16 stays as it is (the district's bounds do not grow, so nobody is placed in
the mouth). Any other failure in the full run: fix to the new truth, do not loosen.

**Run** from `gamev2/`: `node tools/test_game.js hokkaido sapporo asahikawa lobbies` while working; then once
each, all passing: `node tools/test_game.js` (it holds the passing-train and station-door tests),
`python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py`,
`python3 tools/sync_cities.py --check`, `python3 tools/check_distinct.py`, `python3 tools/rehearse_blog.py`
(a Hokkaido map changed), `node tools/browser/regress.js`.

**Play it** (`node tools/browser/serve.js start`, stop it after; 1280x800 with keys and 390x844 with
`?touch=1` and the d-pad; `?notitle=1&nointro=1&date=2027-02-20`; screenshots to `/work/media/`, looked at):

- From the station's doors walk to the Clock Tower, east along the lane past the office, over the seam, down
  the ramen alley and through its gate to Heiwa-dori; and back. No fade, no stop, the HUD name changes on the
  seam. Then with `?stitch=0`: one fade each way.
- From Minami-Odori's east end round the corner into Asahikawa and back, as before.
- Into the office's lobby from (51,14) and out again; the cell behind its roof (49..52, 7) hides nobody but a
  roof tip.
- Screenshots at both sizes: the lane's mouth from each side, the office and the lane from the Clock Tower,
  one with `?tod=night`. Wait at the seam for a passing train: it and both fences still run straight through.

## Risks and open questions

- **Asahikawa's map changes** (four cells of ground, four of bank), though the ticket names only Sapporo's
  generator: a crossing cannot be opened from one side. If the owner wants this ticket to stay Sapporo-only,
  the fallback is steps 1-4 of `generate_sapporo.py` with (55, 14..15) left as bank and no `hokkaido.py`
  change; the lane then ends at the bank until #496.
- **Map data is serial**: this rebuilds Sapporo and Asahikawa. #496 builds on the rows above and must not run
  beside it.
- **The lane is two cells wide at the seam** and, in Asahikawa, rows 15-16 past the crates and stockpot on
  (2..3, 14). `play.js check` (wanderers) is the judge; if it names somebody, move the crates and pot's
  stamps one column east rather than recording a known wanderer.
- **The office's lobby is rebuilt** for a new door cell. Its key and name stay; if its interior changes for
  any other reason, say so.
- **Setts meet asphalt on the seam line.** The sketch reads as one street changing surface; if in play the
  join looks cut, report it with a screenshot rather than laying one district's ground in the other.
