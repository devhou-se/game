# 434: Kanazawa's samurai gate, canal banks and andon post in the house look

All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the tool's half-size pixels (32 a
cell, y from the top, boxes inclusive). Line numbers are `tools/generate_kanazawa_art.py` at `5ab5ceb8`.
Nothing was prototyped: the drawings are specified from the code and the Implementation agent must look at
them.

## Context

Four sprites of `tools/generate_kanazawa_art.py` are the last the tool draws the old way (the seven
`nagamachi-wall*` aside, which are #300's). Before picture: `/work/media/434-before-four-sprites.png`.

| Key (`assets/sprites/<key>.png`) | Cells | Drawn by | Now: colours / not in a sheet |
|---|---|---|---|
| `nagamachi-samurai-gate_0_0` | 5x3 | `samurai_gate()` | 44 / 41; `roof()`, `barred()`, `.line`, `shade(im` at alpha 150 and 70 |
| `katamachi-andon-lanterns_0_0` | 1x2 | `andon_post()` | 18 / 13; lit yellow `f2c66a` |
| `nagamachi-canal-n_0_0` | 1x1, ground | `canal('n')` | 12 / 9 |
| `nagamachi-canal-s_0_0` | 1x1, ground | `canal('s')` | 8 / 5 |

Outcome: the four redrawn in place in the house look ("House look: GuttyKreum" in
`docs/generators-and-checks.md`), same keys, sizes and `PIECES` data, held by
`tools/tests/kanazawa-art.test.js`; the old helpers and palette lines nothing uses any more deleted.

Found while reading:

- None of the four is registered or placed (no key in `config.json`, `tiled/`, `src/`, another tool or a
  doc), and `check_generators.py` does not run this tool. Only the tool's `--sheet` and its `katamachi` and
  `nagamachi` scenes change. Rooms touched: none. No browser needed.
- #300 has not landed on this branch: `wall()` still calls `cobbles()`, `roof()` and the old palette. Its
  design (branch `workshop/300-…`) keeps `cobbles()` "because the samurai gate uses it", puts the wall's
  stone foot on wall rows 52-63 (gate rows 84-95) and recolours it to `b3aaa0 be9e8c a4b0b5`, lit `e4cecc`,
  joint `8e7366`, deep `594b45`.
- Importers of this module use `FONT`, `KANA`, `h3`, `curve_rows`, `night`, `roof`, `shade`, `text`, `kana`,
  `text_w`, `save_png`, `lantern_h`, `noren_h`, `lattice_doors`, `bottles`, `bricks`, `disc`, `roof_plan`,
  `stone_foot`, the castle helpers and `C_*` / `H_*` / `LEAD_PAL` names. None uses `barred`,
  `paper_lantern`, `cobbles` or a palette name of lines 135-148.

## Approach

Rewrite the three builders with the file's house-look helpers and names, by the rules #385 to #387 set here:
sheet colours only; `rect`, pixel access, `kana`, `plaster`, `musha`, `sill_beam`, `iron_post`, `lead_hip`,
`roof_tile`, `cobbles`; no `.line` / `.polygon`, no `roof()`, no `shade(im`; `hl.outline(im)` last on the two
standing sprites; the only translucent colour `P_SHADE` (`2a3151` at alpha 90) laid by `cast()` after the
outline.

- **Gate**: the castle storehouse's recipe in Nagamachi's materials. A hipped roof seen from above
  (`lead_hip`) in the pack's own dark kawara, the tile of the samurai house behind it (`N_KAWARA`, the tones
  of `generate_kansai_art.CROW`, which cannot be imported: Kansai imports this module). Two wings: white
  plaster with `musha` openings over dark weatherboards (the samurai house's three browns) on river stones.
  A studded lintel on iron-bound posts, the leaves folded back, an opaque ceiling and a cast shade in the
  way through. The wings run flush to x 0 and x 159 behind a corner post, and the stone foot is the wall's
  own rows (84-95, seed 0), so a `nagamachi-wall` joins either side with no gap.
- **River stones**: `cobbles()` gains `pal=None`. Without it it paints exactly what it does now (the walls'
  PNGs must not change; an existing test holds that); the gate passes `N_COBBLE`, #300's stone tones, so
  gate and wall match once both have landed. Drawing the stones a third way inline, or adding #300's
  `naga_stones` here, would either mismatch the walls or collide with #300.
- **Andon**: same silhouette, unlit by day as every lamp in the look: paper in `e4cecc` / `fafcfd` /
  `be9e8c`, the flame a small block of dim gold `c6a663`, the quarter's name in the file's 7px kana (as the
  yakitori lantern's; PixelMplus12 does not fit four glyphs on a 12px paper) in bengara `8a3a22`, a little
  cap in `N_KAWARA`. The night halo comes from the key and the unchanged `lit` spot.
- **Canal banks**: flat ground tiles on purpose (opaque, no ink, as #386's path and #387's lane tiles):
  the same layout as now in the granite ramp of `kenrokuen-bridge` and `kanazawa-canal-bridge`, moss in
  `G_LICHEN_*`, water `425faa` with `8ec2fa` glints (pond-autotile's), the wall's shadow `314b8e` ending in
  one dithered row, the waterline `172459`. Stone patterns have periods 16 and 8, so the tiles repeat
  east-west.

Colour counts by hand: gate 22 (limit 24), andon 15 (16), canal-n 12, canal-s 9.

## Changes

### `tools/generate_kanazawa_art.py`

1. `cobbles()` (397): signature `cobbles(d, x0, y0, x1, y1, seed=0, pal=None)`; first line
   `tones, lit, joint, deep = pal or (COBBLES, rgb('ddd5c4'), rgb('776e64'), rgb('5f5850'))`; then
   `tone = tones[(k * 2 + j * 3 + seed) % len(tones)]`, and `deep`, `joint`, `lit` in place of the three
   literals (`5f5850`, `776e64`, `ddd5c4`). Docstring: `pal` is `(tones, lit, joint, deep)`.
2. A colour block under the `# Nagamachi` banner (2472), above `samurai_gate()`:

   ```python
   # ---- the gate's, the canal's and the andon's colours (#434): every one a GuttyKreum sheet colour ----
   # the pack's own kawara in LEAD_PAL's order (generate_kansai_art.CROW's tones): the samurai house's tile, seen from above
   N_KAWARA = ([rgb(c) for c in ('0a1627', '172459', '434857', '2e4040', '395050')],
               [rgb(c) for c in ('0a1627', '172459', '53596d', '395050', '434857')],
               [rgb(c) for c in ('0a1627', '0a1627', '395050', '2e4040', '2e4040')],
               rgb('434857'), rgb('53596d'), rgb('2e4040'), rgb('0a1627'))
   N_COBBLE = ([rgb(c) for c in ('b3aaa0', 'be9e8c', 'a4b0b5')], rgb('e4cecc'), rgb('8e7366'), rgb('594b45'))   # cobbles()' pal: river stones
   N_WATER, N_WATER_SH, N_WATER_LINE = rgb('425faa'), rgb('314b8e'), rgb('172459')   # pond-autotile's blue, a shadow on it, the waterline
   ```

   (`andon_post()` is above this block; it only names `N_KAWARA` inside its body, which is fine.)
3. Replace `andon_post()` (2444-2467), `samurai_gate()` (2473-2516) and `canal()` (2611-2657) with the code
   in the appendix. It was not run: fix what does not run, and nudge pixels where the picture asks for it,
   within the tests below and without adding an off-sheet colour.
4. Delete, after `grep -w` over `tools/` shows no use left: `barred()` (419), `paper_lantern()` (428,
   unused today), and the whole palette lines 137 `PLASTER…`, 138 `KIM…`, 141 `MOSS…`, 142 `TIMBER…`,
   143 `GRAN…`, 144 `DBRICK…`, 145 `WATER…`, 146 `SOOT…`, 147 `INDIGO…`, 148 `PAPER…`.
   Keep: `roof()`, `curve_rows()`, `shade()` (Fukuoka's, Sendai's and Osaka's tools import them; `wall()`
   calls `roof`), `KAWARA_P` (`roof`'s default), `cobbles()` and `COBBLES`, and lines 136, 139, 140 and
   `MAT…` (the walls, #300's to remove). Leave the import lines as they are.
5. Words only: the module docstring's lines for the four (76-79, 87, 89-91) and its house-look sentence
   (104-107: add "and the samurai gate, the canal's banks and the andon post (#434)"); two `PIECES`
   descriptions:
   - gate: "…a long gatehouse under a hipped roof of the pack's dark kawara seen from above, white plaster
     with barred openings over dark weatherboards on river stones, a studded lintel on iron-bound posts, the
     leaves folded back, the house's name board. Walk through the middle cell into the court. Its wings are
     flush to its sides, so the Nagamachi wall joins either end."
   - andon: after "in kana" add "; the paper unlit, the flame low in it a dim gold".

   No `PIECES` data (size, `solid`, `walk`, `glow`, `lit`, `layer`) changes. `sheet()` and `scenes()` are
   untouched.

### `assets/sprites/`

The four PNGs, rewritten by `python3 tools/generate_kanazawa_art.py`. `git status --short assets/sprites`
must list exactly those four.

### `tools/tests/kanazawa-art.test.js`

A `#434` line in the header comment and the tests below, after the #387 rebuild test.

### `docs/generators-and-checks.md`

End of the Kanazawa paragraph of "House look: GuttyKreum" (line 357): "The samurai gate, the Nagamachi
canal's two banks and Katamachi's andon post (#434) are drawn the same way: the gate under a hipped roof of
the pack's kawara seen from above, the andon unlit, the banks flat ground tiles."

No change to `config.json`, `tiled/`, `devhouse.world`, `assets/map`, `src/` or `check_generators.py`.

## Data and interfaces

None. `cobbles()` gains an optional `pal`; `barred()` and `paper_lantern()` go (no importer). `--manifest`
output changes only in two description strings.

## Tests

In `tools/tests/kanazawa-art.test.js`, modelled on the #387 tests (helpers `load`, `hex`, `sheets`,
`rebuild`). `LAST` = the four keys with their cells; standing = the gate and the andon; the two canal tiles
are ground.

1. `kanazawa art: the samurai gate, canal banks and andon keep their sizes and are pixel-doubled, clear, opaque or the shade (#434)`:
   size is cells x 64; every 2x2 block one colour; alpha 0, 255, or 90 with `2a3151`; the canal tiles alpha
   255 everywhere.
2. `kanazawa art: the samurai gate, canal banks and andon use sheet colours only, 24 the gate and 16 else, no lit yellow (#434)`:
   opaque colours all in `sheets()`; at most 24 for the gate, 16 for the others; none of `f6dc8c f2c66a
   f9c22e 2b373c 000000`; `f3d890` under 3%; no colour on more than half the opaque pixels, `canal-s` aside
   (it is mostly water, as the pack's pond edge is).
3. `kanazawa art: the samurai gate and the andon are edged in ink (#434)`: every opaque pixel 4-adjacent to
   a non-opaque pixel inside the image is `0a1627`.
4. `kanazawa art: the canal banks join each other and the pond (#434)`: file rows 44-63 of `canal-n` and
   0-39 of `canal-s` hold only `425faa` and `8ec2fa`; `canal-n`'s row 63 and `canal-s`'s row 0 are all
   `425faa` (`pond-autotile_center` is that one colour: assert it too).
5. `kanazawa art: the gate, canal and andon builders draw with rectangles and pixels only (#434)`: the #387
   source scan over `samurai_gate`, `canal`, `andon_post` (same banned calls, and `barred(`); and the source
   holds no `def barred(` and no `def paper_lantern(`.
6. `kanazawa art: generate_kanazawa_art.py rebuilds the committed gate, canal banks and andon (#434)`:
   `rebuild(Object.keys(LAST))` is empty. (The #385 test already holds `nagamachi-wall*` unchanged, which
   proves `cobbles()` without `pal` paints as before.)

The implementer runs:

```bash
python3 tools/generate_kanazawa_art.py --sheet /tmp/434/before.png --scenes /tmp/434/before   # before editing
python3 tools/generate_kanazawa_art.py --sheet /tmp/434/after.png --scenes /tmp/434/after     # after
git status --short assets/sprites       # exactly the four
PYTHONPATH=tools python3 -c "import generate_fukuoka_town_art, generate_sendai_town_art, generate_osaka_art, generate_kansai_art"
node tools/test_game.js kanazawa        # while working
node tools/test_game.js                 # once, before committing
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py       # no DRIFT: nothing here is placed
python3 tools/sync_cities.py --check
```

Look at, before beside after: the sheet; `kanazawa_art_nagamachi.png` (the gate between the walls and in
front of the samurai house, the canal under the bridge, a player in the gateway) and
`kanazawa_art_katamachi.png` with their `_night.png` (the andon reads as unlit paper by day and carries its
halo at night); `cmp` the `station`, `castle`, `kenrokuen` and `chaya` scene files, which must be identical.
Save before/after pictures to `/work/media/`. The browser regression has nothing of this to show; say it
was not run.

## Risks and open questions

- **Not prototyped, not seen in the game.** The appendix is unrun code; the pictures decide. Things to
  judge: the andon's cap at this size, whether the gateway (16px clear between the leaves) reads with a
  player in it, the gate's roof (dark teal-navy kawara) beside the walls' brown shingle cap.
- **#300 edits the same file, test file and docs paragraph.** Different functions, but both delete lines of
  the palette block 135-148 (adjacent lines: a textual conflict, resolved by deleting both sets) and both
  add tests and a docs sentence (keep both). Whichever lands second: if #300's `naga_stones` exists, the
  gate should call it and `cobbles()` / `COBBLES` / `N_COBBLE` go; and if #300's stone tones were changed
  in implementation, `N_COBBLE` should follow them. Until #300 lands the gate stands between old-look
  walls with warmer stones.
- **Borrowed helpers.** `plaster`, `musha`, `iron_post`, `lead_hip` (this file) and `roof_tile`, `speck`,
  `P_SHADE` (`generate_sendai_art.py`): a later change to one changes these sprites, and test 6 says so.
- **`lit` meta kept** on the andon (the ticket keeps `PIECES` data): at night it is the halo on unlit
  paper, as for the fronts of #307.

## Appendix: the three builders

```python
def andon_post():
    """Katamachi's street lamp: a tall paper andon in a wooden frame under a
    little tiled cap, the quarter's name down it in kana; unlit by day, the
    flame low in it a dim gold. (Its key holds `-lanterns`, so DayNight gives
    it a halo at night.)"""
    im, d = canvas(1, 2)                 # 32 x 64
    px = im.load()
    rect(im, 14, 2, 17, 4, N_KAWARA[3]); rect(im, 14, 2, 14, 4, N_KAWARA[4])      # the cap's knob
    for y in range(5, 12):                                        # the cap: a little tiled roof, its east end in shade
        w = 4 + (y - 5)
        for x in range(15 - w, 17 + w):
            px[x, y] = roof_tile(x, y - 5, N_KAWARA[2] if x > 12 + w else N_KAWARA[0])
        px[15 - w, y] = N_KAWARA[1][2]
    rect(im, 8, 12, 23, 12, H_WALL_LO); rect(im, 8, 49, 23, 49, H_WALL_LO)        # the frame's rails
    rect(im, 9, 13, 22, 48, H_WALL_DK); rect(im, 9, 13, 9, 48, H_WALL_LO)         # its stiles, the west one lit
    rect(im, 10, 13, 21, 48, H_PAPER)                             # the paper
    rect(im, 10, 13, 21, 13, H_REED)                              # the cap's shade on it
    rect(im, 10, 14, 10, 48, H_PAPER_HI); rect(im, 21, 14, 21, 48, H_REED)
    kana(d, ['ka', 'ta', 'ma', 'chi'], 12, 14, H_RED_LO, vertical=True)
    for x in range(11, 21, 2):                                    # the flame, low in it: one dithered row, then dim gold
        px[x, 45] = H_LAMP
    rect(im, 11, 46, 20, 48, H_LAMP)
    rect(im, 13, 50, 18, 58, H_WALL_LO); rect(im, 17, 50, 18, 58, H_WALL_DK)      # the post
    rect(im, 13, 50, 18, 50, H_WALL_DK)                           # the frame's shade on it
    rect(im, 10, 59, 21, 62, H_STONE); rect(im, 10, 59, 21, 59, H_STONE_HI)       # the stone it stands in
    rect(im, 10, 62, 21, 62, H_STONE_LO); rect(im, 20, 60, 21, 61, H_STONE_LO)
    hl.outline(im)
    return im


def samurai_gate():
    """A samurai house's nagaya-mon: one long gatehouse under a hipped roof of
    the pack's kawara seen from above; two wings of plaster over weatherboards
    on river stones, flush to the canvas so the Nagamachi wall joins them; the
    way through between iron-bound posts, the leaves folded back."""
    im, d = canvas(5, 3)                 # 160 x 96; you walk through column 2 (x 64-95)
    px = im.load()
    rect(im, 0, 35, 159, 35, C_SOFFIT)                            # the eave's underside
    for a, b, east in ((2, 61, 0), (98, 157, 6)):                 # a wing inside its corner post; the east one's end in shade
        plaster(im, a, 36, b, 55, east)
        for y in range(59, 84):                                   # weatherboards, a batten across them
            for x in range(a, b + 1):
                u, far = (x - a) % 6, east and x > b - east
                if u == 0 or y == 72:
                    c = C_SOFFIT if far else C_TB_DK
                elif u == 1 and not far:
                    c = C_TB                                      # a board's lit edge
                else:
                    c = C_TB_DK if far else C_TB_LO
                px[x, y] = c
    for x0 in (10, 39, 104, 133):                                 # barred openings, two a wing
        musha(im, x0, 42, x0 + 16, 50)
    for x in (32, 126):                                           # the frame's posts in the plaster
        rect(im, x, 36, x + 1, 55, C_TB_LO); rect(im, x, 37, x, 55, C_TB)
    sill_beam(im, 0, 56, 61, 58); sill_beam(im, 98, 56, 159, 58)  # the girt between plaster and boards
    rect(im, 0, 36, 1, 83, C_TB_LO); rect(im, 0, 37, 0, 83, C_TB)                  # the west corner post, lit
    rect(im, 158, 36, 159, 83, C_TB_LO); rect(im, 159, 36, 159, 83, C_TB_DK)       # the east one, in shade
    cobbles(d, 0, 84, 61, 95, pal=N_COBBLE); cobbles(d, 98, 84, 159, 95, pal=N_COBBLE)   # the wall's own rows and seed
    rect(im, 100, 61, 105, 77, H_PAPER)                           # the house's name board
    rect(im, 100, 61, 100, 77, H_PAPER_HI); rect(im, 105, 61, 105, 77, H_REED)
    for y in (64, 68, 72):
        rect(im, 102, y, 103, y + 2, C_TB_DK)
    # ---- the gateway: a studded lintel, iron-bound posts on their stones, the leaves folded back
    rect(im, 62, 36, 97, 47, C_TB)
    rect(im, 62, 36, 97, 36, C_TB_DK); rect(im, 62, 37, 97, 37, C_TB_HI); rect(im, 62, 46, 97, 47, C_TB_LO)
    for x in range(66, 96, 6):
        rect(im, x, 40, x + 1, 43, C_IRON); rect(im, x, 40, x, 40, C_IRON_HI)
    for x0 in (62, 92):
        iron_post(im, x0, 48, x0 + 5, 95, (56, 70, 84))
        rect(im, x0, 90, x0 + 5, 95, N_COBBLE[0][2])
        rect(im, x0, 90, x0 + 5, 90, N_COBBLE[1]); rect(im, x0, 95, x0 + 5, 95, N_COBBLE[2])
    for x0 in (68, 88):
        rect(im, x0, 48, x0 + 3, 93, C_TB_DK)
        rect(im, x0 + 1, 50, x0 + 1, 92, C_TB_LO)
        for y in range(54, 92, 7):
            rect(im, x0 + 2, y, x0 + 2, y, C_IRON_HI)
    rect(im, 72, 48, 87, 51, C_SOFFIT)                            # the passage's ceiling: opaque
    lead_hip(im, 1, 158, 9, 31, 18, 8, pal=N_KAWARA)
    hl.outline(im)
    cast(im, 53, [(73, 86)] * 4)                                  # the roof's shade on the way through
    return im


def canal(side):
    """The Nagamachi canal's banks, as ground tiles over pond-autotile's blue:
    flat, opaque, no ink. Every pattern repeats in 32, so they tile east-west."""
    im = Image.new('RGBA', (32, 32), N_WATER)
    px = im.load()
    if side == 'n':
        for y in range(22):
            for x in range(32):
                if y < 5:                                         # the coping from above: long stones, a lit arris, its nose in shade
                    u = x % 16
                    c = G_ST_HI if y == 0 else (G_ST_DK if y == 4 else (
                        G_ST_LO if u == 15 else (G_ST_LT if u == 0 else G_ST)))
                elif y < 17:                                      # the wall of fitted stone, green at the waterline
                    yy, row = (y - 5) % 4, (y - 5) // 4
                    if yy == 3 or (x + row * 4) % 8 == 7:
                        c = G_ST_DK
                    else:
                        c = G_ST_MD if yy == 0 else G_ST_LO
                    if y > 12 and speck(x, y, 1) < 60:
                        c = G_LICHEN_DK if speck(x, y, 8) < 55 else G_LICHEN_LO
                    elif y > 9 and speck(x, y, 1) < 14:
                        c = G_LICHEN_DK
                elif y == 17:
                    c = N_WATER_LINE
                elif y < 21 or (x + y) % 2:
                    c = N_WATER_SH                                # the wall's shadow on the water, ending in one dithered row
                else:
                    c = N_WATER
                px[x, y] = c
        glints = ((4, 9, 25), (18, 26, 28), (12, 15, 23))
    else:
        for y in range(20, 32):                                   # the near kerb from above: long stones, then their south face
            for x in range(32):
                u = (x + 5) % 16
                if y == 20:
                    c = N_WATER_LINE
                elif y == 21:
                    c = G_ST_HI
                elif y == 26:
                    c = G_ST_LO                                   # the arris between its top and its face
                elif y == 31:
                    c = G_ST_DK
                elif y < 26:
                    c = G_ST_LO if u == 0 else (G_ST_LT if u == 1 else G_ST)
                else:
                    c = G_ST_DK if u == 0 else G_ST_MD
                px[x, y] = c
        glints = ((6, 14, 4), (20, 27, 10), (2, 6, 14), (15, 19, 17))
    for x0, x1, y in glints:
        rect(im, x0, y, x1, y, G_RING)
    return im
```
