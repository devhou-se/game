# Sapporo east edge: the seam walked in a browser, and judged from screenshots (#514; part 2 of #495)

## Context

Part 1 (#513, on master at 4de3410c) made Asahikawa's ramen alley a second street over the Sapporo/Asahikawa
seam; #494 had made the first (Minami-Odori's end, rows 28-30). Both were built in containers without a
browser. The model is pinned (`tools/tests/hokkaido.test.js` walks both crossings in `WorldModel`, stitched
and `?stitch=0`); what nobody has done is play them: real keys and touches, the camera, fades, the HUD, the
passing train, and screenshots looked at.

Outcome: the seam is walked in Chromium at a desktop and a phone size, the screenshots are in `/work/media/`
and judged honestly, and any cell that blocks the walk is fixed in its generator. **If nothing blocks, this
ticket changes no file of the game**: its result is the screenshots and the summary.

Paths are under `gamev2/`. Cells are district-local (Asahikawa's x is the city's x - 56); in the stitched city
`player.gridX` is the city's x and `roomManager.currentDistrict()` names the district.

**Seen at design stage** (Chromium here, 1280x960 and 844x390, 2027-02-20, stitched; a first look, not the
walk): both crossings were crossed each way with one held key, no fade, no transition, the HUD name changing on
the seam, no console error; a train passed over the seam unbroken with both fences straight
(`/work/media/514-design-*.png`). `play.js lint` (0 errors) and `wanderers` (nobody) agree. No blocking cell
was found. A key held east along the lane's north row (14) stops at Asahikawa (1,14) in front of the shoyu
counter's crates on (2,14) (`514-design-lane-row14-crates.png`): see "What is not a blocking cell".

## Approach

**A scratch walker, not a new regression check.** The walk is a script outside the repository (for example
`/tmp/514/walk.cjs`) that requires `/work/repo/gamev2/tools/browser/browser` (`open`, `ready`, `hold`,
`until`) and is run with the `PORT=` that `node tools/browser/serve.js start` prints. It is not committed and
nothing is added to `regress.js`: the crossings are already pinned by unit tests, and the regression cannot
finish inside its time cap in these containers as it is (#547). `regress.js` runs when required, so copy its
patterns, do not require it:

- `install()`: the `postupdate` hook that counts frames with `rm.isTransitioning` and with a camera
  `fadeEffect.isRunning`; add the set of `s.hudText.text` values seen. Reset the counts before each leg.
- `T.free(x, y)` for the game's own collision, and `T.place` (`rm.switchRoomInstant(room, x, y)`, district
  cells) to put the player on a route's first cell. Every move after that is a real key or touch.
- Keys: `hold(page, key, done, ms)`, arrows and WASD in turn. Touch: as `phone-landscape-touch` does, the
  centre of the `#touch-controls .tc-padzone .tc-pad` button whose text is `▶ ◀ ▼ ▲`, held with CDP
  `Input.dispatchTouchEvent` `touchStart` until the condition, then `touchEnd`.
- `walkTo(room, x, y)`: a breadth-first route in the page over `T.free` cells that hold no NPC, driven one
  straight run at a time with the key or arrow held until the run's last cell; route again from wherever the
  player stopped (a held key can run one cell on); fail if a run did not move the player. A seam crossing is
  then one held key over at least six cells either side of the seam.
- Wait for `!document.getElementById("loader")` before the first screenshot. One page at a time. Do not run
  the unit tests beside the browser.

**Sizes and URLs.** Desktop 1280x960 with keys; landscape phone 844x390 (`touch: true, mobile: true`,
`&touch=1`) with the d-pad; portrait 390x844 for screenshots only. Base URL
`?notitle=1&nointro=1&date=2027-02-20` (devhouse 3 in Sapporo), plus `&stitch=0` or `&tod=night` where named.

**The walks** (each both ways; "pass" is under them):

| # | Size, input | URL adds | Route |
|---|---|---|---|
| 1 | desktop, keys | | Station approach and lane: Sapporo (28,11), where you come out of the station, to the Clock Tower square (42,15), the lane on row 15 over the seam to Asahikawa (5,15), through the ramen gate (12,13) to Heiwa-dori, to Asahikawa's station front (32,10); and back |
| 2 | desktop, keys | | Street: Minami-Odori at Sapporo (45,32) east to its end (55,32), north to row 29, east over the seam to Asahikawa (20,29), the foot of the path to Asahibashi; and back |
| 3 | phone, d-pad | `&touch=1` | Lane: Sapporo (47,15) to Asahikawa (5,15) and back. Street: Sapporo (50,32) to Asahikawa (5,29) and back |
| 4 | desktop, keys | `&stitch=0` | The two routes of walk 3 |
| 5 | phone, d-pad | `&touch=1&stitch=0` | The lane, there and back |
| 6 | desktop, keys | `date=2027-02-26` in place of the 20th | The lane, Sapporo (47,15) to Asahikawa (12,15) and back: the cast is in Asahikawa and Sam stands on the alley at (7,15), walked round on row 14 or 16 |

Pass, for every leg:
- every run moves; the player arrives; no console or page error;
- stitched: 0 transition frames, 0 fade frames, the room stays `HokkaidoCity`, the HUD name is Sapporo west
  of the seam and Asahikawa east of it, and the run over the seam does not stop on it;
- `?stitch=0`: exactly one fade per crossing, landing where `tools/hokkaido.py` says: Sapporo (55, 14|15) →
  Asahikawa (4, same row), Asahikawa (0, 14|15) → Sapporo (53, same row), Sapporo (55, 28|29|30) → Asahikawa
  (3, same row), Asahikawa (0, 28|29|30) → Sapporo (53, same row);
- the player is never wholly hidden by a sprite on a route cell.

Also, by hand in the same script: from Sapporo (54,7) a key held north does not get onto the railway (the
row-6 fence); in and out of the office's lobby by its door (51,13) from (51,14), landing back on (51,14).

**The train and the rail corridor.** Stand on Sapporo (54,7). The first train comes 3-10 s after the room is
entered and another 15-40 s after each (`src/AmbientTrains.js`); wait for `s.ambientTrains.active` with
`a.x <= 56 * s.GRID_SIZE && a.x + a.width >= 56 * s.GRID_SIZE` and take the screenshot then. Pass: the train
is drawn whole on both sides of the seam, and the two fences (rows 2 and 6), the gravel and the track are
unbroken lines across it. Desktop and phone.

**Screenshots**, all to `/work/media/`, each opened with the Read tool and listed in the result's `media`:

- `514-seam-before-after.png`: "the seam screenshot used for #493 part 1 and the new one", one image. Before
  is the city at f143452d (the commit before #494):
  `git worktree add --detach /tmp/514-before f143452d`, in its `gamev2/`
  `node tools/play.js render HokkaidoCity /tmp/514/before.png`, then
  `git worktree remove --force /tmp/514-before`. After is the same command here. Crop both to city cells
  x 40..73, y 0..35 (64 px a cell), halve them, paste side by side with Pillow.
- `514-<size>-lane.png` (player on Sapporo (54,15)) and `514-<size>-street.png` (Sapporo (55,29)) for
  `desktop`, `phone`, `portrait`; `514-<size>-lane-night.png` and `-street-night.png` (`&tod=night`) and
  `514-<size>-train.png` for `desktop` and `phone`; `514-desktop-lane-0226.png` (walk 6, beside Sam).

**"Reads as one city"** is judged from those, and means all of:
- each street's ground runs over the seam line on the same rows with no gap, step or stray kerb (the road's
  kerbs line up on rows 28-30; setts meet asphalt edge to edge on rows 14-15);
- nothing drawn is cut, doubled or missing at the seam line, by day and by night, and the night is the same
  on both sides;
- the rail corridor and the train are as above;
- no hedge wall or fence runs down the seam where a street crosses it.

Say plainly in the summary what does and does not read. These are known, already recorded, and are not this
ticket's to change: two snowbanks side by side on rows 7-12 (Sapporo 55, Asahikawa 0) and the alley's props at
its west end are #496's (Asahikawa's west edge); the setts-to-asphalt change on the seam line and the hedge at
the river's head (Sapporo (54..55, 17..22)) were decided in #513 and #494. If a crossing itself fails a point
above and it is not a blocking cell, do not redesign here: return `needs_info` with the screenshot and what
fails.

**A blocking cell** is one of:
1. a cell of a street's own ground at the seam that refuses a step: Sapporo (43..55, 14..15) and
   (54..55, 28..33); Asahikawa (0..1, 14..15), row 15 from the seam to the alley's east end, and
   (0..22, 28..30);
2. a cell on a walk's route where the browser refuses a step that `node tools/play.js goto` takes, or the
   reverse;
3. a route cell on which the player is wholly hidden;
4. an NPC who wanders onto a seam cell or shuts a crossing (`node tools/play.js wanderers` is the judge).

**What is not a blocking cell:** the alley's furniture on Asahikawa's row 14 (crates (2,14), stockpot (3,14),
lantern posts (6,14) and (10,14)). They are objects a player sees, placed by the alley's rule ("Ramen alley" in
`docs/landmarks-and-towns.md`: row 15 is the way through, row 14 or 16 the way round somebody), `IN_LANE`
lands past them, and #513 left them to `wanderers`, which names nobody. The banks, heaps and hedges that close
the seam between the crossings are pinned by "Hokkaido: the seam is a ploughed bank…". Somebody of the cast
standing on the alley (walk 6) is walked round. Leave all of these; mention the crates in the summary for #496.

## Changes

**None, if no blocking cell is found.** Do not commit the scratch script or the screenshots.

**If one is found**, fix it where it is made, never in `config.json` or a `.tmj` by hand:

| Kind | Where |
|---|---|
| 1, 3 in Sapporo | `tools/generate_sapporo.py`: the stamp, `bank(...)` cell or tree that stands on or over the cell (the lane's rows come from `LANE = hk.S_LANE`, the street's from `SEAM_ROAD` / `MINAMI`); move it off the street's rows, as #513 moved the tree to (45,16) |
| 1, 3 in Asahikawa | `tools/generate_asahikawa.py`: the same, in the alley block or the west border loop (`hk.A_LANE`, `hk.A_ROAD`) |
| a seam cell or landing that disagrees between the two districts | `tools/hokkaido.py` (`S_*`, `A_*`, `IN`, `IN_LANE`), then both generators |
| 4 | move the prop that makes the pinch; do not add to `tools/wanderers_known.json` |
| 2, with the map right in both | a bug in `src/`, not a map fix: do not fix it here; report it under `noticed` with the cell, the URL and the screenshot |

Then regenerate, from `gamev2/` (only the towns touched):

```bash
python3 tools/generate_sapporo.py; python3 tools/generate_asahikawa.py
python3 tools/generate_houses.py --lobbies Sapporo        # only if a tower's door cell moved
python3 tools/config_to_tiled.py Sapporo Asahikawa        # plus any lobby rebuilt
node tools/play.js lint Sapporo Asahikawa HokkaidoCity    # 0 errors
python3 tools/make_worldmap.py --pil
python3 tools/check_distinct.py                           # --update only if it reports a change that is not worse
```

Update the test that pinned the old cell, strictly (`tools/tests/hokkaido.test.js`, `sapporo.test.js`,
`asahikawa.test.js`), add the cell to the "nothing standing on them" boxes of the #513 test if it was outside
them, and correct any sentence of `docs/landmarks-and-towns.md` ("Layout and seam", the Clock Tower block,
Asahikawa's bullets) the fix makes wrong. Walk the affected route again in the browser and retake its
screenshots. One commit: `gamev2: <what moved and why> (#514)`. Name the rooms rebuilt in the summary (map
data is serial).

## Data and interfaces

None expected. A fix may move a stamp or a bank cell in `rooms.Sapporo` / `rooms.Asahikawa` (and their
`.tmj`, the world map); the seam rows (rail 2-6, lane 14-15, street 28-30), the transporters of
`hokkaido.seams()` and every room key stay unless the fix is in `hokkaido.py`, which the summary must say.

## Tests

Run from `gamev2/`. Stop the servers when done: `node tools/browser/serve.js stop`.

- **Always:** the walks and screenshots above; then, with no other test running,
  `REGRESS_TIME_SCALE=6 node tools/browser/regress.js` once (it starts and stops its own servers; raise the
  scale if its `frame time:` line is over about 100 ms). Report the tally. With no fix this branch has
  nothing the regression runs that master lacks, so failures that open tickets already describe are named in
  the summary with their numbers and not chased: the suite's time cap (#547), the career lift checks (#537,
  #546). Any other failure, and any failure of `seam-stitched`, `seam-unstitched` or a boot check, is looked
  into.
- **With no fix:** also `node tools/test_game.js hokkaido sapporo asahikawa` and `node tools/play.js check`,
  once each, as the record that part 1's checks hold where the walk was made.
- **After a fix:** `node tools/test_game.js hokkaido sapporo asahikawa lobbies` while working; then once
  each, all passing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
  `python3 tools/check_generators.py` (0 skipped), `python3 tools/sync_cities.py --check`,
  `python3 tools/check_distinct.py`, `python3 tools/rehearse_blog.py`, and the regression as above. A unit
  test that fails without touching Hokkaido is checked against `origin/master` once and reported, not fixed
  (#536 / #538 and #527 / #544 are open for two such).

The summary states, separately: what was walked (size, input, stitched or not, date), what was looked at,
what could not be checked, and the verdict on "one city" with the residuals named.

## Risks and open questions

- **The verdict is a judgement.** The design-stage look says the two crossings read as streets that carry on
  and the stretch between them still reads as a border (the twin banks); that border is #496's. If the owner
  wants it gone under this ticket, that is a layout change to both generators, not a blocking-cell fix.
- **The crates on the lane's north row** are two cells past the seam. They are left by the rule above; if the
  owner counts them as blocking, the fix is in `generate_asahikawa.py` (the two stamps at (2,13) and (3,13),
  with `IN_LANE['Asahikawa']` back to 3 and the alley tests), and belongs with #496.
- **The regression may not finish here** until #547 lands; the ticket's "passes" then rests on master's
  state, not on this change. Say exactly what ran and how it ended.
- **Slow frames** (about 24 fps under software WebGL): waits go through `hold` / `until`, never a fixed
  sleep between presses; a held key can overrun by a cell, which `walkTo` absorbs by routing again.
- **Map data is serial**: only if a fix is made does this rebuild Sapporo or Asahikawa; #496 and #518 touch
  the same generators and must not run beside it.
