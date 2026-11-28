# Lake Biwa posts: re-home Dylan's five posts and re-measure the start rooms (#382)

Part 3 of 3 of #269. Parts 1 and 2 are on master: the room, its art, districts and `LANDMARKS` rows (#380),
and its dot on the Map (#381). Paths are from `gamev2/`; cells are Lake Biwa's own (district-local).

## Context

Dylan's five posts about cycling round Lake Biwa (2 to 7 November 2025: 568, 590, 615, 636, 681) still stand
on Osaka's streets, where they were parked before the lake existed. They should stand at the places they are
about. Moving them changes who is in which room on those days, so the room a player starts in
(`Trips.startFor`) and the dots lit on the Map change too; both have to be measured against the real maps,
pinned in tests and written down.

Everything below was done on a scratch copy of this checkout and measured (rehome applied, tests edited, all
five checks and `rehearse_blog.py` run, the Map and two placements looked at in Chromium). Nothing in the
plan is a guess, but the implementer re-runs it: the committed result must come from the tool.

## Approach

Data only: one `blog_to_npc.py --rehome` run rewrites NPC states in `config.json`. No map, tile, palette,
`places`, `trips` or `src/` change; `Trips.startFor` and `Places.layout` keep their rules. The rest is tests
and docs.

**The move** (from `gamev2/`; `--dry-run` first, it prints the same lines and writes nothing):

```
python3 tools/blog_to_npc.py \
  --rehome Dylan 2025-11-02 "LakeBiwa · the Otsu lakefront" \
  --rehome Dylan 2025-11-03 "LakeBiwa · Hill viewpoint (area)" \
  --rehome Dylan 2025-11-04 "LakeBiwa · Hikone Castle" \
  --rehome Dylan 2025-11-05 "LakeBiwa · the lakeside tunnel" \
  --rehome Dylan 2025-11-07 "LakeBiwa · the Otsu lakefront"
```

| Date | Post | From (Osaka) | To (LakeBiwa) | Where that is | Bump from |
|---|---|---|---|---|---|
| 2025-11-02 | 568 | (39,19) | (17,27) | the quay, beside the Biwaichi sign | (17,28), north |
| 2025-11-03 | 590 | (17,35) | (37,24) | the hilltop, at the rail on its brow | (36,24), east |
| 2025-11-04 | 615 | (39,19) | (34,12) | the keep's apron, west of the steps (35-36) | (35,12), west |
| 2025-11-05 | 636 | (14,6) | (25,3) | beside the tunnel mouth (a monkey at (24,3)) | (25,4), north |
| 2025-11-07 | 681 | (30,17) | (17,27) | the quay again | (17,28), north |

Each cell is outdoors, free, walked to from the towpath (9,32), not a door front and not a seam cell
((9,35), (10,35)). 6 November has no post: Dylan stays at the tunnel (25,3). On the 8th they are on Hakata's
platform (694), as today. Dialogue, photo, `voice` and `posts` go along unchanged. A second run of the same
command moves nothing. If the dry run prints any other cell, stop and find out why before writing (another
ticket has changed the room or the resolver).

**Start rooms, measured** (every day 30 Sep to 20 Nov 2025, as nobody / James / custom / Bailey / Damian /
Dylan / Julia, `newPlayer` true and false, before and after). Exactly three starts move, the same for new and
returning players:

| Day | Played | Before | After |
|---|---|---|---|
| 2025-11-03 | Bailey | Osaka (15,37) | Shirakawago (21,11), two cells from Damian (19,12) |
| 2025-11-04 | Bailey | Osaka (37,17) | Shirakawago (21,11), two cells from Damian (19,12) |
| 2025-11-05 | Damian | Osaka (16,8) | Shirakawago (31,5), two cells from Julia (29,5) |

Why: on those days the three friends are one to a room, all outdoors (or a station interior, which loses the
tie), so the room fewest hops from home wins: Shirakawago 6, Lake Biwa 7, Toyama 7 (Osaka was 5).
**Bailey's 2 November start does not move** (the ticket expected it to): it has been Karuizawa (19,10) since
#263, one hop from home. **Nobody ever starts at Lake Biwa**: it is the furthest room from home with one
friend in it. This matches the plan's stubbed table for the 3rd, 4th and 5th.

**The Map.** Lake Biwa's dot is lit on 2 to 7 November (not when playing Dylan); Osaka's is no longer lit on
those days. All hard rules hold in all seven views, on all six days, whoever is played, standing at the start,
Lake Biwa, Osaka, Nara, Tokyo, Kanazawa or Shirakawa-go (4046 layouts: every label fits, inside the picture,
off the flight's course, on no other label and no dot).

One existing assertion breaks: the Karuizawa-day test (#263) asks, on the landscape phone, that Karuizawa's
lit label is at most 65 px from its dot and Tokyo's beside its dot. On 2 November, with Lake Biwa lit, the
test's label boxes give 72 to 78 px and put Tokyo's on a 50 to 58 px leader. **The game does not draw that**:
in Chromium at 844x390 Karuizawa's label is beside its dot standing in Karuizawa and 64 px off standing in
Tokyo (as before the move), Tokyo's and Lake Biwa's are beside theirs. The test's boxes are taller than what
is drawn (34 px against 26 at 26px text; 22 against 16 on desktop; widths at 0.5 em match), and those 8 px
are what push Lake Biwa's label off the spot left of its dot. So the test gets a third row, the box as drawn
(`w` at 0.5 em, `h = font`), on which the rule stays as strict as it is; on the two taller allowance rows the
rule is relaxed only on the landscape phone and only while Lake Biwa is lit (Karuizawa at most 80 px, Tokyo
at most 60 px). `Places.js` is not changed: making a lit small place choose after the towns would undo #268's
decision and move labels on every other day.

## Changes

One commit: `gamev2: Dylan's five Lake Biwa posts stand at the lake ... (#382)`.

- **`config.json`** - written by the command above only (about 150 lines of NPC states): `LakeBiwa` gets a
  hidden Dylan (`present: false`, base cell (17,27)) with the five states and `2025-11-08: {present: false}`;
  Osaka's Dylan keeps `{present: false}` on the five dates; Dylan's defs in Asahikawa, FukuokaStation, Market,
  Sapporo, Sendai, Tokyo and TokyoStation gain `{present: false}` on them. No hand edits.
- **`tools/districts.py`** - delete the `('Dylan', '2025-11-05')` waiver: `UNCOVERED = {}`
  (`test_shipped_coverage` fails while a covered day is still listed).
- **`tools/test_blog_to_npc.py`** - beside `IN_KARUIZAWA`, add `AT_LAKE_BIWA`, `(NPC, date) -> (spot, cell,
  post)` for the five rows above, and check it in `test_shipped_whereabouts` the way the Karuizawa loop does,
  with `b.all_spots(cfg)` (the hill is an `(area)` spot, which `find_spots` does not list): the spot's room
  is `LakeBiwa`, `rooms_on` is `['LakeBiwa']`, the cell, `posts` / `photo` / four dialogue lines, the cell is
  not in `doorway_cells`, Osaka's state is `{'present': False}`, no station holds them, and `b.rehome` to the
  same spot on a copy leaves the state equal. Then: `resolve_pos` on 2025-11-06 is `(True, 25, 3)` and
  `'LakeBiwa' not in rooms_on(cfg, 'Dylan', '2025-11-08')`. `OFF_THE_PLATFORM` stays as it is.
- **`tools/tests/kansai.test.js`** - a new test, `Lake Biwa: Dylan's five posts are told at the quay, the
  hill, the keep and the tunnel, and the three starts they move open in Shirakawa-go (#382)`, modelled on
  `karuizawa.test.js`'s "are told there" test:
  - per row of the table: the state in `LakeBiwa` (`present`, cell, `photo`, `posts`), four lines matching
    `/Lake Biwa/`, `/flat tyre/`, `/Biwaichi/`, `/Nagahama/`, `/Lake Biwa/`, `assets/photos/<post>.png`
    exists, Osaka's state is `{ present: false }`, no other room has them present, no transporter within one
    cell;
  - as the game resolves each day 2 to 7 November, `Trips.membersByRoom` has exactly Dylan in `LakeBiwa` at
    the row's cell ((25,3) on the 6th), and nobody there on the 1st and the 8th;
  - stitched and `?stitch=0` (`worldWith(stitch)`, `world.date = date`, `world.enter('LakeBiwa', 9, 32)`):
    path to the "bump from" cell, every step moves, the bump in the row's direction does not move and gives
    `kind: 'npc'` with Dylan's lines, photo and post id;
  - starts, for `newPlayer` false and true: the three "After" rows exactly (`{ room, x, y }`), each within two
    cells of the friend named; Bailey on 2025-11-02 still `{ room: 'Karuizawa', x: 19, y: 10 }`;
    `hopsFrom(config, 'Tokyo')` has `Shirakawago < LakeBiwa` and `Shirakawago < Toyama`; and for every day
    2 to 7 November and every character (nobody, `james`, each member) the start room is neither `LakeBiwa`
    nor `Osaka`.
- **`tools/tests/madeup-towns.test.js`** - the five Dylan rows of `moved` become `'LakeBiwa'`, with the
  comment "at the lake itself since it was built (#382); Osaka's streets until then". The `OsakaStation` loop
  and the 16 / 18 November starts stay.
- **`tools/tests/karuizawa.test.js`** - the start-room comment says "Dylan in Osaka": make it "Dylan at Lake
  Biwa (in Osaka until #382)", and compare `hops[KEY]` with `hops.LakeBiwa` as well. Its "only start that
  moved" is true of #263; say so ("by this ticket").
- **`tools/tests/japan-map.test.js`**
  - `on('2025-11-06')` is `['Kanazawa', 'LakeBiwa']`; rewrite the comment above it (Dylan's day is at the
    lake, which lights Lake Biwa's dot and not Osaka's).
  - Karuizawa-day test (#263): `on('2025-11-02')` is `['Karuizawa', 'LakeBiwa', 'TokyoCity', 'Toyama']`, as
    Julia `['LakeBiwa', 'TokyoCity', 'Toyama']`, as Bailey `['Karuizawa', 'LakeBiwa', 'Toyama']`. The rows
    become `[[h, 0.5, true], [h, 0.5, false], [h, 0.62, false]]` (`[here, em, drawn]`), the box height
    `drawn ? font : Math.ceil(font * 1.2) + 2`, the count `views.length * 2 * 5 * 2 * 3`, and the extra rule:

    ```js
    if (W === 1280 && !kz.minor) {
        const off = (key) => { const d = dots.find(o => o.key === key), b = spots[key].box; return Math.max(b.x0 - d.x, d.x - b.x1, b.y0 - d.y, d.y - b.y1); };
        // the allowance boxes are taller than the label drawn; on the landscape phone, with Lake Biwa lit (#382) ...
        const allowed = k !== 1 && !drawn && !dots.find(d => d.key === 'LakeBiwa').minor;
        if (!allowed) assert.ok(!spots.TokyoCity.leader, `${why}: Tokyo's label stands off its dot`);
        else assert.ok(off('TokyoCity') <= 60, `${why}: Tokyo's label is ${off('TokyoCity')} px from its dot`);
        if (k === 1) assert.ok(!spots.Karuizawa.leader, `${why}: Karuizawa's label stands off its dot`);
        else assert.ok(off('Karuizawa') <= (allowed ? 80 : 65), `${why}: Karuizawa's label is ${off('Karuizawa')} px from its dot`);
    }
    ```

    with a comment giving the measured sizes ("Karuizawa" is 78x16 on desktop, 123x26 on the landscape phone).
    This passes on the scratch copy (575 passed).
  - a new test, `the Map on the days told at Lake Biwa: its dot is lit and every label still reads, in every
    view, whoever is played (#382)`, a copy of the Nara-day test (#268) with: the present sets asserted
    first (2 Nov above; 3 and 4 Nov `['LakeBiwa', 'Shirakawago', 'TokyoCity', 'Toyama']`; 5 Nov `['Kanazawa',
    'LakeBiwa', 'Shirakawago']`; 6 and 7 Nov `['Kanazawa', 'LakeBiwa']`; not lit on 1 and 8 Nov, nor on any
    of the six days as Dylan); the six dates; `here` in `[start, 'LakeBiwa', 'Nara']`; the three boxes above;
    the same five hard assertions; and `LakeBiwa.minor === !(here === 'LakeBiwa' ||
    present.includes('LakeBiwa'))`. No "beside its dot" rule: on phones Lake Biwa's label can stand off on a
    leader.
- **Docs**
  - `docs/trips-and-dates.md`, "Where the player starts": after the #263 sentence, add the three changes
    with cells and the reason (one friend to a room; Shirakawa-go is 6 hops from home, Lake Biwa and Toyama
    7), that Bailey's 2 November start is unchanged, that nobody starts at Lake Biwa, and that
    `kansai.test.js` pins them. In the #263 sentence "one friend in each of Karuizawa, Osaka and Toyama"
    becomes "... Karuizawa, Osaka (Lake Biwa since #382) and Toyama".
  - `docs/landmarks-and-towns.md`: the Lake Biwa bullet's last sentence (lines 515-516) becomes what was
    done: the command, the five cells, the 6th at the tunnel, the start rooms by reference to
    `trips-and-dates.md`; the Map note above it (lines 483-484) gains "on 2 to 7 November its own dot is lit";
    in Osaka's "Posts" table, take 568, 615 and 636 out of the first Osaka row and replace the 590 / 681 row
    with "moved to Lake Biwa by #382; no longer Osaka's"; in the Karuizawa section (line 722) "Dylan in
    Osaka" becomes "Dylan at Lake Biwa".
  - `docs/blog-pipeline.md`, "Re-homing a placement": one sentence after the Nara / Himeji / Okayama ones:
    Dylan's five Lake Biwa posts stood in at Osaka until #382 moved them, with the four spot ids.
  - `docs/hud-input-touch.md`, the Map's small-place paragraph: Lake Biwa is the fifth small place; on 2 to
    7 November it is lit and chooses with the towns; the label test's boxes are taller than the labels drawn,
    and what the Karuizawa-day test holds on which box.

## Data and interfaces

`config.json` NPC states only, as listed. No schema, API, URL or save-data change. Rooms whose NPC data
changes: `LakeBiwa`, `Osaka`, and `{present: false}` states in Asahikawa, FukuokaStation, Market, Sapporo,
Sendai, Tokyo, TokyoStation. No room layer, `.tmj`, `devhouse.world` or generator changes
(`generate_lakebiwa.py` and `generate_osaka.py` carry `npcs` over, so `check_generators.py` stays green).

## Tests

From `gamev2/` (all five passed on the scratch copy; `test_game.js` took about 11 minutes in the Workshop
container):

```
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py
python3 tools/sync_cities.py --check
python3 tools/rehearse_blog.py          # 313/313 on the scratch copy; not required by the rule, cheap to keep
```

Browser regression: `tools/browser/regress.js` (`tools/browser/README.md`; `REGRESS_TIME_SCALE` in the
container). Nothing in it names these posts or days, so no assertion should change; #408 (open) records that
it is unreliable in the container, so compare any failure with a run on the base commit.

Played in a browser (`python3 -m http.server`, `?notitle=1&nointro=1&date=...`), desktop 1280x960 and a
phone (844x390 and 390x844, `?touch=1`), screenshots to `/work/media/`:

- walk up the towpath from Nara on each of the five post days and read the post at its cell (lines, photo,
  caption), with keys on desktop and the d-pad on a phone; on the 6th Dylan is at the tunnel;
- start 3 and 4 November as Bailey and 5 November as Damian: the day opens in Shirakawa-go beside Damian /
  Julia; 2 November as Bailey still opens in Karuizawa;
- open the Map on 2 to 7 November: Lake Biwa's dot is lit, Osaka's is not, every label reads; on 2 November
  at 844x390 check Karuizawa's and Tokyo's labels standing in Tokyo and in Karuizawa;
- Osaka on those days: Dylan is not at the wheel, the sakura, the crab house or the platform's machines.

## Risks and open questions

- **Labels far from their dots on phones** stay the known cost of the small places' dots (#68's Risks). Lit,
  Lake Biwa's label is beside its dot in the views looked at; unlit it stands up to 110 px off on the
  landscape phone, as since #381. Not changed here.
- **The relaxed test rows** are a judgement: the strict rule now rests on a box measured in one browser
  (Chromium, the game's own pixel face). If the implementer measures a different drawn height, use that
  height for the `drawn` row and keep the rule strict there.
- **Merge order with Osaka work** (#398 is open and edits Osaka's `config.json` rooms): both touch
  `config.json`; whichever lands second re-runs the rehome command rather than resolving the NPC hunks by
  hand, and must not re-home 590 / 681 inside Osaka as the old "Posts" table said.
- **Starts are pinned with cells**; a later change to Shirakawa-go's ground near (21,11) or (31,5), or to
  Damian's / Julia's cells there, moves them and must update the pin.
- No open question for the owner.
