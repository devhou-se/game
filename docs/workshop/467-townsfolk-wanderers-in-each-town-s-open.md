# Townsfolk wanderers in each town's open ground (#467)

Checked against `master` at `c05ce169`; paths are under `gamev2/` unless they start with `docs/workshop`.

## Context

Every NPC in `config.json` today is one of the cast (the seven members, placed by trip and by blog post). Streets
are empty on most days and two towns (Shinjuku, San Franbourne) never have anybody. This ticket puts two or three
wandering townsfolk in each of the 19 outdoor towns, with two undated lines each, using the sprite sets that exist.

The path-safety gate is in place (#465): `node tools/play.js wanderers`, and `check`, fail on a wanderer that can
stand in a doorway, shut a lane or nook, or take a shop's only front cell.

Reading the code showed the ticket is not config-only. The only character sprite sets are the cast's, and a lot of
code takes "an NPC" to mean "a cast member":

- `Trips.membersByRoom` counts any NPC whose sprite is a trip member's (the intro's "where is everybody", the
  Map's dots, where the player starts).
- `GameScene.syncNpcPresence` finds an NPC by name within its room, so two NPCs of one name in a room are one.
- `tools/test_blog_to_npc.py`: every name is in at most one room on a day (`test_shipped_whereabouts`), every
  Sapporo and Asahikawa NPC is devhouse 3 base cast (`test_trips`), everyone stands in a district
  (`districts.coverage`).
- `tools/test_game.js` `castOn`, `airports.test.js` ("nobody stands" in the home city) and two browser regression
  checks (`trip-in-progress`, `trip-lead-in`) count cast by sprite.

So townsfolk need a mark, and the few places that list the cast must skip it.

## Approach

**A mark, `"local": true`**, on the NPC definition: somebody who lives there, not one of the travelling cast. A
local has no `stationary`, `states`, `trip`, `stay` or `present`, so it wanders and is there on every date. The
places that list the cast skip locals, as they already skip `drinkingGameOpponent`. (#466's clerks and #468's
receptionists need the same mark; the name is general on purpose.)

**Looks are the cast's seven sets** (`bailey`, `damian`, `dylan`, `julia`, `khoi`, `sam`, `xander`), as the ticket
says. Never `james`: an NPC with the played sprite is not spawned, and James is the default player. Two rules keep
a local from being a double:

- Existing rule, unchanged: play as Bailey and every `bailey` NPC is gone, locals included.
- New rule: a local is not there on a date when a cast NPC with the same look stands in the same config room. One
  shared function says which looks are taken; the game and `world-model.js` both ask it. On devhouse 3's Sapporo
  days all seven are in Sapporo, so its townsfolk step out and the cast has the town; Asahikawa's are there.
- In the data, a town's locals wear different looks, and where possible looks of members no post has ever put in
  that town, so the new rule rarely fires.

**Names are roles** (`Angler`, `Gardener`), unique across the world (the pipeline's tests and tools find NPCs by
name), at most 9 letters (the name label is drawn over a 64px sprite), no spaces.

**Homes were chosen by rule, then by eye.** A throwaway script (not in the repository) listed, per town, the cells
that pass the rules below, using `blog_to_npc.py`'s `reachable_cells` / `plain_cells` / `overhead_cells` /
`find_spots` and `world-model.js`'s `wanderCells` / `inTheWay` / `shopFronts`; the picks were made on each town's
render. All 45 were then written into a scratch copy of the config (`play.js --config=`): `wanderers` printed
`6 in the way, 6 known` and `check` printed `no problems found`. Nothing in the repository was built or run beyond that.

A home cell must be:

1. reachable, with all eight cells round it walkable, ordinary ground (`plain_cells`: no road, rail, tram rail,
   crossing, stair or bridge deck) and not inside a standing sprite or under a canopy;
2. such that every walkable cell of its 5x5 box is ordinary ground too (nobody wanders onto a road or track);
3. clear by `play.js wanderers` (no doorway, no lane or nook shut, no shop's only front cell);
4. 5 cells or more (either axis) from every cell a cast NPC has in that room on any date, every blog spot's and
   district's `stand`, a trip's home or stay cell and the player's start; 3 or more from every door's arrival cell
   and from the room's edge; 5 or more from another local. This keeps the pipeline's placements, the player's start
   cell and the tests that replay them where they are.

Rule 4 is a margin, not an invariant: the tests named under Tests are the gate. One pick, Asahikawa's Angler, is
4 from the stay cell (31,12) because the town has few free cells.

**Order of work.** One commit for the mark, its code, tests and docs; then one commit per town (config only); then
one commit for the test that every town has its people.

## Changes

### 1. The `local` mark (first commit)

- `src/utils/NpcStates.js`: `castLooks(npcs, date, trips = loadedTrips)` beside `resolveNpc`: the Set of
  `Trips.baseOf(sprite)` of every NPC of the list that is not `local` and resolves on `date`.
- `src/GameScene.js` `syncNpcPresence`: per `roomKey`, `const looks = castLooks(this.config.rooms[roomKey].npcs,
  npcDate)`; `shouldExist` also needs `!(resolved.local && looks.has(baseOf(resolved.sprite)))`; pass
  `local: resolved.local` to `spawnNPC`. Say in its comment that a local never doubles the cast.
- `src/systems/NPCManager.js` `spawnNPC`: `npc.local = !!options.local;`.
- `src/utils/Trips.js` `membersByRoom`: skip `npc.local` with `drinkingGameOpponent`; its comment names locals.
- `tools/world-model.js` `npcsIn`: the same rule (`castLooks(list, this.date, this.trips)` once, `continue` for a
  local whose look is in it). `wanderers()` is not changed: it judges every stand whoever is about.
- `tools/districts.py` `coverage`: skip `npc.get('local')` with the drinking opponents; docstring says so.
- `tools/test_blog_to_npc.py` `test_trips` (the loop "its base cast is still valid data"): skip locals.
- `tools/test_game.js` `castOn`: skip `npc.local`.
- `tools/tests/airports.test.js` (#218 test): the home-city rooms hold no NPC that is not `local`; the test's name
  says "nobody of the cast". The trip assertions below it are unchanged.
- `tools/browser/regress.js`: `trip-in-progress`'s `live` and `trip-lead-in`'s `inBase` also filter `!n.local` /
  `!npc.local` (they count cast by sprite).

### 2. `config.json`: the townsfolk (one commit per town, in this order)

Append to `rooms.<Room>.npcs`, in table order, each as:

```json
{ "autoFlip": {"horizontal": true, "vertical": false}, "dialogue": ["<line 1>", "<line 2>"],
  "directionalSprites": {"down": "<look>_front", "left": "", "right": "<look>_side", "up": "<look>_back"},
  "gridOffsetX": 0, "gridOffsetY": 0, "gridX": X, "gridY": Y, "local": true, "name": "<Name>", "sprite": "<look>_front" }
```

Write the file the way the tools do (`json.dumps(cfg, indent=2, sort_keys=True)`, as `blog_to_npc.save_config`), so
the diff is only the new entries. No map, generator, `.tmj` or world-map change: generators keep a room's `npcs`.

| Room | Name | Look | Cell | Lines |
|---|---|---|---|---|
| Osaka | Foodie | julia | 6,31 | Kushikatsu rule number one: no double dipping. / Rule number two: order more. |
| Osaka | Gamer | khoi | 35,31 | The arcades round here still take coins. Proper ones. / Tsutenkaku is the tower in the middle. You can't get lost. |
| Osaka | Busker | xander | 27,9 | Dotonbori is down the steps. Follow the neon. / The crab sign moves its legs. I've watched it for hours. |
| Sapporo | Sledder | sam | 7,39 | Fresh snow and nobody has walked on it yet. Well, until me. / Odori Park is one block north. The snow castle is three storeys high. |
| Sapporo | Tourist | julia | 43,9 | I've been waiting for the Clock Tower to chime. / It's smaller than the postcards make it look. Everyone says so. |
| Asahikawa | Neighbour | khoi | 18,24 | Three houses, one snow shovel between us. It's my turn again. / The zoo gate is along the bank. You hear the penguins first. |
| Asahikawa | Angler | dylan | 35,15 | The river's frozen right across. Good ice for fishing. / The green arch bridge is the way over to the zoo. |
| Fukuoka | Shopper | dylan | 24,30 | Canal City has everything. I only came for socks. / The fountain's just there. Mind the spray. |
| Fukuoka | Commuter | khoi | 43,10 | Hakata Station. Trains to everywhere from here. / If you're hungry, the yatai stalls are down by the river. |
| Fukuoka | Beachgoer | sam | 8,11 | Sand in my shoes again. Worth it. / That's Fukuoka Tower up the beach. You can't miss it. |
| Sendai | Historian | khoi | 17,10 | This was the great hall of Aoba Castle. Only the foundations are left. / Masamune's statue still keeps an eye on the city. |
| Sendai | Resident | sam | 31,27 | These earthen walls are older than anyone's grandmother. / The dirt lane runs the whole length of the old town. |
| Sendai | Rambler | xander | 47,35 | Follow the lane east and you come out at the bay. / Matsushima. Pine islands as far as you can see. |
| Kanazawa | Guide | dylan | 50,10 | These are the castle grounds. The Ishikawa gate is down the path. / Kenrokuen garden is right next door. Don't skip it. |
| Kanazawa | Painter | sam | 53,20 | The stone lantern by the pond has two legs: one on land, one in the water. / People come a long way to see it. |
| Toyama | Docker | bailey | 25,8 | Iwase has been a port for as long as there have been boats. / The tower at the end of the quay looks out over the sea. |
| Toyama | Passenger | dylan | 18,17 | The tram stops right here. It's never late. / The Glass Art Museum is along the street. The building alone is worth the walk. |
| Shirakawago | Thatcher | dylan | 28,12 | A roof like these takes the whole village to re-thatch. / They're steep so the snow slides off. |
| Shirakawago | Villager | xander | 24,21 | The paddies are cut. Winter's next. / The lookout up the hill has the best view of the roofs. |
| Himeji | Gardener | julia | 9,34 | These pines are trimmed by hand, needle by needle. / The castle is just over the road. White as a heron. |
| Himeji | Sketcher | xander | 35,32 | I'm trying to draw the maples. They won't hold still. / The koi pond is in the middle garden, by the little bridge. |
| Okayama | Stroller | julia | 23,24 | Korakuen is made for walking in circles. I'm on my third. / The black castle across the water is the Crow Castle. |
| Okayama | Birder | sam | 20,35 | Red-crowned cranes, right there on the lawn. Keep your voice down. / They have been kept in this garden for centuries. |
| Nara | Feeder | bailey | 27,25 | Bow to a deer and it bows back. Then it wants a cracker. / The cracker stall is up by the big gate. |
| Nara | Pilgrim | dylan | 34,21 | The Great Buddha Hall is through the Nandaimon gate. / It's bigger than you think. It's always bigger than you think. |
| Nara | Picnicker | khoi | 6,26 | I put my lunch down for one second. / The deer here are not shy. |
| LakeBiwa | Rider | julia | 26,26 | The Biwaichi goes right round the lake. Two hundred kilometres. / I'm resting. Just resting. |
| LakeBiwa | Farmer | xander | 36,30 | The rice is in. Now the fields get a rest, and so do I. / Climb the hill for the view over Shiga. |
| Karuizawa | Hiker | bailey | 14,20 | Keep on up this road and you reach Shiraito Falls. / The larches go gold all at once. It's something. |
| Karuizawa | Cyclist | khoi | 37,34 | It's cooler up here than down in Tokyo. That's why people come. / There's grilled corn at the falls, if you make it that far. |
| Tokyo | Runner | khoi | 43,38 | Once round the palace moat is five kilometres. / I'm on my second lap. Don't ask about the first. |
| Tokyo | Snapper | sam | 49,38 | The cherry trees are why I carry this camera. / The blue-tiled gate is round the front. |
| Market | Sightseer | khoi | 39,28 | Senso-ji is up the stall street, past the big lantern gate. / I bought too many souvenirs on the way. |
| Market | Regular | sam | 5,22 | I've lived in Asakusa all my life. The crowds are new. The temple isn't. / The pagoda has five storeys. Count them. |
| Market | Haggler | xander | 48,38 | Dan Takote never closes. I have tested this. / You go in for one thing and come out with a bag. |
| Palace | Worker | dylan | 38,13 | Lunch break. Twelve minutes left. / The red-brick front is Tokyo Station. A hundred years old and it looks it, in a good way. |
| Palace | Traveller | sam | 5,12 | I've got an hour before my shinkansen. / Tokyo Tower is the orange and white one on the skyline. |
| Park | Jogger | bailey | 12,28 | Three laps of the gravel walk every morning. / Four, if nobody's watching. |
| Park | Reader | xander | 38,33 | Good park for doing nothing in. I recommend it. / The little shrine is up by the torii. |
| Park | Visitor | khoi | 49,24 | The pagoda's the tall one. The shrine's the small one. / I come here to get away from the towers. |
| Shinjuku | Courier | damian | 10,31 | Forty floors, and the goods lift is out. Guess who's taking the stairs. / Marunouchi is east along the avenue. |
| Shinjuku | Intern | bailey | 23,31 | Every tower here looks the same. I've walked into the wrong one twice. / Today. |
| SanFranbourne | Barista | damian | 53,21 | Flat white? No? Suit yourself. / The tram runs along the main road. Listen for the bell. |
| SanFranbourne | Rower | julia | 10,30 | The river's brown, but it's a good brown. / We row past here every morning. |
| SanFranbourne | Supporter | sam | 20,5 | The oval's just over there. Big game on Saturday. / I'm not saying who I go for. |

Per town: add its rows, run `node tools/play.js wanderers <Room>` and `node tools/play.js check`, look at
`node tools/play.js --stitch=0 render <Room> /tmp/<room>.png --scale 0.5` round each cell (the render does not draw
people: check the ground, and that the line is true of what is there), commit
`gamev2: townsfolk in <Town> — <names> (#467)`.

**If a cell no longer passes** (the branch's map differs from `c05ce169`, or a test under Tests fails because of
it): move it to the nearest cell in the same open area that meets rules 1 to 4, re-run `wanderers`, and reword the
line if it named something no longer nearby. Never add a line to `tools/wanderers_known.json`. If a town has no
such cell left for one of its people, leave that one out (two is the minimum) and say so in the summary.

### 3. Last commit

The test that every town has its people (Tests, 5), and the docs:

- `docs/maps-and-rooms.md`, the `npcs` bullet: `local`, what it means (not cast: no intro sentence, map dot or
  district coverage; out of sight while a cast NPC of its look is in the room, or the player plays it), and the
  rules for a new one: the four home rules above in two sentences, a world-unique role name of 9 letters at most,
  a look no other local of the room wears and not `james`, two undated lines.
- `docs/cast-and-characters.md`: one paragraph: locals borrow the cast's sprite sets; `castLooks`.
- `docs/trips-and-dates.md`: where `membersByRoom` is described, that locals are not counted.
- `docs/blog-pipeline.md`: a local's cell is occupied like anyone's (`occupied_cells`); `districts.coverage`
  leaves locals out.
- `docs/tools-play-test-studio.md`, Wanderers: townsfolk are held to it with no known-list entry.

## Data and interfaces

- New NPC field in `config.json`: `local` (boolean, default false). 45 new NPC entries in 19 rooms.
- New function `castLooks(npcs, date, trips)` in `src/utils/NpcStates.js`; `spawnNPC` option and `Character`
  property `local`.
- No palette, layer, transporter, `.tmj`, `devhouse.world`, asset or save-data change.

## Tests

New `tools/tests/townsfolk.test.js`:

1. **`castLooks`** on a made-up list and trips: a cast NPC present on the date gives its look; one absent
   (`present: false`, or outside its trip) does not; a local never does.
2. **A local is not cast**: on a made-up config, `Trips.membersByRoom` leaves out a `local` wearing a member's
   sprite and still lists the member beside it.
3. **Nobody meets a double** (`world-model.js`, made-up rooms as `wanderers.test.js` builds them): a local is in
   `npcsIn` on a day its look's cast NPC is absent from the room, not on a day that NPC is present, not when
   `as` is its look; a cast NPC of that look in another room changes nothing.
4. **Every wandering local in `config.json`** (`local` without `stationary`, so #466's clerks are not held to it;
   passes with none): outdoors (`!room.interior`, not a `config.stations` key); has `gridX`/`gridY`, exactly two
   non-empty lines of 100 characters or fewer, and none of `states`, `trip`, `stay`, `present`, `photo`, `voice`,
   `drinkingGameOpponent`; its sprite is `<look>_front` with
   `<look>_back` and `<look>_side` in `spriteMetadata`, the look is not `james`, `directionalSprites` and
   `autoFlip` are the shape above; its name matches `/^[A-Z][a-z]{2,8}$/`, is no other NPC's name anywhere in the
   config and no sprite set's name; no two locals of a room share a look; two locals of a room are 5 cells or more
   apart.
5. **Every outdoor town has two or three wandering locals** (last commit): each room that is not `interior` and
   not a station.

Extended:

- `tools/tests/npcs.test.js`: the `spawnNPC` stub test also asserts `npc.local` with and without the option.
- `tools/test_blog_to_npc.py`: in the coverage test, a made-up `local` standing outside every district adds no
  problem line.
- `tools/tests/wanderers.test.js` test "The committed world holds only the recorded wanderers" is the path-safety
  gate for the new people; it must pass unchanged.

Run, from `gamev2/`:

- First commit: `node tools/test_game.js townsfolk npcs wanderers trips airports intro`, then once
  `node tools/test_game.js` and `python3 tools/test_blog_to_npc.py`.
- Each town: `node tools/play.js wanderers <Room>`, `node tools/play.js check`.
- Once, after the last town and the last commit's test: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
  `python3 tools/rehearse_blog.py`, `node tools/browser/regress.js`. A failure caused by one town's person is fixed
  by moving that person, in a commit for that town.
- In a browser (`node tools/browser/serve.js start`, `stop` after), Osaka (`?notitle=1&nointro=1&date=2025-11-10`,
  reach it by the Map or the train), at desktop size and at a phone size with `?touch=1`: walk up to all three,
  talk to each (both lines, name label, bust in the dialogue), watch the Busker wander for half a minute and confirm
  it never stands in front of the station door, walk the Shinsekai street past the other two. Then Sapporo on
  `?date=2027-02-20`: the seven cast and no townsfolk; and on `?date=2025-11-10`: Sledder and Tourist. Screenshots
  to `/work/media/`, looked at.

## Risks and open questions

- **Townsfolk look like the cast.** There is no other character art, and the ticket rules new art out. The mark,
  the role names and the no-doubles rule make that workable; a townsperson is still Khoi's or Julia's picture with
  another name, in the world and in the dialogue bust, and will follow that member's art when it is redrawn (and
  its portrait, when `assets/portraits` gains one). Own looks for locals (the character creator's composite, baked
  or built at load) would fix it and is a separate piece of work.
- **San Franbourne.** The #218 test said nobody stands in the home city; that rule is about trips and the blog,
  so this design narrows the test to the cast and puts three people there. If the owner wants the home city empty,
  drop its three rows and leave that test as it was.
- **Other work on the same data.** #466 and #468 add NPCs to the same lists and need a "not cast" mark: whichever
  lands second should use `local` and this design's code, not a second flag. #504 to #508 (Tokyo's districts),
  #496 and #514 (the Sapporo and Asahikawa seam) and #479 rebuild ground some of these people stand on; a rebuild
  that takes a home cell away is told so by `play.js check` and moves the person by the rules above. Sapporo's and
  Asahikawa's picks are kept away from the shared edge. Towns touched: all 19 outdoor rooms, `npcs` only.
- **Pipeline tests replay placements.** A local's cell is occupied ground to `blog_to_npc.py`. Rule 4 keeps every
  local 5 cells from any spot, stand or past placement, but only `test_blog_to_npc.py` and the rehearsal prove
  nothing moved; they are run once at the end, and the fix is to move the local, never the placement.
- **A future post can hide a local for its days** (the author's look is in town) or, in a crowded district, be
  placed inside a local's box. Both are harmless; the second is the wanderer check's known limit (other NPCs are
  not modelled).
- **Browser regression.** More people on the streets means fewer quiet cells for its scripted walks (`quiet()`
  allows for wanderers within 4 cells). If a check fails because a townsperson stands where it walks, move the
  person; the two cast-counting checks are the only assertions changed.
- **Not checked in a browser at design time**: how a 9-letter label sits at phone zoom, and the dialogue bust for a
  local. The lines were written from the district descriptions and the renders, not walked.
