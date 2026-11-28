# Design: the Hokkaido snow ground tiles redrawn in the house look (#357)

Part 2 of 3 of #285. All paths are under `gamev2/`; run everything from `gamev2/`.

## Context

`tools/make_snow_tiles.py` writes 22 sprites, each a recolour of a GuttyKreum tile already in
`assets/sprites/`:

| Written (22) | From |
|---|---|
| `snow-autotile_<role>` (9 roles) | `grass-autotile_<role>` |
| `ice-pond-autotile_<role>` (9 roles) | `pond-autotile_<role>` |
| `tree-3-top-snow_0_0`, `tree-3-base-shadow-snow_0_0` | `tree-3-top_0_0`, `tree-3-base-shadow_0_0` |
| `shrub-large-circle-snow_0_0`, `shrub-small-circle-snow_0_0` | `shrub-large-circle_0_0`, `shrub-small-circle_0_0` |

It maps each pixel's luminance through an interpolated ramp and adds seeded noise. Measured on the committed
tiles, that is not the house look ("House look: GuttyKreum" in `docs/generators-and-checks.md`):

- **The colours are in no sheet.** `snow-autotile_center` is 11 noise greys around `e6eef7`, where the pack's
  grass centre is one flat colour; the snowy tree has 126 colours (the pack's has 14).
- **The ink is gone.** The pond's rocks and the tree lose their `080d16` outline to pale blue.
- **Everything is tinted.** The tree's brown trunk comes out green or pale blue; the shrub is one grey-green
  disc with no snow on it.

Three other tools build on these tiles, which the ticket's text does not say:

- `generate_hokkaido.py` (not `make_snow_tiles.py`) holds `SNOW_FRINGE` and `SNOW_FAMILIES`: it swaps the
  three grass-fringe colours of `dirt-outside-autotile` and `gravel-autotile` for snow tones to make
  `dirt-snow-autotile` and `gravel-snow-autotile`. Its lightest tone must be the snow ground's colour, or
  every dirt path and rail corridor shows a seam.
- `generate_sapporo_art.py` (`snow_path`) and `generate_asahikawa_art.py` (`ground`) read
  `snow-autotile_center.png` to draw `snow-path-autotile`, `heiwa-paving-autotile` and `ramen-alley-autotile`.

Outcome: the 22 tiles in the sheets' colours only, with each source tile's texture, ink and form kept; the
fringe families and the three derived families still joining the snow ground exactly. Keys, tile names,
sizes, `spriteMetadata`, `SNOW_FAMILIES` and every map are unchanged. Rooms whose look changes: **Sapporo**
and **Asahikawa** (art only; no `config.json` or `tiled/` change).

## Approach

**An exact colour swap, not a luminance ramp.** Each pack colour of a source tile becomes one sheet colour;
every colour not listed stays the pack's own pixel, alpha included. No interpolation and no noise, so the
texture is the source's, pixel for pixel, no colour can be off the sheets, and the ink, the pond's rocks, the
trunk and the tree's indigo shadows survive as drawn. Prototyped end to end in a scratch copy with the code
below: `check_generators.py` and the unit tests pass on the result, every assertion listed under Tests
holds, and the renders are in the ticket's media (`357-design-*.png`).

**Snow is one new ramp in `house_look.RAMPS`**, so the snow sprites redrawn after this (#355, the Sapporo
and Asahikawa tickets) can sit on the ground's own tones:

```python
'snow':   'a0bbc2 bfd2db d1e2eb ecfaff fafcfd',     # shade, drift, soft, lying snow, lit
```

All five are sheet colours (`ecfaff` is in `Train_Stationv8/Maintilemap.png`); the shadows turn toward
cyan-grey, not grey. The ground is `ecfaff`. `e1e9ec`, numerically nearest today's `e6eef7`, was tried and
rejected: it reads as grey pavement beside the white roofs (media: `357-design-asahikawa-before-e1e9ec-ecfaff.png`).

**The swaps** (pack colour > new colour):

| Table | Swaps | Kept as the pack drew it |
|---|---|---|
| `SNOW` (grass) | `678e57>ecfaff` `83af6f>fafcfd` `f3d890>fafcfd` `506b6b>d1e2eb` `334b53>a0bbc2` | nothing else occurs |
| `ICE` (pond) | `425faa>bcd3de` `8ec2fa>ecfaff` `47485d>a0bbc2` | ink `080d16`, every rock grey |
| `PINE` (tree top) | `83af6f>ecfaff` `93c297>fafcfd` `b1dfdc>fafcfd` `508582>bfd2db` | green `506b6b`, indigo `3c396d 2a3151 232449 425faa`, ink, trunk |
| `SNOWSHADOW` (tree base) | `2e2f54>949bb2` (its alpha 150 kept) | the trunk |
| `SHRUB` | `83af6f>fafcfd`, then the cap rule below | ring `508582`, rim `594b45`, ink `1f1f3b` |

`bcd3de` (ice) and `949bb2` (shadow) are sheet colours outside the ramp: literals in the tool.

**Flat centres stay flat.** `snow-autotile_center` and `ice-pond-autotile_center` become one colour each,
because the pack's own `grass-autotile_center` and `pond-autotile_center` are one colour each: for a ground
tile, flat is the source's texture, and the recipe's "no colour covers half a sprite" is a rule for objects.
The edge and corner roles keep the pack's tufts and rocks.

**The one dither edge is on the shrubs**, where a plain swap would leave a white disc (the cap is 57 to 59%
of the sprite). Work on the half-size grid (cell = `(x // 2, y // 2)`); `C` is the set of cells whose source
colour is `83af6f`. For a cell `(cx, cy)` in `C`:

- `(cx + 3, cy + 3)` not in `C`: shade, `d1e2eb`;
- else `(cx + 4, cy + 4)` not in `C`: `d1e2eb` if `(cx + cy)` is odd, else lit;
- else lit, `fafcfd`.

That is a lit cap with a shaded crescent on the lower right (light from the upper left), joined by a single
checkered band. Lit share: 49.1% (large), 42.8% (small); 5 colours each.

**`SNOW_FRINGE` changes with it**, values only, so the fringe's outer colour is the snow centre's:

```python
SNOW_FRINGE = {(131, 175, 111): (0xec, 0xfa, 0xff), (80, 133, 130): (0xbf, 0xd2, 0xdb),
               (66, 95, 170): (0xa0, 0xbb, 0xc2)}
```

Literals, not an import of `house_look`: #355 is rewriting this file's sprite table, and a three-value edit
on two lines rebases cleanly. A test ties them to the ramp instead (below).

## Changes

### `tools/house_look.py`

Add the `'snow'` line above to `RAMPS`, after `'night'`. Nothing else.

### `tools/make_snow_tiles.py` (rewritten; same outputs, same registration)

Keep its shape: a script that runs top to bottom, `JOBS` built from the same globs, and the registration
block as it is (`sm[dst] = dict(sm[src])`, `tn[dst] = dst`, `json.dump(..., indent=2, sort_keys=True)`,
which leaves `config.json` byte-identical). Remove `lum`, `ramp`, the four stop tables, `random` and the
noise. Rewrite the docstring to say what the tool now does. The core:

```python
import house_look as hl

def swaps(pairs):
    """'678e57>ecfaff ...' -> {(r, g, b): (r, g, b)}: a pack colour and what it becomes."""
    return {hl.rgb(a)[:3]: hl.rgb(b)[:3] for a, b in (p.split('>') for p in pairs.split())}

SHADE, DRIFT, SOFT, LYING, LIT = ('%02x%02x%02x' % t[:3] for t in hl.RAMPS['snow'])
SNOW = swaps(f'678e57>{LYING} 83af6f>{LIT} f3d890>{LIT} 506b6b>{SOFT} 334b53>{SHADE}')
ICE = swaps(f'425faa>bcd3de 8ec2fa>{LYING} 47485d>{SHADE}')
PINE = swaps(f'83af6f>{LYING} 93c297>{LIT} b1dfdc>{LIT} 508582>{DRIFT}')
SNOWSHADOW = swaps('2e2f54>949bb2')
SHRUB = swaps(f'83af6f>{LIT}')
CAP = (hl.rgb('83af6f')[:3], hl.rgb(SOFT)[:3], 3)       # the cap's pack colour, its shade, the crescent's depth

def recolor(src, dst, colours, cap=None):
    im = Image.open(f'{SRC}/{src}.png').convert('RGBA')
    px, (w, h) = im.load(), im.size
    if cap:
        top, shade, depth = cap
        cells = {(x // 2, y // 2) for y in range(h) for x in range(w) if px[x, y][3] and px[x, y][:3] == top}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a:
                continue
            c = colours.get((r, g, b), (r, g, b))
            if cap and (x // 2, y // 2) in cells:
                cx, cy = x // 2, y // 2
                if (cx + depth, cy + depth) not in cells or \
                        ((cx + depth + 1, cy + depth + 1) not in cells and (cx + cy) % 2):
                    c = shade
            px[x, y] = c + (a,)
    im.save(f'{SRC}/{dst}.png')
```

`JOBS` entries become `(dst, src, colours, cap)`: `SNOW` and `ICE` with `None`; the tree top `PINE`, the
base shadow `SNOWSHADOW`; both shrubs `SHRUB, CAP`.

### `tools/generate_hokkaido.py`

The two `SNOW_FRINGE` lines above. Nothing else in the file (#355 owns the rest).

### Regenerated art (commit all of it)

Run in this order, each reading what the one before wrote:

```bash
python3 tools/make_snow_tiles.py
python3 tools/generate_hokkaido.py
python3 tools/generate_sapporo_art.py
python3 tools/generate_asahikawa_art.py
python3 tools/make_worldmap.py --pil
```

Expected, as measured in the prototype: 63 sprites change and nothing else in `assets/sprites/`:
the 22; `dirt-snow-autotile` and `gravel-snow-autotile` (8 each: every role but `center`);
`snow-path-autotile` (9); `heiwa-paving-autotile` and `ramen-alley-autotile` (8 each: every role but
`center`); plus `assets/map/world-map.png`. `config.json` and `tiled/` do not change. Any other diff is a
mistake.

### Docs

- `docs/generators-and-checks.md`, "House look: GuttyKreum": one paragraph after the sign-board one.
  Ground and recoloured pack tiles (`make_snow_tiles.py`): exact swaps of pack colours to sheet colours, the
  `snow` ramp, unlisted colours kept, a flat centre where the pack's is flat, the shrubs' crescent with its
  one dithered band; and that `generate_hokkaido.SNOW_FRINGE` and the Sapporo and Asahikawa art tools build
  on `snow-autotile_center`, with the run order above.
- `docs/landmarks-and-towns.md`, the Hokkaido **Art** bullet (about line 749): the fringe is swapped for the
  `snow` ramp's tones, its lightest being the snow ground's colour.

## Data and interfaces

None. No sprite key, tile name, size, anchor, `spriteMetadata` entry, `tileNames` entry, `tilePalette` slot,
manifest `tile_families` entry or map cell changes. `house_look.RAMPS` gains one key, `snow`.

## Tests

New `tools/tests/snow-tiles.test.js` (pure Node, `tools/png`; sheet colours read with the same walker as
`house-look.test.js`'s `sheets()`, copied into this file: do not edit that file or `test_game.js`, which
other open redraw tickets touch). Pairs are the table in Context, built from the nine roles.

1. **Form kept**: each of the 22 exists at its source's size, with `spriteMetadata[dst]` deep-equal to
   `spriteMetadata[src]` and `tileNames[dst] === dst`; every pixel's alpha equals the source's; every tile
   is 2x2 pixel-doubled.
2. **A swap, in the sheets' colours**: every drawn colour of the 22 and of the 18 `dirt-snow-autotile` /
   `gravel-snow-autotile` tiles is a sheet colour; a pixel whose colour differs from its source's is one of
   `a0bbc2 bfd2db bcd3de d1e2eb ecfaff fafcfd 949bb2`; every source pixel that is `080d16` or `1f1f3b` is
   unchanged; outside the shrubs, one source colour maps to one colour per table.
3. **Flat where the pack is, never elsewhere**: `snow-autotile_center` is only `ecfaff` and
   `ice-pond-autotile_center` only `bcd3de`; on each shrub and on the tree top no colour covers half the
   drawn pixels, and the shrub cap holds exactly `fafcfd` and `d1e2eb`.
4. **Joins**: no `dirt-snow` / `gravel-snow` tile holds `83af6f`, `508582` or `425faa`; the top row of
   their `edge-n`, the bottom row of `edge-s` and the left column of `edge-w` are entirely the colour of
   `snow-autotile_center` (measured: 64 of 64), and it is the commonest colour of `edge-e`'s right column;
   `heiwa-paving-autotile_edge-n`, `ramen-alley-autotile_edge-s` and `snow-path-autotile_edge-n` each
   contain that colour (so the tools were re-run in order); `generate_hokkaido.py`'s source text holds the
   three `SNOW_FRINGE` values above.

`house-look.test.js` already holds every `RAMPS` tone to the sheets, so it covers the new ramp unedited.

Then, from `gamev2/`:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py      # no DRIFT; only extract_city skipped (no Japanese font here)
python3 tools/sync_cities.py --check
```

**Looking at it** (PIL and `play.js render`; save to `/work/media/`, captioned; make the "before" images
before changing anything):

- `node tools/play.js render Asahikawa <png>` and `... Sapporo <png>`, before and after, cropped to the
  frozen river with its rocks, a dirt path and the rail corridor's gravel on snow, a road edge, Odori's
  snow path, trees and shrubs. Check by eye: no seam between the snow ground and the dirt / gravel fringe,
  the snow path, Heiwa-dori's paving and the ramen alley; the rocks and the tree are inked.
- One PIL scene of the tiles laid as a map would lay them (snow with its edge roles, a `dirt-snow` and a
  `gravel-snow` patch, an ice pond, a `road-plain_0_0` strip, trees, shrubs), before and after, and the
  same scene in the pack's grass, dirt and pond for comparison.

**Browser regression**: `tools/browser/README.md` (serve `gamev2/`, the shared headless Chrome,
`REGRESS_TIME_SCALE=2 PORT=8000 node tools/browser/regress.js`). It asserts no snow colour; run it, or say
in the summary that it could not be run. Also walk Sapporo and Asahikawa in the browser at a desktop and a
phone size and look at the screenshots.

Commit as `gamev2: <what changed, in plain words> (#285)`, and name Sapporo and Asahikawa in the summary
with the list of changed tiles.

## Risks and open questions

- **Other tickets regenerate the same files.** #355 edits `generate_hokkaido.py` (not the fringe lines);
  the Sapporo art tickets (#364 to #368) and any Asahikawa art ticket rewrite sprites that
  `generate_sapporo_art.py` / `generate_asahikawa_art.py` write, and all of them rewrite
  `assets/map/world-map.png`. After a rebase, re-run the five commands above rather than merging PNGs.
  Another ticket may also add a ramp to `house_look.RAMPS`: keep both lines.
- **The ground turns slightly cyan-white; the snow on sprites is still lilac-white** (`f2f5fb`, `c9d6ea` on
  roofs, sculptures, snowbanks) until #355 and the town tickets redraw them. Seen in the prototype renders
  and acceptable: both read as snow. Those tickets should take their snow from the `snow` ramp.
- **The three derived families keep their own arithmetic** (`snow_path` subtracts from the centre colour;
  the Asahikawa paving has its own greys), so they still hold colours outside the sheets. They follow the
  new ground and join it; redrawing them belongs to the Sapporo and Asahikawa art tickets (#289's split).
- **`ecfaff` is in one sheet only** (3036 px). It is still a sheet colour; the wider-used alternative
  (`e1e9ec`, six sheets) looked wrong in the rooms.
- No open question for the owner.
