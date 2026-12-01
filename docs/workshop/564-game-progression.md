# Game progression: the prologue, the rail pass and the flight home (#564)

## Context

The whole world is open from the first second. #542 planned a gate (`gamev2/docs/progression.md`): regions are
what you can walk to from a station, achievements earn stars, stars open slots on a rail pass, and the player
spends a slot on a region at a departures board. Nothing of it is built. #564 keeps that core, builds it, and
changes its start and shape:

- A new player starts in a **prologue** in San Franbourne, "getting ready for the trip": four friends at fixed
  spots, one checklist step each, then the flight to Haneda. The date does not move the cast until landing.
- After landing **Tokyo is always open** (the hub), **Hokkaido is open on devhouse 3 days** without a slot, the
  other regions open through the pass, and when all of Japan is open the **flight home** opens: the ending,
  with a souvenir shelf at home.
- The offline site can skip the prologue from the menu; the online site cannot, and there only the prologue
  and the pass open anything. `gamev2_journey` becomes the fifth synced save part.

Everything stays off (`journey.live: false`) until the last commit.

## Approach

Read from the code; nothing was built. Cells, lines and numbers below are **targets**: check each cell with
`node tools/play.js` and tune freely. The rules are fixed.

### Rules

| Thing | Rule |
|---|---|
| Regions | The seven of #542 (`tokyo sendai hokuriku kansai fukuoka hokkaido home`), rooms computed from the gates. Today: 208 rooms, 70 / 14 / 29 / 32 / 21 / 31 / 11. `journey.hub` = `tokyo`, `journey.home` = `home`. |
| Gate off | No `journey` block or `live` false: every region open, no prologue, nothing new shown (the new achievement rows too: `Journey.rows` is `[]` while off, though talks and reads are still recorded in the save). Studio, editor, `play.js` and test configs stay open. |
| Prologue on | `live`, a `prologue` block, and the save has no `prologue: "done"`. Open = `home` only. |
| Open after landing | `hub` + the base of the game date (region of `Trips.homeFor(config, date).room`: `hokkaido` on every devhouse 3 date, lead-in days included) + `picked` + `granted`. |
| Slots | Pickable = every region but hub and home (five). `stars` has one threshold per pickable region (unit-tested), target `[4, 6, 9, 12, 15]`: finishing the prologue gives 5 stars (four Hellos, First Paycheck; 4 when playing one of the four), so the player lands with one slot. Free = thresholds reached − `picked.length`, never below 0. Only a region locked today can be picked; a pick is for good. |
| Ending | When every region but home is open (at boot, after a pick), `home` is added to `granted` for good, and the flight row at Haneda unlocks. Home is never picked with a slot. |
| Stars | As #542 e: the seven existing, Explorer per region (25% of its outdoor reachable cells), Hello per `config.members`, Reader 5/15/30, Small Talk 5/15/30: 27. Test: last threshold <= 27 − 6 (a locked region's Explorer, Paint the Board, Konbini Pilgrim, Taste Tester, home's Explorer, the played member's Hello). |
| Dates | `?date=`, the default date, Time Travel and the live-trip rule are unchanged after landing. **#542's filtered default date is dropped**: the owner's "back to the normal rules", and online every player should share a day. A day with everyone in a locked region is the reason to pick it. |
| Start | Prologue: the prologue cell (or the saved place, if it is in `home`). After: the saved place **only when its region is open today**, else `Trips.startFor` counting only groups in open regions, else the trip's home. |
| Returning players, offline | First live boot with no `settled`: #542's grant (a painted cell or a stamp in a region grants it, `home` included), and a save with any painted cell or stamp also gets `prologue: "done"`. Then `settled: 1`. |
| Online | No skip, no grant (`settled: 1` only, so players with an old online save do the prologue), no debug (already). One static, `Journey.online(win)` = `!!(win && (win.GAME_ONLINE \|\| win.Online))`, decides; nothing else is online-only. |
| Skip (offline) | Menu → Skip Prologue, pressed twice: every step marked, `prologue: "done"`, the player is put at Haneda's `arrive` and the landing runs. It gives no stars. |

### The prologue as a scope

- Data: `journey.prologue` (below). `Journey.prologue(config)` turns it into the scope: the start, the flight,
  the steps, and raw NPC definitions per room in the `generate_cast.py base_npc` shape, marked
  `prologue: "<step id>"`, `stationary`, and with no `trip` or `stay` (those would make `Trips.baseOn` drop them).
  The definitions are built by `Trips.prologueCast(config)` in `Trips.js`, which every page and tool already loads,
  so `NpcStates.js` and the editor need no new file; `Trips.js` never names `Journey`. Each step also gets a **stand-in**: the same definition as James
  (`journey.prologue.standIn`, sprite `james_front`, name James) with `standIn: "<member>"`.
- `NpcStates.js`: `setPrologue(scope)` beside `setTripDates`; `resolveNpc(npc, date, trips, prologue =
  loadedPrologue)`. With a scope: a definition marked `prologue` stands as written, any other travelling-cast
  NPC (`Trips.isCast`) is absent, and no dated state applies to anyone. Without one, a `prologue` definition is
  absent. The decision is one static, `Trips.prologueStands(npc, scope)` (not `inPrologue`, which is
  `Journey`'s "is the scope on").
- `roomNpcs(config, room)` (new, `NpcStates.js`): the room's `npcs` plus `Trips.prologueCast(config)`'s
  definitions for that room, always (so they despawn when the scope ends). `GameScene.syncNpcPresence`,
  `SpriteSystem.initialize` (directional sprites) and `world-model.js` `npcsIn` read rooms through it.
  `Trips.membersByRoom` does not: in the prologue nothing calls `startFor` or the where-line, and outside it the
  definitions resolve absent. Config is
  never mutated, so the editor and Studio cannot save the cast into a room.
- `Trips.spawns`: a `standIn` NPC spawns only when `played === npc.standIn`; the member's own NPC is already
  gone when played. A custom character or James sees all four members and no James NPC.
- The cast stands indoors (home, lobby, 7-Eleven, airport), so no `local` wearing their look steps out
  (`castLooks`).
- A step is **done** when its giver has been talked to (`asked`) and its `needs` hold; marks are sticky.
  `needs`: `{ "stamp": "<stamp id>" }`, `{ "paychecks": n }` (tickets merged over all jobs), `{ "steps": true }`
  (every other step done). The giver says `ask`, `wait` (a `steps` step before the rest is done) or `done`.
- Boards in the prologue: every row is locked except the prologue flight's `to`, which opens once `ready` (all
  steps done; `open` itself stays `home` only until landing, so `lockedOn` says this outright). The locked
  flight row's hint names the first undone step by its `label` and `where` (`not yet: board the flight, the
  airport gate`), not a bare count, so a player who did three steps but never spoke at the gate knows why.
- Landing (`AirTravel.go`, right after the room swap under the curtain, when the scope is on and the flight is
  the prologue's): mark done, `setPrologue(null)`, `syncNpcPresence()`, rebuild the menu. When the curtain
  lifts: the intro's last page alone, titled from data, with today's where-everyone-is line, then toasts.
- Done on another device (online, `reload()` sees `prologue: "done"` arrive while the scope is on): end the
  scope where the player stands (`setPrologue(null)`, `syncNpcPresence()`, rebuild the menu, toast
  `checklist done on another device`). No move: the airport's Haneda row is the hub's, so it stays open and the
  player flies out as usual; a reload starts them at `startFor` because `home` is locked.

## Changes

One commit per step, in this order, each `gamev2: <plain words> (#542)` as the ticket asks (the plan's issue; no
attribution; the design commits stay `(#564)`).
Topic docs are updated in the step that builds the thing.

**0. Rewrite `gamev2/docs/progression.md`** as this design: a (idea: prologue, hub, ending), c (new counts),
d (rules table above), e (thresholds), f (dates and start as above), g (add checklist, menu, landing page,
home row), h (save shape, site rules, merge), i (steps 1-9 below with a done mark each, and #542's ticket 5, fun facts, kept as a parked step that waits for
the owner's facts: `config.facts`, a `facts` save field unioned in the merge, no rows without facts), j (decisions taken:
the Risks list). Drop "plan, not built" as steps land. Index line in `gamev2/CLAUDE.md` reworded.

**1. Rules, off.** New `src/utils/Journey.js` (pure statics). Script lists: everywhere `world-model.js` or the
game runs, because the world check will call it: `index.html` (between the `build:scripts` marks),
`studio/index.html`, `tools/play.js`, and both contexts of `tools/test_game.js` (the main list and `worldWith`).
The editor loads `Trips.js` only and needs nothing. `block`, `live`, `regions` / `regionOf` (through `roomRenames`), `base`, `pickable`, `clean`,
`inPrologue`, `open(config, save, date, all)`, `slots`, `free`, `nextAt`, `pick`, `finish` (the ending grant),
`settle(config, save, painted, stamps, online)`, `online(win)`. `Trips.startFor` takes `opts.open(room)`.
`config.json`: the `journey` block without `prologue`, `live: false`; write the file as the tools do
(`json.dumps(cfg, indent=2, sort_keys=True)`). `tools/tests/journey.test.js`.

**2. Prologue scope, off.** `journey.prologue` data; `Journey.prologue`, `met(needs, state)`, `progress` (marks
steps newly done), `checklist`, `ready`, `lines(step, save, state)`, `canSkip(config, save, win)`, `skip`,
`startFor(config, save, date, opts)`; `Trips.prologueCast`, `Trips.prologueStands`, the `spawns` rule; `setPrologue`,
`roomNpcs` and the three readers. Tests in `journey.test.js` / `dates-trips.test.js`.

**3. Save, hooks, achievements.** New `src/JourneyManager.js` (`scene.journey`, built in `GameScene.create`
straight after `setTripDates`): loads / writes `gamev2_journey`, `reload()`, and a 1 s `scene.time` tick that
toasts through `shop.notices`. Hooks: first line of `DialogueManager.show` (`talking(npc)`: `met` by
`Journey.memberOf`, never staff, locals, a stand-in or a drinking opponent), the end of `advance` (`read`, every
`npc.posts[].id`), `NPCManager.say` (`locals` by name). `spawnNPC` keeps `step`, `standIn`, `opponent` on the
NPC. `AchievementManager.rows()` (Paint the Board, `itemProgress()`, then `Journey.rows`) and `stars()`.
`Journey.rows` is `[]` while the gate is off, so the panel is unchanged until step 9.
`showAchievements` becomes a scrolling list (the board's `MAX_VISIBLE` / `scrollTop` pattern; W/S/arrows, wheel,
drag, arrows; `InputHandler` branch 2b passes up/down). Star toast only for the new rows (the old ones toast
themselves).

**4. Boards.** `StationPicker.board(stations, fromKey, cameFrom, locked)`: `locked[key] = { tag, ask, hint }`
from `Journey.lockedOn(config, save, date, keys, stars)`. A locked row is dimmed, tagged (`not on pass`,
`not yet`), selectable. SPACE / tap with `ask`: the line above the hint asks (`add Hokuriku to your pass?
Kanazawa, Shirakawa-go, Toyama`, places from `Places.list`), the same again picks, saves and boards; moving
drops the question. Without `ask` the line shows `hint` (`next region at 6 stars, you have 4`; `the flight home
opens when every region is on your pass`; `finish getting ready first: 2 of 4`). Start row: `cameFrom`, else
first open, else first. The Achievements overlay is headed by the pass as #542 g (`RAIL PASS 2 of 6 regions,
5 stars, next region at 6`, counted without home; `1 region to pick at any departures board`; in the prologue
the checklist count instead). Toasts: a slot opening while a region is still locked, and the flight home
opening. All strings through `Hints.text`.

**5. Prologue in the game.** `JourneyManager`: its constructor sets the scope (`setPrologue`) before anything
resolves an NPC; `talking` swaps a step NPC's `dialogue` and marks `asked`; the
tick runs `Journey.progress` (toast `checklist: travel money done, 2 of 4`); `flew(from, to)` / `landed()` called
by `AirTravel.go`; `skip()`. `MenuManager.rows(options, { online, prologue, canSkip })` (replaces the inline
`forOnline` call; in the prologue Time Travel becomes **Checklist**, offline adds **Skip Prologue** before
Credits) and `rebuild()`. `GameScene.showChecklist()` (the stamp card's kind of panel). `DatePicker.show`
returns with a toast in the prologue (menu, HUD date and wall clocks all end there; the HUD date itself is
unchanged). The Checklist panel is a new overlay: in `InputHandler`'s overlay list, its close hint through
`Hints.text`. `Intro`: prologue copy on
pages 1 and 3 from data, `show({ arrival: true })`. Friends on the plane: `Cutscene.seat(..., companions)` seats
the other step-givers one window apart (`Cutscene.riderOffsets(n)`), same sway; drop it if it is not cheap.

**6. Online part.** `online/web/Online.js`: `journey` in `PARTS`, `KEYS` (`gamev2_journey`), `GAP` 2000;
`applyConflict` calls `scene.journey.reload()`. `Merge.js`: `journey()`: `picked` / `granted` sorted unions,
`asked` / `tasks` / `met` / `read` / `locals` unions, `settled` and `v` the greater, `prologue` done if either,
other fields registers. The backend has no list of parts (`^[a-z]{1,16}$`, 8 at most): add a Go test that a
fifth part `journey` is stored and returned. `online/web/e2e.js`: seed a finished journey where it needs the
open world; add: a new account starts in the prologue with no Skip row, and a pick on one device reaches the
other. `online.md`, `online/README.md`: five parts.

**7. Boot, Map, intro, debug, tools.** `GameScene.create`: settle, `finish`, the saved-place rule,
`startPosition` through `Journey.startFor`. `showMap`: a place whose region is not open has a grey hollow dot
and label, the red mark stays; one legend phrase. Intro page 3: "Your rail pass" in place of "Have a wander"
when live. Debug panel checkbox `openWorld` (as `mapTravel`). `world-model.js` check: the prologue start and
every cast cell free, reachable, not a doorway, in `home`; every `needs` names something that exists; the
empty-pass start of every trip day; `play.js prologue on|off`. `tools/browser/browser.js`: default storage
gains a finished journey (five `picked`, `granted: ["home"]`, `settled`, `prologue`), exported for fresh
profiles; `regress.js` scenarios (Tests).

**8. Souvenir shelf.** `tools/generate_house_art.py`: `home-souvenir-shelf_0_0` (2 wide, at-wall, house look).
`tools/generate_houses.py`: an extras table puts it against the back wall of `HouseSanFranbourne_4_45`, in front of
the shoji at room cells (7,4)-(8,4) (the floor's columns 2-3, free in its `kotatsu` layout; bumped from the cushions
at (7,5)/(8,5); (5,4)-(6,4) stay reachable through (6,5); assert layout and mirror). Re-run, `config_to_tiled.py`, lint,
render. New `src/Souvenirs.js`: on room load draws one 8x8 picture at 4x per region on the shelf
(`regions.<id>.souvenir`: name and shape) for hub, pass regions, and all once home is granted. `Interactions`
rule `souvenirs`: a bump toasts what is on it. If the art does not hold up, leave the shelf out and say so.

**9. Switch on.** `live: true`; `trips-and-dates.md`, `trains-and-stations.md`, `title-intro-dialogue.md`,
`online.md`, `gamev2/CLAUDE.md` (save-key rule, index) and the regress count in `working-on-issues.md` say
what is built.

## Data and interfaces

```json
"journey": {
  "live": false, "hub": "tokyo", "home": "home", "stars": [4, 6, 9, 12, 15],
  "regions": {
    "tokyo":    { "name": "Tokyo",          "gates": ["TokyoStation", "HanedaStation"] },
    "sendai":   { "name": "Sendai",         "gates": ["SendaiStation"] },
    "hokuriku": { "name": "Hokuriku",       "gates": ["KanazawaStation"] },
    "kansai":   { "name": "Kansai",         "gates": ["OsakaStation"] },
    "fukuoka":  { "name": "Fukuoka",        "gates": ["FukuokaStation"] },
    "hokkaido": { "name": "Hokkaido",       "gates": ["SapporoStation"] },
    "home":     { "name": "San Franbourne", "gates": ["SanFranbourneAirport"] } },
  "prologue": {
    "room": "HouseSanFranbourne_4_45", "x": 9, "y": 8, "standIn": "james",
    "flight": { "from": "SanFranbourneAirport", "to": "HanedaAirport" },
    "intro": { "about": ["Today you all fly from San Franbourne to Japan.", "…"], "start": "…", "landed": "WELCOME TO JAPAN" },
    "steps": [
      { "id": "drink", "member": "julia", "room": "HouseSanFranbourne_4_45", "x": 10, "y": 6,
        "label": "a drink for the flight", "where": "at home", "needs": { "stamp": "vending:SanFranbourne" },
        "ask": ["…"], "done": ["…"] },
      { "id": "money", "member": "damian", "room": "LobbySanFranbourne_36_27", "x": 10, "y": 7,
        "label": "travel money", "where": "the pyramid tower's lobby", "needs": { "paychecks": 1 } },
      { "id": "snacks", "member": "dylan", "room": "KonbiniSanFranbourne_53_27", "x": 13, "y": 8,
        "label": "snacks for the flight", "where": "the 7-Eleven", "needs": { "stamp": "KonbiniSanFranbourne_53_27" } },
      { "id": "flight", "member": "bailey", "room": "SanFranbourneAirport", "x": 19, "y": 2,
        "label": "board the flight", "where": "the airport gate", "needs": { "steps": true }, "wait": ["…"] }
    ] } }
```

- Lines name places, not people, so they read true when James stands in. Julia teaches the stamp card (the
  machines are at SanFranbourne 9-10,46-47, five cells from the home's door), Damian the job, Dylan the shop
  and energy, Bailey the board ("the trains in Japan work the same way").
- Save: `gamev2_journey = { v: 1, prologue?: "done", settled?: 1, picked: [], granted: [], asked: {}, tasks: {},
  met: {}, read: {}, locals: {} }`. Every field only grows. No room key in it.
- No API or schema change on the backend. No new key binding. No HUD element.

## Tests

Unit (`node tools/test_game.js journey trips online menu`, then the area of each step):

- Regions: every shipped room in exactly one region; no transporter or city joins two; one threshold per
  pickable region; the prologue's rooms, flight ends, members and `needs` exist; `regionOf(prologue.room)` is
  `home`; no prologue definition shares a name and room with a room NPC.
- Open: gate off, all; prologue, `home` only; after it on 2025-10-20 `tokyo`; on 2027-02-20 and on the lead-in
  day 2027-01-25 `tokyo` + `hokkaido` with an empty pass (Sapporo not locked at HanedaStation, the other four
  are); a pick needs a free slot and a locked region; four picks on a devhouse 3 day grant `home`, and it
  stays on a devhouse 2 day; `home` cannot be picked.
- Prologue scope: on any date (both trips) the four stand at their cells, no dated cast resolves anywhere,
  staff and locals stay; off, none of the four definitions resolve and every devhouse 2 day resolves as before.
- James swap: as each member, their NPC is gone and James spawns on that cell with that step; as James or
  `custom`, no James.
- Steps: `asked` + `needs` in either order; `steps` waits for the rest; marks stick; `skip` marks all.
- Merge overspend: two devices each spend the same one slot offline; the union holds two picks, `free` is 0, not
  negative, and both regions stay open.
- Script lists: `Journey` is defined in the Studio page's list and both `test_game.js` contexts; `Trips.js` has no
  `Journey` in it (the editor loads `Trips.js` alone).
- Sites: `canSkip` true offline, false with `GAME_ONLINE` or `Online`; `settle` online grants nothing and
  leaves the prologue; offline grants (the #542 cases) and ends the prologue only for a save with cells or stamps.
- Start: prologue start whatever the date; `startFor` with `open` skips a group in a locked region; a saved
  place in a locked region is refused.
- Board rows, `MenuManager.rows` (11 rows online and offline outside the prologue; Checklist for Time Travel
  inside; Skip only offline), the journey merge (idempotent, either order, done wins), the browser seed opens
  every region on a day of each trip, the offline bundle still defines no `Online`.
- Go: `cd online/server && go vet ./... && go test ./...`.

Browser (`REGRESS_TIME_SCALE=3 node tools/browser/regress.js`; again on `--dist`): existing scenarios unchanged
by the seed (`trip-in-progress` is a fresh profile: give it the seed; `first-time-title-creator-intro` now
boots into the prologue: change only what it asserts about the start). New: `prologue-start` (fresh; a
devhouse 2 and a devhouse 3 date: home start, Julia beside, no Time Travel row, the flight row locked; at
667x375 also open the menu: the offline prologue's 12 rows, Skip added, fit the view and read);
`prologue-landing` (steps seeded, player put by Bailey: talk, bump the gate, fly, land: mark saved, dated cast
back, arrival page, Time Travel row back); `pass-hokkaido` (2027-02-20, empty pass: ride to Sapporo, Kanazawa
locked); `pass-pick` (stars seeded: ask, pick, ride, reload keeps it; no slot: hint, no ride; once by touch at
844x390); `pass-grant` (#542's Osaka case). `node online/web/e2e.js` for the online build.

Once, at the final state: the five checks of `gamev2/CLAUDE.md`, the Go tests, both regressions. Then play it
on desktop and a phone size, offline build and online build (local backend, mock GitHub): the whole prologue
with real keys, the flight, Sapporo on a devhouse 3 date, earn and spend a slot. Screenshots to `/work/media/`.

## Risks and open questions

Decided here; the owner may overrule any of them in review, each changes only the part named.

1. **Default date not filtered** (#542 j.3): a new player can land on a day when everyone is in a locked region.
2. **Online players with an existing save restart in the prologue with nothing granted**: the literal reading of
   "only the prologue and the rail pass open a region". Offline they keep where they have been and skip it.
3. **The ending counts a devhouse 3 day**: four picks with Hokkaido free that day grant the flight home for good.
4. **Thresholds, 25% Explorer and the step cells were not played.** Tune them when playing.
5. **The start is inside the home**, with Julia, not on the street: it keeps the cast clear of the townsfolk
   rule and makes the shelf's room the player's own. One line of data moves it.
6. A tab closed mid-flight has the prologue done and no arrival page; on a devhouse 3 day it reopens in Sapporo.
7. `#561` (MMO) is being built on `online/` and the game at the same time: expect conflicts in `Online.js`,
   `MenuManager.js` and `GameScene.js`.
8. Under Workshop the in-progress claims cannot be read and deploys cannot be watched. Map data touched: the
   top-level `journey` block only, until step 8 (room `HouseSanFranbourne_4_45`, one palette entry, its map).
9. The Achievements list grows from 7 rows to 27; the scrolling panel is the largest piece of new UI.

## Review

Design review, read against the code (`NpcStates.js`, `Trips.js`, `GameScene.syncNpcPresence`, `AirTravel.go`,
`MenuManager`, `Shop.stampPurchase`, `online/web/Online.js` and `Merge.js`, `online/server/internal/online`,
the script lists of every page and tool) and the shipped data (the four rooms and cells, checked with `play.js`).
Confirmed as written: the trips' dates and bases (devhouse 3's lead of 30 days, stays in Sapporo then Asahikawa,
so its base is Hokkaido on every devhouse 3 date and devhouse 2's is Tokyo), every room and step cell named (all
free, none in a doorway; Bailey's (19,2) is the pillar between the two gate pairs and does not block the
arrival cell (17,2)), the stamp ids (`vending:SanFranbourne`, the konbini's room key), the job desks in the
lobby, the three San Franbourne townsfolk all `local` (so `isCast` drops only members in the prologue), every
non-staff, non-local NPC in the config wearing a member's look, the room swap at the start of the flight's
cutscene, the backend's part rule (`^[a-z]{1,16}$`, `MaxParts = 8`, no list) and `Online.reconcile` writing the
parts before the game loads (so the boot sees the synced journey).

| # | Criticism | Fix | Adopted |
|---|---|---|---|
| 1 | "Gate off" showed the new achievement rows. The ticket asks that each commit deploys without changing the game until the switch. | `Journey.rows` is `[]` while off; recording still runs (invisible). | Yes: rules table, step 3. |
| 2 | `world-model.js` and the Studio load `Trips.js`, `NpcStates.js` and `world-model.js` from their own script lists (`studio/index.html`, the second `worldWith` context in `test_game.js`); the design named only `index.html`, `test_game.js` and `play.js`. `roomNpcs` calling `Journey.prologue` would throw in the Studio. | Build the definitions in `Trips.prologueCast` (loaded everywhere, the editor included), keep `Trips.js` free of `Journey`, and list `Journey.js` in all four lists. Unit test for both. | Yes: scope section, step 1, Tests. |
| 3 | The definitions were to take the `base_npc` shape, which carries `trip` and `stay`: `Trips.baseOn` would drop them on every date. | Say outright: no `trip`, no `stay`. | Yes. |
| 4 | `Trips.inPrologue(npc, scope)` and `Journey.inPrologue` were two functions of one name with different questions. | `Trips.prologueStands`. | Yes. |
| 5 | `open` is `home` only until landing, so by the region rule Haneda's row is locked even when the checklist is done; the design said only "locked until every step is done". And "2 of 4" does not tell a player who skipped Bailey that the gate's own step is missing. | `lockedOn` in the prologue locks every row but the prologue flight's `to`, which opens on `ready`; the hint names the first undone step by `label` and `where`. | Yes. |
| 6 | Online, another device can finish the prologue while this one is in it; `reload()` was not said to handle it. | End the scope in place, no move, a toast; the Haneda row is the hub's and stays open. | Yes. |
| 7 | `Trips.membersByRoom` was one of the readers of `roomNpcs`, but nothing asks it during the prologue and the definitions are absent outside it. | Drop it: three readers. | Yes. |
| 8 | The merge's `picked` union can spend one slot twice (two devices offline). | Accept: `free` clamps at 0 and both regions stay open; a unit test pins it. Not worth a lock for a single-player pass. | Yes (as a test). |
| 9 | #542's ticket 5 (fun facts) vanished from the plan; the ticket says to keep #542's core and adjust its list. | Keep it in section i as a parked step waiting for the owner's facts. | Yes: step 0. |
| 10 | The offline prologue menu has 12 rows (Skip added); the regression's menu checks assume 11 and phones shrink overlays to fit. | Regression seed keeps 11 for the old scenarios; `prologue-start` opens the menu at 667x375 and checks it fits. Moving Skip into the Checklist panel would keep 11 rows but the ticket says "from the menu". | Yes (the check); the move, no. |
| 11 | The Checklist panel is a new overlay, not said to be registered. | In `InputHandler`'s overlay list, hints through `Hints.text`. | Yes. |
| 12 | Shelf cells were "columns 2-3", read as room columns 2-3, which are wall. | Room cells (7,4)-(8,4), in front of the shoji; (5,4)-(6,4) stay reachable through (6,5). | Yes. |
| 13 | The ticket asks for build commits in "the repo's `gamev2: … (#542)` form"; the design overrode it with `(#564)`. | Build commits end `(#542)` as asked; the design commits stay `(#564)`. | Yes. |
| 14 | Skip gives no stars, so an offline skipper lands with no slot while a player who did the steps lands with one. | Considered granting the four Hellos and First Paycheck on skip. | No: those stars are for things done, skip is for returning players who are mostly granted regions by `settle` anyway, and the next slot is a few stars away. |
| 15 | Ending on a devhouse 3 day with Hokkaido free reads against "once every region is on the pass". | Considered letting a free-today region be picked. | No: from 18 Feb 2027 the default date is a devhouse 3 day (live, then its cycle), so Hokkaido is free almost always; making the ending need a pick that day cannot be made would strand players. Risk 3 stands. |
| 16 | Injecting the cast into `config.rooms[*].npcs` at load would touch fewer readers than `roomNpcs`. | Considered. | No: the editor and Studio save `config.rooms`, and the cast would be written into the rooms. |
