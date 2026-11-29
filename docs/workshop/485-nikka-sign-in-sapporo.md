# 485: the Nikka board on the Susukino crossing's corner building

All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the art tool's half-size pixels
(32 a cell, the sprite is 160x224), y from the top, boxes inclusive. Line numbers are at `ebf342c9`. Read
from the code and one `play.js render Sapporo`; nothing was drawn or prototyped. Commit the implementation
as `gamev2: ... (#485)`.

Pictures in `/work/media/`: `comment-1.png` (the owner's screenshot), `485-reference-zoom.png` (the board
in it, enlarged: draw from this), `485-before-corner.png` (today's sprite, 2x), `485-before-susukino.png`
(today's Susukino, from `play.js render`).

## Context

The owner wants "the FAMOUS sign in Sapporo": the lit Nikka board on the Susukino Building at Susukino
crossing ("just an ad board on a building"). The reference shows a portrait panel of stained glass - a
mustard-yellow tiled ground, a bearded man in a red soft hat with a blue band and a white plume, a white
ruff, a red robe with blue sleeves, a small glass raised to his nose in one hand, ears of barley in the
other arm - and under it a dark band reading NIKKA in orange-red slab capitals.

The game already has that building in that place: `susukino-neon-corner_0_0` (5x7), stamped at Sapporo
(33,40) on the corner of the station avenue and the tram street. Its big board was drawn as a stand-in on
purpose: an invented winking fox with a beer mug, "not the Nikka king" (`tools/generate_sapporo_art.py`
`fox_board` L940, `neon_corner` L1004, the `PIECES` row L2787). So today the fox is where the famous sign
should be.

Outcome: a player at Susukino crossing sees the Nikka board on the corner building, by day and lit at night.
A look only: no shop, no bump, no new landmark name.

## Approach

**Redraw the upper front of `susukino-neon-corner_0_0` in place**: the fox board and the ススキノ strip
under it become the Nikka sign (a portrait panel and the NIKKA band) with an upright sign each side. Same
key, size, anchor, prefab, door, lobby and stand cell, so **no room, map, palette or prefab changes** and
Sapporo is not rebuilt (#495 and #513 rebuild it; this cannot collide with them).

Not chosen: a new billboard sprite placed by `generate_sapporo.py` (the sizing note's idea). Both corners
of the crossing are taken (the neon corner, the ramen gate), so it would stand somewhere the sign is not,
leave the fox on the building the sign belongs to, and need the town regenerated.

**The name and figure are real, by the owner's request.** Sapporo's art says "every name on a sign is a
look-alike". This board is the one named exception (the game already names Nikka for Sendai's distillery,
and draws 7-Eleven, Family Mart and MOS Burger). It is drawn by hand in the tool, as those are: a pixmap in
the pack's colours, no image imported or traced.

## Changes

### `tools/generate_sapporo_art.py`

1. **Delete `fox_board`**, and `K_FOX*` if nothing else uses them once the board is drawn (their colours
   `ce6a42` / `f6a583` / `aa4d31` are wanted below; rename rather than keep a `FOX` name).
2. **Add `nikka_board(im, d)`** (section-local, next to `board` / `spaced`), called from `neon_corner()` in
   place of `fox_board(...)` and of the two lines that draw the ススキノ strip (L1020-1021). It draws four
   things in the zone x 15..123, y 27..124 of the front wall; everything else of `neon_corner()` (roof,
   wall courses, the ラーメン and BAR boards on y 127..142, the windows, the side wall's three uprights,
   the street floor, the snow) is untouched.

   | Piece | Box | What |
   |---|---|---|
   | left upright | 15..35 x 27..124 | `board(..., K_PINK_LO, K_PINK_DK)` with a `K_PINK` lit edge, as the side wall's uprights; ススキノ vertical, `hl.text(..., vertical=True, pitch≈20)`, `K_PINK_HI` on a `K_PINK_DK` shadow, centred. The district's name moves here from the strip. |
   | the panel | 38..100 x 27..103 | `board()` housing (ink, steel lit top and left), then the picture below filling its face (x 40..98, y 29..101). |
   | the NIKKA band | 38..100 x 106..124 | `board()` on the default dark scanlines; `NIKKA` as a **hand-set pixmap** (`hl.pixmap` + `hl.stamp`): bold slab-serif capitals about 11 px tall, 2 px stems, N / K / A 9-10 px wide, I 4-6, 2 px apart, centred; `ce6a42` with an `aa4d31` shadow 1 px down-right. The two K are the same pixmap. Not PixelMplus (its capitals are 5x9: too slight for this word). |
   | right upright | 103..123 x 27..124 | `board()` on the default dark ground, `tube=K_GOLD`; やきとり vertical, pitch≈20, `K_GOLD_HI` on a `K_GOLD_LO` shadow, centred. A generic word; not a painted gold face (see the colour rule). |

   **The panel's picture**, from `485-reference-zoom.png`:
   - Ground: stained-glass tiles, 7x7 px panes on a 1 px `K_GOLD_LO` (`a7843b`) lead grid; panes `K_GOLD`
     (`c6a663`), with a brighter `K_GOLD_HI` (`f3d890`) pane by an integer rule on (column, row) on at most
     one pane in four. No randomness.
   - The king, a hand-set pixmap about 55 wide x 68 tall (rows of characters, a colour per character, as
     `STAR` / `MIC`; split it into two or three pixmaps if that reads better), half-length, filling the
     panel as in the reference, turned a little to the viewer's left:
     a wide red soft hat (`d16b56`, lit `e78d7b`, shade `aa4d31`) with a blue band (`425faa` / `314b8e`) and
     a white plume at its left; a pale face (`ffe2e0`, `f6a583` in shade) with dark brows and eyes; a
     red-brown moustache and full beard (`aa4d31`, `904a37`, `8a3a22`); a white ruff (`fafcfd`, shade
     `b7c3e3`); a red robe (`ce6a42` / `d16b56` / `aa4d31`, a knit of single darker pixels) with blue
     sleeves (`425faa`, `314b8e`, `172459`) and white cuffs; his hand on the viewer's left raising a small
     glass (`bbe9ff` / `fafcfd`) to his nose; his other arm holding three or four ears of barley
     (`f3d890` / `c6a663` on `a7843b`) that rise past his shoulder on the right, awns as 1 px strokes.
     Light from the upper left; forms separated by `K_INK` lines 1 px wide where two like colours meet.
   - Rules: rectangles, single pixels and pixmaps only (no Pillow ellipse, polygon, arc or slanted line:
     they move between Pillow versions and the fox used them). **Only colours the sprite already has** (the
     hexes named here; all are in it today), so the sprite stays within the #289 test's 43 colours and the
     GuttyKreum set. Use the `K_*` / `RED*` constants or `rgb()` of those hexes; not `WHITE`, `SNOW*`
     (`odori_finish` re-shades them as snow) or any `O_SWAP` source colour.
   - **Keep `f3d890` scarce**: the #289 test requires window glass `2c2d51` to outnumber `f3d890` in the
     sprite (7860 to 2308 file pixels today, and the fox's rays go). The ground is `c6a663`, which is why
     the right upright is not a gold face. Do not relax that assertion or the colour cap.
   - Draw, look, redraw: `--sheet` / `--scenes` (below) and a 4x enlargement beside the reference. It has to
     read as the Nikka king at the game's zoom, on a phone too: hat, beard, raised glass, barley, NIKKA.
3. **Words**: the module docstring (L11 and the `susukino-neon-corner` entry L45-49), the `PIECES`
   description (L2789-2792) and the manifest note (L2937-2938) say what is now drawn: the Nikka board (the
   king on gold glass over NIKKA), ススキノ and やきとり uprights, and that every other name is a
   look-alike, this one board being the real name, asked for in #485.

### `src/utils/Glows.js` (`Glows.SPRITES['susukino-neon-corner_0_0']`, L134-144)

Replace the first two spots (the fox board, the strip) with four; the other six stay. Update the comment
("the Nikka board and its name, an upright each side, two small boards, three hanging signs, the shop
floor").

```js
{ x: 2.16, y: 2.03, r: 1.2, ry: 1.4, color: Glows.YELLOW, a: 0.9, pulse: { period: 3200, depth: 0.35 } },  // the king's panel
{ x: 2.16, y: 3.59, r: 1.1, ry: 0.5, color: 0xff8a5a },                                                    // NIKKA
{ x: 0.78, y: 2.36, r: 0.6, ry: 1.6, color: Glows.PINK, flicker: true },                                   // ススキノ
{ x: 3.53, y: 2.36, r: 0.6, ry: 1.6, color: Glows.YELLOW, a: 0.7 },                                        // やきとり
```

Tune by eye at `?tod=night` (the panel must not wash out the king); keep every radius under 2.5.

### Words that name the fox (no behaviour)

- `tools/districts.py` L136: "the fox board on the corner building" becomes "the Nikka board on the corner
  building"; then `python3 tools/districts.py` rewrites `config.json` `districts` (the test at
  `sapporo.test.js` L700 still matches).
- `tools/generate_sapporo.py` L43-44 and L371 (docstring, comment), `tools/blog_to_npc.py` L239 (comment),
  `tools/generate_osaka_art.py` L3755 (a manifest note: "Sapporo owns the fox neon corner"),
  `tools/tests/sapporo.test.js` L160 (comment). Comments and one note string only: no generator output
  changes, and `generate_sapporo.py` is not run.
- `docs/landmarks-and-towns.md` (L834 "with the fox board", L847 "The fox board ... glow at night", L952
  "The fox is still the invented mascot": say the board is the Nikka king, a hand-set pixmap, the one real
  name in Sapporo's art, #485) and `docs/buildings-and-street-props.md` L151.

### Generated files to commit

- `assets/sprites/susukino-neon-corner_0_0.png` from `python3 tools/generate_sapporo_art.py` (it must
  rewrite no other PNG and leave `config.json` as it was: check `git status`).
- `config.json` `districts` from `python3 tools/districts.py` (the one description).
- `assets/map/world-map.png` (and `.json` if it changes) from `python3 tools/make_worldmap.py --pil`, run
  last: `check_generators.py` fails on a stale map.

## Data and interfaces

None. No key, size, anchor, prefab, palette entry, room, transporter, landmark label or save data changes.
`config.json` changes by one district description. The `Glows.SPRITES` row keeps its shape.

## Tests

Add to `tools/tests/sapporo.test.js`, after the #289 Susukino art test, one test
`'Susukino: the corner building carries the Nikka board - the king on gold glass over NIKKA (#485)'`,
reading the PNG with `tools/png` as that test does (file pixels are 2x the boxes above):

- the sprite is still 320x448;
- in the NIKKA band's face (file x 80..197, y 216..245) the columns that hold `ce6a42` form exactly five
  runs (N I K K A), runs 3 and 4 have the same per-column pixel counts and differ from run 1;
- in the panel's face (file x 80..197, y 58..203): `c6a663` is at least 10% of the pixels (the glass
  ground), and `d16b56` (hat, robe), `425faa` (band, sleeves), `fafcfd` (ruff, plume) and `ffe2e0` (face)
  are each there in at least 40 file pixels;
- the tool's source has `nikka_board(` and no `fox_board`.

The existing #289 colour test (`sapporo.test.js` L784: pack colours, at most 43, dark glass over `f3d890`,
`d78bc1` / `76cae3` / `f3d890` present) and `glows-trams.test.js` must pass unchanged.

Run, from `gamev2/`:

```bash
python3 tools/generate_sapporo_art.py --sheet /tmp/485-sheet.png --scenes /tmp/485-scenes   # look at both
python3 tools/districts.py
python3 tools/make_worldmap.py --pil
node tools/test_game.js sapporo glows        # while working
node tools/play.js render Sapporo /tmp/485-sapporo.png    # the board in its street
# once, before committing:
node tools/test_game.js && python3 tools/test_blog_to_npc.py && node tools/play.js check \
  && python3 tools/check_generators.py && python3 tools/sync_cities.py --check
node tools/browser/regress.js
```

In a browser (`node tools/browser/serve.js start`, then `stop`): `?notitle=1&nointro=1&date=2027-02-20`
starts the player in Sapporo at (33,12); walk down the station avenue to the crossing (the corner's door is
(35,46)). Look at the board by day and with `&tod=night`, at desktop size and a phone size (`&touch=1`),
walking with real keys and touches; save the four screenshots and a 4x crop of the board to `/work/media/`
(`485-after-*.png`) and compare with `485-reference-zoom.png`.

## Risks and open questions

- **It is art by eye.** The tests hold the layout, the word and the palette, not the likeness. If the king
  does not read at game zoom, simplify the pixmap (bigger hat, beard and glass; fewer inner lines) rather
  than change the boxes.
- **Real name and figure.** Chosen because the ticket asks for the Nikka sign by name. If the owner wants a
  look-alike after all, only the band's pixmap and the words change.
- **The fox mascot is gone** from the game, with ススキノ moved to an upright and やきとり added; the
  ラーメン and BAR boards stay. Nothing else refers to the fox (no NPC line, test or interaction).
- **Colour budget**: the sprite is at exactly the 43-colour cap today. The palette above adds none; a new
  hex breaks the #289 test.
- `make_worldmap.py --pil` redraws the whole map picture; if another Sapporo change (#495, #513) lands
  first, rebase and run it again.
