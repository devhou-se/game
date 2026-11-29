# Portrait phone: a key press shrinks the game to a band (#509)

Checked against `master` at `13f088a6`; paths are under `gamev2/` unless they start with `docs/workshop`.
Read from the code. One browser run reproduced the report (screenshots with the ticket); nothing was built.

## Context

Reproduced at 390x844 (`open({ touch: true, mobile: true, width: 390, height: 844 })`, `?notitle=1&nointro=1`):

| | canvas (CSS px) | controls | `Viewport.current.mode` | world zoom, view width |
|---|---|---|---|---|
| at boot | 816x612 at (-213, 0) | shown | `portrait` | 1, 612 |
| after one real `ShiftLeft` press | 390x292.5 at (0, 275) | hidden | `none` | 2, 1280 |
| after one real touch | 816x612 at (-213, 0) | shown | `portrait` | 1, 612 |

So the shop door has nothing to do with it: the walk to the door was done with a real key. Two things happen,
and only the second is a bug.

1. **The controls go.** `TouchControls._watch` hides them on any trusted game key outside a text field. That
   is the documented rule ("touch in use, not touch available", #116), and the next touch anywhere brings
   them back, so nobody is left without controls.
2. **The canvas collapses.** `Viewport.apply` passes "controls shown" to `Viewport.layout` as `touch`, and the
   portrait layout (canvas fills the height above the controls, sides cropped) is only reached when `touch`
   is true. Without it a portrait window gets the whole 4:3 canvas across its width: a 292 px band on an
   844 px screen. In landscape nothing like it happens, because there the canvas is the same size with and
   without controls (the "controls never cost the canvas" rule).

Who meets this: a keyboard paired with a phone or tablet held upright, and every browser script that presses
real keys in a phone context without `&touch=1` (how #470's agent found it; the regression's own phone
profiles pass `touch=1`, which pins the controls).

Outcome: on a phone or tablet in portrait, a key press takes the controls away and **the canvas stays exactly
where it is**; the strip under it is empty until the next touch puts the controls back in it.

## Approach

**The input policy does not change; the portrait layout stops depending on it.** A phone or tablet
(`touchFirst()`, or `?touch=1`) gets the portrait layout whether or not its controls are up. With the controls
away the layout is the very same object (same canvas rectangle, same `crop`, `mode: 'portrait'`), so nothing
moves, no camera is re-laid and `UIScale` hears no change; hints still reword to the keyboard, as designed.

"Is this a phone or tablet" is decided once per session in `TouchControls` (it already is, twice: the
constructor and `UIScale.handheld()`), kept as `touchControls.handheld`, and handed to `Viewport` as a static,
because `Viewport.apply(game)` is also called from `game.js`, which has no scene.

The close alternative, **keys never hide the controls on a touch-first device**, is one line in `_watch` and
needs no `Viewport` change. Not chosen: a tablet with a keyboard case would then always have the controls
over the canvas's corners and touch-worded hints while typing, which is what #116 took away; and it would
make the input rule differ by device. The other variant, letting the canvas grow into the empty strip
(668 px instead of 612 at 390x844), makes the picture and all three cameras jump on every switch for 9%.

## Changes

### `src/systems/Viewport.js`

- `layout(winW, winH, touch, handheld)`: a fourth, optional argument, "a phone or tablet" (see the static).
  - line 54, `if (!touch) return l;` becomes `if (!touch && !handheld) return l;`
  - directly after the portrait block (after line 86), add `if (!touch) return l;` with a comment: only the
    portrait canvas is kept for a handheld whose controls are away; in landscape the canvas is the same size
    either way and nothing is reserved (no insets, `mode: 'none'`, as now).
  - the portrait block itself is unchanged, so `layout(w, h, false, true)` deep-equals `layout(w, h, true)`
    wherever the latter is `portrait`.
- `apply()`: `Viewport.layout(window.innerWidth, window.innerHeight, !!controls, Viewport.handheld)`. The
  `--tc-scale` line stays guarded by `controls`.
- New static beside `Viewport.current`:
  ```js
  /** Is this a phone or tablet? Set once by TouchControls: in portrait its canvas is the same with the controls up or away. */
  Viewport.handheld = false;
  ```
- Header comment: under `portrait`, one sentence saying a phone or tablet keeps this canvas while a key press
  has its controls away (the strip under it is empty until the next touch), and that `layout`'s `handheld`
  is what asks for it.

### `src/systems/TouchControls.js`

- Constructor, after `this.forced = ...`:
  ```js
  // a phone or tablet, or ?touch=1: decided once, for the session (UIScale.handheld and Viewport read it)
  this.handheld = this.forced || TouchControls.touchFirst();
  Viewport.handheld = this.handheld;
  ```
  and the last line becomes `this.setEnabled(this.handheld);`. `Viewport.handheld` must be set before
  `setEnabled`, which calls `Viewport.apply`.
- `_watch` and `setEnabled` are not changed.
- Header comment, after "a real press of a game key hides them again": on a phone or tablet held upright the
  canvas stays as it is while they are hidden (#509).

### `src/systems/UIScale.js`

- `handheld()` reads the one decision instead of making it again (same value, so no behaviour change):
  ```js
  handheld() {
      const tc = this.scene.touchControls;
      return !!(tc && tc.handheld);
  }
  ```
  Drop the `_handheld` cache; keep the doc comment, naming `touchControls.handheld` as where it is fixed.

### Docs

- `docs/hud-input-touch.md`:
  - table, row "portrait phone / tablet", controls column: add "; a key press (a keyboard paired with it)
    takes them away until the next touch and the canvas stays as it is".
  - "Canvas layout" bullet: `Viewport.layout`'s fourth argument and `Viewport.handheld` (set once by
    `TouchControls`): a phone or tablet in portrait gets the `portrait` canvas with its controls up or away;
    a mouse-and-keyboard portrait window is still the whole canvas across its width.
  - "Three layers" bullet: `uiScale.handheld()` is `touchControls.handheld`.
  - "Touch in use" bullet: `touchControls.handheld` (a finger is the main pointer, or `?touch=1`; fixed for
    the session) next to `enabled` (on screen now); the rule "never test for touch capability anywhere else"
    stays.
  - "Testing" bullet: in a phone context a real key press takes the controls away, by design; add `&touch=1`
    to drive a phone with keys and keep them on screen (the regression's phone profiles do), or use touches.
- `tools/browser/README.md`: the same sentence where `open()`'s `{ touch, mobile, width, height }` is
  described, and "a key press on the portrait phone" in the opening list of what `regress.js` covers.
- `docs/working-on-issues.md`, section 5, the "landscape phone (844x390, touch)" bullet: "with `&touch=1`
  when you drive it with keys".

## Data and interfaces

No config, save or asset change. Code interfaces: `Viewport.layout` gains an optional fourth argument
(existing three-argument callers, the tests included, behave as before), `Viewport.handheld` (static) and
`touchControls.handheld` (instance) are new, `UIScale._handheld` goes.

## Tests

### Unit: `tools/tests/touch-input.test.js`, one new test

`'a key on a portrait phone takes the controls away and leaves the canvas where it was (#509)'`:

- Pure layout: `layout(390, 844, false, true)` and `layout(768, 1024, false, true)` deep-equal
  `layout(…, true)` (and `mode === 'portrait'`); `layout(844, 390, false, true)` and
  `layout(1024, 768, false, true)` deep-equal `layout(…, false)` (no insets, `mode === 'none'`);
  `layout(390, 844, false).width === 390` still (a desktop window that happens to be tall);
  `layout(390, 844, true, true)` deep-equals `layout(390, 844, true)`.
- Wiring, with the real constructor on stubs (all restored in a `finally`, so `--reverse` still passes):
  `window.addEventListener` capturing the `touchstart` and `keydown` handlers, `window.innerWidth/innerHeight`
  390x844, `navigator.maxTouchPoints = 5` and `matchMedia` matching `(pointer: coarse)`, `ctx.document =
  { getElementById }` returning a stub root `{ style: { display: '', setProperty() {} } }` for
  `'touch-controls'`, `TouchControls.prototype._build` replaced by `function () { this.root = root; }`, and
  `scene = { game: { canvas: { style: {} } }, events: { emit() {} } }`. Then:
  - `new TouchControls(scene)`: `handheld`, `enabled` and `Viewport.handheld` are true; the canvas style is
    `816px` x `612px`, top `0px`.
  - the `keydown` handler with `{ isTrusted: true, code: 'ArrowUp', target: {} }`: `enabled` false, root
    `display: 'none'`, the canvas style object deep-equals what it was, `Viewport.current.mode === 'portrait'`.
  - the `touchstart` handler: `enabled` true, style unchanged.
  - with `matchMedia` matching nothing (a touchscreen laptop) a new instance has `handheld === false` and
    sets `Viewport.handheld` false.
  - restore: `_build`, `Viewport.handheld = false`, `Viewport.current`, `delete ctx.document`, the `window`
    and `navigator` stubs.

### Browser: `tools/browser/regress.js`, one new check on the `phone-portrait` profile

`phone-portrait-keys`, after `phone-portrait-lift`:

1. `boot(page, url(QUIET))`, without `touch=1`, and wait for the player to be in view as the boot check does.
2. Read `{ canvas rect (rounded), touchControls.enabled, the root's computed display, cameras.main.width and
   zoom, Viewport.current.mode, __t.onScreen() }`. Need: controls on, `mode === 'portrait'`.
3. `press(page, 'ShiftLeft', '!__t.s.touchControls.enabled')` (a game key that does nothing by itself). Need:
   it returned true, the root is `display: none`, and canvas rect, view width, zoom and mode are **equal** to
   step 2; the player is visible, in view and in the window. Screenshot `regress_portrait_keys.png`.
4. One `step()` with a real key in `__t.wayOut()`'s direction: the player moved one cell, canvas still equal.
5. `page.touchscreen.tap` in the strip under the canvas (for example 195, 800: no control is there while
   they are hidden), `until(page, '__t.s.touchControls.enabled')`. Need: controls back, pad under the canvas
   (the boot check's `controlsNotUnderTheCanvas` test), canvas equal to step 2, no errors.

Without the fix step 3 fails on the canvas rect (`[0, 275, 390, 568]`).

### What to run (from `gamev2/`)

- While working: `node tools/test_game.js touch-input hud-phone occlusion-camera japan-map energy`
  (everything that calls `Viewport.layout` or `UIScale`).
- Once before committing: `node tools/test_game.js`, then `REGRESS_TIME_SCALE=3 node tools/browser/regress.js`
  (not beside the unit tests). The other four checks do not read these files.
- By eye, with `node tools/browser/serve.js start` (and `stop` after): 390x844 and 768x1024 phone contexts
  without `touch=1`: screenshot at boot, after a real key walk through a shop door (the ticket's steps:
  Osaka, the cell under door 6,37, hold `ArrowUp` until the room changes), and after a touch; 844x390 the
  same three, which must look as they do on `master`; and a 390x844 context with no `touch`/`mobile`
  (a desktop window), which must still show the small whole canvas.

## Risks and open questions

- **The d-pad still goes on a key press, by design.** The ticket's title lists it as a symptom; the design
  treats it as the #116 rule and fixes the layout. If the owner would rather a phone or tablet never drop its
  controls, add `|| this.handheld` to the early return in `_watch`; the `Viewport` change is then unused but
  harmless. Recommendation: keep the rule (tablets with keyboards).
- With the controls away the 232 px strip under a portrait canvas is black and empty. Deliberate: nothing
  jumps when a touch brings them back.
- In landscape `bottom` / `over` layouts the canvas's `top` already shifts a little when the controls come
  and go (touchscreen laptops, tablets). Unchanged and out of scope: the size is the same either way.
- Before `TouchControls` is built (the loading screen) `Viewport.handheld` is still false, so a phone shows
  the band behind the loader, as today.
- `touchFirst()` is now read once for `Viewport` too. A phone that gains a mouse mid-session keeps the phone
  layout until reload, as `UIScale.handheld()` already did.
- Not checked on a real phone or with a real paired keyboard; headless Chromium only.
