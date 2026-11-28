# Design: the Devhouse interior sprites in the house look (#325, part 3 of #295)

## Context

`gamev2/tools/generate_devhouse_art.py` draws 37 `devhouse-*` sprites. The two buildings seen from the street
are in the house look already (#319, on master). The other 35 (stairs, wet tile, gravel, partitions, the
locked door, the bamboo fence, tables, chairs, counter, sofa, bunk, the wet rooms, the roof garden) are not:
54 of their colours are in no GuttyKreum sheet, what stands is edged in `0a1627` instead of the navy the
redrawn kits use, and the stone lantern's window and the down-stair arrow are lit yellow (`f2c66a`, `fbe6a4`).
They are placed only in the ten Devhouse floors (`DevhouseTokyo1F`-`6F`, `DevhouseOsaka1F`-`4F`).

They are drawn with 26 colour constants of the home kit (`generate_house_art.py`). Since #330 the home kit
repaints its own sprites to sheet colours at save (`SWAP`) and left those constants' values alone, so today
the Devhouse wall pieces are yellow cream beside home-kit walls in pink cream `e4cecc` on every floor
(pictures on the ticket). #330 named this ticket as the one that closes that join.

Wanted (the ticket, and "House look: GuttyKreum" in `gamev2/docs/generators-and-checks.md`): sheet colours
only, a navy `172459` outline, no lit yellow, and **nothing else moved**: the same 37 keys, sizes, anchors,
labels and shapes; no map, palette or placement change; the two street sprites untouched.

## Approach

**Repaint at save with the home kit's table, plus three builder edits**: #330's pattern, in the file #330
left for this ticket. `main()` runs `generate_sendai_art.repaint(im, SWAP)` on each interior sprite before
doubling it, where `SWAP` is the home kit's `SWAP` plus 21 pairs for this file's own colours. Starting from
the home kit's table is what makes a wall here the colour of a wall there, and keeps it so if that table
changes. Builders are edited only where a swap cannot do the job: the outline colour, the lantern, the
down-stair arrow and the bath's duck.

Changing the constants instead is not possible for the 26 shared ones (they are the home kit's, whose values
must not change) and would give this file two mechanisms for its own.

This was prototyped in a scratch copy with exactly the changes below (before / after pictures on the ticket).
Result: 37 sprites written, every size and alpha mask as before; `config.json` byte-identical;
`devhouse-tokyo_0_0.png` and `devhouse-osaka_0_0.png` byte-identical; every colour of the 35 a sheet colour;
every silhouette pixel of the 26 outlined sprites `172459`; 3 to 20 colours a sprite;
`check_generators.py` exits 0 with no DRIFT (the world map included) and the existing unit tests pass. On the floors the walls join, the fence
and gravel are the colours of the roof garden as #319 drew it from the street, and the lantern is dim gold by
day and still glows at night (`Glows.js`, checked in a browser on `DevhouseOsaka4F` with `?tod=night`).

## Changes

### `gamev2/tools/generate_devhouse_art.py`

1. **Imports.** In the parenthesised `from generate_house_art import (...)`: drop `LIT`, `LIT_HI`, add
   `LAMP, LAMP_HI, LAMP_LO`. Add **on its own line** `from generate_house_art import SWAP as HOME_SWAP`
   (`house-art.test.js` parses the parenthesised list as plain names; an `as` inside it fails that test).
   Add `repaint` to the `generate_sendai_art` import.
2. **Outline**: each of the 20 `outline(im)` calls above the street section becomes `outline(im, NAVY)`
   (26 sprites). The nine pieces with no outline keep none: `stairs-up`, `stairs-down`, `stairwell`, `tile`,
   `gravel`, `stepping-stone`, `wall-h`, `door`, `fence`.
3. **`stairs`**: the down arrow `LIT_HI` becomes `LAMP_HI` (the up arrow stays `PAPER`).
4. **`lantern`**: the window line becomes
   `R(d, 13, 12, 18, 17, LAMP); R(d, 13, 15, 18, 17, LAMP_LO); H(d, 14, 16, 13, LAMP_HI)`
   (dim gold, its lower half in shade, a three-pixel core); the comment says unlit, the night glow is
   `Glows.js`.
5. **`bath`**: the duck's body `AMBER` becomes `LAMP_HI` (through the swap alone it would be the dim gold of
   a lamp).
6. **`SWAP`**, above `SPRITES`:

   ```python
   STREET = ('devhouse-tokyo_0_0', 'devhouse-osaka_0_0')      # drawn in sheet colours already (#319)

   # what stands indoors is drawn in the home kit's colours and this file's own, and each becomes a
   # sheet colour as the sprite is saved: the home kit's table first, so a wall here joins a wall there
   SWAP = dict(HOME_SWAP)
   SWAP.update({rgb(a): rgb(b) for a, b in (pair.split('>') for pair in """
       dfe9ee>e1e9ec f1f7f9>fafcfd b7c8d2>bcc7cc
       d9d5c7>dae2e4 e9e6da>fafcfd c4bfb0>bcc7cc a9a495>a4b0b5
       c2b872>c6aa71 ddd596>e3c587 969050>a7843b 6d6a3c>86624f
       6f8f5a>678e57 5f8062>6c8e7f
       8fb4dc>7db9fa 3f5f92>314b8e 5670ab>4b6396
       26252b>2a2636 d6dee2>dae2e4 cdd6da>dae2e4 6a4a3a>6d483b e6bfa3>ffd4b9
   """.split())})
   ```

   Rows: wet tile; gravel (the `S_WALL` tones #319 used for the same gravel seen from the street); bamboo
   (`S_BAMBOO`, the same); moss and the shrub's mid green; water and the sofa's seat; fence cord, stone
   highlights, coffee, and the lit lip of the tables, stairs, side table and garden seat. The last pair
   overrides the home kit's `e6bfa3>ebbca2`, which would merge the lip into the table top.
7. **`main()`**: `if key not in STREET: repaint(im, SWAP)` between `im = fn()` and the resize.
8. **Do not change** the value of any constant, the helpers' bodies, the `S_*` block, anything below the
   street-section rule, the `SPRITES` keys and labels, or what `main()` writes to `config.json`.
9. **Docstring**: "a 1px navy outline"; replace "The rest is still in the older look (#325)" with: the 35
   interior sprites are in the house look too, drawn in the home kit's colours and this file's own and
   repainted to sheet colours by `SWAP` (the home kit's table plus this file's) as each is saved; nothing lit
   yellow; `-lantern_0_0` "(unlit; it glows at night: src/utils/Glows.js)".

What the home kit's table does to the rest, with no builder edit: sand plaster `e4cecc`, beams `594b45`,
wood `ebbca2` / `c18e75`, indigo `314b8e`, steel `bcc7cc`; mikan and goldfish `ce6a42`; the rice cooker's and
washer's lights and a sock `c6a663`; laptop screens and bath water `7db9fa`.

### `gamev2/assets/sprites/`

From `gamev2/`, with `PYTHONDONTWRITEBYTECODE=1`: `python3 tools/generate_devhouse_art.py`. The 35 interior
PNGs change. `git diff --stat` must show those 35 PNGs only: `config.json`, `devhouse-tokyo_0_0.png`,
`devhouse-osaka_0_0.png`, `tiled/` and `assets/map` unchanged (the world map draws the overworld only, and
only the ten Devhouse floors place these sprites). No prefab or room generator needs a rerun.

### `gamev2/tools/tests/devhouse.test.js`

One new test; see Tests. Move the sheet-colour walk of the #319 test into a function of the file that both use.

### Docs

- `gamev2/docs/generators-and-checks.md`, the `generate_devhouse_art.py` paragraph (line ~465): replace "The
  35 interior sprites are still in the older look (#325)" with one sentence: they are in the house look
  (#325), repainted at save by `SWAP` (the home kit's `SWAP` plus this file's own pairs; the two street
  sprites are skipped), navy outline on what stands, the lantern dim gold.
- `gamev2/docs/landmarks-and-towns.md`, House interiors **Art** bullet (line ~1136): after "change a colour of
  the home kit in `SWAP`, not in the constant" add that the Devhouse tool starts its own `SWAP` from that
  table, so after a change to it rerun `generate_devhouse_art.py` as well (`check_generators.py` reports the
  drift otherwise).

## Data and interfaces

None. Same 37 keys, PNG sizes, `spriteMetadata` (`frameCount`, `anchorX`, `anchorY`), `tileNames`, palette
slots. `Glows.SPRITES['devhouse-lantern_0_0']`, the five bump rules in `Interactions.js` and the seat rules in
`Seats.js` match by key and are untouched. New module names `SWAP`, `STREET`. No map data: no room is rebuilt.

## Tests

New test in `gamev2/tools/tests/devhouse.test.js`, in the manner of the #319 test above it and of
`house-art.test.js`. The 35 keys, their cell sizes and labels are written out in the test (`w x h` cells:
`door`, `fence`, `table-small`, `bunk`, `bath`, `clothes-rack` 1x2; `table-tall`, `sofa` 1x3; `counter` 2x1;
`table-wide` 4x1; the other 25 1x1; the label is the key without `_0_0`, except `devhouse-table` for the
three tables, `devhouse-chair` for the four chairs, `devhouse-stairs` for the two steps and `devhouse-wall`
for `wall-h`, `wall-v`, `wall-v-end`). For each key:

1. The PNG is `cells x 64` px, every 2x2 block one colour, alpha 0 or 255 only; `spriteMetadata[key]` is
   exactly `{frameCount: 1, anchorX: 32/w, anchorY: 32/h}`; `tileNames[key]` is its label.
2. Every opaque colour is a sheet colour, and none is `f2c66a`, `fbe6a4`, `f9c22e`, `f0943a` or `e8623a`.
3. Unless it is one of the nine unedged keys (Changes 2), every opaque pixel with a clear 4-neighbour inside
   the image is `172459`.
4. No colour covers more than half its opaque pixels, unless the key is in `FLAT` (below).
5. `devhouse-lantern_0_0` holds `c6a663`, `a7843b` and `f3d890`.

`FLAT`, measured in the prototype (share of the commonest colour): `table-tall` 0.72, `table-small` 0.71,
`wall-v` 0.69, `table-wide` 0.59, `tile` 0.56, `armchair` 0.55, `wall-h` 0.53. They are plain surfaces seen
from above or from the front and the ticket asks for no new shapes, so they are left; **the summary must
name them as still reading flat** (and `stairs-up` 0.48, `shrub` 0.48, which pass narrowly).

Run, from `gamev2/`:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py      # generate_devhouse_art ok, generate_house_art ok, no DRIFT
python3 tools/sync_cities.py --check
```

and the browser regression (`tools/browser/README.md`; `devhouse-enter`, `devhouse-stair-held` and
`phone-landscape-devhouse` walk these floors).

By eye, before and after: `node tools/play.js render <Room> out.png` for all ten floors and
`python3 tools/generate_devhouse_art.py --preview out.png`. Look for: walls of one colour along every
partition, no yellow-green left in the fence, the stepping stones still read on the gravel. In a browser, on
desktop and at a phone size, by day and with `?tod=night`: `DevhouseOsaka4F` is the one `lanternLight` floor,
so at night it dims and the lantern glows from `Glows.js`, and by day the lantern is unlit; the other nine
floors look the same day and night and no window in them is lit.

Commit as `gamev2: ... (#295)`, as the ticket says.

## Risks and open questions

- **The gravel turns from warm sand to cool white** (`dae2e4` / `fafcfd`). It is what #319 drew on the same
  roof from the street, and the sheets have no pale warm grey in use (`d7d0ba` is 140 pixels of one sheet).
  If it reads as snow in the browser, the warm set is `e6d6cd` / `fafcfd` / `d2bab0` / `be9e8c`; change the
  gravel row only, and say so, since the street sprite then differs.
- **The table tops are pale** (`ebbca2`, as the home kit's `home-table`) and flat. Shading them is new
  drawing; left for the owner to ask for.
- **One table for two tools.** A later change to the home kit's `SWAP` drifts the Devhouse PNGs until this
  tool is rerun; `check_generators.py` says so, and the docs edit above tells the next person.
- **`SWAP` is by exact colour**: a builder later given a colour outside the sheets fails test 2, by design.
- **Colour counts**: `counter` (2 cells) has 19 and the tables up to 20, over the recipe's 16 for a small
  sprite; the count is what is on them (laptops, mugs, mikan, the cooker). `tile` has 3, `wall-v` 4. Not
  changed: no new shapes.
- **#300 / #301** (other parts of #295) touch neighbouring sprites, not these 35 keys; if either has landed
  and edited this file, keep its builders and apply the steps above around them.
- **Map data**: none touched. Rooms whose look changes: the ten Devhouse floors only.
