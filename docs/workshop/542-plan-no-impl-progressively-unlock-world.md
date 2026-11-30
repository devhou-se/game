# Progressively unlock the world: the plan (#542)

Checked against `master` at `96c64d32`. Paths are under `gamev2/` unless they start with `docs/workshop`.
Numbers quoted (rooms, posts, days) were read from `config.json` and `tiled/` with the game's own
`Trips` / `Places` code, as James, and are true for that commit.

## Context

#542: the owner does not like that the whole world is open from the first second. The idea: start in just
Tokyo, and unlock more by doing achievements, meeting people, maybe learning fun facts about each member.

This ticket writes the plan only: `gamev2/docs/progression.md`. No code, config or map changes. The plan
has to settle what the idea collides with, all read from the code:

- **The date moves the cast, and the player with it.** `Trips.startFor` starts every player beside the cast
  wherever they are (#59, #96, #166), and the default date cycles over the trip's 27 content days. The cast
  is in the Tokyo region on only 13 of them. devhouse 3 (18 Feb 2027) is entirely in Hokkaido, and during
  a live trip the date is today.
- **Nothing records meeting anyone.** Progress saved today: painted cells per room (`gamev2_painted_tiles`),
  and in `gamev2_shop` the `used`, `caught`, `stamps` and `career` counters. Seven achievements read them.
- **There are no facts about the members** in the data, and nobody but the owner can write one.
- **Returning players** have saves from an open world.

**Rework 1.** The plan is written (`gamev2/docs/progression.md`, commit `f057f416`) and review found two
rules in it that do not work. This revision fixes both; everything else in the plan stands.

1. *Six slots can leave a region locked for good.* The free base moves with the date, so Tokyo can be picked
   on a devhouse 3 day and Hokkaido on a devhouse 2 day: all seven regions can take a slot, and six picks
   that include both bases leave the seventh shut on every date. Fix: one slot per region, in (d).
2. *The returning player's grant can be skipped.* It was keyed on `gamev2_journey` being absent, but ticket 2
   creates that blob while the world is still open, two tickets before the grant is wired in. Fix: a
   `settled` mark in the blob, and the grant on the first boot with the gate live that finds no mark, in (h).

## Approach

**A rail pass that covers regions; stars from achievements add regions to it; the player picks which.**

- **Region** = everything you can walk to from a station. The room graph already falls into exactly these
  pieces: no door or seam joins two of them, only the train (7 stations) and the flight (2 airports). So the
  whole gate is the two boards (`StationPicker`, which both `TrainTravel.go` and `AirTravel.go` are called
  from) plus where the player is started. **No map data, no art, no barrier sprites.**
- **Stars** = completed achievements (the overlay already draws a gold star on each). New ones are added for
  meeting the members, reading their posts, talking to townsfolk and exploring a region. Enough stars open a
  slot on the pass; at any departures board the player spends the slot on the region they choose.
- **Choice, not a fixed route**, because of the dates: "Julia is in Fukuoka today" becomes a reason to pick
  Fukuoka. A fixed chain of per-region checklists dead-ends on every day its people are somewhere else.
- **The region the day's trip is based in is always open.** Tokyo on devhouse 2 days ("start in just
  Tokyo"), Hokkaido on devhouse 3 days, so a first-time visitor during a live trip still reaches the posts.
- **Off until the last ticket**: a `live` flag in the config block. Each ticket deploys without changing the
  game until the flag flips.

Rejected: yen fares (the wallet and the job exist, but it is a grind that has nothing to do with the
friends); barriers inside the stitched cities (map data in four cities, new art, serial with #504-#508: the
walk-in places come with their region instead); making the game date itself the progress (rewrites the
default date, Time Travel and the live trip).

## Changes

### 1. Revise `gamev2/docs/progression.md`

The file exists with the sections below. **Edit it in place: only (d), (e), (g), (h), (i) and the soft spots
change, where this design is marked "Rework 1"**; a, b, c, f and the six questions stay as written. Its shape,
for reference:

Title `# Progression: the plan for unlocking the world (#542)`, a two-line summary, the usual
`A "see X" in the text names a section...` line, then the convention paragraph of `tokyo-redesign.md`: this
is a plan, not what is built; **fixed** means a ticket may not change it; a **target** is the number or
name the plan was drawn with, which a ticket's own design may tune but not change in kind; each ticket
rewrites the topic docs for what it built and marks its part here done. Then the sections below. The facts
are fixed; wording is free.

**a. The idea** - the Context and Approach above, in the plan's own words, including the three rejected
alternatives.

**b. What is there today** (so a later ticket need not rediscover it):

- Ways the player changes region today: the departures board (`StationPicker.confirm` -> `TrainTravel.go`);
  the flights board (same picker, `AirTravel.go`); the boot start (`GameScene.startPosition` ->
  `Trips.startFor`, again from `resettleNewPlayer` after `CharacterSelect.become`), which every reload,
  `?date=` and Time Travel hop goes through, there being no saved position; the Map's click travel, which is
  debug-only (`debugManager.settings.mapTravel`). Trams, lifts, the wheel and the bicycle stay in a room.
- Progress already saved: `gamev2_painted_tiles` (cells per room; `AchievementManager.paintProgress().perRoom`)
  and `gamev2_shop` (`used`, `caught`, `stamps`, `career`). Achievements today: Paint the Board, Taste
  Tester, Regular Customer, Big Catch, Konbini Pilgrim, First Paycheck, Principal Engineer.
- Not saved: who the player has talked to. A runtime NPC carries what is needed: `sprite` (the member, by
  `Trips.baseOf`), `local`, `staff`, `posts` (`[{ id, title, url, lines }]`; 52 of the 65 dated stands have
  it, the 13 oldest do not).
- The table of regions in (c), and the days: of devhouse 2's 27 content days a member stands in the Tokyo
  region on 13 (2, 3, 7, 20, 26, 27, 30, 31 October; 1, 2, 3, 4, 18 November 2025).

**c. Regions** (fixed: the seven, their ids and what belongs to each):

| id | Name | Gates | Walked to from them | Rooms | Stores | Townsfolk | Posts |
|---|---|---|---|---|---|---|---|
| `tokyo` | Tokyo | `TokyoStation`, `HanedaStation` | Tokyo, Market, Palace, Park, Shinjuku, Karuizawa; the Haneda hall | 64 | 9 | 14 | 11 |
| `sendai` | Sendai | `SendaiStation` | Sendai | 12 | 1 | 3 | 8 |
| `hokuriku` | Hokuriku | `KanazawaStation` | Kanazawa, Shirakawa-go, Toyama | 22 | 1 | 6 | 14 |
| `kansai` | Kansai | `OsakaStation` | Osaka, Himeji, Okayama, Nara, Lake Biwa | 26 | 2 | 12 | 10 |
| `fukuoka` | Fukuoka | `FukuokaStation` | Fukuoka | 20 | 1 | 3 | 9 |
| `hokkaido` | Hokkaido | `SapporoStation` | Sapporo, Route 12, Asahikawa | 26 | 3 | 6 | 0 |
| `home` | San Franbourne | `SanFranbourneAirport` | San Franbourne | 8 | 1 | 3 | 0 |

- A region lists only its gates (station and airport rooms). Its rooms are computed: everything reached from
  a gate through transporters, station `town` / airport `serves` links and `cities` membership, never by a
  train or a flight. Interiors, new districts and renamed rooms (#487) need no listing, and the plan names no
  Tokyo cell, so #504-#508 and this series do not touch.
- Haneda (station and hall) is walk-separate from Tokyo but is listed under `tokyo`: the airport is not a
  prize of its own, the flight is.
- A unit test holds the invariant: every room is in exactly one region, and no transporter or city joins two.
- Walk-in places (Karuizawa, Himeji, Shirakawa-go, ...) come with their region. Gating them is not planned.

**d. The pass** (fixed rules; the numbers are targets):

- **Open today** = the base region of the game date (the region of `Trips.homeFor(config, date).room`) plus
  every region on the pass. The base is not stored: on a devhouse 2 day it is `tokyo`, on a devhouse 3 day
  `hokkaido`.
- **On the pass** = `picked` (chosen by the player) plus `granted` (see (h), returning players).
- **Slots** = how many thresholds of `stars` the player's star count has reached; **free** = slots minus
  `picked.length`.
- *(Rework 1)* **One slot for every region (fixed)**: `stars` has exactly as many thresholds as there are
  regions, held by a unit test on the shipped config. Target `[2, 4, 7, 10, 13, 16, 19]`. Say why in the
  plan: the base moves with the date, so each trip's base can be picked on the other trip's days and all
  seven regions can take a slot. With seven slots, a region locked today is never among the picks, so
  `picked.length` is under seven and a player at the last threshold always has a free slot for it: no order
  of picks, on any dates, leaves a region that cannot be added. A player who stays on one trip's dates has
  everything open after six picks; the seventh is for the other trip's days. A future trip based in a third
  region needs no change.
- A pick is for good. Only a region that is not open today can be picked (it is the locked row on a board),
  in any order, San Franbourne included. `picked` holds each region once.
- What is open never reads the star count: the picks in a save are honoured as they are.
- With no `journey` block, or `live` false, every region is open and nothing below shows. The Studio, the
  editor, `play.js` and test configs are unaffected.

**e. Stars** (fixed: a star is one completed achievement, every source is data; the list and numbers are
targets). All rows have the overlay's existing shape `{ name, desc, value, total, complete }`.

| Achievement | Stars | Complete when | Read from |
|---|---|---|---|
| the seven existing | 7 | as today | as today |
| Explorer: `<region>` | 7 | 25% of the region's reachable outdoor cells are painted | `paintProgress().perRoom` |
| Hello, `<Name>` | one per `config.members` (7) | first conversation with that member's cast NPC (`Trips.isCast`, sprite base = the member) | new `met` |
| Reader | 3 | 5 / 15 / 30 different posts read to their last line | new `read`, by `posts[].id` |
| Small Talk | 3 | 5 / 15 / 30 different townsfolk (`local`) talked to | new `locals`, by name (world-unique) |
| Fun fact: `<Name>` (ticket 5) | one per member | that member's facts heard | new `facts` |

- 27 stars without the facts. The first slot (2 stars) is reachable in Tokyo on any date with nobody there:
  Explorer: Tokyo, Small Talk (14 townsfolk), First Paycheck (tower lobbies), Regular Customer.
- *(Rework 1)* **The last threshold must be reachable while one region is still locked (fixed).** That region
  withholds at most four stars (its Explorer, and Paint the Board, Konbini Pilgrim and Taste Tester, which
  can need every region) and the member played a fifth (their own Hello): 22 of the 27 remain, against a last
  threshold of 19. A player who never visits devhouse 3 also lacks Khoi, Sam and Xander (19 remain) but
  needs only six slots (16). Ticket 2 holds it with a test: last threshold <= achievements - 5.
- The member the player is playing as is not in the world, so their Hello cannot be earned while playing
  them. Khoi, Sam and Xander exist only on devhouse 3 days (Time Travel reaches them; Hokkaido is the base
  then). The 13 dated stands without `posts` do not count toward Reader.
- Hooks: `DialogueManager.show` (met, locals) and the end of `advance` (read). The rules are static
  functions; no code lists a name.

**f. Dates** (fixed):

- `?date=`, Time Travel, the lead-in and the live-trip rule are untouched.
- **Start**: `Trips.startFor` takes an optional filter and counts only groups standing in an open region.
  Nobody in one: the trip's home cell, as on a lead-in day today. Without the filter it is today's rule, so
  the pinned starts in `kansai.test.js` / `karuizawa.test.js` are the full-pass case.
- **Default date**: when the date is cycled (no live trip), the cycle runs over the content days on which a
  member other than the one played stands in a region open on that day, when there are any. A new player
  therefore opens on one of the 13 Tokyo days, beside someone, and the cycle widens to all 27 as the pass
  grows. This keeps the documented rule that every player starts where there is someone to talk to. Time
  Travel's dots keep the full list. The headless tools keep the full cycle.

**g. What the player sees** (fixed in kind; strings are targets, all through `Hints.text`):

- **Boards** (trains and flights): a station whose region is not open is listed, dimmed, tagged
  `not on pass`, and can be selected. SPACE on it with a free slot asks first (`add Hokuriku to your pass?
  Kanazawa, Shirakawa-go, Toyama`, the places from `Places.list`); SPACE again on the same row adds the
  region, saves and boards; moving the selection drops the question. With no free slot the board's hint line
  says what is missing (`next region at 4 stars, you have 2`) and nothing else happens. The starting row is
  `cameFrom`, else the first row that is open, else the first row. `StationPicker.board` takes the locked
  station keys and marks rows; `step`, `scrollTop` and the touch rules are unchanged.
- **Achievements overlay**: headed by the pass (`RAIL PASS 2 of 7 regions, 5 stars, next region at 7`), then
  every achievement. *(Rework 1)* The count is the regions open today (base and pass). With a free slot the
  header says so (`1 region to pick at any departures board`); past the last threshold, or with every region
  on the pass, there is no `next region` part. Today's panel grows 64 px a row and holds seven; with about
  thirty it becomes a
  scrolling list (the board's `MAX_VISIBLE` / `scrollTop` pattern). No new menu row.
- **Toasts** through the shop's `notices` queue: a star when it is earned; a line when a slot opens
  *(Rework 1: only while some region is not yet on the pass)*.
- **Map**: a place in a region that is not open has a grey hollow dot and a grey label; the red
  "friends in town" mark still shows there (it is the reason to pick the region). One more legend phrase.
- **Intro**: one sentence naming the base region and the pass, from data. No new HUD element (the bar is
  measured to the pixel by `layoutHUD`).
- **Debug menu**: a row that opens every region (`gamev2_debug_settings`), as `mapTravel` is. No URL
  parameter. Map click travel and noclip stay ungated: they are debug tools.

**h. Saves**:

- One new blob, `localStorage.gamev2_journey`: `{ v: 1, picked: [ids], granted: [ids], settled: 1,
  met: {member: 1}, read: {postId: 1}, locals: {name: 1} }` (and `facts` with ticket 5). It holds no room
  key, so `roomRenames` never applies to it. Without storage the pass is empty every session, as the wallet is.
- **Returning players keep where they have been.** *(Rework 1, fixed)* The grant runs on **the first boot
  with the gate live that finds no `settled` mark in the blob**, whether or not the blob is there: ticket 2
  creates it while the world is open, so its absence says nothing. That boot grants every region in which the
  painted save has a cell or the stamp card a stamp, sets `settled` and saves, before the default date and
  the start are worked out. So everything walked up to the switch-on counts, ticket 2's weeks included; a new
  player is granted nothing and marked all the same. Nothing but that boot writes `settled`, and nothing
  clears it. Granted regions take no slot.
- The grant reads the two saves as their owners do: painted room keys after `roomRenames`
  (`AchievementManager.applyRenames`), stamp ids after `Stamps.renamed`, a `vending:<room>` stamp by its
  room; a key with no cells, or one that is in no region any more, grants nothing.
- Everything in the three progress blobs only grows, except the wallet and inventory: a backend (#543) can
  merge two copies by union and maximum (`settled` included). This plan builds no login and waits for none.

**i. Tickets**, in order. All are code and data only (no room, palette, `tiled/` or `devhouse.world` edit),
so they can land beside map work. Tickets 1 and 3 change nothing a player sees.

1. **Regions and pass rules, off.** `src/utils/Journey.js` (pure functions of config, save and date, in the
   load lists of `index.html`, `tools/test_game.js` and `tools/play.js`): regions and `regionOf`, open, stars to slots,
   locked stations for a board, the start filter in `Trips.startFor`, the eligible days, the returning
   player's grant. `config.journey` with `live: false`. `tools/tests/journey.test.js`, including the region
   invariant on the shipped world. *(Rework 1)* The grant is one pure function,
   `Journey.settle(config, save, painted, stamps)`: the save with the grants and the mark added, or the same
   save when it is marked or the gate is off. The tests also hold, by name in the plan:
   - one threshold per region in the shipped config;
   - **both bases bought**: Hokkaido picked on a devhouse 2 day, Tokyo on a devhouse 3 day, then four more;
     at the last threshold a slot is still free, the seventh region can be added, and after it every region
     is open on a day of each trip (and, with only six thresholds in a fixture, the same six picks leave no
     free slot: the case the rule exists for);
   - **settle**: no blob and painted cells in Kansai grants `kansai` and marks; **a blob that already has
     `met` / `read` but no mark, beside painted cells or a stamp from a region locked today**, grants that
     region, marks, and keeps `met` / `read`; a marked blob with new cells elsewhere is unchanged; gate off
     is unchanged and unmarked; a renamed room key and a `vending:` stamp land in their region.
2. **Meeting, reading and the new achievements.** The `gamev2_journey` save, the dialogue hooks, the
   achievement rows and star count in `AchievementManager`, the scrolling overlay, the star toast. Visible at
   once and harmless without the gate. Browser regression. *(Rework 1)* It never writes `settled`; its test
   for the last threshold is in (e).
3. **The boards.** Locked rows, the question, adding a region, the hint line, on both boards, keys and
   touch. Tested with `live` on: unit tests on a fixture config, and in the browser by intercepting
   `config.json` in playwright (what `trains-and-stations.md` suggests for a long board).
4. **Start, default date, Map, intro, grant; switch on.** Wires the start filter and the eligible days into
   boot, dims the Map, adds the intro sentence, grants returning players, adds the debug row, seeds a full
   pass in `tools/browser/browser.js`' default storage (all seven `picked`, and `settled`) so the existing
   ride and flight scenarios are unchanged, has `play.js check` survey the empty-pass start of every trip day
   too, and sets `live: true`. *(Rework 1)* `Journey.settle` runs in `GameScene.create` as soon as the config
   is loaded, before `setTripDates`: the default date and the start both read what is open, and
   `AchievementManager` and `Shop` are built after them, so it reads the two saves from storage itself
   through their static helpers. Browser regression: storage as ticket 2 leaves it (a `gamev2_journey` with
   no mark) and painted cells in Osaka, on a devhouse 2 day: Osaka's row is not locked, and a reload keeps it.
   Rewrites `trips-and-dates.md`, `trains-and-stations.md`, `title-intro-dialogue.md` and the
   `gamev2/CLAUDE.md` rules for what is built.
5. **Fun facts.** Waits for the owner's facts. Data `config.facts: { "<member>": ["..."] }`; a member adds
   one not yet heard after their lines; one star each when all are heard. No agent writes a fact about a
   real person; with no facts for a member there is no row for them. The blog pipeline is not involved.

**j. For the owner to confirm** - the plan's recommendation in each case; a different answer changes only
the named part:

1. Stars open slots and the player picks the region (recommended), or regions open in the trip's own order.
   Changes (d) and the boards' question.
2. The trip's base region is open for free on its days (recommended). Without it a first-time visitor
   during devhouse 3 stands in Tokyo and cannot reach a single post.
3. The default date keeps to days with a friend in an open region (recommended), or stays as it is and a new
   player opens alone in Tokyo on 14 days of 27.
4. Returning players keep the regions they have been in (recommended), or everyone starts again.
5. The name "rail pass", the thresholds, and 25% for Explorer.
6. The facts themselves, and whether hearing them is enough or the player should be asked one back.

### 2. `gamev2/CLAUDE.md`

One row in the index table, after `trips-and-dates.md`:
`progression.md` | The plan for unlocking the world by progress (#542): regions, the rail pass, stars, how it
meets the dates, saves, ticket order | any work on achievements, the departures boards, where the player
starts, or a new save key.

## Data and interfaces

None in this ticket. The plan fixes, for later tickets:

```json
"journey": {
  "live": false,
  "stars": [2, 4, 7, 10, 13, 16, 19],
  "regions": {
    "tokyo":    { "name": "Tokyo",          "gates": ["TokyoStation", "HanedaStation"] },
    "sendai":   { "name": "Sendai",         "gates": ["SendaiStation"] },
    "hokuriku": { "name": "Hokuriku",       "gates": ["KanazawaStation"] },
    "kansai":   { "name": "Kansai",         "gates": ["OsakaStation"] },
    "fukuoka":  { "name": "Fukuoka",        "gates": ["FukuokaStation"] },
    "hokkaido": { "name": "Hokkaido",       "gates": ["SapporoStation"] },
    "home":     { "name": "San Franbourne", "gates": ["SanFranbourneAirport"] }
  }
}
```

and the `gamev2_journey` blob in (h), `settled` included. `stars` has one threshold per region (fixed; the
numbers are targets). Function and file names in (i) are targets. The plan's own copy of this block, in its
section d, takes the seventh threshold too.

## Tests

Docs only. From `gamev2/`, once: `node tools/test_game.js` (`repo-layout.test.js` reads every `.md` under
`gamev2/`; the new file passes if it uses only the names in this design). By hand: the plan has sections
a-j, the region table's rooms add up to 178 and its posts to 52, and the `CLAUDE.md` row is in the table.
No browser run: nothing a player sees changes.

For rework 1, also by hand: `grep -n "six slots for\|load with no" gamev2/docs/progression.md` finds
nothing; d has seven thresholds in the text and in the config block, and the reason for one slot per region;
h keys the grant on `settled` and the first live boot; ticket 1 names the both-bases case and the settle
cases, ticket 4 where settle runs and its browser scenario. Check the arithmetic once more against the
shipped data with a read-only one-liner, not a build: `Trips.homeFor` gives a Tokyo room on 2025-10-02 and a
Hokkaido room on 2027-02-18 (the two bases), and `config.members` has seven names.

## Risks and open questions

- **Read, not built.** The region split, the day counts and the hook points were read from the code and the
  shipped data; the star numbers were not played. They are targets for that reason.
- **The six owner questions in (j).** None blocks writing the plan; 1-4 should be answered before ticket 1
  is started, 6 before ticket 5.
- **A lead-in day with a post from the road** (someone posts from Tokyo before devhouse 3 starts): the base
  is Hokkaido, so a new player starts at the empty base, not beside the poster as today. Accepted; ticket 4
  may add the poster's region to that day's open set if it reads badly.
- **The default-date change is the invasive part**: `setTripDates` must hand the cycle a filtered list while
  the date picker keeps the full one, and the terminal tools will open on a different day from a new player.
- **Explorer at 25%** of the Tokyo region may be a long walk; ticket 2 measures it.
- **Ticket 4 is the largest** and the only one that changes first impressions. The owner may want it split.
- *(Rework 1; add both to the plan's soft spots.)* **The grant asks for one cell**, and the game starts every
  player beside the cast, so a visitor who only opened the game on an Osaka day has a cell in Kansai and keeps
  it. Accepted (question 4 is the owner's say on grants); ticket 1 may ask for more than a cell.
  **Switching the gate off again after it has been on**: regions first walked during that time are not
  granted when it comes back, because the mark is never cleared. Accepted for a simple, mergeable mark.
- **The seventh threshold (19) was not played** either: it leaves three stars of margin by the count in (e).
