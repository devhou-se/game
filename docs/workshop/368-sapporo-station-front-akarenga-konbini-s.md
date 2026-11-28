# Sapporo: the station front, the Akarenga, the konbini and the streetcar in the house look (#368, part 4 of #305, under #289)

## Context

Four sprites of `gamev2/tools/generate_sapporo_art.py` are still in the old Hokkaido palette: flat fills,
windows lit yellow (`WARM` `f6dc8c`), off-pack colours (25 of them, among them `a9b4bb 6583bd 5f6a80 434b60
b8614a cf7c63 9a4c39 74382e 3d6a52 5d8f70 294a3b 2f93b0 f08a3c f2f5fb c9d6ea f6dc8c f9c22e 3a5fb0`), and
Pillow `ellipse` / `pieslice` / `polygon` / slanted `line` calls.

| Builder | Key | Size | Where a player sees it |
|---|---|---|---|
| `station_front()` | `sapporo-station-front_0_0` | 10x7 (640x448) | Sapporo, at (24,4) |
| `akarenga()` | `sapporo-akarenga_0_0` | 7x6 (448x384) | Sapporo, at (2,11) |
| `konbini()` | `sapporo-konbini_0_0` | 4x3 (256x192) | **nowhere**: drawn and not placed (the town uses `seven-eleven`); only in the tool's `--sheet` / `--scenes` |
| `streetcar()` | `sapporo-streetcar_0_0` | 5x3 (320x192) | the ambient tram of Sapporo's `tramways` (row 48); browser only, not in `play.js render` |

"The Sapporo arch" of the ticket is `arched()`, the Akarenga's round-headed window helper. `PIECES` has no
arch key of its own (`odori-arch` is gone), so the key that uses it is `sapporo-akarenga_0_0`.

Outcome: the four are redrawn in place in the house look (`tools/house_look.py`; "House look: GuttyKreum"
in `gamev2/docs/generators-and-checks.md`): sheet colours only, dark glass with a slanted glare, roofs
shaded from the upper left, the pack's ink. Keys, sizes, anchors, `door` / `solid` entries, `config.json`,
maps and `Glows.js` do not change. `office_brick`, `office_glass`, `tram_pole` and the rails are not touched.

## Approach

A prototype of all four was drawn and looked at beside the old sprites and in the town render (images with
the ticket's media: `368-prototype-old-above-new.png`, `368-station-render-before-after.png`,
`368-akarenga-render-before-after.png`; they may not be on the implementer's disk). It is what this design
describes; the implementer may tune pixels as long as the rules of the test below hold.

1. **Rewrite the four builders, do not recolour them.** A colour swap (as `odori_finish` does) cannot turn
   lit windows into dark glass or give faces a lit and a shaded edge. Each builder keeps its geometry
   rectangle for rectangle (same canvas, same doors on the same cells, same snow caps and drifts with the
   same seeds) and is repainted from a new block of pack ramps, `S_*`.
2. **Nothing that other tools import changes.** `line_art`, `generate_tokyo_art`, `generate_sendai_town_art`,
   `generate_fukuoka_town_art`, `generate_osaka_art`, `generate_asahikawa_art` and `generate_kanazawa_art`
   import `BRICK*`, `SLATE*`, `WARM`, `DARK`, `brick`, `glazing`, `glass_door`, `star`, `glyphs`, `lantern`
   and more from this module. Leave every existing module-level name and shared helper as it is (also
   `ORANGE`, `TRAM*`: `tram_pole` uses `TRAM*`). The new look is new names beside them. Only `arched()` and
   `pioneer_star()` are rewritten in place: nothing outside `akarenga()` calls them.
3. **Integer drawing only** in the four builders: rectangles, points, `isqrt`. Circles and stars are
   point-in-shape tests, so every Pillow paints the same pixels.
4. **Snow** is still laid by `snow_cap` / `drift` (the shared helpers, unchanged) in the old `SNOW` /
   `SNOW_LO`, then shaded onto the pack's blues by #302's `form(im, O_SNOW, O_SNOW_OLD)` in the finisher.
5. **Ink is `0a1627`** (`outline(im)`, as today): it is the pack's silhouette colour and what `house_look.INK`
   is. (#302 and #366 use `080d16` for Odori and Susukino; both are the pack's. See Risks.)
6. **Lettering** is the game's PixelMplus12 through `house_look.text` (`SAPPORO` on the station's board,
   `コンビニ` on the konbini's fascia), 1-bit at its own size, so a sprite has one pixel size. The old 5x7
   `glyphs` at scale 2 is not used in these four.
7. **Lit things stay under their night glows** (`Glows.SPRITES`: the station's clock, board, two shop-window
   spots, doors; the konbini's front): the shapes do not move, only their daytime colour does.

## Changes

### `gamev2/tools/generate_sapporo_art.py`

Add `import house_look as hl` and `from generate_sendai_art import pane as dark_pane` beside the existing
`from generate_sendai_art import repaint, P_INK` (line 978; #366 adds the same two lines: keep one copy when
rebasing). Do not use Sendai's `P_ROOF_LO` / `P_JOIN_LO` (off-pack on this branch).

Add this block directly above the `# Station front (second pass)` banner (line 1335; `streetcar()` above it
resolves the names when called). All colours are in the sheets.

```python
# The house look for the station front, the Akarenga, the konbini and the streetcar: the pack's colours, light to dark
S_WHITE = rgb('fafcfd')
S_STONE = [rgb(c) for c in ('fafcfd', 'd1e2eb', 'bcc7cc', '94a2a8', '848295', '575f79', '47485d')]
S_CREAM = [rgb(c) for c in ('fafcfd', 'e4cecc', 'be9e8c', '8e7366')]
S_BRICK = [rgb(c) for c in ('e78d7b', 'd16b56', 'c66347', 'aa4d31', '904a37', '8a3a22')]
S_SLATE = [rgb(c) for c in ('698592', '5b6c79', '444f5e', '434857', '2e4040')]
S_COPPER = [rgb(c) for c in ('93c297', '6c8e7f', '508582', '506b6b', '4a6262', '395050', '2e4040')]
S_BLUE = [rgb(c) for c in ('7db9fa', '588cc6', '425faa', '314b8e', '172459')]
S_GOLD = [rgb(c) for c in ('f3d890', 'c6a663', 'a7843b')]
S_WOOD = [rgb(c) for c in ('bb8971', '86624f', '594b45')]
S_ORANGE = [rgb(c) for c in ('f6a583', 'ce6a42', 'aa4d31')]
S_GLASS, S_GLASS_LO, S_GLARE, S_BAR, S_SHELF = rgb('2c2d51'), rgb('2a3151'), rgb('4b6396'), rgb('444679'), rgb('8689a6')
S_DARK = rgb('2a2636')
S_GOODS = [rgb(c) for c in ('e78d7b', '588cc6', 'fafcfd', '508582', 'aa4d31', 'c6a663')]
# used once, literally: 'dae2e4' (fascia in shade), 'a4b0b5' (the konbini's riser and step), '191c2a' (the tram's blind)


def box(d, x0, y0, x1, y1, tones):
    """A face lit from the upper left: tones (hi, base, lo) - base, its top row and left column hi,
    its bottom row and right column lo."""
    hi, base, lo = tones
    d.rectangle([x0, y0, x1, y1], fill=base)
    d.rectangle([x0, y0, x1, y0], fill=hi); d.rectangle([x0, y0, x0, y1], fill=hi)
    d.rectangle([x0, y1, x1, y1], fill=lo); d.rectangle([x1, y0, x1, y1], fill=lo)


def s_brick(d, x0, y0, x1, y1, shade=False):
    """brick()'s running bond in the pack's reds; `shade` for a face turned from the light."""
    base, hi, lo, dk = ((S_BRICK[3], S_BRICK[3], S_BRICK[5], S_BRICK[4]) if shade
                        else (S_BRICK[2], S_BRICK[1], S_BRICK[3], S_BRICK[3]))
    for y in range(y0, y1 + 1):
        course = (y - y0) // 3
        for x in range(x0, x1 + 1):
            if (y - y0) % 3 == 2 or (x + course * 4) % 8 == 0:
                c = lo
            else:
                k = ((x + course * 4) // 8 * 7 + course * 13) % 11
                c = hi if k == 0 else (dk if k == 5 else base)
            d.point((x, y), fill=c)


def curtain(d, x0, y0, x1, y1, cw, ch, step=24):
    """A wall of dark glass: one slanted glare across all of it, three pixels wide every `step`,
    then the bars of its grid."""
    d.rectangle([x0, y0, x1, y1], fill=S_GLASS)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            k = (x - x0 + y1 - y) % step            # runs up to the right
            if k < 3:
                d.point((x, y), fill=S_GLARE)
            elif k == 6:
                d.point((x, y), fill=S_BAR)
    for y in range(y0, y1 + 1, ch):
        d.rectangle([x0, y, x1, y], fill=S_BAR)
        if y + 1 <= y1:
            d.rectangle([x0, y + 1, x1, y + 1], fill=S_GLASS_LO)
    for x in range(x0, x1 + 1, cw):
        d.rectangle([x, y0, x, y1], fill=S_BAR)
    d.rectangle([x1, y0, x1, y1], fill=S_BAR); d.rectangle([x0, y1, x1, y1], fill=S_BAR)


def disc(d, cx2, cy2, r2, colour, test=None):
    """A filled circle by integer test, in doubled coordinates: centre (cx2/2, cy2/2), diameter r2;
    `test(u, v)` keeps a part of it (a shaded crescent)."""
    for y in range((cy2 - r2) // 2 - 1, (cy2 + r2) // 2 + 2):
        for x in range((cx2 - r2) // 2 - 1, (cx2 + r2) // 2 + 2):
            u, v = 2 * x + 1 - cx2, 2 * y + 1 - cy2
            if u * u + v * v <= r2 * r2 and (test is None or test(u, v)):
                d.point((x, y), fill=colour)


def s_star(d, cx2, cy2, r, fill, lo, edge=None):
    """A five-pointed star by integer test (no polygon), centre (cx2/2, cy2/2): the half turned from
    the light in `lo`, its rim in `edge` if one is given."""
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = 2 * r if k % 2 == 0 else 2 * r * 0.42
        pts.append((round(cx2 + rr * math.cos(a)), round(cy2 + rr * math.sin(a))))
    inside = set()
    for y in range((cy2 - 2 * r) // 2 - 1, (cy2 + 2 * r) // 2 + 2):
        for x in range((cx2 - 2 * r) // 2 - 1, (cx2 + 2 * r) // 2 + 2):
            px, py, n = 2 * x + 1, 2 * y + 1, 0
            for i in range(10):
                (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 10]
                if (ay > py) != (by > py) and ((px - ax) * (by - ay) < (py - ay) * (bx - ax)) == (by > ay):
                    n += 1
            if n % 2:
                inside.add((x, y))
    for x, y in sorted(inside):
        c = lo if 2 * x + 1 - cx2 + 2 * y + 1 - cy2 > 0 else fill
        if edge and any(q not in inside for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            c = edge
        d.point((x, y), fill=c)


def s_door(d, x0, y0, x1, y1):
    """One sliding leaf: a steel frame, blue glass with a streak of light, a dark head, a kick rail."""
    d.rectangle([x0, y0, x1, y1], fill=S_STONE[3])
    d.rectangle([x0, y0, x0, y1], fill=S_STONE[1])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 3], fill=S_BLUE[2])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 2], fill=S_GLASS)
    for t in range(y1 - 5 - (y0 + 3) + 1):
        x, y = x0 + 2 + t // 3, y1 - 5 - t
        if x <= x1 - 3:
            d.point((x, y), fill=S_BLUE[1]); d.point((x + 1, y), fill=S_BLUE[0])
    d.rectangle([x0 + 1, y1 - 2, x1 - 1, y1], fill=S_STONE[5])


def shop_window(d, x0, y0, x1, y1, shelves, step=11, seed=0):
    """Dark glass in a navy frame, goods on shelves showing through, the glare over them."""
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=NAVY)
    d.rectangle([x0, y0, x1, y1], fill=S_GLASS)
    for row, sy in enumerate(shelves):
        d.rectangle([x0 + 1, sy, x1 - 1, sy], fill=S_SHELF)
        for n, x in enumerate(range(x0 + 2, x1 - 1, 3)):
            d.rectangle([x, sy - 4 + (n + row + seed) % 2, x + 1, sy - 1],
                        fill=S_GOODS[(n * 3 + row * 5 + seed) % len(S_GOODS)])
    for k in range(-(y1 - y0), x1 - x0 + 1, step):
        for t in range(y1 - y0 + 1):
            x, y = x0 + k + t, y1 - t
            if x0 <= x <= x1:
                d.point((x, y), fill=S_GLARE)
                if x + 1 <= x1:
                    d.point((x + 1, y), fill=S_GLASS_LO)
    d.rectangle([x0, y0, x1, y0 + 1], fill=S_GLASS_LO)


def slate(d, rows, shade=False):
    """tiles() in the pack's slate; `shade` for a slope turned from the light."""
    a, b = (S_SLATE[3], S_SLATE[4]) if shade else (S_SLATE[1], S_SLATE[2])
    tiles(d, rows, a, b, step=3)


def s_finish(im):
    """The snow shaded onto the pack's blues, then the ink silhouette."""
    form(im, O_SNOW, O_SNOW_OLD); outline(im)
    return im
```

`arched()` and `pioneer_star()` become (the `lit` parameter goes; drop it at the call sites):

```python
def arched(d, x, y0, y1, w=9):
    """A tall round-headed window in a white stone surround: dark glass, a glare, white sash bars."""
    def inset(r, w_):
        dy = w_ - 1 - 2 * r
        return (w_ - math.isqrt(w_ * w_ - dy * dy)) // 2 if dy > 0 else 0
    for r in range(y1 - y0 + 3):                    # the surround, one pixel outside the glass
        y, i = y0 - 1 + r, inset(r, w + 2)
        d.rectangle([x - 1 + i, y, x + w - i, y], fill=S_CREAM[1])
        d.point((x - 1 + i, y), fill=S_CREAM[0]); d.point((x + w - i, y), fill=S_CREAM[2])
    for r in range(y1 - y0 + 1):
        y, i = y0 + r, inset(r, w)
        for gx in range(x + i, x + w - i):
            k = (gx - x + y1 - y) % 9
            d.point((gx, y), fill=S_GLARE if k == 4 else (S_GLASS_LO if r < 2 or k == 5 else S_GLASS))
    d.rectangle([x + w // 2, y0 + 1, x + w // 2, y1], fill=S_CREAM[1])
    d.rectangle([x, y0 + w // 2 + 4, x + w - 1, y0 + w // 2 + 4], fill=S_CREAM[1])
    d.rectangle([x - 1, y1 + 1, x + w, y1 + 1], fill=S_CREAM[0])       # the sill
    d.rectangle([x - 1, y1 + 2, x + w, y1 + 2], fill=S_BRICK[5])       # and its shadow


def pioneer_star(d, cx, cy, r=5):
    """Hokkaido's red pioneer star on a white roundel."""
    disc(d, 2 * cx + 1, 2 * cy + 1, 2 * r + 5, S_WHITE)
    disc(d, 2 * cx + 1, 2 * cy + 1, 2 * r + 5, S_STONE[1], test=lambda u, v: u + v >= 2 * r + 4)
    s_star(d, 2 * cx + 1, 2 * cy + 1, r, S_BRICK[1], S_BRICK[3])
```

The builders. Coordinates are half-size pixels and are the old builder's unless given; `ST`, `CR`, `BR`,
`CU` are `S_STONE`, `S_CREAM`, `S_BRICK`, `S_COPPER`. Every builder ends `return s_finish(im)`. Vertical and
horizontal `d.line` calls that remain (snow) become `d.rectangle`.

**`streetcar()`** (bounds unchanged: doubled (0,22)-(320,190))

| Part | Now |
|---|---|
| Pantograph | bar `[66,12,94,13]` `ST[5]`, top row `ST[4]`; arms by points, `for t in range(19)`: `(70+t, 14+t)` `ST[6]`, `(90-t, 14+t)` `ST[5]`; base `[68,33,92,35]` `ST[4]`, top row `ST[3]` |
| Body | rows 36..86 from x `3+i` to `156-i`; corner inset `i` = `(5,3,2,1,1,0,0)` for rows 36..42, `(0,0,1,1,2,3)` for rows 81..86, else 0. Cream `CR[1]` to row 63 (rows 62-63 `CR[2]`); row 64 `CU[1]`; rows 66-67 `S_WHITE`; row 68 `CU[5]`; rows 65, 69-75 `CU[2]`; 76-79 `CU[3]`; 80-86 `CU[5]`. Far end x 150..156, rows 43..80: `CR[2]` above the waist, `CU[5]` below, the stripe `ST[1]`. Lit column x 3, rows 43..63, `S_WHITE` |
| Roof | rows 34..42 from `5+i` to `154-i`, `i` = `(4,2,1,1,0,0,0,0,0)`: `ST[3]`, rows 41-42 `ST[4]`; `[9,34,150,34]` `ST[1]`; `[5,42,154,42]` `ST[5]`; ribs `[x,36,x,40]` `ST[4]` for x in `range(14,150,8)`; the two roof boxes `box(…, (ST[2], ST[4], ST[5]))`; the four snow caps as before |
| Windows | each `[x,46,x+14,61]` `NAVY`, `dark_pane(d, x+1, 47, x+13, 60, step=8)`, sash bar row 52 `NAVY`, row 62 `CR[3]` under it |
| Doors | `[x,45,x+11,82]` `CU[5]`; `dark_pane` `[x+1,47,x+5,66]` and `[x+7,47,x+10,66]` (`step=7`); panel `[x+1,69,x+10,81]` `CU[3]`, top row `CU[2]`, split column x+6 `CU[5]`, bottom row `CU[5]` |
| Cabs, blind | `dark_pane(d, 5, 47, 10, 61, step=7)`; far cab `[150,47,154,61]` `S_GLASS_LO`; blind `[58,43,101,45]` `191c2a` with `S_GOLD[1]` points at y 44, x in `range(66,94,3)` |
| Lamps | head `[4,72,6,75]` `S_GOLD[1]`, point (4,72) `S_GOLD[0]`, bottom row `S_GOLD[2]`; tail `[154,72,155,75]` `BR[1]`, bottom row `BR[3]` |
| Roundel | `disc(d,160,152,14,S_WHITE)`; crescent `ST[1]` where `u+v >= 12`; `s_star(d,160,152,5,BR[1],BR[3])` |
| Under | skirt `[10,86,149,89]` `S_DARK`; wheels x in (22,40,112,130): `disc(d,2*x+10,178,10,ST[6])`, `S_DARK` where `u+v >= 6`, hub `disc(…,4,ST[4])`; bars `ST[6]`; near fender `ST[4]` with top row `ST[2]`, far fender `ST[6]` |

**`station_front()`** (bounds unchanged: doubled (0,0)-(640,448); `cx = 160`)

| Part | Now |
|---|---|
| Tower stub | `ST[2]`, left column `ST[0]`, east end `[284,17,291,110]` `ST[4]`; `curtain(d,227,22,281,108,cw=6,ch=10,step=20)`; fins two columns (`ST[2]`, `ST[4]`) at x in (238,250,262,274); crown `[220,12,293,17]` `ST[1]`, top row `ST[0]`, bottom row `ST[4]`, east `[286,13,293,16]` `ST[3]`; mast `ST[6]`, tip `BR[1]` |
| Wings | `ST[2]`; courses (rows `range(104,170,11)`) and perpends (every 20 px, rows 100..170) `ST[3]`; east end `[306,101,313,218]` `ST[4]` with courses `ST[5]`; parapet `[4,96,315,100]` `ST[1]`, top row `ST[0]`, bottom row `ST[4]`, east `[308,97,315,99]` `ST[3]`; its shadow row 101 (x 6..305) `ST[3]` |
| Window ribbons | per ribbon `(x0,x1,y0)`: frame `[x0-1,y0-1,x1+1,y0+14]` `ST[6]`; `dark_pane(d,x0,y0,x1,y0+13,step=12)`; mullions `ST[4]` at x in `range(x0+8,x1,9)`; sill row y0+15 `ST[1]`, row y0+16 `ST[4]` |
| Hall | `[110,44,209,218]` `ST[2]`; lit pier `[110,44,114,218]` `ST[1]`, column 110 `ST[0]`; shaded pier `[205,49,209,218]` `ST[4]`; head `[110,44,209,48]` `ST[1]`, row 44 `ST[0]`, `[115,48,204,48]` `ST[4]`; `curtain(d,115,49,204,170,cw=9,ch=10,step=28)` |
| Clock | `disc(d,2*cx,161,56,INK)`; `52` `NAVY`, `S_BLUE[3]` where `u+v < -24`; `44` `ST[1]`; `42` `S_WHITE`, `ST[1]` where `u+v > 34`; `s_star(d,2*cx,161,15,S_BLUE[1],S_BLUE[2],edge=S_BLUE[3])`; hour marks `NAVY` at `(160,62) (169,64) (176,71) (178,80) (176,90) (169,97) (160,100) (150,97) (143,90) (140,80) (143,71) (150,64)`, 2x2 at every third (the first is 12 o'clock), else one pixel; hands `INK`: `for t in range(10)`: `[cx-t, 80-t*7//9, cx-t+1, 80-t*7//9]`, `for t in range(17)`: point `(cx+t*6//16, 80-t)`; hub `[cx-1,79,cx,80]` `S_GOLD[1]` |
| Name board | `[116,116,203,137]` `INK`; face `[117,117,202,136]` `NAVY`, top row and left column `S_BLUE[3]`; `SAPPORO` letter by letter at pitch 11: `x = cx - 71//2`, glyph `i` at `x + i*11 + (5 - hl.text_size(ch)[0])//2`, y 122, `hl.text(im, …, ch, S_WHITE, shadow=INK)`; rule `[124,133,195,133]` `S_GOLD[1]` |
| Canopy | `[0,172,319,178]` `ST[3]`, top row `ST[1]`, rows 177-178 `ST[5]`; snow cap as before |
| Ground floor | wall `[6,179,313,218]` `ST[4]`; canopy's shadow rows 179-182 `ST[6]`, row 183 `ST[5]` |
| Shop windows | same loop and skip; each `shop_window(d, x, 186, x+17, 205, shelves=(197,204) if i % 3 != 1 else (), step=9, seed=i)`, mullion `[x+8,186,x+8,205]` `NAVY`; riser `[x-1,207,x+18,213]` `ST[3]`, top row `ST[1]`, bottom row `ST[5]`. **No yellow.** |
| Doors | bay `[129,183,191,218]` `NAVY`; transom `[130,184,190,187]` `ST[5]`; for x in (131,146,161,176): `s_door(d,x,188,x+6,218)`, `s_door(d,x+7,188,x+13,218)`, pulls `[x+5,201,x+5,205]` and `[x+8,201,x+8,205]` `ST[0]` |
| Columns, base | columns three columns wide (`ST[1]`, `ST[2]`, `ST[5]`) at the old x; base `[4,218,315,222]` `ST[3]`, top row `ST[1]`, bottom row `ST[5]`; snow caps and drifts as before |

**`akarenga()`** (bounds unchanged: doubled (6,0)-(442,384); `cx = 112`; the dome and the star stay)

| Part | Now |
|---|---|
| Drum | `s_brick(96,46,127,74)`, `s_brick(118,46,127,74, shade=True)`, lit column x 96 `BR[1]`, row 47 `BR[5]`; windows `[x,54,x+4,66]` `CR[1]` with glass `[x+1,55,x+3,65]` `S_GLASS` (two head rows `S_GLASS_LO`, a three-point glare at (x+1,62) (x+2,61) (x+3,60)), right column `CR[2]`; cornice `[93,43,130,46]` `CR[1]`, top `CR[0]`, bottom and east end `[124,44,130,45]` `CR[2]` |
| Dome | rows 13..42: `v = 43 - y`, `hw = isqrt(1225 * (900 - v*v)) // 60`, span `112-hw .. 111+hw`; gore `gi = (x - xa) * 5 // (2*hw)`, colour `CU[1+gi]`; where `gi` changes along the row, a rib: `CU[0]` if `gi <= 2` else `CU[6]`; rows 40-42 one tone darker (`CU[min(6, 2+gi)]`, ribs kept). Snow on the crown as before, its top taken from the same `hw` (first dome row whose span holds x) instead of `sqrt` |
| Lantern | `[107,8,116,15]` `CR[1]`, left column `CR[0]`, `[113,8,116,15]` `CR[2]`, slit `[109,10,110,14]` `S_GLASS`; cap `[105,6,118,8]` `CU[3]`, top row `CU[1]`, bottom row `CU[5]`; finial `ST[6]` |
| Slate roof | `slate(d, rows)` on the old rows; then per row the two leftmost pixels `S_SLATE[0]` and the last ten `S_SLATE[3]` (`S_SLATE[4]` where `y % 3 == 2`); snow caps as before |
| Turrets | `s_brick(x,64,x+11,80)`, `s_brick(x+8,64,x+11,80, shade=True)`, lit column `BR[1]`; louvre `[x+3,68,x+6,76]` `S_GLASS`, head two rows `S_GLASS_LO`, row 72 `S_BAR`; cap `[x-2,61,x+13,64]` `CU[3]`, top `CU[1]`, bottom `CU[5]`, east `[x+10,62,x+13,63]` `CU[4]` |
| Brick front | `s_brick(8,98,215,183)`, `s_brick(208,98,215,183, shade=True)`; cornice's shadow row 100 (x 8..207) `BR[4]`; cornice `[6,96,217,99]` `CR[1]` / top `CR[0]` / bottom `CR[2]`; string course rows 137-138 `CR[1]`, row 137 `CR[0]`, x 208..215 `CR[2]`, row 139 `BR[5]` |
| Basement | `[8,172,215,183]` `ST[2]`, top row `ST[0]`, joints every 12 px from x 14 and row 178 `ST[3]`, bottom row and east end `[208,173,215,183]` `ST[4]` |
| Windows | every `arched(...)` call without `lit`: all dark glass |
| Quoins | 3x3 `CR[1]` with bottom row `CR[2]`; the east end's (x1 == 215) `CR[2]` with `CR[3]` |
| End pavilions | `slate(d, rows)`, then `slate(d, [(y, pc+1, b) for y, a, b in rows if b > pc], shade=True)`; snow on the lit slope as before; finial `ST[6]`; cornice as the main one |
| Centre gable | the old loop with the bond's tones: lit `BR[2]` / joint `BR[3]`; where `x >= cx + w//2` `BR[3]` / joint `BR[5]`; rakes 3 px, left `CR[1]` with outer pixel `CR[0]`, right `CR[2]`; snow, stub (`CR[1]`, `[cx+1,58,cx+2,66]` `CR[2]`) and its cap as before; `pioneer_star(d, cx, 83, 6)`; cornice; the three `arched` |
| Porch | `[94,142,129,183]` `CR[1]`, left column `CR[0]`, `[124,143,129,183]` `CR[2]`; entablature `[91,139,132,142]` `CR[1]` / top `CR[0]` / bottom `CR[2]`, its shadow `[95,143,123,143]` `CR[2]` |
| Door | arch rows: `for r in range(w//2)`: `dy = w-1-2r`, `i = (w - isqrt(w*w - dy*dy)) // 2`, row `y0+r` from `x0+i` to `x0+w-1-i`. Opening `[100,157,123,183]` plus arch rows `(100,145,24)` in `S_WOOD[2]`; fanlight arch rows `(102,147,20)` dark glass: `k = (x-102+156-y) % 9`, `S_GLARE` if `k == 4`, `S_GLASS_LO` if `y < 149 or k == 5`, else `S_GLASS`; bars `[111,147,112,156]` and columns x 105, 118 (rows 150..156) `S_WOOD[2]`; leaves `[x0,158,x0+8,183]` for x0 in (102,113): `S_WOOD[1]`, top row and left column `S_WOOD[0]`, pane `[x0+2,161,x0+6,170]` `S_GLASS` (head `S_GLASS_LO`, three-point glare), lower panel `[x0+2,174,x0+6,180]` `S_WOOD[2]` with `[x0+3,175,x0+6,180]` `S_WOOD[1]`; knobs `S_GOLD[1]` |
| Steps, plinths | steps `ST[1]` (first) / `ST[2]`, each with its lower row `ST[4]`; plinths `ST[4]`, top row `ST[2]`, bottom row `ST[5]`; drifts as before |

**`konbini()`** (unplaced; the mark stays the invented snow crystal, no brand; `OR = S_ORANGE`, teal `CU[2]` / `CU[4]`)

| Part | Now |
|---|---|
| Roof, seen from above | `[2,7,125,23]` `ST[3]`, top row and left column `ST[1]`; inner line `[5,10,122,20]` `NAVY`; field `[6,11,121,19]` `S_SLATE[1]`; for `n, x in enumerate(range(6,121,9))`: joint column `S_SLATE[2]`, lit top `[x+1,11,min(x+8,121),11]` `S_SLATE[0]`, cross joint at `y = 13 + n%3*2` `S_SLATE[2]`; row 19 and `[119,11,121,19]` `S_SLATE[3]`; front coping row 22 `ST[4]`, row 23 `ST[5]` |
| Condenser | `[86,9,108,19]` `INK`; `[87,10,107,18]` `ST[3]`, top row `ST[1]`; grille `[89,12,99,17]` `ST[5]` with `[91,13,97,16]` `S_DARK`; two `S_GLASS` dots `[102,12,104,13]`, `[102,15,104,16]`; shade `[88,20,109,20]` `S_SLATE[4]`; `snow_cap(d,86,108,6,3,seed=2)`, `snow_cap(d,2,80,4,4,seed=9)`, `snow_cap(d,112,125,4,4,seed=4)` |
| Fascia | body `[4,24,123,91]` `S_WHITE`, row 24 `NAVY`; rows 43-44 `dae2e4`; orange stripe rows 26-28 `OR[1]` (row 28 `OR[2]`); teal stripe rows 40-42 `CU[2]` (row 42 `CU[4]`); shaded end `[116,25,123,44]` `ST[1]` with the stripes `OR[2]` / `CU[4]`; `コンビニ`: `w, _ = hl.text_size('コンビニ')`, `hl.text(im, 68 - w//2, 29, 'コンビニ', NAVY)`; mark `[11,29,22,39]` `NAVY`, `[12,30,21,38]` `OR[1]` (top row `OR[0]`, bottom `OR[2]`), the white crystal as before |
| Shopfront | `[4,45,123,90]` `CR[1]`, row 45 `NAVY`, rows 46-47 `CR[2]`; for `(x0,x1)` in ((7,30),(65,120)): `shop_window(d,x0,48,x1,84, shelves=(60,71,82), step=11, seed=x0)`, mullions `NAVY` at `range(x0+18,x1,19)`, riser `[x0-1,86,x1+1,90]` `a4b0b5` / top `ST[1]` / rows 89-90 `ST[5]`; posters as before in `S_WHITE` / `BR[1]` / `ST[4]` and `CU[2]` / `S_WHITE` / `CU[4]`; end piers `[4,45,5,90]` `S_WHITE`, `[122,45,123,90]` `ST[1]` |
| Doors | bay `[33,45,62,90]` `NAVY`; lintel `[34,46,61,48]` `OR[1]`, row 48 `OR[2]`; `s_door(d,34,49,47,90)`, `s_door(d,48,49,61,90)`; meeting stile `[47,49,48,90]` `INK`; pulls `[45,66,46,71]`, `[49,66,50,71]` `ST[1]` |
| Step, mat, nobori | step `[2,91,125,94]` `a4b0b5`, top `ST[1]`, rows 93-94 `ST[5]`; mat `[34,91,61,94]` `ST[6]`, top `ST[5]`; pole columns `ST[2]`, `ST[5]`; banner `[12,53,23,79]` `NAVY`, `[13,54,23,78]` `BR[1]`, left column `BR[0]`, `[22,54,23,78]` `BR[3]`, white blocks as before; drifts as before |

Also in this file: the module docstring (lines 9-25 and 71-72: these four are in the house look, their
windows dark glass) and the `PIECES` descriptions that say "lit shop windows" (line 2135) and "lit glass
front" (konbini; also `konbini()`'s docstring, line 1560). `PIECES` sizes, `door` and `solid` stay.

### Generated files

- `gamev2/assets/sprites/sapporo-station-front_0_0.png`, `sapporo-akarenga_0_0.png`,
  `sapporo-konbini_0_0.png`, `sapporo-streetcar_0_0.png`. The tool rewrites all 63 of its PNGs with the same
  pixels and new bytes: `git checkout` the other 59. `config.json` must come out unchanged.
- `gamev2/assets/map/*`: `python3 tools/make_worldmap.py --pil`, in its own commit.

### Docs

`gamev2/docs/landmarks-and-towns.md`, "Sapporo's own art": one sentence after the Odori one - the station
front, the Akarenga, the konbini and the streetcar are in the house look (`S_*` ramps, `s_finish`; dark
glass, never lit yellow; drawn with rectangles and integer tests). Nothing else: the night-glow table in
`buildings-and-street-props.md` describes the glows, which do not change.

### Test: `gamev2/tools/tests/house-look.test.js`

One new test, inserted **before** `'house_look: the ramps are the sheets\' colours…'` (not at the end of
this file or of `sapporo.test.js`: master and the sibling tickets append there). It uses the file's `png`,
`hex` and `sheets()`. Name: `'Sapporo: the station front, the Akarenga, the konbini and the streetcar are
in the sheets\' colours, dark glass and ink, at the sizes the map places them by (#289)'`. For each of the
four PNGs:

- size is cells x 64 (10x7, 7x6, 4x3, 5x3); alpha is 0 or 255 only; every 2x2 block is one colour;
- every opaque colour is in `sheets()`; none covers half the opaque pixels; at most 40 colours
  (the prototype: 26, 37, 37, 29);
- `0a1627`, `2c2d51` and `4b6396` are present (ink, dark glass, glare);
- every opaque pixel with a clear 4-neighbour inside the image is `0a1627` (a sprite that reaches the
  canvas edge has no ink there, as today: `outline` only inks clear pixels).

And: the drawn bounds (min/max opaque x, y) are (0,0)-(639,447) for the station, (6,0)-(441,383) for the
Akarenga, (0,22)-(319,189) for the streetcar; the Akarenga's pixel (224,166) and the streetcar's (158,150)
are `d16b56` (the stars); the Akarenga has `506b6b` or `6c8e7f` within rows 26..85 (the dome).

## Data and interfaces

None: no config, palette, map, world, `Glows.js` or interface change. In `generate_sapporo_art.py`, new
module-level names (`S_*`, `box`, `s_brick`, `curtain`, `disc`, `s_star`, `s_door`, `shop_window`, `slate`,
`s_finish`) and `arched()` without `lit`; nothing imports any of them or the four builders.

## Tests

From `gamev2/`:

```bash
node tools/play.js render Sapporo /tmp/before.png           # before any change
python3 tools/generate_sapporo_art.py --sheet /tmp/sheet.png --scenes /tmp/scenes
git status --short                                          # the four PNGs and the tool only, after the checkout above
python3 tools/make_worldmap.py --pil
node tools/play.js render Sapporo /tmp/after.png
node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check
python3 tools/check_generators.py; python3 tools/sync_cities.py --check
NODE_PATH=<dir with playwright-core>/node_modules PORT=8000 node tools/browser/regress.js   # server on 8000; REGRESS_TIME_SCALE=2 if slow
```

- The tool prints the same keys and sizes as before; `check_generators.py` shows no DRIFT.
- Look at before and after: the station is cells x 17..41, y 1..13; the Akarenga x 0..12, y 9..18. The
  konbini and the streetcar are not in the render: look at them in `/tmp/sheet.png` and
  `/tmp/scenes/` (station, clock tower and Susukino scenes).
- In a browser at `?notitle=1&nointro=1&date=2027-02-18` (the player starts at Sapporo (33,12), in front of
  the station): walk to the station doors and through them, to the Akarenga, and down to the tram line
  (row 48) to watch the streetcar pass; by day and with `&tod=night` (the glows still sit on the clock, the
  board, the shop windows and the doors); at desktop size and a phone size with `&touch=1`. Screenshots to
  `/work/media/`, looked at.
- The summary names any of the four that still reads flat, says that `office_brick`, `office_glass` and the
  rails were left as they are (the brick block beside the Akarenga still has lit yellow windows), that the
  konbini cannot be seen in play, and that no room was touched.
- Commits: `gamev2: … (#289)`, the art (tool, four PNGs, test, doc) and then the world map.

## Risks and open questions

- **The approved look (#278's comment) could not be read from here** (no GitHub access). The design follows
  the written recipe and the landed redraws (#279, #302, the 7-Eleven). If the owner's reference differs,
  tones move within the `S_*` ramps; the structure holds.
- **The station reads darker by day**: its hall, tower and ribbons were light blue glass and its shop
  windows yellow; all are now dark glass, as the ticket asks. At night the warm spots sit on dark glass
  with goods, not on yellow panes.
- **Ink**: these four keep `0a1627`; Odori and Susukino (#302, #366) are inked `080d16`. The two are one
  step apart and both the pack's. If the owner wants one ink per town, it is `outline(im, P_INK)` in
  `s_finish`, and `0a1627` -> `080d16` in the test.
- **Same file as #364, #365, #366** (and `world-map.png`): textual conflicts are unlikely (a new block and
  four builders nobody else edits) except the two import lines; after a rebase, rerun the tool and rebuild
  the world map.
- **Colour counts** are 26 to 37, above the recipe's 24 for a large sprite and inside the 30 to 60 its
  merged buildings run to; the test allows 40.
- **Snow** on these four is the pack's blues while the ground snow and neighbours not yet redrawn are the
  old whites (#355 / #357 own those).
- **The konbini's silhouette grows 4 px upward** (the roof is now seen from above). It is unplaced, so no
  map is affected; a later placement uses its unchanged 4x3 footprint and door cell.
- `s_star` and the old `star` take vertex positions from `math.cos` / `sin` and round them; the fill itself
  is integer. The hour marks are written out as a table for the same reason.
