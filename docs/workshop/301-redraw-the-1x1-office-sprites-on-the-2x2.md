# Design: the office sprites still in use, redrawn on the 2x2 grid in the house look (#301)

## Context

The house look (`gamev2/docs/generators-and-checks.md`, "House look: GuttyKreum"; helpers in
`gamev2/tools/house_look.py`, #279) draws at 32px a cell and doubles, so every drawn pixel is a 2x2 block on
screen. Six `office-*` sprites fail that test (shrink by 2, enlarge, compare): `office-clock`,
`office-plant-b`, `office-poster-chart`, `office-poster-menu`, `office-poster-photo`, `office-register`.

What they are, measured on this branch (`3af4a6b8`, which has #279 and #286):

- No tool draws them. They are slices of the old office pack (#23), in its Material colours (`424242`,
  `e51c23`, ...), not the GuttyKreum sheets'. Each is in fact 2x2 art **pasted one pixel off the grid** (shifted
  by (1,0), (1,0), (1,0), (0,1), (1,0), (1,1) in the order above), which is why they read as 1x1.
- Who still places them (`config.json` room layers and `tiled/*.tmj` agree):

| sprite | placed by | where |
|---|---|---|
| `office-register_0_0` | `generate_houses.py` `build_shop` (`Tops`, right cell of `office-counter2`), `generate_discount_stores.py` (`Tops`, on the till counter) | the 11 shop floors (`ShopAsahikawa1-4`, `ShopKaruizawa1-3`, `ShopSapporo1-4`) and `DonTakoteMarket` / `Osaka` / `Sapporo` |
| `office-poster-menu_0_0` | `generate_houses.py` `build_shop` (`Other`, wall row) | the 11 shop floors. It is the wall calendar: `Interactions.js` opens Time Travel on a bump |
| `office-poster-photo_0_0` | the same | the 11 shop floors |
| `office-plant-b_0_0` | `generate_discount_stores.py` `PLANTS` (`Collidables`, beside the door mat) | `DonTakoteOsaka`, `DonTakoteSapporo` |
| `office-clock_0_0` | nothing | **dropped by #286**: `generate_izakaya.py` hung it at Izakaya (9,2); the rebuilt room has `izakaya-in-wall-clock` |
| `office-poster-chart_0_0` | nothing | placed by no room, before #286 or after |

Outcome: the four sprites still placed are redrawn in the house look on the 2x2 grid, at the same keys, 64x64
size and centred anchor, by a tool `check_generators.py` runs. The two placed by nothing are left as they are.

## Approach

A new art tool, `gamev2/tools/generate_office_art.py`, draws the four with `house_look` (half size, `fill` /
`putpixel` / `pixmap` only, `hl.outline` for the ink silhouette, `hl.double`) and saves the four PNGs over the
old ones. It writes nothing else: the keys are already in `tilePalette` and `spriteMetadata`
(`{anchorX: 0.5, anchorY: 0.5, frameCount: 1}`), so `art_register` is **not** called and `config.json`, the
maps, the generators and `Interactions.js` do not change. This is the shape of `generate_cooler_art.py`
(which redraws `office-fridge` under its old key) with the style of `generate_izakaya_art.py`.

- A new tool rather than a function in `generate_houses.py` / `generate_discount_stores.py`: those are room
  generators and draw nothing, and both place the till.
- Redrawn, not nudged: moving each old PNG one pixel would pass the grid test but leave the pack's colours, no
  ink and flat faces, and the ticket asks for the house look.
- What each is (the prototype below was drawn, checked and looked at in all rooms; images on the ticket):
  - **register**: a till (what both generators call it; the old slice was a desktop PC): display on a neck, a
    receipt, a deck of keys, a drawer. It sits on `office-counter2`'s table top (the top is rows 16..43 of the
    cell; the till's ink ends at row 45, the counter's front edge).
  - **plant-b**: a snake plant in a blue glazed pot, foot on the cell's bottom edge as `office-plant-a`'s is.
    A different plant from plant-a on purpose: Don Takote stands one of each by its door.
  - **poster-menu**: still plainly a wall calendar (it opens Time Travel): a red Fuji over a grid of days,
    Sunday's column red and Saturday's blue, as the old one had a mountain over a grid.
  - **poster-photo**: a framed night view, a moon and stars over a snow peak (the old one was a starry night).

The tool is Appendix A, complete: implement it as written. The pixels may be touched up if the tests below
still hold and the in-room pictures are looked at again.

## Changes

All under `gamev2/`.

1. **`tools/generate_office_art.py`** (new, executable): Appendix A.
2. **`assets/sprites/office-register_0_0.png`, `office-plant-b_0_0.png`, `office-poster-menu_0_0.png`,
   `office-poster-photo_0_0.png`**: rewritten by `python3 tools/generate_office_art.py`. No other file under
   `assets/` changes (interiors are not on the world map: `make_worldmap.py` still reproduces `assets/map`).
3. **`tools/check_generators.py`**: one line directly after the `generate_seven_eleven_art` line (a part of
   the list `master` has not touched since this branch, so the merge is clean):
   `ART_TOOLS += ['generate_office_art']         # the till, the snake plant, the calendar and the framed picture of the shop floors, on the 2x2 grid in the house look (issue #301)`
4. **`tools/tests/office-art.test.js`** (new): Appendix B.
5. **`docs/generators-and-checks.md`**, "Asset Generation": a paragraph after the `generate_cooler_art.py`
   one: `tools/generate_office_art.py [--sheet out.png]` draws the four `office-*` sprites the shop floors and
   Don Takote still place (the till, the snake plant, the wall calendar that opens Time Travel, the framed
   picture) in the house look at their old keys, 64x64 and centred anchor, and writes the PNGs only; the rest
   of the office kit is still the old pack's slices and `office-clock` / `office-poster-chart` are placed by
   nothing (redraw one here before placing it again; `office-art.test.js` fails otherwise). And in the first
   section's list of the art tools `check_generators.py` runs, `_office_art` after `_cooler_art`.

Not changed: `config.json`, `tiled/`, `devhouse.world`, `generate_houses.py`, `generate_discount_stores.py`,
`src/` (the `clock` rule in `Interactions.js` and `houses.test.js` still name `office-clock`; harmless),
`office-clock_0_0.png`, `office-poster-chart_0_0.png` (their palette slots stay, positional).

Rooms whose look changes (art only, no map data touched): the 11 `Shop*` rooms and the three `DonTakote*`.

## Data and interfaces

None. Sprite keys, sizes (64x64), anchors, palette slots, layers and bumps are as they were. One new CLI:
`python3 tools/generate_office_art.py [--sheet out.png]`, run from `gamev2/`, needs Pillow.

## Tests

- `tools/tests/office-art.test.js` (Appendix B), two tests:
  1. the four sprites: 64x64, metadata unchanged, every 2x2 block one colour, alpha 0 or 255, every colour in
     a GuttyKreum sheet, 8 to 16 colours, every silhouette pixel `0a1627`, the till within the counter top's
     rows, and `check_generators.py` lists the tool before the world map;
  2. every `office-*` sprite any room places is on the 2x2 grid, the four are still placed, and
     `office-clock` / `office-poster-chart` are placed by no room (so re-placing one means redrawing it).
- From `gamev2/`: `node tools/test_game.js` (516 today, 518 with these), `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`.
  `check_generators.py` with the tool listed and the PNGs not yet regenerated must report DRIFT on exactly
  those four PNGs and nothing else; with them regenerated it is clean. Say in the summary that these four
  changed. (All of this was run on the prototype: 518 passed, the DRIFT as described, then all five clean.)
- Browser regression: `tools/browser/regress.js` (`tools/browser/README.md`; `REGRESS_TIME_SCALE=2` in a
  Workshop container). It asserts on none of these sprites; run it, or say it could not be run.
- As a player, desktop and a phone size: a shop floor (`ShopSapporo1`: till at (8,7), calendar (7,4), picture
  (11,4)) and `DonTakoteOsaka` (plant (11,13), till (8,13)); bump the calendar from (7,5) facing north and see
  Time Travel open. `node tools/play.js render <Room> out.png` for the stills. Screenshots to `/work/media/`.

## Risks and open questions

- **The subjects changed with the look**: the "register" was a desktop PC and is now a till, plant-b a small
  shrub and now a snake plant, the picture a starry night and now a moonlit peak. The calendar keeps its
  subject. If the owner wants an old subject back it is a change to one function; nothing else depends on it.
- **The rest of the office kit is not in the house look** (plant-a, the shelves, `counter2`, the floor and
  wall, ...): they are on the grid, so outside this ticket, but the four redrawn pieces now stand beside them
  (plant-b next to plant-a at the Don Takote door). Reported for a follow-up ticket.
- #370-#373 and #363 rebuild Sapporo's shop interiors and may stop placing some of these there; the other
  rooms keep them, and test 2 names any of the four that ends up placed by nothing.
- `master` has added `ART_TOOLS` lines since this branch (after `generate_kansai_art` and
  `generate_izakaya_art`): keep the new line where step 3 says.

## Appendix A: `gamev2/tools/generate_office_art.py`

```python
#!/usr/bin/env python3
"""generate_office_art.py — the four office-* sprites the shop floors still place,
redrawn on the game's 2x2 grid in the house look (issue #301).

  office-register_0_0       the till on a counter (Tops, over an office-counter2 cell)
  office-plant-b_0_0        a snake plant in a blue glazed pot (the Don Takote door)
  office-poster-menu_0_0    the wall calendar: bumped, it opens Time Travel
  office-poster-photo_0_0   a framed night landscape

They were slices of the old office pack, each 2x2 art pasted one pixel off the
grid; nothing drew them. The keys, the 64x64 size and the centred anchor stay,
so no map or config.json changes: tools/generate_houses.py (the shop floors)
and tools/generate_discount_stores.py place them as before. The rest of the
office kit is still the pack's slices; office-fridge is tools/generate_cooler_art.py.

Drawn in the house look (docs/generators-and-checks.md, "House look:
GuttyKreum"; the helpers are tools/house_look.py): every colour one of the
GuttyKreum sheets', light from the upper left, each closed with the pack's ink,
at half size (32px a cell) and doubled. Rectangles and single pixels only, so a
re-run paints the same pixels on any Pillow. Nothing is lit.

Run from gamev2/:  python3 tools/generate_office_art.py [--sheet out.png]
Needs Pillow. Writes the four PNGs only: the sprites are in config.json already.
"""
import sys

import house_look as hl

# all timber, dark to light: GuttyKreum sheet colours, generate_izakaya_art's (tools/tests/office-art.test.js holds it)
W = [hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split()]
P = hl.RAMPS['cream']               # paper, the snow on the peaks, the moon
RED, GOLD, GREEN, BLUE, STEEL, NIGHT = (hl.RAMPS[r] for r in ('red', 'gold', 'green', 'blue', 'steel', 'night'))
fill = hl.fill


def dot(im, x, y, c):
    im.putpixel((x, y), c)


def register():
    """A till: the customer's display on its neck, the keys, the drawer under them."""
    im = hl.canvas(32, 32)
    fill(im, (10, 6, 19, 12), STEEL[3])             # the display's housing
    fill(im, (10, 6, 19, 6), STEEL[5])
    fill(im, (10, 7, 10, 12), STEEL[4])
    fill(im, (19, 7, 19, 12), STEEL[2])
    fill(im, (11, 8, 18, 11), NIGHT[3])             # its glass, the sum on it
    dot(im, 11, 8, NIGHT[4])
    dot(im, 12, 9, NIGHT[4])
    for x in (13, 15, 17):
        fill(im, (x, 9, x, 10), BLUE[5])
    fill(im, (21, 10, 23, 12), P[3])                # the receipt, out of the top
    fill(im, (23, 10, 23, 12), P[2])
    dot(im, 21, 11, STEEL[3])
    dot(im, 22, 11, STEEL[3])
    fill(im, (8, 13, 24, 17), STEEL[4])             # the deck the keys are on
    fill(im, (8, 13, 24, 13), STEEL[5])
    fill(im, (8, 14, 8, 17), STEEL[5])
    fill(im, (24, 14, 24, 17), STEEL[3])
    for y in (14, 16):
        for x in (10, 12, 14, 16):
            dot(im, x, y, STEEL[1])
    fill(im, (19, 14, 22, 14), RED[2])
    fill(im, (19, 16, 22, 16), GOLD[2])
    fill(im, (8, 18, 24, 21), STEEL[2])             # the drawer: the deck's shadow on it, a pull
    fill(im, (8, 18, 24, 18), STEEL[1])
    fill(im, (8, 19, 8, 21), STEEL[3])
    fill(im, (8, 21, 24, 21), STEEL[1])
    fill(im, (14, 20, 18, 20), STEEL[4])
    hl.outline(im)
    return im


# the snake plant's blades, bottom row 20: (x of the lit column, top row, lean), each two columns wide;
# a leaning blade's upper five rows stand one column out
BLADES = ((15, 3, 0), (12, 7, 0), (18, 5, 0), (10, 12, -1), (21, 10, 1))


def plant_b():
    """A snake plant, its blades upright, in a blue glazed pot."""
    im = hl.canvas(32, 32)
    for n, (x0, top, lean) in enumerate(BLADES):
        for y in range(top, 21):
            x = x0 + (lean if y < top + 5 else 0)
            band = (y + n) % 4 == 0                 # the dark bands across a blade
            if y > top:
                dot(im, x, y, GREEN[4] if y < top + 3 else GREEN[2] if band else GREEN[3])
            dot(im, x + 1, y, GREEN[1] if band else GREEN[2])
    fill(im, (11, 21, 21, 22), BLUE[3])             # the pot: its rim, the rim's shadow, the glaze's shine
    fill(im, (11, 21, 21, 21), BLUE[4])
    fill(im, (21, 21, 21, 22), BLUE[2])
    fill(im, (12, 23, 20, 28), BLUE[2])
    fill(im, (12, 23, 20, 23), BLUE[0])
    fill(im, (12, 24, 13, 28), BLUE[3])
    fill(im, (14, 25, 14, 26), BLUE[5])
    fill(im, (19, 24, 20, 28), BLUE[1])
    fill(im, (13, 29, 19, 30), BLUE[1])
    dot(im, 13, 29, BLUE[2])
    hl.outline(im)
    return im


def poster_menu():
    """The wall calendar: a red Fuji over the month's days, Sunday's column red and Saturday's blue."""
    im = hl.canvas(32, 32)
    fill(im, (9, 6, 22, 25), P[3])                  # the sheet
    fill(im, (22, 7, 22, 25), P[2])
    fill(im, (9, 25, 22, 25), P[2])
    fill(im, (9, 6, 22, 6), STEEL[3])               # the binding, two rings
    dot(im, 12, 6, STEEL[5])
    dot(im, 19, 6, STEEL[5])
    fill(im, (10, 8, 21, 15), BLUE[4])              # the picture: sky, the mountain, its snow
    fill(im, (10, 8, 21, 9), BLUE[3])
    for i, y in enumerate(range(10, 16)):
        fill(im, (15 - i, y, 16 + i, y), RED[2])
        dot(im, 16 + i, y, RED[1])
    fill(im, (15, 10, 16, 10), P[3])
    fill(im, (14, 11, 17, 11), P[3])
    dot(im, 15, 12, P[3])
    dot(im, 17, 12, P[2])
    fill(im, (10, 15, 21, 15), GREEN[2])
    fill(im, (10, 17, 14, 17), RED[1])              # the month, then three weeks of days
    for y in (19, 21, 23):
        for i, x in enumerate(range(10, 22, 2)):
            dot(im, x, y, RED[2] if i == 0 else BLUE[3] if i == 5 else STEEL[2])
    hl.outline(im)
    return im


# the framed picture, 16x10: a moon and stars over a snow peak, dark hills in front
NIGHT_VIEW = (
    'AAAAAAAAAAjAAAAA',
    'AjAAAAAAAAAAwwAA',
    'AAAAAAwAAAAAwrAj',
    'AAAjAwwrAAAAAAAA',
    'BABAwwwrrABABABA',
    'BBBmwmmnrnBBBjBB',
    'BBmmmmmnnnnBBBBB',
    'BmmmmmmnnnnnnBBB',
    'gghhgggghhhggghg',
    'gggggggggggggggg',
)


def poster_photo():
    """A framed picture: a moon and stars over a snow peak."""
    im = hl.canvas(32, 32)
    fill(im, (6, 9, 25, 22), W[2])                  # the frame
    fill(im, (6, 9, 25, 9), W[4])
    fill(im, (6, 10, 6, 22), W[4])
    fill(im, (7, 22, 25, 22), W[1])
    fill(im, (25, 10, 25, 22), W[1])
    fill(im, (7, 10, 24, 21), W[0])                 # its inner edge, in the timber's darkest
    hl.stamp(im, hl.pixmap(NIGHT_VIEW, {
        'A': BLUE[0], 'B': BLUE[1], 'j': GOLD[3], 'w': P[3], 'r': P[2],
        'm': BLUE[3], 'n': BLUE[2], 'g': GREEN[1], 'h': GREEN[2]}), 8, 11)
    hl.outline(im)
    return im


SPRITES = {'register': register, 'plant-b': plant_b, 'poster-menu': poster_menu, 'poster-photo': poster_photo}


def main(argv):
    built = []
    for name, draw in SPRITES.items():
        key = f'office-{name}_0_0'
        im = hl.double(draw())
        im.save(f'assets/sprites/{key}.png')
        built.append(im)
        print(f'{key}: {im.width}x{im.height}')
    if '--sheet' in argv:
        out = argv[argv.index('--sheet') + 1]
        hl.sheet(built, out)
        print(f'contact sheet -> {out}')


if __name__ == '__main__':
    main(sys.argv[1:])
```

## Appendix B: `gamev2/tools/tests/office-art.test.js`

```js
// Issue #301: the office-* sprites the shop floors still place (tools/generate_office_art.py) are on the
// game's 2x2 grid in the house look, at the keys, sizes and anchors they had.
module.exports = ({ test, assert, fs, path, GV2 }) => {
    const png = require(path.join(GV2, 'tools', 'png'));
    const DRAWN = ['office-register_0_0', 'office-plant-b_0_0', 'office-poster-menu_0_0', 'office-poster-photo_0_0'];
    const sprite = (key) => png.decode(fs.readFileSync(path.join(GV2, 'assets', 'sprites', key + '.png')));
    const hex = (d, i) => [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('');
    // the first block that is not one colour, or null: shrunk by 2 and enlarged again, the picture is the same
    const offGrid = ({ width: w, height: h, data }) => {
        const at = (x, y) => data.readUInt32BE((y * w + x) * 4);
        for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
            if (![[1, 0], [0, 1], [1, 1]].every(([dx, dy]) => at(x + dx, y + dy) === at(x, y))) return [x, y];
        }
        return null;
    };

    test('the till, the snake plant, the calendar and the framed picture are drawn in the house look: doubled pixels, sheet colours, a small palette, inked silhouettes (#301)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const sheets = new Set();
        const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else if (e.name.endsWith('.png') && !e.name.startsWith('preview')) {
                const { data } = png.decode(fs.readFileSync(p));
                for (let i = 0; i < data.length; i += 4) if (data[i + 3] === 255) sheets.add(hex(data, i));
            }
        });
        walk(path.join(GV2, '..', 'art-source', 'GuttyKreum'));
        for (const key of DRAWN) {
            const im = sprite(key), { width: w, height: h, data } = im;
            assert.deepStrictEqual([w, h], [64, 64], key);
            assert.deepStrictEqual(cfg.spriteMetadata[key], { anchorX: 0.5, anchorY: 0.5, frameCount: 1 }, key);
            assert.ok(cfg.tilePalette.includes(key), key);
            assert.strictEqual(offGrid(im), null, `${key}: not a 2x2 block`);
            const colours = new Set();
            for (let i = 0; i < data.length; i += 4) {
                assert.ok(data[i + 3] === 0 || data[i + 3] === 255, `${key}: alpha ${data[i + 3]}`);
                if (data[i + 3] === 255) colours.add(hex(data, i));
            }
            assert.deepStrictEqual([...colours].filter((col) => !sheets.has(col)), [], `${key}: colours in no GuttyKreum sheet`);
            assert.ok(colours.size >= 8 && colours.size <= 16, `${key}: ${colours.size} colours`);
            const clear = (x, y) => x < 0 || y < 0 || x >= w || y >= h || data[(y * w + x) * 4 + 3] === 0;
            let top = h, bottom = 0;
            for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
                if (clear(x, y)) continue;
                top = Math.min(top, y);
                bottom = Math.max(bottom, y);
                if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => clear(x + dx, y + dy))) {
                    assert.strictEqual(hex(data, (y * w + x) * 4), '0a1627', `${key}: (${x},${y}) is on the silhouette and not ink`);
                }
            }
            // the till stands on the table top of office-counter2 (rows 16..43 of its cell), not on its front or in the air
            if (key === 'office-register_0_0') assert.ok(top >= 8 && bottom >= 40 && bottom <= 45, `the till is at rows ${top}..${bottom}`);
        }
        const check = fs.readFileSync(path.join(GV2, 'tools', 'check_generators.py'), 'utf8');
        assert.ok(check.includes("'generate_office_art'") && check.indexOf("'generate_office_art'") < check.indexOf('ART_TOOLS += [WORLDMAP]'),
            'check_generators.py runs the art tool, before the world map');
    });

    test('every office-* sprite a room places is on the 2x2 grid; the two left as they were are placed by none (#301)', () => {
        const cfg = JSON.parse(fs.readFileSync(path.join(GV2, 'config.json'), 'utf8'));
        const placed = new Set();
        for (const room of Object.values(cfg.rooms)) {
            for (const layer of room.layers || []) {
                for (const t of Object.values(layer.tiles || {})) placed.add(cfg.tilePalette[t]);
            }
        }
        const office = [...placed].filter((key) => /^office-/.test(key)).sort();
        for (const key of DRAWN) assert.ok(office.includes(key), `${key} is placed by no room: is it still drawn for something?`);
        for (const key of office) assert.strictEqual(offGrid(sprite(key)), null, `${key} is placed and is not on the 2x2 grid`);
        // the wall clock went with the Izakaya's rebuild (#286) and no room ever hung the chart: redraw one before placing it again
        for (const key of ['office-clock_0_0', 'office-poster-chart_0_0']) assert.ok(!placed.has(key), `${key} is placed again`);
    });
};
```
