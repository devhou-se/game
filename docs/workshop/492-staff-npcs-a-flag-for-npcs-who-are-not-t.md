# Design: staff NPCs, a flag for NPCs who are not the travelling cast (#492)

All paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code; nothing was
prototyped. Line numbers are this branch's.

## Context

Every NPC in `config.json` is taken for one of the travelling cast: its sprite base says which member it is.
The one exception, the Izakaya's `drinkingGameOpponent`, is special-cased in seven places and is tied to the
drinking game. So a receptionist (#468) or a shop clerk (#466) drawn with a cast sprite and no `trip` is named
by the intro, gets a friend dot on the Map, moves the start cell, fails the district coverage check, and
vanishes when the player plays that sprite.

Outcome: one NPC field, **`staff: true`**, marks somebody who works where they stand. A staff NPC stands on
its cell on every date (no `trip` needed), is talkable, keeps `stationary`, still takes its cell for every
rule that looks for people, is there whoever the player plays, and is never counted as the cast. No shipped
NPC gets the flag here: #468 and #466 add the people.

## Approach

**Code, tests and docs only**: no map, art or `config.json` change.

**Two static functions in `src/utils/Trips.js`** hold the two decisions, and every JS caller uses them
(the game, `world-model.js`, the studio, the tests and `regress.js` all load `Trips.js` already):

```js
/** Is this NPC one of the travelling cast? Not somebody marked `staff: true` (a receptionist, a clerk:
 *  they work where they stand, whatever sprite they wear), and not the izakaya's drinking-game opponent. */
static isCast(npc) { return !!npc && !npc.staff && !npc.drinkingGameOpponent; }

/** Does a resolved NPC stand in the world for a player playing `played` (a sprite base)? Staff always do.
 *  Anyone else is gone when the player wears their sprite (you never meet yourself), and a drinking-game
 *  opponent is there only when it is `opponent`, the one this player drinks against. */
static spawns(npc, played, opponent) {
    if (!npc) return false;
    if (npc.staff) return true;
    const base = Trips.baseOf(npc.sprite);
    return base !== played && (!npc.drinkingGameOpponent || base === opponent);
}
```

`spawns` is today's rule from `GameScene.syncNpcPresence` and `WorldModel.npcsIn` (written twice) plus the
staff line, so with no staff NPC nothing changes. `staff` wins over `drinkingGameOpponent`; nothing sets both.

**Python mirrors `isCast`** as `blog_to_npc.is_cast(npc)`, used by the pipeline, `districts.py` and the
pipeline tests.

**What is deliberately not changed**
- `Trips.baseOn` / `resolveNpc`: an NPC without `trip` already exists on every date, lead-in days included.
- Every "is this cell taken" rule reads all NPCs and keeps doing so: `CollisionSystem`, `Trips.standNear`
  callers, `world-model.js` survey and wanderers, `blog_to_npc.occupied_cells`, `generate_houses.py` `people`
  (the door rule), `seal_vending.py`, `stamp_prefab.py`, the studio's `peopleOf`, `test_shipped_whereabouts`'
  "no two share a cell".
- `contentChangeDates`: a **staff NPC carries no `states`** (a dated state would put a blog-post dot on the
  calendar and a day in the default-date cycle). A test holds the shipped config to it; the docs say it.

## Changes

### Game

- **`src/utils/Trips.js`**: add `isCast` and `spawns` beside `baseOf`. `membersByRoom` (:278):
  `if (!Trips.isCast(npc)) continue;` (`isCast(null)` is false). Its comment: "a fixture like the izakaya's
  opponent, or staff, does not count". This one line takes staff out of the intro (`Intro.meetCopy`), the Map
  dots (`Places.present`), `startFor` and `hasCompany`.
- **`src/GameScene.js` `syncNpcPresence`** (:560): `const shouldExist = Trips.spawns(resolved, played,
  drinkingOpponent);`. Pass `staff: resolved.staff` in the `spawnNPC` options (:567). The method's comment
  gains "a `staff` NPC stays whoever is played".
- **`src/systems/NPCManager.js` `spawnNPC`** (:56): `npc.staff = !!options.staff;` so the live character
  says what it is (the browser regression reads it).

### Tools (JS)

- **`tools/world-model.js` `npcsIn`** (:145-146): replace the two `continue` lines with
  `if (!Trips.spawns(r, this.as, opponent)) continue;`.
- **`tools/test_game.js` `castOn`** (:70): `npc && game('Trips.isCast')(npc) && npc.name !== 'James'`
  (take `isCast` once, beside `resolveNpc`); comment "the izakaya's opponents and staff are fixtures".
- **`tools/tests/npcs.test.js`** 'base NPCs are trip-scoped' (:94-99): the "has lines" loop over Sapporo's
  and Asahikawa's NPCs skips `!Trips.isCast(raw)`. (The rest of that test goes through `castOn`.)
- **`tools/browser/regress.js`**, three filters, none of which changes a result while no NPC is staff:
  - :1689 the dialogue day pick: `n && Trips.isCast(n) && Trips.baseOf(n.sprite) !== played &&
    (n.dialogue || []).length >= 2` (replaces the `!n.drinkingGameOpponent` clause);
  - :1704 `talkTo`'s list: `__t.npcs().filter(n => !n.staff && n.canInteract && ...)`;
  - :2227 `trip-in-progress`'s `live`: `__t.npcs().filter(n => !n.staff && t.members.includes(...))`.

### Tools (Python)

- **`tools/blog_to_npc.py`**
  - new, above `npc_in_room` (:940):
    ```python
    def is_cast(npc):
        """One of the travelling cast (Trips.isCast in the game): not a `staff` NPC (a receptionist, a
        clerk: #492) and not the izakaya's drinking-game opponent. The pipeline never takes anyone else
        for an author's NPC, whatever their name; their cell still counts as taken."""
        return not (npc.get('staff') or npc.get('drinkingGameOpponent'))
    ```
  - `npc_in_room`: `... if is_cast(n) and n['name'].lower() == name.lower()`. Every by-name lookup
    (`apply`, `placement_room`, `stay_end`, `same_day_placement`, `repair_presence`, `rehome`,
    `rehearse_blog.py`, the tests' `rooms_on` / `placements` / `whereabouts`) then never finds a staff NPC.
  - `occupied_cells` (:1066): `if is_cast(n) and n['name'].lower() == exclude_name.lower(): continue`, so a
    staff NPC who shares the author's name still takes its cell.
- **`tools/districts.py` `coverage`** (:380): `if not b.is_cast(npc): continue`; docstring "(the izakaya's
  drinking-game opponents and staff left out)".
- **`tools/test_blog_to_npc.py` `whereabouts`** (:1117): `if npc is None:` (`npc_in_room` no longer returns
  a fixture); docstring unchanged in meaning.
- **`tools/roomgen.py` `make_npc`** (:600): signature `make_npc(name, sprite_base, x, y, dialogue,
  states=None, staff=False, stationary=False)`; after the `states` line, `if staff: npc['staff'] = True` and
  `if stationary: npc['stationary'] = True`. Keys are written only when true, so every existing call writes
  the same bytes. Docstring: "staff=True marks somebody who is not the cast (a receptionist, a clerk)".
  `generate_izakaya.py` is left as it is.

### Docs

- `docs/maps-and-rooms.md`, the `npcs` bullet, after `stationary`: `staff: true` marks someone who works
  there and is not the cast, whatever sprite they wear: not in the intro, the Map dots, the start cell or the
  blog pipeline's districts; there on every date and whoever the player plays; their cell still counts as
  taken; give them a name that is theirs ("Receptionist"), `stationary: true` and no `states`
  (`Trips.isCast`, `Trips.spawns`, `roomgen.make_npc(..., staff=True, stationary=True)`).
- `docs/trips-and-dates.md` (:79): "NPCs with no `trip` (the izakaya opponents, staff, the pipeline's
  hidden per-room defs)".
- `docs/cast-and-characters.md`: where it says `syncNpcPresence` means "you never meet yourself", add
  "(a `staff` NPC wearing that sprite stays: `Trips.spawns`)".
- `docs/blog-pipeline.md`, the coverage bullet (:103): "(staff and the izakaya's opponents are not rows)".

## Data and interfaces

- `config.json` NPC field `staff` (boolean, optional, default absent). Nothing shipped sets it. It is a base
  field: do not write it in a dated state.
- `Trips.isCast(npc)`, `Trips.spawns(npc, played, opponent)`; live `Character.staff` (boolean).
- `blog_to_npc.is_cast(npc)`; `roomgen.make_npc(..., staff=False, stationary=False)`.
- No save data, URL parameter or asset changes.

## Tests

**`tools/tests/npcs.test.js`**, two new tests (names unique across all files).

1. `'a staff NPC is not the cast: out of the intro, the Map dots and the start, on every date (#492)'`
   - `Trips.isCast`: `{}` true; `{ staff: true }`, `{ drinkingGameOpponent: true }`, `null` false.
   - `Trips.spawns` table: `null` false; `{ sprite: 'sam_front' }` as `'sam'` false, as `'james'` true;
     `{ sprite: 'sam_front', staff: true }` as `'sam'` true; opponent `damian_front` as `'james'` (opponent
     `'damian'`) true, `bailey_front` same false; as `'damian'` (opponent `'bailey'`): `damian_front` false,
     `bailey_front` true.
   - The ticket's case on the shipped world: `const config = realConfig()` (shared: do not mutate), and a
     shallow copy with a staff NPC appended to **every `Lobby*` room** (assert there are some):
     `{ name: 'Receptionist', sprite: 'sam_front', gridX: 1, gridY: 1, gridOffsetX: 0, gridOffsetY: 0,
     dialogue: ['Welcome.', 'The lift is at the back.'], stationary: true, staff: true }`
     (`{ ...config, rooms: { ...config.rooms, [key]: { ...room, npcs: [...room.npcs, staff] } } }`).
     For each date of `'2025-11-11'`, `'2027-02-10'` (lead-in), `'2027-02-20'`, `'2027-02-26'` and each
     `played` of `undefined`, `'sam'`: `Trips.membersByRoom`, `Trips.startFor` and `castOn` give the same
     for both configs (compare `JSON.stringify`); `resolveNpc(staff, date, trips)` is the staff NPC on each
     date. Without the flag (`staff: false` copy) `membersByRoom` on `'2027-02-20'` does differ: the test
     tests something.
   - Shipped data: no NPC with `staff` has `states` (message: "a staff NPC's dated state would count as a
     blog day").
2. `'play.js meets a staff NPC whoever it plays as, and still never its own cast NPC (#492)'`:
   `worldWith(false, edit)` where `edit` appends to one `Lobby*` room the same staff NPC and, on another
   cell, the same NPC without `staff` and named `'Sam'`. `world.npcsIn(lobby).map(n => n.name)` is
   `['Receptionist']` with `world.as = 'sam'` and `['Receptionist', 'Sam']` with `'james'` (the lobby has no
   NPC of its own; assert that first).

**`tools/test_blog_to_npc.py`**

- `test_shipped_coverage`'s `made` fixture: add `npc('R', 3, 1, staff=True)` to `Shop` and
  `npc('R', 5, 3, staff=True)` to `Town` (outside the Square); assert `by('R') == []`. The two-problem
  assertion below it must still hold unchanged.
- new `test_staff(base_cfg)`, called from `__main__` after `test_rehome`: on a deep copy, take the first
  outdoor spot (`target`, as `test_rehome` does) and the cell the pipeline would give Bailey there on
  `d = '2031-03-04'`, as `process_post` works it out: `cell = b.stand_cell(cfg, target, spots,
  b.occupied_during(cfg, room_key, d, 'Bailey'))[1]`. Insert at index 0 of that room's `npcs` a clerk
  `dict(b.hidden_base_def('Bailey', *cell), present=True, staff=True, dialogue=['Welcome.'])`. Assert:
  `b.is_cast` is false for the clerk and for `{'drinkingGameOpponent': True}`, true for `{}`;
  `b.npc_in_room(room, 'Bailey') is not clerk`; `cell in b.occupied_cells(cfg, room_key, d, 'Bailey')`;
  after `place(cfg, post(1, date=d), target, spots)` the clerk has no `states`, and
  `whereabouts(cfg, 'Bailey', d)` is one stand, in `room_key`, on a cell other than `cell`.

**Run** (from `gamev2/`): while working, `node tools/test_game.js npcs trips intro japan-map airports
browser` and `python3 tools/test_blog_to_npc.py`; `node --check tools/browser/regress.js`. Once before
committing, all five: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`.

**Acceptance run, once, not committed** (the ticket's "done when"): with the code finished, add to
`config.json` `rooms.CocoOsaka1.npcs` a staff NPC built as `make_npc('Clerk', 'sam', x, y, [...],
staff=True, stationary=True)` writes it, on a floor cell in open ground that can be walked up to (find one
with `node tools/play.js`; `generate_coco.py` keeps the room's NPCs and no test pins that room's list), run
the five checks, then `git checkout gamev2/config.json` and confirm the tree is clean. Report the result in
the summary. A failure that is only another test's pin on that room is not this ticket's: say so.

## Risks and open questions

- **`regress.js` cannot be run here** (no browser). Its three edits are extra filter clauses that are no-ops
  while nothing is staff; `node --check` and the `browser` unit tests cover syntax and the harness only.
  The owner can add `workshop/needs:browser` if a run is wanted; #468 will need it anyway.
- **For #468 / #466, not solved here.** `generate_houses.py` (lobbies) and `generate_konbinis.py` do not keep
  a room's `npcs` when they rebuild it, so a staff NPC added there by hand is dropped by a re-run and fails
  `check_generators.py`: the generator must write it (`make_npc(..., staff=True, stationary=True)`). A staff
  NPC must have a free cell beside it (`play.js check`: `cannot be walked up to`), so one behind a desk needs
  thought. The dialogue box shows the portrait of the sprite worn, so a receptionist with Sam's sprite has
  Sam's face.
- **Names.** `syncNpcPresence` finds a live NPC by name and room, as before: two NPCs of one name in one room
  clash. The pipeline is safe against a staff NPC named like an author (`npc_in_room`), but a distinct name is
  the rule in the docs.
- **Staff with `states` or `trip`.** `states` is refused by the new shipped-data assertion. `trip` / `stay`
  still scope a staff NPC as they scope anyone (`Trips.baseOn` is untouched); nothing needs it yet.
