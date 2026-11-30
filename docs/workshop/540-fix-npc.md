# Design: the NPC fixes (#540)

Paths are under `gamev2/` unless they start with `docs/workshop/`. Read from the code at `d4b9c934` and from the
game run in a browser (`/work/media/540-now-*.png`); nothing was built. Room cells are the room's own; the
`540-design-grid-*.png` pictures in `/work/media/` are the rooms below with their cell grid drawn on.

## Context

Since #466, #467, #468 and #492 the world has people who are not the travelling cast: 47 townsfolk
(`local: true`) who wander the towns, and 38 staff (`staff: true`): a receptionist in each of the 24 lobbies and
a clerk in 14 shops. The ticket lists seven things wrong with them. What the code does today:

1. A bump on the receptionist opens the dialogue panel (`NPCManager.checkInteraction`); a bump on the desk opens
   the job choice (`Interactions.js` `desk`, `Career.check`). Two things for one person at one desk. Shop clerks
   are the same: the clerk greets, the counter sells.
2. The konbini clerk is pixels of `konbini-counter-w/-e` (`generate_konbini_art.py` `clerk()`), in 15 rooms;
   MOS Burger's crew member is pixels of `mos-in-counter`. A bump opens the shop and nobody says a word. The
   shrine's miko (`shrine-in-counter`, 7 rooms) and the zoo's ticket clerk (`zoo-ticket-booth`, Asahikawa) are
   painted too and a bump on them does nothing.
3. Every NPC talks through `DialogueManager`: a dimmer over the whole screen, a framed bust (a cast member's
   face on a receptionist), a panel, SPACE to page.
4. Every NPC has a name label over its head (`NPCManager.spawnNPC`).
5. `Occlusion` fades scenery for every NPC on camera, so buildings fade as townsfolk pass behind them.
6. A townsperson is named for a role ("Angler", "Runner") and does what everybody does: one random step every
   five seconds in a 5x5 box (`handleWander`).
7. The ramen bars, the gyoza izakaya, the okonomiyaki house, the whisky bar, the karaoke bar, the shogi parlour,
   the teahouses, the Nakamise halls, the arcade, the Don Quijotes, CoCo Ichi, the Izakaya, the pub and the
   distillery have nobody. `play.js check` fails an NPC that cannot be walked up to or stands on a collider, so
   nobody could be put behind a counter that is closed off.

**"NPC" in this ticket is read as everybody who is not the cast**: `staff` and `local`. Every example in it is
one of them. The cast (the blog authors, and the Izakaya's two drinking opponents) keep the dialogue panel (it
carries the photo, the post caption, the voice and the pages), their name label and the fade that keeps a friend
findable. One predicate decides all three, so the other reading is a one-line change (Risks).

## Approach

- **Talk is a toast (3).** A bump on staff or a townsperson says one line through `shop.toast`, in double quotes
  so speech reads apart from the lower-case observations: the first line, then the next on the next bump, round
  again. No overlay, nothing to close, and the game does not stop. A key held against them is one bump
  (`ShrineVisit.fresh` / `held`, as the offering box).
- **No label (4), no fade (5)** for staff and townsfolk.
- **Staff tend a fixture (1, 7).** A staff NPC may carry `tends: [x, y]`, a cell of the counter or desk they
  serve. A bump on them, or on any cell of what they tend, is one thing: they say their line and the fixture
  does what it does (the job choice, the shop list). "What they tend" is every interaction in the room with the
  group and kind of the one on that cell, so a counter laid from several sprites is one counter. This is the
  whole of item 1, and it is what lets item 7 put a cook in a closed kitchen: **a staff NPC who tends something
  that can be bumped need not be walked up to and may stand on a closed cell.**
- **Painted staff at a till become staff NPCs (2)**: the konbini clerk and the MOS crew member are cut out of
  their counters into a sprite of their own (the same pixels) and stand where they were painted. The miko and
  the zoo's ticket clerk are not at a till; they stay painted and answer a bump with a line of their own, as
  San Franbourne's leaners already do. After this nobody drawn as a person ignores a bump.
- **Townsfolk have a routine (6)**: `routine: { kind: 'stand', face }` (at the thing their line is about, facing
  it) or `{ kind: 'walk', to, pace }` (up and down a straight line: the runner, the hiker on the road). Four
  whose role is ambling keep wandering. 43 routines are listed below; eleven homes move a few cells to stand at
  their subject or on their line.
- **Staff everywhere a till is inside a room (7)**: with item 2's sixteen, 39 more people in 37 rooms, by one
  rule for where they stand: behind the counter (a free cell, a closed cook's aisle, or the lower row of the
  wall or back-bar the counter stands against), else at its open end, else, where neither shows a person, a
  server on the customers' side.

Not chosen: an NPC with no picture standing on a painted clerk (the clerk would still be a tile); new character
art for staff (they wear the three interim sets `khoi`, `sam`, `xander`, as #466 chose); moving the cast's
dialogue to a toast.

## Changes

Five commits in this order, each with its tests and docs and each leaving every check green. A and B may be
one commit.

### A. Toast, no label, no fade (items 3, 4, 5)

- **`src/systems/NPCManager.js`**
  - `static isExtra(npc)`: `!!npc && !!(npc.staff || npc.local)`: not the cast.
  - `static line(dialogue, i)`: `{ text: '"' + dialogue[i % n] + '"', next: (i + 1) % n }`.
  - `this.bump = null` in the constructor; `hold(heading) { this.bump = ShrineVisit.held(this.bump, heading); }`.
  - `say(npc, cell)`: `fresh = ShrineVisit.fresh(this.bump, cell)`; `this.bump = { cell, dx: player.facingX,
    dy: player.facingY }` (`Character.startMovement` sets the facing before it bumps); when fresh and
    `scene.shop`: toast `line(npc.dialogue, npc.said || 0)`, keep `npc.said`, set `npc.restUntil =
    scene.time.now + Shop.toastMs(text)`, and an NPC that is not `stationary` and has no `stand` routine turns
    to the player (`npc.face`).
  - `checkInteraction(x, y)` returns the cell the rest of the bump table should look at, `{ x, y }`, or
    `null` when the bump was spent on a person. Somebody on the cell with lines: `isExtra` -> `say`, else
    `dialogueManager.show`; either way `null` (in A; B adds the tending case). Nobody there: the cell bumped.
    Today the open panel is what stops the rest of the table (every later rule checks
    `dialogueManager.isVisible()`); a toast opens nothing, so without the `null` a townsperson standing on a
    tram stop's cell would be talked to and the tram boarded in one bump (the case `tram-ride.test.js:219`
    names).
  - `spawnNPC`: the label is made only when `!(options.staff || options.local)`; otherwise `npc.nameLabel =
    null` (every reader already checks it).
  - `handleWander`: also skip an NPC while `scene.time.now < (npc.restUntil || 0)`.
- **`src/Character.js`**: `face(dx, dy)`: set `facingX/Y`, `updateDirectionSprite(dx, dy)`, `setIdleFrame()`.
- **`src/systems/Occlusion.js`**: `static fadesFor(npc) { return !(npc.staff || npc.local); }`; `characters()`
  skips an NPC it is false for. The header comment says scenery fades for the player and the cast.
- **`src/GameScene.js`**: `update()` calls `this.npcManager.hold(this.inputHandler.heading())` beside the other
  `hold` calls; `checkNPCInteraction` takes the cell from `checkInteraction` and returns when it is `null`
  (see B).
  `tools/tests/tram-ride.test.js:220` matches that source line as text: update it.
- **`tools/browser/regress.js`**: `npc-dialogue`'s `talkTo` list also filters `!n.local`; `shop-clerk` expects
  the toast and no dialogue (the list with it comes in B; Tests has the final check).

### B. A bump on the desk is the receptionist (item 1)

- **`src/systems/NPCManager.js`**
  - `spawnNPC`: `npc.tends = options.tends || null` (`{ x, y }`, the room's runtime cell).
  - `static tends(own, hit)`: `!!own && !!hit && own.group === hit.group && own.kind === hit.kind`.
  - `served(npc)`: the interaction on the NPC's `tends` cell, asked by group, `interactionAt(x, y, 'shop') ||
    interactionAt(x, y, 'career')` (a cell can hold more than one interaction, and `interactionAt` with no
    group returns whichever was indexed first, a flavour line as easily as the till).
  - `tending(x, y)`: the first staff NPC of the current room with `tends` for whom
    `tends(served(npc), interactionAt(x, y, served(npc).group))`, or null.
  - `checkInteraction(x, y)`: an NPC on the cell with `tends`: `say`, return its `tends` cell. Nobody on the
    cell: `say(tending(x, y), cell)` when there is one, return the cell.
- **`src/GameScene.js`**
  - `checkNPCInteraction`: `const bumped = { x: targetGridX, y: targetGridY }`, then
    `({ x: targetGridX, y: targetGridY } = this.npcManager.checkInteraction(...))`; the rest of the table is
    unchanged but for `this.career.check(targetGridX, targetGridY, bumped)`.
  - `syncNpcPresence` passes `tends: resolved.tends && { x: home.x + resolved.tends[0], y: home.y +
    resolved.tends[1] }`.
- **`src/Career.js` `check(gridX, gridY, bumped = { x: gridX, y: gridY })`**: `this.bump`'s `dx`, `dy` are the
  signs from the player to `bumped`, so a key held against the receptionist is still one bump of the desk.
  The header's "bump the reception desk" becomes "bump the desk or the receptionist".
- **`tools/roomgen.py` `make_npc(..., tends=None, sprite=None, depth_rows=0)`**: `tends` writes
  `npc['tends'] = [x, y]`; `sprite` (a whole key) replaces `<base>_front` and drops `directionalSprites` and
  `autoFlip`; `depth_rows` writes `depthRows` (C). Keys are written only when set. New
  `with_staff(kept, staff)`: `[n for n in kept if not n.get('staff')] + staff`, for generators that keep a
  room's NPCs.
- **`tools/generate_houses.py`**
  - `build_lobby`: the receptionist gets `tends=it.cell(1, 2)` (the desk's first cell). `RECEPTIONIST`
    lines: `'Welcome in! Looking for work?'`, `'Three teams are hiring. Take your pick.'`.
  - `shop_clerk`: `tends` is the counter cell the clerk was held to (the cell below, else west, else east).
    In `SHOP_CLERKS`, reword every line that sends the player to the counter so it is said over it
    (`'Take your pick at the counter.'` -> `'Take your pick.'`, `'Order at the counter.'` -> `'What will it
    be?'`): two lines each, ASCII, 60 characters at most, true of what the till sells (`Shop.VENUES`).
  - Regenerate (`--dry-run` first): lobbies and the shop towns. Expected diff in `config.json`: `npcs` of 24
    lobbies and 14 shops only.
- **`tools/world-model.js`**
  - `npcsIn`: the character also carries `staff`, `local`, `stationary`, `routine` and `tends` (in the cells
    it is given, a city's offset added).
  - `interactionAt(x, y)`: an NPC with `tends` returns `{ kind: 'npc', group: 'npc', npc, serves }`, `serves`
    the interaction on its `tends` cell; a fixture cell tended by somebody returns the fixture's interaction
    with `staff: npc` added. `describe` prints the speaker's lines and then what `serves` does, and for a
    tended fixture `<name> says a line; ` before its own text.
  - `survey` (the NPC loop, ~line 966): an NPC with `tends` is judged by what it tends: a problem
    `tends nothing at x,y` when no interaction is on that cell, `tends a <kind> nobody can reach` when no
    cell of that group and kind has a reached cell beside it; otherwise no problem, on a collider or not.
    NPCs without `tends`: as today.

### C. The painted staff (item 2)

- **`tools/generate_konbini_art.py`**: `counter_w()` no longer calls `clerk()`. New kit sprite
  `konbini-clerk_0_0` (64x64, one cell): `clerk(d, 6, 0)` on `new(C, C)`, in `SPRITES` so `main()` saves and
  registers it like the rest of the kit. Run the tool.
- **`tools/generate_konbinis.py`**: each store gets `rg.make_npc('Clerk', None, *nook, lines, staff=True,
  stationary=True, sprite='konbini-clerk_0_0', tends=<the counter's first cell>)`, `nook` = `it.cell(c + (1 if
  mirror else 0), r + 1)` for the counter at floor `(c, r)`; `it.room(store['name'], npcs=[clerk])`. The nook
  is clear in the counter's picture, so the clerk, sorted by their own row, shows as they were painted (two
  screen pixels lower, centred in the cell). Lines: `'Irasshaimase!'`, `'Would you like that warmed up?'`.
  Regenerate all hosts: 15 rooms' `npcs`.
- **`tools/generate_mos_art.py`**: `counter()` drops the nine lines that draw the member of staff. New
  `mos-in-crew_0_0` (64x64): the same figure, centred, its foot on the sprite's last row, registered with the
  kit. **`tools/generate_mos.py`**: `rg.with_staff(kept, [make_npc('Crew', None, 5, 3, lines, staff=True,
  stationary=True, sprite='mos-in-crew_0_0', tends=(5, 4), depth_rows=1)])`. The aisle is part of the
  counter's opaque picture, so this one NPC is sorted a row nearer: **`depthRows`**, read in
  `syncNpcPresence` / `spawnNPC` (`npc.depthRows`) and added to the row in `GameScene.updateCharacterDepths`
  before it is scaled: `rm.yDepth(((sprite.y + GS / 2) / GS + (npc.depthRows || 0)) * 10 + 5)` (`feetDepth`
  takes the NPC, not only its sprite). Lines: `'Welcome to MOS Burger!'`, `'Made to order.
  It takes a minute.'`.
- **`src/utils/Interactions.js`**, two `flavour` rules, `footprint: true`, under a comment that people who are
  part of a picture answer a bump in their own words:
  `{ kind: 'miko', pattern: /^shrine-in-counter/, say: '"Charms for the road, for exams, for luck in love. A fortune is a hundred yen."' }`,
  `{ kind: 'zoo-ticket-clerk', pattern: /^zoo-ticket-booth/, say: '"Closed for today, sorry. The penguins walk at eleven tomorrow."' }`.
  Speech in quotes is written as the staff lines are, in sentence case; only observations are lower case.
  If `play.js lint` reports `flavour-no-front` for either, say so in the summary and drop that rule; do not
  move map pieces for it.

### D. The rest of the staff (item 7)

All are `staff=True, stationary=True` with `tends` unless the table says otherwise. Looks: `khoi`, `sam` or
`xander`, chosen so two staff in one room differ and so do shops whose doors are next to each other on one row
of a host, and so that no cast member on a shipped trip day stands in the room in the look of its staff
(test 11; staff never step out for the cast, `Trips.spawns`). Names need only differ within a room. Lines may
be polished under B's rule.

**`tools/generate_houses.py`** (floor cells; room cell = (6 + c, 5 + r)). A layout may now carry `clerk`
(behind or at the counter) and `server` (the customers' side), each `(column, row, counter letters)`;
`SHOP_CLERKS` and a new `SHOP_SERVERS` say who, by front family. `shop_clerk` becomes `shop_staff(name, layout,
family, cell_of)`, called by `build_shop`, `build_bar`, `build_arcade` and `build_chaya` (each passes
`npcs=staff` to `it.room` and calls `stand_clear`), with these rules:
- a `clerk` on free floor (`.`): today's asserts;
- a `clerk` on anything else (closed floor `_`, a fixture's cell, row -1: the wall's lower row): the cell
  below it must be one of the counter's letters. Nothing else is held: nobody walks there;
- a `server`: free floor, not the door's column, `stand_clear`; `tends` the first cell of its letters, or
  nothing when the letters are empty;
- a `clerk` / `server` whose family has no row in its table is an error, as today.

| Layout (rooms) | `clerk` | `server` | Who and what they say |
|---|---|---|---|
| `RAMEN` (2) | `(3, 1, 'Kk')` the cook's aisle | `(6, 3, 'Kk')` past the last stool | Cook: `'Irasshai!'`, `'Shoyu, the way it has always been.'` Server: `'Sit anywhere. I will take your order.'`, `'Kaedama is more noodles. Just say.'` |
| `IZAKAYA` gyoza (1) | `(5, 0, 'AaBb')` the closed floor under the noren | | Cook: `'Irasshai! Gyoza? Of course gyoza.'`, `'Six to a plate. Nobody stops at one.'` |
| `OKONOMIYAKI` (1) | | `(0, 2, 'AaGgKk')` | Server: `'Maido! The teppan is hot. Mind your sleeves.'`, `'Pork, squid or everything?'` |
| `WHISKY` (1) | `(3, 0, 'Kk')` on the back-bar's foot row, clear of the two lamps | | Bartender: `'Good evening.'`, `'Neat, or with one large ice?'` |
| `SHOGI` (1) | `(1, 0, 'D')` beside the desk | | Keeper: `'A game? Table fee first.'`, `'Quiet, please. They are thinking.'` |
| `NAKAMISE` (2) | `(2, 1, 'Kk')` | | Stallkeeper: `'Irasshai! Ningyo-yaki, hot off the iron.'`, `'A souvenir of Asakusa?'` |
| `BAR` karaoke (1) | `(1, -1, 'Cc')` the bottle wall's lower row | | Bartender: `'Welcome! A drink before you sing?'`, `'The microphone is free. For now.'` |
| `CHAYA` (4) | | bengara `(1, 1, 'Tt')`, gunjo `(5, 1, 'Tt')`: beside the hearth | Hostess: `'Welcome. Please, sit.'`, `'Tea and a sweet? One moment.'` |
| `ARCADE` (1) | | `(0, 1, '')`, tends nothing | Attendant: `'Tickets for prizes. Coins for games.'`, `'The cranes are fair. Mostly.'` |

**Other generators** (room cells; `rg.with_staff` where the generator keeps the room's NPCs):

| Generator (rooms) | Who | Cell | `tends` | Lines |
|---|---|---|---|---|
| `generate_discount_stores.py` (3) | Cashier | `PLAN` (1, 7), behind the till; mirrored with the plan | the till's first cell | `'Irasshaimase! Point card?'`, `'Cheaper than yesterday. Probably.'` |
| `generate_coco.py` (1) | Cook | (13, 2), the wall's lower row east of the kitchen pass | (13, 3) | `'Irasshaimase! How spicy? One to ten.'`, `'Ten is not a dare. It is a warning.'` |
| `generate_izakaya.py` (1) | Master | (13, 3), against the back shelf | (13, 5) | `'Irasshai! Sit anywhere.'`, `'Beer first. Then we talk.'` |
| `generate_pub.py` (1) | Bartender | (4, 3), under the bottles | (4, 4) | `'Evening! The Eagles are on.'`, `'What is yours?'` |
| `generate_distillery.py` (1) | Guide | (16, 3), under the bottles | (16, 4) | `'Welcome. The tour ends here, at the bar.'`, `'Three drams to try. Go slowly.'` |

The Don Quijote cashier stands on free floor: the generator asserts the cell is free, beside or behind the
till, and that the floor is still one piece without it (`interiors.reachable`, as `stand_clear`). Every other
cell in this table is solid already; the Izakaya's master is spoken to from the aisle in front of him.

Look at each room in the browser. Where a person on a wall or back-bar row reads wrong (hidden by a hanging
lamp, standing in a shelf), move them along the row; if no cell of the row works, give that room a `server` on
free floor instead and say so. Do not redraw room art for it.

Nobody is added to a till that is a booth or a front with no room behind it (station kiosks, the airports'
bar, Aurora Town's fronts, street stalls, vending machines); name them in the summary.

### E. Routines (item 6)

- **Data**: `routine` on a `local` NPC's base definition; `to` is a cell of the NPC's own room, like `gridX`.
  `{ "kind": "stand", "face": "up" | "down" | "left" | "right" }` or
  `{ "kind": "walk", "to": [x, y], "pace": 0.5 | 1 | 1.5 }` (`to` on the home's row or column, 2 to 8 cells
  away; `pace` is `startMovement`'s speed multiplier, default 0.5, a stroll).
- **`src/systems/NPCManager.js`**
  - `spawnNPC`: `npc.routine = options.routine || null`. `stand`: `npc.face(...Seating.FACE[face])`. `walk`:
    `npc.route = { from: [gridX, gridY], to }`, `npc.toward = 'to'`, and the Character's movement box is
    `NPCManager.routeBox(from, to)` (the two cells' bounding box) in place of `wanderBox`.
  - `handleWander` skips an NPC with a routine.
  - `static walkStep(at, route, toward)`: `{ arrived: true }` at `route[toward]`, else `{ dx, dy }` one cell
    toward it.
  - `update()`, called every frame from `GameScene.update` before `updateLabels`: for each walker of the
    current room that is not moving and not resting: arrived -> turn round and rest `NPCManager.REST_MS`
    (2500); else `startMovement(dx, dy, pace)`; if that did not move it (somebody in the way), rest 500 ms
    and, the third time running, turn round.
- **`src/GameScene.js` `syncNpcPresence`**: passes `routine` with `to` moved by the district's offset, and
  `depthRows`.
- **`tools/world-model.js` `wanderers()`**: the cells judged are `WorldModel.routineCells(home, routine, ...)`:
  the home for `stand`, every cell of the line for `walk`, `wanderCells` otherwise. New reasons: `walks off
  the ground at x,y` (a line cell that is not reached), `walks through the doorway at x,y`, `its walk is not a
  straight line`; the doorway, shut-the-way and only-front-cell rules run on those cells as they do now.
  `blog_to_npc.py` is not changed: the pipeline places the cast, who have no routine.
- **`config.json`** (by hand, written as the tools write it: `json.dumps(cfg, indent=2, sort_keys=True)`).
  `moved` is a new home, so the person stands at the thing their line is about. Each cell was checked against
  `play.js --stitch=0 reach` (free, no doorway, does not shut the way); `play.js wanderers` is the gate. If a
  cell fails it, or a pipeline test fails because of a moved home, take the nearest cell that passes (for a
  moved home, the old one), never a line in `wanderers_known.json`.

| Room | Name | Routine | Home | Subject |
|---|---|---|---|---|
| Asahikawa | Angler | stand down | 34,16 (moved from 35,15) | the fishing hole in the ice |
| Asahikawa | Neighbour | walk to 18,22 | 18,24 | shovelling beside the houses |
| Fukuoka | Beachgoer | walk to 8,14 | 8,11 | along the sand |
| Fukuoka | Commuter | stand down | 43,10 | Hakata Station |
| Fukuoka | Shopper | stand up | 24,30 | the fountain |
| Himeji | Gardener | stand up | 8,32 (from 9,34) | the pine |
| Himeji | Sketcher | stand right | 35,32 | the maple |
| Kanazawa | Guide | stand down | 50,10 | |
| Kanazawa | Painter | stand left | 52,22 (from 53,20) | the two-legged lantern |
| Karuizawa | Cyclist | walk to 42,34, pace 1.5 | 37,34 | the road |
| Karuizawa | Hiker | walk to 14,15, pace 1 | 14,20 | the road to the falls |
| LakeBiwa | Farmer | stand up | 37,31 | the paddies |
| LakeBiwa | Rider | stand up | 26,26 | the lake |
| Market | Haggler | stand up | 48,38 | Don Quijote |
| Market | Regular | stand up | 5,22 | the temple garden |
| Nara | Feeder | stand left | 26,27 (from 27,25) | the doe at 25,27 |
| Nara | Picnicker | stand right | 6,26 | the doe at 8,26 |
| Nara | Pilgrim | walk to 34,18 | 34,21 | the approach |
| Okayama | Birder | stand left | 18,27 (from 20,35) | the crane at 16,27 |
| Okayama | Stroller | walk to 18,24 | 23,24 | the garden path |
| Osaka | Busker | stand down | 27,9 | |
| Osaka | Foodie | stand down | 6,31 | the kushikatsu front |
| Osaka | Gamer | stand down | 35,31 | the arcade |
| Palace | Traveller | stand up | 5,12 | Tokyo Station |
| Palace | Worker | stand up | 38,13 | |
| Park | Jogger | walk to 15,32, pace 1.5 | 9,32 (from 12,30) | the gravel walk |
| Park | Reader | stand down | 38,33 | |
| Route12 | Fisher | stand up | 14,29 (from 14,30) | the pond and its tent |
| Route12 | Walker | walk to 9,22 | 14,22 (from 14,23) | the path |
| SanFranbourne | Barista | stand down | 53,21 | |
| SanFranbourne | Rower | stand down | 10,30 | the river |
| Sapporo | Sledder | walk to 10,39, pace 1 | 7,39 | the fresh snow |
| Sapporo | Tourist | stand down | 43,9 | the Clock Tower |
| Sendai | Historian | stand down | 17,10 | the foundations |
| Sendai | Rambler | walk to 52,35 | 47,35 | the lane east |
| Shinjuku | Courier | walk to 18,22, pace 1 | 12,22 (from 12,23) | the avenue |
| Shinjuku | Intern | walk to 22,22 | 27,22 (from 27,23) | the avenue |
| Shirakawago | Thatcher | stand up | 28,12 | the thatched roof |
| Shirakawago | Villager | walk to 29,21 | 24,21 | the path by the paddies |
| Tokyo | Runner | walk to 48,39, pace 1.5 | 43,39 (from 43,38) | the moat pavement |
| Tokyo | Snapper | stand up | 49,38 | the cherry trees |
| Toyama | Docker | stand up | 25,8 | the sea |
| Toyama | Passenger | stand down | 18,17 | the tram line |

  Still wandering, as their role is: Market's Sightseer, Park's Visitor, San Franbourne's Supporter, Sendai's
  Resident.

### Docs (with the commit that changes the behaviour)

- `docs/maps-and-rooms.md`, the `npcs` bullet: `tends`, `routine`, `depthRows`; staff and locals have no label
  and talk by toast; a tending staff NPC may stand on a closed cell.
- `docs/occlusion.md`: scenery fades for the player and the cast; staff and townsfolk have no label to fade.
- `docs/title-intro-dialogue.md`: the dialogue panel is the cast's; `NPCManager.say` for everybody else.
- `docs/shop-and-economy.md`: the konbini row ("the clerk drawn into it" -> the clerk is a staff NPC in the
  nook), a counter's staff greet as it opens, Career: the desk or the receptionist.
- `docs/landmarks-and-towns.md`: konbini interiors (line ~1170), the miko (line ~1749), Shop floors (who stands
  where: `clerk`, `server`, `SHOP_CLERKS`, `SHOP_SERVERS`, the rule for a cell), Tower lobbies (line ~1678).
- `docs/generators-and-checks.md`: the zoo booth and the MOS counter texts; adding a front: its staff rows.
- `docs/tools-play-test-studio.md`: the survey's rule for tending staff; `wanderers` and routines.
- `docs/architecture.md` line 32 (Occlusion), `docs/cast-and-characters.md` (townsfolk: routines).
- `tools/browser/README.md`: the changed and new checks.

## Data and interfaces

- `config.json` NPC fields, all optional base fields (never in a dated state):
  `tends: [x, y]` (staff), `routine` (locals, above), `depthRows: n` (sorted n rows nearer). An NPC's `sprite`
  may be a one-frame sprite with no `directionalSprites` (`konbini-clerk_0_0`, `mos-in-crew_0_0`).
- New sprites `konbini-clerk_0_0`, `mos-in-crew_0_0` (in `spriteMetadata`; neither ends `_front`, so neither
  is a character to play); `konbini-counter-w/-e_0_0` and `mos-in-counter_0_0` redrawn without their figure.
- `Interactions.js`: kinds `miko`, `zoo-ticket-clerk`.
- JS: `NPCManager.isExtra`, `line`, `tends`, `served`, `walkStep`, `routeBox`, `REST_MS`, `say`, `tending`, `hold`,
  `update`; `checkInteraction` returns `{ x, y }` or `null`; `Character.face`; `Occlusion.fadesFor`;
  `Career.check(x, y, bumped)`; `WorldModel.routineCells`; `interactionAt` results gain `serves` / `staff`.
- Python: `roomgen.make_npc(..., tends, sprite, depth_rows)`, `roomgen.with_staff`; `generate_houses.py`
  layout key `server`, table `SHOP_SERVERS`, `shop_staff` in place of `shop_clerk`.
- No palette entry, layer, collider, transporter, `.tmj`, world map, save data or URL parameter changes. Rooms
  whose `npcs` change: every `Lobby*`, `Konbini*`, `DonTakote*`, 28 `Shop*`, `MosOsaka1`, `CocoOsaka1`,
  `Izakaya`, `PubSendai1`, `DistillerySendai1`, and the 20 towns of the routine table.

## Tests

New `tools/tests/extras.test.js` (names unique across files), on stub scenes as `npcs.test.js` builds them:

1. `isExtra`, `line` (quotes, the turn, the wrap), `tends`, `walkStep` (each direction, arrival), `routeBox`.
2. A bump: the cast open the dialogue and no toast; a local toasts `"line 1"` and opens nothing; the same key
   still held says nothing more; let go (`hold({ x: 0, y: 0 })`) and bumped again, `"line 2"`, then line 1.
3. `spawnNPC`: a label for the cast, `nameLabel === null` and no `add.text` call for `staff` and for `local`;
   a `stand` routine faces its way; a `walk` routine's box is its line.
4. Tending: a staff NPC bumped returns its `tends` cell and speaks; a bump on another cell of the same group
   and kind speaks and returns that cell; a cell of another kind (the lift beside the desk) does not.
5. `Career.check(desk, bumped)`: a key held against the receptionist opens the desk once (the #459 test's
   shape, with `bumped` beside the desk cell).
6. A walker on a stub: walks to `to`, rests, walks back; blocked three times, turns round.
7. `world-model.js` (made-up rooms, as `wanderers.test.js`): a tending staff NPC on a collider is no problem;
   `tends nothing`, and a fixture nobody can reach, are; `interactionAt` gives `serves` and `staff`;
   `wanderers` reports a `stand` in a doorway, a `walk` through a wall and through a doorway, and passes a
   clean one.

Shipped data, in the same file:

8. Every NPC with `tends` is `staff` and `stationary`, and its cell holds a `shop` or `career` interaction.
   Every `shop` interaction in any room is tended by a staff NPC of that room unless its sprite is one of the
   unstaffed kinds, named in the test by pattern: `vending-machine`, `station-kiosk`, `airport-bar`,
   `chika-shop-`, `snowfest-stall-drinks`, `susukino-ramen-stall`, `yatai-ramen` (so a new shop cannot be
   forgotten, and the seven station rooms, the Chikagai, the airports and the street stalls are excused for
   what they are, not by room). Every `Lobby*` has one staff NPC tending its desk. The ramen rooms have a
   Cook and a Server.
9. Every `routine` is on a `local` without `stationary`, of one of the two shapes (face one of four; `to`
   straight, 2 to 8 cells, pace one of three); 43 locals have one.
10. The clerk is out of the counter: `konbini-clerk_0_0` is 64x64, and the nook of `konbini-counter-w_0_0`
    (west of the hot-snack case, above the front arm: x < 60, y < 108) is fully transparent.
11. No double: for every room with staff and every content-change date (`contentChangeDates`), no NPC that
    resolves there and is cast (`Trips.isCast`) has the look (`Trips.baseOf`) of a staff NPC of the room.
12. A bump on a `local` returns `null` from `checkInteraction`, and `checkNPCInteraction` does not go on to
    the rest of the table (a stub `tramRide.check` is not called); a bump on a tending staff NPC goes on with
    the `tends` cell.

Changed: `occlusion-camera.test.js` (scenery fades for a cast NPC and not for a `local` or `staff` one behind
the same roof); `shop-clerks.test.js` (the staffed and unstaffed lists, the neighbours rule for looks,
`tends`, the generator's refusals for the new cell rules, a `server`); `lobbies.test.js` (the receptionist's
bump serves the desk); `konbini.test.js`, `mos.test.js`, `shrines.test.js`, `asahikawa*.test.js`,
`ramen-bar.test.js` and the other rooms' files where they pin `npcs`, the counter's pixels or a bump;
`townsfolk.test.js` (homes, "wandering" now meaning not stationary); `tram-ride.test.js:220`;
`hokkaido.test.js` if it pins Route 12's two people.

`tools/browser/regress.js` (update `README.md`'s list):

- `shop-clerk`: a bump on the clerk puts up the toast `"<line 1>"` and the BAKERY list, no dialogue; closed, a
  bump on the counter from the front: `"<line 2>"` and the list.
- `career-desk`: the desk bump also toasts the receptionist's line; a bump on the receptionist from the side
  opens the same choice.
- `konbini-shop`: one staff NPC in the nook; the counter bump toasts and opens the list. (`family-mart`,
  `ramen`, `mos` and their phone twins bump a tended counter too: they stay as they are and must pass.)
- new `townsperson-toast` (desktop, `?date=2025-11-10`, and with the d-pad on the landscape phone): beside a
  `stand` local, a press toward them opens no overlay and toasts line 1, a second press line 2; the toast is
  inside the window; no local or staff NPC on camera has a `nameLabel`; a cast NPC has one.
- new `npc-routine`: Tokyo's Runner is only ever seen on its line, reaches its far end and comes back
  (`until`, both clocks); the Snapper does not move and shows its back sprite.

Run, from `gamev2/`: while working, `node tools/test_game.js extras npcs occlusion shop-clerks lobbies konbini
mos townsfolk wanderers career`; after each generator run `python3 tools/check_generators.py` and `node
tools/play.js check`. Once before each commit: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`; once
at the end also `python3 tools/rehearse_blog.py` and `node tools/browser/regress.js` (`REGRESS_TIME_SCALE=3`
in a Workshop container), not beside the unit tests.

By hand in the browser (`node tools/browser/serve.js start`, stop it after), desktop and a landscape phone
(`?touch=1`), screenshots to `/work/media/`: a lobby (desk and receptionist, both ways); a 7-Eleven and MOS
(the clerk where they were painted, the greeting over the list); a ramen bar from a stool; every room of D's
tables once; a shrine's miko; Asahikawa (the Angler at the hole, no label, the toast) and Tokyo's moat (the
Runner passing, no building fading for either); a trip day (`?date=2027-02-20`): the cast still have labels,
the panel and the fade.

## Risks and open questions

- **The reading of "NPC".** If the owner means the cast too: labels and the fade are one condition each
  (`spawnNPC`, `Occlusion.fadesFor`); the cast's talk is not, since the panel carries the photo, the caption,
  the voice and several pages, and would be its own ticket.
- **Staff still wear three cast looks**: of 77 staff, all but the konbini clerks and the MOS crew. Own looks
  (a palette-swapped bake in `generate_cast.py`) would fix it and is not in this ticket. Test 11 keeps a
  shipped trip day from showing a member beside their own double behind a counter; a player playing as
  Khoi, Sam or Xander still meets staff in their look.
- **Street stalls, station kiosks and the airports' bars have nobody**, though item 7 asks for staff wherever
  one is expected. Their sprites are fronts drawn whole, with the space behind the counter inside the
  picture (`/work/media/540-review-unstaffed-stalls.png`): a person there would need the art cut, as the
  konbini's is, for nine sprites. Say so in the summary as the part of item 7 left out.
- **People on a wall or back-bar row** (CoCo, the pub, the distillery, the karaoke and whisky bars, the
  Izakaya) are judged from renders only; D says what to do when one reads wrong.
- **Moved homes and walkers** share ground with blog placements and with `regress.js`'s scripted walks. The
  pipeline tests and the rehearsal decide; the fix is to move the townsperson (or keep the old home), never a
  placement. A walker the player blocks waits and turns back; none walks a one-cell lane (`wanderers`).
- **A greeting over a list on a phone** uses the purchase toast's path (`UIScale` floats): look at it there.
- **`flavour-no-front`** may refuse the miko's or the zoo clerk's line (C).
- **#454** edits the career lines of `Interactions.js` and `Career.js` too; either order merges by hand.
- **`config.json` conflicts** with any other regeneration of the listed rooms: re-run the generators after a
  merge, do not resolve `npcs` by hand.
- Wording of every line is ours to polish. The konbini clerk's and the MOS crew's own sprites have one frame
  and never turn.

## Review

Read against the code at `8fffad36` (`NPCManager.js`, `GameScene.checkNPCInteraction` / `syncNpcPresence` /
`updateCharacterDepths`, `Character.js`, `CollisionSystem.js`, `Shop.toast`, `ShrineVisit`, `Career.check`,
`Interactions.js`, `RoomManager.interactionAt`, `NpcStates.castLooks`, `Trips.spawns`, `world-model.js`
`survey` / `wanderers`, `blog_to_npc.py` `walkable_near`, `regress.js` `npc-dialogue`) and the shipped
`config.json` (47 locals, 38 staff, which rooms hold which tills). Counts and the code paths the design names
check out; the criticisms:

1. **A bump on a townsperson ran on through the rest of the bump table.** Every later rule in
   `checkNPCInteraction` is stopped only by `dialogueManager.isVisible()`; the toast opens nothing, so the
   tram, the gates, the shop, the clock and the flavour rules would all also look at the townsperson's cell
   (`tram-ride.test.js:219` pins "an NPC the car stopped on is talked to, not also boarded").
   *Fix*: `checkInteraction` returns `null` when a person without `tends` answered, and
   `checkNPCInteraction` returns; tending staff go on with their `tends` cell. Test 12. **Adopted.**
2. **Test 8's list of unstaffed rooms was wrong.** Seven station rooms (`FukuokaStation`, `HanedaStation`,
   `KanazawaStation`, `OsakaStation`, `SapporoStation`, `SendaiStation`, `TokyoStation`) have a
   `station-kiosk` shop interaction and get nobody under D, so "exactly Chikagai and the two airports" fails;
   "interior" was not defined either. *Fix*: excuse shop interactions by sprite pattern (kiosk, airport bar,
   Chikagai shops, street stalls, vending), not rooms by name. **Adopted.**
3. **`tending` asked `interactionAt` with no group**, which returns the first interaction indexed on the
   cell (`Interactions.lookup`: `list[0]`), so a tended cell that also carries a flavour or clock rule could
   pick the wrong one and tend nothing. *Fix*: `served(npc)` asks for `shop`, then `career`. **Adopted.**
4. **The `depthRows` formula was in the wrong units.** `updateCharacterDepths` passes
   `rows * 10 + 5` to `yDepth`; the design added rows after the scaling had been dropped. *Fix*: the formula
   written out in C. **Adopted.**
5. **Staff are never hidden for the cast.** `Trips.spawns` returns true for every staff NPC and `castLooks`
   only takes locals out, so a cast member placed in a staffed room on a trip day can stand beside a cook in
   their own look; D adds 39 more staff in three looks. *Fix*: choose looks so no shipped content day
   doubles, pinned by test 11. Making staff step out instead was not chosen: it leaves a counter unmanned
   on exactly the days people visit. **Adopted** (the test and the rule for choosing looks).
6. **Speech casing**: the miko's and the zoo clerk's lines were lower case inside quotes, unlike every other
   staff line. *Fix*: sentence case for anything spoken. **Adopted.**
7. **Item 7 is not fully met**: yatai, Susukino's ramen stalls, the snow-festival stall, the seven station
   kiosks and the two airport bars are places where staff are expected and get nobody. Looking at the
   sprites (`/work/media/540-review-unstaffed-stalls.png`), each is a front drawn whole with the space
   behind its counter inside the picture, so a person would need the art cut as C cuts the konbini's.
   **Not adopted** in this ticket (nine more art cuts and placements on outdoor maps, several in towns other
   tickets regenerate); named in Risks so the summary says it is left out.
8. **Walk lines are invisible to the blog pipeline.** A walker's line runs up to 8 cells, past the
   `npcWanderRadius` box `blog_to_npc.py` knows of, and `walkable_near`'s `occupied` holds only homes, so a
   later placement can stand on a line. **Not adopted**: E's walker already waits and turns back when
   blocked, so the cost is a shorter walk, not a stuck or blocking NPC; `wanderers` still judges the line
   itself.
9. **The reading of "NPC" as not-the-cast** for labels (4) and the fade (5). The ticket's wording there is
   unqualified, and the cast are the NPCs most players meet. **Not changed**: the design's reading is
   defensible (every example in the ticket is staff), it is one predicate to flip, and the cast's panel
   cannot move to a toast without losing the photo, caption, voice and pages. The PR summary should ask the
   owner this question outright.

