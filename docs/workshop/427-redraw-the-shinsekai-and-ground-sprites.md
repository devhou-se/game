# 427: Shinsekai's fronts and street pieces and Osaka's two grounds in the house look

Part 3 of 4 of #296. All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the tool's
half-size pixels (32 a cell, y from the top) unless a cell `[col, row]` is named. Written against
`origin/master` at `a4081fc8`.

## Context

`tools/generate_osaka_art.py` draws 34 sprites and two 9-role ground families. **None of it is in the house
look yet**, the block headed "Shinsekai, redrawn" included (that was #219's second pass, in the Sapporo kit's
style): measured on the committed PNGs, every sprite has 6 to 59 colours that no GuttyKreum sheet has, an ink
(`0a1627`) outline, lit yellow windows and doorways, ellipses and polygons, and 5x7 capitals scaled 2 and 3
times. So this ticket is 12 sprite builders and 18 tiles, not the four the sizing comment counted.

What this ticket redraws, in place (the tool's own Shinsekai list, less the arch and the tower, and both
ground families, since "the ground families" is plural and the tool has exactly two):

| Key (`assets/sprites/<key>.png`) | Cells | Builder | Colours now (not the pack's) |
|---|---|---|---|
| `osaka-oni-kushikatsu_0_0` | 4x5 | `oni_kushikatsu` (`oni`) | 47 (40) |
| `osaka-retro-arcade_0_0` | 4x5 | `retro_arcade` (`_arcade_front`, `cabinet`) | 40 (35) |
| `osaka-shooting-gallery_0_0` | 3x4 | `shooting_gallery` | 31 (25) |
| `osaka-shogi-parlour_0_0` | 3x4 | `shogi_parlour` | 28 (23) |
| `osaka-tachinomi_0_0` | 3x4 | `tachinomi` | 37 (31) |
| `osaka-lucky-idol_0_0` | 2x3 | `lucky_idol` | 16 (12) |
| `osaka-fugu-lantern_0_0`, `osaka-fugu-sign_0_0` | 2x3, 2x2 | `fugu_lantern`, `fugu_sign` (`fugu`) | 21 (17), 19 (17) |
| `osaka-gacha-row_0_0`, `osaka-gacha-single_0_0` | 2x2, 1x2 | `gacha_row`, `gacha_single` (`gacha_machine`) | 16 (12), 14 (10) |
| `osaka-shinsekai-lanterns_0_0` | 1x2 | `shinsekai_lanterns` | 13 (9) |
| `osaka-beer-crates_0_0` | 1x1 | `beer_crates` | 15 (14) |
| `osaka-retro-paving-autotile_<role>` x9 | 1x1 | `retro_tex`, `retro_kerb` | 8 to 11 (all) |
| `osaka-boardwalk-autotile_<role>` x9 | 1x1 | `board_tex`, `board_kerb` | 9 to 13 (all) |

Not redrawn here, and their PNGs must not change:

- `osaka-shinsekai-arch_0_0` (#300) and `osaka-tsutenkaku_0_0` (#428 is "the Tsutenkaku tower"; this ticket's
  list names fronts, lantern-street pieces and grounds, not the tower).
- Everything the tool lists under Dotonbori (#426): the crab, takoyaki, gyoza, billboard, dragon, okonomiyaki,
  sign towers, pier, landing, boat, neon pole, rail, quay wall, queue rope, menu board. The gyoza izakaya, the
  dragon ramen, the queue rope and a menu board stand on Shinsekai's row, so that row is mixed until #426 lands.
- `osaka-station-front_0_0` and `osaka-wheel-mall_0_0` ("Station front"): in neither part's list and in no room.

Facts that shape the design:

- **All 12 sprites and both families are on the map** (`generate_osaka.py`, room `Osaka`, rows 17-19, 23 and
  29-43), so players see this change, and `assets/map/world-map.png` changes with it.
- **`lit` in `PIECES` goes into `config.json`** (`art_register.register`, `spriteMetadata.<key>.glow`), and
  DayNight puts its lamp halo on the top cell of `osaka-shinsekai-lanterns`. The ticket allows no config
  change, so `lit` is not edited and each lit thing stays where its spot is (table below).
- `ShopOsaka2` opens at the oni shop's door cell `[2, 4]` and `ShopOsaka3` at the tachinomi's `[1, 3]`; the
  arcade's `[2, 4]` and the shogi parlour's `[1, 3]` are sealed doors. The shooting gallery has none.
- `tools/line_art.py` imports `STEEL*` from this tool; `shinsekai_arch`, `tsutenkaku` and the Dotonbori
  builders use the old shared helpers and colours. None of those may be edited or removed.
- `check_generators.py` reruns the tool (`ART_TOOLS`, by pixels) and `kansai.test.js` (#411) reruns it on a
  copy of the committed sprites; `save_png` leaves an unchanged PNG alone, so a second run changes nothing.
- No sprite in scope has foliage; that rule of the ticket has nothing to act on.

## Approach

Redraw each builder under its own name, so `PIECES`, `FAMILIES`, `SPRITES`, `PLACED`, keys, sizes, anchors,
`door`, `solid`, `walk` and `lit` are untouched. Follow the landed Fukuoka food shops (#354,
`generate_fukuoka_town_art.py:790-1320`, `fukuoka-ramen-shop_0_0` and its neighbours are the pictures to
compare with) and Sendai's izakaya (`generate_sendai_town_art.py:2890`):

- **One new section** for the 12 builders, between two marker comments, with a section-local palette
  (`SK_`) and helpers (`sk_`). Old shared helpers and colours stay as they are for the arch, the tower and
  #426. A second section-local copy of a helper that #426 also writes is accepted (as Fukuoka's sections do).
- **Colours**: `rgb()` constants that are GuttyKreum sheet colours only, as ramps whose shadows turn in hue.
  Starting ramps (all checked against the sheets): red `e78d7b d16b56 aa4d31 8a3a22 5b283b`; lamp gold
  `f3d890 c6a663 a7843b 86624f`; ochre `e3c587 c6aa71`; cream `fafcfd e4cecc d7b6ab be9e8c 8e7366`; steel
  `dae2e4 a4b0b5 848295 575f79 47485d`; char `2a2636 191c2a`; wood `bb8971 aa775f 7f513b 594b45 5a3827`;
  mint `b1dfdc 93c297 6c8e7f 508582 395050`; violet `8f72b6 5c527d 444679 3c396d`; pink `ff9b92 bb6479
  83374f`; blue `bbe9ff 7db9fa 425faa 314b8e`; rust `ce6a42 904a37`; glass `2c2d51` with glare `4b6396` and
  head `2a3151` (what `generate_sendai_art.pane` paints). Never `ffffff` or `000000`.
- **Drawing**: `d.rectangle`, `d.point`, pixel access, `hl.pixmap` / `hl.stamp`, `hl.scanlines` and
  `hl.text` only; integers only; alpha 0 or 255. No `ellipse`, `polygon`, `arc`, `pieslice`, `chord`, `line`
  or `math.` in the section, and none of the old helpers (`ball`, `tube`, `chochin`, `doorway`, `lit_window`,
  `person`, `facade_tile`, `pent_roof`, `stripes`, `board`, `bulbs`, `steam`, `star`, `glass_door`, the 5x7
  `text` / `kana` / `ctext` / `ckana`).
- **Outline**: `outline(im, NAVY)` last (`172459`, as the ticket says and Fukuoka does). Nothing is drawn in
  the outermost pixel ring of the canvas, so the outline closes all round; a front's stone step ends at
  `y = H - 2`. Lines inside the silhouette take the dark tone of the family they cross.
- **Light** from the upper left; no face one colour from edge to edge (courses, boards, ribs, scanlines, or a
  lit row and a darker far side); dither only as a single row.
- **Roofs** are seen from above (a flat deck, ribbed tin, or the pack's kawara through
  `generate_sendai_art.roof_tile`) with the mascot standing on them; pent roofs are kawara or tin courses.
- **Glass** is `pane()`: dark with a slanted glare. No window, doorway or fish is lit by day; the old people
  in lit rooms go (a keeper at an open hatch stays, in pack tones against a dark opening, as Sendai's cook).
  The night light is the unchanged glow spots.
- **Lamps and bulbs** are `c6a663`, with `f3d890` as a highlight pixel only. A neon tube (the arcade) is a
  light tone inside its own ramp's dark tone on a dark scanlined board in a steel housing, never gold (#354's
  rule; its `neon(d, fn, col, dark)` is the pattern).
- **Text** is `hl.text` (PixelMplus12, 12 px, 1-bit), lighter than its ground with a (+1, +1) shadow in the
  ground's dark tone, or darker with none; it may be stamped twice 1 px apart for a 2 px stroke
  (`generate_sapporo_art.spaced` does). Nothing is scaled. Measured ink sizes: `串カツ` 34x12, `GACHA` 29x9,
  `SHATEKI` 40x9, `TACHINOMI` 52x9, `将棋` vertical 11x23, `ソース` vertical 10x34, `福` / `酒` 11x11,
  `OPEN` 23x9. Lettering that must be bigger (the arcade's GAME, the shogi piece's 王) is hand-set in
  rectangles or an `hl.pixmap` with 2 px strokes. Every word stays generic or invented, as the docstring says.
- **Colour count**: at most 16 for `beer-crates`, `gacha-single` and `shinsekai-lanterns`, 24 for the rest;
  no colour on half a sprite's opaque pixels.

Helpers to write (bodies copied from the named model with `SK_` colours, or new):

| Helper | Model / what it does |
|---|---|
| `sk_tiles`, `sk_boards`, `sk_tin`, `sk_deck`, `sk_housing`, `sk_noren`, `sk_lantern`, `sk_step` | `fn_tiles`, `fn_boards`, `fn_sheet_roof`, `fn_deck`, `fn_housing`, `fn_noren`, `fn_lantern`, `fn_step` of `generate_fukuoka_town_art.py` |
| `sk_kawara(im, x0, y0, x1, y1)` | `kawara` of `generate_sendai_town_art.py`: `roof_tile(x, y - y0)` over the box |
| `sk_neon(d, fn, tube, halo)` | Fukuoka's `neon`: `fn` drawn at the four 1 px offsets in `halo`, then in place in `tube` |
| `sk_ball(im, cx2, cy2, rx2, ry2, tones, keep=None)` | new: a filled ellipse by integer test in doubled coordinates (as `generate_sapporo_art.disc`), lit as the old `ball` was but in integers: with `nx`, `ny` the offsets scaled to +-1000, `t = (55 * nx + 70 * ny) // 100`; `dk` if `t > 660`, `lo` if `t > 280`, `hi` if `t < -420` and `nx*nx + ny*ny < 780000`, else `base`. `tones = (hi, base, lo, dk)`; `keep(u, v)` limits it to a part (the fish's back, a belly) |
| `sk_limb(d, pts, w, tones)` | `bough` of `generate_sendai_town_art.py`: a rectangle a step, the west or top pixel lit, the east or bottom dark |
| `SK_STAR` | a hand-set `hl.pixmap` star, stamped in a colour with `hl.stamp` |

What each becomes. "At" positions are the old ones and are kept, so each glow spot (cells x 32) still sits on
its thing:

| Sprite | Kept where it is (glow spot) | Picture |
|---|---|---|
| Oni kushikatsu, 128x160 | oni's head about (64, 34); board y68-88 (64, 78); lantern row y92-103 (64, 98); window x10-58 y118-142 (34, 130); door x66-93 from y119 (80, 142) | A flat roof seen from above (y44-59) with the oni sat on it: red skin in the red ramp (`sk_ball` head and fists, `sk_limb` arms), black curls, cream horns, fangs, ink scowl, an ochre tiger skin with dark stripes, an iron club (steel, studs) and one giant skewer (wood, fried pieces in gold tones, one green). Ochre tile in courses; a red board in a steel housing, `串カツ` in white with a star either side; nine unlit white paper lanterns, marks alternately red and dark; a red and cream awning; a timber ground floor with a dark glass window (the counter's edge seen through it), glass leaves under a parted red noren in cell `[2, 4]`, a cream notice `ソース` down it in red; a stone step. |
| Retro arcade, 128x160 | joystick ball centre (50, 11); marquee y58-86 (64, 72); cabinet window x8-61 y98-150 (35, 125); doors x66-93 (80, 134); crane machine x98-119 (109, 118) | A flat roof seen from above (about y44-55) carrying a dark console with a steel stick, a red `sk_ball` and two round buttons (gold tones, mint). Violet cladding in panels under a pink cornice; the marquee a dark scanlined board in a steel housing: GAME hand-set as a pink tube, a pink heart, a blue pixel critter, `c6a663` bulbs round it; a band of mint and pink chevrons; a dark glass window with three cabinets seen through it (dark bodies, small screens each a light tone in its own dark); glass doors under a blue `OPEN` box in cell `[2, 4]`; a crane machine: dark glass with glare, prizes as small coloured blocks, a pink base. |
| Shooting gallery, 96x128 | target centre (26, 20); name board y46-64 (48, 55); open stall y68-108 (48, 88) | A low red tin roof seen from above (about y30-41); on it the giant target (rings by integer test, red and cream, a gold-tone centre, lit rim upper left, a cork stuck in it) and the cork rifle (wood stock, iron barrel by `sk_limb`). Mint boards in courses, the far side darker; a cream scanlined board in a red frame, `SHATEKI` in red; the open stall dark inside under a string of `c6a663` bulbs: three stepped wooden shelves of prizes (boxes with a lit top, round soft toys), the keeper at the east end; a wooden counter with two rifles and a dish of corks; upright mint boards below with three red stars. No door. |
| Shogi parlour, 96x128 | piece x26-70 y12-80; upstairs windows x9-23 and x72-86, y54-72 (16, 62), (80, 62); street window x8-30 y99-117 (19, 109); door x34-61 (48, 110) | A kawara roof seen from above (about y26-43, a ridge cap) with the giant piece standing through it, drawn a row at a time: pale boxwood (ochre face, a lit west edge, a darker east band and foot, a few grain flecks), 王 in dark rectangles 2 px thick, a red seal. Black boards upstairs with two dark lattice windows; a kawara pent (y85-93); a timber ground floor: a dark glass window with the corner of a board and two cushions seen through it, glass leaves under a parted brown noren in cell `[1, 3]`, a cream board `将棋` down it; a stone step. |
| Tachinomi, 96x128 | board x12-72 y42-56; big lantern x72-85 y56-77 (78, 67); hatch x8-31 y95-125 (20, 102); door x34-61 (48, 110) | A rusting tin roof seen from above in the clear top cell (about y20-35, ribs, rust specks). Corrugated tin wall in vertical ribs, rust at the seams; a red board, `TACHINOMI` in white; two small posters (a mug on cream, a red disc on faded mint); the big red lantern with `酒`; a tin lean-to; a timber ground floor: the bar hatch open and dark, bottles on a back shelf, the keeper's head and shoulders, mugs on a wooden counter, planks under it; a lattice glass door under a brown noren in cell `[1, 3]`; two gold-tone crates with bottles; a stone step. |
| Lucky idol, 64x96 | owl centre (32, 42) | A cut stone plinth (steel tones, lit west, courses), a red cloth, a gold-tone plaque with `福`; the owl a `sk_ball` in lamp-gold tones with stepped ear tufts, darker folded wings, a belly rubbed bright (a lighter ball, scalloped feathers as stepped pixels), a red bib, cream eye discs ringed dark with pupils and a glint, sweeping dark brows, an orange (`ce6a42`) beak and talons. |
| Fugu lantern 64x96, fugu sign 64x64 | fish centre (38, 43) and (33, 29) | One shared `fugu`: unlit paper, a cream belly (`sk_ball`), a brown spotted back (`a68777 8e7366 7c5d56`, spots `594b45`) through `keep`, short spikes all round from a hand-set list, fins, paper ribs, big eyes, red lips, a red tassel. The lantern hangs from a timber post and bracket on a stone foot; the sign from an iron wall bracket. |
| Gacha row 64x64, gacha single 32x64 | machines 15x23 at (2 + 15i, 14 + 23r); 16x23 at (8, 14) and (8, 37) | One shared machine: a body in one of at least four ramps (lit west edge, dark east and foot), a dark glass capsule window with glare and capsules as 2 px dots, a cream card with a colour stripe, a steel knob, a dark chute. The row under a red board, `GACHA` in cream; the single under a gold-tone bar and a red star; both on a steel base ending at y62. |
| Shinsekai lanterns, 32x64 | upper pair in the top cell (DayNight's halo) | A timber post on a stone foot under a small kawara cap, two cross arms, four unlit paper lanterns (three cream, one red; marks; a `c6a663` heart) by `sk_lantern`. |
| Beer crates, 32x32 | | Three crates (gold-tone, a red one on it, a mint one beside): lit top and west edges, dark east and foot, a hand hole, ribs; brown bottles with `c6a663` caps in two of them. |

The implementer draws, looks at the result beside the Fukuoka shops and at night, and tunes; the rules and
the tests below are the contract, the "about" coordinates are not.

### The two grounds

`_edge()`, `family()`, `ground()` and the kerb width 3 stay; only colours, `retro_tex`, `retro_kerb`,
`board_tex` and `board_kerb` change. Patterns, periods and so the `FAMILIES` descriptions stay true. Each
`tex(x, y)` is called with 0..31 and tiles at 32; each kerb depends only on `(m, along)` with a period that
divides 32: that is what keeps the nine roles joining. Starting code (tune tones after looking, keep the
structure):

```python
# The two grounds in the house look (#427): sheet colours only, each tile and plank lit from the upper left,
# each kerb a lip, a jointed face and one dithered row of its shadow.
DECKING = (rgb('68422d'), rgb('5a3827'), rgb('71412a'), rgb('68422d'))     # ironwood, a tone a row of planks
DECK_HI, DECK_GAP, DECK_BUTT, DECK_GRAIN = rgb('7f513b'), rgb('2a2636'), rgb('4d3326'), rgb('594b45')
EDGE_STEEL, SCREW, STUD = (rgb('a4b0b5'), rgb('848295'), rgb('575f79')), rgb('a4b0b5'), rgb('c6a663')


def board_kerb(m, along):
    if m == 1 and along % 8 == 3:
        return STUD                                               # footlight studs: the pack's dim lamp gold
    if m == 2:
        return EDGE_STEEL[2] if along % 2 else DECK_GAP
    return EDGE_STEEL[m]


RETRO = (rgb('e4cecc'), rgb('d7b6ab'), rgb('e6d6cd'), rgb('c69f96'))       # cream, rose, a worn tile of each
RETRO_HI, RETRO_JOINT = (rgb('fafcfd'), rgb('e4cecc')), rgb('be9e8c')
INSET_HI, INSET, INSET_LO = rgb('93c297'), rgb('508582'), rgb('395050')
BORDER_HI, BORDER, BORDER_LO = rgb('d16b56'), rgb('aa4d31'), rgb('8a3a22')


def retro_tex(x, y):
    """Retro tiled paving: an 8px checker of cream and dusty rose, each tile lit along its top row and
    west column, a teal inset over every second crossing of the joints, worn here and there."""
    u, v = (x + 2) % 16, (y + 2) % 16
    if u < 3 and v < 3:
        return INSET_HI if u == 0 or v == 0 else (INSET_LO if u == 2 or v == 2 else INSET)
    if x % 8 == 7 or y % 8 == 7:
        return RETRO_JOINT
    tx, ty = x // 8, y // 8
    if x % 8 == 0 or y % 8 == 0:
        return RETRO_HI[(tx + ty) % 2]
    return RETRO[((tx + ty) % 2) + (2 if h3(tx, ty, 5) < 60 else 0)]


def retro_kerb(m, along):
    if m == 2:
        return BORDER_LO if along % 2 else RETRO_JOINT
    return BORDER_LO if along % 8 == 7 else (BORDER_HI, BORDER)[m]
```

`board_tex` keeps its body (row stagger `(3, 19, 11, 27)`, gap row `y % 8 == 7`, butt joint `v == 31`,
screws at `v in (1, 29)` on `y % 8 == 3`, grain by `h3(x // 4, y, 17) < 26`) with the new tones, and its lit
row `y % 8 == 0` also takes `v == 0`, the pixel east of a butt joint.

## Changes

### `tools/generate_osaka_art.py`

1. Imports, after the existing ones: `import house_look as hl` and
   `from generate_sendai_art import pane, roof_tile` (no cycle: `generate_kanazawa_art` imports both already).
2. "Ground families" block: replace `DECKING`, `board_kerb`, `RETRO`, `retro_tex`, `retro_kerb` as above;
   recolour `board_tex` where it stands (after `beer_crates`).
3. First "Shinsekai" block: delete `cabinet`, `_arcade_front`, `TIN*` / `RUST`, `tachinomi`, `GACHA`,
   `gacha_machine`, `gacha_row`, `gacha_single`, `shinsekai_lanterns`. Keep `BACK` and `shinsekai_arch`.
4. "Shinsekai, redrawn" block: keep `lattice` and `tsutenkaku`. Replace everything from `def oni(` to the end
   of `beer_crates` with the new section, opened by
   `# ---- the house look (#427): Shinsekai's fronts and street pieces in the sheets' colours, rectangles and pixels only ----`
   and closed by `# ---- end of the house look (#427) ----`: the `SK_` palette, the `sk_` helpers, then
   `oni`, `oni_kushikatsu`, `retro_arcade`, `shogi_parlour`, `shooting_gallery`, `lucky_idol`, `fugu`,
   `fugu_lantern`, `fugu_sign`, `gacha_machine`, `gacha_row`, `gacha_single`, `shinsekai_lanterns`,
   `tachinomi`, `beer_crates`. `KOMA*` goes; `P_IRON`, `P_HORN`, `skewer` and every other shared name stay.
5. `PIECES`: only the description strings of the 12 rows, rewritten to the pictures above (no lit window, no
   customers, which cell the door is in). `FAMILIES` only if a tone word stops being true.
6. Module docstring: say that Shinsekai's fronts and street pieces (not the arch or the tower) and the two
   grounds are in the house look (#296), and correct the header lines whose picture changed.

Nothing else: not `PLACED`, `LOOK_UP`, `lit`, `manifest`, `sheet`, `scenes`, `main`, or any Dotonbori,
station, arch or tower code.

### `assets/sprites/` and `assets/map/`

Exactly 30 PNGs change, at their old sizes: the 12 sprites and the 18 `osaka-{retro-paving,boardwalk}-autotile_*`
tiles, written by `python3 tools/generate_osaka_art.py`. Then `python3 tools/make_worldmap.py --pil` and
commit what changes under `assets/map/`.

### `tools/tests/osaka-shinsekai-art.test.js` (new)

See Tests. Modelled on `fukuoka-food-night-art.test.js` (`read`, `hex`, `packColours`, `count`) and
`sendai-ground.test.js` (the three ground tests, with `KERB = { 'retro-paving': 3, boardwalk: 3 }` and the
`osaka-` file prefix).

### `docs/generators-and-checks.md`

One paragraph in "House look: GuttyKreum", after the Fukuoka one: which Osaka sprites of
`generate_osaka_art.py` are in the look (#427, part of #296), that their roofs are seen from above, the glass
dark, lamps `c6a663`, the arcade's neon by #354's rule, the night light from the unchanged glow spots, the
two grounds flat with a dithered kerb row; which are not yet (the arch #300, the tower #428, Dotonbori #426,
the station front and wheel mall); held by `tools/tests/osaka-shinsekai-art.test.js`.

## Data and interfaces

None. No `config.json`, `tiled/`, prefab, palette or `devhouse.world` change (a diff in `config.json` after
running the tool means `lit` or a size was changed: undo it). Keys, sizes, anchors, autotile roles and the
`--manifest` fields other than the 12 descriptions are as before. `gacha_machine`, `fugu` and `oni` change
signature; only this section calls them.

## Tests

New tests in `tools/tests/osaka-shinsekai-art.test.js` (names end `(#427)`), on the committed PNGs:

1. The 12 sprites have their sizes (cells x 64); every 2x2 block is one colour; alpha is 0 or 255; every
   opaque colour is on a GuttyKreum sheet and is not `ffffff` or `000000`; at most 16 colours for the three
   small ones and 24 for the rest; no colour on half the opaque pixels.
2. Every opaque pixel with a clear 4-neighbour (off the canvas counts as clear) is `172459`.
3. Dark glass: more than 500 px of `2c2d51` in the door cell of the oni shop `[2, 4]`, the arcade `[2, 4]`,
   the shogi parlour `[1, 3]` and the tachinomi `[1, 3]`, and some `4b6396` in each of those sprites.
4. Not lit by day: on each of the five fronts `c6a663` and `f3d890` together are under 8% of the opaque
   pixels; `osaka-shinsekai-lanterns_0_0` has some `c6a663` in its top cell.
5. Source: the tool's text between the two #427 markers has no `.ellipse(`, `.polygon(`, `.arc(`,
   `.pieslice(`, `.chord(`, `.line(`, `math.`, and no bare call (regex `(?<![\w.])name\(`) of `ball`, `tube`,
   `chochin`, `doorway`, `lit_window`, `person`, `facade_tile`, `pent_roof`, `stripes`, `board`, `bulbs`,
   `steam`, `star`, `glass_door`, `text`, `kana`, `ctext`, `ckana`.
6. Ground, as `sendai-ground.test.js`: the 18 files are 64 px, opaque and pixel-doubled; every colour is the
   sheets', at most 16 a tile, none on half of one; each role equals the centre outside its kerb and a
   corner's arms equal its edges' kerbs.

The committed art fails 1, 2, 3 and 6's colour test today, so the tests bite. `kansai.test.js`' #411 test and
`osaka.test.js` must pass unchanged.

The implementer runs, in order:

```bash
python3 tools/generate_osaka_art.py --sheet /tmp/427-before/sheet.png --scenes /tmp/427-before   # before editing: no file changes
node tools/play.js render Osaka /tmp/427-before/osaka.png
# ... edit; while working: node tools/test_game.js osaka-shinsekai kansai osaka ...
python3 tools/generate_osaka_art.py --sheet /tmp/427-after/sheet.png --scenes /tmp/427-after
python3 tools/generate_osaka_art.py && git status --short     # second run: nothing new; 30 PNGs, no config.json
python3 tools/house_look.py --sheet /tmp/427-sheet.png --scale 2 assets/sprites/osaka-oni-kushikatsu_0_0.png \
  assets/sprites/osaka-tachinomi_0_0.png assets/sprites/fukuoka-ramen-shop_0_0.png assets/sprites/sendai-izakaya_0_0.png
python3 tools/make_worldmap.py --pil
node tools/play.js render Osaka /tmp/427-after/osaka.png
node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check
python3 tools/check_generators.py       # no DRIFT for generate_osaka_art or make_worldmap (generate_ads / extract_city font drift is not this ticket's)
python3 tools/sync_cities.py --check
node tools/browser/regress.js
```

Look at, before and after: the render's Shinsekai rows (28-44) and boardwalk rows (15-24) at full size (every
kerb, corner and tile seam of both grounds; the fronts beside the unchanged gyoza izakaya and dragon ramen);
the tool's `osaka_art_shinsekai.png` and its `_night`; and the game by day and with `?tod=night` on a desktop
and a phone size. For the game shots: `node tools/browser/serve.js start`, then a script kept outside the
repository that requires `tools/browser/browser`, opens `url('?notitle=1&nointro=1&tod=night')`, awaits
`ready(page)`, calls `window.game.scene.keys.GameScene.roomManager.switchRoomInstant('Osaka', x, y)` for
(11, 39), (39, 39) and (16, 18), waits about 2.5 s and screenshots; `node tools/browser/serve.js stop` after.
At night each glow must sit on its board, lantern row, window, door or fish, and the lantern posts' halos on
their upper lanterns. The design's before pictures are in `/work/media/` (`427-before-*`); save the after
pairs there.

The summary says which sprites still read as flat (expect the gacha machines, the crates and the retro
paving to be the candidates), that no room or map data was touched, and whether the regression ran. Commit
the tool, the 30 PNGs, `assets/map`, the test and the docs as one commit, `gamev2: ... (#296)`.

## Risks and open questions

- **Bigger than sized**: 12 builders, two of them 4x5 with a mascot. Do the grounds first (their tests are
  independent), then the small pieces (they settle the helpers), then the fronts.
- **24 colours on the oni shop** is tight (skin, tiger skin, club, tile, board, lanterns, glass, timber).
  Share tones between materials before adding one. If it cannot be done, raise that one sprite's cap in test
  1 to what it needs, at most 28, and say so in the summary.
- **#426 edits the same file at the same time.** This design takes the tool's own split (its Dotonbori list
  is #426's). #426's text also names the fugu sign and the gacha row, which the tool lists and the map places
  in Shinsekai: if both redraw them, the second to land keeps one builder and regenerates the two PNGs. The
  diffs are otherwise in different functions; shared helpers and colours are not touched here.
- **The tower and the two station pieces stay in the old look** after this ticket (see Context); the summary
  should say so, so that #428 covers `osaka-tsutenkaku_0_0` and not only `generate_tsutenkaku.py`.
- **A mixed row until #426**: the gyoza izakaya and dragon ramen keep ink outlines and lit windows beside the
  redrawn fronts.
- **Hue**: the sheets have no saturated vermilion, yellow, lime or cyan, so Shinsekai gets quieter: brick
  reds, dim gold, mint, violet. The paving's rose turns from salmon to the pack's dusty pink. That is the
  look; say in the summary if the street loses too much of its loudness, rather than adding off-sheet colours.
- **Text is set by FreeType through `hl.text`**, new to this tool; the tools `check_generators.py` already
  runs use it, with the repository's font and the pinned Pillow.
- **Unverified numbers**: no prototype was built for this design. The ground code and the colour ramps were
  checked against the sheets and for periodicity by reading; the "about" coordinates, the test thresholds
  (500 px, 8%) and the colour caps are estimates from the Fukuoka redraws. If a threshold proves wrong for a
  good picture, set it from the picture and say so; do not bend the picture to it.
