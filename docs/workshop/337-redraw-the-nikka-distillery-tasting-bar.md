# Design: the Nikka distillery's tasting bar in the house look (#337, part 6 of 7 of #295)

## Context

`gamev2/tools/generate_distillery_art.py` draws the 17 `distillery-in-*` sprites of `DistillerySendai1`
(20x15). Its frame, helpers and shared constants come from `generate_pub_art.py`, which #334 already moved to
GuttyKreum colours, so the frame's outline is navy and its shadow colour is the pack's. What is left is the
tool's own work: a palette of 30 invented RGB tuples, `mix()` blends (the window's sky gradient, the rack and
cabinet backs, a "lit from above" strip), lit yellow (a bright bulb, a bright sign, a fire, sky-blue windows,
orange `WHISKY`), shadows at alphas the pub no longer uses, and flat faces on the casks, the still and the
counter.

Outcome: the same 17 keys, sizes, anchors, depth biases and door cell, drawn only in pack colours, nothing
lit, with shading on the casks, the still and the counter. No map, config or code change.

## Approach

Rewrite the tool's palette block in pack hexes and fix the drawing in place; shapes stay except where shading
is added. This was settled by a prototype rendered in the room, by day and night, on desktop and a phone
(the images Workshop attached: sprites, room, browser day, browser night, phone night, still zoom). Every
value below is the prototype's.

- **Palette**: `rgb('hex')` constants under the same names, plus a few new ones for shade. `mix` is no longer
  imported: every blend becomes a named pack colour.
- **Nothing lit** (`docs/generators-and-checks.md`, House look): the windows are the pack's dark glass
  `2c2d51` with a slanted `4b6396` glare (as `generate_sendai_art.pane()`); the lamp is the pub's (#334)
  unlit bulb, `c6a663` with a small `f3d890` core; the sign is `c6a663`; the fire is a dull ember; whisky is
  `c6a663` / `ab7656`. Night light stays `Glows.js`, whose two rows are unchanged.
- **Shading**, light from the upper left: a face gets a lit edge, a darker part, and one dithered row or
  column between them; a lip casts one row of shadow. Shade is painted by pixel loops, not new `chord`/`arc`
  fills, so it does not depend on the Pillow version.
- **`generate_pub_art.py` is not edited.** The frame stays its code, called with the `KILN` palette.
- `tools/house_look.py` is not used: the pub, whose manner this tool follows, does not use it either.

## Changes

### `gamev2/tools/generate_distillery_art.py`

Import line: drop `mix`; add `MAT, MAT_HI, ICE, rgb`. Replace the palette block and `KILN`, and add `dither`:

```python
# Every colour is one the GuttyKreum sheets use (art-source/GuttyKreum; distillery.test.js holds the room to it).
BRICK, BRICK_ALT, BRICK_HI, BRICK_DK = rgb('aa4d31'), rgb('904a37'), rgb('c66347'), rgb('8a3a22')    # the kiln's own
MORTAR, BRICK_LO = rgb('71412a'), rgb('5a3827')
TIMBER, TIMBER_HI, TIMBER_DK, TIMBER_SH = rgb('594b45'), rgb('86624f'), rgb('322b38'), rgb('493938')  # SH: a timber face in shade
OAK, OAK_HI, OAK_DK, OAK_LO = rgb('ab7656'), rgb('c6aa71'), rgb('7f513b'), rgb('5a3827')
SHADE_IN = rgb('4d3326')                                              # the back of a rack or a cabinet, out of the light
STONE, STONE_ALT, STONE_HI, STONE_DK = rgb('848295'), rgb('78768a'), rgb('a2a5b2'), rgb('5f6177')
COPPER, COPPER_HI, COPPER_DK, COPPER_LO, COPPER_SHINE = rgb('ce6a42'), rgb('f6a583'), rgb('aa4d31'), rgb('904a37'), rgb('ffe2e0')
PANE, PANE_HI = rgb('2c2d51'), rgb('4b6396')                          # the pack's dark glass, its glare
SILL, WATER = rgb('bcc7cc'), rgb('a0bbc2')
HOOP, HOOP_HI, HOOP_DK = rgb('53596d'), rgb('8689a6'), rgb('3c3a4c')
EMBER = rgb('ce6a42')
# whisky in a bottle: its glass, the light down its side, its label
WHISKY, WHISKY_DK = rgb('c6a663'), rgb('ab7656')
WHISKIES = [(WHISKY, GLOW_HI, CREAM), (WHISKY, GLOW_HI, CREAM), (WHISKY_DK, rgb('c6aa71'), CREAM), (rgb('c6aa71'), rgb('e3c587'), CREAM),
            (rgb('904a37'), rgb('c66347'), CREAM), (rgb('ce6a42'), rgb('f6a583'), CREAM)]

KILN = {'head': MORTAR, 'head_hi': BRICK_DK, 'head_dk': BRICK_LO, 'face': BRICK, 'face_hi': BRICK_HI, 'face_dk': BRICK_DK,
        'trim': rgb('be9e8c'), 'post': TIMBER, 'post_hi': TIMBER_HI, 'post_dk': TIMBER_DK, 'sill': SILL}


def dither(d, x0, y0, x1, y1, col):
    """Every other pixel of the box: the one row or column that joins a face to its shade."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x + y) % 2:
                d.point((x, y), fill=col)
```

`GLASS`, `GLASS_HI` and `SKY` go. Every `shadow(...)` call drops its alpha argument (the pub's default, 90).
`flags`, `_bricks`, `_wall`, `wall_brick`, `stool` and the frame functions change only through the constants.
Then, per function (coordinates are in the tool's half-size pixels; "was" names what is replaced):

- **`wall_window`**: both glass fills are `PANE`; the gradient loop and the two `GLASS_HI` glints go. Before
  the glazing bars: `for gx in (x0 + 3, x0 + 12): d.line([gx, 62, gx + 5, 38], fill=PANE_HI)`. Sill `SILL`.
- **`_cask_end`**: name the board rows `boards = range(cy - r + 6, cy + r - 4, 4)`. After the board lines, a
  crescent of shade on the head's lower right: with `h = r - 4`, for every `dx, dy` in `-h..h` where
  `dx*dx + dy*dy <= h*h and (dx + 3)**2 + (dy + 3)**2 > h*h`, paint `(cx + dx, cy + dy)` in `OAK_LO` if that
  row is in `boards`, else `OAK_DK`. After the two existing arcs, add the hoop's dark side:
  `d.arc([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], 20, 80, fill=HOOP_DK)`.
- **`wall_casks`**: the rack's back is `SHADE_IN` (was `mix(BRICK_DK, BLACK, .55)`).
- **`wall_shelf`**: sign text `BRASS` (was `BRASS_HI`); shelf backs `SHADE_IN`; the "lit from above" strip
  goes. `col, hi, label = rnd.choice(WHISKIES)` and `bottle(d, x, shelf - 1, <height>, col, hi, label)`:
  `WHISKIES` has six entries like the tuple it replaces, so the seeded layout of bottles is the same.
- **`still`**:
  - condenser: shade is `d.rectangle([85, 45, 90, 119], COPPER_DK)`, `dither(d, 84, 45, 84, 119, COPPER_DK)`,
    `d.rectangle([89, 45, 90, 119], COPPER_LO)`; bands `COPPER_LO`; a rivet is `COPPER_SHINE` if `x < 84`
    else `COPPER_HI`; after the head's ellipse, its shadow `d.line([75, 49, 90, 49], COPPER_DK)`; the drip
    under the spout `WHISKY_DK`.
  - hearth: after its `BRICK_HI` line, `d.rectangle([60, 106, 67, 122], BRICK_DK)` and
    `dither(d, 59, 106, 59, 122, BRICK_DK)`; the fire is `COPPER_DK` (`[31, 113, 41, 120]`) with `EMBER`
    inside (`[33, 115, 39, 120]`).
  - pot: the two `chord` calls are replaced by a loop over `y` 57..109, `x` 3..69:
    `u, v = (x - 36) / 34, (y - 83) / 27`; skip if `u*u + v*v >= 0.97`; `n = u * 0.5 + v * 0.87`;
    `n > 0.62` paints `COPPER_LO`; else `n > 0.3 or (n > 0.24 and (x + y) % 2)` paints `COPPER_DK`. Seams
    `COPPER_LO`; a rivet is `COPPER_SHINE` if `x < 40` else `COPPER_HI`; the man door's glass is `PANE` with
    a `PANE_HI` glint.
  - neck: the dark polygon is `[(41, 59), (45, 59), (40, 21), (38, 21)]`, then
    `d.line([45, 59, 40, 21], COPPER_LO)`. Collar: after its `COPPER_HI` line, `d.line([40, 59, 47, 59],
    COPPER)` and `d.line([40, 61, 47, 61], COPPER_LO)`. Swan's head: add `d.arc([32, 10, 48, 28], 300, 355,
    COPPER_DK)`. Lyne arm: its dark line moves to `[42, 17, 77, 41]` and `[42, 18, 77, 42]` is `COPPER_LO`.
    Flange: add `d.line([81, 36, 81, 44], COPPER_LO)`. Gauge needle `BRICK`.
- **`dram`**: glass `ICE` (was `GLASS_HI`).
- **`counter`**: aisle `MAT`, its slats `MAT_HI`; the draining glasses `fill=ICE, outline=STEEL_DK`.
  Top: after the grain, `d.rectangle([0, 35, W - 1, 36], OAK_DK)` and `dither(d, 0, 34, W - 1, 34, OAK_DK)`.
  Lip: `OAK_LO` with its top row `d.line([0, 38, W - 1, 38], OAK_DK)`. Front: after the `TIMBER` fill,
  `d.rectangle([0, 54, W - 1, 60], TIMBER_SH)` and `dither(d, 0, 53, W - 1, 53, TIMBER_SH)`; the staves'
  `TIMBER_HI` lines stop at y 52; then the lip's shadow `d.line([0, 42, W - 1, 42], TIMBER_DK)`; the hoop at
  y 45 is `HOOP` under a `HOOP_HI` line, the one at y 55 `HOOP_DK` under a `HOOP` line. Bottles:
  `for x, k in ((64, 0), (69, 2), (112, 3)): bottle(d, x, 27, 15, *WHISKIES[k])`. Jug `ICE` with `WATER`.
  Till screen `rgb('93c297')`.
- **`cask`**: after the two `OAK` fills, the east third in shade: `d.rectangle([20, 10, 26, 27], OAK_DK)`,
  `d.rectangle([20, 13, 27, 23], OAK_DK)`, `dither(d, 19, 10, 19, 27, OAK_DK)`. A stave line is `OAK_DK` if
  `x < 19` else `OAK_LO`. Add `d.line([4, 13, 4, 23], OAK_HI)`. The old `[24, 10, 27, 26]` `OAK_DK` block and
  the ink line at x 27 become `d.rectangle([25, 10, 26, 26], OAK_LO)`, `d.line([27, 13, 27, 23], OAK_LO)` and
  ink at `(27, 10..12)` and `(27, 24..26)`. Each hoop gets `d.line([20, y, x1 - 1, y], HOOP_DK)`. Before the
  head, its shadow: `d.line([5, 13, 26, 13], OAK_DK)`.
- **`lamp_hang`**: bulb `d.ellipse([10, 46, 21, 52], fill=GLOW, outline=BRASS_DK)` and
  `d.rectangle([13, 48, 16, 49], fill=GLOW_HI)`.
- **Docstrings**: the header says the house look (pack colours only, navy outline, light from the upper
  left, nothing lit: night light is `Glows.js`); `wall_window` says dark glass, not "the day through them";
  `wall_shelf` loses "under a lamp of their own"; `lamp_hang` says unlit.

Run `python3 tools/generate_distillery_art.py` from `gamev2/`. It rewrites 16 PNGs under
`assets/sprites/` (all but `distillery-in-doorlight_0_0.png`, which is the pub's code and already right) and
nothing else: `config.json`, `tiled/`, `assets/map/` and `devhouse.world` must show no diff. Do not run
`generate_distillery.py` or `make_worldmap.py`.

### `gamev2/tools/tests/distillery.test.js`

One new test, a copy of the pub's `#334` colour test (`pub.test.js`, "the pub is drawn in the house look")
for `distillery-in-<piece>_0_0.png`:

- `SIZES`: `counter` 320x128, `doorlight` 128x192, `lamp-hang` 64x128, `still` 192x256, `wall-brick` 64x192,
  `wall-casks` 256x192, `wall-shelf` 320x192, `wall-window` 128x192; 64x64 for `floor-a`, `floor-b`, `side-w`,
  `side-e`, `wall-front`, `threshold-w`, `threshold-e`, `stool`, `cask`. 17 keys.
- `PALETTE` (46, all in the sheets): `080d16 172459 1b1e2a 2a2636 2a3151 2c2d51 322b38 3c3a4c 47485d 493938
  4b6396 4d3326 53596d 594b45 5a3827 5f6177 656e92 71412a 78768a 7f513b 848295 86624f 8689a6 8a3a22 904a37
  93c297 a0bbc2 a2a5b2 a4b0b5 a7843b aa4d31 ab7656 bcc7cc be9e8c c66347 c6a663 c6aa71 ce6a42 d1e2eb d7b6ab
  e3c587 e4cecc f3d890 f6a583 fafcfd ffe2e0`.
- Same alpha rules: `doorlight` is `e4cecc` at 28, 56, 84 or 112; elsewhere a pixel that is not opaque is
  `2a3151` at 90.
- `172459` is in every piece but `floor-a`, `floor-b`, `doorlight`.
- `wall-window` has more than 4000 px of `2c2d51` and some `4b6396` (prototype: 4992 and 368); `lamp-hang`
  has `c6a663` and fewer `f3d890` (168 and 32).

The existing tests stay as they are (17 sprites, `from generate_pub_art import`, no frame functions of its
own).

### `gamev2/docs/landmarks-and-towns.md`

The distillery's **Art** bullet (under "The Nikka distillery's tasting bar"): add, in the pub bullet's words,
that it is in the house look (#337): GuttyKreum colours only, a navy outline, dark glass in the windows, the
lamps unlit in `c6a663` (night light is `Glows.js`), the casks, still and counter shaded from the upper left,
held by `distillery.test.js`.

## Data and interfaces

None. Sprite keys, sizes, `spriteMetadata`, `tileNames`, `DEPTH_BIAS`, `Glows.SPRITES`, `Interactions.js`
and the room are unchanged. The only room that looks different is `DistillerySendai1`; no map data is
touched, so this does not collide with a town rebuild.

## Tests

From `gamev2/`: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py` (every line `ok`: no DRIFT, the world map still reproduces),
`python3 tools/sync_cities.py --check`. With the prototype installed, `test_game.js` passed (507) and
`check_generators.py` was all `ok`; the new test's numbers above were measured on its output.

Look at it: `node tools/play.js render DistillerySendai1 out.png` before and after, and the room in a
browser (`?notitle=1&nointro=1&tod=day` and `&tod=night`, desktop and a phone size with `&touch=1`; enter by
the kiln's door in Sendai or
`game.scene.keys.GameScene.roomManager.switchRoomInstant('DistillerySendai1', 9, 8)`). At night only the
`Glows.js` halos are bright: no lit pixel in a window, a bulb or the sign. Run `tools/browser/regress.js` if
it works in the container (#408 says it may not; say so). Save renders and screenshots to `/work/media/`.

Commit as `gamev2: <what changed> (#295)`, one commit: tool, 16 PNGs, test, doc.

## Risks and open questions

- **Taste calls, all visible in the attached before/after**: the flags turn from warm grey to the pack's
  violet grey (`848295` / `78768a`, the nearest stone ramp); the windows are dark by day, as the look asks;
  the copper is the pack's orange ramp, close to the brick's red, kept apart by its pink highlight and navy
  outline; the fire is a dull ember. None needs the owner before implementation.
- If master changes `generate_pub_art.py`'s exported values before this lands, rerun the tool and re-measure
  the test's palette: the frame, shadow and bottle colours come from there.
- The window's night glow (`Glows.COOL`, a 0.45) now sits on dark glass and reads fainter. Left alone: the
  row says "faint", and `Glows.js` is outside this ticket.
- The kiln's exterior (`sendai-kiln`, #324) is a separate ticket; its brick need not match these hexes.
