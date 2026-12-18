# Browser regression (tools/browser)

`regress.js` drives the real game in a headless Chrome: boot as a returning and a first-time player, walking and
walls, a district seam (stitched and `?stitch=0`), the street of high-rises (off Tokyo's south road onto Shinjuku's avenue with no fade, to a tower door, into its lobby and out again; with the keys, and with the d-pad on a landscape phone), a konbini in and out with its shop, Asahikawa's bakery (walked with the keys to beside its clerk; a bump on them, and on the counter from the front, is their line in the toast and the counter's list, no dialogue: #466, #540), the bicycle (on from Items with the keys, one step ridden, off it inside the konbini and on again outside, off from Items), Osaka's Family Mart in, its till opened and out again (with the keys, and with the d-pad and B on a landscape phone), a Devhouse in by its street
door and up its stair with the key held down (desktop and a landscape phone), devhouse 2's four in by their doors and up
their first flight held (`devhouse-new`: Shiogama, Kita, Kanazawa; Fukuoka has one floor; the side a flight is
walked into from is the one the game's `checkCollision` lets you step from, north or south where there are two, else
the one left: Kita's way up is walked into heading west) and the widest floor,
Shiogama's, on the landscape phone (`phone-landscape-devhouse-wide`, #552), a real key held into a wall on the line
between two rows in Kanazawa's and Fukuoka's Devhouses (it holds, and the bed behind Fukuoka's is not got onto), then
through the doorway beside each (`devhouse-wall`, #558), NPC dialogue (the cast's panel; a townsperson who stands says a line in the toast, with the keys and with the d-pad on a landscape phone, and nobody but the cast wears a name label; Tokyo's Runner walks its line and back: #540), the reception desk and its receptionist, the menu, Map and Time
Travel, a tower lift's floor list (up to the office floor and back, with keys and with a tapped row), a shift at the job, a Designer's shift of layouts (with the keys, and with the d-pad and A on a landscape phone), an Architect's shift of diagrams (with the keys and a click; with taps, the d-pad and A on a landscape phone), the station with the clocks in San Franbourne in by its door, its clocks bumped and out again, a train ride, a streetcar ride (on at a stop, carried to the next, off on
the side asked for; with the keys, and with the d-pad on a landscape phone), a trip day and a lead-in day, the saved place (`saved-place`, #559: two steps, a reload is on the same cell, a Time Travel hop beside the cast), a landscape and a portrait
phone (and a key press on the portrait phone), night, scenery fading over the player, getting into a bed and onto a chair (and, with the d-pad, a sofa), a bowl of ramen ordered at a Susukino stall and at a ramen bar's stool and slurped there (the list closes, a held key does not move you, the bowl over the bar and under you, the lean, back on the stool after), the camera looking up at
Canal City's five-row back wall on the landscape phone, a room taller than the landscape phone's view stopping at its door (the karaoke bar and a house), and the lift up Fukuoka
Tower with the key held down, its skip on the way down (an instant press, down and up with no hold), the deck by night and the ride's picture on both phones, the train ride's and the flight's pictures on the landscape phone (measured every frame: drawn 1:1, never squeezed, swaying by whole px), a turn on
Osaka's wheel (boarded by a bump, skipped, the key still held not boarding again), and debug mode (`debug-mode`, #555: `?debug`'s panel, a wallet and an item count typed into it with the keys never reaching the game, the cell under the mouse, a teleport to Sapporo, and a saved noclip doing nothing without `?debug`), and the progression (#542, #564: `prologue-start` a new player at home on a day of each trip, the prologue's cast, Checklist and Skip in the menu and the flight not yet; `prologue-menu-phone` the thirteen rows on a 667x375 phone; `prologue-landing` the gate's giver talked to, the gate, the flight with the friends aboard, the arrival page and the dated cast back; `pass-hokkaido` Sapporo ridden to with an empty pass on a devhouse 3 day while another region says why it is locked; `pass-pick` a slot spent on a locked row, ridden and kept, then a row with no slot; `pass-grant` a returning player's region granted; `pass-achievements` (#574) the Achievements list just after landing, opened from the menu with the keys: one entry a ladder, the hub's Explorer I before a locked region's rows, those before the complete, the prologue's Hellos complete, every text inside the window; `pass-pick-touch` the pick with two taps on an 844x390 phone). The returning player's default storage (`browser.js`) has a finished prologue and a full pass, so every other check plays the world open as before; `JOURNEY_DONE` gives a fresh profile the same. And the music (#579: `music-play` nothing before a key, then a playlist song heard on the sound manager's output, Song 3 in a konbini and the song resumed outside, a drink's track for as long as its effect and the song back where it paused, each track fetched once; `music-menu` the Music row with real keys, left a level down with the saved blob and the volume following, D back up, ENTER to 0 with no voice left and silence, and back, the bars inside the window; `music-phone-tap` a tap on a segment on an 844x390 phone sets that level). Every profile but those opens with the music at 0 (`browser.js`; `open({ music: true })` asks for it), so no other check downloads or hears a track. It prints `ok` / `FAIL <name> <evidence>` per check and ends `N/N checks passed`
(exit 1 on any failure; any console or page error is a failure). About 25 seconds.

The profiles (desktop, first-time, the two phones, the trip days) run one page at a time: a second page booting
on the same Chrome stalls the first one's frames, and a press or a tap that lands in a stalled frame is lost
(#238). Two pages at a time a run took about 25 seconds on a fast machine and 75-90 seconds under software
WebGL. One page at a time, in a Workshop container (headless shell 1248, software WebGL), a check took about
10 seconds at a 52-55 ms frame time when the suite had grown past 50 checks (#547), so there use
`REGRESS_TIME_SCALE` (below).

A run that has not finished after 80 seconds and 5 more for every check that has finished, or a check that takes
more than 25, is a failure: a stalled browser must not hang the queue. The run's limit grows with the checks, so
adding one does not eat into the others' time (a fixed 80 seconds, even stretched to 480, ran out partway through
the suite in a Workshop container: #547). On a slow machine (software WebGL on a loaded host, a Workshop container) see
"A slow machine" below.

It lives in the repo so that a change which deliberately alters behaviour updates the assertion in the same commit.
Update an assertion strictly; never loosen one to make it pass.

## Running it

Commands are from `gamev2/`.

- Needs: `playwright-core` where node finds it (`NODE_PATH=<dir>/node_modules`; the Workshop image has it), a
  Chromium playwright can launch, and `python3`. Neither browser part is vendored.
- `node tools/browser/regress.js` and `node tools/browser/smoke.js` with no `PORT` start this checkout's Chrome and a
  server for `gamev2/`, run, and stop what they started, also when they fail. One such run at a time in a checkout: the first to
  finish stops what the second is using (start the servers yourself, below, for several).
- **While working, run only the checks of your area**: `node tools/browser/regress.js <text> [<text> ...]` runs the
  checks whose name contains one of the texts (`regress.js train-ride station`), each page's first check (the one
  that boots it) and what a check reads from an earlier one (`NEEDS` in `only.js`; a check that says
  `need(x, 'needs <name>')` has a row there, and the unit tests hold the two together). Half a minute instead of the
  whole suite. Its first line says it is not the run to land on, and a text no check is named like fails the run.
  **Before landing: the whole suite, no texts.**
- For your own screenshots and play-throughs, or several runs: `node tools/browser/serve.js start` (prints
  `PORT=<port>`; run again, it reuses what is running and prints the same), then
  `PORT=<port> node tools/browser/smoke.js '?notitle=1&nointro=1&tod=night' shot.png`,
  `PORT=<port> node tools/browser/regress.js`, or a script of your own that requires `./browser`; with `PORT` set
  nothing is started or stopped. **Before you finish: `node tools/browser/serve.js stop`**, every time; it is safe
  when nothing runs.
- What `start` starts: ONE headless Chrome for this checkout, a playwright `launchServer` on `127.0.0.1` at `/pw`,
  on a port of the checkout's own (9400-9899, from its path: `checkoutPort` in `serve.js`), so two worktrees never
  run their pages on one Chrome and stall each other's frames
  (`host` is given: without it the server listens on IPv6 and `browser.js` cannot connect); each `open()` is its
  own isolated context. Launching a Chrome per script is slow and, with software WebGL, very heavy on the CPU.
  And `python3 -m http.server` on a free port. If the Chromium build `playwright-core` asks for is not under
  `$PLAYWRIGHT_BROWSERS_PATH`, the newest `chromium_headless_shell-*` there is launched, and where there is none at all, the installed Chrome (`channel: 'chrome'`). The pids and the port are
  in `gamev2-browser-serve-<chrome port>.json` in the system temp directory; Chrome's output is in the `.log` beside it.
- `stop` stops by those pids, and only a pid that is still that process. Never `pkill -f <name>`: the pattern
  matches the shell running it (exit 144). A Chrome that another checkout's server is still using is left running.
- `node tools/browser/chrome.js &` is the older, smaller way to start only this checkout's Chrome. It listens at the same address,
  uses playwright's own Chromium or else the newest one on disk, and `REGRESS_CHROME=<path>` picks the executable.
- To check the game as it is deployed (one script bundle, the JSON and images in packs: "Loading and the
  deploy build" in `docs/architecture.md`), build it and serve the build instead: `node tools/build_dist.js`,
  then `node tools/browser/serve.js start --dist` and its `PORT`. Do this for a change to what the game loads,
  to `index.html`'s script list or to the build. `window.GAME_BUILD` is set only in the built page.
- `CHROME_PORT` picks the Chrome's port instead of the checkout's own and `SERVE_STATE` moves the state file (`tools/tests/browser-serve.test.js`
  uses both).
- `smoke.js` is the smallest example: it boots the game and fails on any error.
- Screenshots go to `$SHOTS` (default: a folder in the system temp directory).

### A slow machine

On a slow machine (software WebGL, a loaded host) the game runs at fewer frames a second, and that is all it
does: the harness makes a slow run the same game in slow motion, so its answer does not change with the speed (#408).

- **Slow motion.** Phaser counts a frame longer than 200 ms as a stale shorter one and anything up to that as what
  it took, so a slow game used to skip ahead by a different amount every frame, and the harness's few frames a key
  fell into a different deadline each run. `slowMotion()` in `browser.js` (called by `ready()`) lowers that ceiling
  to 20 ms and gives the scenes a timestamp that moves by the same delta (`scene.time.now`, which the job's clock
  reads), so the game's clock goes by its frames: a 20 s shift is 1200 frames at any speed. At 60 frames a second no
  frame is over 20 ms and nothing changes. It reaches into Phaser 4.2.0's `TimeStep` (`_min`, `deltaHistory`, `callback`) and throws
  if they are gone; a Phaser upgrade must read `TimeStep.step` and `smoothDelta` again.
- **Two clocks.** Every wait in a check (`hold()`, `until()`, `idle()`, `press()`, `tap()`) goes through `waits.js`:
  it is true the moment its condition is, and over only when its time has passed on the wall clock **and** on the
  game's clock (the deltas of Phaser's `step` event). A loop that samples while a key is down uses `timer(page)`
  the same way. At full speed the two clocks are one. A game whose clock stands still for a check's time limit
  ends the wait with `the game stood still: <g>ms of its clock in <w>s`.
- **The key-up lands in time.** From the frame `hold()`'s condition is true until its key is up the game runs no
  steps (until()'s `freeze`), so a harness slower than the game's frames cannot let the key that started one step
  start another.
- **A check that times out ends its page**: the checks left on that page print `FAIL <name> not run: <first> timed
  out on this page` instead of running on a page the first one may still be driving.

What is left to the machine is how long it all takes, and `REGRESS_TIME_SCALE=<n>` is for that alone. It multiplies
the limits that guard against a stalled browser (and, in `career-shift`, the clock of the shift it plays): the 80 seconds for the whole run and the 5 it gains for each finished check, the 25 for one check, the 5 in
which a page must run two frames and the 30 in which a page must load. A number from 1 to 100; unset is 1; anything
else fails the run at once. The run's first line says when the limits are stretched, and the line before the tally,
`frame time: <mean>ms over <n> frames (17ms is full speed)`, says how slow the game ran: a run takes about
frame time / 17 ms as long as at full speed, so read the scale off it.

- Measured in a Workshop container (12 cores, headless shell 1248, software WebGL): with the host quiet, five runs
  in a row of `39/39 checks passed` at a 24 ms frame time in 121 to 126 seconds, so `REGRESS_TIME_SCALE=3` there.
  Later (#547), at a 52-55 ms frame time, the fixed run limit cut the run off after 29 checks at a scale
  of 3 and after 50 at 6, every check that finished passing; the limit has grown with the checks since.
  With every core kept busy (a `node -e 'for(;;);'` per core) the frame time was about 250 ms and a run took
  18 minutes at `REGRESS_TIME_SCALE=30` (10 was not enough): 37/39, failing `tower-lift-skip`
  (`spaceWentDownTooLateToTell`) and `phone-landscape-atrium-wall` (`dpadDidNotStepNorth`). There the harness
  itself is starved: a round trip to the page takes seconds, dozens of frames, and SPACE cannot go down within the
  35 frames of the ride the skip check allows; and a touch button holds its key for 90 ms of the wall clock (a
  `setTimeout` in `TouchControls`), so at four frames a second a tap can fall between two frames. Treat a run that
  loaded as no answer. Before this harness the same busy run failed `career-shift` and `occlusion-fade` and ran out
  of its 400 s at a scale of 5.
- A run that ends `the suite did not finish` or a check `timed out` is the machine: raise the scale. Any other
  failure is a real failure at any scale: no assertion is loosened and nothing is retried.
- Do not run the unit tests (`tools/test_game.js`) beside the regression: on one host they slow each other down.
- The limits and the variable are read in `limits.js`; `tools/tests/browser-regress.test.js` holds them and runs
  `waits.js` on a simulated page at frame times from 16 ms to 2.4 s.

`open()` options: `{ touch, mobile, width, height }` for a phone (a real key press there takes the touch controls
away, by design, until the next touch: add `&touch=1` to the URL to drive a phone with keys and keep them up), `{ now: '2027-02-20T12:00:00' }` to stub the clock,
`{ fresh: true }` for a first-time player. `hold(page, key, doneFn)` holds a key until the game state says it took
effect (at most its bound, on both clocks), then lets it go until the game has run two frames with it up. The game reads the keys once a frame: a fixed
short tap can be dropped when the frame rate dips, and a release shorter than a frame is never seen, so the next
press of that key is not a press. `frames(page)` is that wait by itself, for a script that sends its own key-up; a
tap on a touch button goes through `tap()` in `regress.js`, which waits for the button to let go of its key the
same way. Never put a fixed gap between two presses or taps. The one place a key is held for a fixed time is
`devhouseStair`: a room change does not let go of a held key, and `hold()` lets go the moment its condition is true,
which is the one moment a stair that bounces you between two floors cannot show. That loop, and the others that
sample while a key is down, run for a time on both clocks (`timer(page)`), never on `Date.now()` alone.

### The menu's cursor

`menu.js` moves the ESC menu's cursor (#252). The game reads its keys once a frame and moves the cursor when a key
goes down, so a key let go and pressed again between two frames was never up as far as the game saw, and the second
press moves nothing. On a slow machine a frame is longer than the 120 ms `hold()` leaves after a key: the menu checks
failed with `could not move the menu cursor to 9` or `{"couldNotReach":"Career","selected":4}`, the cursor one row
short.

- `menu.step(page, key)` is one press: down until the cursor has left its row, up until the game has run two frames
  with it up, and it returns the row the cursor is on then. `menu-entries` asserts on that row, one row a press.
- `menu.moveTo(page, row)` walks to a row the short way round, choosing the way again from where the cursor is
  after every press. It returns `{ at, rows }`; a check that could not get there fails with `rows`, every row the
  cursor was on, which shows a press that moved nothing (a row twice) or one that moved two.
- `menu.frames(page)` is the wait by itself, for the same key twice in a row through `press()` (ESC to open the
  menu, ESC to close it).

Do not hold a key until the cursor is on a row you worked out from the presses sent. `menu.js` takes the page as an
argument and needs no playwright, so `tools/tests/browser-regress.test.js` runs it against a page whose game is the
real `InputHandler` at frame times from 16 ms to 2.4 s.

### The online site (#559)

`node online/web/e2e.js` (from the repository root) is the online site's browser check: it builds the site for a
backend on a free port, serves it on another (so CORS is real), starts the Go backend with the mock GitHub
(`DEV_MEMORY=1 GITHUB_MOCK=1`; `$E2E_BIN`, else `go build`), and drives the login page, a sign-in, the locked
creator, a konbini purchase, a second device, a merge, an outage and a change of account on this folder's shared
Chrome, stopping what it started. `gamev2/docs/online.md` says what each step checks.

