# Achievements that ease in: ladders, first tiers and a gentler pass (#574)

## Context

A player who lands in Tokyo has 5 stars (four Hellos, First Paycheck), one slot, and the next at 6. What the
Achievements list then offers (`/work/media/574-before-achievements-*.png`, read from the running game):

- The first six rows are the long ones: Taste Tester 0/32, Regular Customer 0/25, Big Catch, Konbini Pilgrim
  1/18 (every region), Principal Engineer 0/5 (150 tickets).
- Seven Explorer rows in config (alphabetical) order, so six other regions come before Tokyo, which is last
  and needs 1,845 cells (25% of 7,380; a cell is 200 ms, so twenty minutes of walking with no step repeated).
- Hello for Khoi, Sam and Xander, who exist only on devhouse 3 days in Hokkaido; the row does not say so.
- Reader I needs 5 posts (Tokyo has 11 over the whole trip, 0 to 3 a day), Small Talk I 5 townsfolk (Tokyo
  has 14 over six districts).

So the sixth star is a slog and nothing says what is close. The owner asks for easier and progressive
achievements, and a progression that eases in.

## Approach

Keep the fixed rules of `gamev2/docs/progression.md` e (a star is one completed achievement; the list and the
numbers are targets) and change the targets:

1. **Ladders.** Every counter of the progression gives a star at each of several goals, the first one small.
   Each tier is still a row of `rows()` (so a star, a toast), named `<Title> I`, `II`, ...
2. **New ladders on counters that are already saved** (painted cells, the stamp card, food eaten, fish landed,
   tickets merged), so the shop's long rows have steps leading up to them. No save field, no merge change.
   They are the progression's rows (`Journey.rows`): none with the gate off, toasted by `JourneyManager.tick`,
   and the seven existing rows and their own toasts are not touched.
3. **Thresholds with growing gaps**: `[4, 7, 11, 17, 25]` (was `[4, 6, 9, 12, 15]` of 27; now of 58).
4. **The overlay lists a ladder once** (its next tier, with the stars earned), the progression before the
   shop's rows, what can be worked on first, rows of a region that is not open after them and dimmed, the
   complete last.

The numbers stay statics in `Journey.js`, as `EXPLORE` and `TIERS` are today; `journey.stars` stays the one
config value. (Moving the goals into `config.journey` was the alternative: more schema for the same tuning.)

### The progression's rows, in `Journey.rows` order

| Ladder (`ladder` id) | Count | Goals | Row `desc` |
|---|---|---|---|
| Explorer: `<region>` (`explorer:<id>`, also `region: <id>`), per region in `Journey.ids` order | outdoor cells painted in the region (as now) | `max(1, ceil(total × share))` for `Journey.EXPLORE = [0.03, 0.1, 0.25]` | `Step on <goal> street tiles in <region>` |
| Sightseer (`sightseer`) | outdoor rooms (`Journey.outdoor` of every region) with `perRoom[room].painted > 0` | 3, 6, 12 (of 19; hub and home hold 7) | `Set foot in <goal> towns or districts` |
| Small Talk (`smalltalk`) | `locals` | 3, 8, 15, 30 (was 5, 15, 30; world 47, hub and home 17) | `Talk to <goal> townsfolk` |
| Reader (`reader`) | `read` | 1, 5, 15, 30 (was 5, 15, 30; 52 post ids, 11 in Tokyo) | `Hear a blog post to the end` at 1, else `Hear <goal> blog posts to the end` |
| Stamp Collector (`stamps`) | truthy keys of `state.stamps` (stores and vending areas; the prologue leaves 2) | 3, 6, 10 (hub and home have 10 stores) | `Collect <goal> stamps on your stamp card` |
| Snack Break (`snacks`) | `state.eaten`: Regular Customer's sum of `shop.used` over `shop.consumables()` | 1, 5, 12 | `Eat or drink something` at 1, else `Eat or drink <goal> things` |
| Gone Fishing (`fishing`) | `state.caught`: the sum of `shop.caught` | 1, 5, 15 | `Land a fish` at 1, else `Land <goal> fish` |
| On the Clock (`work`) | `state.paychecks` (tickets merged over all jobs; a clean shift is 5) | 5, 20, 50 | `Merge <goal> tickets at work` |
| Hello, `<Name>` (no ladder), per `config.members` | `met` | 1 | `Talk to <Name>`; when the member is on some trips but not all (`Trips.of(config)`), `Talk to <Name> on <Trips.list(trip names)>` (`Talk to Khoi on devhouse 3`) |

51 rows, and with the seven existing 58 stars. Explorer goals today: Tokyo about 222 / 738 / 1,845, Kansai
117 / 388 / 970, San Franbourne 63 / 210 / 525, Fukuoka and Hokkaido 60 / 199 / 497, Hokuriku 50 / 166 / 415,
Sendai 35 / 116 / 288. No old save loses a star: each old goal (25%, 5, 15, 30) is still a goal.

### Thresholds: `journey.stars = [4, 7, 11, 17, 25]`

- **Landing**: the checklist alone gives 4 (three Hellos when playing one of the four, First Paycheck), so a
  player still lands with a slot. The checklist's walk (home, the lobby, the konbini, the airport) is about 70
  street cells against a goal of 63, so Explorer: San Franbourne I usually makes it 5 or 6.
- **Second slot (7)**: one to three of the eight first tiers Tokyo offers at once: a third stamp, something
  eaten, three districts, 222 cells, three townsfolk, a shift, one post, one fish.
- **11, 17, 25**: the rest of the first tiers and those of each new region (its Explorer I and II come within
  minutes of arriving), then second tiers. Gaps 3, 4, 6, 8.
- **No dead end**: every threshold can be reached in the hub and home alone (28 stars there by the cautious
  count in Tests), which implies the fixed rule (the last threshold within reach while one region is locked).
- A returning player whose old stars paid for more slots than the new ones do keeps every picked region
  (`free` never goes below 0) and earns the next slot at the next threshold.

### The overlay

`AchievementManager.listed(rows, open)` (static, pure) turns rows (without Paint the Board) into entries:

- Rows sharing a `ladder` are one entry: the first tier not complete, or the last when all are, with
  `stars` (tiers complete) and `complete` (all of them). A row without `ladder` is an entry with `stars` 0 or 1.
- `locked`: the row has a `region` and `open` (a Set of region ids, or null) does not hold it.
- Order, stable within each group: not complete and not locked; not complete and locked; complete.

`showAchievements` draws entry `e`: name `'★'.repeat(e.stars)`, a space if any, then `e.name`; gold when
complete, `#888888` when locked, else white. Second line `<desc> — <value>/<total>`, or for a locked entry
`<desc> — region not open yet`. At landing the six rows under Paint the Board then read: Explorer: San
Franbourne (I or II), Explorer: Tokyo I, Sightseer I, Small Talk I, Reader I, Stamp Collector I.

## Changes

All under `gamev2/`.

- `src/utils/Journey.js`
  - `EXPLORE` becomes the three shares; `TIERS` goes; `LADDERS` (id, title, goals, `desc(goal)`) in the table's
    order from Sightseer to On the Clock; numerals `I` to `IV` (then the number, as now).
  - `rows(config, save, perRoom, state)`: the table above, in its order, `[]` while the gate is off. `state`
    is optional (`{}` counts 0). Rows keep the overlay's shape plus `ladder` and `region` where the table says.
  - Header comment: the new `stars`.
- `src/JourneyManager.js`
  - `state()` also returns `eaten` and `caught` (0 with no shop).
  - `tick()`: the progression's rows are now `rows.slice(1, rows.length - am.itemProgress().length)`.
- `src/AchievementManager.js`
  - `rows()`: `[paint].concat(journey, this.itemProgress())`, with `scene.journey.state()` passed to
    `Journey.rows`; comment updated.
  - `static listed(rows, open)` as above.
- `src/GameScene.js` `showAchievements`: `extra = AchievementManager.listed(rows.slice(1), this.journey ?
  this.journey.open() : null)`; `paint()` draws entries as above; `achievementsRows()` also returns
  `entries` (`name`, `stars`, `complete`, `locked` of each) for the browser check. Nothing else changes: six
  visible, the same scrolling, and with the gate off the six rows as they were.
- `config.json`: `journey.stars` to `[4, 7, 11, 17, 25]`, edited in place (2-space indent, keys sorted).
- `tools/tests/journey.test.js`, `tools/browser/regress.js`, `tools/browser/README.md`: see Tests.
- Docs: `docs/progression.md` d (Slots target), e (the table, 58 stars, landing with 4 to 6, the reach rule
  as "every threshold in the hub and home alone", #574), g (the Achievements list: one entry a ladder, the
  order, locked rows; the example strings `next region at 7`), j.4; `docs/trains-and-stations.md` line 55's
  example (`next region at 7 stars, you have 4`).

## Data and interfaces

- `config.json` `journey.stars`: five numbers. No new save key or field; `gamev2_journey` and the online merge
  are unchanged.
- `Journey.rows` takes a fourth argument, `state = { stamps, paychecks, eaten, caught }` (`JourneyManager.state()`).
- Rows may carry `ladder` and `region`; `AchievementManager.rows()` lists the progression before the shop's rows.

## Tests

In `tools/tests/journey.test.js` (pure statics; `liveConfig()` as the file has it):

- Replace the threshold test: one threshold per pickable region, rising, each gap at least the one before;
  `stars[0]` <= the stars of the checklist alone (`met`: the prologue steps' members but one; `state`: the two
  `needs.stamp` stamps, `paychecks: 1`; plus 1 for First Paycheck); the last <= the stars within reach of hub
  and home alone: `Journey.rows` with every outdoor room of those two regions painted (`{ painted: 100,
  total: 100 }`), `met` as before, `locals` every `local` NPC name in their rooms, `read` empty, `state` with
  a stamp per store room of theirs (`Stamps.stores`) and `eaten`, `caught`, `paychecks` at 1000, plus 2
  (First Paycheck, Regular Customer). Today 26 + 2 = 28 >= 25.
- Rewrite the rows test: 51 rows (computed from `EXPLORE`, `LADDERS`, regions, members), none off; with
  Sendai at 100 cells the goals are 3 / 10 / 25 and each tier completes at its goal; Reader I at 1 post,
  Small Talk I at 3; Sightseer counts a painted town and not its station; the three `state` ladders complete
  at their goals and count 0 with no `state`; `Hello, Khoi` says `on devhouse 3` and `Hello, Julia` does not.
- New: old goals keep their stars (5, 15, 30 read or talked to give at least 1, 2, 3 tiers; 25 of 100 cells all
  three Explorer tiers).
- New: `AchievementManager.listed`: a ladder is one entry (next tier, `stars`, all complete: last tier and
  `complete`); order in reach, locked, complete; `open` null locks nothing.
- New: `JourneyManager.state()` with a stub shop (`used`, `consumables()`, `caught`, `stamps`, `career`), and
  `tick()` with a stub `achievementManager` and `shop.notices`: a progression row completing between two ticks
  is toasted once, a shop row is not, nothing on the first tick.
- Header test: `next region at 7`.

Browser, `tools/browser/regress.js`: a check `pass-achievements` in the `pass` profile, booted on a devhouse 2
day with the four prologue Hellos seeded: Menu → Achievements with real keys (as `menuTo` does), read
`achievementsRows().entries`: one Reader entry, `Explorer: Tokyo I` before every locked entry, every locked
entry before every complete one, the Hellos complete, the overlay's texts inside the window; ESC closes. Add it to the list in `tools/browser/README.md`. `pass-pick` (5 stars,
one slot) and `pass-pick-touch` (7 stars) hold with the new thresholds; `online/web/e2e.js` seeds 4.

Run, from `gamev2/`: `node tools/test_game.js journey achievement` while working; then once each
`node tools/test_game.js`, `node tools/check.js` and `node tools/browser/regress.js`. Play it: a fresh profile
through the prologue (or a seeded landed save) at 1280x960 and on a 667x375 touch phone; look at the
Achievements list at landing, a `★ achievement: Stamp Collector I` toast after one purchase, the slot toast at
7, and the list after a pick. Screenshots to `/work/media/`.

## Risks and open questions

- **The numbers are targets** set from counts, not from play: the goals and `[4, 7, 11, 17, 25]` are for the
  owner to tune. The whole pass now takes less play than before; raise the last two thresholds to slow it.
- 58 stars against 27: the header's star count grows faster. Nothing else reads the count.
- Reader counts only states with a `posts` id; 13 dated states have none (noticed, not fixed here), and today's
  default date (2025-10-02) is such a day, so Reader I needs Time Travel to a day with a counted post.
- A ladder's finished tiers are shown only as stars on its next tier; there is no list of all 58 rows.
- `☆` is not used for the tiers still to earn: the fonts are not known to have it.
