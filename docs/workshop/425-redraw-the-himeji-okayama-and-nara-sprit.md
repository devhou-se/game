# Design: the Himeji, Okayama and Nara sprites redrawn in the house look (#425, part 1 of #296)

## Context

`gamev2/tools/generate_kansai_art.py` draws Himeji, Okayama, Nara and the district fingerposts in the old
look: front elevations with flat tile fields, Pillow polygons / ellipses / slanted lines, colours that are in
no GuttyKreum sheet, ground shadows of `3a5f66` at alpha 150. They stand beside house-look art (Sendai's
wall and trees, the pack's shrine, Lake Biwa's keep in the same city).

**The tool draws 25 sprites, not 7.** "7" was its count when #296 was filed (`55d5e95d`); Okayama, Nara and
the Koko-en walls were added since. The ticket's title and text name all of it, so all 25 keys are in scope.
Measured on this branch (opaque pixels against the 516 sheet colours):

- 22 sprites are off the sheets (15% to 95% of their pixels); 4 have one colour on about half or more
  (`okayama-bridge` 60%, `himeji-bridge` 53%, `himeji-wall` 47%, the Koko-en `-v` pieces 45%).
- 3 already use sheet colours only and an ink silhouette: `okayama-bank-rock` (the pond rim's own stones),
  `okayama-mound`, `nara-deer-bow` (the pack deer's colours; only its alpha-150 shadow is off).
- The silhouette ink is already `0a1627` everywhere. Nothing is lit yellow today.

Outcome: the same 25 keys, sizes, anchors, `depthBias` and `lookUp` entries, redrawn by the recipe in
`gamev2/docs/generators-and-checks.md` ("House look: GuttyKreum"). `config.json`, `tiled/`, `devhouse.world`
and the prefabs do not change; `assets/map` is rebuilt because three towns' pictures change.

Before pictures are in `/work/media`: `425-before-{himeji,okayama,nara}.png` (room renders),
`425-before-sprites-*.png` (contact sheets), `425-examples-{castles,props}.png` (the worked examples to
match: Kanazawa's castle pieces, Hikone, Teramachi's gate and hall, the yatai, the pier, the pack's torii).

## Approach

Rewrite the builders of `generate_kansai_art.py` in place. `SPRITES`, `FLAT`, `LOOK_UP` and `main()` stay
exactly as they are (same keys, order, scale 2, canvas sizes, unrounded anchors), so a run leaves
`config.json` byte-identical. Not prototyped: the coordinates below that are not under "must hold" are
starting points; the builder is finished when it passes the test and looks right on a contact sheet beside
the examples and in the room render.

### Rules for every builder

- Half size (32px a cell) on `generate_hokkaido.canvas(cw, ch)`, doubled by `main()`. Rectangles
  (`hl.fill` / `ka.rect` / `d.rectangle`), pixel access and whole-number stepping only: no `.polygon`,
  `.ellipse`, `.arc`, `.pieslice`, `.chord`, `.line`, no `ImageChops` / `ImageFilter` (the one exception is
  `pebble` / `bank_rock`, left untouched). Curves are hand-set row tables, `hl.pixmap`, or Sendai's
  `oval` / `disc` / `cast`.
- Sheet colours only. At most 24 colours (16 for the sprites one cell wide), no colour on more than half the
  opaque pixels, `f3d890` under 3%, no `000000`. Silhouette by `hl.outline(im)` (`0a1627`), last.
- Light from the upper left: west faces and falls lit, east ones shaded; under every eave, lintel or cap a
  shadow row on what is below (`ka.plaster` does it for plaster). No face is one flat colour: courses,
  scanlines, or `hi` edge + `lo` part.
- Nothing has glazing here (castle and temple openings are barred, not glass): an opening is `2c2d51` with a
  `2a3151` head row behind plaster or timber bars (`ka.musha`), never lit. Gold (shachi, shibi, gable bosses,
  nail heads, name boards, the altar glint) is the dim `c6a663` / `a7843b`, `f3d890` for single points only.
- A standing prop's ground shadow is `generate_sendai_art.ground_shade` (`2a3151` at alpha 90), drawn before
  the outline; no other translucent pixel.

### Helpers to reuse (no new shared module)

- `house_look as hl`: `fill`, `outline`, `shade`, `scanlines`, `bevel`, `pixmap`, `stamp`, `tone`, `material`.
- `generate_kanazawa_art as ka` (Osaka's, Sendai's and Fukuoka's town tools import it too; no cycle):
  `lead_hip(im, x0, x1, top, eave, run, side_rows, caps, pal)` (a hipped roof seen from above: ridge bar,
  front fall, lit west and shaded east hip ends, 3-row eave lip), `lead_band`, `plaster`, `musha`,
  `sill_beam`, `iron_post`, `rect`, and its castle tones (`C_PL*`, `C_DARK*`, `C_TB*`, `C_IRON*`, `C_SOFFIT`,
  `C_GILT*`). `castle_gate`, `castle_turret` and `temple_hall` there are the models for a gatehouse, a tiered
  tower (a skirt roof is `lead_hip(..., side_rows≈4, caps=False)`; a gable in a front fall is stepped rows of
  plaster between a lit west verge and a shaded east one) and a hall.
- `generate_sendai_art`: `roof_tile`, `speck`, `foliage` + `LEAF`, `ground_shade`, `coping` / `plaster` /
  `footing` (the earthen wall's courses, as now), `oval`, `disc`, `cast`, `modelled` (lights a one-colour
  casting: `masamune` is the model for a bronze), and its `H_*` / `ROOF_*` tones.
- New in this file only: `stonework(im, x0, y0, x1, y1, seed)` — fitted grey stone modelled on
  `ka.stonework` (courses of 8 rows, period 32 in x so runs tile, each stone lit along its top, joints below
  and east) in greys only (`bcc7cc a4b0b5 d1e2eb`, hi `fafcfd`, lo `949bb2`, joint `848295`, dark `646e86`;
  no pink block: that is Kanazawa's Tomuro stone), and `batter(im, ...)`, which clears the two wedges of a
  battered base and lights its west arris / shades its east one (as `ka.castle_turret` does inline).

### Three roofs, so the three towns stay apart

In `ka.LEAD_PAL`'s order `(tile, lit fall, shaded fall, ridge, ridge_hi, eave, eave_dk)`; a fall is
`roof_tile`'s `(course line, joint, lit lip, shade, base)`.

| name | for | tones |
|---|---|---|
| `HIMEJI` | grey tiles, every joint white plaster | `575f79 dae2e4 a4b0b5 646e86 848295` / `646e86 fafcfd bcc7cc 848295 949bb2` / `47485d a4b0b5 848295 575f79 646e86`; ridge `848295`, `dae2e4`; eave `575f79`, `47485d` |
| `CROW` | Okayama: the pack's dark kawara | Sendai's `ROOF_TILE` / `ROOF_LIT` / `H_ROOF_SH`; `H_RIDGE`, `H_RIDGE_HI`; eave `2e4040`, `0a1627` |
| `NARA` | Todaiji: dark grey-green | `2e4040 395050 668382 4a6262 506b6b` / `395050 4a6262 7f9488 506b6b 5b7975` / `21272d 2e4040 506b6b 395050 4a6262`; ridge `506b6b`, `7f9488`; eave `395050`, `21272d` |

Other materials (all checked against the sheets): white plaster `fafcfd e4cecc be9e8c`; castle timber
`71412a aa775f 5a3827 3f210f`; pale timber `aa775f bb8971 86624f 71412a`; black boards `2a2636 47485d 191c2a`;
vermilion `8a3a22 aa4d31 d16b56 e78d7b`; bronze `395050 506b6b 6c8e7f 2e4040`; steel: `hl` ramp `steel`; Bizen
ware `904a37 aa4d31 ce6a42 5a3827`; crackers `a7843b c6aa71 e3c587`; indigo cloth `172459 314b8e 425faa` with
`e4cecc be9e8c` stripes; moss `83af6f 678e57 506b6b`; the deer's existing `DEER*` tones. Tune within sheet colours.

### The sprites

"Must hold" boxes are half-size pixels, inclusive, and are pinned by the test.

| key (size in cells) | drawn as | must hold |
|---|---|---|
| `himeji-keep` 10x8 | Same composition (stone terrace, west small keep cx 36 with its corridor, main keep cx 178, corridor off east). Each tier: `ka.plaster` + `ka.musha` windows, then its roof as a `HIMEJI` skirt (`lead_hip`, `caps=False`); the top roofs hipped with ridge bar, end caps and dim-gold shachi. Triangular gables (the pair, the great one) and the two cusped ones (a row table) stepped into the front falls. Bases: `stonework` + `batter`. Corridor roofs: `lead_band`. | all art inside the canvas; nothing lit |
| `himeji-turret` 3x4 | Two tiers the same way, one gable, loopholes, battered base. | |
| `himeji-gate` 6x4 | After `ka.castle_gate`: stone piers flush to the sides, white storey with a row of `musha`, `HIMEJI` hipped roof seen from above, lintel with iron nail heads, iron-bound posts, leaves folded back. Its top two rows are level with the wall run either side: keep roof / storey / stone at about the wall's coping / plaster / footing heights, as now. | x 76..115, y 66..127 clear (the gateway, columns 2-3) |
| `himeji-wall` 1x2 | Full bleed side to side. `lead_band` coping in `HIMEJI` (rows 1..15), plaster with the coping's shadow and the two loopholes (oblong, stepped triangle) in `C_DARK`, `stonework` footing, ink rows 0 and 63 only. Everything periodic in 32. | columns 0 and 31 opaque and not ink for y 1..62 |
| `himeji-kokoen-gate` 4x3 | After Sendai's `gate`: wings of `coping` / `plaster` / `footing` at x 0..27 and 100..127 (rows 44, 58..87, 88..95, as now), pale cypress posts on stones, lintel, tie beam, the name board (dark board, three dim-gold characters), a `HIMEJI` hipped roof seen from above with ridge-end tiles. | x 36..91, y 52..95 clear; on columns 0..20 and 107..127, rows 44..57 and 88..95 equal `sendai-earthen-wall`'s pixel (x % 32, y - 32) |
| `himeji-kokoen-wall-v`, `-top` 1x1, `-end` 1x2 | The earthen wall's coping from above, x 8..23: west fall `roof_tile(y, 23 - x, ROOF_LIT)`-style, east fall in `H_ROOF_SH`, a 2px ridge `H_RIDGE_HI` / `H_RIDGE` (after `ka._lead_v_coping`, in the dark tile of `coping`). `top` closes the north end with a lit row; `end` keeps `coping` / `plaster` / `footing` at rows 12, 26..55, 56..63. | `v`: rows 0 and 31 opaque on x 8..23; `top` rows 8..31 equal `v`'s; `end` rows 0..7 equal `v`'s |
| `himeji-bridge` 2x4, flat | Timber deck in plan (as `matsushima-pier`): planks as scanlines of two pale-timber tones with a joint row each 5, a few knots; rails `7f513b` / `594b45` with a lit west edge; a capped post every cell, bronze cap with a dim-gold boss. | x 3..60, y 2..125 opaque |
| `kansai-`, `okayama-`, `nara-fingerpost` 1x2 | One builder, as now. Castle-timber post with cap on a stone foot; two pale-timber boards, the upper pointing west, the lower east, ends stepped to a point, `e4cecc` ticks for the name, a nail. (Not Biwa's cream-and-gold post.) | the three PNGs have the same pixels |
| `okayama-keep` 8x7 | Four tiers, cx 128: each storey a white plaster band holding the windows over lapped black boards (scanlines of `2a2636` with a `47485d` lip every 4th row, east end `191c2a`); `CROW` skirts, hipped top roof with dim-gold shachi; the great gable, the two dormers and the cusped gable with black-board faces; gold bosses and corner tile ends as single points; iron-bound door; low `stonework` base, slightly battered. | |
| `okayama-bridge` 2x4, flat | Steel deck in plan: plates alternating `a4b0b5` / `bcc7cc` with a joint each 16 rows, stud rows, a spine; riveted girders `575f79` / `47485d` with a lit edge, a post every cell. | x 3..60, y 2..125 opaque; no colour over half |
| `okayama-bank-rock` 2x2, flat | **Unchanged** (`pebble`, `bank_rock`, `PEBBLE` stay as they are): it is the pond rim's own stone and already passes. | pixel sha1 as today |
| `okayama-crane` 1x2 | Hand-set (`hl.pixmap` or row tables): white body `fafcfd` with `dae2e4` / `a4b0b5` belly, black bustle and neck (`2a2636`, `47485d` lit), red crown, dim-gold bill, grey legs with a knee, `ground_shade`. | |
| `okayama-mound` 5x4 | Keep the turf bell, tufts, rocks and steps (already sheet colours). Replace the eleven flat azalea domes with small `foliage` clumps in `LEAF` (ragged, pale green to purple) on a one-row dark foot. | |
| `okayama-momotaro` 2x3 | After `masamune`: cut-stone plinth in running bond with cap, foot and bronze plaque; the figure, pheasant, dog and monkey cast in one bronze tone with `oval` / `cast` / rows, then `modelled`, then the few detail points. | |
| `okayama-bizen-stall` 3x3 | An open stall under its awning, the awning as its roof: indigo cloth with cream stripes, lit along the ridge pole, a darker hem row and scalloped edge (stepped), shadow under it on the back boards; two shelves and the counter of pale timber; pots as four small pixmaps (jar, flask, bowl, cup) in the Bizen tones; price board; `ground_shade`. | |
| `nara-daibutsuden` 12x8 | Platform and steps in stone (`a4b0b5 dae2e4 848295`); eleven bays of `ka.plaster` between castle-timber posts (windows: barred `C_DARK`; three middle doors dark with a dim-gold point); bracket row under the eave in shade; lower roof a `NARA` skirt with the cusped gable (row table, plaster face, barred window) over the doors; short upper storey; upper roof `NARA`, hipped, ridge bar, the two shibi in dim gold (stepped rows curling outwards). | all art inside the canvas |
| `nara-nandaimon` 6x4 | Two `NARA` roofs seen from above (upper hipped with ridge, lower a skirt) over bare castle timber: bracket band, posts on stone feet, a dark bay each side with a guardian as a darker silhouette and two dim-gold points, the low rail. | x 72..119, y 66..127 clear |
| `nara-kasuga-torii` 4x4 | Vermilion posts (lit west edge 2px, shaded east 3px) on black feet (`2a2636` / `47485d`), tie beam through both, strut, top lintel under a black cap with stepped upswept ends. Its own drawing, not the pack's `torii-red` (`check_distinct`). | x 32..95, y 32..127 clear |
| `nara-deer-bow` 1x1 | Same deer in the same `DEER*` colours, set by hand (pixmap); shadow by `ground_shade`. | |
| `nara-senbei-stall` 2x2 | Handcart of pale timber on dark wheels, stacks of crackers with a white paper band, a red parasol drawn by rows (lit west third, shaded east third, ribs by whole-number stepping, a dark rim row), `ground_shade`. | |
| `nara-stone-lantern` 1x2 | Tall granite lantern: foot, shaft with two collars, platform, six-sided box with a dark unlit opening, cap as stepped rows with lit west slope, jewel; moss patches in the three moss tones. | |

Work order: the seven buildings (keep, turret, gate, Koko-en gate, Okayama keep, hall, Nandaimon), then walls,
bridges and torii, then the props. Every sprite must pass the test; if a prop cannot be modelled further in
the run, it stays at that bar and the summary names it as still reading flat (the ticket asks for that list).

## Changes

- `gamev2/tools/generate_kansai_art.py`: builders rewritten as above; imports become `generate_hokkaido`
  (`canvas`, `rgb`), `generate_sendai_art`, `generate_kanazawa_art as ka`, `house_look as hl` (nothing from
  `generate_hokuriku_art`); old helpers (`castle_roof`, `eave`, `ridge`, `white_wall`, `lattice_windows`,
  `chidori`, `karahafu`, `stone_base`, `storeys`, `pot`, `shibi`, `timber_bay`, the old colour constants) go or
  are rewritten; docstring updated (house look, #425). `main()`, `SPRITES`, `FLAT`, `LOOK_UP`, `pebble`,
  `bank_rock` untouched.
- `gamev2/tools/generate_kanazawa_art.py`: `lead_band(..., ridge=3, pal=None)` takes another roof's tones the
  way `lead_hip` does. Kanazawa's own output must not change.
- `gamev2/tools/generate_hokuriku_art.py`: delete `masonry` and `PLASTER`, `PLASTER_LO`, `BOARD`, `BOARD_LO`,
  `SOOT`, `SOOT_HI`, `SOOT_LO` (kept only "until that tool is redrawn"; `BENGARA`, `INDIGO`, `INDIGO_HI` stay
  for `T_NOREN`), any import only they used, and fix the comment. `gamev2/tools/tests/hokuriku-art.test.js`:
  drop the `masonry` carve-out, `.line(` joins the banned calls.
- `gamev2/assets/sprites/{himeji,okayama,nara}-*_0_0.png`, `kansai-fingerpost_0_0.png`: regenerated
  (`nara-deer-doe` / `-stag` are `extract_street.py`'s and do not change; nor does `okayama-bank-rock`).
- `gamev2/assets/map/world-map.png` (and `.json` only if it changes): `python3 tools/make_worldmap.py --pil`.
- `gamev2/tools/tests/kansai-art.test.js`: new (below).
- Docs: `gamev2/docs/generators-and-checks.md`, a paragraph under "House look" (what is drawn how, the three
  roofs, the pinned boxes, the test file, bank-rock left as the pack's stone);
  `gamev2/docs/landmarks-and-towns.md` rows for Himeji, Okayama and Nara ("shaded pixel art" becomes "in the
  house look").

## Data and interfaces

None. No key, size, anchor, `depthBias`, `lookUp`, prefab, palette, map or `devhouse.world` change:
`git diff --stat` must show nothing under `config.json`, `tiled/` or `devhouse.world`.

## Tests

New `gamev2/tools/tests/kansai-art.test.js`, modelled on `sendai-landmark-art.test.js` (its `sheets()`,
`load`, `hex` helpers), over the 25 keys the tool writes (a table of key -> cells from the tool's docstring):

1. Size is cells x 64; `spriteMetadata[key]` is `{frameCount: 1, anchorX: 32 / w, anchorY: 32 / h}` plus
   `depthBias: -200` on the three flat keys; every 2x2 block is one colour; alpha is 0 or 255, or 90 on
   `2a3151` for the crane, the bowing deer and the two stalls only.
2. Sheet colours only; at most 24 colours, 16 for the one-cell-wide keys; no colour over half; none of
   `f6dc8c f2c66a f9c22e 000000`; `f3d890` under 3%.
3. Every opaque pixel beside an in-bounds clear pixel is `0a1627`.
4. The "must hold" column: the four clear gateways; the wall's and the `-v` pieces' edges and equal rows; the
   Koko-en gate's wings against `sendai-earthen-wall`; the two decks opaque; the three fingerposts equal;
   `okayama-bank-rock`'s pixel sha1 `5dfa62113198d93de511455a3ad64b2e2591c1a6` (as `hokuriku-art.test.js`
   pins the chaya).
5. Source: outside `pebble`, the tool has none of `.polygon(`, `.ellipse(`, `.arc(`, `.pieslice(`, `.chord(`,
   `.line(`, `.rounded_rectangle(`, and no `generate_hokuriku_art` import.

Implementation runs, from `gamev2/` (Pillow 11.3.0 is in the image):

- `python3 tools/generate_kansai_art.py --preview /tmp/kansai.png` twice: the same 25 `key: WxH` lines as
  before, the second run leaves the PNGs byte-identical (`sha1sum` before and after) and `config.json` has no diff.
- `python3 tools/house_look.py --sheet OUT.png --scale 2 <pngs>` beside the example sprites, while drawing.
- `python3 tools/make_worldmap.py --pil`, then `node tools/play.js render Himeji|Okayama|Nara
  /work/media/425-after-<room>.png`; look at them against the `425-before-*` ones.
- While working: `node tools/test_game.js kansai-art hokuriku-art kanazawa-art sendai-landmark`. Once before
  committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
  `python3 tools/check_generators.py` (no DRIFT: Kansai's and Kanazawa's tools and the world map),
  `python3 tools/sync_cities.py --check`.
- `node tools/browser/regress.js`; and in the browser (`tools/browser/README.md`) walk Himeji, Okayama and
  Nara at desktop and a phone size, by day and with `?tod=night`: through the three gateways and under the
  torii, over both bridges, along the wall run and the Koko-en walls (no seams), looking up at the two keeps
  and the hall. Screenshots to `/work/media`.
- Commit as `gamev2: ... (#296)` (the ticket says so). The summary names the sprites that still read flat,
  says the world map was rebuilt, and that no room's map data changed.

## Risks and open questions

- **Scope is 25 sprites on a ticket sized M for "7".** If the run cannot finish all to the same polish, the
  order above puts the buildings first and the test bar keeps the rest on the palette; the summary says which
  are only at that bar.
- **24 colours on the two keeps and the hall** is tight (roof 8 or 9, plaster 3, stone or boards 4 or 5,
  timber, gold, ink). Share greys between roof and stone first. If one of those three cannot read without
  more, give that key its own bound (32 at most) in the test with a comment, and say so
  (`house-look.test.js` allows Sapporo's large sprites 40).
- **Not prototyped**: `lead_hip`'s skirts on five narrowing tiers and the cusped gables need looking at; the
  fallback for a gable is the stepped triangle `ka.castle_turret` draws.
- **Coupling**: Kansai's PNGs now depend on `generate_kanazawa_art`'s castle helpers as well as Sendai's wall
  courses. A later change to either shows as `DRIFT generate_kansai_art.py`; the fix is to re-run it and the
  world map.
- **`assets/map/world-map.png` conflicts** with the sibling tickets (#426, #427, #428 redraw Osaka, the same
  stitched city). Whoever merges second re-runs `make_worldmap.py --pil`.
- Sprites keep their sizes, so occlusion, colliders and look-up are untouched; none of these sprites has a
  night glow, and none gains one.
