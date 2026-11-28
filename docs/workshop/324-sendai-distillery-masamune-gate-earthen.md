# 324: Sendai's kiln house, Masamune, gate, earthen wall and casks in the house look

Part 1 of 6 of #288. All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the tool's
half-size pixels (32 a cell), y from the top. Written against `origin/master` at `aa5e2bad`. The redraw was
prototyped on that commit: the appendix is the code, and the table under Tests has what its PNGs hash to.

## Context

`tools/generate_sendai_art.py` still draws five sprites in the old look (flat faces, a front elevation's roof,
lit windows, colours no GuttyKreum sheet has, polygons and ellipses). This ticket redraws them in place in
the house look ("House look: GuttyKreum" in `docs/generators-and-checks.md`), as `pub`, `zuihoden` and the
trees of the same file already are:

| Key (`assets/sprites/<key>.png`) | Cells | Builder | Now: colours / not in a sheet |
|---|---|---|---|
| `sendai-kiln_0_0` | 5x6 | `kiln` | 20 / 6 |
| `sendai-masamune_0_0` | 3x4 | `masamune` | 10 / 4 |
| `sendai-gate_0_0` | 4x3 | `gate` | 16 / 8 |
| `sendai-earthen-wall_0_0` | 1x2 | `earthen_wall` | 11 / 7 |
| `sendai-barrels_0_0` | 2x2 | `barrels` | 6 / 2 (and 520 half-clear pixels) |

Keys, sizes and anchors stay, and so does every other sprite of the file (`trunk`, `blob`, `lit_window` and
the old palette constants are imported by other tools; the Matsushima pieces are #329's).

Found while designing:

- **The wall's courses are Himeji's too.** `tools/generate_kansai_art.py` imports `coping`, `plaster` and
  `footing` from this tool for the wings of `himeji-kokoen-gate_0_0` and for `himeji-kokoen-wall-v-end_0_0`,
  which stand in runs of `sendai-earthen-wall_0_0` in `Himeji`. The three are redrawn under the same names
  and signatures, so those two PNGs follow the wall when the Kansai tool is re-run (its source does not
  change, and nothing else it draws changes: checked). A separate set of functions for Sendai would leave
  Himeji's gate with the old wall beside the new one. `roof_rows` stays as it is: the Kansai tool uses it.
- **Where they stand**: `Sendai` (kiln, Masamune, two gates, two stacks of casks, 76 wall cells), `Kanazawa`
  (a gate, 81 wall cells), `Himeji` (33 wall cells, the Koko-en gate and six `wall-v-end`), `Nara` (16 wall
  cells). All four are on the world map, so `assets/map/world-map.png` changes.
- **No data hangs on the pictures but two things.** `spriteMetadata` for the five holds `frameCount` and the
  anchors only; none has a glow. The kiln's door is the sprite's cell (2,5) (`roomgen.DISTILLERY_DOORS`,
  `tools/tests/distillery.test.js`) and the gate's cells 1 and 2 are walked through, so the doors stay at
  x 64..95 of the kiln and the gateway stays clear.
- **This tool cannot borrow the newer brick and cask helpers.** `generate_sendai_town_art.py` (`cask_end`,
  `dy_arch`) and `generate_kanazawa_art.py` (`bricks`) import this tool, so it carries small ones of its own.
  The ink is `INK` (`0a1627`), which the file already imports from `generate_hokkaido`; `house_look` is not
  needed.
- **A run rewrites six PNGs it does not change**: the five `matsushima-*` and `pond-autotile_edge-w` come out
  with the same pixels and other bytes. Restore them (`git checkout`), do not commit them.

## Approach

Rewrite the five builders and the three wall courses in `generate_sendai_art.py` with rectangles, points
and whole numbers only, in sheet colours under local `H_` names, light from the upper left, a 1px `0a1627`
silhouette (`outline(im)`), reusing the file's `roof_tile`, `ROOF_TILE`, `ROOF_LIT`, `speck`, `ground_shade`,
`text`, `P_GLASS` / `P_GLASS_LO` / `P_GLARE` and the imported `INK`. Roofs are the pack's dark tile seen from above, which is what
gives the kiln and the gate their depth. **Copy the appendix**: it was run, looked at in the four rooms and
passes the tests below. Adjust a picture only if a render shows a fault, and keep to the rules.

| Sprite | The picture |
|---|---|
| kiln | Roofs seen from above (`hip_roof`): a hipped wing either side of the tower with its west end lit (`ROOF_LIT`) and its east end, and the strip in the tower's shadow, turned from the light (`H_ROOF_SH`); a ridge, a two-row eave of tile ends; the pagoda roof and the cap the same. Brick in the pack's reds in courses of 3 rows (`brickwork`), the eave's shade along the top, the east end in shade; cream stone for the plinth, the step, the surrounds and the tower's band. Four arched windows of dark glass under a shaded head with a slanted glare (`arched_pane`), a green mullion and transom. The tower's two openings are louvred vents, not windows. Green panelled doors in a stone surround in cell (2,5), an ink-boxed `c6a663` lamp either side, WHISKY in cream on a `2c2d51` board framed in gold. |
| masamune | Plinth: battered cut stone in running bond (`a4b0b5` ramp), west edge lit, east face in shade, a cap and a foot, the plaque in bronze with three gold lines. Horse and rider are cast as one-colour masses (`506b6b`) from spans, `oval` and `cast`, then lit by `modelled` (upper and west edges `6c8e7f`, under and east edges `2e4040`, a low and an east band `395050`). The rider is cast on a layer of his own, lit apart and set on the horse inside a dark line, so he reads apart from it. The crescent crest is the only gold. |
| gate | The roof hipped and seen from above under a ridge 6 rows deep with an end tile either side; a lintel with iron nail heads and a small gold crest; posts with a lit west edge, a shaded east one and two iron bands, each on a stone; the leaves folded back against the posts; the wings are the wall's three courses. |
| earthen wall | `coping`: a ridge of 3 rows, 9 rows of the pack's tile, a row of tile ends, a row of shade. `plaster`: rammed earth in the pack's sand `e3c587` with the coping's shade at the top, a course line every 9 rows with a lit lip under it, flecks from `speck`. `footing`: cut stone in two courses of 4 rows, stones 16 long, staggered. |
| casks | Three casks end on (`cask`): an iron hoop lit from the upper left, the chime, the head's boards, a cream stencil and a bung; a timber rack with chocks; the top cask's shade on the two under it; `ground_shade` under the rack. |

Rules the pictures keep (the tests hold them):

- Kiln, Masamune and gate use 24 colours at most (19, 12, 22 in the prototype); wall and casks 16 (14, 9).
  No colour covers more than half a sprite. `f3d890` is a point or two; `f6dc8c f2c66a f9c22e 2b373c 000000`
  are not used. Alpha is 0 or 255 but the casks' ground shade (`2a3151` at 90).
- **Seams.** The wall is full-bleed in x with no line down its sides. Every pattern in `coping` and `footing`
  counts x from 0 with a period that divides 32 (4, 8, 16) and rows from the course's own top, so wall cells,
  the gate's wings (the wall's rows 32 lower, x 0..21 and 106..127) and Himeji's pieces join. `plaster`'s
  flecks vary with x; its course lines do not.
- The gate's posts, leaves and lintel leave x 39..88 clear from y 50 down.

Not done here: the trees, the lantern, Zuihoden, the pub and the Matsushima pieces; the rest of
`kokoen_gate` (#296); any config, map or glow change.

## Changes

### `tools/generate_sendai_art.py`

1. Replace `masamune()` with the appendix's.
2. Replace `coping`, `plaster`, `footing`, `earthen_wall`, `gate` with the appendix's (same names and
   signatures for the first three).
3. Replace the section after `pub()` that holds `bricks`, `kiln` and `barrels` with: a comment naming the
   look and #324, the `H_` constants, the helpers (`hip_roof`, `eave`, `ridge`, `brickwork`, `arch`,
   `arched_pane`, `disc`, `cast`, `oval`, `modelled`), then `kiln`, `cask`, `barrels`. The builders earlier in
   the file use these names at call time, so the order is fine.
4. Delete what nothing uses any more: `tiled_roof`, `bricks`, the constants `EARTH*` and `BRICK*`, and from
   the `generate_hokkaido` import `tiles`, `RED_DK`, `CREAM_LO`, `CREAM_DK`, `GLASS_DK` (no other tool imports
   any of them from here: checked). Keep `roof_rows`, `blob`, `trunk`, `lit_window`, `rock` and every other
   constant.
5. Docstring: reword the five entries where the picture changed (the gate's roof is hipped and seen from
   above; the kiln has dark tile roofs and dark glass), and say after the list that these five are in the
   house look. `SPRITES`, `FLAT` and `main()` do not change.

### `assets/sprites/`

`python3 tools/generate_sendai_art.py`, then `python3 tools/generate_kansai_art.py`. Commit the five
`sendai-*` PNGs above and `himeji-kokoen-gate_0_0.png`, `himeji-kokoen-wall-v-end_0_0.png`; restore the six
PNGs of the first run whose pixels did not change. `config.json` must come out byte-identical.

### `assets/map/world-map.png`

`python3 tools/make_worldmap.py --pil` (a few minutes), after the sprites. `world-map.json` does not change.

### `tools/tests/sendai-landmark-art.test.js` (new)

Modelled on `tools/tests/sendai-distillery-yard-art.test.js` (same `load`, `hex`, `sheets` helpers); test
names start `sendai landmark art:` and end `(#324)`. See Tests 1 to 5.

### Docs

- `docs/generators-and-checks.md`: after the paragraph on the distillery-yard pieces (#344), one on these
  five: drawn in the look in `generate_sendai_art.py`, roofs in the pack's tile seen from above, `coping` /
  `plaster` / `footing` shared with Himeji's Koko-en gate and wall end, held by the new test file.
- `docs/landmarks-and-towns.md`, Sendai's **Art** bullet: it says everything is in the `generate_hokkaido.py`
  style; say the landmarks, the trees and the pub are in the house look and that the wall's three courses
  are the ones `generate_kansai_art.py` imports.

## Data and interfaces

None. No key, size, anchor, `tilePalette`, `spriteMetadata`, `tileNames`, prefab, room or glow changes;
`coping(d, x0, x1, y)`, `plaster(d, x0, x1, y0, y1)` and `footing(d, x0, x1, y0, y1)` keep their signatures
and their depths (14 rows of coping from `y`).

## Tests

New, in `tools/tests/sendai-landmark-art.test.js`, over the five committed PNGs:

1. Sizes are cells x 64; `config.json` `spriteMetadata[key]` is exactly `{ frameCount: 1, anchorX: 32 / w,
   anchorY: 32 / h }` (w, h the PNG's); every pixel is a 2x2 block; alpha is 0 or 255, or `2a3151` at 90 on
   the casks only.
2. Every opaque colour is in a GuttyKreum sheet; at most 16 colours for the wall and the casks, 24 for the
   others; none on more than half the opaque pixels; none of `f6dc8c f2c66a f9c22e 2b373c 000000`; `f3d890`
   under 3%.
3. Every opaque pixel with a clear 4-neighbour inside the image is `0a1627` (pixels at alpha 90 skipped).
4. Seams and the gateway, in half-size coordinates read at `(2x, 2y)`: for x in 0..17 and 110..127 (clear of
   the lintel's ends) and wall rows y 11..25 and 56..63, the gate's pixel at `(x, y + 32)` equals the wall's
   at `(x % 32, y)`; for rows 26..55 the commonest colour of the row over those columns is the same in both.
   In full-size pixels: the wall's columns 0 and 63 are opaque for y 22..127 and not `0a1627` for y 52..111
   (the earth; the tile has ink of its own); the gate is clear for x 78..177, y 100..191.
5. The source of `masamune`, `coping`, `plaster`, `footing`, `earthen_wall`, `gate`, `hip_roof`, `eave`,
   `ridge`, `brickwork`, `arch`, `arched_pane`, `disc`, `cast`, `oval`, `modelled`, `kiln`, `cask`, `barrels`
   (from `def name(` to the next line matching `/^(def |[A-Z_, ]+ = |# --)/`) has none of `.polygon(`
   `.ellipse(` `.arc(` `.pieslice(` `.chord(` `.line(` `shade(im` `round(` `tiles(`, and no `math.` but
   `math.isqrt`.

`check_generators.py` already rebuilds this tool's and the Kansai tool's PNGs and compares pixels, so no
rebuild test is added. Existing tests that must stay green untouched: `distillery.test.js`, `sendai.test.js`,
`kanazawa.test.js`, `kansai.test.js`.

Run, in this order:

```bash
export PYTHONDONTWRITEBYTECODE=1
python3 tools/generate_sendai_art.py           # same keys and sizes printed as before
python3 tools/generate_kansai_art.py
git status --short                             # the 7 PNGs + 6 to restore; config.json not listed
python3 tools/make_worldmap.py --pil
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py              # every line ok
python3 tools/sync_cities.py --check
```

The prototype's PNGs, as `sha256(Image.open(p).convert('RGBA').tobytes())`, first 16 hex digits (a copy of
the appendix gives these on any Pillow; a changed picture will not, which is fine):

| PNG | Colours | sha256 |
|---|---|---|
| `sendai-kiln_0_0.png` | 19 | `52d21343fd604877` |
| `sendai-masamune_0_0.png` | 12 | `7c40b3cbf9319ae7` |
| `sendai-gate_0_0.png` | 22 | `7fc231c2263d855f` |
| `sendai-earthen-wall_0_0.png` | 14 | `49d6270192633794` |
| `sendai-barrels_0_0.png` | 9 | `5492611226c2ee73` |
| `himeji-kokoen-gate_0_0.png` | 25 | `a022cea8c2ec1a5e` |
| `himeji-kokoen-wall-v-end_0_0.png` | 17 | `ef35b7140ea8407b` |

Look at, and say in the summary which still read as flat:

- `python3 tools/house_look.py --sheet OUT.png --scale 2 assets/sprites/sendai-kiln_0_0.png ...` for the five.
- `node tools/play.js render <Room> out.png` before and after for `Sendai` (kiln and casks about cell 3..11,
  26..34; Masamune about 9,7; gates at 20,36 and 44,31), `Kanazawa` (gate at 19,41), `Himeji` (Koko-en gate
  about 8,23) and `Nara`; and `Kanazawa`, `Shirakawago`, `Toyama` once more for the trees, which must not
  change at all (the builders are untouched; a pixel diff of before and after outside the cells above
  should be empty).
- The browser regression (`tools/browser/README.md`), and the four rooms played at a desktop and a phone
  size, day and `?tod=night`: walk through both Sendai gates and Kanazawa's, bump the kiln's door (it opens
  `DistillerySendai1`), walk behind the kiln and the statue (occlusion as before).

## Risks and open questions

- **Masamune is the one most likely to still read flat.** A bronze of one colour at 96x60 has little to
  model; the prototype reads as a rider on a horse but is lumpier than the pack's statues. Say so in the
  summary with the render. The kiln, gate, wall and casks read well in the prototype.
- **The kiln's roofs turn from red to the pack's dark tile**, for depth against the brick and to match the
  gate's roof and the wall's coping. If the owner wants red back, `hip_roof`'s tones are the one
  place to change. Likewise the wall's earth is the pack's sand `e3c587`, a little yellower than today's;
  `c6aa71` (with `e3c587` as its light and `b2a168` as its shade) is the quieter choice in the sheets.
- **Himeji changes without its ticket.** The Koko-en gate keeps its old-look roof and posts (#296) between
  new-look wings; that is better than old wings beside a new wall, and its colour count is not held by a test.
- **Same file, other tickets**: #329 (Matsushima, in review) edits `generate_sendai_art.py` and the world
  map; expect a rebase. Take master's `world-map.png` and rebuild it rather than merge it. Map data is not
  touched; rooms whose look changes: Sendai, Kanazawa, Himeji, Nara.
- No open question for the owner.

## Appendix: the prototype's drawing code

Pasted from the prototype as it ran. Constants and helpers go in the section after `pub()`; `masamune` and
the wall and gate functions replace the ones earlier in the file.

```python
# The landmarks in the house look (#324): colours of the GuttyKreum sheets only.
H_BRICK, H_BRICK_HI, H_BRICK_LO = rgb('aa4d31'), rgb('d16b56'), rgb('8a3a22')
H_CREAM, H_CREAM_HI, H_CREAM_LO, H_CREAM_DK = rgb('e4cecc'), rgb('fafcfd'), rgb('be9e8c'), rgb('8e7366')
H_EARTH, H_EARTH_HI, H_EARTH_LO, H_EARTH_DK = rgb('e3c587'), rgb('e4cecc'), rgb('c6aa71'), rgb('8e7366')
H_STONE, H_STONE_HI, H_STONE_LO, H_STONE_DK = rgb('a4b0b5'), rgb('dae2e4'), rgb('848295'), rgb('575f79')
H_WOOD, H_WOOD_HI, H_WOOD_LO = rgb('7f513b'), rgb('a68777'), rgb('594b45')
H_IRON, H_IRON_HI = rgb('2a2636'), rgb('47485d')
H_GREEN, H_GREEN_HI, H_GREEN_TOP, H_GREEN_LO = rgb('395050'), rgb('506b6b'), rgb('6c8e7f'), rgb('2e4040')   # bronze, paint
H_OAK, H_OAK_HI, H_OAK_LO, H_OAK_DK = rgb('aa775f'), rgb('bb8971'), rgb('86624f'), rgb('71412a')
H_HOOP, H_HOOP_HI, H_HOOP_LO = rgb('53596d'), rgb('be9e8c'), rgb('434857')
H_GOLD, H_GOLD_HI, H_GOLD_LO = rgb('c6a663'), rgb('f3d890'), rgb('a7843b')
H_RIDGE, H_RIDGE_HI = rgb('434857'), rgb('53596d')
H_ROOF_SH = [rgb(c) for c in ('0a1627', '0a1627', '395050', '2e4040', '2e4040')]    # a fall turned from the light


def hip_roof(d, y0, y1, top, run, hip, shade=None):
    """The pack's tiles on a hipped roof seen from above: rows y0..y1 widen from
    `top` (x0, x1) by `run` either side; the front fall widens by `hip`, the
    west end outside it is lit and the east end in shade. `shade` (x0, x1) is a
    span of the front fall in something's shadow."""
    for y in range(y0, y1 + 1):
        out, mid = (y - y0) * run // (y1 - y0), (y - y0) * hip // (y1 - y0)
        hw, he = top[0] - mid, top[1] + mid
        for x in range(top[0] - out, top[1] + out + 1):
            if x == hw and hip < run:
                c = H_RIDGE_HI                                    # the west hip, lit
            elif x == he and hip < run:
                c = H_ROOF_SH[0]
            elif x < hw:
                c = roof_tile(y - y0, x, ROOF_LIT)                # the hip ends' courses run the other way
            elif x > he:
                c = roof_tile(y - y0, x, H_ROOF_SH)
            else:
                dark = shade and shade[0] <= x <= shade[1]
                c = roof_tile(x, y - y0, H_ROOF_SH if dark else None)
            d.point((x, y), fill=c)


def eave(d, x0, x1, y):
    """A roof's lip, 2 rows from y: the round tile ends, lit, over their own dark."""
    d.rectangle([x0, y, x1, y], fill=H_RIDGE_HI)
    for x in range(x0, x1 + 1):
        if x % 4 == 3:
            d.point((x, y), fill=ROOF_TILE[1])
    d.rectangle([x0, y + 1, x1, y + 1], fill=H_GREEN_LO)


def ridge(d, x0, x1, y, rows=3):
    """A ridge of capping tiles, `rows` deep from y: lit along the top, a joint every 8."""
    d.rectangle([x0, y, x1, y + rows - 1], fill=H_RIDGE)
    d.rectangle([x0, y, x1, y], fill=H_RIDGE_HI)
    for x in range(x0, x1 + 1):
        if x % 8 == 7:
            d.rectangle([x, y + 1, x, y + rows - 1], fill=H_GREEN_LO)


def brickwork(d, x0, y0, x1, y1, east=4):
    """Brick in courses of 3 rows, stretchers 8 long, one lit here and there, the east end in shade."""
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        for x in range(x0, x1 + 1):
            if (y - y0) % 3 == 2 or (x + course * 4) % 8 == 0 or x > x1 - east:
                c = H_BRICK_LO
            elif (y - y0) % 3 == 0 and ((x + course * 4) // 8 + course) % 3 == 0:
                c = H_BRICK_HI
            else:
                c = H_BRICK
            d.point((x, y), fill=c)


def arch(d, x0, y0, x1, y1, c):
    """A round-headed box, a row at a time."""
    r = (x1 - x0 + 1) // 2
    for k in range(r):
        inset = r - (math.isqrt(4 * r * r - (2 * (r - k) - 1) ** 2) + 1) // 2
        d.rectangle([x0 + inset, y0 + k, x1 - inset, y0 + k], fill=c)
    d.rectangle([x0, y0 + r, x1, y1], fill=c)


def arched_pane(im, d, x0, y0, x1, y1, step=7):
    """pane() under a round head: dark glass, a slanted glare, a shaded head."""
    arch(d, x0, y0, x1, y1, P_GLASS)
    px = im.load()
    for x in range(x0, x1 + 1):
        top = next(y for y in range(y0, y1 + 1) if px[x, y] == P_GLASS)
        for y in range(top, y1 + 1):
            px[x, y] = P_GLASS_LO if y < top + 2 else P_GLARE if (x - x0 + y1 - y) % step == 0 else P_GLASS


def disc(r):
    """A disc's half-widths, a row at a time from the top (2r + 1 rows): whole numbers only."""
    return [math.isqrt(r * r - dy * dy + r) for dy in range(-r, r + 1)]


def cast(d, pts, w, c):
    """A limb of a casting through pts, w wide, a rectangle a step."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for n in range(steps + 1):
            x, y = x0 + (x1 - x0) * n // steps, y0 + (y1 - y0) * n // steps
            if abs(x1 - x0) > abs(y1 - y0):
                d.rectangle([x, y - w // 2, x, y - w // 2 + w - 1], fill=c)
            else:
                d.rectangle([x - w // 2, y, x - w // 2 + w - 1, y], fill=c)


def oval(d, cx, cy, rx, ry, c):
    for dy in range(-ry, ry + 1):
        hw = math.isqrt(rx * rx * (ry * ry - dy * dy) // (ry * ry))
        d.rectangle([cx - hw, cy + dy, cx + hw, cy + dy], fill=c)


def modelled(im, box, base, hi, lo, dk):
    """Light a one-colour casting from the upper left. Of the `base` pixels in
    the box: one with nothing east of it or under it turns `dk`; the lowest
    rows of a mass (a quarter of its depth, 3 at most) and its east side `lo`;
    one with nothing over it or west of it `hi`."""
    px = im.load()
    x0, y0, x1, y1 = box
    solid = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if px[x, y] == base}

    def run(x, y, dx, dy):
        n = 0
        while (x + dx * (n + 1), y + dy * (n + 1)) in solid:
            n += 1
        return n
    for x, y in solid:
        up, down, west, east = run(x, y, 0, -1), run(x, y, 0, 1), run(x, y, -1, 0), run(x, y, 1, 0)
        if east == 0 or down == 0:
            px[x, y] = dk
        elif up == 0 or west == 0:
            px[x, y] = hi
        elif down <= min(3, (up + down) // 4) or east <= min(2, (west + east) // 5):
            px[x, y] = lo


# ------------------------------------------------------------------------------
def masamune():
    im, d = canvas(3, 4)                 # 96 x 128
    # ---- the plinth: cut stone, battered, a cap and a foot ----------------------
    for y in range(67, 124):
        w = 26 + (y - 66) * 6 // 60
        course = (y - 67) // 10
        for x in range(48 - w, 48 + w):
            if (y - 67) % 10 == 9 or (x + (7 if course % 2 else 0)) % 14 == 0:
                c = H_STONE_LO                                    # the joints, in running bond
            elif x < 48 - w + 2 or (y - 67) % 10 == 0:
                c = H_STONE_HI
            elif x > 47 + w - 7:
                c = H_STONE_LO                                    # the east face, in shade
            else:
                c = H_STONE
            d.point((x, y), fill=c)
        d.point((47 + w, y), fill=H_STONE_DK)
    d.rectangle([22, 67, 73, 68], fill=H_STONE_LO)                # the cap's shade
    d.rectangle([17, 60, 78, 66], fill=H_STONE); d.rectangle([17, 60, 78, 61], fill=H_STONE_HI)
    d.rectangle([73, 62, 78, 66], fill=H_STONE_LO); d.rectangle([17, 66, 78, 66], fill=H_STONE_DK)
    d.rectangle([14, 123, 81, 127], fill=H_STONE); d.rectangle([14, 123, 81, 123], fill=H_STONE_HI)
    d.rectangle([75, 124, 81, 127], fill=H_STONE_LO); d.rectangle([14, 127, 81, 127], fill=H_STONE_DK)
    d.rectangle([36, 88, 59, 102], fill=H_GREEN_LO)               # the bronze plaque
    d.rectangle([37, 89, 58, 101], fill=H_GREEN); d.rectangle([37, 89, 58, 89], fill=H_GREEN_HI)
    for y, x1 in ((92, 55), (95, 52), (98, 54)):
        d.rectangle([40, y, x1, y], fill=H_GOLD)
    # ---- the horse, facing right, a foreleg lifted -------------------------------
    B = H_GREEN_HI
    d.rectangle([24, 57, 72, 59], fill=B)                         # the bronze base
    oval(d, 47, 38, 18, 7, B)                                     # the barrel
    oval(d, 34, 37, 8, 8, B)                                      # the haunch
    oval(d, 60, 37, 7, 8, B)                                      # the shoulder
    for y in range(14, 37):                                       # the neck, arched
        d.rectangle([66 - (y - 14) * 9 // 16 if y < 30 else 57, y, 72 - max(0, y - 22) * 6 // 12, y], fill=B)
    for y, x0, x1 in ((12, 69, 70), (13, 69, 70), (12, 72, 72), (13, 72, 72), (14, 68, 73), (15, 67, 75),
                      (16, 67, 77), (17, 67, 78), (18, 67, 80), (19, 67, 81), (20, 67, 82), (21, 68, 83),
                      (22, 69, 84), (23, 77, 84), (24, 79, 84), (25, 80, 84), (26, 81, 83)):
        d.rectangle([x0, y, x1, y], fill=B)                       # the head, the ears
    cast(d, [(31, 43), (29, 49)], 5, B); cast(d, [(29, 49), (31, 55)], 3, B)      # the hind legs
    cast(d, [(38, 44), (40, 50)], 4, B); cast(d, [(40, 50), (39, 55)], 3, B)
    cast(d, [(59, 44), (59, 50)], 4, B); cast(d, [(59, 50), (60, 55)], 3, B)      # the standing foreleg
    cast(d, [(64, 42), (70, 44)], 4, B); cast(d, [(70, 44), (69, 50)], 3, B)      # the lifted one
    for x0, y in ((30, 55), (38, 55), (59, 55), (67, 50)):                        # the hooves
        d.rectangle([x0, y, x0 + 4, y + 1], fill=B)
    cast(d, [(27, 31), (23, 35)], 3, B); cast(d, [(23, 35), (21, 44)], 4, B); cast(d, [(21, 44), (22, 52)], 3, B)   # the tail
    modelled(im, (0, 0, 95, 59), B, H_GREEN_TOP, H_GREEN, H_GREEN_LO)
    for n in range(8):
        d.point((64 + n * 4 // 8, 30 - n * 2), fill=H_GREEN)      # the mane
        d.point((65 + n, 27 - n * 4 // 8), fill=H_GREEN_LO)       # the reins
    d.point((76, 18), fill=H_GREEN_LO); d.point((83, 24), fill=H_GREEN)            # the eye, the nostril
    for x, y in ((33, 36), (36, 39), (61, 35), (57, 39), (30, 46)):                # verdigris in the hollows
        d.point((x, y), fill=H_GREEN_TOP)
    # ---- the rider, cast apart and set on it: armour, the sword, the crescent helmet
    rider, rd = canvas(3, 4)
    for y, x0, x1 in ((6, 44, 50), (7, 43, 51), (8, 42, 52), (9, 41, 53), (10, 40, 54),      # the helmet, its neck guard
                      (11, 41, 50), (12, 42, 50), (13, 43, 50), (14, 45, 49), (15, 44, 50),  # the face, the collar
                      (16, 41, 53), (17, 39, 55), (18, 38, 56), (19, 38, 56), (20, 38, 56),  # shoulder guards
                      (21, 38, 56), (22, 39, 55), (23, 39, 52), (24, 39, 52), (25, 39, 52),
                      (26, 40, 52), (27, 43, 51), (28, 43, 51), (29, 42, 52), (30, 41, 53),  # the waist, the belt
                      (31, 40, 54), (32, 40, 54), (33, 40, 54), (34, 40, 54)):               # the skirt of the armour
        rd.rectangle([x0, y, x1, y], fill=B)
    cast(rd, [(50, 34), (52, 42)], 5, B)                          # his leg, the stirrup
    rd.rectangle([50, 43, 56, 45], fill=B)
    cast(rd, [(55, 22), (59, 27)], 3, B); cast(rd, [(59, 27), (64, 27)], 3, B)     # the arm to the reins
    cast(rd, [(39, 27), (30, 33)], 2, B)                          # the scabbard
    modelled(rider, (0, 0, 95, 59), B, H_GREEN_TOP, H_GREEN, H_GREEN_LO)
    for y in (20, 24):                                            # the lames of the armour
        rd.rectangle([43, y, 51, y], fill=H_GREEN)
    rd.rectangle([42, 29, 52, 29], fill=H_GREEN_LO)               # the belt
    for x in range(42, 54, 3):
        rd.rectangle([x, 31, x, 33], fill=H_GREEN)                # the skirt's plates
    rd.rectangle([45, 11, 49, 13], fill=H_GREEN_TOP); rd.point((48, 12), fill=H_GREEN_LO)   # the face, in the light
    px, rp = im.load(), rider.load()
    for y in range(60):                                           # a dark line where he covers the horse
        for x in range(96):
            if not rp[x, y][3] and px[x, y][3] and any(rp[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = H_GREEN_LO
    im.alpha_composite(rider)
    for y, crest in ((5, ((44, 50),)), (4, ((41, 43), (51, 53))), (3, ((39, 40), (54, 55))),
                     (2, ((37, 38), (56, 57))), (1, ((36, 37), (57, 58)))):
        for x0, x1 in crest:                                      # the crescent crest
            d.rectangle([x0, y, x1, y], fill=H_GOLD)
    d.point((36, 1), fill=H_GOLD_HI); d.point((39, 3), fill=H_GOLD_HI); d.rectangle([45, 5, 50, 5], fill=H_GOLD_LO)
    outline(im)
    return im


def coping(d, x0, x1, y):
    """A wall's tiled coping, 14px deep from y: the ridge, a fall of the pack's
    tiles, the round tile ends, its shade on the wall. The tiles count from x 0
    and from the coping's own top, so two pieces side by side join."""
    d.rectangle([x0, y, x1, y + 2], fill=H_RIDGE)
    d.rectangle([x0, y, x1, y], fill=H_RIDGE_HI)
    for x in range(x0, x1 + 1):
        if x % 8 == 7:
            d.rectangle([x, y + 1, x, y + 2], fill=H_GREEN_LO)
        for row in range(9):
            d.point((x, y + 3 + row), fill=roof_tile(x, row))
        d.point((x, y + 12), fill=ROOF_TILE[1] if x % 4 == 3 else H_RIDGE_HI)
    d.rectangle([x0, y + 13, x1, y + 13], fill=H_EARTH_DK)


def plaster(d, x0, x1, y0, y1):
    """Rammed earth: the coping's shade at the top, a course line every 9 rows
    with a lit lip under it, straw and grit."""
    for y in range(y0, y1 + 1):
        r = y - y0
        for x in range(x0, x1 + 1):
            if r < 2 or (r == 2 and (x + y) % 2):
                c = H_EARTH_LO
            elif r % 9 == 7 and r < y1 - y0 - 3:
                c = H_EARTH_LO
            elif r % 9 == 8 and r < y1 - y0 - 3:
                c = H_EARTH_HI
            elif y > y1 - 2:
                c = H_EARTH_LO
            else:
                n = speck(x, r, 24)
                c = H_EARTH_HI if n < 5 else H_EARTH_LO if n > 93 else H_EARTH
            d.point((x, y), fill=c)


def footing(d, x0, x1, y0, y1):
    """Cut stone under a wall: courses of 4 rows, stones 16 long, staggered."""
    for y in range(y0, y1 + 1):
        r = y - y0
        for x in range(x0, x1 + 1):
            if y == y1:
                c = H_STONE_DK
            elif r % 4 == 3 or (x + (8 if r // 4 % 2 else 0)) % 16 == 15:
                c = H_STONE_LO
            elif r % 4 == 0:
                c = H_STONE_HI
            else:
                c = H_STONE
            d.point((x, y), fill=c)


def earthen_wall():
    im, d = canvas(1, 2)                 # 32 x 64: the wall fills the lower cell and a half
    coping(d, 0, 31, 12)
    plaster(d, 0, 31, 26, 55)
    footing(d, 0, 31, 56, 63)
    outline(im)
    return im


def gate():
    im, d = canvas(4, 3)                 # 128 x 96
    # wing walls joining the earthen wall either side
    for x0, x1 in ((0, 21), (106, 127)):
        coping(d, x0, x1, 44)
        plaster(d, x0, x1, 58, 87)
        footing(d, x0, x1, 88, 95)
    # the posts and the lintel
    for x0 in (22, 96):
        d.rectangle([x0, 40, x0 + 9, 95], fill=H_WOOD)
        d.rectangle([x0, 40, x0 + 1, 95], fill=H_WOOD_HI)
        d.rectangle([x0 + 7, 40, x0 + 9, 95], fill=H_WOOD_LO)
        for y in range(50, 90, 5):
            d.point((x0 + 3 + y % 3, y), fill=H_WOOD_LO)          # the grain
        for y in (60, 78):                                        # iron bands
            d.rectangle([x0, y, x0 + 9, y + 2], fill=H_IRON); d.rectangle([x0, y, x0 + 6, y], fill=H_IRON_HI)
        d.rectangle([x0 - 1, 90, x0 + 10, 95], fill=H_STONE)      # a stone under each
        d.rectangle([x0 - 1, 90, x0 + 10, 90], fill=H_STONE_HI); d.rectangle([x0 + 8, 91, x0 + 10, 95], fill=H_STONE_LO)
        d.rectangle([x0 - 1, 95, x0 + 10, 95], fill=H_STONE_DK)
    d.rectangle([18, 39, 109, 47], fill=H_WOOD)
    d.rectangle([18, 39, 109, 40], fill=H_WOOD_LO)                # the eave's shade
    d.rectangle([18, 41, 109, 41], fill=H_WOOD_HI); d.rectangle([18, 46, 109, 47], fill=H_WOOD_LO)
    d.rectangle([104, 41, 109, 47], fill=H_WOOD_LO)
    for x in range(26, 108, 12):
        if x != 62:
            d.rectangle([x, 42, x + 1, 44], fill=H_IRON); d.point((x, 42), fill=H_IRON_HI)   # nail heads
    d.rectangle([61, 42, 66, 45], fill=H_GOLD); d.rectangle([63, 43, 64, 44], fill=H_WOOD_LO)   # the crest
    d.point((61, 42), fill=H_GOLD_HI); d.rectangle([61, 45, 66, 45], fill=H_GOLD_LO)
    # the open leaves, folded back against the posts
    for x0, x1 in ((32, 37), (90, 95)):
        d.rectangle([x0, 48, x1, 93], fill=H_WOOD_LO)
        d.rectangle([x0, 48, x1, 49], fill=H_IRON)                # the lintel's shade
        d.rectangle([x0 + 2, 50, x0 + 2, 93], fill=H_WOOD)
        d.rectangle([x1, 50, x1, 93], fill=H_IRON)
        for y in (58, 82):
            d.rectangle([x0, y, x1, y], fill=H_IRON_HI)
        d.point((x0 + 4, 70), fill=H_GOLD)
    # the roof, seen from above: a hipped fall of tiles under its ridge
    hip_roof(d, 11, 35, (20, 107), 16, 6)
    eave(d, 4, 123, 36)
    d.rectangle([4, 38, 123, 38], fill=ROOF_TILE[0])
    ridge(d, 18, 109, 5, 6)
    d.rectangle([18, 10, 109, 10], fill=ROOF_TILE[0])
    for x0 in (14, 108):                                          # the ridge-end tiles
        d.rectangle([x0, 2, x0 + 5, 10], fill=H_RIDGE); d.rectangle([x0, 2, x0 + 5, 2], fill=H_RIDGE_HI)
        d.rectangle([x0, 3, x0, 10], fill=H_RIDGE_HI); d.rectangle([x0 + 5, 3, x0 + 5, 10], fill=H_GREEN_LO)
        d.rectangle([x0 + 2, 5, x0 + 3, 6], fill=H_GOLD)
    outline(im)
    return im


# ------------------------------------------------------------------------------
def kiln():
    im, d = canvas(5, 6)                 # 160 x 192
    cx = 80
    # ---- the malt house's roof, seen from above: a hipped wing either side of the tower
    hip_roof(d, 101, 128, (20, 139), 20, 8, shade=(112, 121))
    ridge(d, 18, 141, 98)
    eave(d, 0, 159, 129)
    # ---- its brick front, the eave's shade along the top, a stone plinth --------
    brickwork(d, 6, 131, 153, 183)
    d.rectangle([6, 131, 153, 132], fill=H_BRICK_LO)
    for x in range(6, 154, 2):
        d.point((x, 133), fill=H_BRICK_LO)
    d.rectangle([4, 184, 155, 189], fill=H_CREAM_LO); d.rectangle([4, 184, 155, 184], fill=H_CREAM)
    d.rectangle([4, 189, 155, 189], fill=H_CREAM_DK); d.rectangle([149, 185, 155, 189], fill=H_CREAM_DK)
    for x in (14, 36, 110, 132):                                  # arched windows in stone, dark glass
        arch(d, x, 136, x + 13, 168, H_CREAM)
        d.rectangle([x, 143, x, 168], fill=H_CREAM_HI); d.rectangle([x + 13, 143, x + 13, 168], fill=H_CREAM_LO)
        arch(d, x + 2, 138, x + 11, 166, H_GREEN_LO)
        arched_pane(im, d, x + 3, 139, x + 10, 165)
        d.rectangle([x + 6, 139, x + 7, 165], fill=H_GREEN_LO); d.rectangle([x + 3, 152, x + 10, 152], fill=H_GREEN_LO)
        d.rectangle([x - 1, 167, x + 14, 168], fill=H_CREAM_HI); d.rectangle([x - 1, 169, x + 14, 169], fill=H_BRICK_LO)
    d.rectangle([62, 146, 97, 183], fill=H_CREAM)                 # the doorway: green doors in a stone surround
    d.rectangle([62, 146, 62, 183], fill=H_CREAM_HI); d.rectangle([97, 146, 97, 183], fill=H_CREAM_LO)
    d.rectangle([65, 149, 94, 183], fill=H_GREEN_LO)
    for x0 in (66, 81):                                           # two panelled leaves
        d.rectangle([x0, 150, x0 + 12, 183], fill=H_GREEN)
        d.rectangle([x0, 150, x0, 183], fill=H_GREEN_HI)
        d.rectangle([x0 + 2, 153, x0 + 10, 164], fill=H_GREEN_LO); d.rectangle([x0 + 3, 154, x0 + 10, 164], fill=H_GREEN)
        d.rectangle([x0 + 2, 168, x0 + 10, 180], fill=H_GREEN_LO); d.rectangle([x0 + 3, 169, x0 + 10, 180], fill=H_GREEN)
    d.point((78, 167), fill=H_GOLD); d.point((81, 167), fill=H_GOLD)
    d.rectangle([60, 184, 99, 189], fill=H_CREAM); d.rectangle([60, 184, 99, 184], fill=H_CREAM_HI)   # the step
    d.rectangle([60, 189, 99, 189], fill=H_CREAM_LO)
    for x in (54, 102):                                           # a lamp either side: dim gold
        d.rectangle([x, 150, x + 3, 157], fill=INK); d.rectangle([x + 1, 151, x + 2, 156], fill=H_GOLD)
        d.point((x + 1, 152), fill=H_GOLD_HI)
        d.rectangle([x + 1, 148, x + 2, 149], fill=INK)
    d.rectangle([58, 134, 101, 145], fill=H_GOLD)                 # the name board
    d.rectangle([59, 135, 100, 144], fill=P_GLASS)
    text(d, 'WHISKY', 80 - text_width('WHISKY') // 2, 136, H_CREAM)
    # ---- the kiln tower rising through the roof --------------------------------
    brickwork(d, 48, 62, 111, 130, east=6)
    d.rectangle([46, 60, 113, 63], fill=H_CREAM); d.rectangle([46, 60, 113, 60], fill=H_CREAM_HI)   # a stone band
    d.rectangle([108, 61, 113, 63], fill=H_CREAM_LO); d.rectangle([46, 63, 113, 63], fill=H_CREAM_LO)
    d.rectangle([48, 64, 111, 66], fill=H_BRICK_LO)               # the pagoda's shade
    d.rectangle([48, 128, 111, 130], fill=H_BRICK_LO)
    for x in (58, 88):                                            # louvred vents
        d.rectangle([x, 76, x + 13, 100], fill=H_CREAM)
        d.rectangle([x, 76, x, 100], fill=H_CREAM_HI); d.rectangle([x + 13, 76, x + 13, 100], fill=H_CREAM_LO)
        for y in range(78, 99):
            d.rectangle([x + 2, y, x + 11, y], fill=(P_GLASS_LO, P_GLASS, H_RIDGE)[(y - 78) % 3])
        d.rectangle([x + 2, 78, x + 11, 79], fill=P_GLASS_LO)
        d.rectangle([x - 1, 100, x + 14, 101], fill=H_CREAM_HI); d.rectangle([x - 1, 102, x + 14, 102], fill=H_BRICK_LO)
    # ---- the pagoda roof: a steep hipped roof, a louvred lantern, a little cap --
    hip_roof(d, 34, 58, (cx - 12, cx + 11), 30, 12)
    eave(d, 36, 123, 59)
    d.rectangle([36, 61, 123, 61], fill=ROOF_TILE[0])
    d.rectangle([cx - 10, 23, cx + 9, 33], fill=H_CREAM_LO)       # the lantern
    for y in range(24, 34, 3):
        d.rectangle([cx - 9, y, cx + 8, y], fill=H_CREAM_DK)
    d.rectangle([cx - 10, 23, cx - 10, 33], fill=H_CREAM); d.rectangle([cx + 7, 23, cx + 9, 33], fill=H_CREAM_DK)
    d.rectangle([cx - 10, 23, cx + 9, 23], fill=H_CREAM_DK)
    hip_roof(d, 10, 20, (cx - 3, cx + 2), 13, 5)
    eave(d, cx - 17, cx + 16, 21)
    d.rectangle([cx - 1, 3, cx, 9], fill=H_RIDGE_HI); d.rectangle([cx, 3, cx, 9], fill=H_RIDGE)   # the finial
    d.rectangle([cx - 2, 4, cx + 1, 6], fill=H_GOLD); d.point((cx - 2, 4), fill=H_GOLD_HI)
    outline(im)
    return im


def cask(d, cx, cy, r=13):
    """A cask seen end on: an iron hoop, the chime, the head's boards lit from the upper left, a bung."""
    for dy, hw in zip(range(-r, r + 1), disc(r)):
        for dx in range(-hw, hw + 1):
            q, lean = dx * dx + dy * dy, dx + dy
            if q > (r - 2) * (r - 2) + 2:
                c = H_HOOP_HI if lean * 2 < -r else H_HOOP_LO if lean * 2 > r else H_HOOP
            elif q > (r - 3) * (r - 3) + 2:
                c = H_OAK_DK
            elif (dx + r) % 4 == 1:
                c = H_OAK_DK if lean > 0 else H_OAK_LO
            else:
                c = H_OAK_HI if lean * 10 < -5 * r else H_OAK_LO if lean * 10 > 6 * r else H_OAK
            d.point((cx + dx, cy + dy), fill=c)
    d.rectangle([cx - 4, cy - 3, cx + 3, cy + 1], fill=H_CREAM)   # the stencil, and the bung
    d.rectangle([cx - 3, cy - 1, cx + 2, cy - 1], fill=INK)
    d.rectangle([cx - 3, cy + 5, cx - 2, cy + 6], fill=H_OAK_DK)


def barrels():
    im, d = canvas(2, 2)                 # 64 x 64
    ground_shade(d, 32, 57, 29)
    d.rectangle([4, 57, 59, 60], fill=H_OAK_LO); d.rectangle([4, 57, 59, 57], fill=H_OAK)    # the rack
    d.rectangle([4, 60, 59, 60], fill=H_OAK_DK)
    for x in (4, 32, 59):                                         # the chocks
        for k in range(4):
            d.rectangle([x - k, 53 + k, x + k, 53 + k], fill=H_OAK_LO if k else H_OAK)
    cask(d, 18, 44); cask(d, 46, 44); cask(d, 32, 20)
    px = im.load()
    for dx in range(-9, 10):                                      # the top cask's shade on the two under it
        for y in range(31, 36):
            if px[32 + dx, y] in (H_OAK, H_OAK_HI):
                px[32 + dx, y] = H_OAK_LO
    outline(im)
    return im
```
