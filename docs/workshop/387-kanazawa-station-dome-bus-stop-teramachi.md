# 387: Kanazawa's station dome, bus stop, Teramachi pieces and Chaya lane in the house look

Part 3 of 3 of #312. All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the tool's
half-size pixels (32 a cell), y from the top.

## Context

`tools/generate_kanazawa_art.py` draws fourteen sprites this ticket redraws in the GuttyKreum house look
("House look: GuttyKreum" in `docs/generators-and-checks.md`, helpers in `tools/house_look.py`):

| Key (`assets/sprites/<key>.png`) | Cells | Drawn by | Now: colours / not in a sheet |
|---|---|---|---|
| `kanazawa-station-dome_0_0` | 8x4 | `station_dome()` | 29 / 23, lit yellow `f6dc8c` `f2c66a` |
| `kanazawa-bus-stop_0_0` | 2x2 | `bus_stop()` | 21 / 11, glass at alpha 200 and 220 |
| `teramachi-stair_0_0` | 2x3, flat | `temple_stair()` | 11 / 10 |
| `teramachi-gate_0_0` | 3x3 | `temple_gate()` | 20 / 17 |
| `teramachi-hall_0_0` | 5x4 | `temple_hall()` | 33 / 30, lit yellow `f6dc8c` `f9c22e` |
| `chaya-stone-autotile_<role>` (9 roles) | 1x1 | `chaya_stone(role)` | 10 to 15 / all |

What is wrong with them: the tool's own palette (`ALU*`, `GRAN*`, `MOSSY_P`, `IBUSHI_P`, `CYPRESS`, `LEAF*`,
`WARM`, `LIT`), `polygon` / `line` shapes and a float `math.hypot` shell, the gate's and hall's roofs the flat
front trapezoid of `roof()`, light-blue translucent glass, a hall and ticket gates lit yellow, no ink
silhouette, flat faces.

Found while designing:

- **None of the fourteen is registered or placed**: no key is in `config.json`, `tiled/`, `src/` or another
  tool, and `check_generators.py` does not run this tool. So no room render, world map, `play.js` output or
  in-game `?tod=night` view changes; the pictures to look at are the tool's `--sheet` and `--scenes` (the
  `station` and `chaya` scenes and their `_night.png`). Rooms touched: none.
- `station_dome()` does not call `drum_pillar()`; it belongs to the Tsuzumi-mon (#385) and is not touched.
- #384 has landed (`save_png` leaves a PNG alone when its pixels are unchanged), so a rerun rewrites only these
  fourteen PNGs.
- Not sheet colours, though they look like them: the way-out green `3f9a6a` and the bus-sign blue `2f6fb5`.
- The design was prototyped: the builders in the appendix, run through the tool's own `build()`, `sheet()` and
  `scenes()`. Measured: dome 19 colours, bus stop 20, stair 13, gate 23, hall 23, lane tiles 5 to 7; every
  colour a sheet colour; no other sprite of the tool changed; the `castle`, `kenrokuen`, `katamachi` and
  `nagamachi` scenes pixel-equal. Before and after pictures are on the pull request
  (`387-sprites-before-after.png`, `387-station-scene-*.png`, `387-chaya-scene-*.png`).

## Approach

Replace the six builders' bodies with the appendix's code, as written. It follows the rules #385 and #386
set in this file:

1. Sheet colours only, from one new colour block (`S_*` steel and glass, `T_*` Teramachi's roofs and timber,
   `L_*` the lane) plus the file's `C_*`, `G_*` and `H_*` names. No `2b373c`, no black, no `f6dc8c` /
   `f2c66a` / `f9c22e`; `f3d890` only as a few highlight pixels.
2. Rectangles (`rect`), pixel access, `text`, `pane`, `disc`, `lantern_h`, `lead_hip`, `roof_tile`, `dots`
   only. No `polygon` / `ellipse` / `arc` / `line`, no `roof()`, `blob()`, `shade(im`, and no float maths:
   the dome's shell is whole-number `r2` comparisons.
3. `hl.outline(im)` last on the four standing sprites; the only translucent colour is `P_SHADE` (`2a3151`,
   alpha 90) painted by `cast()` after the outline (bus stop, gate).
4. Roofs seen from above: `lead_hip(..., pal=...)` with two new palettes in `LEAD_PAL`'s order, `T_MOSSY`
   (gate) and `T_IBUSHI` (hall). Glass is `pane()` or the dome's dark blues with a slanted glare; lamps are
   single `C_GILT` (`c6a663`) pixels.

| Sprite | What is drawn |
|---|---|
| Dome | The shell as a volume: four blues from the light (upper left) round to `2c2d51`, the low panes a zone darker, a pale glare band on a slant, the diamond grid lit / mid / shaded with it; rim in four steel tones, shaded east of x 170, bolted joints. Ring beam, louvred band, navy KANAZAWA board, canopy, sixteen bays of `pane()` glass with one gilt lamp each, four columns. The way in: dark hall, green way-out sign, steel ticket gates with a green mark, floor in three tones, four glass leaves, gilt tactile paving. |
| Bus stop | The shelter's roof from above: ribbed steel sheet in a coping, its front edge. Indigo BUS board with the thatched farmhouse, `pane()` glass back, timber bench, steel posts; the pole's round sign shaded across, the timetable; the roof's shade on the pavement. |
| Gate | A hipped `T_MOSSY` shingle roof from above with lichen specks; soffit and rafter ends, lintel, posts on stones, leaves folded back, name board in gilt on green, board fences with a coping and its shadow, paper lantern (unlit: paper tones and `H_EAVE`); the roof's shade on the way through. |
| Hall | A hipped `T_IBUSHI` tile roof from above, a plaster gable set in its front slope (west verge lit, east in shade, king post and tie), the porch's tile roof running out over the steps on two posts. Under it as before, redrawn in the `T_WD` ramp: bracket row, plaster band, four paper-and-lattice bays with daylight on a slant, the open doors on a dark hall with the five-coloured curtain and a seated Buddha in dim gold, veranda rail, stone footing, three steps, offertory box. |

**Flat on purpose** (ground the player walks on, as #386's path tiles and bridge are): the stair and the nine
lane tiles. The stair is opaque: lit nosings, treads, shaded risers, the cheek walls as lichened copings seen
from above, ink down both sides (x 0 and 63). The lane tiles keep `SLABS` and the gutter geometry (the outer
4 px of each side the role names), so they join exactly as now; one base colour covers 46 to 64% of a tile,
as the pack's ground does.

Keys, sizes, `PIECES` meta (doors, `solid`, `walk`, `lit`, `layer`) and `ROLES` do not change.

## Changes

- `tools/generate_kanazawa_art.py`
  - Add the appendix's colour block (`S_*` to `L_*`) directly above the `# ==== Station front` banner
    (line 436).
  - Replace `station_dome()` (439-533), `bus_stop()` (612-651, with `BUS_HOUSE` above it), `chaya_stone()`
    (1746-1782), `temple_stair()` (1785-1819, with `STAIR_W` / `STAIR_E` above it), `temple_gate()`
    (1825-1864) and `temple_hall()` (1871-1949) with the appendix's. `SLABS` (1741) stays; `FLAGS` (1743)
    becomes the appendix's.
  - Delete what is left unused, after `grep -w` shows no other use: `MOSSY_P`, `IBUSHI_P`, `CYPRESS`, and the
    whole lines `ALU, ALU_LO, ALU_DK`, `LEAF, ...`, `WARM, LIT`, `KAKI`, `GINKGO`. Leave partly used lines
    (`MOSS, MOSS_HI, ...`, `SOOT, SOOT_LO`) alone. Do not delete `WARM_HEX`.
  - Wording only, where the picture changed: the module docstring's lines for the six (16, 23, 59-65) and its
    house-look sentence (line 102: add "and the station front, Teramachi and the Chaya lane (#387)"); the six
    `PIECES` / `FAMILIES` descriptions (roofs "seen from above", the dome's hall "dim" not "lit", the altar
    "dim gold", the stair's "lichened copings").
  - Touch nothing else: `drum_pillar`, `tsuzumi_gate`, `chaya*`, `gold_shop`, `phono_museum`, `katamachi`
    and `nagamachi` builders, `lead_hip`, `scenes`.
- `assets/sprites/`: the fourteen PNGs above, rewritten by running the tool. `git status --short
  assets/sprites` must list exactly those fourteen; revert anything else.
- `tools/tests/kanazawa-art.test.js`: a `#387` line in the header comment and the six tests below, beside
  #386's.
- `docs/generators-and-checks.md`, the Kanazawa paragraph of "House look: GuttyKreum" (line 332): add "The
  station dome and bus stop, Teramachi's stair, gate and hall and the Chaya lane's nine tiles (#387) are drawn
  the same way: the gate and hall under hipped roofs seen from above, the dome's glass dark under a slanted
  glare; the stair and the lane tiles are flat."

No change to `config.json`, `tiled/`, `devhouse.world`, `assets/map`, `src/` or `check_generators.py`.

## Data and interfaces

None. Same keys, sizes and meta; `--manifest` output changes only in the description strings.

## Tests

In `tools/tests/kanazawa-art.test.js`, modelled on the #386 tests (same helpers `load`, `hex`, `sheets`,
`rebuild`). `STATION` = the fourteen keys with their cells; `STANDING4` = dome, bus stop, gate, hall.

1. `kanazawa art: the station and Teramachi pieces keep their sizes and are pixel-doubled, clear, opaque or the shade (#387)`:
   size is cells x 64; every 2x2 block one colour; alpha 0, 255, or 90 with `2a3151`; the stair and the nine
   tiles alpha 255 everywhere.
2. `kanazawa art: the station and Teramachi pieces use sheet colours only, 24 the standing four and 16 else, no lit yellow (#387)`:
   opaque colours all in `sheets()`; at most 24 for `STANDING4`, 16 for the stair and tiles; none of `f6dc8c
   f2c66a f9c22e 2b373c 000000`; `f3d890` under 3%; for `STANDING4` and the stair no colour on more than half.
3. `kanazawa art: the dome, bus stop, gate and hall are edged in ink, the stair inked down its sides (#387)`:
   for `STANDING4`, every opaque pixel 4-adjacent to a non-opaque pixel inside the image is `0a1627`; the
   stair's columns 0, 1, 126 and 127 are `0a1627` on every row.
4. `kanazawa art: the Chaya lane tiles join each other (#387)`: in each role, every pixel 8 or more from all
   the sides its name has equals `center`'s; and for each side `s` in its name, the 8-deep band on that side,
   positions 8 to 55 along it, equals `edge-<s>`'s.
5. `kanazawa art: the station and Teramachi builders draw with rectangles and pixels only (#387)`: the #386
   source scan over `station_dome`, `bus_stop`, `chaya_stone`, `temple_stair`, `temple_gate`, `temple_hall`,
   with `math.hypot` added to the banned calls.
6. `kanazawa art: generate_kanazawa_art.py rebuilds the committed station and Teramachi pieces (#387)`:
   `rebuild(Object.keys(STATION))` is empty. (The #385 test already holds the Tsuzumi-mon unchanged.)

The implementer runs, from `gamev2/`:

```bash
python3 tools/generate_kanazawa_art.py --sheet /tmp/387/before.png --scenes /tmp/387/before   # before editing
python3 tools/generate_kanazawa_art.py --sheet /tmp/387/after.png --scenes /tmp/387/after     # after
git status --short assets/sprites      # exactly the fourteen
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py      # no DRIFT: nothing here is placed, the world map is not rebuilt
python3 tools/sync_cities.py --check
```

Look at, before beside after: the sheet, `kanazawa_art_station.png`, `kanazawa_art_chaya.png` and their
`_night.png` (nothing in the six may read as lit; the halos at the dome's and hall's doors are the scene's
`lit` meta, unchanged); and compare the other four scenes' files with `cmp` (they must be identical). Save
the before/after pictures to `/work/media/`. The browser regression (`tools/browser/regress.js`) has nothing of
this to show, since no room places these sprites; run it or say it was not run. The summary names the stair
and the nine lane tiles as flat on purpose, and "rooms touched: none".

## Risks and open questions

- **Not seen in the game.** Nothing places these sprites, so the check is the tool's scenes only. They will
  be judged again when a Kanazawa room uses them.
- **Same file as #300 / #307 work.** Only the six builders, their constants and the description strings
  change; a conflict there is resolved by keeping both sides.
- **Borrowed helpers.** `pane`, `roof_tile`, `speck` and `P_SHADE` come from `generate_sendai_art.py`; a later
  change to them changes these sprites, and test 6 will say so.
- **Taste, for the reviewer of the pictures**: the lane is the pack's cool purple-grey (`a2a5b2`), not the old
  warm grey; the dome's glass is dark blue with one pale glare band, darkest at lower right; the gate and hall
  sit at 23 of 24 colours, so any added detail must reuse a colour.
- `lit` meta on the dome and hall is kept (the ticket keeps meta); if a later room shows a warm halo on dark
  glass at night, that is a `Glows` question for the ticket that places them.

## Appendix: the prototype's drawing code

As it goes into the tool (the colour block first; `SLABS` is the existing constant, shown for context).

```python
# ---- the station front's and Teramachi's colours (#387): every one a GuttyKreum sheet colour ----
S_HI, S_LT, S_PALE, S_MD, S_LO, S_DK = (rgb('fafcfd'), rgb('dae2e4'), rgb('bcc7cc'), rgb('a4b0b5'),
                                        rgb('848295'), rgb('575f79'))                    # steel
S_GLASS = [rgb(c) for c in ('4b6396', '425faa', '314b8e', '2c2d51')]     # the dome's glass, from the light round to the shade
S_GLARE, S_NAVY = rgb('7db9fa'), rgb('172459')
# two more roofs in LEAD_PAL's order: old shingles gone grey-green, and smoked silver-grey temple tiles
T_MOSSY = ([rgb(c) for c in ('395050', '4a6262', '7f9488', '506b6b', '5b7975')],
           [rgb(c) for c in ('4a6262', '506b6b', '97acaa', '5b7975', '668382')],
           [rgb(c) for c in ('2e4040', '395050', '5b7975', '4a6262', '506b6b')],
           rgb('5b7975'), rgb('7f9488'), rgb('395050'), rgb('2e4040'))
T_IBUSHI = ([rgb(c) for c in ('47485d', '575f79', 'a4b0b5', '646e86', '848295')],
            [rgb(c) for c in ('575f79', '646e86', 'bcc7cc', '848295', 'a4b0b5')],
            [rgb(c) for c in ('2a2636', '47485d', '848295', '575f79', '646e86')],
            rgb('848295'), rgb('bcc7cc'), rgb('575f79'), rgb('2a2636'))
T_WD, T_WD_HI, T_WD_LO, T_WD_DK, T_WD_DEEP = rgb('8e7366'), rgb('be9e8c'), rgb('7c5d56'), rgb('594b45'), rgb('3c3029')   # weathered cypress
L_FLAG, L_FLAG_B, L_ARRIS, L_WEAR, L_JOINT, L_SETT, L_GUTTER = (rgb('a2a5b2'), rgb('adb2c2'), rgb('bcc7cc'), rgb('949bb2'),
                                                                rgb('8689a6'), rgb('9594a9'), rgb('78768a'))   # the Chaya lane


def station_dome():
    im, d = canvas(8, 4)                 # 256 x 128; the doors are columns 3-4 (x 96-159)
    px = im.load()
    # ---- the shell: a low, wide cap of glass on a diamond grid of steel (a shallow
    # segment of a big circle, not a half round), in a heavy rim. r2 is twice the
    # distance from the circle's centre (127.5, 180), squared: whole numbers
    for y in range(4, 60):
        for x in range(256):
            r2 = (2 * x - 255) ** 2 + (2 * y - 360) ** 2
            if r2 > 352 * 352:
                continue
            turn = x + 3 * y                                      # low where the shell faces the light, upper left
            if r2 > 340 * 340:                                    # the rim: lit along its outside, dark against the glass
                k = 0 if r2 > 348 * 348 else (1 if r2 > 345 * 345 else (2 if r2 > 342 * 342 else 3))
                c = ((S_HI, S_LT, S_MD, S_LO) if x < 170 else (S_MD, S_MD, S_LO, S_DK))[k]
                if x % 16 == 8 and k in (1, 2):
                    c = S_DK                                      # its bolted joints
            elif (x + y) % 14 == 0 or (x - y) % 14 == 0:
                c = S_LT if turn < 170 else (S_MD if turn < 300 else S_LO)
            else:
                zone = 0 if turn < 150 else (1 if turn < 235 else (2 if turn < 330 else 3))
                if y > 49:
                    zone = min(3, zone + 1)                       # the low panes look into the hall
                if (x + 2 * y) // 13 % 8 == 0 and zone < 3:
                    c = S_GLARE if zone == 0 else S_GLASS[zone - 1]    # the sky slides across it on a slant
                else:
                    c = S_GLASS[zone]
            px[x, y] = c
    # ---- the ring beam it springs from
    rect(im, 0, 60, 255, 67, S_LT)
    rect(im, 0, 60, 255, 60, S_HI)
    rect(im, 0, 66, 255, 67, S_MD)
    rect(im, 250, 61, 255, 67, S_MD); rect(im, 250, 66, 255, 67, S_LO)
    for x in range(6, 252, 12):
        rect(im, x, 63, x, 63, S_LO)
    # ---- the concourse front: a louvred band with the name, a thin canopy, dark glass
    for y in range(68, 81):
        rect(im, 0, y, 255, y, (S_LO, S_PALE, S_LT)[(y - 68) % 3] if y > 68 else S_DK)   # the beam's shadow, then louvres
    rect(im, 88, 68, 167, 80, C_SOFFIT)
    rect(im, 89, 69, 166, 79, C_DARK); rect(im, 89, 69, 166, 69, C_DARK_LO)
    text(d, 'KANAZAWA', 128 - text_w('KANAZAWA') // 2, 71, S_HI)
    rect(im, 0, 81, 255, 84, S_LT)
    rect(im, 0, 81, 255, 81, S_HI); rect(im, 0, 84, 255, 84, S_LO)
    for k in range(16):
        x0 = k * 16
        pane(d, x0 + 2, 85, x0 + 15, 103)
        pane(d, x0 + 2, 105, x0 + 15, 123, step=11)
        rect(im, x0 + 2, 104, x0 + 15, 104, S_LO)                 # the transom
        rect(im, x0 + 2, 119, x0 + 15, 119, S_DK)
        rect(im, x0 + 8, 109, x0 + 8, 109, C_GILT)                # the hall's lamps, far inside
        rect(im, x0, 85, x0, 123, S_LT); rect(im, x0 + 1, 85, x0 + 1, 123, S_LO)
    for x in (0, 92, 160, 252):                                   # the columns
        rect(im, x, 68, x + 3, 123, S_LT)
        rect(im, x, 68, x, 123, S_HI); rect(im, x + 3, 68, x + 3, 123, S_LO)
    # ---- the way in: open on the dark concourse and its gate line
    rect(im, 96, 85, 159, 123, C_DARK)
    rect(im, 96, 85, 159, 89, C_SOFFIT)
    rect(im, 120, 86, 135, 88, H_GREEN); rect(im, 120, 86, 135, 86, H_GREEN_HI)     # the way-out sign
    rect(im, 125, 87, 130, 87, S_HI)
    for x in range(100, 158, 8):
        rect(im, x, 93, x + 1, 93, C_GILT)
    for x in range(101, 154, 11):                                 # ticket gates: steel, a green mark on each
        rect(im, x, 103, x + 6, 109, S_LO)
        rect(im, x, 103, x + 6, 103, S_LT); rect(im, x + 6, 104, x + 6, 109, S_DK)
        rect(im, x + 2, 105, x + 4, 106, H_GREEN_HI)
    rect(im, 96, 110, 159, 114, S_DK)                             # the floor, lighter toward the door
    rect(im, 96, 115, 159, 119, S_LO)
    rect(im, 96, 120, 159, 123, S_MD)
    for x0 in (96, 121, 130, 155):                                # the glass leaves, slid open
        rect(im, x0, 90, x0 + 4, 123, S_GLASS[2])
        for y in range(92, 122):
            if (y - 92) % 12 < 8:
                rect(im, x0 + 1 + (y - 92) % 12 // 4, y, x0 + 1 + (y - 92) % 12 // 4, y, S_GLASS[0])
        rect(im, x0 + 4, 90, x0 + 4, 123, S_DK)
    rect(im, 126, 85, 129, 123, S_LT)
    rect(im, 126, 85, 126, 123, S_HI); rect(im, 129, 85, 129, 123, S_LO)
    rect(im, 0, 124, 255, 127, S_LO)
    rect(im, 0, 124, 255, 124, S_MD)
    rect(im, 98, 124, 157, 127, C_GILT)                           # tactile paving at the doors
    for x in range(99, 157, 3):
        rect(im, x, 125, x, 125, G_ROPE_LO); rect(im, x + 1, 126, x + 1, 126, C_GILT_HI)
    hl.outline(im)
    return im


BUS_HOUSE = ((34, 34), (33, 35), (32, 36), (31, 37), (30, 38), (30, 38), (29, 39))   # y 21 on: a thatched roof


def bus_stop():
    im, d = canvas(2, 2)                 # 64 x 64
    px = im.load()
    # ---- the shelter's roof, seen from above: ribbed steel sheet in a coping, its front edge
    rect(im, 1, 8, 46, 15, S_MD)
    for x in range(5, 46, 6):
        rect(im, x, 9, x, 15, S_LO); rect(im, x + 1, 9, x + 1, 14, S_LT)
    rect(im, 1, 8, 46, 8, S_LT); rect(im, 1, 8, 1, 15, S_LT)
    rect(im, 45, 9, 46, 15, S_LO)
    rect(im, 1, 16, 46, 17, S_LO); rect(im, 1, 16, 46, 16, S_LT)
    rect(im, 1, 18, 46, 18, S_DK)
    # ---- the board under it: this is the Shirakawa-go bus, a thatched farmhouse on it
    rect(im, 4, 19, 43, 29, S_NAVY)
    rect(im, 5, 20, 42, 28, H_INDIGO); rect(im, 5, 20, 42, 20, S_NAVY)
    text(d, 'BUS', 8, 21, S_HI)
    for n, (x0, x1) in enumerate(BUS_HOUSE):
        rect(im, x0, 21 + n, x1, 21 + n, G_ROPE_LO)
        rect(im, x0, 21 + n, x0, 21 + n, G_ROPE)
        rect(im, x1, 21 + n, x1, 21 + n, C_TB)
    rect(im, 33, 25, 35, 27, S_LT)
    # ---- posts, the glass back (dark, a glare across it), the bench
    for x in (4, 41):
        rect(im, x, 30, x + 2, 60, S_LO)
        rect(im, x, 30, x, 60, S_LT); rect(im, x + 2, 30, x + 2, 60, S_DK)
    pane(d, 7, 30, 40, 44)
    rect(im, 23, 30, 23, 44, S_DK)
    rect(im, 7, 45, 40, 45, S_LO)
    rect(im, 9, 46, 38, 50, C_TB)
    rect(im, 9, 46, 38, 46, C_TB_HI); rect(im, 9, 48, 38, 48, C_TB_LO); rect(im, 9, 50, 38, 50, C_TB_DK)
    for x in (11, 35):
        rect(im, x, 51, x + 1, 60, S_DK)
    rect(im, 1, 61, 46, 62, S_LO); rect(im, 1, 61, 46, 61, S_MD)
    # ---- the stop's pole: a round sign, the timetable
    rect(im, 53, 18, 55, 60, S_LO)
    rect(im, 53, 18, 53, 60, S_LT); rect(im, 55, 18, 55, 60, S_DK)
    disc(d, 54, 10, 8, S_HI)
    disc(d, 54, 10, 7, H_INDIGO)
    disc(d, 54, 10, 5, S_HI)
    for y in range(3, 18):                                        # the ring and the face turn from the light
        for x in range(47, 62):
            if (x - 54) + (y - 10) >= 5 and px[x, y] == S_HI:
                px[x, y] = S_LT
            elif (x - 54) + (y - 10) < -4 and px[x, y] == H_INDIGO:
                px[x, y] = S_GLASS[1]
    rect(im, 50, 8, 58, 12, H_KAKI)                               # a bus
    rect(im, 50, 8, 58, 8, H_KAKI_HI)
    rect(im, 51, 9, 53, 10, C_DARK); rect(im, 55, 9, 57, 10, C_DARK)
    rect(im, 51, 13, 52, 13, S_NAVY); rect(im, 56, 13, 57, 13, S_NAVY)
    rect(im, 48, 24, 60, 42, S_HI)
    rect(im, 59, 28, 60, 42, S_LT); rect(im, 48, 42, 60, 42, S_MD)
    rect(im, 48, 24, 60, 27, H_INDIGO); rect(im, 48, 24, 60, 24, S_GLASS[1])
    for y in range(30, 41, 3):
        rect(im, 50, y, 57, y, S_LO)
    rect(im, 51, 59, 57, 62, S_DK); rect(im, 51, 59, 57, 59, S_LO)
    hl.outline(im)
    cast(im, 52, [(8, 39)] * 8)                                   # the roof's shade on the pavement under it
    return im


SLABS = ((0, 0, 18, 13), (19, 0, 31, 8), (19, 9, 31, 20),        # x0, y0, x1, y1: one cell of flags,
         (0, 14, 9, 31), (10, 14, 18, 20), (10, 21, 31, 31))     # no two alike, no course lines
FLAGS = (L_FLAG, L_FLAG_B, L_FLAG, L_FLAG, L_FLAG_B, L_FLAG)


def chaya_stone(role):
    """The Chaya lane: big grey stone flags of uneven length, fitted close
    (thin joints to their south and east, a worn arris lit along their north),
    a gutter of small setts on the sides the role names."""
    im = Image.new('RGBA', (32, 32), CLEAR)
    px = im.load()
    for i, (x0, y0, x1, y1) in enumerate(SLABS):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x == x1 or y == y1:
                    c = L_JOINT
                elif y == y0 and (x + i) % 9 < 6:
                    c = L_ARRIS                                   # a worn arris
                elif h3(x, y, 11) < 6:
                    c = L_WEAR
                elif h3(x, y, 23) < 4:
                    c = L_FLAG_B if FLAGS[i] == L_FLAG else L_FLAG
                else:
                    c = FLAGS[i]
                px[x, y] = c
    tail = '' if role == 'center' else role.split('-')[-1]
    for y in range(32):
        for x in range(32):
            a = min(y if 'n' in tail else 99, 31 - y if 's' in tail else 99)
            b = min(x if 'w' in tail else 99, 31 - x if 'e' in tail else 99)
            m = min(a, b)
            if m > 3:
                continue
            along = x if a <= b else y
            if m == 3:
                c = L_GUTTER                                      # the gutter's shadow line
            elif m == 0:
                c = L_JOINT
            else:
                c = L_GUTTER if along % 4 == 3 else (L_JOINT if (along // 4) % 2 else L_SETT)
            px[x, y] = c
    return im


STAIR_W = (hl.INK, G_ST_LT, G_ST, G_ST, G_ST, G_ST_LO, G_ST_DK)  # the west cheek wall's coping, x 0 on
STAIR_E = (G_ST_LT, G_ST, G_ST, G_ST, G_ST_MD, G_ST_LO, hl.INK)  # the east one's, x 57 on


def temple_stair():
    im, d = canvas(2, 3)                 # 64 x 96, flat: eight treads; tiles north-south
    px = im.load()
    for y in range(96):
        t, yy = y // 12, y % 12
        for x in range(64):
            if x < 7 or x > 56:                                   # the cheek walls from above: copings, lichen on them
                u = x if x < 7 else x - 57
                c = (STAIR_W if x < 7 else STAIR_E)[u]
                if 1 <= u <= 5 and yy == (5 if x < 7 else 11):
                    c = G_ST_LO                                   # a joint
                elif 2 <= u <= 4 and speck(x // 2, y // 2, 4) < 34:
                    c = G_LICHEN if (x + y) % 2 == 0 and speck(x, y, 9) < 50 else (
                        G_LICHEN_DK if speck(x, y, 3) < 22 else G_LICHEN_LO)
                px[x, y] = c
                continue
            joint = (x - 7 + t * 9) % 17 == 0
            if yy == 0:
                c = G_ST_HI                                       # the nosing, lit
            elif yy <= 6:
                c = G_ST_MD if joint else (G_ST_LT if yy == 1 else G_ST)
                if speck(x, y, 6) < 5:
                    c = G_ST_MD
            elif yy == 7:
                c = G_ST_MD
            elif yy < 11:
                c = G_ST_DK if joint else G_ST_LO                 # the riser, in shade
            else:
                c = G_ST_DK
            if x in (7, 8):                                       # the west wall's shade down the treads
                c = G_ST_LT if yy == 0 else (G_ST_MD if yy <= 7 else G_ST_DK)
            if x in (7, 8, 9) and yy in (5, 6, 7) and speck(x, y, 2) < 70 or x in (55, 56) and yy in (6, 7):
                c = G_LICHEN_DK if x == 9 or yy == 7 else G_LICHEN_LO      # moss in the corners of the treads
            px[x, y] = c
    for x, y, c in ((18, 5, H_RED), (40, 30, G_ROPE), (27, 52, H_KAKI), (46, 76, H_RED), (14, 88, G_ROPE)):
        rect(im, x, y, x + 1, y, c)                               # fallen leaves
    return im


def temple_gate():
    im, d = canvas(3, 3)                 # 96 x 96; you walk through column 1
    # ---- the board fences either side
    for x0, x1 in ((0, 20), (75, 95)):
        rect(im, x0, 60, x1, 90, T_WD_LO)
        for x in range(x0, x1 + 1, 4):
            rect(im, x, 60, x, 90, T_WD_DK)
            rect(im, x + 1, 61, x + 1, 90, T_WD)
        rect(im, x0, 57, x1, 59, T_WD_DK); rect(im, x0, 57, x1, 57, T_WD_HI)
        rect(im, x0, 60, x1, 60, T_WD_DEEP)                       # the coping's shadow
        rect(im, x0, 74, x1, 74, T_WD_DK)
        rect(im, x0, 91, x1, 95, G_ST_LO); rect(im, x0, 91, x1, 91, G_ST)
        for x in range(x0 + 7, x1, 12):
            rect(im, x, 92, x, 95, T_WD_DK)
    # ---- under the eave: the soffit in shade, bracket blocks, the lintel, the tie beam
    rect(im, 5, 39, 90, 41, C_SOFFIT)
    for x in (18, 32, 46, 60, 74):
        rect(im, x, 39, x + 3, 41, T_WD_LO); rect(im, x, 39, x, 41, T_WD)
    rect(im, 16, 42, 79, 49, T_WD)
    rect(im, 16, 42, 79, 42, T_WD_DK)                             # the eave's shadow on it
    rect(im, 16, 43, 79, 43, T_WD_HI); rect(im, 16, 48, 79, 49, T_WD_DK)
    rect(im, 75, 43, 79, 49, T_WD_LO)
    rect(im, 24, 54, 71, 56, T_WD_LO); rect(im, 24, 56, 71, 56, T_WD_DK)
    # ---- posts on their stones, the leaves folded back
    for x0 in (21, 68):
        rect(im, x0, 44, x0 + 6, 93, T_WD)
        rect(im, x0, 44, x0, 93, T_WD_HI); rect(im, x0 + 5, 44, x0 + 6, 93, T_WD_LO)
        rect(im, x0, 50, x0 + 6, 50, T_WD_DK)                     # the lintel's shadow
        rect(im, x0 - 1, 90, x0 + 7, 95, G_ST); rect(im, x0 - 1, 90, x0 + 7, 90, G_ST_LT)
        rect(im, x0 - 1, 94, x0 + 7, 95, G_ST_LO); rect(im, x0 + 6, 91, x0 + 7, 93, G_ST_LO)
    for x0 in (28, 63):
        rect(im, x0, 57, x0 + 4, 92, T_WD_DK)
        rect(im, x0 + 2, 59, x0 + 2, 91, T_WD_LO)
        rect(im, x0, 57, x0 + 4, 57, T_WD_DEEP)
        rect(im, x0 + 3, 76, x0 + 3, 76, C_GILT)
    # ---- the shingled roof, hipped, seen from above; moss where the rain sits
    lead_hip(im, 1, 94, 12, 35, 20, 8, pal=T_MOSSY)
    for x, y in ((12, 32), (26, 24), (40, 30), (56, 20), (70, 31), (84, 33), (48, 34), (22, 34),
                 (33, 27), (62, 26), (76, 28), (18, 29), (52, 31), (8, 34), (88, 34)):
        dots(im, ((x, y), (x + 1, y)), G_LICHEN if x < 50 else G_LICHEN_LO)
        dots(im, ((x + 1, y + 1),), G_LICHEN_LO if x < 50 else T_MOSSY[0][3])
    # ---- the temple's name board, a paper lantern on the post
    rect(im, 39, 43, 56, 53, T_WD_DK)
    rect(im, 40, 44, 55, 52, T_MOSSY[0][0]); rect(im, 40, 44, 55, 44, T_MOSSY[2][0])
    for x in (43, 48, 52):
        rect(im, x, 46, x + 1, 50, C_GILT)
    lantern_h(d, 77, 50, 7, 12, H_PAPER, H_PAPER_HI, H_REED, mark=H_EAVE)
    hl.outline(im)
    cast(im, 58, [(34, 61)] * 4)                                  # the roof's shade on the way through
    return im


def temple_hall():
    """A Teramachi temple's main hall: a great hipped roof of smoked tiles seen
    from above, a gable in its front slope and the porch's roof running out
    over the steps; weathered timber and paper, the doors open on the altar's
    dim gold, an offertory box at the head of the stone steps."""
    im, d = canvas(5, 4)                 # 160 x 128; the door is column 2 (x 64-95)
    px = im.load()
    tile, tile_lit, tile_sh = T_IBUSHI[:3]
    # ---- the hall: the eave's underside in shade, bracket blocks, a plaster frieze
    rect(im, 10, 54, 149, 111, T_WD_LO)
    rect(im, 6, 54, 153, 56, C_SOFFIT)
    rect(im, 10, 57, 149, 63, T_WD_DEEP)
    for x in range(14, 148, 8):
        rect(im, x, 59, x + 3, 62, T_WD); rect(im, x, 59, x + 3, 59, T_WD_HI)
    rect(im, 10, 64, 149, 64, T_WD_DK)
    plaster(im, 12, 65, 147, 71, east=8)
    rect(im, 10, 72, 149, 73, T_WD); rect(im, 10, 74, 149, 74, T_WD_DK)
    for x0, x1 in ((12, 33), (36, 57), (102, 123), (126, 147)):   # paper behind lattice, the daylight across it on a slant
        rect(im, x0 + 1, 75, x1 - 1, 103, G_PAPER)
        for y in range(76, 104):
            rect(im, x0 + 1, y, min(x1 - 1, x0 + 10 - (y - 76) // 3), y, G_PAPER_HI)
            rect(im, max(x0 + 1, x1 - 2 - (y - 76) // 4), y, x1 - 1, y, G_PAPER_LO)
        rect(im, x0 + 1, 75, x1 - 1, 75, G_PAPER_LO)              # the beam's shade
        for x in range(x0 + 4, x1 - 1, 4):
            rect(im, x, 75, x, 103, T_WD_LO)
        for y in range(80, 103, 5):
            rect(im, x0 + 1, y, x1 - 1, y, T_WD_LO)
        rect(im, x0 + 1, 104, x1 - 1, 107, T_WD_DK)
    rect(im, 142, 72, 149, 111, T_WD_DK)
    # ---- the open doors: the dark hall, the five-coloured curtain, the altar in dim gold
    rect(im, 60, 72, 99, 111, C_SOFFIT)
    rect(im, 62, 74, 97, 111, C_DARK)
    rect(im, 71, 85, 88, 101, G_ROPE_LO)
    rect(im, 73, 87, 86, 99, C_SOFFIT)
    for n, (x0, x1) in enumerate(((78, 81), (77, 82), (76, 83), (76, 83), (77, 82), (78, 81), (77, 82), (76, 83), (75, 84), (75, 84))):
        rect(im, x0, 88 + n, x1, 88 + n, C_GILT)                  # the Buddha, seated
        rect(im, x1, 88 + n, x1, 88 + n, G_ROPE_LO)
    rect(im, 78, 89, 79, 89, G_PAPER_HI)
    rect(im, 73, 98, 86, 99, G_ROPE_LO); rect(im, 73, 98, 86, 98, C_GILT)
    for x in (67, 92):                                            # a candle either side
        rect(im, x, 95, x, 101, G_PAPER); rect(im, x, 94, x, 94, C_GILT); rect(im, x, 93, x, 93, G_PAPER_HI)
    for i, c in enumerate((rgb('8f72b6'), G_PAPER, H_RED, C_GILT, H_GREEN)):
        rect(im, 62 + i * 7, 74, 68 + i * 7, 79, c)
    rect(im, 97, 74, 97, 79, rgb('8f72b6'))
    rect(im, 62, 80, 97, 80, C_SOFFIT)
    for x0 in (62, 93):                                           # the leaves folded back
        rect(im, x0, 81, x0 + 4, 111, T_WD_DK); rect(im, x0 + 2, 83, x0 + 2, 110, T_WD_LO)
    for x in (10, 34, 58, 100, 124, 148):                         # the posts
        rect(im, x, 60, x + 1, 111, T_WD); rect(im, x, 60, x, 111, T_WD_HI)
    # ---- the veranda, its rail, the stone it stands on
    rect(im, 4, 99, 58, 99, T_WD); rect(im, 101, 99, 155, 99, T_WD)
    for x in list(range(4, 59, 9)) + list(range(101, 156, 9)):
        rect(im, x, 99, x, 107, T_WD)
    rect(im, 4, 108, 155, 112, T_WD); rect(im, 4, 108, 155, 108, T_WD_HI)
    rect(im, 4, 113, 155, 115, T_WD_DK)
    rect(im, 6, 116, 153, 123, G_ST_LO)
    for x in (8, 32, 56, 98, 122, 146):
        rect(im, x, 116, x + 5, 123, G_ST_MD); rect(im, x, 116, x + 5, 116, G_ST_LT)
    rect(im, 4, 124, 155, 127, G_ST_MD); rect(im, 4, 124, 155, 124, G_ST_LT)
    rect(im, 4, 127, 155, 127, G_ST_LO)
    for i, y in enumerate((110, 116, 122)):                       # the steps
        w = 2 * i
        rect(im, 60 - w, y, 99 + w, y + 5, G_ST)
        rect(im, 60 - w, y, 99 + w, y, G_ST_HI); rect(im, 60 - w, y + 4, 99 + w, y + 5, G_ST_LO)
        rect(im, 98 + w, y + 1, 99 + w, y + 3, G_ST_MD)
    rect(im, 69, 101, 90, 110, T_WD)                              # the offertory box
    rect(im, 69, 101, 90, 101, T_WD_HI)
    for x in range(71, 90, 3):
        rect(im, x, 102, x, 105, C_SOFFIT)
    rect(im, 69, 107, 90, 110, T_WD_LO)
    # ---- the roof, hipped, seen from above; a plaster gable in its front slope
    lead_hip(im, 1, 158, 14, 50, 42, 12, pal=T_IBUSHI)
    for i in range(19):
        y, w = 32 + i, i * 3 // 2 + 2
        rect(im, 80 - w, y, 79 + w, y, tile[0] if i < 3 else C_PL)
        rect(im, 80 - w, y, 82 - w, y, tile_lit[2])               # the verges: the west lit, the east in shade
        rect(im, 77 + w, y, 79 + w, y, tile_sh[0])
        if i >= 3:
            rect(im, 83 - w, y, 83 - w, y, C_PL_SH)
            rect(im, 80, y, 76 + w, y, C_PL_LO)
    rect(im, 79, 37, 80, 50, T_WD_DK)                             # its king post and tie
    rect(im, 68, 45, 91, 45, T_WD_DK)
    # ---- the porch's roof, running out over the steps below the eave
    for y in range(51, 60):
        for x in range(49, 111):
            c = roof_tile(x, y - 51, tile)
            px[x, y] = tile_lit[2] if x < 51 else (tile_sh[0] if x > 108 else c)
    rect(im, 49, 60, 110, 60, tile[2]); rect(im, 49, 61, 110, 61, T_IBUSHI[5]); rect(im, 49, 62, 110, 62, T_IBUSHI[6])
    for x0 in (55, 102):                                          # the porch's posts
        rect(im, x0, 63, x0 + 2, 109, T_WD)
        rect(im, x0, 63, x0, 109, T_WD_HI); rect(im, x0 + 2, 63, x0 + 2, 109, T_WD_LO)
        rect(im, x0, 63, x0 + 2, 63, T_WD_DK)
    hl.outline(im)
    return im
```
