# Design: a browser regression that gives the same answer on a slow machine, and a committed way to start its Chrome (#408)

## Context

Under Workshop, `REGRESS_TIME_SCALE=3..5 PORT=8000 node gamev2/tools/browser/regress.js` (38 checks, software
WebGL) fails a different set of checks on every run of an unchanged commit (`career-shift`,
`station-concourse`, `occlusion-fade`, `tower-lift-skip`, `wheel-ride`, `seats`) or runs out of its 240 s or
400 s. `node tools/test_game.js` was once seen "hung" past 30 minutes. Starting the Chrome is improvised each
time: nothing in the repo launches it, the image's playwright-core may want a Chromium revision that is not
on disk, and `launchServer` binds to IPv6 while `browser.js` connects to `127.0.0.1`.

What the investigation found (**by reading the code and Phaser 4.2.0, and by timing the unit tests; the design
stage has no browser, so the regression's failures were not reproduced**):

- **The waits inside a check are wall-clock; the game is not.** `hold()`, `until()`, `idle()`, `press()`,
  `tap()` and three hand-written loops give the game 200 ms to 14 s of wall time, sized for 60 fps. The game
  moves on Phaser's smoothed delta (`TimeStep.smoothDelta`), which is not wall time on a slow machine: for
  120 frames after every boot or focus (`panicMax`) a frame counts at most 16.7 ms, and a frame longer than
  200 ms (`fps.min` 5) is thrown away for a stale value. So at 5 to 20 fps the game's clock runs slower than
  the wall, by a factor that changes with the host's load, and a wait that is ample at 60 fps expires before
  the game has had the frames it needs. Which wait expires is chance: a different check each run.
  `REGRESS_TIME_SCALE` stretches only the run and check limits, so it cannot help, and every wait that
  expires spends its whole bound, which is what uses up the 240 s.
- **The reverse, where the game sets the deadline.** After the first 120 frames a slow frame counts up to
  200 ms, while one harness key press costs several frames whatever their length. `tower-lift-skip` needs
  SPACE down within `skipAfter` (700 ms of ride clock, 3.5 such frames) after a `hold()` that takes at least
  three; `career-shift` needs about 18 presses inside a 20 s shift (100 such frames); `wheel-ride` needs a
  screenshot and two reads inside half a ride.
- **A check that times out keeps driving its page** (`check()` only stops waiting for it), so its remaining
  presses land in the checks after it on that page: more failures that differ per run.
- **The unit tests are slow, not hung**: 661 s and 637 s here on an idle Workshop container (598 passed; the
  docs say "about 90 s"), 502 s of it in 19 tests that run a Python generator or `play.js check` in a temp
  copy (the longest 77 s). The host is shared (load average 8 to 22 on 12 cores with nothing else running in
  the container); beside a software-WebGL page 30 minutes is plausible. The runner prints no times, and most
  of the tests' `spawnSync` calls have no timeout, so a real hang would look the same.
- **The image** (playwright-core against the Chromium revisions in `/opt/ms-playwright`, the host's load) is
  outside the repo. The code can pick an executable that exists and bind to the right address.

Intended outcome: on an unchanged commit the regression prints `N/N checks passed` run after run in a
Workshop container, with no assertion loosened and no retry; when the machine is too slow for the limits it
says exactly that; one committed command starts the Chrome; the unit tests say where their time goes and
cannot hang.

## Approach

1. **Every wait is bounded on two clocks.** A wait of `ms` succeeds the moment its condition holds, as now,
   and gives up only when `ms` have passed on the wall clock **and** on the game's clock (the sum of the
   deltas Phaser hands the game, read from its `step` event). At 60 fps the two are the same and nothing
   changes. On a slow machine the game gets the game time the bound always meant, and no more: it is the same
   assertion. Waits that must see nothing happen (`hold(page, key, 'false', 200)`) last at least as long in
   game time as on a fast machine, so they are stricter, not looser.
2. **Slow motion on a slow machine.** Each page the harness boots sets Phaser's ceiling on one frame's
   delta, `game.loop._min`, from 200 ms to 20 ms. A frame longer than that then counts as a frame the game
   already had (at most 20 ms; 16.7 ms in practice), so the game's clock is tied to its frames: a shift is
   1200 frames and `skipAfter` 42 at any speed, and the harness's few frames per key always fit. At 60 fps no
   frame is over 20 ms and nothing changes. It is set by the harness, not the game: `src/` is untouched.
3. **`REGRESS_TIME_SCALE` stays the one manual knob, for limits that are about the machine only**: the run,
   a check, and now also the stall and page-load guards (2 frames in 5 s, the page ready in 30 s, the loader
   gone in 5 s). The run prints its mean frame time so the right value can be read off. Auto-scaling was
   considered and left out: unset must keep meaning 80 s, so a stalled browser cannot hang a queue.
4. **A check that times out ends its page**: the checks left on that page are reported `FAIL ... not run`
   instead of being run against a page another check is still driving.
5. **`tools/browser/chrome.js` starts the shared Chrome** on `127.0.0.1:9333`, with playwright's own Chromium
   when it is on disk and the newest one under the browsers folder when it is not, and says which.
   Playwright already passes `--enable-unsafe-swiftshader`; no GL flag is added.
6. **`test_game.js` prints how long a slow test took and bounds every child process**; the docs get the
   measured times and say not to run the unit tests while the regression is running.

Not done: retries, longer fixed waits, virtual time through CDP (cannot be tried blind), any change to an
assertion or to `menu.js` (its `step()` reads the row after the press and passes at 2.4 s frames already).

## Changes

All paths under `gamev2/`.

### `tools/browser/limits.js`

`limits(env)` also returns `stallMs: 5000 * scale` and `loadMs: 30000 * scale` (constants `STALL_MS`,
`LOAD_MS` beside the other two, exported). Errors and the rest unchanged.

### `tools/browser/waits.js` (new)

No dependency but `./limits` (read inside the functions, never at load: `regress.js` reports a bad scale
itself). The page is an argument, as in `menu.js`, so the unit tests run it on a simulated page.

- Page side, installed on first use when `window.game` exists: `window.__waits = { game: 0, frames: 0,
  since: performance.now() }`, added to by `game.events.on('step', (time, delta) => ...)`. With no game on
  the page, waits are wall-clock only.
- `until(page, expr, ms)`: `expr` is a string, or a function taken as `(${fn})()`. One
  `page.waitForFunction` polled every animation frame (so a state that lasts a few frames is seen, as today)
  whose predicate is true when `expr` is, and reports "over" when `performance.now()` and `__waits.game`
  have both advanced by `ms` since its first poll (the predicate takes its own start values, so `hold()`
  gains no round trip between the key going down and the first poll). Returns `true` / `false`. If
  `limits().checkMs` of wall time pass first it throws `the game stood still: <g>ms of its clock in <w>s`:
  a stalled page ends a wait with evidence instead of holding it.
- `timer(page)`: `{ over(ms) }`, true when both clocks have advanced `ms` since `timer()` was called; the
  same throw. For the loops that sample while a key is down.
- Exports `{ until, timer }`.

### `tools/browser/browser.js`

- `open()`: the connect error, when it is `ECONNREFUSED`, ends `: no Chrome at ws://127.0.0.1:9333/pw
  (start it: node tools/browser/chrome.js)`; any other error is passed on as it is (the stub test's
  `stub: no browser` stays). `page.setDefaultNavigationTimeout(limits().loadMs)`.
- `ready(page)`: timeout `limits().loadMs`; then `slowMotion(page)`.
- `slowMotion(page)` (new, exported, with `SLOW_FRAME_MS = 20`): in the page, throw
  `Phaser's TimeStep has no _min: the slow-motion hook needs another look` unless
  `typeof game.loop._min === 'number'`; else `game.loop._min = Math.min(game.loop._min, 20)`.
- `frames()`: timeout `limits().stallMs`, and its message says that time (`... in 5s` unscaled, as now).
- `hold()`: `await until(page, done, ms)` in place of the `waitForFunction` and its `try`; the rest as it is
  (key up, then 120 ms and `frames(page)`).
- Exports add `until`, `timer`, `slowMotion`.

### `tools/browser/regress.js`

No assertion changes. Only how long things are waited for:

- `until` is `browser.js`'s. `idle(page, ms = 5000)` is `until(page, '__t.idle()', ms)` and throws
  `not idle after <ms>ms` when false (callers rely on the throw). `boot()`: the loader wait uses `stallMs`.
- Line 1457 (`__t.idle() && __t.npcs().every(...)`, 4000): through `until`, throwing as `idle` does.
- The three `for (const t0 = Date.now(); Date.now() - t0 < X;)` loops (`devhouseStair` 3000, `tower-lift`
  14000, `wheel-ride` 1200) become `for (const t = await timer(page); !(await t.over(X));)`; bodies,
  `break`s and the 100 ms sleeps unchanged. After this the file has one `waitForFunction(` (the loader) and
  no `Date.now() - t0`.
- `check()` returns whether it timed out. `cleaner` remembers the first check that did on its page; every
  later check on that page is recorded and printed `FAIL <name> not run: <first> timed out on this page`
  without calling its body. The total stays the same.
- Frame time: `cleaner` reads `__waits` after each check and keeps the latest `{ frames, ms }` per page; the
  run prints `frame time: <mean>ms over <n> frames (17ms is full speed)` before the tally line, and before
  the deadline's `FAIL` line, when any frames were counted (the stub runs count none, so their pinned output
  is unchanged).

### `tools/browser/chrome.js` (new)

`node tools/browser/chrome.js` starts the shared Chrome and stays up until SIGINT / SIGTERM (then closes it).

- If `http://127.0.0.1:9333/` already answers, print `Chrome already at ws://127.0.0.1:9333/pw` and exit 0.
- `chromium.launchServer({ port: 9333, host: '127.0.0.1', wsPath: 'pw', executablePath })`. `executablePath`
  is `$REGRESS_CHROME` when set (an error if it is not a file); otherwise none, and when that launch fails
  with `Executable doesn't exist`, `find()`.
- `find(roots)` (exported; the file requires playwright-core only inside its main, so tests can load it):
  in `$PLAYWRIGHT_BROWSERS_PATH`, `/opt/ms-playwright`, `~/.cache/ms-playwright`, the highest-numbered
  `chromium_headless_shell-<n>`, else `chromium-<n>`, and in it the first file named `headless_shell`,
  `chrome-headless-shell` or `chrome` at most two folders down. None: an error naming the folders searched.
- Prints `Chrome <path, or "playwright's own"> at ws://127.0.0.1:9333/pw (pid <n>)`.

### `tools/test_game.js`

- Before the test files are loaded, wrap `child_process.spawnSync` so a call without a `timeout` gets
  `SPAWN_MS = 600000` (the caller's own wins). A child that hangs fails its test by name after 10 minutes.
- A test that took 5 s or more prints `ok   <name> (<n>s)` (and the same after a `FAIL` name). The last line
  is unchanged.

### Tests: `tools/tests/browser-regress.test.js`, `tools/tests/browser-harness.test.js`

Listed under Tests.

### Docs

- `tools/browser/README.md`: "Running it" starts Chrome with `node tools/browser/chrome.js` (what it picks,
  `REGRESS_CHROME`, stop it with its pid) and serves with `python3 -m http.server 8000 --bind 127.0.0.1`.
  "A slow machine" is rewritten: the two clocks, slow motion (a slow run is a slower game, so the run takes
  about frame time / 17 ms as long), what the scale now covers, the frame-time line, the measured Workshop
  figures and the scale to use there, `not run`. The sentence that the waits inside a check "stay as
  written" goes; "has not been timed yet" is replaced by the figures. The `hold()` paragraph says its bound
  is on both clocks and that loops use `timer()`.
- `docs/working-on-issues.md` section 4: the unit tests' time on a fast machine and in a Workshop container
  (measured), not to run them while the regression runs, the launcher, the scale to use under Workshop.
- `docs/tools-play-test-studio.md`: the runner's times and the 10-minute bound on a child.

## Data and interfaces

- New environment variable `REGRESS_CHROME` (path of the Chromium to launch), read by `chrome.js` only.
- `REGRESS_TIME_SCALE`: same values and first line; it now also multiplies the stall and page-load guards.
- `limits()` gains `stallMs`, `loadMs`; `browser.js` gains `until`, `timer`, `slowMotion`.
- New output lines: `frame time: ...` and `FAIL <name> not run: ...` from `regress.js`; `(<n>s)` after a
  slow test's name from `test_game.js`. Nothing parses either tool's lines (`checks.yml` uses the exit code).
- No change to `src/`, `config.json`, maps, art or the deploy. No rooms touched.

## Tests

Unit tests (no browser), in the two existing files:

1. `limits({})` is `{ scale: 1, deadlineMs: 80000, checkMs: 25000, stallMs: 5000, loadMs: 30000 }`, and
   scaled by 3.
2. `waits.until` on the simulated page (extend it so expressions can read `window.game`, `window.__waits`
   and `performance.now()`, its virtual clock; the game's delta per frame is `min(frame, 20)`), at frames
   of 16, 100, 400, 1200 and 2400 ms: a condition that comes true after 1000 ms of game time is `true`
   under a 1500 ms bound at every frame time; one that never does is `false`, and both clocks have then
   advanced at least `ms`; a game whose clock stands still throws `the game stood still`; a page with no
   game gives up after `ms` of wall time. `timer().over` the same way.
3. `chrome.find` over a temp tree: the highest revision, the headless shell before `chromium-<n>`, both
   file layouts, and the error when there is none.
4. Text pins, strict: `regress.js` has exactly one `waitForFunction(` and no `Date.now() - t0`; `hold()`
   calls `until(` and still `frames(page)` after `page.keyboard.up(key)`; `ready()` calls `slowMotion(`;
   `chrome.js` passes `host: '127.0.0.1'`, `port: 9333`, `wsPath: 'pw'`; `cleaner` has `not run:`. The
   existing pins (first line when scaled, the stub outputs, `menu.js` at five frame times) pass unchanged.

With the browser (Implementation has one), from `gamev2/`:

5. **Before changing anything**, start Chrome and the server by hand and run the unchanged suite three
   times at `REGRESS_TIME_SCALE=5`. Keep the output and `smoke.js`'s fps. Expected: failures that differ, at
   well under 60 fps. If the frame rate is near 60 and it still fails, the cause above is wrong: follow the
   evidence, keep to the rules here (no loosened assertion, no retry), and say so in the summary.
6. After the change: `node tools/browser/chrome.js &`, the server, then **five runs in a row** that each end
   `N/N checks passed`; then two more with every core kept busy (one `node -e 'for(;;);'` per core, stopped
   afterwards) at a scale read from the frame-time line. In one of them read `game.loop.delta` over 300
   frames: never above 20.
7. Put the measured run times, frame times and scale in the README and `working-on-issues.md`.
8. A failure that survives is treated one at a time: a wall-clock wait that was missed goes through
   `until` / `timer`; anything that is the game misbehaving at a low frame rate is reported in the summary,
   not hidden.
9. `node tools/test_game.js` (expect about 11 minutes here; time it with Chrome stopped and write that
   down), `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
   `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`. Stop Chrome, the server and
   the busy loops before returning.

## Risks and open questions

- **The cause is derived, not observed.** Step 5 is there to confirm it before the fix is built on it.
- **`game.loop._min` is a private field** of Phaser 4.2.0 (pinned by the SRI hash in `index.html`).
  `slowMotion()` fails loudly if it is gone; a Phaser upgrade must re-read `TimeStep.smoothDelta`.
- **A slow run gets slower**: the game no longer skips ahead on long frames, so wall time grows with frame
  time (a 4.5 s lift is 270 frames: 27 s at 10 fps). The scale must cover it; the frame-time line and the
  README say how. If the Workshop host is so loaded that a run takes many minutes, that is the image's
  capacity, not something the suite can fix.
- **Game code on the wall clock** (`scene.time.now` in Career's display, AirTravel and DrinkingGame,
  `Date.now` in TrafficLights and Shop, the touch controls' 90 ms timer) does not slow down with the game.
  No check is known to compare the two; step 8 covers one that turns out to.
- **A fast machine cannot be tried in the container.** By construction nothing changes at 60 fps (no frame
  over 20 ms, both clocks equal); the first run by hand on a fast machine should be watched.
- **The unit tests' 11 minutes** are the generator tests on a shared host; making them faster is not part of
  this ticket. The image's playwright-core and Chromium revisions should match; `chrome.js` only copes when
  they do not.
