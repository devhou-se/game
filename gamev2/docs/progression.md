# Progression: the prologue, the rail pass and the flight home (#542, #564)

How the world opens up as the player makes progress: a prologue in San Franbourne, the regions, the rail pass,
the stars that pay for it, how it meets the dates, what is saved, the rules on the two sites and the order it
is built in.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

**Built by #564**, on #542's plan, and switched on (`journey.live: true`); section i lists the steps, and
fun facts (i.10) still waits for the owner. `trips-and-dates.md`, `trains-and-stations.md` and
`title-intro-dialogue.md` describe their parts of it too. **Fixed** means a later change may not change it
without the owner. A **target** is a number, cell or line the design was drawn with:
it may be tuned while playing, but not changed in kind. Everything the owner may move (people, cells, lines,
thresholds) is data in `config.json` `journey`.

### a. The idea

#542: the owner does not like that the whole world is open from the first second. #564 keeps #542's core and
changes its start and shape:

- **A prologue in San Franbourne**, the home city (8 rooms, 3 townsfolk, an airport): "getting ready for the
  trip". A new player starts at a fixed cell at home whatever the game date. The devhouse 2 members (Bailey,
  Damian, Dylan, Julia) stand at fixed spots instead of where their dated states put them; each gives one
  checklist step that teaches one mechanic. The last, at the airport, opens the flight to Haneda.
- **Landing ends it.** Everything goes back to the normal rules: dated states, the cast where they are on
  the game date, the intro's line saying where everyone is today.
- **A region** is everything you can walk to from a station. No door or seam joins two regions; only the
  train and the flight do. So the gate is the two boards (`StationPicker`, which `TrainTravel.go` and
  `AirTravel.go` are called from) and where the player is started. **No map barriers.**
- **Tokyo is always open** after landing (the hub), and so is **San Franbourne**: the flight home is never
  locked, online or offline (#565). **On devhouse 3 days Hokkaido is open too**, with no slot
  spent: the whole devhouse 3 cast is in Hokkaido and there is no airport there.
- **Stars** are completed achievements. **Stars open slots** on a rail pass, and at any departures board the
  player spends a slot on the region they choose. Choice, not a fixed route, because of the dates: "Julia is
  in Fukuoka today" is a reason to pick Fukuoka.
- **The ending**: once every region of Japan is open, the player's home has a souvenir shelf with one thing
  from each region (San Franbourne's own included). The flight home no longer waits for it (#565). A future trip extends it with new
  regions.
- **The switch**: `journey.live`. Off, every region is open and nothing of this shows (the tools and tests
  use it).

Rejected (#542): yen fares, barriers inside the stitched cities, the game date as the progress.

### b. What was there before

- **Ways the player changes region**: the departures board (`StationPicker.confirm` -> `TrainTravel.go`), the
  flights board (the same picker, `AirTravel.go`), the boot start (`GameScene.startPosition` ->
  `Trips.startFor`, or the saved place, `SavedPlace`), and the Map's click travel (debug only).
- **Progress saved**: `gamev2_painted_tiles`, `gamev2_shop` (`used`, `caught`, `stamps`, `career`). The
  achievements: Paint the Board, Taste Tester, Regular Customer, Big Catch, Konbini Pilgrim, First Paycheck,
  Principal Engineer.
- **Not saved**: who the player has talked to and what they have read.

### c. Regions

Fixed: the seven, their ids and what belongs to each. The counts were read from the shipped world.

| id | Name | Gates | Rooms |
|---|---|---|---|
| `tokyo` | Tokyo | `TokyoStation`, `HanedaStation` | 70 |
| `sendai` | Sendai | `SendaiStation` | 14 |
| `hokuriku` | Hokuriku | `KanazawaStation` | 29 |
| `kansai` | Kansai | `OsakaStation` | 32 |
| `fukuoka` | Fukuoka | `FukuokaStation` | 21 |
| `hokkaido` | Hokkaido | `SapporoStation` | 31 |
| `home` | San Franbourne | `SanFranbourneAirport` | 11 |

- A region lists only its gates. Its rooms are computed (`Journey.regions`): everything reached from a gate
  through transporters, station `town` / airport `serves` links and `cities` membership, never by a train or a
  flight. Interiors, new districts and renamed rooms need no listing.
- Haneda (station, hall and airport) is listed under `tokyo`: the airport is not a prize of its own.
- A unit test holds the invariant: every room is in exactly one region, no transporter or city joins two.
- `journey.hub` is `tokyo`, `journey.home` is `home`. A region without a `name` is called by the town its
  first gate serves (home: `rooms.SanFranbourne.name`, which is written once in config).

### d. Rules

| Thing | Rule |
|---|---|
| Gate off | No `journey` block, or `live` false: every region open, no prologue, nothing new shown (`Journey.rows` is `[]`, though talks and reads are still recorded). Studio, editor, `play.js` and test configs stay open. |
| Prologue | `live`, a `prologue` block, and the save without `prologue: "done"`. Open: `home` only. |
| Open after landing | `hub` + `home` (#565) + the base of the game date (the region of `Trips.homeFor(config, date).room`: `hokkaido` on every devhouse 3 date, lead-in days included) + `picked` + `granted`. |
| Slots | Pickable: every region but hub and home (five). `stars` has one threshold per pickable region (unit-tested), target `[4, 7, 11, 17, 25]` (#574; was `[4, 6, 9, 12, 15]`). Free = thresholds reached − `picked.length`, never below 0. Only a region locked today can be picked; a pick is for good. |
| Ending | When every region but home is open (at boot, after a pick), `home` is added to `granted` for good, which fills the souvenir shelf (the flight to San Franbourne is open from landing: #565 changed this rule, written as #564 decided it). Home is never picked with a slot. A devhouse 3 day counts: four picks with Hokkaido free that day end it. |
| Dates | `?date=`, the default date, Time Travel and the live-trip rule are unchanged after landing. #542's filtered default date is dropped: a day with everyone in a locked region is the reason to pick it. |
| Start | Prologue: the prologue cell (or the saved place, if it is in `home`). After: the saved place only when its region is open today, else `Trips.startFor` counting only groups in open regions, else the trip's home. |
| Debug | A debug panel checkbox, `openWorld`, opens every region (offline only: debug never turns on online). |

### e. Stars

Fixed: a star is one completed achievement, and every source is data. The list and the numbers are targets.
Every row has the overlay's shape `{ name, desc, value, total, complete }`.

Every counter of the progression is a **ladder** (#574): a row, so a star and a toast, at each of several goals,
the first one small, named `<Title> I`, `II`, ... (`Journey.EXPLORE`, `Journey.LADDERS` in `src/utils/Journey.js`).
A tier carries `ladder` (and an Explorer's `region`); the Achievements list shows a ladder once (g). The new
ladders read counters that were already saved (painted cells, the stamp card, the shop's `used` and `caught`,
tickets merged: `JourneyManager.state()`), so no save field was added.

| Achievement (`Journey.rows` order) | Stars | Complete when | Read from |
|---|---|---|---|
| the seven existing | 7 | as before | as before |
| Explorer: `<region>` I–III | 3 per region (21) | 3% / 10% / 25% of the region's reachable outdoor cells painted (outdoor: a room of a `places` entry) | `paintProgress().perRoom` |
| Sightseer I–III | 3 | 3 / 6 / 12 outdoor rooms (towns or districts) set foot in | `paintProgress().perRoom` |
| Small Talk I–IV | 4 | 3 / 8 / 15 / 30 different townsfolk (`local`) talked to | `locals`, by name |
| Reader I–IV | 4 | 1 / 5 / 15 / 30 different posts read to their last line | `read`, by `posts[].id` |
| Stamp Collector I–III | 3 | 3 / 6 / 10 stamps on the card | the shop's `stamps` |
| Snack Break I–III | 3 | 1 / 5 / 12 things eaten or drunk | the shop's `used` (Regular Customer's count) |
| Gone Fishing I–III | 3 | 1 / 5 / 15 fish landed | the shop's `caught` |
| On the Clock I–III | 3 | 5 / 20 / 50 tickets merged over every job | the shop's `career` |
| Hello, `<Name>` | one per `config.members` (7) | first conversation with that member's cast NPC, the prologue's included; the row names the trip when the member is not on every one (`Talk to Khoi on devhouse 3`) | `met` |
| Fun fact: `<Name>` (parked, i.10) | one per member with facts | that member's facts heard | `facts` |

- 58 stars without the facts (27 before #574; every old goal is still a goal, so no save loses a star).
  Finishing the prologue gives 4 to 6 (three or four Hellos and First Paycheck, and often Explorer: San
  Franbourne I), so a player lands with one slot; the second (7) is one to three first tiers away in Tokyo.
- **Every threshold is reachable in the hub and home alone** (fixed, unit-tested: their outdoor rooms all
  painted, their townsfolk, their stores' stamps, no post, the Hellos of the checklist, First Paycheck and Regular
  Customer: 28 today), which implies the old rule that the last is within reach while a region is locked.
- Hooks: `DialogueManager.show` (met, never staff, locals, a James stand-in or a drinking opponent), the end of
  `advance` (read), `NPCManager.say` (locals).

### f. The prologue

Fixed in kind; the cells, people and lines are data (`journey.prologue`) and targets.

```json
"prologue": {
  "room": "HouseSanFranbourne_4_45", "x": 9, "y": 8, "standIn": "james",
  "flight": { "from": "SanFranbourneAirport", "to": "HanedaAirport" },
  "intro": { "about": ["..."], "start": "...", "landed": "WELCOME TO JAPAN" },
  "steps": [
    { "id": "drink", "member": "julia", "room": "HouseSanFranbourne_4_45", "x": 10, "y": 6,
      "label": "a drink for the flight", "where": "at home", "needs": { "stamp": "vending:SanFranbourne" },
      "ask": ["..."], "done": ["..."] },
    { "id": "money", "member": "damian", "room": "LobbySanFranbourne_36_27", ..., "needs": { "paychecks": 1 } },
    { "id": "snacks", "member": "dylan", "room": "KonbiniSanFranbourne_53_27", ..., "needs": { "stamp": "KonbiniSanFranbourne_53_27" } },
    { "id": "flight", "member": "bailey", "room": "SanFranbourneAirport", ..., "needs": { "steps": true }, "wait": ["..."] }
  ] }
```

- **A scope beside the trip and stay scoping.** `Journey.prologue(config)` is the scope (the start, the
  flight, the steps); `Trips.prologueCast(config)` builds the steps' NPC definitions (the `generate_cast.py`
  shape without `trip` or `stay`, marked `prologue: "<step>"`, stationary). `resolveNpc` takes the scope
  (`setPrologue`, beside `setTripDates`): with it, a definition marked `prologue` stands as written, every
  other travelling-cast NPC (`Trips.isCast`) is absent and no dated state applies to anyone; without it, a
  `prologue` definition is absent. One static decides: `Trips.prologueStands(npc, scope)`.
- `roomNpcs(config, room)` (`NpcStates.js`) is a room's `npcs` plus the prologue cast for it, always (so they
  despawn when the scope ends). `GameScene.syncNpcPresence`, `SpriteSystem.initialize` and `world-model.js`
  read rooms through it. The config is never changed, so the editor and Studio cannot save the cast.
- **The James swap**: each step has a stand-in, James (`standIn`, sprite `james_front`), with the same task.
  It spawns only when the player is playing that member (`Trips.spawns`). A custom character or James sees all
  four members and no stand-in. Lines name places, not people, so they read true either way.
- **Steps**: a step is done when its giver has been talked to (`asked`) and its `needs` hold: `{ "stamp" }`
  (a stamp on the card), `{ "paychecks": n }` (tickets merged over all jobs), `{ "steps": true }` (every other
  step done). Marks are sticky. The giver says `ask`, `wait` (a `steps` step before the rest) or `done`.
- **The boards in the prologue**: every row is locked but the prologue flight's `to`, which opens once every
  step is done. The locked row's hint names the first undone step by `label` and `where`.
- **Landing** (`AirTravel.go`, at the room swap under the curtain): the mark is saved, the scope ends, the
  cast is synced to the date, the menu is rebuilt; when the curtain lifts the intro's last page alone, titled
  `intro.landed`, with today's where-everyone-is line.
- **Done on another device** (online, a merge brings `prologue: "done"`): the scope ends where the player
  stands, with a toast.
- In the prologue **Time Travel is hidden**: the menu has **Checklist** in its place, the HUD date and the wall
  clocks say the calendar opens after landing.
- The friends fly with you: the cabin seats the other step-givers beside the player.

### g. What the player sees

All strings go through `Hints.text`.

- **Boards** (trains and flights): a row whose region is not open is listed, dimmed, tagged `not on pass`
  (`not yet` in the prologue), and can be selected. SPACE on it with a free slot asks (`add Hokuriku to your
  pass? Kanazawa, Shirakawa-go, Toyama`, the places from `Places.list`); SPACE again on the same row adds the
  region, saves and boards; moving drops the question. With no free slot the hint line says what is missing
  (`next region at 7 stars, you have 4`; `not yet: board the flight, the airport gate`). The starting row is `cameFrom`, else the first open row.
- **Achievements**: headed by the pass (`RAIL PASS 2 of 6 regions · 5 stars · next region at 7`, counted
  without home; `1 region to pick at any departures board`, else `every region is on your pass` once home is
  granted); in the prologue the checklist count. A scrolling list (the board's pattern: arrows, wheel, drag)
  of entries (`AchievementManager.listed`, #574): a ladder is one entry, its next tier with a `★` for each tier
  earned (the last tier, gold, when all are); the progression's rows before the shop's; what can be worked on
  first, then a row of a region not open today, dimmed with `region not open yet`, then the complete. With the
  gate off the rows are listed as they always were.
- **Checklist** (menu, in the prologue): the four steps, done or not, with where to go.
- **Menu**: offline in the prologue, **Skip Prologue** before Credits (pressed twice).
- **Toasts** through the shop's `notices`: a step done, a star, a slot opening, every region on the pass (the shelf filled).
- **Map**: a place in a region that is not open has a grey hollow dot and label; the red "friends in town"
  mark still shows there.
- **Intro**: in the prologue, pages 1 and 3 say the trip is about to start, from `intro`; after it, page 3's
  "Your rail pass" stands in place of "Have a wander".
- **The souvenir shelf** at home: one thing per open region, and all of them once home is granted.

### h. Saves and the two sites

- `localStorage.gamev2_journey` = `{ v: 1, prologue?: "done", settled?: 1, picked: [], granted: [],
  asked: {}, tasks: {}, met: {}, read: {}, locals: {} }`. Every field only grows. No room key in it.
- **Returning players, offline**: the first live boot with no `settled` grants every region in which the
  painted save has a cell or the stamp card a stamp (#542, `home` included; room keys after `roomRenames`,
  stamp ids after `Stamps.renamed`, a `vending:<room>` stamp by its room), and a save with any painted cell or
  stamp also gets `prologue: "done"`. Then `settled: 1`. Nothing else writes `settled`.
- **Online**: no skip, no grant (`settled: 1` only, so an old online save does the prologue), no debug.
  `Journey.online(win)` (`window.GAME_ONLINE` or `window.Online`) decides; nothing online-only is in the game.
- **Skip (offline)**: Menu → Skip Prologue, twice: every step marked, `prologue: "done"`, the player put at
  Haneda's `arrive`, the landing page shown. It gives no stars.
- **Online sync**: `gamev2_journey` is the fifth part, `journey`. Merge: `picked` / `granted` sorted unions,
  `asked` / `tasks` / `met` / `read` / `locals` unions, `settled` and `v` the greater, `prologue` done if either.
  Two devices offline can spend one slot twice: free slots stop at 0 and both regions stay open (accepted).

### i. Steps

Each a commit, `gamev2: … (#542)`, in this order, with `live` off until 9. Code: `src/utils/Journey.js` (the
rules), `src/JourneyManager.js` (the save and the hooks, `scene.journey`), `Trips.prologueCast` /
`prologueStands`, `setPrologue` / `roomNpcs` (`NpcStates.js`), `StationPicker` (the locked rows),
`MenuManager.rows`, `GameScene.showChecklist`, `src/Souvenirs.js`; tests in `tools/tests/journey.test.js`, the
browser checks `prologue-*` and `pass-*` in `tools/browser/regress.js`, the online run in `online/web/e2e.js`.

1. **Rules, off.** *Built.* `src/utils/Journey.js` (pure statics) in every script list that loads `world-model.js` or
   the game; `config.journey` without `prologue`; `Trips.startFor` takes `opts.open`; `journey.test.js`.
2. **The prologue scope, off.** *Built* (`play.js prologue on` plays it). `journey.prologue`; `Journey` prologue rules; `Trips.prologueCast`,
   `prologueStands`, the stand-in in `spawns`; `setPrologue`, `roomNpcs` and its three readers.
3. **Save, hooks, achievements.** *Built.* `JourneyManager.js`, the dialogue hooks, the new rows (none while off), the
   scrolling Achievements overlay.
4. **Boards.** *Built.* Locked rows, the question, the pick, the hints, the pass header, the toasts.
5. **The prologue in the game.** *Built.* The scope at boot, steps, Checklist, the menu rows, Skip, the date picker
   closed, the landing, the intro's copy, the friends on the plane.
6. **The online part.** *Built.* `journey` synced and merged; a backend test for a fifth part.
7. **Boot, Map, intro, debug, tools.** *Built.* The start rule, settle and the ending at boot, the dimmed Map, the
   intro's rail pass, `openWorld`, the world check, the regression's seeded storage.
8. **The souvenir shelf.** *Built* (empty while the gate is off). Art, the house, `Souvenirs.js`.
9. **Switch on.** *Done.* `live: true`; the topic docs.
10. **Fun facts** (parked: waits for the owner's facts). `config.facts: { "<member>": ["..."] }`, a `facts`
    save field unioned in the merge, a member adds one not yet heard after their lines, one star each. No
    agent writes a fact about a real person; with no facts there is no row.

### j. Decisions taken

The owner answered #542's open questions in #564. Taken by #564's design, each changing only the part named:

1. **No filtered default date**: a new player can land on a day when everyone is in a locked region.
2. **Online players with an existing save restart in the prologue**, nothing granted. Offline they keep where
   they have been and skip it.
3. **The ending counts a devhouse 3 day.**
4. **Thresholds, the ladders' goals and the step cells** are targets, tuned by playing (#574 set them from counts, not play).
5. **The start is inside the home**, with Julia.
6. A tab closed mid-flight has the prologue done and no landing page.
7. Skip gives no stars.
