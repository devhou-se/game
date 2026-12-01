# Progression: the plan for unlocking the world (#542)

How the world opens up as the player makes progress: the regions, the rail pass, the stars that pay for it,
how it meets the dates, what is saved and the order the tickets run in.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

**This is a plan, not what is built**: `trips-and-dates.md`, `trains-and-stations.md`, `shop-and-economy.md`
and `title-intro-dialogue.md` describe the game as it is. **Fixed** means a ticket may not change it. A
**target** is the number or name the plan was drawn with: the ticket's own design may tune it, but not change
what it is. Each ticket rewrites the topic docs for what it built and marks its part here done.

The numbers (rooms, posts, days) were read from `config.json` and `tiled/` with the game's own `Trips` /
`Places` code, playing as James, at the commit the plan was written against. Nothing in it has been built or
played yet.

### a. The idea

#542: the owner does not like that the whole world is open from the first second. The idea is to start in
just Tokyo and open more by doing achievements, meeting people, perhaps learning fun facts about each member.

**A rail pass covers regions; stars from achievements add regions to it; the player picks which.**

- A **region** is everything you can walk to from a station. The room graph already falls into exactly these
  pieces: no door or seam joins two of them, only the train (seven stations) and the flight (two airports).
  So the whole gate is the two boards (`StationPicker`, from which both `TrainTravel.go` and `AirTravel.go`
  are called) and where the player is started. **No map data, no art, no barrier sprites.**
- A **star** is a completed achievement (the overlay already draws a gold star on each). New achievements
  are added for meeting the members, reading their posts, talking to townsfolk and exploring a region.
  Enough stars open a slot on the pass, and at any departures board the player spends the slot on the
  region they choose.
- **Choice, not a fixed route**, because of the dates: "Julia is in Fukuoka today" becomes a reason to pick
  Fukuoka. A fixed chain of per-region checklists dead-ends on every day its people are somewhere else.
- **The region the day's trip is based in is always open**: Tokyo on devhouse 2 days ("start in just
  Tokyo"), Hokkaido on devhouse 3 days, so a first-time visitor during a live trip still reaches the posts.
- **Off until ticket 4**: a `live` flag in the config block. Each ticket deploys without changing the game
  until the flag flips.

What the idea runs into, and the plan answers:

- **The date moves the cast, and the player with it.** `Trips.startFor` starts every player beside the cast
  wherever they are (#59, #96, #166), and the default date cycles over the trip's 27 content days. The cast
  is in the Tokyo region on only 13 of them. devhouse 3 (18 Feb 2027) is entirely in Hokkaido, and during a
  live trip the date is today. See f.
- **Nothing records meeting anyone.** See b and h.
- **There are no facts about the members** in the data, and nobody but the owner can write one. See ticket 5.
- **Returning players** have saves from an open world. See h.

Rejected:

- **Yen fares.** The wallet and the job exist, but a fare is a grind that has nothing to do with the friends.
- **Barriers inside the stitched cities.** Map data in four cities and new art, serial with the Tokyo
  redesign (#504-#508). The walk-in places come with their region instead.
- **The game date as the progress.** It would rewrite the default date, Time Travel and the live trip.

### b. What is there today

So a later ticket need not rediscover it.

- **Ways the player changes region**: the departures board (`StationPicker.confirm` -> `TrainTravel.go`);
  the flights board (the same picker, `AirTravel.go`); the boot start (`GameScene.startPosition` ->
  `Trips.startFor`, run again by `resettleNewPlayer` after `CharacterSelect.become`), which every reload,
  `?date=` and Time Travel hop goes through, there being no saved position; and the Map's click travel,
  which is debug-only (`debugManager.on('mapTravel')`). Trams, lifts, the wheel and the bicycle stay in
  one room.
- **Progress already saved**: `gamev2_painted_tiles` (cells per room; `AchievementManager.paintProgress().perRoom`)
  and `gamev2_shop` (`used`, `caught`, `stamps`, `career`). The achievements today are Paint the Board,
  Taste Tester, Regular Customer, Big Catch, Konbini Pilgrim, First Paycheck and Principal Engineer.
- **Not saved**: who the player has talked to. A runtime NPC carries what is needed: `sprite` (the member,
  by `Trips.baseOf`), `local`, `staff`, `posts` (`[{ id, title, url, lines }]`; 52 of the 65 dated stands
  have it, the 13 oldest do not).
- **The regions** are in c. **The days**: of devhouse 2's 27 content days, a member stands in the Tokyo region
  on 13 (2, 3, 7, 20, 26, 27, 30, 31 October; 1, 2, 3, 4, 18 November 2025).

### c. Regions

Fixed: the seven, their ids and what belongs to each.

| id | Name | Gates | Walked to from them | Rooms | Stores | Townsfolk | Posts |
|---|---|---|---|---|---|---|---|
| `tokyo` | Tokyo | `TokyoStation`, `HanedaStation` | Tokyo, Market, Palace, Park, Shinjuku, Karuizawa; the Haneda hall | 64 | 9 | 14 | 11 |
| `sendai` | Sendai | `SendaiStation` | Sendai | 12 | 1 | 3 | 8 |
| `hokuriku` | Hokuriku | `KanazawaStation` | Kanazawa, Shirakawa-go, Toyama | 22 | 1 | 6 | 14 |
| `kansai` | Kansai | `OsakaStation` | Osaka, Himeji, Okayama, Nara, Lake Biwa | 26 | 2 | 12 | 10 |
| `fukuoka` | Fukuoka | `FukuokaStation` | Fukuoka | 20 | 1 | 3 | 9 |
| `hokkaido` | Hokkaido | `SapporoStation` | Sapporo, Route 12, Asahikawa | 26 | 3 | 6 | 0 |
| `home` | San Franbourne | `SanFranbourneAirport` | San Franbourne | 8 | 1 | 3 | 0 |

178 rooms and 52 posts in all.

- A region lists only its gates (station and airport rooms). Its rooms are computed: everything reached from
  a gate through transporters, station `town` / airport `serves` links and `cities` membership, never by a
  train or a flight. Interiors, new districts and renamed rooms (#487) need no listing, and the plan names
  no Tokyo cell, so the Tokyo redesign (#504-#508) and this series do not touch.
- Haneda (station and hall) is walk-separate from Tokyo but is listed under `tokyo`: the airport is not a
  prize of its own, the flight is.
- A unit test holds the invariant: every room is in exactly one region, and no transporter or city joins two.
- Walk-in places (Karuizawa, Himeji, Shirakawa-go, ...) come with their region. Gating them is not planned.

### d. The pass

Fixed rules; the numbers are targets.

- **Open today** = the base region of the game date (the region of `Trips.homeFor(config, date).room`) plus
  every region on the pass. The base is not stored: on a devhouse 2 day it is `tokyo`, on a devhouse 3 day
  `hokkaido`.
- **On the pass** = `picked` (chosen by the player) plus `granted` (returning players, see h).
- **Slots** = how many of the `stars` thresholds the player's star count has reached; **free** = slots minus
  `picked.length`.
- **One slot for every region** (fixed): `stars` has exactly as many thresholds as there are regions, held
  by a unit test on the shipped config. Target thresholds `[2, 4, 7, 10, 13, 16, 19]`. Why seven and not
  six: the base moves with the date, so Hokkaido can be picked on a devhouse 2 day and Tokyo on a devhouse 3
  day, and all seven regions can take a slot. With six slots, six picks that include both bases would leave
  the seventh region shut on every date for good. With seven, a region locked today is never among the
  picks, so `picked.length` is under seven and a player at the last threshold always has a free slot for it:
  no order of picks, on any dates, leaves a region that cannot be added. A player who stays on one trip's
  dates has everything open after six picks; the seventh is for the other trip's days. A future trip based
  in a third region needs no change.
- A pick is for good. Only a region that is not open today can be picked (it is the locked row on a board),
  in any order, San Franbourne included. `picked` holds each region once.
- What is open never reads the star count: the picks in a save are honoured as they are.
- With no `journey` block, or `live` false, every region is open and nothing in g shows. The Studio, the
  editor, `play.js` and test configs are unaffected.

The config block, for ticket 1:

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

### e. Stars

Fixed: a star is one completed achievement, and every source is data. The list and the numbers are targets.
Every row has the overlay's existing shape `{ name, desc, value, total, complete }`.

| Achievement | Stars | Complete when | Read from |
|---|---|---|---|
| the seven existing | 7 | as today | as today |
| Explorer: `<region>` | 7 | 25% of the region's reachable outdoor cells are painted | `paintProgress().perRoom` |
| Hello, `<Name>` | one per `config.members` (7) | first conversation with that member's cast NPC (`Trips.isCast`, sprite base = the member) | new `met` |
| Reader | 3 | 5 / 15 / 30 different posts read to their last line | new `read`, by `posts[].id` |
| Small Talk | 3 | 5 / 15 / 30 different townsfolk (`local`) talked to | new `locals`, by name (world-unique) |
| Fun fact: `<Name>` (ticket 5) | one per member | that member's facts heard | new `facts` |

- 27 stars without the facts. The first slot (2 stars) can be earned in Tokyo on any date with nobody there:
  Explorer: Tokyo, Small Talk (14 townsfolk), First Paycheck (the tower lobbies), Regular Customer.
- **The last threshold must be reachable while one region is still locked** (fixed). That region withholds
  at most four stars (its Explorer, and Paint the Board, Konbini Pilgrim and Taste Tester, which can need
  every region), and the member being played withholds a fifth (their own Hello): 22 of the 27 remain,
  against a last threshold of 19. A player who never visits devhouse 3 also lacks Khoi, Sam and Xander (19
  remain) but needs only six slots (16). Ticket 2 holds it with a test: last threshold <= achievements - 5.
- The member being played is not in the world, so their Hello cannot be earned while playing them. Khoi, Sam
  and Xander exist only on devhouse 3 days (Time Travel reaches them; Hokkaido is the base then). The 13
  dated stands without `posts` do not count toward Reader.
- Hooks: `DialogueManager.show` (met, locals) and the end of `advance` (read). The rules are static
  functions; no code lists a name.

### f. Dates

Fixed.

- `?date=`, Time Travel, the lead-in and the live-trip rule are untouched.
- **Start**: `Trips.startFor` takes an optional filter and counts only groups standing in an open region.
  With nobody in one, the player starts at the trip's home cell, as on a lead-in day today. Without the
  filter it is today's rule, so the pinned starts in `kansai.test.js` and `karuizawa.test.js` are the
  full-pass case.
- **Default date**: when the date is cycled (no live trip), the cycle runs over the content days on which a
  member other than the one played stands in a region open on that day, when there are any. A new player
  therefore opens on one of the 13 Tokyo days, beside someone, and the cycle widens to all 27 as the pass
  grows. This keeps the rule that every player starts where there is someone to talk to. Time Travel's dots
  keep the full list, and the headless tools keep the full cycle.

### g. What the player sees

Fixed in kind; the strings are targets, and all of them go through `Hints.text`.

- **Boards** (trains and flights): a station whose region is not open is listed, dimmed, tagged
  `not on pass`, and can be selected. SPACE on it with a free slot asks first (`add Hokuriku to your pass?
  Kanazawa, Shirakawa-go, Toyama`, the places from `Places.list`); SPACE again on the same row adds the
  region, saves and boards; moving the selection drops the question. With no free slot the board's hint
  line says what is missing (`next region at 4 stars, you have 2`) and nothing else happens. The starting
  row is `cameFrom`, else the first open row, else the first row. `StationPicker.board` takes the locked
  station keys and marks rows; `step`, `scrollTop` and the touch rules are unchanged.
- **Achievements overlay**: headed by the pass (`RAIL PASS 2 of 7 regions, 5 stars, next region at 7`), then
  every achievement. The count is the regions open today (the base and the pass). With a free slot the
  header says so (`1 region to pick at any departures board`); past the last threshold, or with every region
  on the pass, there is no `next region` part. Today's panel grows 64 px a row and holds seven; with about thirty it becomes a
  scrolling list (the board's `MAX_VISIBLE` / `scrollTop` pattern). No new menu row.
- **Toasts**, through the shop's `notices` queue: a star when it is earned, and a line when a slot opens
  while some region is not yet on the pass.
- **Map**: a place in a region that is not open has a grey hollow dot and a grey label; the red "friends in
  town" mark still shows there (it is the reason to pick the region). One more legend phrase.
- **Intro**: one sentence naming the base region and the pass, from data. No new HUD element (the bar is
  measured to the pixel by `layoutHUD`).
- **Debug mode**: a checkbox in the panel that opens every region (saved in `gamev2_debug_settings` and read
  through `debugManager.on`), as `mapTravel` is. No URL parameter of its own. Map click travel and noclip stay
  ungated: they are debug tools.

### h. Saves

- One new blob, `localStorage.gamev2_journey`: `{ v: 1, picked: [ids], granted: [ids], settled: 1,
  met: {member: 1}, read: {postId: 1}, locals: {name: 1} }` (and `facts` with ticket 5). It holds no room
  key, so `roomRenames` never applies to it. Without storage the pass is empty every session, as the wallet is.
- **Returning players keep where they have been** (fixed). The grant runs on **the first boot with the gate
  live that finds no `settled` mark in the blob**, whether or not the blob is there: ticket 2 creates the
  blob while the world is still open, so its absence says nothing. That boot grants every region in which
  the painted save has a cell or the stamp card a stamp, sets `settled` and saves, before the default date
  and the start are worked out. So everything walked up to the switch-on counts, ticket 2's weeks included;
  a new player is granted nothing and marked all the same. Nothing but that boot writes `settled`, and
  nothing clears it. Granted regions take no slot.
- The grant reads the two saves as their owners do: painted room keys after `roomRenames`
  (`AchievementManager.applyRenames`), stamp ids after `Stamps.renamed`, a `vending:<room>` stamp by its
  room. A key with no cells, or one that is in no region any more, grants nothing.
- Everything in the three progress blobs only grows, except the wallet and the inventory, so a backend
  (#543) can merge two copies by union and maximum (`settled` included). This plan builds no login and
  waits for none.

### i. Tickets

In order. All are code and data only (no room, palette, `tiled/` or `devhouse.world` edit), so they can land
beside map work. Tickets 1 and 3 change nothing a player sees. The function and file names are targets.

1. **Regions and pass rules, off.** `src/utils/Journey.js` (pure functions of config, save and date, in the
   load lists of `index.html`, `tools/test_game.js` and `tools/play.js`): the regions and `regionOf`, what is
   open, stars to slots, the locked stations for a board, the start filter in `Trips.startFor`, the eligible
   days, the returning player's grant. `config.journey` with `live: false`. `tools/tests/journey.test.js`,
   including the region invariant on the shipped world. The grant is one pure function,
   `Journey.settle(config, save, painted, stamps)`: the save with the grants and the mark added, or the same
   save when it is already marked or the gate is off. The tests also hold:
   - **one threshold per region** in the shipped config;
   - **both bases bought**: Hokkaido picked on a devhouse 2 day, Tokyo on a devhouse 3 day, then four more;
     at the last threshold a slot is still free, the seventh region can be added, and after it every region
     is open on a day of each trip. With only six thresholds in a fixture, the same six picks leave no free
     slot: the case the rule exists for;
   - **settle**: no blob and painted cells in Kansai grants `kansai` and marks; **a blob that already has
     `met` / `read` but no mark, beside painted cells or a stamp from a region locked today**, grants that
     region, marks, and keeps `met` / `read`; a marked blob with new cells elsewhere is unchanged; with the
     gate off it is unchanged and unmarked; a renamed room key and a `vending:` stamp land in their region.
2. **Meeting, reading and the new achievements.** The `gamev2_journey` save, the dialogue hooks, the
   achievement rows and the star count in `AchievementManager`, the scrolling overlay, the star toast.
   Visible at once and harmless without the gate. Browser regression. It never writes `settled`; its test
   for the last threshold is in e.
3. **The boards.** Locked rows, the question, adding a region, the hint line, on both boards, by keys and by
   touch. Tested with `live` on: unit tests on a fixture config, and in the browser by intercepting
   `config.json` in playwright (as `trains-and-stations.md` suggests for a long board).
4. **Start, default date, Map, intro, grant; switch on.** Wires the start filter and the eligible days into
   boot, dims the Map, adds the intro sentence, grants returning players, adds the debug checkbox, seeds a full
   pass in the default storage of `tools/browser/browser.js` (all seven `picked`, and `settled`) so the
   existing ride and flight scenarios are unchanged, has `play.js check` survey the empty-pass start of every
   trip day too, and sets `live: true`. `Journey.settle` runs in `GameScene.create` as soon as the config is
   loaded, before `setTripDates`: the default date and the start both read what is open, and
   `AchievementManager` and `Shop` are built after them, so it reads the two saves from storage itself
   through their static helpers. Browser regression: storage as ticket 2 leaves it (a `gamev2_journey` with
   no mark) and painted cells in Osaka, on a devhouse 2 day: Osaka's row is not locked, and a reload keeps it.
   Rewrites `trips-and-dates.md`, `trains-and-stations.md`, `title-intro-dialogue.md` and the rules in
   `gamev2/CLAUDE.md` for what is built. The largest ticket and the only one that changes first
   impressions: the owner may want it split.
5. **Fun facts.** Waits for the owner's facts. Data `config.facts: { "<member>": ["..."] }`; a member adds
   one not yet heard after their lines; one star each when all are heard. No agent writes a fact about a
   real person, and with no facts for a member there is no row for them. The blog pipeline is not involved.

None of the five is built or filed yet.

### j. For the owner to confirm

The plan's recommendation in each case; a different answer changes only the part named. 1-4 should be
answered before ticket 1 starts, 6 before ticket 5.

1. Stars open slots and the player picks the region (recommended), or regions open in the trip's own order.
   Changes d and the boards' question.
2. The trip's base region is open for free on its days (recommended). Without it a first-time visitor
   during devhouse 3 stands in Tokyo and cannot reach a single post.
3. The default date keeps to days with a friend in an open region (recommended), or stays as it is and a new
   player opens alone in Tokyo on 14 days of 27.
4. Returning players keep the regions they have been in (recommended), or everyone starts again.
5. The name "rail pass", the thresholds, and 25% for Explorer.
6. The facts themselves, and whether hearing them is enough or the player should be asked one back.

Known soft spots, for the tickets that build it:

- **Read, not built.** The region split, the day counts and the hook points were read from the code and the
  shipped data; the star numbers were not played. They are targets for that reason.
- **A lead-in day with a post from the road** (someone posts from Tokyo before devhouse 3 starts): the base is
  Hokkaido, so a new player starts at the empty base, not beside the poster as today. Accepted; ticket 4 may
  add the poster's region to that day's open set if it reads badly.
- **The default date is the invasive part**: `setTripDates` must hand the cycle a filtered list while the
  date picker keeps the full one, and the terminal tools will open on a different day from a new player.
- **Explorer at 25%** of the Tokyo region may be a long walk; ticket 2 measures it.
- **The grant asks for one cell**, and the game starts every player beside the cast, so a visitor who only
  opened the game on an Osaka day has a cell in Kansai and keeps it. Accepted (question 4 is the owner's say
  on grants); ticket 1 may ask for more than a cell.
- **Switching the gate off again after it has been on**: regions first walked while it was off are not
  granted when it comes back, because the mark is never cleared. Accepted for a simple, mergeable mark.
- **The seventh threshold (19) was not played** either: it leaves three stars of margin by the count in e.
