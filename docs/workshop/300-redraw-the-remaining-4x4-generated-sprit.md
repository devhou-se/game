# Design: the last coarse generated sprites redrawn in the house look (#300, part 4 of #287)

All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are a tool's half-size pixels (32 a
cell, y from the top, boxes inclusive) unless "px" of the saved PNG is said. Written against `origin/master`
at `5ab5ceb8`. Nothing was prototyped: the drawings below are specified from the code and must be looked at
by the Implementation agent.

## Context

#287 wants every generated sprite at the pack's pixel size (32px a cell, doubled) and in the house look
(`docs/generators-and-checks.md`, "House look: GuttyKreum"; helpers in `tools/house_look.py`). This ticket
has the last of them. Measured today (before pictures: `/work/media/300-before-*.png`):

| Sprite | Made by | Grid now | Colours (not in any sheet) | Placed | This ticket |
|---|---|---|---|---|---|
| `nagamachi-wall`, `-bare`, `-corner-e`, `-corner-w`, `-v`, `-end`, `-gate` (1x2 each) | `generate_kanazawa_art.py` `wall()` | 2x2 | 11 to 26 (4 to 22) | no room, not registered | **redraw all seven**: one function draws them and they must join |
| `izakaya-stool_0_0` (1x1) | `extract_street.py` `stool()`: drawn, not cut from `art-source` | 4x4 | 4 (4) | `Izakaya`, `CocoOsaka1`, `ShopOsaka4`, `ShopAsahikawa4` | **redraw** |
| `wheel-boarding_0_0` (2x2) | `generate_wheel_art.py` `boarding()`: a crop of the pack wheel plus a door, seat, step and shade | 4x4 | 15 (1, plus a black shade) | `Osaka` | **stays on the wheel's grid**; its two non-pack colours fixed |
| `home-doormat_0_0` | `generate_house_art.py` | 2x2 | 4 (0) | 20 rooms | none: #330 did it (`house-art.test.js` holds it) |
| `dotonbori-arch_0_0`, `dotonbori-wheel_0_0` | `extract_dotonbori.py`: a crop of `GK_DB_F.png` scaled x4 | 4x4 | 30 / 20 (0) | `Osaka` | none: pack art |

The ticket names two Nagamachi walls; the other five are the same drawing and the same look, and
#307 / #385 left all seven to this ticket. #284 is not open and #286 has landed.

Outcome: same keys, sizes, anchors, `PIECES` rows and `config.json`; nine PNGs change
(seven walls, the stool, the boarding gondola), and perhaps `assets/map/world-map.png`.

## Approach

- **Nagamachi walls: the castle wall's skeleton in another dress.** `castle_wall()` (#385) already draws the
  same five kinds (h, v, end, corner-e, corner-w) by the recipe, with roofs seen from above and seams that a
  test pins. Its geometry moves into one shared function that takes the roof palette and three painters;
  the castle passes its own (its PNGs must come out pixel-identical, which two existing tests check), and
  Nagamachi passes cedar shingles (`G_SHINGLE`, #386's), ochre rammed earth, komo mats and river stones in
  sheet colours. The old parallel copy (`_fall`, `_v_coping`, `_naga_*`) is deleted. The cap moves up three
  rows to the castle's (rows 12-24); nothing places these sprites, so nothing else moves.
- **Stool: a hand-set 32x32 picture** in the Izakaya kit's timber (`generate_izakaya_art.W`), ink added by
  `house_look.outline`, doubled. Same seat height, so `Seats.js` (`dy: -14`) is untouched.
- **`wheel-boarding` is not redrawn at 2x2.** It is the pack wheel's own gondola (cropped from
  `dotonbori-wheel_0_0`, which a test asserts) and stands under three more of them on the wheel; at 2x2 it
  would be the one fine gondola of four, the mismatch #287 exists to remove, and "never mix pixel sizes in
  one sprite" rules out a fine door on a coarse pod. The ticket's own rule (pack art stays) covers it. What
  the tool adds is brought to the recipe's colours only: the lamp becomes `f3d890`, the shade `2a3151` at
  alpha 90 (the one translucent colour #386 uses) instead of black.

## Changes

### `tools/generate_kanazawa_art.py`

1. `_lead_v_coping(im, y0, y1, pal=None)`: take the tones from `pal or LEAD_PAL` (`_, lit, sh, _, _, eave,
   eave_dk`), in place of `C_LEAD_LIT`, `C_LEAD_SH`, `C_EAVE`, `C_EAVE_DK`.
2. New `_wall_piece(kind, pal, shadow, face, end_face, quoin)`: `castle_wall`'s body moved verbatim, with
   `C_LEAD` -> `pal[0]`, `C_LEAD_LIT` -> `pal[1]`, `C_LEAD_SH` -> `pal[2]`, `C_EAVE` -> `pal[5]`,
   `C_EAVE_DK` -> `pal[6]`, `lead_band(..., pal=pal)`, `_lead_v_coping(..., pal)`, row 25's `C_PL_SH` ->
   `shadow`, and its three inner pieces called as `face(im, x0, x1)`, `end_face(im)` and
   `quoin(im, east, fx0, fx1)` (the "long-and-short stones" loop and the line after it). It keeps
   `hl.outline(im)`. `wall()`'s docstring (what each kind is) moves here.
3. `castle_wall(kind)` becomes `return _wall_piece(kind, LEAD_PAL, C_PL_SH, _castle_face, _castle_end_face,
   _castle_quoin)`, the three being its old inner code at module level, unchanged.
4. Nagamachi's colours, one block above its painters (all sheet colours; the shingles are `G_SHINGLE`, which
   is defined further down the file, so name it inside function bodies only, never as a default argument):

   ```python
   N_EARTH, N_EARTH_HI, N_EARTH_LO, N_EARTH_DK = rgb('c6a663'), rgb('e3c587'), rgb('a7843b'), rgb('86624f')
   N_POST, N_POST_HI, N_POST_LO, N_POST_DK = rgb('7c5d56'), rgb('a68777'), rgb('594b45'), rgb('3c3029')   # weathered timber: the shingles' browns
   N_STONE = [rgb(c) for c in ('b3aaa0', 'be9e8c', 'a4b0b5')]
   N_STONE_HI, N_STONE_JOINT, N_STONE_DK = rgb('e4cecc'), rgb('8e7366'), rgb('594b45')
   ```

   Komo straw is `N_EARTH_HI` streaked with `N_EARTH`, its ropes `N_EARTH_DK` twisted with `N_EARTH_LO`: no
   new colour, so the worst piece (a komo corner) has 15 (8 shingle, 4 earth, 2 stone, ink).
5. Painters, pixel access and `rect` only, every one a function of the absolute x so pieces tile (period 32):
   - `naga_earth(im, x0, y0, x1, y1)`: row `y0` `LO`; row `y0+1` `LO` where `(x + y) % 2`; rows 34 and 43
     `LO` (the lifts) and 35 and 44 `HI` (their lit lip), only where the row is `>= y0 + 4`; row `y1` `DK`;
     elsewhere `n = speck(x, y, 3)`: `HI` if `n < 6`, `LO` if `n > 91`, else `N_EARTH`.
   - `naga_stones(im, x0, y0, x1, y1, seed=0)`: `cobbles()`'s arithmetic unchanged (courses of 6, stones of 8),
     with tone `N_STONE[(k * 2 + j * 3 + seed) % 3]`, `5f5850` -> `N_STONE_DK`, `776e64` -> `N_STONE_JOINT`,
     `ddd5c4` -> `N_STONE_HI`. `cobbles()` itself stays as it is: the samurai gate uses it.
   - `naga_komo(im, x0, x1)`: `komo_mats()`'s arithmetic unchanged (pole row 27, hem 46-48, ropes on rows 31,
     38, 44, seam at `u == 31`, ties at `u` 8 and 23), with pole `N_POST_LO`; mat `N_EARTH_HI`, `N_EARTH`
     where `streak == 4` and on the row under each rope; rope `N_EARTH_DK`, `N_EARTH_LO` where
     `(u + y) % 4 == 0`; seam and ties `N_EARTH_DK`; fringe ends `N_EARTH_HI`, never below row 50; the other
     columns' pixel under the hem `N_EARTH_LO`. No `MAT_HI`.
   - `_naga_face(im, x0, x1, komo)`: `naga_earth(im, x0, 26, x1, 51)`, `naga_stones(im, x0, 52, x1, 63)`,
     then the mats if `komo`.
   - `_naga_end_face(im)`: row 32, x 5-26 `N_EARTH_DK`; `naga_earth(im, 8, 33, 23, 51)`; a lit post x 5-7,
     rows 33-51 (`N_POST`, column 5 `HI`, column 7 `LO`); a shaded post x 24-26 (`N_POST_LO`, column 24
     `N_POST`, column 26 `DK`); `naga_stones(im, 5, 52, 26, 63, 3)`.
   - `_naga_quoin(im, east, fx0, fx1)`: the corner post over the face, rows 26-51, 4 wide: east, x
     `fx1-3..fx1` in the shaded post's tones; west, x `fx0..fx0+3` in the lit post's.
   - `_naga_gate()`: `canvas(1, 2)`; `lead_band(im, 0, 3, 31, 18, pal=G_SHINGLE)` (the wicket's roof seen from
     above, its ridge 9 rows above the wall's); lintel rows 19-23 across (row 19 `N_POST_DK`, the eave's
     shade; 20 `HI`; 21-22 `N_POST`; 23 `LO`); the lit post x 0-4 and the shaded post x 27-31, rows 24-58;
     a stone under each, rows 59-63 (`N_STONE[0]`, row 59 `N_STONE_HI`, row 63 `N_STONE_JOINT`); the leaf
     folded back x 5-8, rows 24-62 (`N_POST_LO`, column 6 rows 26-61 `N_POST`, its pull at (7, 44)
     `N_EARTH`); x 9-26 below the lintel stays clear; `hl.outline(im)`.
6. `wall(style, kind)` keeps its name and signature: `_naga_gate()` for `'gate'`, else `_wall_piece(kind,
   G_SHINGLE, N_EARTH_DK, face, _naga_end_face, _naga_quoin)` with `face = lambda im, x0, x1: _naga_face(im,
   x0, x1, style == 'komo')`.
7. Delete what nothing uses afterwards: `_naga_coping`, `_naga_face` (old), `komo_mats`, `MAT*`, `_fall`,
   `_v_coping`, `SHINGLE_P`, `OCHRE*`, `STRAW*` and `ROPE` (line 140). Keep `cobbles`, `roof`, `h3`, `shade`
   (the samurai gate and other tools use them).
8. Words: the module docstring's Nagamachi lines and its house-look sentence (add the seven walls, #300), and
   the `PIECES` descriptions of the seven where the drawing changed (the mats are paler than the earth; the
   cap is seen from above). No `PIECES` data changes.

### `tools/extract_street.py`

`import house_look as hl`. Replace `WOOD…`, `STOOL` and `stool()`; `build()` and `main()` are untouched, so
the key, tile name and anchor are as now. Update the docstring's stool lines and the section comment (house
look, the Izakaya kit's timber, half size and doubled; no longer "4x").

```python
# ---- the izakaya stool, in the house look: the Izakaya kit's timber (generate_izakaya_art.W), dark to light
STOOL_WOOD = dict(zip('abcdef', (hl.rgb(t) for t in '3f210f 5a3827 71412a 7f513b aa775f bb8971'.split())))
STOOL = [
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '................................',
    '..........ffffffffffff..........',    # row 7: the seat's lit rim
    '........ffeeeeeeeeeeeeee........',
    '.......feeeeeeeeeeeeeeeee.......',
    '......feeeeeeeeeeeeeeeeeee......',
    '......feeeeeeeeeeeeeeeeeee......',
    '......feeeeeeeeeeeeeeeeeed......',
    '......cedededededededededc......',    # row 13: the one dithered row; the seat's edge begins
    '......ccddddddddddddddddcc......',
    '......bcccddddddddddddcccb......',
    '.......bccccccccccccccccb.......',
    '........bbccccccccccccbb........',
    '........dcbbbbbbbbbbbbcb........',    # row 18: the front legs begin
    '........dcb.ba....ba.dcb........',
    '........dcb.ba....ba.dcb........',
    '........dcb.ba....ba.dcb........',
    '........dcb.ba....ba.dcb........',
    '........dcb.ba....ba.dcb........',
    '........dcbccccccccccdcb........',    # rows 24-25: the stretcher
    '........dcbaaaaaaaaaadcb........',
    '........dcb.ba....ba.dcb........',
    '........dcb..........dcb........',
    '........dcb..........dcb........',
    '........dcb..........dcb........',
    '................................',
    '................................',
]


def stool():
    im = hl.pixmap(STOOL, STOOL_WOOD)
    hl.outline(im)
    return hl.double(im)
```

Look at it at game size beside `izakaya-in-table_0_0` and `karaoke-in-stool_0_0`
(`python3 tools/house_look.py --sheet …`) and in the room; pixels may be nudged, within the tests below and
with the seat's top staying on rows 7-15.

### `tools/generate_wheel_art.py`

In `boarding()`: the shade's fill `(0, 0, 0, 70)` -> `(42, 49, 81, 90)`; the lamp's two points
`(255, 222, 150)` -> `(243, 216, 144)`. Nothing else: `POD`, `PX`, the crop, the assert and the resize stay.
Docstring: the gondola stays 4 px to the pixel because it is the pack wheel's own (#300).

### Regenerate

```bash
python3 tools/extract_street.py
python3 tools/generate_kanazawa_art.py --sheet /tmp/kz-sheet.png --scenes /tmp/kz
python3 tools/generate_wheel_art.py --preview /tmp/wheel.png
python3 tools/make_worldmap.py --pil
```

Commit only the PNGs whose pixels changed: the seven `nagamachi-wall*`, `izakaya-stool_0_0`,
`wheel-boarding_0_0`, and `assets/map/world-map.png` if it did. `extract_street.py` and the wheel tool
re-save their other files; `git checkout` any that differ in bytes only. `git diff config.json tiled/` must
be empty.

### Docs

- `docs/generators-and-checks.md`, "House look: GuttyKreum": after the Kanazawa paragraph, the seven
  Nagamachi walls (#300; the castle wall's skeleton, `_wall_piece`, in shingle, earth, komo and river stone;
  held by `kanazawa-art.test.js`); one paragraph for the stool and the boarding gondola (why it keeps the
  wheel's 4px grid); and in the Shinsekai paragraph replace "the arch (#300)" with "the Shinsekai arch (in
  no ticket: #300's arch was Dotonbori's, which is pack art)".
- `docs/landmarks-and-towns.md`, the wheel's **Art** bullet: the gondola keeps the wheel's grid; the shade
  and lamp are sheet colours (#300).

## Data and interfaces

None. No `config.json`, palette, prefab, `tiled/` or `devhouse.world` change; rooms touched: none.
`_lead_v_coping` gains an optional `pal`; `castle_wall`, `wall`, `lead_band`, `lead_hip` and every name
other tools import from `generate_kanazawa_art.py` keep their signatures.

## Tests

Extend three files (each has the PNG and sheet-colour helpers already):

- `tools/tests/kanazawa-art.test.js`, for the seven `NAGA` keys, as the #385 castle tests do: 64x128 px,
  2x2 blocks, alpha 0 or 255; sheet colours only, at most 16, none on more than half the opaque pixels, none
  of `f6dc8c f2c66a f9c22e f3d890 2b373c 000000`; every opaque pixel beside a clear one inside the canvas is
  `0a1627`; joins (px): `-corner-e` column 0 and `-corner-w` column 63, rows 22-127, are `nagamachi-wall`'s;
  `-end` rows 0-35 and 64-127 are `-v`'s; both corners' rows 0-21 are `-v`'s; `-bare` rows 22-51 and 104-127
  are `nagamachi-wall`'s; the builders (`wall`, `_wall_piece`, `_lead_v_coping`, `_lead_fall`, `naga_earth`,
  `naga_stones`, `naga_komo`, `_naga_face`, `_naga_end_face`, `_naga_quoin`, `_naga_gate`, and the three
  `_castle_*`) call no `.polygon(`, `.ellipse(`, `.arc(`, `.line(`, `roof(`. Rename the #385 rebuild test to
  "…rebuilds the castle pieces (#385) and the Nagamachi walls (#300)" (same body: it now proves the castle
  did not move and the committed walls are the tool's); update the file's header comment.
- `tools/tests/izakaya.test.js`: `izakaya-stool_0_0` is 64x64, 2x2 blocks but not 4x4 blocks, alpha 0 or
  255, its colours a subset of the kit's six timber tones and `0a1627`, none on more than half, its
  silhouette `0a1627`.
- `tools/tests/views.test.js`: `wheel-boarding_0_0` is 128x128, every 4x4 block one colour, every pixel with
  alpha > 0 a sheet colour (`sheetColours()`), its only alpha besides 0 and 255 is 90 on `2a3151`; the tool
  holds no `(0, 0, 0, 70)`.

Run: `node tools/test_game.js kanazawa izakaya views seats coco kansai hokuriku` while working (Kansai and
Hokuriku borrow the castle helpers); then once each `node tools/test_game.js`,
`python3 tools/test_blog_to_npc.py`, `node tools/play.js check`, `python3 tools/check_generators.py` (expect
no DRIFT after the regenerate step; the summary names the nine changed sprites),
`python3 tools/sync_cities.py --check`, and `node tools/browser/regress.js` (`tools/browser/README.md`, "A
slow machine").

By eye: `/tmp/kz/kanazawa_art_nagamachi.png` and the wall strip of `/tmp/kz-sheet.png` against
`300-before-nagamachi-scene.png` (walls beside the castle's, corners and the north-south runs closing, mats
readable against the earth); in a browser, desktop and a phone size, the Izakaya (sit on a stool at the bar
and at a table: the player sits on the seat, not above it), `CocoOsaka1`, and the wheel's foot in Osaka by
day and `?tod=night`. Save after pictures to `/work/media/`.

## Risks and open questions

- **`wheel-boarding` stays 4x4.** The ticket lists it for a redraw but did not know it is a crop of the pack
  wheel. If the owner wants it fine all the same, that is a new gondola drawn from nothing, and
  `views.test.js` (#242, "its art is cut from the wheel's own sprite") and the wheel's docs change with it.
- **The drawings are unseen.** The stool's picture and the walls' tones are worked out on paper. The tests
  bound them; the Implementation agent adjusts pixels and, if a piece exceeds 16 colours, drops `a4b0b5`
  from `N_STONE`. If the mats do not read against the earth, the straw may take `c6aa71` for its streaks
  (16 colours on a komo corner: the limit).
- **The castle must not move.** `_wall_piece` is a mechanical lift; the renamed rebuild test and the #384
  rerun test fail if any castle PNG changes, and `kansai-art` / `hokuriku-art` if a shared helper did.
- **The walls' cap is three rows higher** than the old Nagamachi cap, and `nagamachi-samurai-gate` beside
  them is still the old drawing (see below): the scene will show new walls against an old gate.
- Left alone as pack art: `dotonbori-arch_0_0`, `dotonbori-wheel_0_0`; `wheel-boarding_0_0` keeps the pack's
  grid. Already done: `home-doormat_0_0` (#330).
- Outside this ticket, for new tickets: `osaka-shinsekai-arch_0_0` (placed in Osaka, 13 non-sheet colours;
  #426 / #427 / #429 assigned it to #300 by mistake); the wheel ride's four pictures
  (`view-gondola`, `view-dotonbori-*`), whose own colours #296's parts left; and Kanazawa's last four
  old-look sprites (`nagamachi-samurai-gate`, `nagamachi-canal-n` / `-s`, `katamachi-andon-lanterns`).
