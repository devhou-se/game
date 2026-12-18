# HUD, input, small viewports, cameras and touch

The HUD bar, the key bindings, and everything about showing the game on phones, tablets and small windows: canvas layout, the three cameras and world zoom, overlay rules, touch controls, hint wording.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

### HUD System

Semi-transparent bar at top showing: `{game.title} | {room name} | {game.date}` with clickable menu button
- The room segment is the room's display `name` from config, never its key (`GameScene.hudRoomName()`, the
  one place that decides it; falls back to the key for a room with no name). Generated interiors get a
  human name from their generator: `7-Eleven · Sapporo` (`generate_konbinis.py`, through `interiors.named()`, numbered
  only where a host has several stores: `7-Eleven · Asakusa 3`, the host named by its display name), `Don Quijote · Osaka`
  (`generate_discount_stores.py`, the same way), `Sapporo Station` (`generate_stations.py`
  `station_name()`), `House · Asahikawa 2` (`generate_houses.py`). Nothing reads `room.name` as an identifier - room keys are the identifiers.
- Every separator on the bar is ` | ` (issue #207): a name's own ` · ` is written as one (`hudName()` in
  `NpcStates.js`, called by `hudRoomName()`), so `7-Eleven · Shiba Park 1` reads `7-Eleven | Shiba Park 1` on the bar, and
  the lead-in countdown is `devhouse 3 in 8d | February 10 2027` (`Trips.dateLabel`). The stored name keeps
  its dot everywhere else (the Map, the shop panel, the generators).
- Inside the stitched city the "room" is the district underfoot (`roomManager.currentDistrict()`, kept in
  `hudDistrict`), so the segment changes as you cross from one district into the next
- Title and date loaded from `config.json`
- Uses `window.devicePixelRatio` for retina display text rendering
- Fixed to camera with `setScrollFactor(0)`
- Depth 1000+ to render above game elements
- Menu button (right-aligned) opens MenuManager on click

### Input Handling
The whole game runs on WASD/arrows + SPACE/ENTER + SHIFT, with ESC as the single
system key — no other bindings (no T shortcut, no ,/. month keys). Touch controls
synthesize the same keys (d-pad → WASD, A → SPACE, B → ESC, sprint pill → SHIFT).
- **Movement**: WASD or arrows move 1 cell, Shift doubles speed (not distance)
- **SPACE/ENTER in the open world** (A on touch): nothing offline. On the online site a fresh press (one that
  was not down on the frame before, `InputHandler.freshAction`, so a key held from the screen that just closed
  never counts, #220) opens the emote wheel (`OnlineSeam.call('action', scene)`; `online.md`, The emote wheel):
  ←/→ choose, ↑/↓ change ring, SPACE/ENTER sends, ESC closes, a tap on a slot sends it
- **Time Travel**: arrows / WASD move a day or a week, SHIFT + left/right jumps to the previous / next trip, SHIFT + up / down to today / the game's day,
  SPACE/ENTER travels, ESC closes
- **On a streetcar** (`TramRide`, see "Shuttles" in `ambient-traffic.md`): the direction keys do not walk. At a
  stop, up / down (the d-pad) gets off on that side of the street, once the key that boarded has been let go;
  left / right do nothing; ESC opens the menu as ever. `InputHandler.heading(true)` reads the latched keys, so a
  tap that goes down and up between two frames still gets off, and the riding branch keeps
  `lastKeyState.up / .down` in step, so an up or down held on the tram does not move the menu's selection
- **Menu / overlays**: ESC toggles the menu (and closes any overlay), W/S or ↑/↓ navigate, SPACE/ENTER activates; on the
  Music and Voice/SFX slider rows A/D or ←/→ lower and raise the level one step and SPACE/ENTER toggles it to 0 and
  back, the menu staying open (#579, "The audio settings" in `voice.md`); left and right do nothing on other rows
- **Dialogue**: SPACE/ENTER advances, ESC closes
- **A shift at the job** (`Career`, see "Career" in `shop-and-economy.md`): at the reception desk ↑/↓ (W/S, the
  d-pad) choose a job, SPACE/ENTER takes it (a click or tap on a row takes that one) and ESC leaves; SPACE/ENTER starts a shift and, on the
  result, offers another; arrows / WASD (the d-pad) type the row; ESC clocks off mid-shift and leaves from the
  ready and result screens. Presses are judged as directions, so ↑ and W are the same press, and a d-pad
  diagonal (two keys at once) counts when one of the two is the arrow wanted. In the Designer's shift the
  arrows (the d-pad) move the block one cell a press and SPACE/ENTER (A) snaps it onto the lit guide; a d-pad
  diagonal moves it one cell, the useful way, and a thumb rolled into a diagonal moves nothing (#460)
  In the Architect's shift the arrows move a cursor on the board, SPACE/ENTER (A) picks up, places and links, and a click or tap on a board cell does
  both (moves there and acts)
- **A ride with a view** (the lift up Fukuoka Tower and a turn on Osaka's wheel, `ViewRide`, see "Fukuoka
  Tower's deck" and "A turn on the Dotonbori wheel" in `landmarks-and-towns.md`): input is locked as on a
  flight; SPACE/ENTER/ESC or a tap skips it, from 0.7 s after the picture comes up. The wheel is boarded by
  walking into its gondola, once per press: the key still held when you step off does not board again
- **Keys held as an overlay opens do nothing in it** (issue #220): an overlay's `show()` calls
  `InputHandler.swallow(this.keys)` (or reads each of its keys with `JustDown`) before it becomes visible.
  Phaser keeps a key's `JustDown` raised until someone reads it and nobody reads a direction key while it
  walks the player or steps through the menu, so without it the W held to walk onto a station's board cell
  moved the departures list up a row as it opened, and the S that stepped down the menu moved the
  Character list. A key still down acts again only after it is released. A new overlay does the same.
- **A key tapped between two frames is still a press** (issues #195, #253). Keys are read once a frame, and a
  keydown and keyup that both land between two frames leave nothing to read: `isDown` is false again, and
  Phaser takes `JustDown` back on the keyup (`Key.onUp`). It happens on a slow frame, and to a synthesized
  press with no hold. `InputHandler` latches every keydown (`tapped`) until the next frame has read it:
  `held(key)` for the world, the menu and dialogue, and `pressed(keys)` for the screens one press of any of
  their keys ends - the title, a flight, a ride with a view - which begin with `forget(keys)`, so that a
  press from before them is none. A new screen of that kind reads its keys the same way. The other overlays
  still read `JustDown` alone, and do not see such a tap.
- **Title screen**: SPACE/ENTER/ESC or a tap starts the game (`?notitle=1` skips the screen)
- **Intro**: SPACE/ENTER or a tap turns the page, ESC skips (`?nointro=1` skips the first-visit intro)
- **Character creator**: ↑/↓ pick a row, ←/→ change it, ENTER/SPACE plays, ESC cancels. RANDOM is the last
  row (←/→ re-rolls, or click/tap it) — it has no key of its own (#53). ENTER/SPACE plays on that
  row too (deliberate: the roll you like is kept with the usual key; if ENTER rolled there it would
  throw the look away)
- **Debug mode** (issue #555, `src/DebugManager.js`, `src/DebugPanel.js`): `?debug` (or `?debug=1`; `?debug=0`
  is off) turns it on for the page, and a Time Travel reload keeps the parameter; triple-pressing backtick
  (``` within a second) turns it on or off for the session (not under the title or the intro). It opens a
  DOM panel 320 CSS px wide docked on the right of the window, made for a desktop: from 1920 px of window
  width it sits in the bar beside the canvas, on a narrower one it covers the canvas's right edge and `hide`
  collapses it to its header. It is not a Phaser object (UIScale, Viewport and the overlay list leave it
  alone) and not laid out for phones. Its sections: **Where** (room and district, the player's cell, px,
  facing, depth, room size, live tile sprites, NPCs and doors, game date, time of day, fps, build, flags);
  **Cell** (the cell under the mouse: its district cell, blocked, every tile, door, bump, seat, NPC, flag
  note; a click on the world pins it, a click on the pinned cell lets it go); **Teleport** (a filtered list
  of every room and an optional cell, `go` or a double click on a room, through `RoomManager.switchRoom` to
  the nearest walkable cell (`GameScene.findWalkableNear`) of the cell given or the room's arrival cell
  (`DebugManager.target`); "click teleports" sends a click on the world there; "map click travel");
  **State** (wallet, energy, the job and its tickets merged, a count of every catalogue item that is not
  eaten at the counter: `DebugManager.setMoney` / `setEnergy` / `setCareer` / `setItem`, saved at once);
  **World** (a time-of-day pin, AUTO/day/dusk/night/dawn as `?tod=` does, which wins; the game date, which
  reloads; collision + flags, the red collider and yellow flag overlay; noclip; fast hunger, the energy
  meter draining `Energy.DEBUG_FACTOR` times as fast, the one toggle that is not saved); **Flags** (the
  N/E/X keys and their buttons: a note on the last clicked cell, export as CSV, clear). A teleport or an
  edit waits until the player is free to walk (no overlay, ride, fade or step: `InputHandler.free`), and
  the header's status line says `close what is open first` until then. The toggles are saved in
  `gamev2_debug_settings` but act only while the mode is on (`debugManager.on(key)`): a saved noclip does
  nothing without `?debug`. Keys typed in the panel's fields never reach the game (stopped on the panel,
  global key capture off while one has the focus; ENTER commits, ESC puts the game's value back), and a
  click on a button, checkbox or list gives the focus back, so WASD walks at once. Deliberately absent
  from How to Play. **open world** (`openWorld`, #542) opens every region whatever the rail pass, on the boards
  and the Map (the start at boot is the pass's). Map-click travel on the menu's Map overlay
  only works when its toggle is on: a click on (or within `UIScale.MAP_CLICK_REACH` canvas px of) a
  town's dot closes the map and puts the player on the cell outside that town's station — or, for a town
  with no station of its own (Shirakawa-go, Toyama), on the cell inside its door or seam from the room the
  fewest room changes from a station, the way a traveller walks in from the railhead
  (`Places.nearest` → `Places.arrival`); a click anywhere else on the picture does nothing.
- **The Map overlay is a map of Japan** (issue #211, `GameScene.showMap`, `src/utils/Places.js`): the
  picture `assets/map/japan.png` (`tools/make_japan_map.py`, see `generators-and-checks.md`) with ONE dot
  and label per town, placed by the town's real longitude / latitude. The towns are data — `config.json`
  top-level `places`: `"<cities key or room key>": { "geo": [lon, lat], "label": "Tokyo" }`. A `cities`
  key makes the whole stitched city one dot (`TokyoCity` → "Tokyo"); a room that has its own entry is its
  own dot even inside a stitched region (Kanazawa, Shirakawa-go and Toyama are three dots, though they are
  the one stitched `HokurikuCity`: three real places far apart, unlike Tokyo's districts). An entry whose
  key is not a room or city yet is skipped, so **a new town appears on the map by adding its
  `places` entry** — no code. A town with no entry would have no dot, and the footer would
  read "you are here: <name> (not on this map)" there (`Places.whereText`). No room needs that today: the
  made-up towns that did (Inaka, Yukimura) are deleted (issue #68), and a unit test holds every room to a place.
  - **Three kinds of dot**: a small cream dot for a town; a larger red dot in a white ring with a halo that
    breathes (alpha only) where trip members are standing on the game date; a gold ring (and a gold
    label) round the town the player is in. Presence is `Places.present(config, gameDate(), { played })`
    — `Trips.membersByRoom`, the intro's "where the friends are", with each room mapped to its town by
    `Places.of` (an interior is in the town its door leads to, a station in the town it serves, a
    district in its city). No names, faces or counts: the player goes and finds out. Somebody in a town
    that is not on the map would show nowhere.
  - **Labels** (`Places.layout`, pure, unit-tested at the desktop and phone sizes with every combination
    of where the player is and who is where): beside the dot
    (right, left, above, below, the diagonals), then the same further out in rings of
    `Places.RING_STEP` px with a leader line back to the dot; never over another label or anybody's dot
    (the reach of a ringed / haloed dot counts, `Places.reach`), never off the picture, and never within
    `Places.LABEL_GAP` of the dashes of the overseas place's course (`Places.course`, the boxes `showMap`
    draws, passed as `avoid`; issue #220). The most hemmed-in dots choose first. That order is a guess:
    **a label left with no spot is laid out first and the rest again** (as often as there are dots, at
    most; the layout that leaves the fewest without a spot is kept; issue #68). With the label widths
    the unit test allows (wider than the game draws) that is what keeps every label off the course in
    the narrowest portrait view; with the widths the game draws today no label is left stuck there and
    nothing moves. Only where no order tried gives every label a spot are the labels laid out without
    `avoid`, and the dashes one stands on are left out (`Places.uncovered`), so nothing is drawn under a
    label.
    **A small place** (a `places` entry with `"minor": true`: somewhere walked to from a town, issue #68;
    Himeji, issue #255, Karuizawa, issue #260, Okayama, issue #267, Nara, issue #268, and Lake Biwa,
    issue #381, are the five) has its label laid out after the towns', so a town's label keeps the spot beside
    its dot and the small place's stands off on a leader line. Its label is never left out, and it
    chooses with the towns while the player or friends are there (`showMap` drops `minor` from that dot).
    The order is `Places.order(dots)`, and in it **a small place whose dot touches a town's does not hem
    that town in** (issue #268: Nara's dot touches Osaka's; counted, it made Osaka the most crowded dot and
    pushed Karuizawa's lit label onto a leader on 2 November 2025). One that stands clear of the town still
    counts, and so does a lit one: on 14 November 2025 Nara is lit, and Osaka's label is the one that stands
    off its dot on a phone (it still reads; the Map test of that day holds every label clear). On 2 to 7
    November 2025 Lake Biwa is lit (Dylan's ride, #382) and chooses with the towns; its Map test holds
    every label clear on those days. The label tests lay out boxes taller than the labels drawn (the
    allowance `ceil(1.2 em) + 2`: 34 px against 26 on the landscape phone) as well as the box as drawn
    (0.5 em a glyph, one font size tall). The Karuizawa-day test (#263) keeps its rule on the drawn box
    (Tokyo's label beside its dot, Karuizawa's at most 65 px off on the landscape phone); on the taller
    boxes, on that phone and with Lake Biwa lit, it allows Karuizawa's up to 80 px and Tokyo's up to 60.
    The label test lays out today's Map, with every small place in config since Lake Biwa's dot (#381),
    in the views phones really get (`viewOf`).
  - **Size**: `UIScale.mapFit(W, H, w, h, cropped, UIScale.MAP_MAX_SCALE)` — the same fit the old
    overworld picture used, now allowed past 1:1 and stepped in halves from 2x so the pixel art stays
    even: 3x at 1280x960 and on a landscape phone, 2.5x in the portrait view. Labels are 16px through
    `uiScale.textSize` (26 canvas px = 10.5 CSS px at 844x390, #200) and the dots grow by the same
    factor. Two footer lines, both through `Hints.text`: the legend (`Places.LEGEND`) and
    "you are here: <room> (in <town>) · ESC to close". `scene.mapDots` lists what is drawn while the
    map is open (`{ key, label, here, present, x, y, fits, leader }`; null when closed) for the debug
    console and `tools/browser/regress.js`.
  - **A place that is not in Japan** (issue #218: the home city) is `"overseas": true` in config
    `places`. It is listed, ringed, haloed and labelled like any town, but drawn as a little plane on a
    dashed course off the bottom-right corner of the picture, and its `geo` is a position on the picture
    (in the open sea south-east of Honshu, the one stretch where its long label clears the others in
    every view), not a real place. Its footer reads `<name> (overseas)`; a room inside it,
    `<room> (in <name>, overseas)`. An airport room is in the place of the room it `serves`.
  - The old overworld picture, `assets/map/world-map.png`, is no longer loaded by the game. Its
    metadata `world-map.json` still is (the stitched city's offsets are checked against it,
    `TrainTravel.dirTo` reads it), and `/studio/`, `tools/make_worldmap.py` and several unit tests
    still use both files: keep regenerating them after a map edit.
- Input blocked when `player.isMoving` or `isTransitioning`
- Supports diagonal movement with simultaneous key presses

### Small Viewports and Touch (issues #49, #50, #57, #81, #85, #110-#114, #116)
The game always renders 1280x960; everything below is about showing that on anything else. A
1280x960-or-larger window driven by mouse and keyboard is untouched by all of it (pixel-identical).

**The layout rule, per kind of window** (canvas size is never traded for controls):

| window | canvas | touch controls | world | text floor |
|---|---|---|---|---|
| desktop (>= 1280x960) | 1:1 or a whole multiple, centred both ways | none | as authored | as authored |
| small desktop / laptop window | exact fit, centred | none | as authored (never zoomed: all 20 x 15 cells stay in view) | overlays magnified to desktop size or the canvas; HUD >= ~11 CSS px |
| touchscreen laptop | same as the row above it would get | hidden until the screen is touched, gone again on a key press; when up, translucent over the canvas's bottom corners | same | same; keyboard wording until touched |
| tablet, 4:3-ish landscape | fills the window | translucent over the bottom corners (0.75x) | as authored | overlays kept clear of the controls |
| landscape phone | full height | in the side bars (0.8-1x); on phones under 400px tall, 0.6x and partly over the corners | 2x (10 x 7.5 cells) | HUD ~11 CSS px, hint lines and every other single line of overlay text >= 10 (667x375 and up) |
| portrait phone / tablet | fills the height above the controls; the window crops its sides (a tall slice, >= 560 canvas px wide) | under the canvas, full size; a key press (a keyboard paired with it) takes them away until the next touch and the canvas stays as it is | as authored in the slice (about 9.5 x 15 cells) | HUD ~11, hint lines >= 10; panels wider than the slice shrink to it (the 920px intro lands at ~7 CSS px body text) |

- **Canvas layout — `src/systems/Viewport.js`.** `Viewport.apply(game)` is the only place the canvas
  style is written (`src/game.js` calls it at boot, on window resize, on rotation and on
  `visualViewport` resize; `TouchControls` when its controls come or go). The canvas is
  `position: fixed` from the stylesheet on: a 1280px canvas in the page flow makes a phone browser
  widen its layout viewport, after which `window.innerWidth` is not the screen. Whole-integer scale
  when the window is big enough, exact fit otherwise, centred both ways. `Viewport.layout()` then
  places the controls — `portrait`, `side`, `bottom` or `over`, in that order of preference (see the
  file header) — and reports two things in canvas px that UIScale makes the game fit:
  `crop` (how much of the canvas is off each side of the window, portrait only) and `insets` (how far
  the controls reach in over the canvas, `over` only). `Viewport.CONTROLS` holds the controls'
  footprint — keep it in step with the stylesheet in `TouchControls._build` (the button cluster's box is
  read from it; the d-pad's size is written there too). `Viewport.current` is
  the layout in force. `Viewport.layout`'s fourth argument, `handheld`, is `Viewport.handheld` (set once
  by `TouchControls`): a phone or tablet in portrait gets the `portrait` canvas with its controls up or
  away (#509), while a mouse-and-keyboard portrait window is still the whole canvas across its width.
- **Three layers, three cameras — `src/systems/UIScale.js` (`scene.uiScale`).** Nothing is given a
  second layout; instead, whenever the canvas is shown below 1:1, is cropped, or has controls over
  it, the picture is split by depth and each layer is drawn by its own camera:
  - **World** (everything else, main camera): on a phone or tablet only (`uiScale.handheld()`, which is
    `touchControls.handheld`: a finger is the main pointer, or `?touch=1` — decided once per session, so a mouse/keyboard window
    of any size keeps all 20 x 15 cells and a touchscreen laptop does not jump when touched), zoomed
    in quarter steps towards 0.8x of authored size on screen, at most 2x and never to fewer than 8
    cells across (`worldScale()`). The follow deadzone is divided by the zoom, and its width scaled
    to a cropped (portrait) view, so the player keeps the same share of the view ahead of them. Use
    `camera.worldView` / `pointer.worldX`, never `scrollX + width`, and do not assume
    `cameras.main.x === 0`. A stitched city's chunk streaming (`RoomManager.streamRect`) and the
    lamp-halo cull (`DayNight.cullGlows`) already measure the zoomed, cropped view (centre
    `scrollX + width / 2`, half-size `width / 2 / zoom`); tiles streamed in mid-walk get their camera
    the same frame, because the split below is re-applied to the whole display list on `prerender`.
    A room whose `boundary` is narrower than that view (a house on a phone) is held centred in it:
    `GameScene.applyRoomBounds` narrows the camera bounds to the view around
    `roomManager.contentColumns()`, and runs again on scene event `'worldviewchange'` (zoom or view
    width changed). With the whole canvas in view the bounds are the room's, as always.
    Down the screen likewise when the view is zoomed in: a room no taller than the view
    (`roomManager.contentRows()`) is held in the part of it under the HUD bar (`GameScene.hudCover()`,
    world px) — centred there if it fits, else scrolling only from its back wall under the bar to its
    door (`RoomManager.heldRows`); `layoutHUD` re-applies the bounds when the bar's height changes.
    A room taller than the view is not held and the camera follows the player through it, from the top
    of its map down to the foot of its outline and no further (issue #481), so no void shows under its
    door: nothing is drawn below a room's outline (a unit test holds that for every room). The top is
    left as the map's because most interiors (houses, the Devhouse floors, the Distillery, the pagodas)
    draw their back wall above the outline, which alone cannot tell them from a room built with its wall
    inside it. A 7-Eleven's outline takes in its two back-wall rows (issue #221: held to its floor, the
    wall and the top half of every cooler against it were off the top of a landscape phone); a room so
    built 8 rows tall cannot show whole under the bar, and shows the 7 rows around the player: at the
    door everything down to the mat, from the top row of floor the whole wall.
    A tower's lobby and its office floor are 8 rows for the same reason (issue #464): the lifts' doors are in
    the lobby's outline and the office's back wall in its own, so a landscape phone follows the player and shows the lifts.
    **Looking up at landmarks (issues #176 / #90) — `src/systems/LandmarkView.js` (`scene.landmarkView`).**
    The camera trails the player by the deadzone, so walking north leaves about five rows above them
    and the roof of an eight-row shrine hall, or most of a tower, is off the top of the screen. In
    front of a landmark MARKED AS DATA — config `game.lookUp.sprites`, `{sprite family: rows}`: the
    shrine halls, pagodas, torii, Tokyo Tower and Station, Tsutenkaku, the Dotonbori arch and wheel,
    Sapporo's two towers, and indoors the roof over a pagoda's top storey (#214), the five-row back wall
    of Canal City's atrium, from its north bank (#258), and the back wall of the station with the clocks, from
    its platform (#246), and the Great Buddha in Nara's hall, from the cells before his dais (#522); never every tall sprite,
    so a high-rise, a tree or a house changes nothing —
    the world camera follows a point above the player (`cameras.main.followOffset.y`) with a
    narrower deadzone (`uiScale.setDeadzoneShare`), so the landmark's top comes to sit a quarter cell
    under the HUD bar. `rows` is how many cells of the building stand below the marked sprite (2 for
    a shrine's roof sprite and a torii's beam, 0 for a landmark that is one sprite); the reach is
    `lookUp.cells` cells south of that foot at full strength, fading out over `fade` more and over
    `side` cells to either side, and gone one cell behind the foot. The decision is the pure
    `LandmarkView.aim()` (`{weight, offset}`, continuous in the player's position: the camera pans as
    you walk in and out, there is no trigger edge) and is eased in time on top (`EASE_MS`); a room
    change, a train arrival and boot settle at once, under the fade (`landmarkView.reset()` from
    `RoomManager.applyRoomSwap`). It is capped so the player keeps `LandmarkView.FOOT` cells of view
    (plus any touch controls over the canvas) below them: on a phone (7.5 cells tall at 2x) or under
    a tower taller than the screen the camera shows as much as fits, not the top. Where the ordinary
    camera always shows the top nothing changes at all; where it only sometimes does (a torii) the
    deadzone narrows and the offset stays 0. A room's landmarks are indexed once per room load
    (`roomManager.landmarks`, from the tile records — a new landmark sprite is one more entry in
    `lookUp.sprites`), so a frame costs a loop over a dozen rectangles. `streamRect` covers the point
    the camera follows, so the rows it is about to show are streamed in. Never call
    `cameras.main.setDeadzone` to change the deadzone mid-game: it re-centres the camera on the
    player. `setDeadzoneShare` resizes the rectangle in place (`UIScale.sizeDeadzone`), the first time
    too: on a desktop window, which never zooms, the first look-up of a session used to take the
    deadzone over through `setWorldZoom` and jumped by however far the camera trailed (issue #220). Camera bounds still win: against a room's top edge the view
    stops there.
    The room-change fade (`RoomManager.switchRoom`) runs on the camera drawn last — the `'ui'`
    camera while the split is on — so it covers the HUD and overlays as the single camera's fade does.
  - **HUD** (depth 1000-1999 with scroll factor 0, `'hud'` camera): magnified from the top-left by
    `hudScale()` (towards 0.7x on screen). That leaves the bar less width, so `GameScene.layoutHUD()`
    lays it out for `cameras.main.width / hudZoom`: it drops the game's title, then — on a
    landscape phone, where the whole canvas is across the view and two rows are a lot of the height —
    abbreviates (`Nov 11 2025`, `shortGameDate`; then the room's name to its short form, `hudBrief`: its first
    part, `7-Eleven | Shiba Park 1` -> `7-Eleven`, but a room named for its kind keeps its town, `House | Asahikawa 2` -> `Asahikawa house`,
    `Lobby | Osaka 1` -> `Osaka lobby`, `Shrine | Osaka` -> `Osaka shrine`, `Pagoda | Asakusa` -> `Asakusa pagoda` (issue #220; that form is tried before the whole name
    for the countdown, so every shrine reads the same way), which can be as long as a station's name and so shows the date
    rather than the countdown at 667x375; a town too long to lead - the form would pass 15 characters, `HUD_BRIEF_MAX`,
    all that one row holds at 667x375 with the short date and its year - gives way to the kind's number,
    `Lobby | Marunouchi 1` -> `Lobby 1`, or the kind alone, `Shrine | Shiba Park` -> `Shrine`, issue #216; then the date's year), and only then wraps date and wallet onto a second row. On a
    lead-in day that one row has no room for the countdown and the date, so there the countdown stands in
    place of the date — `Sapporo | devhouse 3 in 8 days | ¥5,000` at 844x390, `in 8d` at 667x375, the room
    abbreviated if that is what it takes (`Trips.countdown`, tried before the bare date); the segment is
    still the Time Travel button, which shows the date. A name too long for even `devhouse 3 soon`
    shows the date as on any other day: with the starting wallet that is a name (its first part) of more
    than 13 characters at 844x390 (`Kanazawa Station`, not `Tokyo Station`) and more than 11 at 667x375 —
    every station, and `Shirakawa-go` (12); the portrait bar keeps countdown and date on its second row. `scene.hudWidth` / `scene.hudBarHeight` are the bar's size in HUD
    coordinates (the shop's energy meter and, under it, its effect chips hang off them, at the right
    end just under the bar, so the bar itself is never wider or taller for them); scene event `'hudscalechange'` says when to
    lay out again. Anything new on the HUD goes at depth 1000-1999, scroll factor 0. The date,
    wallet and `menu` buttons take a tap anywhere in the height of their row (`layoutHUD` sets their
    hit areas), not just on the glyphs, which are about 11 CSS px tall on a phone.
  - **Overlays** (depth >= 2000, `'ui'` camera): zoomed in on the overlay's content (everything
    except full-screen dimmers) until it is as big as on a desktop or fills its space — the view less
    a 12px margin, less the controls' `insets` (fitted between the controls or above them, whichever
    is bigger). A box too big for a space that is cut down (insets, or a cropped view) is shrunk to
    fit; otherwise overlays are never shrunk. Dimmers are stretched back over the whole view.
  - On a portrait phone all three cameras get the visible slice as their **viewport**, so
    `cameras.main.width` is the visible width (612 at 390x844) and `x` is not 0. Overlays built while
    that is so centre themselves in it; ones built for another width (the persistent menu and
    dialogue, anything left up while the phone is turned) are re-centred and fitted like any content.
    Read `cameras.main.width` when you draw, not once at construction, unless the thing is a
    full-screen dimmer.

  Rules this puts on overlay code:
  - Overlays live at depth 2000+, HUD at 1000-1999, world below. A new overlay gets all of the above
    for free.
  - Draw panels with Graphics `fillRect` / `strokeRect` / rounded rects / circles / triangles (their
    extents are tracked — Graphics has no bounds of its own) or any object with `getBounds()`.
  - A full-view picture with parts running off the view (a ride's) is built on `Cutscene.stage`, or
    `UIScale` takes it for a dimmer and squeezes it to the view, by a new factor whenever its parts move (#435).
  - Do not read raw `pointer.x` / `pointer.y` against overlay coordinates: use the handler's
    `localX` / `localY` (the map's click-to-travel does).
  - DOM placed over an overlay goes through `scene.uiScale.project(x, y)` and `.zoom`, and listens
    for the scene events `'uiscalechange'` AND `'inputmodechange'` (the character creator's name
    input does — from the layout the panel was drawn with, not a fresh one). The second matters on a
    big touch-capable window: the controls coming or going move the canvas with no window resize and
    no zoom change.
  - UIScale moves and scales three kinds of overlay object for the frame and puts them back
    (`UIScale.put` / `home`): dimmers, floats and hint lines. Do not tween the position or scale of
    those; alpha is fine.
  - Two per-object opt-outs: `obj.uiScaleSkip = true` for something at depth 2000+ that is NOT an
    overlay (the debug grid and flag labels — it stays with the world, or with the HUD
    if its scroll factor is 0); `obj.uiFloat = true` for something magnified but belonging to no
    overlay (the shop toast): it stays where it was authored on the canvas — except that a float
    which would cover the open overlay's content slides into the strip under (or over) the panel
    when one is tall enough to hold it (`UIScale.clearOf`). When neither is, the overlay gives up a
    strip under itself for it and keeps it until it closes, so a toast never sits on the panel's
    hint lines and the panel does not pulse.
  - **Hint lines never go below 10 CSS px** (`UIScale.MIN_HINT`): any overlay Text whose string came
    from `Hints.text` is scaled up in place (to at most 1.6x, and the panel's width) when its panel
    could not be magnified enough.
  - **Nor does any other single line of overlay text, on a landscape phone** (`UIScale.MIN_TEXT`, 10 CSS px,
    #200: under that the glyphs break up when the canvas is scaled down). A Text at overlay depth that is one
    line (no `\n`, no word wrap) grows in place about its origin, by at most a quarter
    (`MAX_TEXT_FLOOR_GROWTH`), never wider than its panel (`UIScale.textGrowth`) and never into the text
    beside it, which grows too (`UIScale.clearGrowth`, steps of 0.05). That is every panel at 667x375 and
    844x390 — the konbini's effect line and bottom row once a toast has shrunk the panel, the map's member
    names, the creator's FRONT / BACK, the dialogue's post caption — and most of the way at 568x320. A float
    that is a Text (the toast) is magnified to the same floor. Not in the cropped portrait view, and not
    wrapped or multi-line text, which cannot be re-flowed in place: keep paragraphs at 22px or more and
    single lines at 16px or more, and give a line room to grow about its origin.
  - **A toast too long to be shown at that floor is broken into lines by the shop, not by UIScale** (#220).
    A float is never wider than its room (`UIScale.floatRoom`: the view less its margins, and less the touch
    controls down where they reach over the canvas), and the room wins over the floor
    (`UIScale.floatScale`, `floatMost`). At 667x375 the room between the controls is 1063 canvas px, so one
    line of more than 81 characters at the toast's 20px came out under 10 CSS px: the first-time energy
    hint (83 characters) was 9.77. `Shop.toast` therefore asks `scene.uiScale.floatWidth(font, y)` for the
    widest a line can be and still reach the floor, and breaks a longer message at its spaces into the
    fewest, most even lines (`Shop.toastLines`) before it is drawn: the hint is two lines at 18 CSS px
    there. In the cropped portrait view the floor is not kept, but a long line was shrunk to the slice's
    width instead (a 107-character flavour line was about 3.5 CSS px a character at 390x844, #388), so
    there `floatWidth` is the room itself: a line wider than the slice is broken, and every line is shown
    at its own size (20px, 12.75 CSS px at 390x844). `floatWidth` is `Infinity` where the floor asks
    nothing (the canvas is shown at half size or more: a desktop, a tablet), so a toast is one line there
    as it always was, and 844x390, where the hint
    already measured 11.9 CSS px on one line, is unchanged too. A float of several lines is not
    magnified past the view's bottom margin. A new float Text with long lines should do as the toast does.
  - An overlay that already fills the canvas cannot be magnified; its text can use
    `scene.uiScale.textSize('14px')` instead (the map's labels do — up to 1.6x). The HUD bar shows
    through a dimmer and is taller where it is magnified, so anything such an overlay draws near the
    top edge needs its own background there (the map's title gets one when `uiScale.hudZoom > 1`).
- **Touch in use, not touch available — `src/systems/TouchControls.js` (issue #116).** The controls
  show while touch is the input being used: a device whose main pointer is a finger
  (`(pointer: coarse)` — phones, tablets) starts with them, a touchscreen laptop does not; the first
  real `touchstart` anywhere brings them up and a real (trusted) press of a game key outside a text
  field takes them away, as often as the player switches. `?touch=1` forces them on.
  `touchControls.enabled` is "on screen now"; `touchControls.handheld` is "a phone or tablet" (a finger
  is the main pointer, or `?touch=1`; fixed for the session). `setEnabled()` re-lays the canvas, rewords every hint
  on screen (`Hints.refresh`), redraws the intro's controls page and emits the scene event
  `'inputmodechange'`. Never test for touch capability anywhere else.
- **The button cluster (issue #225).** Bottom-right, one 150x210 box that scales about its corner
  (`--tc-scale`): **A** (76px) above-right; the **sprint pill** (90x60) below-left of it on the bottom
  row, level with the d-pad's foot — it is the one button that is held, most of the time you walk, so it
  is the big one where the thumb rests; **B** (52px) small, above A — it is tapped now and then. The
  three are placed from one table, `TouchControls.CLUSTER` (size, and distance from the box's right and
  bottom edges, at scale 1), and must stay inside `Viewport.CONTROLS`' `clusterW` x `clusterH`, which
  the canvas is laid out around: move a button there, not in the stylesheet (`touch-input.test.js`
  checks the box, 10px between any two, and which button is big). The intro's How to Play page draws
  the same three in the same proportions (`Intro.drawControls`).
- **Hint wording — `src/utils/Hints.js`.** Write the hint for the keyboard and pass it through
  `Hints.text(scene, 'SPACE/ENTER: start · ESC: leave')`; with touch controls on it comes back as
  `A: start · B: leave` (SPACE/ENTER → A, ESC → B, ↑/↓ and arrows / WASD → d-pad, ←/→ → ◀ ▶, SHIFT → sprint, click → tap).
  `{ tap: true }` for overlays where a tap anywhere confirms (dialogue, intro): `TAP or A`. Use
  `Hints.touch(scene)` rather than testing `touchControls.enabled`. Never hand-write a touch string:
  every string `Hints.text` hands out is remembered, which is how a line already on screen is
  reworded when the input changes and how UIScale knows a hint line when it sees one. A hint must be
  its own Text object, set to exactly what `Hints.text` returned.
- **A touch on a control stays on the control.** Phaser listens for touches on the whole window, so
  a tap on the A button used to reach the overlay underneath as well (dialogue advanced twice, the
  intro skipped a page, B closed and reopened the menu). `TouchControls._own` default-prevents the
  touch events on every control, which Phaser's window handlers respect. Any new DOM control over
  the page needs the same.
- **"Rotate your phone" — `src/RotatePrompt.js` (`scene.rotatePrompt`, issues #111, #199).** Portrait
  phones get no layouts of their own (the owner's call); instead a touch-first device
  (`uiScale.handheld()`) held in portrait with a short side under 600 CSS px (`RotatePrompt.wanted`: never
  a desktop, a tablet or a touchscreen laptop) is shown "Rotate your phone for a better experience" for
  6 seconds. It is a toast, not an overlay: one `uiFloat` Text at depth 9500 where the shop's toast goes,
  not interactive and not in `InputHandler`'s overlay list, so the game is played under it as usual.
  A tap anywhere takes it down (and still does what it does: on the title it also starts the game); a
  turn to landscape takes it down at once. It shows over the **title screen** (first thing on every
  load, and before the creator and intro, which are what portrait shows worst) or over the plain world,
  never over anything else at overlay depth (`RotatePrompt.overlayUp`): it waits unspent for the world to
  be free and goes if an overlay opens under it, so no panel ever gives up a strip to it. Once per turn
  into portrait and `RotatePrompt.MAX` (2) times a session: `RotatePrompt.next` keeps
  `{shown, armed}` in sessionStorage `gamev2_rotate_prompt` (landscape re-arms), so a Time Travel reload
  does not replay it.
- **Testing**: playwright contexts with `hasTouch` AND `isMobile` (without `isMobile` the layout
  viewport never misbehaves the way a phone's does) at 844x390, 667x375, 390x844, 1024x768 and
  1366x1024; `page.touchscreen.tap` or CDP `Input.dispatchTouchEvent` for real touches (a d-pad press
  needs a held touch, not an instant tap). Headless Chrome with `hasTouch` reports a coarse pointer,
  so a touchscreen laptop needs `matchMedia('(pointer: coarse)')` stubbed to false. `?touch=1` shows
  the controls with a mouse. `tools/test_game.js` covers `Viewport.layout`, `UIScale.fit`, the hint
  registry and `TouchControls.touchFirst` without a browser. In a phone context a real key press takes
  the controls away, by design: add `&touch=1` to drive a phone with keys and keep them on screen (the
  regression's phone profiles do), or use touches.
