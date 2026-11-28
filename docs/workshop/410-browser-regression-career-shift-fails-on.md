# 410: the browser regression's `career-shift` fails on a slow machine

Commit the implementation as `gamev2: ... (#410)`. Paths below are under `gamev2/`.

## Context

`tools/browser/regress.js` check `career-shift` plays a whole shift with real keys and presses one wrong
arrow in ticket 3. On a slow Workshop container it failed every run with `wrongKeyDidNotFailTheBuild`.

**The game is right; the check is wrong.** Reproduced in a browser (Chromium, software WebGL):

- At normal speed the wrong key fails the build and the check passes
  (`/work/media/410-career-miss-build-failed.png`; unchanged master, whole suite, `REGRESS_TIME_SCALE=4`:
  39/39 in 159 s in this container today).
- With every game frame made 100 ms longer (a busy loop on the scene's `preupdate`), unchanged master
  fails every time with the ticket's evidence, and it shows what happened:
  `{"wrongKeyDidNotFailTheBuild":{"state":"playing","at":0,"merged":2,...,"status":"",...,"money":5000}}`.
  `at` is 0: the miss was judged. `status` is empty: BUILD FAILED had been shown and had come down again.
- The line is up for `Career.FLASH_MS`, 600 ms of real time. `press()` holds the key until the expression is
  true, lets go, waits two frames and 120 ms (`hold()`), and only then evaluates the expression **again**
  and returns that. Timed: flash up at frame 204, seen at 208, key up at 210, flash down at 210 (673 ms),
  release over at 214, the second look reads `''`.
- It is the only expression in the check that is true for a moment; every other one is lasting state
  (`at`, `merged`, `state`). `tools/tests/career.test.js` already holds the game's rule (a miss shows
  BUILD FAILED, it is still up before `FLASH_MS`, down after).

With that assertion mended (prototyped), the same slow frames reach the **next** failure in the same
check: the shift's 20 s clock runs out before 17 real presses are through, and the check fails with
`arrowNotTaken ... "state":"result" ... "TIME'S UP"`.

| every frame stalled by | master | flash mended only | this design | this design, scale 1 |
|---|---|---|---|---|
| 0 | ok | ok | ok, 7.5 s | ok, 7.7 s |
| 100 ms | FAIL `wrongKeyDidNotFailTheBuild` | ok, 28 s | ok, 30 s | `timed out after 25s` |
| 150 ms | FAIL same | FAIL `TIME'S UP` | ok, 43 s | `timed out after 25s` |
| 200 ms | FAIL same | FAIL `TIME'S UP` | ok, 54 s | `timed out after 25s` |
| 300 ms | FAIL same | | ok, 79 s | `timed out after 25s` |

(`REGRESS_TIME_SCALE=4` except the last column; `career-shift` alone, on a prototype of the changes below.)

Outcome wanted: on a slow machine `career-shift` passes when the game is right, and on a fast one it
asserts at least what it does today.

## Approach

Two changes to the check, none to the game.

1. **Read the miss from the frames it was shown on.** The in-page helpers already count frames on which
   something momentary was up (`__t.seen.transition`, `__t.seen.fade`, in the `postupdate` listener).
   Add `__t.flashed`: for each thing the shift's status line says, the frames it said it. The check empties
   it, presses the wrong key until `at === 0 && __t.flashed["BUILD FAILED"] > 0`, and both halves are
   still true after the release, at any frame rate. The miss is judged in `scene.update` and `postupdate`
   comes after it, so the frame of the miss is always counted. Stricter than before, not looser: the
   after-the-miss assertion gains `state === 'playing'` and `at === 0`.
   - Not chosen: returning from `press()` whether the expression was true while the key was down. It
     changes what ~45 other presses assert, and it fails where a durable look passes (a frame longer
     than `hold()`'s 1500 ms).
2. **The shift's clock is a time limit, so `REGRESS_TIME_SCALE` stretches it too.** In the check's page,
   `Career.MIN_CLOCK_MS` and `Career.ARROW_MS` are multiplied by the scale before the lift opens the ready
   screen and put back in the check's `finally`. Unset (scale 1) the shift is the 20 s one, byte for byte.
   The check newly asserts that the shift started with the clock `Career.clockMs` gives.
   - This widens what the variable does (today: "the two time limits and nothing else"). It is the same
     idea, a limit a slow machine cannot meet, and no assertion changes with it. Without it the check
     still fails from about 150 ms a frame, with different evidence (see Risks).

Also, one line in `phone-landscape-touch`: its "rolling off the arrow was not a miss" look reads the status
line after three frames; it also asserts `__t.flashed` has no BUILD FAILED, which holds at any speed.

## Changes

### `tools/browser/regress.js`

- Line 8 of the header: `... it changes no assertion and no wait inside a check; career-shift stretches the
  clock of the shift it plays by it as well.`
- `install()`, beside `frames: 0, lag: null,`:

  ```js
  // frames, since it was last emptied, on which the shift's status line said each thing (BUILD FAILED /
  // MERGED). It is up for Career.FLASH_MS, less than a slow machine takes to let a key go: a check reads
  // what a press flashed from here, never from the line itself after the press (#410)
  flashed: {},
  ```

  and in the `postupdate` listener, after `T.frames++;`:

  ```js
  const job = s.career;
  if (job.state === 'playing' && job.statusText.visible && job.statusText.text) T.flashed[job.statusText.text] = (T.flashed[job.statusText.text] || 0) + 1;
  ```

- `career-shift`:
  - `kept` also keeps the two constants: `{ career, money, min: Career.MIN_CLOCK_MS, arrow: Career.ARROW_MS }`.
  - The `job` evaluate takes the scale and stretches first; it also returns the clock the shift must have:

    ```js
    const job = await page.evaluate((scale) => {
        // the shift's clock is a time limit: REGRESS_TIME_SCALE stretches it with the other two (README)
        Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;
        ...
        return { ..., len: level.len, clock: Career.clockMs(level.len, s.shop.buff('focus')) };
    }, SCALE);
    ```

  - `shown()` adds `clock: c.clockMs`; the `shiftStarted` assertion adds `&& first.clock === job.clock`
    (evidence `{ shiftStarted: first, clock: job.clock }`).
  - The miss:

    ```js
    missed = true;
    // BUILD FAILED is up for 600 ms and the key takes longer than that to let go on a slow machine: the frames it was shown on
    await page.evaluate('__t.flashed = {}');
    need(await type(BACK[row[i]], '__t.s.career.at === 0 && __t.flashed["BUILD FAILED"] > 0'), { wrongKeyDidNotFailTheBuild: await shown(), flashed: await page.evaluate('__t.flashed') });
    const failed = await shown();
    need(failed.state === 'playing' && failed.at === 0 && failed.merged === n && failed.seq.join() === row.join() && failed.money === first.money, { afterAMiss: failed, row });
    ```

  - `finally`, first thing in its evaluate: `Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;`.
- `phone-landscape-touch`: `work()` adds `failed: __t.flashed['BUILD FAILED'] || 0`; `__t.flashed = {}` is
  evaluated after the tap on A has started the shift (before the d-pad loop); the `rollingOffTheArrowWasAPress`
  condition adds `&& rolled.failed === 0` (keep `rolled.status !== 'BUILD FAILED'`).

### `tools/browser/README.md`, "A slow machine"

- First sentence: the variable multiplies the two time limits **and, in `career-shift`, the clock of the
  shift it plays** (17 real presses against the game's 20 s; `Career.MIN_CLOCK_MS` and `ARROW_MS` in that
  page, put back after), and nothing else.
- New bullet: something the game shows for a moment (the shift's BUILD FAILED / MERGED, 600 ms) is never
  the expression of a `press()`, `hold()`, `tap()` or `until()`: the key is let go later than that on a
  slow machine. `__t.flashed` counts the frames each was up; empty it before the press and assert on it (#410).
- New bullet: `career-shift` failing `arrowNotTaken` with `TIME'S UP` in its evidence is the shift's
  clock running out on a slow machine: raise the scale.

### `tools/tests/browser-regress.test.js`

Add `#410` to the header comment and one test, after the #252 source test it is modelled on:

```js
test("browser regression: the shift's BUILD FAILED is read from the frames it was up, and its clock is stretched with the limits (#410)", () => {
    const src = fs.readFileSync(path.join(GV2, 'tools', 'browser', 'regress.js'), 'utf8');
    // the status line is up for 600 ms: no press, tap or wait is on what it says now
    assert.deepStrictEqual(src.split('\n').filter((l) => /\b(press|hold|type|tap|until)\(/.test(l) && /statusText/.test(l)), []);
    assert.ok(src.includes('T.flashed[job.statusText.text]') && src.includes('__t.flashed["BUILD FAILED"] > 0'));
    // the shift's clock: stretched by the scale inside career-shift, and put back in the same check
    const from = src.indexOf("cleanly('career-shift'"), to = src.indexOf("cleanly('station-concourse'");
    const stretch = src.indexOf('Career.MIN_CLOCK_MS *= scale; Career.ARROW_MS *= scale;'), back = src.indexOf('Career.MIN_CLOCK_MS = k.min; Career.ARROW_MS = k.arrow;');
    assert.ok(from > 0 && from < stretch && stretch < back && back < to);
});
```

No change to `limits.js`, `browser.js`, `menu.js`, `src/`, or the line the run prints for a scale
(`browser-regress.test.js` pins it, and it stays true).

## Data and interfaces

None in the game. `REGRESS_TIME_SCALE` now also stretches the shift's clock inside `career-shift`
(documented in the README and `regress.js`'s header). `__t.flashed` is new in the regression's page helpers.

## Tests

From `gamev2/`: the five no-browser checks (`node tools/test_game.js` runs the new test; the other four
are untouched but must pass).

The browser regression: serve `gamev2/` (`python3 -m http.server 8001`), start one shared Chromium from a
script outside the repo (`require('playwright-core').chromium.launchServer({ host: '127.0.0.1', port: 9333,
wsPath: '/pw' })`), then `REGRESS_TIME_SCALE=4 PORT=8001 node tools/browser/regress.js`. All checks pass;
look at `regress_career_ready.png` (the terms line reads `80s` at scale 4, `20s` unset),
`regress_career_miss.png` and `regress_career_result.png` in `$SHOTS`.

Prove the fix on slow frames, with a change that is **not committed**: as the first line of
`career-shift`, `await page.evaluate(() => __t.s.events.on('preupdate', () => { const t = performance.now(); while (performance.now() - t < 100); }));`
(the listener then stays on that page, so stop reading at `career-shift`). Expect the table above:
before the change `wrongKeyDidNotFailTheBuild` with `"at":0` and `"status":""`; after it `ok` at scale 4
with stalls of 100, 150 and 200 ms. Say in the summary which of these were run.

## Risks and open questions

- **Not reproduced without the stall.** This container ran master 39/39 today, so the diagnosis rests on
  the stalled run giving the ticket's evidence exactly. If the ticket's container still fails after this,
  the new evidence (`flashed`, `at`) says which half is missing.
- **Change 2 is a judgement call.** If the owner wants `REGRESS_TIME_SCALE` to stay "two limits and nothing
  else", drop change 2 and its README and test lines; change 1 stands alone, and the check then passes to
  about 100 ms a frame and fails beyond with `TIME'S UP` evidence.
- At scale 4 and 300 ms stalls the check took 79 s of its 100 s: slower than that needs a higher scale.
- A frame longer than `hold()`'s 1500 ms loses a press in any check; that is the suite, #408.
- Outside this ticket, not changed: (a) the same `press()` calls wait on toasts, which last 1.8 s or more
  and have not failed; (b) below 5 frames a second Phaser caps the delta its timers get but not
  `time.now`, so the shift's clock text reaches `0.0s` while the shift goes on; (c) `Career.read` uses
  Phaser's `JustDown` alone, so an arrow pressed and let go between two frames is not a press in a shift
  (the #253 fix, `InputHandler.pressed`, was not applied there); read from the code, not played.
