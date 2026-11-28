# 345: Matsushima bay pieces (Godaido, the red bridge and its head, cruise booth, oyster shack, bay lamp) in the house look

Part 3 of 3 of #339, under #288. All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are
the tool's half-size pixels (32 a cell), y from the top. Written against `origin/master` at `d2b6beff` (the
ticket branch is behind it; Workshop merges master in before implementation).

## Context

`tools/generate_sendai_town_art.py` draws six Matsushima bay sprites in the old look (a tan islet, a
front-elevation pyramid roof, lit yellow windows, a tin roof drawn as a front, colours no GuttyKreum sheet
has). This ticket redraws them in place in the house look ("House look: GuttyKreum" in
`docs/generators-and-checks.md`):

| Key (`assets/sprites/<key>.png`) | Cells | Builder | Now: colours / half-clear pixels |
|---|---|---|---|
| `sendai-godaido_0_0` | 4x4 | `godaido` | 36 / 0 |
| `sendai-red-bridge_0_0` | 2x1, flat | `red_bridge` | 15 / 0 |
| `sendai-red-bridge-head_0_0` | 1x1, flat | `red_bridge_head` | 19 / 0 |
| `sendai-cruise-booth_0_0` | 3x3 | `cruise_booth` | 21 / 0 |
| `sendai-oyster-shack_0_0` | 4x3 | `oyster_shack` | 50 / 0 |
| `sendai-bay-lamp-post_0_0` | 1x2 | `bay_lamp` | 18 / 35 |

Keys, sizes, anchors, `door`, `solid`, `walk_through`, layer, halo and glow data stay. The other pieces of the
file belong to #333, #336, #342, #343 and #344.

Found while designing:

- **No room shows these sprites.** The six keys are not in `config.json`, `tiled/` or `src/`, so no room
  render, world map or in-game `?tod=night` view can show them. "The bay rendered before and after, by day
  and at night" is the tool's own `--scenes` picture, `sendai_art_bay.png` and its `_night.png`.
- **The helpers are already imported on master** (#343): `foliage`, `roof_tile`, `ground_shade`, `speck`,
  `pane as dark_pane` from `generate_sendai_art`, `house_look as hl`, and the tool's own `bough` and
  `on_shade`. No import changes.
- **`TILE_P` is defined in the bay section but is still used by `sasakama_shop`** (#336's piece): it stays.
  The section's other old names (`HALL*`, `SHACK*`, `TIN*`, `RUST`, `small_pine`, `boat_icon`) are used
  nowhere else and go.
- **`bay_lamp` is not in the bay section**: it is in the lamps section, after `andon_lamp` (#333's, not
  touched).
- **The tool is not in `check_generators.ART_TOOLS`, and a run rewrites about 102 PNGs** with the same pixels
  in another encoding (open tickets #393, #394, #399). Only the six may be committed.
- **The other islets are #329's** (in implementation): its design turns them from tan to grey-white rock and
  says Godaido may follow. Godaido's rock here is the same recipe on the same greys, kept local (`mb_crag`),
  so this ticket does not wait for #329.

## Approach

Replace the body of the bay section and `bay_lamp` with the prototyped code in the appendix. It was run on
master at `d2b6beff` and passes every rule in the Tests section; `/work/media/345-*.png` are its pictures
(before and after, day and night, and the six sprites).

- Everything new is prefixed `MB_` (palette) or `mb_` (helpers), clear of the siblings' `D_*`, `DY_*`,
  `yard_*`. Every colour was checked against the sheets in `art-source/GuttyKreum`.
- Rectangles, pixel access and whole numbers only; `speck` for noise; `hl.text` for lettering; `hl.outline`
  last. Godaido's foam (`8ec2fa`) is laid after the outline, as the islets' is. The lamp ends in `on_shade`
  (the only half-clear pixels of the six: `2a3151` at alpha 90).
- Each piece keeps where its lit things are, so the unchanged glow spots still sit on them: the booth's
  hatch and CRUISE board, the shack's counter, coals and door.

| Sprite | Picture | Colours |
|---|---|---|
| Godaido | Grey-white rock in upright facets, darker to the east and the water, a sea cave, scrub and three bent pines; a cut-stone terrace; a weathered timber hall with lattice doors, barred windows and a veranda rail, its east bay in shade; a pyramid roof seen from above in the pack's tile (`roof_tile`): the south fall plain, the west and north falls lit, the east fall shaded, hips to a gilt jewel, tile ends along the eave; the quay, two jewelled newels and the steps at the west of the bottom row, level with the bridge deck | 24 |
| Red bridge | Boards laid across the walk in the boardwalk's timber (8 wide, nailed, a dark gap between), a shaded edge beam; a vermilion rail north and south (lit top beam, balusters, shaded lower beam) with black-capped posts every half cell. Drawn to both ends, so it tiles. Flat by design; the deck is what reads as walkable | 12 |
| Bridge head | The same, with a stone sill and two stout jewelled newels at the west end | 15 |
| Cruise booth | A blue ribbed roof seen from above, hipped at both ends (west end lit, east in shade), a steel ridge; the CRUISE board standing on it (`hl.text`); white clapboard with a shaded east strip and a blue wave band; a hatch of dark glass with its glare, a dim gold lamp row, the clerk; a timetable; a life ring; a step | 20 |
| Oyster shack | A corrugated tin roof seen from above with sparse rust, one newer steel sheet, a ridge cap, a stovepipe and stepped smoke; the カキ board and ヤキ tab (`hl.text`), three glass floats; grey weathered boards, the east bay in shade; the open counter dark (`2a2636`) under three dim gold lamps, the cook, oysters on a mesh over coals; crates; a door of two timber leaves with dark glass under a blue noren | 24 |
| Bay lamp | A tarred pile lit on its west side, a rope whipping, an iron bracket, a ship's lantern in `c6a663` with a 6-pixel `f3d890` flame, a glass float, its shade on the ground | 13 |

## Changes

### `tools/generate_sendai_town_art.py`

1. **Bay section** (banner `# Matsushima bay, the land side`): replace everything after the banner, up to
   the banner `# Sendai's own street lamps ...`, with appendix A.1. Its first line is the kept `TILE_P`.
2. **Lamps section**: replace `def bay_lamp():` (to the two blank lines before the banner
   `# More of Sendai's own fronts ...`) with appendix A.2. Leave `andon_lamp` alone.
3. **`PIECES`**: in the six rows change only the description strings, to:
   - godaido: `"Godaido hall on its islet: the bay's grey-white rock in upright facets, scrub, pines and a sea cave; a weathered timber hall with a railed veranda under a pyramid roof of dark tile seen from above and a gilt jewel, on a low cut-stone terrace. Stands in the WATER. At the west edge of its bottom row a cut-stone quay level with the bridge deck, two tall vermilion newel posts with black caps, and stone steps up the rock to the terrace: sendai-red-bridge arrives there. Scenery: the islet is solid."`
   - red-bridge: `"Godaido's vermilion bridge, flat and walked on, tiling east-west over water: boards laid across in the boardwalk's timber between two vermilion rails with black-capped posts."`
   - red-bridge-head: `"The bridge's first cell, at the boardwalk (its west end): the same boards and rails between two stout newel posts with black caps and gilt jewels, on a stone sill."`
   - cruise-booth: `"The bay cruise ticket booth: white boards with a blue wave band, a blue ribbed hipped roof seen from above and a CRUISE board, a hatch of dark glass with a clerk in a cap under a dim lamp, a timetable with a boat on it, a life ring. A booth: talk at the window from the south, no door."`
   - oyster-shack: `"A grilled-oyster shack: grey weathered boards under a patched tin roof seen from above, a board reading kaki (oyster) in kana and a tab reading yaki (grilled), glass floats; an open counter in the dark under three dim lamps, a cook, oysters steaming over charcoal and plates of opened ones; crates of shells; a door of dark glass under a blue noren (east cell)."`
   - bay-lamp-post: as it is, with `a ship's copper lantern` now `a ship's lantern in dim gold`.
4. **Do not change**: the keys, builders' names, sizes, the `dict(...)` of each row, `halo`, `glow_spots`,
   `manifest`, the scenes, the module docstring and the manifest's notes (both are still true), the imports,
   any name outside the two places above (`PLANK` and the like stay even if now unused).

### `assets/sprites/`

The six PNGs above, rewritten by the tool. Nothing else: after running the tool, `git checkout --` every
other PNG it rewrote (none, if #393/#394/#399 has landed and the tool no longer re-encodes).

### `tools/tests/sendai-bay-art.test.js` (new)

The tests below. Copy the helpers (`hex`, `load`, `counts`, `sheets`, the Python-snippet runner) from
`tools/tests/sendai-town-art.test.js` (test files do not share helpers). Its own file, so it does not collide
with the siblings' tests.

### `docs/generators-and-checks.md`

After the paragraph on Sendai's downtown pieces (#343) in "House look: GuttyKreum", add:

> The six Matsushima bay pieces of the same tool (Godaido, the red bridge and its head, the cruise booth, the
> oyster shack and the bay lamp; #345) are drawn the same way: Godaido's roof is the pack's tile seen from
> above on the bay's grey-white rock, the booth's and the shack's roofs are sheet metal seen from above, the
> bridge is flat, and the lamp is the pack's dim `c6a663`. They are held to it by
> `tools/tests/sendai-bay-art.test.js`.

## Data and interfaces

None. No config, map, palette, manifest shape or key changes; six PNGs change pixels and six description
strings change in the tool's `--manifest` output (which is not committed).

## Tests

`tools/tests/sendai-bay-art.test.js`; names start `sendai bay art:` and end `(#345)`. Over the six keys:

1. **Sizes**: each is cells x 64 and every pixel a 2x2 block. Alpha is 0 or 255, except `2a3151` at alpha 90,
   which only the lamp may have.
2. **Colours** (opaque pixels): only sheet colours; at most 24 for Godaido, the booth and the shack, 16 for
   the bridge, the head and the lamp; none on more than half; none of `f6dc8c`, `f2c66a`, `f9c22e`, `2b373c`,
   `000000`, `ffffff`; `f3d890` under 3%.
3. **Silhouette**: every opaque pixel with a clear 4-neighbour inside the canvas is `0a1627`, except
   Godaido's foam `8ec2fa`. The bridge and the head are opaque at x = 0 and x = width - 1 on row 32 of the
   PNG (they are drawn to both ends, so they tile).
4. **Glass, gold, tile**: the booth has at least 1500 pixels of `2c2d51` and the shack at least 500, and each
   has `4b6396`, `2a3151` and `c6a663`; the lamp has at least 100 pixels of `c6a663`; Godaido has the tile's
   `172459`, `434857`, `395050` and `2e4040`.
5. **Rectangles, pixels and whole numbers only**: the source of `godaido`, `red_bridge`, `red_bridge_head`,
   `cruise_booth`, `oyster`, `oyster_shack`, `bay_lamp`, `mb_crag`, `mb_surf`, `mb_pine`, `mb_ashlar`,
   `mb_post`, `mb_rail`, `mb_deck`, `mb_span`, `mb_disc`, `mb_float`, `mb_step` (each cut as
   `sendai-town-art.test.js` cuts a builder) has none of `.polygon(`, `.ellipse(`, `.arc(`, `.pieslice(`,
   `.chord(`, `.line(`, `blob(`, `puff(`, `grounded(`, `round(`, `math.`, and no `roof(` call.
6. **Placement data is what it was**: a Python snippet (skips without Pillow) imports the tool and prints,
   for each of the six rows of `PIECES`, `size`, `m.get('door')`, `m.get('solid')`, `m.get('walk')`,
   `m.get('layer')`, `halo(key)` and `glow_spots(m)`. Pinned (absent is `null`, no glow is `[]`):
   - Godaido: `[4, 4]`; solid every cell of rows 2 and 3.
   - bridge: `[2, 1]`; walk `[[0, 0], [1, 0]]`; layer `flat`. Head: `[1, 1]`; walk `[[0, 0]]`; layer `flat`.
   - booth: `[3, 3]`; solid every cell of rows 1 and 2; glow `{x: 1.0, y: 1.8, r: 1.0, color: 0xf6dc8c, a: 0.5}`,
     `{x: 1.5, y: 0.3, r: 1.2, color: 0xbfd4ff, a: 0.3}`.
   - shack: `[4, 3]`; door `[[3, 2]]`; solid every cell of rows 1 and 2; glow
     `{x: 1.5, y: 1.9, r: 1.2, color: 0xf6dc8c, a: 0.5}`, `{x: 0.9, y: 2.25, r: 0.8, color: 0xf0903a, a: 0.6}`,
     `{x: 3.3, y: 2.0, r: 0.5, color: 0xf6dc8c, a: 0.5}`.
   - lamp: `[1, 2]`; solid `[[0, 1]]`; halo true. Halo is false for the other five.

"The tool draws what is committed" is already `sendai-town-art.test.js`'s last test, over all 102 PNGs: it
fails until the six new PNGs are committed with the tool. These six tests were written and run against the
prototype and pass.

The implementer, in order:

```bash
mkdir -p /tmp/345/before
python3 tools/generate_sendai_town_art.py --scenes /tmp/345/before --manifest /tmp/345/before/manifest.json
git checkout -- assets/sprites                        # before any edit: the "before" pictures
# ... edit the tool ...
python3 tools/generate_sendai_town_art.py --scenes /tmp/345/after --manifest /tmp/345/after/manifest.json
git status --short assets/sprites                     # then git checkout -- every PNG that is not one of the six
python3 tools/house_look.py --sheet /tmp/345/contact.png --scale 2 \
    assets/sprites/sendai-{godaido,red-bridge,red-bridge-head,cruise-booth,oyster-shack,bay-lamp-post}_0_0.png \
    assets/sprites/sendai-{gyutan,zunda,izakaya}_0_0.png
node tools/test_game.js && python3 tools/test_blog_to_npc.py && node tools/play.js check \
    && python3 tools/check_generators.py && python3 tools/sync_cities.py --check
```

- **Transcription check**: the SHA-256 of each doubled sprite's RGBA bytes
  (`hashlib.sha256(Image.open(p).convert('RGBA').tobytes())`) begins `3c2c9e6a2b5b6c19` (Godaido), `372ede905d53e15c` (bridge), `784127c4a61422b7` (head), `ddfb3845b505458e` (booth), `368f5bfb03862087` (shack), `e7145c34fe839ee1` (lamp) at master `d2b6beff`. A
  difference is a slip in copying the appendix, or `roof_tile` / `foliage` / `pane` / `ground_shade` /
  `bough` / `on_shade` / `hl.text` changed upstream: then judge the picture and the tests, not the hash.
- The two manifests differ only in the six descriptions. `sendai_art_station.png`, `_downtown.png`,
  `_samurai.png`, `_distillery.png` and their nights are pixel-equal before and after (compare `tobytes()`,
  not `ImageChops.difference(...).getbbox()`, which looks only at alpha on RGBA).
- **Look at** `/tmp/345/after/sendai_art_bay.png` and `_bay_night.png` beside the "before" ones (at night the
  five glow spots sit on the hatch, the CRUISE board, the counter, the coals and the door, the three lamps
  have their halo, and no window is a lit yellow), and at the contact sheet beside the done models. Save
  before/after images to `/work/media/` and name in the summary any sprite that still reads flat. In the
  prototype the bridge pieces are flat on purpose; of the rest the weakest are Godaido's roof (dark, its four
  falls told apart mostly by the hips) and the booth's white wall.
- `git status` shows only the tool, the six PNGs, the new test file and the doc. `check_generators.py`
  reports no drift and the world map is not rebuilt (nothing placed changed).
- The browser regression (`tools/browser/regress.js`) cannot show these sprites, since no room places them:
  run it as the house rule asks and say so.
- Commit as `gamev2: ... (#345)`; rooms touched: none.

## Risks and open questions

- **Same file as #333, #336, #342, #343, #344.** Touch only the two places and the six descriptions, and
  merge or rebase before committing. If a sibling has dropped a name the appendix uses (`bough`, `on_shade`,
  `dark_pane`, `canvas`), import or keep it rather than rewriting the builders.
- **Godaido and the shack are at the 24-colour limit.** Any added detail must reuse a colour already there.
- **Godaido is grey before the other islets are**, until #329 lands; the bay scene shows grey Godaido beside
  tan islets in between. `mb_crag` repeats #329's `crag` recipe on six tones (no `ffffff`, to hold the
  colour limit); do not swap it for #329's helper here.
- **Taste calls in the prototype**, each a constant or a few lines: the bridge deck is opaque boards (the old
  one let the sea show through its gaps); the rail's gaps are slate `47485d`, not clear; the booth's roof is
  ribbed sheet, not tile; the shack's middle float is ember red; the lamp's lantern is a flat dim gold with a
  small flame, since the halo does the lighting.
- **Night is only previewed by the tool's Pillow `night()`**, not by the game's DayNight and Glows; that is
  all that can be seen until a room places the pieces.

## Appendix: the prototyped code

Copy as is. Lines are as long as the file's own.

### A.1 The bay section's body

```python
TILE_P = (rgb('8a8684'), rgb('686466'), rgb('b6b0a8'), rgb('474650'))             # still the fish-cake shop's pent roof (#336)

# ---- the house look (#345): the bay pieces in the sheets' colours, rectangles and pixels only ----
MB_INK = hl.INK
MB_STONE = [rgb(c) for c in ('f2f2f2', 'e3e3e3', 'bebaba', '919191', '737373', '47485d')]     # the bay's rock, light to dark
MB_FOAM = rgb('8ec2fa')
MB_NEEDLE = [rgb(c) for c in ('83af6f', '508582', '4a6262', '2e4040')]
MB_VERM, MB_VERM_HI, MB_VERM_LO = rgb('d16b56'), rgb('e78d7b'), rgb('aa4d31')
MB_CAP, MB_GOLD, MB_GOLD_HI, MB_GOLD_LO = rgb('47485d'), rgb('c6a663'), rgb('f3d890'), rgb('a7843b')
MB_HALL, MB_HALL_HI, MB_HALL_LO, MB_HALL_DK = rgb('a68777'), rgb('be9e8c'), rgb('7c5d56'), rgb('594b45')
MB_ROOF_LIT = [rgb(c) for c in ('0a1627', '172459', '53596d', '395050', '434857')]            # a fall facing the light
MB_ROOF_SHADE = [rgb(c) for c in ('0a1627', '0a1627', '395050', '2e4040', '2e4040')]          # and one turned from it
MB_DECK = (rgb('b07c63'), rgb('aa775f'), rgb('bb8971'))                                         # the boardwalk's boards
MB_DECK_HI, MB_DECK_LO, MB_DECK_GAP = rgb('c18e75'), rgb('85553e'), rgb('5a3827')
MB_WHITE, MB_WHITE_LO, MB_GREY, MB_GREY_LO = rgb('fafcfd'), rgb('dae2e4'), rgb('a4b0b5'), rgb('848295')
MB_PAPER, MB_PAPER_LO = rgb('e4cecc'), rgb('be9e8c')
MB_BLUE, MB_BLUE_HI, MB_BLUE_LO, MB_SKY = rgb('314b8e'), rgb('4b6396'), rgb('172459'), rgb('5a86de')
MB_SKIN, MB_EMBER = rgb('f6a583'), rgb('ce6a42')
MB_TIN, MB_TIN_HI, MB_TIN_LO, MB_TIN_DK = rgb('508582'), rgb('6c8e7f'), rgb('4a6262'), rgb('2e4040')
MB_BOARD, MB_BOARD_HI, MB_BOARD_LO = rgb('967f79'), rgb('c69f96'), rgb('7c5d56')               # weathered boards
MB_DARK, MB_PILE = rgb('2a2636'), rgb('7f513b')


def mb_crag(im, x0, x1, y0, y1, seed=0):
    """The islet's rock, x0..x1 wide, its top at y0 and its foot in the water at y1: grey-white stone in
    upright facets, each with a lit west edge and a crevice on its east, the whole darker to the east and
    toward the water, broken strata across it, the notch the sea has cut under it."""
    px = im.load()
    w = x1 - x0
    fx, facets = x0, []                                           # the facets: (first column, last, how far its top drops)
    while fx <= x1:
        fw = 5 + speck(fx, 7, seed) % 6
        if x1 - (fx + fw) < 4:
            fw = x1 - fx + 1
        facets.append((fx, fx + fw - 1, speck(fx, 8, seed) % 3))
        fx += fw
    for i, (a, b, drop) in enumerate(facets):
        for x in range(a, b + 1):
            e = min(x - x0, x1 - x)                               # 0 at the ends
            top = y0 + drop + (7 if e < 2 else 4 if e < 4 else 2 if e < 7 else 0)
            foot = y1 - (1 if e < 3 else 0)
            for y in range(top, foot + 1):
                if y > y1 - 3:                                    # the notch, cut back under the rock
                    if e >= 2:
                        px[x, y] = MB_STONE[4 if (y == y1 - 2 and speck(x // 2, y, seed) < 60) else 5]
                    continue
                t = (a + b) // 2 - x0                             # the facet's place across the rock
                n = 0 if t * 100 < w * 18 else 1 if t * 100 < w * 45 else 2
                n += (i + seed) % 2 if 0 < i < len(facets) - 1 and t * 100 >= w * 22 else 0
                if x == a and i:
                    n -= 1                                        # its lit edge
                elif x == b and i < len(facets) - 1:
                    n += 2                                        # the crevice
                elif x == b - 1 and b - a > 5:
                    n += 1
                if y - top < 2:
                    n -= 1                                        # the lit top
                if y > y1 - 4 - (y1 - y0) // 4 - speck(a, 1, seed) % 3:
                    n += 1                                        # darker toward the water
                if (y - y0 + drop * 2) % 6 == 5 and speck(x // 3, y, seed) >= 30 and x != a:
                    n += 1                                        # the strata, broken
                px[x, y] = MB_STONE[max(0, min(4, n))]


def mb_surf(im, x0, x1, y):
    """The pale rim where stone meets the water, laid after the outline on clear pixels only."""
    px = im.load()
    for x in range(x0, x1 + 1):
        if px[x, y][3] == 0 and (x + y) % 7 != 0:
            px[x, y] = MB_FOAM
        if y + 1 < im.height and px[x, y + 1][3] == 0 and x % 5 < 2:
            px[x, y + 1] = MB_FOAM


def mb_pine(im, d, x, y, seed=0, lean=1):
    """A wind-bent pine rooted at (x, y): a thin bent trunk and three pads of needles."""
    bough(d, [(x, y), (x + lean * 2, y - 9), (x - lean, y - 18)], 2, MB_HALL_LO, MB_HALL_LO, MB_HALL_DK)
    bough(d, [(x + lean * 2, y - 10), (x + lean * 6, y - 14)], 2, MB_HALL_LO, MB_HALL_LO, MB_HALL_DK)
    foliage(im, [(x - lean * 5, y - 15, 8, 4), (x + lean * 6, y - 19, 8, 4), (x - lean, y - 24, 7, 4)], MB_NEEDLE, seed)


def mb_ashlar(im, x0, y0, x1, y1, ch=6, bw=12, seed=0):
    """Cut stone in courses ch high, the blocks bw long and staggered: a lit row under each bed joint."""
    px = im.load()
    for y in range(y0, y1 + 1):
        r = y - y0
        for x in range(x0, x1 + 1):
            joint = r % ch == ch - 1 or (x - x0 + (bw // 2 if r // ch % 2 else 0)) % bw == bw - 1
            lit = r % ch == 0
            px[x, y] = MB_STONE[3] if joint else MB_STONE[1] if lit else \
                MB_STONE[1 if speck(x // bw, r // ch, seed) < 25 else 2]


def mb_post(d, x0, y0, x1, y1, jewel=False):
    """A vermilion post, lit down its west side: a black cap, a gilt dot on it (or a jewel on its face)."""
    d.rectangle([x0, y0, x1, y1], fill=MB_VERM)
    d.rectangle([x0, y0, x0, y1], fill=MB_VERM_HI); d.rectangle([x1, y0, x1, y1], fill=MB_VERM_LO)
    d.rectangle([x0, y1, x1, y1], fill=MB_VERM_LO)
    if jewel:
        d.rectangle([x0 - 1, y0, x1 + 1, y0 + 1], fill=MB_CAP)
        cx = (x0 + x1) // 2
        d.rectangle([cx - 1, y0 + 3, cx + 1, y0 + 5], fill=MB_GOLD)
    else:
        d.rectangle([x0, y0, x1, y0], fill=MB_CAP); d.point((x0 + 1, y0), fill=MB_GOLD)


def mb_rail(d, x0, x1, y):
    """A length of the vermilion rail, five rows from y: a lit top beam, balusters, a lower beam."""
    d.rectangle([x0, y, x1, y], fill=MB_VERM_HI); d.rectangle([x0, y + 1, x1, y + 1], fill=MB_VERM)
    d.rectangle([x0, y + 2, x1, y + 2], fill=MB_CAP)
    for x in range(x0 - x0 % 4 + 2, x1 + 1, 4):
        if x >= x0:
            d.point((x, y + 2), fill=MB_VERM)
    d.rectangle([x0, y + 3, x1, y + 3], fill=MB_VERM); d.rectangle([x0, y + 4, x1, y + 4], fill=MB_VERM_LO)


def mb_deck(d, x0, x1, y0, y1):
    """The bridge's deck: boards 8 wide laid across the walk, in the boardwalk's timber, nailed at each end."""
    for x in range(x0, x1 + 1):
        k, board = x % 8, x // 8
        for y in range(y0, y1 + 1):
            c = MB_DECK_GAP if k == 7 else MB_DECK_HI if k == 0 else MB_DECK_LO if k == 6 else MB_DECK[board * 5 % 3]
            if k in (2, 4) and y in (y0 + 2, y1 - 2):
                c = MB_CAP                                        # nails
            elif k == 3 and y == y0 + 5 + speck(board, 1, 5) % 6 and speck(board, 2, 5) < 50:
                c = MB_DECK_LO                                    # a knot
            d.point((x, y), fill=c)
    d.rectangle([x0, y0, x1, y0], fill=MB_DECK_LO)                # the north rail's shade


def mb_span(cells, head):
    """The bridge, `cells` long: the north rail, the deck, the south rail standing before it, the edge
    beam. `head` puts the stone sill and the two stout newels at its west end."""
    im, d = canvas(cells, 1)
    w = im.width
    mb_deck(d, 0, w - 1, 7, 26)
    d.rectangle([0, 27, w - 1, 27], fill=MB_DECK_LO); d.rectangle([0, 28, w - 1, 28], fill=MB_DECK_GAP)   # the edge beam
    if head:
        d.rectangle([0, 7, 3, 28], fill=MB_STONE[2]); d.rectangle([0, 7, 0, 28], fill=MB_STONE[0])    # the sill
        d.rectangle([3, 7, 3, 28], fill=MB_STONE[3]); d.rectangle([0, 28, 3, 28], fill=MB_STONE[5])
    for y in (2, 20):
        mb_rail(d, 0, w - 1, y)
        for x in range(22 if head else 6, w, 16):
            mb_post(d, x, y - 1, x + 3, y + 5)
        if head:
            mb_post(d, 1, y - 1, 7, y + 6, jewel=True)
    hl.outline(im)
    return im


def godaido():
    """Godaido on its islet, 4x4: the bay's grey-white rock with scrub, pines and a sea cave; a weathered
    timber hall with a railed veranda under a pyramid roof of the pack's tile seen from above (the west and
    north falls lit, the east one shaded) and a gilt jewel, on a cut-stone terrace; at the west edge of the
    bottom row the quay the bridge arrives at, two vermilion newels and the steps up."""
    im, d = canvas(4, 4)                 # 128 x 128
    px = im.load()
    mb_crag(im, 16, 120, 84, 122, 4)
    for y in range(106, 120):                                     # a sea cave
        for x in range(64, 73):
            if not (y < 108 and x in (64, 72)):
                px[x, y] = MB_STONE[5] if x > 65 and y > 107 else MB_STONE[4]
    foliage(im, [(x, 85 - speck(x, 0, 2) % 2, 5, 3) for x in range(21, 118, 7)], MB_NEEDLE, 2)   # scrub along the top
    mb_pine(im, d, 25, 85, 1, -1); mb_pine(im, d, 111, 86, 4, 1); mb_pine(im, d, 101, 82, 7, -1)
    # ---- the landing (row 3, west): a quay level with the bridge deck, two newels, steps up the rock ----
    mb_ashlar(im, 0, 103, 19, 122, ch=5, bw=10, seed=1)           # its top, walked on
    d.rectangle([0, 123, 19, 125], fill=MB_STONE[3]); d.rectangle([0, 125, 19, 125], fill=MB_STONE[4])
    for i in range(7):                                            # the steps up to the terrace
        x0, y0 = 19 + i * 3, 101 - i * 3
        d.rectangle([x0, y0, x0 + 3, y0 + 9], fill=MB_STONE[1])
        d.rectangle([x0, y0, x0 + 3, y0], fill=MB_STONE[0])
        d.rectangle([x0 + 3, y0 + 1, x0 + 3, y0 + 9], fill=MB_STONE[3])
        d.rectangle([x0, y0 + 10, x0 + 3, y0 + 10], fill=MB_STONE[4])
    mb_rail(d, 5, 16, 98)                                         # a rail to the steps
    mb_post(d, 14, 96, 16, 103)
    for y0 in (89, 110):                                          # the newels the bridge's rails end at
        mb_post(d, 1, y0, 5, y0 + 14, jewel=True)
    # ---- the terrace: a low wall of cut stone under the hall ----
    mb_ashlar(im, 32, 72, 95, 83, ch=6, bw=12, seed=2)
    d.rectangle([32, 72, 32, 83], fill=MB_STONE[0]); d.rectangle([92, 72, 95, 83], fill=MB_STONE[3])
    d.rectangle([34, 68, 93, 71], fill=MB_STONE[2]); d.rectangle([34, 68, 93, 68], fill=MB_STONE[0])    # the veranda's base
    d.rectangle([34, 71, 93, 71], fill=MB_STONE[4])
    # ---- the hall: weathered timber, lattice doors, barred windows, a railed veranda ----
    d.rectangle([40, 44, 87, 67], fill=MB_HALL)
    for x in range(41, 87):
        if (x - 40) % 6 == 5:
            d.rectangle([x, 47, x, 67], fill=MB_HALL_LO)          # the boards' joints
    d.rectangle([80, 44, 87, 67], fill=MB_HALL_LO)
    d.rectangle([40, 44, 87, 46], fill=MB_HALL_DK)                # the eave's shade
    for x in (40, 52, 75, 87):
        d.rectangle([x, 44, x, 67], fill=MB_HALL_DK)
    d.rectangle([41, 47, 41, 67], fill=MB_HALL_HI); d.rectangle([53, 47, 53, 67], fill=MB_HALL_HI)
    d.rectangle([54, 48, 73, 67], fill=MB_HALL_DK)                # the lattice doors
    for x in range(56, 73, 3):
        d.rectangle([x, 49, x, 66], fill=MB_HALL)
    for y in range(51, 66, 4):
        d.rectangle([55, y, 72, y], fill=MB_HALL)
    d.rectangle([63, 48, 64, 67], fill=MB_INK); d.point((62, 58), fill=MB_GOLD); d.point((65, 58), fill=MB_GOLD)
    for x0 in (43, 77):                                           # barred windows
        d.rectangle([x0, 50, x0 + 7, 60], fill=MB_INK)
        for x in range(x0 + 1, x0 + 7, 2):
            d.rectangle([x, 51, x, 59], fill=MB_HALL_HI if x0 == 43 else MB_HALL)
    d.rectangle([36, 62, 91, 62], fill=MB_HALL_HI); d.rectangle([36, 63, 91, 63], fill=MB_HALL)        # the veranda rail
    d.rectangle([36, 66, 91, 67], fill=MB_HALL_LO)
    for x in range(36, 92, 5):
        d.rectangle([x, 60, x, 67], fill=MB_HALL_DK)
    # ---- the roof, seen from above: four falls of tile to the eaves, hips to the jewel ----
    x0, x1, y0, y1, ay = 28, 99, 13, 42, 24
    hw, sd, nd = (x1 - x0 + 1) // 2, y1 - ay + 1, ay - y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            e = min(x - x0, x1 - x)                               # in from the nearer verge
            v, depth = (y1 - y, sd) if y >= ay else (y - y0, nd)  # in from the nearer eave
            if (e + 1) * depth > (v + 2) * hw:                    # the south fall, or the north one
                c = roof_tile(x, y - ay) if y >= ay else roof_tile(x, y - y0, MB_ROOF_LIT)
            elif (e + 1) * depth > v * hw:                        # a hip, two rows thick
                c = MB_INK if x >= 64 or (e + 1) * depth <= (v + 1) * hw else MB_ROOF_LIT[2]
            elif x < 64:
                c = roof_tile(y, x - x0, MB_ROOF_LIT)             # the west fall, its courses running north-south
            else:
                c = roof_tile(y, x1 - x, MB_ROOF_SHADE)
            px[x, y] = c
    for x in range(x0, x1 + 1):                                   # the eave: the tiles' round ends
        px[x, y1] = MB_INK if (x - x0) % 4 == 3 else MB_ROOF_LIT[4 if x < 90 else 3]
    d.rectangle([60, 21, 67, 25], fill=MB_HALL_DK); d.rectangle([60, 21, 67, 21], fill=MB_HALL_LO)     # the dew basin
    for y, a, b in ((14, 63, 64), (15, 62, 65), (16, 61, 66), (17, 61, 66), (18, 61, 66), (19, 62, 65), (20, 63, 64)):
        d.rectangle([a, y, b, y], fill=MB_GOLD)                   # the jewel
        d.point((b, y), fill=MB_HALL)
    d.rectangle([63, 19, 65, 19], fill=MB_HALL); d.rectangle([63, 12, 64, 13], fill=MB_GOLD)
    hl.outline(im)
    mb_surf(im, 0, 121, 126)
    return im


def red_bridge():
    """The bridge to Godaido, flat and walked on, tiling east-west: boards laid across in the boardwalk's
    timber between vermilion rails, black-capped posts every half cell."""
    return mb_span(2, False)


def red_bridge_head():
    """The bridge's first cell at the boardwalk: the same boards and rails between two stout newel posts
    (black caps, gilt jewels) on a stone sill."""
    return mb_span(1, True)


def mb_disc(px, cx, cy, r, fn):
    """A disc about the corner (cx, cy) of four pixels, r across its half: fn(dx, dy) is each pixel's colour."""
    for y in range(cy - r, cy + r):
        for x in range(cx - r, cx + r):
            dx, dy = 2 * (x - cx) + 1, 2 * (y - cy) + 1
            if dx * dx + dy * dy <= 4 * r * r:
                c = fn(dx, dy)
                if c:
                    px[x, y] = c


def mb_float(px, cx, cy, c=MB_TIN, hi=MB_TIN_HI, lo=MB_TIN_DK):
    """A glass fishing float in its net, 8 across."""
    mb_disc(px, cx, cy, 4, lambda dx, dy: hi if dx + dy < -5 else lo if dx + dy > 6 or dx == 1 or dy == 1 else c)
    px[cx - 3, cy - 2] = MB_WHITE


def mb_step(d, x0, x1, y):
    """The concrete step a kiosk stands on, four rows from y."""
    d.rectangle([x0, y, x1, y + 3], fill=MB_GREY); d.rectangle([x0, y, x1, y], fill=MB_WHITE_LO)
    d.rectangle([x0, y + 3, x1, y + 3], fill=MB_GREY_LO)


MB_WAVE = (0, 0, 1, 2, 2, 2, 1, 0)                                   # a wave's crest, 8 to the period


def cruise_booth():
    """The bay cruise ticket booth, 3x3: a blue ribbed hipped roof seen from above with a CRUISE board
    standing on it, white boards with a blue wave band, a hatch of dark glass with a clerk in a cap under a
    dim lamp, a timetable with a boat on it, a life ring."""
    im, d = canvas(3, 3)                 # 96 x 96
    px = im.load()
    # ---- the roof, seen from above: ribbed blue sheet, a steel ridge, the two ends hipped ----
    for y in range(24, 41):
        for x in range(3, 93):
            e, v = min(x - 3, 92 - x), y - 24                      # in from the nearer end, down from the ridge
            if e > v:
                k = (x - 3) % 6
                c = MB_BLUE_LO if k == 5 else MB_BLUE_HI if k == 0 else MB_BLUE
            elif e == v:
                c = MB_SKY if x < 48 else MB_INK                  # a hip
            elif x < 48:
                c = MB_BLUE if (y - 24) % 6 == 5 else MB_BLUE_HI   # the west end, lit
            else:
                c = MB_INK if (y - 24) % 6 == 5 else MB_BLUE_LO   # the east end, in shade
            px[x, y] = c
    d.rectangle([3, 22, 92, 23], fill=MB_GREY); d.rectangle([3, 22, 92, 22], fill=MB_WHITE_LO)        # the ridge
    d.rectangle([3, 40, 92, 40], fill=MB_BLUE_LO)                 # the eave's lip
    d.rectangle([7, 41, 88, 41], fill=MB_INK)
    # ---- the board standing on the roof ----
    for x in (24, 70):
        d.rectangle([x, 19, x + 1, 26], fill=MB_GREY_LO); d.rectangle([x + 2, 24, x + 3, 27], fill=MB_BLUE_LO)
    d.rectangle([14, 2, 81, 18], fill=MB_BLUE_LO)
    d.rectangle([15, 3, 80, 17], fill=MB_WHITE); d.rectangle([15, 16, 80, 17], fill=MB_WHITE_LO)
    d.rectangle([79, 3, 80, 17], fill=MB_WHITE_LO)
    for n, ch in enumerate('CRUISE'):
        hl.text(im, 21 + n * 10 - (hl.text_size(ch)[0] - 6) // 2, 5, ch, MB_BLUE)
    # ---- the kiosk: white boards, a wave band, the hatch, the timetable ----
    d.rectangle([7, 42, 88, 90], fill=MB_WHITE)
    for y in range(48, 78, 6):
        d.rectangle([8, y, 87, y], fill=MB_WHITE_LO)
    d.rectangle([7, 42, 88, 43], fill=MB_GREY)                    # the eave's shade
    d.rectangle([83, 44, 88, 90], fill=MB_WHITE_LO)
    for y in range(48, 90, 6):
        d.rectangle([83, y, 88, y], fill=MB_GREY)
    d.rectangle([7, 78, 88, 85], fill=MB_BLUE); d.rectangle([83, 78, 88, 85], fill=MB_BLUE_LO)
    for x in range(7, 89):
        px[x, 79 + MB_WAVE[x % 8]] = MB_WHITE; px[x, 82 + MB_WAVE[(x + 4) % 8]] = MB_SKY
    d.rectangle([7, 86, 88, 90], fill=MB_WHITE_LO); d.rectangle([7, 86, 88, 86], fill=MB_WHITE)
    d.rectangle([10, 44, 51, 70], fill=MB_BLUE_LO)                # the hatch (cells 0-1)
    dark_pane(d, 12, 46, 49, 69, 15)
    d.rectangle([12, 46, 49, 46], fill=MB_GOLD)                   # its lamp
    d.rectangle([25, 50, 36, 53], fill=MB_BLUE_LO); d.rectangle([25, 53, 37, 53], fill=MB_BLUE)        # the clerk in a cap
    d.rectangle([30, 50, 31, 51], fill=MB_GOLD)
    d.rectangle([26, 54, 35, 61], fill=MB_SKIN); d.point((28, 57), fill=MB_INK); d.point((33, 57), fill=MB_INK)
    d.rectangle([22, 62, 39, 69], fill=MB_WHITE); d.rectangle([36, 62, 39, 69], fill=MB_WHITE_LO)
    d.rectangle([30, 62, 31, 69], fill=MB_BLUE)
    d.rectangle([41, 50, 47, 60], fill=MB_PAPER); d.rectangle([42, 53, 46, 53], fill=MB_VERM)          # a price card
    d.rectangle([42, 56, 46, 56], fill=MB_PAPER_LO)
    d.rectangle([9, 70, 52, 73], fill=MB_DECK[2]); d.rectangle([9, 70, 52, 70], fill=MB_DECK_HI)       # the sill
    d.rectangle([9, 73, 52, 73], fill=MB_DECK_LO)
    d.rectangle([58, 45, 84, 72], fill=MB_BLUE_LO)                # the timetable, a boat on it
    d.rectangle([59, 46, 83, 71], fill=MB_PAPER); d.rectangle([59, 46, 83, 46], fill=MB_WHITE)
    for y, a, b in ((53, 63, 78), (54, 64, 77), (55, 65, 76), (56, 66, 75)):                           # the hull
        d.rectangle([a, y, b, y], fill=MB_BLUE)
    d.rectangle([66, 50, 73, 52], fill=MB_BLUE); d.rectangle([68, 48, 70, 49], fill=MB_VERM)
    for x in (67, 69, 71):
        d.point((x, 51), fill=MB_WHITE)
    for x in range(63, 80, 4):
        d.rectangle([x, 58, x + 1, 58], fill=MB_SKY)
    for y in (62, 65, 68):
        d.rectangle([61, y, 70, y], fill=MB_PAPER_LO); d.rectangle([74, y, 81, y], fill=MB_BLUE_HI)
    mb_disc(px, 16, 81, 6, lambda dx, dy: None if dx * dx + dy * dy < 30 else                         # a life ring
            MB_WHITE if abs(dx) < 3 or abs(dy) < 3 else MB_VERM_LO if dx + dy > 6 else MB_VERM)
    mb_step(d, 5, 90, 90)
    hl.outline(im)
    return im


def oyster(d, x, y):
    """An oyster on the half shell."""
    d.rectangle([x, y + 1, x + 5, y + 2], fill=MB_GREY_LO); d.rectangle([x + 1, y, x + 4, y], fill=MB_GREY)
    d.rectangle([x + 2, y + 1, x + 3, y + 1], fill=MB_WHITE)


def oyster_shack():
    """A grilled-oyster shack, 4x3: a patched tin roof seen from above with a stovepipe and its smoke, a
    board reading kaki and a tab reading yaki, glass floats; grey weathered boards; an open counter in the
    dark under three dim lamps, a cook, oysters over the coals; crates of shells; a door of dark glass under
    a blue noren (east cell)."""
    im, d = canvas(4, 3)                 # 128 x 96
    px = im.load()
    # ---- the roof, seen from above: corrugated tin, patched and rusting ----
    for y in range(9, 29):
        for x in range(2, 126):
            k = (x - 2) % 4
            c = MB_TIN_HI if k == 0 else MB_TIN_LO if k == 3 else MB_TIN
            if k in (1, 2) and speck((x - 2) // 4, y // 4, 4) < 9 and speck(x, y, 3) < 80:
                c = MB_VERM_LO                                    # rust
            if 58 <= x < 82 and y < 19:
                c = MB_WHITE_LO if k == 0 else MB_GREY_LO if k == 3 else MB_GREY   # a newer sheet
            px[x, y] = c
    d.rectangle([2, 6, 125, 8], fill=MB_GREY); d.rectangle([2, 6, 125, 6], fill=MB_WHITE_LO)          # the ridge cap
    d.rectangle([2, 8, 125, 8], fill=MB_GREY_LO)
    d.rectangle([58, 19, 81, 19], fill=MB_TIN_DK); d.rectangle([82, 9, 82, 19], fill=MB_TIN_DK)        # the sheet's shade
    d.rectangle([2, 27, 125, 28], fill=MB_TIN_DK)                 # the eave
    d.rectangle([6, 29, 121, 29], fill=MB_INK)
    d.rectangle([104, 9, 107, 14], fill=MB_TIN_DK)                # the stovepipe's shade, the pipe, its smoke
    d.rectangle([96, 3, 103, 13], fill=MB_GREY); d.rectangle([96, 3, 96, 13], fill=MB_WHITE_LO)
    d.rectangle([102, 3, 103, 13], fill=MB_GREY_LO); d.rectangle([94, 2, 105, 3], fill=MB_GREY_LO)
    d.rectangle([94, 2, 105, 2], fill=MB_GREY)
    for x0, y0, x1, y1 in ((106, 2, 111, 4), (110, 0, 116, 2), (115, 2, 120, 3)):                    # opaque, stepped
        d.rectangle([x0, y0, x1, y1], fill=MB_WHITE); d.rectangle([x0, y1, x1, y1], fill=MB_WHITE_LO)
    # ---- the fascia: the oyster board, a tab, glass floats ----
    d.rectangle([6, 30, 121, 46], fill=MB_BOARD_LO); d.rectangle([6, 30, 121, 31], fill=MB_DARK)
    d.rectangle([9, 31, 51, 46], fill=MB_DARK)
    d.rectangle([10, 32, 50, 45], fill=MB_PAPER); d.rectangle([10, 32, 50, 32], fill=MB_WHITE)
    hl.text(im, 17, 33, 'カ', MB_VERM_LO); hl.text(im, 33, 33, 'キ', MB_VERM_LO)
    d.rectangle([56, 33, 90, 45], fill=MB_BLUE); d.rectangle([56, 33, 90, 33], fill=MB_BLUE_HI)
    hl.text(im, 62, 34, 'ヤ', MB_WHITE); hl.text(im, 75, 34, 'キ', MB_WHITE)
    for i, x in enumerate((100, 109, 118)):                       # floats in nets
        d.rectangle([x - 1, 32, x - 1, 35], fill=MB_PAPER)
        if i == 1:
            mb_float(px, x, 40, MB_EMBER, MB_SKIN, MB_VERM_LO)
        else:
            mb_float(px, x, 40)
    # ---- the body: grey weathered boards ----
    for x in range(6, 122):
        for y in range(47, 90):
            k = (x - 6) % 7
            c = MB_BOARD_HI if k == 0 else MB_BOARD_LO if k == 6 else MB_BOARD
            if k in (2, 3) and speck((x - 6) // 7, y // 5, 2) < 18:
                c = MB_BOARD_LO                                   # the grain, opened by the weather
            px[x, y] = c
    for x in range(115, 122):
        for y in range(47, 90):
            px[x, y] = MB_BOARD_LO if px[x, y] != MB_BOARD_LO else MB_DARK
    # the open counter (cells 0-2): three dim lamps, the cook, the grill, oysters over the coals
    d.rectangle([8, 48, 87, 74], fill=MB_INK)
    d.rectangle([9, 49, 86, 73], fill=MB_DARK)
    for x in (22, 46, 70):
        d.rectangle([x, 49, x, 52], fill=MB_INK)
        d.rectangle([x - 2, 53, x + 2, 54], fill=MB_GOLD); d.rectangle([x - 1, 55, x + 1, 55], fill=MB_GOLD)
        d.point((x, 54), fill=MB_GOLD_HI)
    d.rectangle([52, 54, 62, 56], fill=MB_WHITE)                  # the cook: a headband, an apron
    d.rectangle([52, 57, 62, 66], fill=MB_SKIN); d.point((55, 61), fill=MB_INK); d.point((59, 61), fill=MB_INK)
    d.rectangle([49, 66, 65, 72], fill=MB_BLUE); d.rectangle([49, 66, 49, 72], fill=MB_BLUE_HI)
    d.rectangle([66, 67, 69, 68], fill=MB_SKIN); d.rectangle([69, 69, 72, 70], fill=MB_SKIN)
    d.rectangle([12, 69, 44, 69], fill=MB_GREY_LO)                # the mesh
    for y in range(70, 74):                                       # the coal bed
        for x in range(12, 45):
            k = speck(x, y, 8)
            px[x, y] = MB_EMBER if k < 22 else MB_VERM_LO if k < 55 else MB_INK
    for x in (14, 22, 30, 38):
        oyster(d, x, 66)
    for x0, y0 in ((17, 61), (33, 59), (26, 56)):                 # their steam, opaque and stepped
        d.rectangle([x0, y0, x0 + 2, y0], fill=MB_GREY); d.rectangle([x0 + 2, y0 - 2, x0 + 3, y0 - 1], fill=MB_GREY)
    for x in (70, 78):                                            # plates of them, opened, at the east end
        d.rectangle([x - 1, 72, x + 6, 72], fill=MB_WHITE)
        oyster(d, x, 69)
    d.rectangle([7, 74, 88, 77], fill=MB_DECK[2]); d.rectangle([7, 74, 88, 74], fill=MB_BOARD_HI)      # the counter
    d.rectangle([7, 77, 88, 77], fill=MB_BOARD_LO)
    d.rectangle([12, 79, 40, 89], fill=MB_BLUE); d.rectangle([12, 79, 40, 79], fill=MB_BLUE_HI)        # a banner: a white fish
    for y, a, b in ((82, 21, 27), (83, 18, 30), (84, 17, 32), (85, 18, 30), (86, 21, 27)):
        d.rectangle([a, y, b, y], fill=MB_WHITE)
    for y, a in ((81, 35), (82, 34), (83, 33), (84, 32), (85, 33), (86, 34), (87, 35)):
        d.rectangle([a, y, 36, y], fill=MB_WHITE)
    d.point((20, 83), fill=MB_BLUE)
    for x0 in (46, 60, 74):                                       # crates of shells
        d.rectangle([x0, 81, x0 + 11, 89], fill=MB_BLUE); d.rectangle([x0, 81, x0 + 11, 81], fill=MB_BLUE_HI)
        d.rectangle([x0, 81, x0, 89], fill=MB_BLUE_HI); d.rectangle([x0 + 1, 85, x0 + 11, 85], fill=MB_INK)
        d.rectangle([x0 + 11, 82, x0 + 11, 89], fill=MB_INK)
        for x in range(x0 + 1, x0 + 10, 3):
            d.point((x, 80), fill=MB_GREY); d.point((x + 1, 79 + x % 2), fill=MB_WHITE)
    # the door (cell 3): timber leaves glazed dark, a short blue noren with a wave
    d.rectangle([94, 49, 117, 90], fill=MB_INK)
    for x0 in (95, 106):
        d.rectangle([x0, 51, x0 + 10, 90], fill=MB_DECK[2]); d.rectangle([x0, 51, x0, 90], fill=MB_BOARD_HI)
        d.rectangle([x0 + 10, 51, x0 + 10, 90], fill=MB_BOARD_LO)
        dark_pane(d, x0 + 2, 60, x0 + 8, 74, 6)
        d.rectangle([x0 + 2, 78, x0 + 8, 86], fill=MB_BOARD_LO)
    d.rectangle([93, 49, 118, 58], fill=MB_BLUE); d.rectangle([93, 49, 118, 49], fill=MB_BLUE_HI)
    for x in (101, 110):
        d.rectangle([x, 50, x, 59], fill=MB_INK)
    for x in range(94, 118):
        if x not in (101, 110):
            px[x, 53 + MB_WAVE[x % 8]] = MB_WHITE
    mb_step(d, 4, 123, 90)
    hl.outline(im)
    return im
```

### A.2 `bay_lamp` (in the lamps section)

```python
def bay_lamp():
    """The bay front's lamp, 1x2: a tarred timber pile with a rope whipping, a ship's lantern in dim gold hung
    from an iron bracket, a glass float at its foot; its shade on the ground."""
    im, d = canvas(1, 2)                 # 32 x 64
    px = im.load()
    d.rectangle([12, 12, 17, 60], fill=MB_HALL_DK)                # the pile
    d.rectangle([12, 12, 13, 60], fill=MB_PILE); d.rectangle([17, 12, 17, 60], fill=MB_DARK)
    for y in range(16, 58, 9):
        d.point((15, y), fill=MB_DARK); d.point((14, y + 4), fill=MB_PILE)   # the grain
    d.rectangle([11, 10, 18, 11], fill=MB_HALL_DK); d.rectangle([11, 10, 18, 10], fill=MB_PILE)
    for y in range(40, 45):                                       # a rope whipping
        d.rectangle([11, y, 18, y], fill=MB_PAPER if y % 2 == 0 else MB_PAPER_LO)
        d.point((18, y), fill=MB_PAPER_LO)
    d.rectangle([18, 15, 28, 16], fill=MB_DARK)                   # the bracket and its brace
    for k in range(6):
        d.point((18 + k, 22 - k), fill=MB_DARK); d.point((19 + k, 22 - k), fill=MB_DARK)
    d.rectangle([26, 17, 26, 19], fill=MB_DARK)
    d.rectangle([22, 20, 30, 21], fill=MB_HALL_DK); d.rectangle([22, 20, 30, 20], fill=MB_PILE)        # the lantern
    d.rectangle([23, 22, 29, 31], fill=MB_GOLD)
    d.rectangle([29, 22, 29, 31], fill=MB_GOLD_LO); d.rectangle([23, 31, 29, 31], fill=MB_GOLD_LO)
    d.rectangle([26, 22, 26, 31], fill=MB_HALL_DK); d.rectangle([23, 26, 29, 26], fill=MB_HALL_DK)
    d.rectangle([24, 23, 25, 25], fill=MB_GOLD_HI)                # its flame, behind the glass
    d.rectangle([22, 32, 30, 33], fill=MB_HALL_DK); d.rectangle([22, 32, 30, 32], fill=MB_PILE)
    d.point((26, 34), fill=MB_DARK)
    mb_float(px, 24, 57)                                          # a glass float at its foot
    return on_shade(im, 18, 58, 12)
```
