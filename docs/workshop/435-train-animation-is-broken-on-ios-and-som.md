# 435: the train-ride picture is squeezed and jumps on phones and small windows

All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `ba2946db`.
The bug was reproduced and measured in Chromium (below); the fix was not prototyped.

## Context

The riding picture of a train ride (`TrainTravel.buildCutscene`, `src/TrainTravel.js:116`) is drawn wrong
wherever `UIScale` is active: any window under 1280x960 CSS px (a laptop's browser window, so "sometimes
macOS") and every phone or tablet. It is not a Safari bug: it is the same in Chromium at the same window size.

Cause. `UIScale.update` (`src/systems/UIScale.js:217-225, 304-310`) takes an overlay object whose bounds
cover the view for a full-screen dimmer and **stretches it back to exactly the view**
(`sx = W / (b.x1 - b.x0)`, `sy = H / ...`). The train's container is such an object, and its bounds are those of
its children: the car picture (1456k px wide, wider than the view), the six streaks that fly from `-140k` to
`W + 260k`, and the rumble that pushes the car past the bottom of the view when it is as tall as the view.
So the whole picture is squeezed to the view's width, by a factor that changes every frame with the streaks
and the rumble. The plane's cabin and the lift avoid it by answering `getBounds` with the view
(`src/AirTravel.js:160`, `src/ViewRide.js:215`); the train never got that line.

Measured on this branch (container scale as `UIScale` left it, sampled every frame of a ride):

| Window | Container scale x | y | What is seen |
|---|---|---|---|
| 1280x960, keyboard | 1 | 1 | right (`UIScale` inactive) |
| 1280x800, keyboard (laptop) | 0.786 to 0.879, changing | 1 | car narrowed, width and position jumping (`/work/media/435-before-train-laptop-two-frames.png`: two frames of one ride) |
| 1024x768, touch (tablet) | 0.779 to 0.879, changing | 1 | the same |
| 844x390, touch (landscape phone) | 0.4396 | 0.9938 to 1, changing | car at 44% width, 4x tall but 1.76x wide, height pulsing (`435-before-train-phone-landscape.png`) |
| 390x844, touch (portrait phone) | 0.4203 | 1 | car at 42% width (`435-before-train-phone-portrait.png`) |

The plane's cabin measured 1:1 and steady at 844x390 and 1280x800 (`435-reference-plane-phone-landscape.png`).

A second, smaller fault shared by both rides: the rumble / bob tweens `y` through fractions of a pixel on two
scaled images that rest on different fractions (`carTop + carH * 0.52` is 489.6). Phaser 4 rounds vertices
only for unscaled objects (`vertexRoundMode: 'safeAuto'`), so the GPU decides when each image steps a pixel:
the rider and the seat step on different frames, and which frame is the renderer's choice (a candidate for
"jumps a bit" that differs by browser).

Outcome: the train's car is drawn like the plane's cabin at every window size (at `2k`, never squeezed, steady),
both rides are built from the same blocks so they cannot drift apart again, and both sway by whole pixels.

## Approach

One new file, `src/Cutscene.js`, holds the blocks; `TrainTravel` and `AirTravel` build their pictures from
them, and `ViewRide` takes its backdrop from the same place (the `getBounds` rule then exists once, which is
what went missing here). Each ride keeps what is its own: the train its streaks, the plane its sky, clouds,
texts and tap zone, the lift everything but the backdrop. The `go()` sequences, curtains, timings, skip rules
and art do not change.

The pictures (`train-interior-wood`, `-metro`, `plane-interior`, each 728x240) are art saved at 2x and shown
at `2k`, `k` a quarter step from 1 to 2: one art pixel is `4k` = 4, 5, 6, 7 or 8 canvas px, whole at every
zoom, provided the picture sits on whole canvas px. So the blocks place everything on whole px and move the
sway in whole px, both images by the same step in the same frame.

## Changes

### `src/Cutscene.js` (new)

Header comment in the house style (what it is, who uses it, the `UIScale` rule and why, #435). Static
functions only, no top-level use of `Phaser` (the unit tests load it in a bare `vm`); ends with
`if (typeof window !== 'undefined') window.Cutscene = Cutscene;`.

```js
class Cutscene {
    /** TrainTravel.cutsceneScale, moved here with its comment; body unchanged. */
    static cabinScale(worldZoom, viewH, carH) { return Math.max(1, Math.min(worldZoom || 1, viewH / carH)); }

    /** Where a cabin picture picW x picH (as saved) goes in a W x H view: at 2k, centred, on whole canvas px. */
    static cabinFrame(worldZoom, W, H, picW, picH) {
        const k = Cutscene.cabinScale(worldZoom, H, picH * 2);
        const width = picW * 2 * k, height = picH * 2 * k;
        return { k, width, height, left: Math.round(W / 2 - width / 2), top: Math.round(H / 2 - height / 2) };
    }

    /** How far down the cabin is, whole canvas px, `value` (0..1) of the way into a sway of `px`. */
    static swayStep(value, px) { return Math.round(value * px); }

    /** The picture's container and dark surround: to UIScale a backdrop exactly the size of the view. { c, W, H } */
    static stage(scene) {
        const cam = scene.cameras.main, W = cam.width, H = cam.height;
        const c = scene.add.container(0, 0);
        c.setDepth(Cutscene.DEPTH);
        c.setScrollFactor(0);
        // (the comment now at AirTravel.js:156-159, plus: bounds taken from the children are wider than
        // the view, and change as they move, so UIScale squeezed the train's car by a new factor every frame, #435)
        c.getBounds = (out) => (out || new Phaser.Geom.Rectangle()).setTo(0, 0, W, H);
        c.add(scene.add.rectangle(0, 0, W, H, Cutscene.SURROUND).setOrigin(0, 0));
        return { c, W, H };
    }

    /** A stage and the cabin picture `key`, measured but not yet added (the plane's sky goes behind it). */
    static cabin(scene, key) {
        const { c, W, H } = Cutscene.stage(scene);
        const picture = scene.add.image(0, 0, key).setOrigin(0, 0);
        const f = Cutscene.cabinFrame(scene.uiScale && scene.uiScale.worldZoom, W, H, picture.width, picture.height);
        picture.setScale(2 * f.k).setPosition(f.left, f.top);
        return Object.assign({ c, W, H, picture, rider: null, seatY: 0, tweens: [] }, f);
    }

    /** Adds the picture, the seated player on `seatLine` (share of the car's height) and the sway. Returns the rider. */
    static seat(scene, cab, seatLine, sway) { ... }

    /** Fade the picture (and `extras`, its overlay texts) in. */
    static show(scene, c, extras = []) {
        c.setAlpha(0);
        scene.tweens.add({ targets: [c].concat(extras), alpha: 1, duration: Cutscene.FADE_IN });
    }
}
Cutscene.DEPTH = 3000;
Cutscene.SURROUND = 0x05060a;
Cutscene.FADE_IN = 220;
Cutscene.RIDER_SCALE = 1.5;    // of k
Cutscene.RIDER_CROP = 0.72;    // of the frame's height kept: legs cut at the cushion
```

`seat`:
- `cab.c.add(cab.picture)`.
- The rider exactly as both files build it now (`TrainTravel.js:161-169`, comments kept): the `down` sprite's
  `_frame_0`, origin `(0.5, 1)`, scale `RIDER_SCALE * k`, `setCrop(0, 0, frame.width, frame.height * RIDER_CROP)`,
  at `x = Math.round(cab.left + cab.width / 2)`, `y = cab.seatY = Math.round(cab.top + cab.height * seatLine)`.
  Added to `c`, stored as `cab.rider`.
- The sway, `sway = { px, ms, ease }`: one `scene.tweens.addCounter({ from: 0, to: 1, duration: sway.ms,
  ease: sway.ease || 'Linear', yoyo: true, repeat: -1, onUpdate })`. `onUpdate` takes
  `dy = Cutscene.swayStep(tween.getValue(), sway.px * cab.k)` and, when it differs from the last, sets
  `picture.y = cab.top + dy` and `rider.y = cab.seatY + dy`. Pushed to `cab.tweens`. No tween targets `y`.

### `src/TrainTravel.js`

- Delete `static cutsceneScale` (lines 104-112).
- `buildCutscene(trainKey, dir)` becomes: `const cab = Cutscene.cabin(scene, this.interiorKeyFor(trainKey))`;
  `Cutscene.seat(scene, cab, TrainTravel.SEAT_LINE, TrainTravel.SWAY)`; `this._cutTweens = cab.tweens`; the
  streak loop as it is (lines 140-154) with `c`, `W`, `k` from `cab`, `carTop = cab.top`, `carH = cab.height`,
  its tweens pushed to `this._cutTweens`; `this.picture = cab` (what is on screen, for whoever measures it, as
  `ViewRide.picture` is); `Cutscene.show(scene, cab.c)`; `return cab.c`. The streaks are now added after the
  rider; they do not overlap it (the band ends at 13% of the car's height, the rider starts at 32%). Keep the
  "at 2x ... in proportion with the world" comment (126-131) above the `cabin` call.
- `destroyCutscene`: also `this.picture = null`. Constructor: `this.picture = null`.
- After the class: `TrainTravel.SEAT_LINE = 0.52;` and `TrainTravel.SWAY = { px: 3, ms: 130 };` (the rumble,
  px at k = 1), each with a one-line comment.

### `src/AirTravel.js`

- `buildCutscene`: lines 152-170 become `const cab = Cutscene.cabin(scene, 'plane-interior')` and
  `const { c, W, H, k } = cab, carW = cab.width, carH = cab.height, carLeft = cab.left, carTop = cab.top;`
  (the names the sky code and `airports.test.js` use). The sky, stars, clouds, sea, `paint` and its counter
  stay as they are. `c.add(cabin)` and the rider and bob (lines 213-227) become
  `Cutscene.seat(scene, cab, AirTravel.SEAT_LINE, AirTravel.SWAY)`; `this._cutTweens` is the sky counter plus
  `cab.tweens`. Texts and tap zone unchanged. The last two lines become
  `Cutscene.show(scene, c, this._cutExtras.filter(o => o.type === 'Text'))`. Set `this.picture = cab`.
- `destroyCutscene`: also `this.picture = null`. Constructor: `this.picture = null`.
- `AirTravel.SWAY = { px: 2, ms: 1100, ease: 'Sine.easeInOut' };` beside `SEAT_LINE` ("barely moves: a slow
  bob, not a train's rumble").

### `src/ViewRide.js`

- `buildCutscene`: lines 209-216 become `const scene = this.scene, { c, W, H } = Cutscene.stage(scene);`.
  Nothing else: its layout, fade and motion are its own.
- The comment at 129 names `Cutscene.cabinScale`.

### `index.html`

`'src/Cutscene.js',` on the line before `'src/TrainTravel.js',` (between the `build:scripts` marks; the deploy
build reads the same list). `tools/play.js`, `studio/index.html` and `tools/test_game.js` load `TrainTravel.js`
only for its static rules and need no change.

### Docs

- `docs/trains-and-stations.md`: a short section "The riding pictures (`src/Cutscene.js`)" after the station
  interior: the blocks, the `UIScale` rule (`stage`) and what breaks without it, `2k` and whole pixels, the
  whole-pixel sway, that a new ride picture starts from `Cutscene.stage`. In "The flight" replace
  `TrainTravel.cutsceneScale` and the `getBounds` sentence with a pointer to it.
- `docs/architecture.md` File Structure: a `src/Cutscene.js` line beside `AirTravel.js`.
- `docs/hud-input-touch.md`, "Rules this puts on overlay code": one bullet - a full-view picture with parts
  running off the view is built on `Cutscene.stage`, or `UIScale` squeezes it to the view.
- `tools/browser/README.md`: name the two new checks in the opening list.

## Data and interfaces

No config, map, art or save changes. Code interface: `TrainTravel.cutsceneScale` is replaced by
`Cutscene.cabinScale` (same arguments and result); `trainTravel.picture` and `airTravel.picture` are new
(`null` when no picture is up).

## Tests

Unit, `tools/tests/cutscenes.test.js` (new; `load('Cutscene.js')` if undefined, as `airports.test.js` loads
its files):

1. `cabinScale`: the six cases of `trains-stations.test.js:122-130`, moved here (delete that test there).
2. `cabinFrame` with 728x240: at 1280x960 for world zoom 1, 1.25, 1.5, 1.75, 2 and at 612x960 for 1:
   `k` is the zoom, `width === 1456 * k`, `height === 480 * k`, `left` and `top` whole, `4 * k` whole,
   the car centred (`left + width / 2` within 0.5 of `W / 2`); an odd `W` (613) still gives a whole `left`.
3. `swayStep`: whole for 101 values of 0..1 at px 3, 3.75, 4, 6; 0 at 0, `Math.round(px)` at 1, never falling as
   `value` rises.
4. `stage` on a stub scene (`cameras.main` 612x960; `add.container` / `add.rectangle` returning objects that
   record `setDepth`, `setScrollFactor`, `setOrigin`, `add`): depth 3000, scroll factor 0, and
   `c.getBounds(out)` with a stub `out.setTo` answers `0, 0, 612, 960` whatever was added to it.
5. The three pictures are 2x art: every 2x2 block of `train-interior-wood`, `train-interior-metro` and
   `plane-interior` is one colour (`tools/png.js`), and each is 728x240.
6. One copy of each block, read from the source: `Cutscene.js` has the `c.getBounds = ...setTo(0, 0, W, H);`
   line; `TrainTravel.js`, `AirTravel.js` and `ViewRide.js` contain no `add.container(`, no `getBounds` and
   no `cutsceneScale`; the first two call `Cutscene.cabin(`, `Cutscene.seat(` and `Cutscene.show(` and
   contain no `yoyo`; `ViewRide.js` calls `Cutscene.stage(scene)`; `index.html` lists `src/Cutscene.js`
   before `src/TrainTravel.js`.

Updated in place, strictly: `airports.test.js:197-202` (the two source lines it holds are now in
`Cutscene.js`: assert `Cutscene.cabin(scene, 'plane-interior')` and
`Cutscene.seat(scene, cab, AirTravel.SEAT_LINE, AirTravel.SWAY)` instead; drop its `cutsceneScale` cases,
covered by 1); `views.test.js:386` (assert `Cutscene.stage(scene)`).

Browser, `tools/browser/regress.js`, two checks in the `phone-landscape` profile (844x390, touch). On
`master` the train's would fail (x scale 0.44):

- A helper that, before boarding, hooks the scene's `render` event and records, for every frame in which
  `owner.picture` is up with `picture.c.alpha === 1`: `sx = c.scaleX * ui.zoom`, `sy = c.scaleY * ui.zoom`,
  `x = ui.offsetX + c.x * ui.zoom`, `y = ui.offsetY + c.y * ui.zoom` (`ui = scene.uiScale`), `k`,
  `picture.scaleX`, `picture.y - top`, `rider.y - seatY`. Read after the ride; unhook.
  (Hooked first because a train's picture is up for 1.8 s: a wait that starts sampling mid-ride can miss it
  on a slow machine.)
- `phone-landscape-train`: board as `train-ride` does (share its boarding in a helper), ride to the end.
  Needs: at least 10 samples; in every one `sx` and `sy` within 1e-6 of 1 and `x`, `y` within 0.01 of 0;
  `k === 2` and the picture's scale `2 * k`; the two sway offsets equal, whole and within
  `0..Math.round(TrainTravel.SWAY.px * k)`; at least two different offsets over the ride; then `train-ride`'s own ending
  (on the destination platform, nothing left behind, `picture` null). Screenshot `regress_phone_train.png`
  while the picture is up (`until(..., { freeze: true })`, then `thaw`).
- `phone-landscape-flight`: at an airport's `arrive` cell bump the gate (the neighbour with
  `interactionAt(x, y, 'flights')`), ENTER on the board, the same samples and needs (the bound from
  `AirTravel.SWAY`; no "two different offsets", the bob is slow and the flight is skipped), then a real tap to skip once `AirTravel.canSkip`, and
  the player on the other airport's `arrive` with no overlay, tween or curtain left and `picture` null.
  Screenshot `regress_phone_flight.png`.

Run, from `gamev2/`:

- While working: `node tools/test_game.js cutscenes airports trains views build`.
- Once before committing: `node tools/test_game.js`, then (not beside it)
  `REGRESS_TIME_SCALE=3 node tools/browser/regress.js`, then `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`.
- By eye (`node tools/browser/serve.js start`, `stop` when done): a train ride and a flight at 1280x960 and
  1280x800 (keyboard), 844x390 and 390x844 (`?touch=1`, touch context), screenshots mid-picture to
  `/work/media/` and compared with the `435-before-*` ones: the car the same proportions as at 1280x960
  (`435-reference-train-desktop-1280x960.png`), filling the height on the landscape phone, the rider on the
  bench, lift and wheel pictures unchanged (`tower-lift`, `wheel-ride`, the two phone lift checks).

## Risks and open questions

- Safari was not available. The fault is in the game's layout, reproduces in Chromium at the reported
  devices' window sizes and matches both symptoms; if Safari still misbehaves after this, it is another
  fault and needs a recording.
- The sway now steps whole pixels (train 0..3 px at k = 1, plane 0..2). At whole scales that is what the
  screen already showed; the plane's bob is 1 px steps about every 0.4 s as before.
- Positions are rounded to whole px: at the usual view sizes nothing moves except the rider's rest, 489.6 to
  490 at k = 1.
- The rider's scale stays `1.5k`: its pixels are uneven at k = 1.25 and 1.75 (tablet zooms), as today.
- Turning the phone during a picture stretches it until the ride ends (the `getBounds` answer is the view it
  was built for); already true of the flight and the lift, not changed here.
- The regression gains two rides (about 5 s and 3 s of game time).
