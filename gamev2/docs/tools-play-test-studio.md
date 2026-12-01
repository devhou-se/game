# Tools: play.js, test_game.js, the Studio and the editor

Playing and checking the game without a browser (`tools/play.js`, `tools/test_game.js`), the Studio and the `config.json` editor.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

## Playing and testing without a browser

**Option 3: No browser (for agents)**
`node tools/play.js <command>` plays the game as text: it loads the real map, collision and NPC-date
code from `src/` into Node, with no Phaser and no dependencies. Walk, talk to NPCs, follow teleports,
ride trains, `fly` between the airports, time travel, inspect cells, `lint` a room's map, `render` it to a PNG, and run `check` to
confirm the world is still playable after a map change (with the progression, #564, `check` also judges the
prologue's start and its four friends' cells, and where a player who has just landed starts on every day;
`prologue on|off` plays the prologue). `node tools/play.js help` lists the commands; the `play-game` skill
(`.claude/skills/play-game/SKILL.md`) is the full guide, including what the tool cannot do.
It plays the world the game plays: the Tokyo districts are stitched into one room by the game's own
`CityStitcher` (see "Stitched cities" in `stitched-city.md`), so `goto Market 5 24` from Tokyo is one walk with no teleport,
`where` reads `Market 5,24 (TokyoCity 111,24)`, and every coordinate you type or read is still the
district's own. `--stitch=0` anywhere on the command line models what `?stitch=0` plays instead.
Furniture you can sit on (`src/utils/Seats.js`) is `h` on `look` / `map`: blocked for `goto`, `reach` and
`check`, which never route over it, but `move` straight into it gets you on it as the game does
(`w: got on the bed at 5,6`, with the line it says if it has one) and carries on with its count.
`WorldModel.step()` reports it as `{ moved: true, seat, interaction }`; `inspect` names the seat on a cell.
A door that is a lift into or out of an observation deck (`RoomManager.liftFor`, `liftView`) is a teleport
like any other here: `step()` reports `transported: { from, to, lift: 'up' | 'down' }` and `move` prints
`transported Fukuoka -> ... (the lift goes up)`. The ride the game plays in between (`ViewRide`) is not modelled.
A tower's lift asks which floor, as the game's does (#452): a step into its doors stays in the room and
reports `{ moved: true, lift: [{ room, floor, here, x, y }] }` (`RoomManager.liftFloors`), `move` prints the
floors, and `world.takeLift(n)` / `floor <n>` takes the lift to floor n from its doors or from a cell that
bumps it (`world.liftCells()`; `where` says `at a lift: floor <2>`). The model has no pass, as it has no
wallet. `check` reports, for each tower floor, `the lift cannot let out here: ...` (no lift door on another
floor leads to it), `no lift can be walked to on this floor`, and on a lobby `the tower's lift has no other
floor to go to`. A bump on an office floor's computer (#454) is described (sat at from its chair, it opens a
shift); no shift is modelled.
Nor is the turn on Osaka's wheel: walking into the gondola at its foot is a bump that answers
`rides the wheel: one turn, the view over Dotonbori, and back on this cell` (the `ride` group, `*` on the map).
A staff NPC who tends a fixture (`tends`, #540) is told as serving it: bumping them prints their lines `and` what
the fixture does, and bumping the fixture `<name> says a line; ` before its own text (`interactionAt` gives
`serves` / `staff`). The survey judges them by it, not by their cell, so they may stand behind a counter: the
problems are `tends nothing at X,Y` and `tends a <kind> nobody can reach`: no cell of it beside a cell walked to, or
beside a seat got onto from one, as a ramen bar's counter is bumped from its stools (`WorldModel.untended`).

**Wanderers** (#465). An NPC without `stationary` drifts round where it was put, so `check` asks of every stand
a wandering NPC has on any surveyed day where it could get to: its *wander cells*, its home cell and every cell
reached from it by steps inside its box (`NPCManager.wanderBox`: `npcWanderRadius` either way, cut to its
district) onto ground the player can walk to that is not a doorway (`NPCManager.doorway`, the game's own two
rules). It is in the way, and `check` prints `<name> can get in the way (<date>): <why>`, when its home is a
doorway (`stands in the doorway at X,Y`), when a wander cell cuts the walkable ground round it in two (the blog
pipeline's `walls_in`, `WorldModel.inTheWay`: a one-cell lane, the mouth of a nook or dead end, the cell before
a door's front cell; `shuts the way through X,Y ...`), or when it can take the only cell a shop fixture is used
from (`takes X,Y, the only cell the <kind> at X,Y is used from`). One that cannot be walked up to at all is the
survey's `cannot be walked up to`. The wanderers who already could when the check came in are in
`tools/wanderers_known.json` with their reason, and `check` passes one only while its reason is exactly that:
take the line out when the NPC moves or the map opens up, and put a new NPC in open ground rather than adding
it. A townsperson with a `routine` (#540) is judged by where it can be instead of a box (`WorldModel.routineCells`):
a `stand` by its home, a `walk` by every cell of its line, which must be walked-to ground and no doorway
(`walks off the ground at X,Y`, `walks through the doorway at X,Y`, `its walk is not a straight line`); the doorway,
shut-the-way and only-front-cell rules then run on those cells. Townsfolk (`local`, #467) are held to it with no known-list entry. `play.js wanderers [room]...` lists them all, `(known)` on the recorded ones; `check --no-wanderers` leaves
them out. The blog pipeline holds its placements to the same rule (`wanders_in_way` in `tools/blog_to_npc.py`).

`node tools/test_game.js` runs the game's own decision code in Node, with no browser: which train a
station parks, the departures board's order and scrolling, room display names, the dialogue hint wording,
touch buttons cancelling their touch, which post a dialogue line is captioned with, the default game date,
trips (which NPCs exist on a date, where a player starts, what the intro says, Time Travel's trip jump).
When a fix lives in a Phaser-side class, pull the decision into a static function there and add a case.

`node tools/test_game.js <text> [<text> ...]` runs only the tests whose file name or test name contains one of
the texts (`node tools/test_game.js trips shop`), and says how many ran and how many were left out. Use it
while working on an area; run the full suite, `node tools/test_game.js` with no text, once before committing.
The whole suite runs its files several at a time, each file's tests in order in a worker process (one a core,
up to 8, and no more than the memory free to it holds at about 600 MB a worker; `--jobs=<n>`, and `--jobs=1` is
one process; a worker exits when its runner goes, so a killed run leaves no orphans), so a test must not write
where another file's test reads;
a filtered run is one process. `--express` leaves out the slow tests, those registered with `test.slow(name, fn)`
rather than `test(name, fn)` (each took a second or more on a loaded Workshop host; together about four fifths
of the suite's time), for a quick run while working, several at a time like the whole suite or with texts; it
says how many it left out and that the whole suite is the run before a commit, and the whole suite names a test
of 5s or more not marked slow. `--reverse` runs the files and tests backwards in one process, to show that no test leans on another. Every run ends with the
five slowest tests and the run's total time; a test that has become slow should be narrowed, not left slow.
The exit code is 0 when every test that ran passed, and 1 for a failure or when no test file or name contains
any of the texts.
A test that takes 5 s or more prints its time after its name (`ok   <name> (77s)`), so a slow run shows where
its time went: most of it is the tests that run a generator or `play.js check` in a temp copy. Every
`spawnSync` a test makes without a `timeout` of its own gets ten minutes (`SPAWN_MS` in the runner), so a child
process that hangs fails its test by name instead of hanging the run.

The tests live in `tools/tests/<area>.test.js` (`test_game.js` is only the runner and its shared helpers): add a
`test('name', () => { ... })` to the file for its area, or start a new `*.test.js` there — it is found by name,
no other file needs an edit, and a name already used anywhere is an error.
A test that runs a generator on the committed, unchanged world asks the helpers' `rerun(...args)`: it runs
`python3 <args>` once per process in a scratch project of its own and hands every test the same
`{ status, stdout, stderr, config }`, so a slow run (`generate_houses.py`) is paid for once.

## Studio

`studio/` is a read-only view of the whole world for developers, served at `/studio/` (locally
`http://localhost:8000/studio/`, live at `game.devhou.se/studio/`). It lays the rooms out together and
overlays collision, unreachable cells, teleports (arrows to their targets), train links, interactions and
where each person stands on a chosen day. Click a cell for its tiles, what a bump does, the NPC's lines
and photo, and the `play.js` command that puts you there. Maps are still edited in Tiled.
**The world, and a town.** The page opens on the world: the rooms that are not interiors (towns, stitched cities,
stations, the route), so the view does not shrink as buildings are opened. An interior belongs to the room outside
its doors, through as many inside doors as it takes (an upper floor, an office over its lobby:
`WorldModel.insides`), and is laid out only in that room's town. In the world a room's name carries how many
interiors it has and a `›`; a click on the name, or on its row under Rooms, goes into the town: that room (the
whole city, for a district) with its interiors round it, the Rooms list holding just those, an interior named on
the map by its display name up to the ` · `. **‹ World**, ESC or the browser's Back leaves again. The town is the
page's `#` (`/studio/#Fukuoka`; an interior's or a district's key opens its town), so a view can be linked and
survives a reload. A door into a room that is not laid out (an interior from the world, another town from a town)
is a green square; a town's name is red in the world when a problem is in one of its interiors, and choosing the
problem, or anything else that selects a cell of a room not laid out, goes into its town first. Edit lays out
every room, as before.

Below `WorldModel.ZOOM_DETAIL` (8 pixels a cell) a person is a yellow square on their cell and interactions are
not outlined; closer in, people have their picture and name. Towns alone are packed closer than rooms with their
interiors (`SPREAD` in `studio.js`), still in their directions from one another.

Rooms are laid out by where their towns are in Japan (`config.json` `places`, through `WorldModel.geoOf`):
Hokkaido top right, Fukuoka bottom left, a station or an interior beside its town. The links still decide
what sits next to what, and SanFranbourne sits where the in-game Map draws it, off the south-east.
Tokyo is drawn as the one stitched city the game plays (woodland included, the six districts outlined and
named inside it; the inspector gives the district's own cell and the city cell, the owning district where two
overlap); the **Stitched** button, or `/studio/?stitch=0`, shows the six rooms joined by seam teleports instead.
In that separate-rooms view, where a city's districts overlap on the map (Park lies over Tokyo's last five rows and
Market's and Palace's first four columns) the later
district in the city's `rooms` list is drawn on top and takes the click, as in the stitched city
(`WorldModel.stackOrder`). Click the selected cell again for the room underneath (`WorldModel.stackPick`):
that is how the covered seam transporters (Palace 0,18..20 under Park, Market 54..56,47) are inspected - and, in the
stitched view, the city's woodland under a town that sits inside its box (none does since issue #174).

A room's streetcars (`tramways`, see "Streetcars" in `ambient-traffic.md`) are not tiles, so the model adds them
(`WorldModel.tramways`, through the game's own `AmbientTrams.line` / `plan`): each car is drawn in the art where it
first stands - a shuttle at its first stop, as the game opens the room - and `play.js render` draws it too. The
**Tram lines** layer marks each line's rails end to end, its stops and the standing car; a cell on the rails or
under the car lists the line in the inspector (its district's own cells, stops and dwell, the car, speed, and for a
shuttle that a bump boards it). A standing shuttle is solid in the game but not in the model, so its cells still
read as walkable.

On a phone (a screen up to 800px wide or 500px tall, so on its side too: `PHONE` in `studio.js` and the same
media query in `index.html`) the map is the screen. One finger pans, two fingers pinch to zoom about the point
between them, a tap inspects a cell; the page behind does not scroll, bounce or zoom. The header is the date
and its two buttons and one more button that opens the side panel, which holds the date scrubber, the "as"
picker, the layers and Stitched (moved there from the header by `arrange`), then Problems and Rooms. The panel
is not laid over the map: open, it takes the lower half of the screen upright and a column beside the map on
its side, and the map keeps the rest. A tap on a cell opens it with the cell's details first, and brings the
cell back into view if the panel covered it; choosing a room or a problem shuts it and takes the map there; a
tap on empty ground shuts it. Edit is not offered. The gesture arithmetic is `WorldModel.zoomAt` and
`WorldModel.pinch`, with the zoom's limits `ZOOM_MIN` / `ZOOM_MAX` (a view that starts further out than
`ZOOM_MIN`, the whole world fitted to a phone, is left there rather than pulled in).

Room names never lie over each other, on any screen: the largest rooms are named first and a name that would
cover one already drawn is left out until the map is zoomed in far enough for both (`WorldModel.tagsShown`).

**Loading.** Unbuilt, the Studio fetches `config.json`, every `tiled/*.tmj` and each sprite it draws as its own
file (about 1,570 requests), which is fine from a local server. Deployed, it reads the game's two packs instead
("Loading and the deploy build" in `architecture.md`): `tools/build_dist.js` writes `window.GAME_BUILD` into
`studio/index.html` at its `build:head` marker, the page's first script asks for the data and images packs at once
(`window.GAME_PACKS`), and the `web` source in `studio.js` takes a JSON file or a sprite from them and falls back
to the file itself for anything they lack, or for everything if a pack cannot be had. The packs are the game's,
content-hashed and cached for good, so a visit after playing downloads nothing but the page and its scripts. Edit
mode reads the picked folder and never the packs. `world()` does not clone or decode `config.json`'s copy of a
room's layers when the room has a Tiled map, which replaces them.

**Until the layout rests the page cannot be used.** `<body inert>` and a grey veil (`body[inert]::after`) hold from
the first paint, through the load and the rooms being placed, until the first layout has come to rest (`settle()`,
called on the glide's last frame, or at once under `prefers-reduced-motion`, and on a failed load so its message
can be read): no click, tap, wheel or key does anything before the map stops moving. Placing the rooms
(`placeRooms`: a greedy pass, then 12,000 annealing steps on a fixed seed) is the longest part of a load, so its
costs look nothing up by name and allocate nothing, and the animation places as many rooms as fit in a frame. The
layout it reaches is the one it always reached.

It has no logic of its own: `tools/world-model.js` (rooms, collision, NPC dates, interactions, the
problem survey) is shared with `tools/play.js`, so the page and the terminal tool always agree.

### Editing in the Studio

The Studio is read-only until **Edit** is pressed (Chrome or Edge on a computer; the button is absent
elsewhere). Edit asks for the repo folder (or `gamev2/` itself), reloads the world from those files as the
separate rooms each `tiled/*.tmj` holds (never the stitched city), and adds:

- a library of the prefabs in `tiled/prefabs/` - pick one, click a cell to stamp its sprites and colliders;
- **Select** - click a cell, pick a thing on it (person, door, sprite), drag it to move it, Remove it, or
  for a door change where it leads and whether it is hidden. Moving or removing a sprite takes the
  colliders under it that no other standing sprite covers;
- **Solid** - drag to paint colliders, starting on a solid cell to clear them (Shift-drag pans);
- **Terrain** - the Library becomes a palette of every ground that can be painted, and the road. Pick one
  and drag over cells: the pieces are worked out (edges, corners, the notch of an inner corner, the strip of
  a one-cell path and its rounded end; a road's kerbs, lane line, corners and the bare box where two cross), on the cells painted
  and the ones beside them. Painting the room's own ground (snow in a snow town) rubs a path or a road out.
  Water is made solid, and land painted over water opens it; a pond or a road one cell wide is refused.
  A cell the brush did not touch keeps a side it had closed over a seam or against a join. The rule is
  `studio/terrain.js`, the same as the generators' (`tools/terrain.py`, "Painted terrain" in
  `generators-and-checks.md`); in a generated room, make the same change in its generator;
- **Link** - click two cells to join them with a hidden door each way (each arrives beside the other).

Every action is a line in the change list with Undo; **Save** writes the changed `tiled/*.tmj` (and
`config.json` when a person moved) into the folder. Nothing is committed - that stays with git.
`studio/edit.js` holds the map operations and a JSON writer that matches Python's `json.dump`, so an
untouched file saves byte-identical and a change is a minimal diff. It has no DOM code. New rooms and
train stations are still done in Tiled and the generators. Entering Edit lays the rooms out again: the
districts of a stitched city are rooms of their own there.

### Visual Editor

`/editor/` edits one room of `config.json` at a time: inspect a cell, paint collision, place and edit
transporters, set the spawn, resize the room. It saves by downloading a new `config.json`. The game loads
rooms from `tiled/*.tmj`, so run `python3 tools/config_to_tiled.py <Room> [<Room> ...]` after replacing the
file (any number of rooms; an unknown name is an error and nothing is written).
