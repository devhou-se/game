# Design: San Franbourne's airport sprites and plane pictures in the house look (#332, part 5 of 5 of #292)

## Context

`gamev2/tools/generate_sanfranbourne_art.py` draws, after the `sfb-*` sprites that #322 and #328 redrew,
the eleven `airport-*` sprites (wall, window, gate, board, seats, security, xray, checkin, bar, trolley,
carpet) and the two flight pictures `plane-interior` and `plane-sky`. They were drawn before the house
look (`docs/generators-and-checks.md`, "House look: GuttyKreum"):

- Colours that no GuttyKreum sheet has: window 33, gate 11, board 3, seats 5, security 1, xray 2,
  checkin 2, bar 8, carpet 3, `plane-interior` 12, `plane-sky` 1,859 (float gradients).
- Lit things: sky-blue window glass, a glowing jet-bridge door, amber LED rows (`ffaa28`), a lamp strip
  `fff4c8`, lime status lights `78e66e`.
- Flat faces with an ink outline, drawn with `rounded_rectangle`, `ellipse`, `arc`, `polygon` and slanted
  `line`, which move by a pixel between Pillow versions (`plane_interior` already has one column filled by
  hand because of that, #230).

Outcome: the same 13 keys at the same sizes and anchors, redrawn in shape and shading: sheet colours only,
the pack's navy silhouette, light from the upper left, dark glass with a slanted glare, nothing lit (lamps
and lettering in the unlit gold `c6a663`, a signal that is on in the pack's green `83af6f`), integer
drawing only. Only `HanedaAirport` and `SanFranbourneAirport` place the sprites (one template,
`generate_airports.py`); the pictures are the flight cutscene (`src/AirTravel.js`).

A design-stage prototype drew all 13, rendered both rooms and flew the flight in Chromium at 1280x720
and 390x844 (images on the ticket: `332-sprites-before-and-prototype.png`,
`332-haneda-before-and-prototype.png`, `332-flight-before-and-prototype.png`,
`332-flight-prototype-phone.png`). It is not in the repository; the code under Changes is the prototype,
verbatim.

## Approach

**Replace one block of the tool** (from the `the airports` header to the line before `SPRITES`, lines
1367-1703 on master) with the block below, and leave `SPRITES`, `FLAT`, `LOOK_UP`, `PICTURES`,
`save_png`, `main()` and every `sfb-*` builder alone. Reuse what #322 and #328 left in the file: `R`,
`cast`, `orb`, `disc`, `plane_icon`, `label`, the `P_*` palette, `T_GLASS_LO`, `pane` (from
`generate_sendai_art`) and `outline` / `NAVY` (from `generate_hokkaido`). New names are prefixed `A_`
and are added only for sheet colours the file does not have yet. Not used, on purpose: `foliage`,
`roof_tile`, `flat_roof`, `glaze`, `repaint` (nothing here has a roof or leaves, and it is a redraw, not
a recolour), and `tools/house_look.py` (this file draws through `ImageDraw` on `generate_hokkaido.canvas`).

**Decisions**

- **Silhouette `172459`** (`outline(im, NAVY)`), not the ink `0a1627` the `sfb-*` sprites keep. The
  ticket says navy, and these sprites only ever stand in the two halls beside the station kit, which #327
  outlines in `172459`; they never share a room with an `sfb-*` sprite. The wall, window, gate, board
  and carpet fill their cells and get no outline, as now; the gate, board and window frame carry a
  `172459` or `47485d` border of their own.
- **Nothing is lit.** Screens are off: `pane()` glass, or `1b1e2a` with a `2c2d51` glare for the
  departures board, whose rows are 1-px bars (gold time, pale destination, green or red status). The
  window shows a parked airliner's tail dimly *behind* the glass (`behind_glass` paints only pixels that
  are still the pane's plain `2c2d51`, so the glare and the shaded head stay in front). The jet bridge is
  a dark bellows narrowing to the aircraft's door.
- **The cabin's window post stays hand-filled.** Each window is built a row at a time from three inset
  tables (frame, reveal, hole); the hole loop never touches the middle column `cx`, and that column is
  then written a pixel at a time (`px[cx, yy] = P_S2`, rows 19-47). No `rounded_rectangle`, mask image
  or flood fill is involved anywhere in the picture, so there is nothing for a Pillow version to change.
  `WINDOW_BAND`, `WINDOW_STEP`, the first window at x = 13, the 13 holes, `CABIN_W/H` and the seat line
  (`AirTravel.SEAT_LINE`) are unchanged.
- **`plane-sky` is six flat hours, and the runtime sky moves with it.** The picture was a float gradient
  between the six stops of `AirTravel.SKY`, and a test (#220) holds the picture's top row and sea to
  `AirTravel.skyAt`. A gradient cannot be sheet-only, so: the six stops become sheet colours, in the tool
  and in `src/AirTravel.js` together; the picture paints each stop as a flat panel of six bands, panels
  meeting on one dithered column; the test samples the picture at the stops. "The colours are the stops
  `plane-sky.png` was painted from" stays true. The game does not draw the picture (it paints the bands
  itself), so what a player sees of this is a slightly pinker sunset and a wine-coloured dusk
  (`332-flight-before-and-prototype.png`).
- **Dead names go.** With this block replaced, nothing uses the pre-house-look constants on lines 86-95
  (`MUSTARD` … `LED`), `box()`, `WOOD_HI` (line 1197) or any `generate_hokkaido` import except
  `rgb, canvas, outline, CLEAR, INK, NAVY`. Delete them; `grep` each name first and keep any that still
  has a user.

**Drawing rules** (the block follows them; keep to them in any adjustment)

- Every colour is a named sheet colour. Nothing computed at run time.
- `d.rectangle` through `R`, `d.point`, pixel writes and integer maths only. Two exceptions, kept from
  #328: calls to `plane_icon` (four small polygons) and `label` (1-bit PressStart2P).
- `lit(base, hi, lo)`: top row and left column `hi`, then bottom row and right column `lo`. A top or lip
  casts one darker row on what is under it.
- Standing furniture: draw, `outline(im, NAVY)`, then `cast()` (`2a3151` at alpha 90 on pixels still
  clear). Keep 1 px clear round the drawing so the outline fits the canvas.
- At most 24 opaque colours a sprite (the bar is at 24).

## Changes

### `gamev2/tools/generate_sanfranbourne_art.py`

1. Imports and dead names as above. Module docstring: add a paragraph after the #328 one ("The airport
   kit and the two flight pictures (#332) are in the house look: sheet colours, a `172459` silhouette,
   dark glass, unlit gold; the wall and the carpet are flat on purpose; `plane-sky` is the six hours of
   `AirTravel.SKY` as flat panels"). The first paragraph's "1px ink outline" stays true of `sfb-*`.
2. Replace lines 1367-1703 with:

```python
# ------------------------------------------------------------------------------ the airports (#332)
# The terminal kit and the two flight pictures, in the house look: GuttyKreum sheet
# colours only, the pack's navy 172459 for the silhouette, light from the upper
# left, dark glass with a slanted glare, lamps and lettering in the pack's unlit
# gold, a signal that is on in its green. Rectangles, points and integer maths only
# (plane_icon and label apart).
A_S2 = rgb('bcc7cc')                                         # the steel between P_W1 and P_S2
A_WALL, A_WALL_LO = P_CREAM, P_SKIN_LO                       # e4cecc, d7b6ab
A_SKY_HI, A_SKY = rgb('7db9fa'), rgb('588cc6')
A_PANEL, A_PANEL_HI = rgb('1b1e2a'), rgb('3c3a4c')           # a screen that is off; its rules
A_GO, A_GO_HI = P_G1, P_G_HI                                 # 83af6f, 93c297
A_CASE_HI, A_CASE, A_CASE_LO = rgb('93c297'), rgb('6c8e7f'), rgb('506b6b')
A_SEAT_HI, A_SEAT, A_SEAT_LO = rgb('aa4d31'), rgb('904a37'), rgb('5b283b')
A_RUG_HI, A_RUG, A_RUG_LO = rgb('556a96'), rgb('50577a'), rgb('3c3f79')
A_JET_HI, A_JET, A_JET_LO, A_FIN = rgb('8085b1'), rgb('656e92'), rgb('50577a'), rgb('83374f')
A_TIMBER = rgb('7f513b')


def lit(d, x0, y0, x1, y1, base, hi, lo):
    """A face lit from the upper left: top row and left column hi, bottom row and right column lo."""
    R(d, x0, y0, x1, y1, base)
    R(d, x0, y0, x1, y0, hi); R(d, x0, y0, x0, y1, hi)
    R(d, x0, y1, x1, y1, lo); R(d, x1, y0, x1, y1, lo)


def air_wall(d, w):
    """The terminal's back wall across a tile w wide: a cornice and the row of shadow
    under it, cream panels a cell wide and two high, a skirting."""
    R(d, 0, 0, w - 1, 63, A_WALL)
    R(d, 0, 0, w - 1, 0, P_W1); R(d, 0, 1, w - 1, 3, P_S2); R(d, 0, 4, w - 1, 4, P_S3)
    R(d, 0, 5, w - 1, 5, A_WALL_LO)
    R(d, 0, 30, w - 1, 30, A_WALL_LO); R(d, 0, 31, w - 1, 31, P_W)
    for x in range(0, w, 32):
        R(d, x, 6, x, 29, P_W); R(d, x, 32, x, 55, P_W)
        R(d, x + 31, 6, x + 31, 30, A_WALL_LO); R(d, x + 31, 32, x + 31, 55, A_WALL_LO)
    R(d, 0, 55, w - 1, 55, A_WALL_LO)
    R(d, 0, 56, w - 1, 56, P_S2); R(d, 0, 57, w - 1, 62, P_S3); R(d, 0, 63, w - 1, 63, P_S4)


def airport_wall():
    im, d = canvas(1, 2)                 # 32 x 64
    air_wall(d, 32)
    return im


def behind_glass(im, x0, y0, x1, y1, c):
    """Paint c where the glass is its plain dark: the glare and the shaded head stay in front."""
    px = im.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[x, y] == P_GLASS:
                px[x, y] = c


def airport_window():
    im, d = canvas(2, 2)                 # 64 x 64: the apron at night through the glass
    air_wall(d, 64)
    R(d, 3, 10, 60, 52, P_S5)
    lit(d, 4, 11, 59, 51, P_S2, P_W, P_S3)
    R(d, 4, 12, 4, 51, P_W1)
    R(d, 5, 50, 58, 50, P_W1)                                            # the sill
    R(d, 4, 53, 61, 53, A_WALL_LO)                                       # ...and its shadow on the wall
    pane(d, 6, 13, 30, 49, 9); pane(d, 33, 13, 57, 49, 9)
    R(d, 31, 12, 31, 49, P_S2); R(d, 32, 12, 32, 49, P_S3)               # the mullion
    # a parked airliner's tail and rear fuselage, dim behind the glass
    for y in range(17, 34):                                              # the fin, raked back
        behind_glass(im, 6 + (y - 17) * 5 // 16, y, 13 + (y - 17), y, A_FIN)
    for x in range(24, 56, 4):                                           # its windows, first: the hull goes round them
        behind_glass(im, x, 35, x, 35, T_GLASS_LO)
    behind_glass(im, 6, 33, 57, 33, A_JET_HI)
    behind_glass(im, 6, 34, 57, 38, A_JET)
    behind_glass(im, 6, 39, 54, 40, A_JET_LO)
    behind_glass(im, 6, 44, 57, 49, A_PANEL_HI)                          # the apron
    for x in range(7, 57, 6):
        behind_glass(im, x, 46, x + 2, 46, P_GOLD_LO)                    # the taxi line
    return im


def airport_gate():
    im, d = canvas(2, 2)                 # 64 x 64: the jet bridge door
    air_wall(d, 64)
    R(d, 2, 7, 61, 22, P_NAVY)                                           # the sign
    lit(d, 3, 8, 60, 21, P_BLUE, P_BLUE_HI, P_NAVY)
    plane_icon(d, 15, 14, P_W)
    label(d, 43, 11, 'GATE', P_GOLD)
    R(d, 7, 24, 56, 63, P_NAVY)                                          # the portal
    lit(d, 8, 25, 55, 63, P_S2, P_W, P_S3)
    for i in range(7):                   # the bridge: bellows narrowing away to the aircraft door
        R(d, 11 + i * 2, 28 + i, 52 - i * 2, 63, (P_S5, P_S6)[i % 2])
    R(d, 25, 35, 38, 63, P_S6)
    R(d, 26, 36, 37, 54, P_W1); R(d, 26, 36, 37, 36, P_W); R(d, 37, 37, 37, 54, P_S2)   # the aircraft's door
    R(d, 28, 39, 35, 54, P_NAVY); R(d, 29, 40, 34, 54, P_W1)
    pane(d, 30, 42, 33, 46, 5)
    R(d, 30, 50, 31, 50, P_S3)                                           # its handle
    for y in range(55, 64):                                              # the floor, widening toward you
        k = (y - 55) * 13 // 8
        R(d, 25 - k, y, 38 + k, y, A_RUG)
        d.point((25 - k, y), fill=P_GOLD); d.point((38 + k, y), fill=P_GOLD_LO)
    R(d, 25, 55, 38, 55, A_RUG_LO)
    return im


def airport_board():
    im, d = canvas(2, 2)                 # 64 x 64: the departures board, on the wall
    air_wall(d, 64)
    R(d, 3, 9, 60, 52, P_NAVY)
    lit(d, 4, 10, 59, 51, P_S4, P_S3, P_S5)
    R(d, 6, 12, 57, 49, A_PANEL)
    for k in (20, 44):                                                   # a glare across the dark screen
        for t in range(23):
            d.point((k + t - 11, 49 - t), fill=P_GLASS)
    R(d, 6, 12, 57, 24, P_BLUE); R(d, 6, 12, 57, 12, P_BLUE_HI); R(d, 6, 24, 57, 24, P_NAVY)
    plane_icon(d, 18, 18, P_GOLD)
    for x in range(32, 56, 4):                                           # DEPARTURES, too small to read
        R(d, x, 16, x + 2, 16, P_W)
    for x in range(32, 48, 4):
        R(d, x, 20, x + 2, 20, A_SKY_HI)
    for i in range(4):
        y = 28 + i * 6
        R(d, 8, y, 13, y, P_GOLD)                                        # the time
        R(d, 17, y, 17 + (22, 16, 26, 14)[i], y, P_W1)                   # where to
        R(d, 48, y, 55, y, P_RED_HI if i == 2 else A_GO)                 # on time / delayed
        if i < 3:
            R(d, 7, y + 3, 56, y + 3, A_PANEL_HI)
    R(d, 4, 53, 61, 53, A_WALL_LO)                                       # its shadow on the wall
    return im


def airport_seats():
    im, d = canvas(3, 1)                 # 96 x 32: a bank of lounge seats, facing you
    lit(d, 2, 26, 93, 28, P_S4, P_S3, P_S5)                              # the beam
    for x in range(4, 92, 15):
        lit(d, x, 4, x + 12, 17, P_BLUE_HI, A_SKY, P_BLUE)               # the back
        R(d, x + 2, 9, x + 10, 9, P_BLUE)                                # the seam under the headrest
        R(d, x, 18, x + 12, 22, A_SKY); R(d, x, 18, x + 12, 18, A_SKY_HI)   # the cushion, lit from above
        R(d, x, 23, x + 12, 25, P_BLUE)                                  # ...and its front edge
    for x in range(2, 94, 15):                                           # the armrests
        R(d, x, 15, x + 1, 24, P_S2); R(d, x, 15, x + 1, 15, P_W1); R(d, x + 1, 16, x + 1, 24, P_S3)
    for x in (6, 87):
        R(d, x, 29, x + 1, 30, P_S5)
        R(d, x - 2, 30, x + 3, 30, P_S5)
    outline(im, NAVY)
    cast(im, [(8, 30, 86, 31)])
    return im


def airport_security():
    im, d = canvas(1, 2)                 # 32 x 64: the arch you walk through
    lit(d, 2, 8, 6, 60, A_S2, P_W, P_S3)
    lit(d, 25, 8, 29, 60, P_S2, P_W1, P_S3)
    lit(d, 2, 4, 29, 10, A_S2, P_W, P_S3)                                # the lintel
    R(d, 3, 11, 5, 11, P_S3); R(d, 26, 11, 28, 11, P_S3)                 # ...and its shadow on the posts
    R(d, 12, 6, 14, 8, A_GO); d.point((12, 6), fill=A_GO_HI)             # one lamp on, one off
    R(d, 17, 6, 19, 8, P_S5)
    for y in range(16, 58, 8):
        d.point((4, y), fill=A_SKY); d.point((27, y), fill=A_SKY)
    for x in (1, 24):                                                    # the feet
        R(d, x, 59, x + 6, 62, P_S4); R(d, x, 59, x + 6, 59, P_S3)
    outline(im, NAVY)
    return im


def luggage(d, x0, y0, x1, y1, base, hi, lo):
    """A bag: a lit face and a strap handle on top."""
    lit(d, x0, y0, x1, y1, base, hi, lo)
    m = (x0 + x1) // 2
    R(d, m - 2, y0 - 2, m + 2, y0 - 2, lo); d.point((m - 2, y0 - 1), fill=lo); d.point((m + 2, y0 - 1), fill=lo)


def airport_xray():
    im, d = canvas(3, 2)                 # 96 x 64: the belt, the scanner, a tray going in
    lit(d, 2, 34, 93, 57, P_S3, P_S2, P_S4)                              # the cabinet
    R(d, 2, 58, 93, 60, P_S5)                                            # its plinth
    for x in (29, 67):
        R(d, x, 37, x, 57, P_S4); R(d, x + 1, 37, x + 1, 57, P_S2)       # panel seams
    R(d, 4, 30, 91, 35, P_S6)                                            # the belt and its rollers
    for x in range(6, 90, 6):
        R(d, x, 31, x, 35, P_S5)
    R(d, 4, 36, 91, 36, P_S4)                                            # the shadow under its lip
    lit(d, 30, 8, 66, 40, P_W1, P_W, P_S2)                               # the tunnel
    R(d, 34, 22, 62, 36, A_PANEL)
    for i, x in enumerate(range(35, 62, 3)):                             # the lead curtain
        R(d, x, 22, x, 31 + i % 2, P_S4); R(d, x + 1, 22, x + 1, 31 + i % 2, P_S5)
    R(d, 37, 11, 59, 19, P_S5); pane(d, 38, 12, 58, 18, 7)               # its screen, off
    R(d, 62, 12, 63, 13, A_GO)
    for x in (8, 72):
        lit(d, x, 24, x + 16, 32, P_S2, P_W1, P_S3)                      # the trays
    luggage(d, 11, 20, 21, 28, P_RED, P_RED_HI, P_RED_DK)
    luggage(d, 76, 21, 84, 27, P_BLUE, P_BLUE_HI, P_NAVY)
    outline(im, NAVY)
    cast(im, [(4, 62, 91, 63)])
    return im


def airport_checkin():
    im, d = canvas(3, 2)                 # 96 x 64: two desks, the belt between them
    for x0 in (2, 60):
        lit(d, x0, 28, x0 + 33, 60, P_W1, P_W, P_S2)                     # the desk front
        R(d, x0 + 1, 28, x0 + 32, 28, P_S2)                              # the shadow of the top
        R(d, x0 + 1, 36, x0 + 32, 40, P_BLUE); R(d, x0 + 1, 36, x0 + 32, 36, P_BLUE_HI)
        plane_icon(d, x0 + 17, 49, P_S2)
        R(d, x0, 58, x0 + 33, 60, P_S3)                                  # the kick
        lit(d, x0, 22, x0 + 33, 27, A_S2, P_W, P_S3)                     # the top
        R(d, x0 + 9, 6, x0 + 24, 19, P_S5); R(d, x0 + 10, 7, x0 + 23, 7, P_S3)   # the screen, off
        pane(d, x0 + 11, 8, x0 + 22, 16, 7)
        d.point((x0 + 22, 18), fill=A_GO)
        R(d, x0 + 16, 20, x0 + 17, 21, P_S4)
    R(d, 36, 38, 59, 60, P_S5)                                           # the baggage belt
    R(d, 36, 38, 59, 38, P_S3)
    for y in range(41, 60, 4):
        R(d, 37, y, 58, y, P_S6)
    lit(d, 40, 30, 55, 44, A_CASE, A_CASE_HI, A_CASE_LO)                 # a suitcase on it
    R(d, 44, 31, 44, 43, A_CASE_LO); R(d, 51, 31, 51, 43, A_CASE_LO)
    R(d, 45, 27, 50, 27, P_S6); R(d, 45, 28, 45, 29, P_S6); R(d, 50, 28, 50, 29, P_S6)
    outline(im, NAVY)
    cast(im, [(4, 62, 91, 63)])
    return im


def airport_bar():
    im, d = canvas(5, 3)                 # 160 x 96: back shelf, the counter and its taps, stools
    # the back bar: dark timber, a mirror, bottles, the sign
    lit(d, 2, 2, 157, 43, A_TIMBER, P_WOOD_LO, P_WOOD_DKR)
    R(d, 50, 4, 109, 15, P_GOLD_LO); R(d, 50, 4, 109, 4, P_GOLD); R(d, 50, 4, 50, 15, P_GOLD)
    R(d, 51, 5, 108, 14, P_G_DK)
    label(d, 80, 6, 'PUB', P_GOLD)
    R(d, 5, 17, 154, 30, P_WOOD_DKR)
    pane(d, 6, 18, 153, 29, 11)
    for i, x in enumerate(range(9, 150, 6)):
        c = (A_GO, P_GOLD, P_W1, P_RED_HI)[i % 4]
        h = (9, 7, 10, 8, 7)[i % 5]
        R(d, x, 30 - h, x + 2, 29, c); d.point((x + 1, 29 - h), fill=c)
        R(d, x, 27, x + 2, 27, P_W)                                      # a label
    R(d, 6, 30, 153, 32, P_WOOD); R(d, 6, 30, 153, 30, P_WOOD_HI); R(d, 6, 33, 153, 33, P_WOOD_DKR)
    for i, x in enumerate(range(10, 150, 9)):                            # glasses on the lower shelf
        R(d, x, 37, x + 3, 42, P_S2 if i % 3 else P_GOLD); R(d, x, 37, x, 42, P_W1 if i % 3 else P_GOLD_HI)
    # the taps: a brass font, three handles
    lit(d, 68, 36, 91, 43, P_GOLD, P_GOLD_HI, P_GOLD_LO)
    for x, c in ((70, P_RED_HI), (78, P_W1), (86, A_GO)):
        R(d, x, 26, x + 3, 35, c); R(d, x + 3, 27, x + 3, 35, P_S5); R(d, x + 1, 36, x + 1, 39, P_S3)
    # the counter: a polished top, a panelled front, a brass foot rail
    lit(d, 1, 44, 158, 54, P_WOOD, P_WOOD_HI, P_WOOD_DK)
    R(d, 2, 53, 157, 53, P_WOOD_DK)
    R(d, 4, 47, 60, 47, P_WOOD_HI); R(d, 90, 49, 150, 49, P_WOOD_HI)
    lit(d, 2, 55, 157, 80, P_WOOD_DK, P_WOOD_DK, P_WOOD_DKR)
    R(d, 2, 55, 157, 55, P_WOOD_DKR)                                     # the shadow of the top
    for x in range(8, 150, 18):                                          # sunk panels: dark above, lit below
        lit(d, x, 58, x + 12, 74, A_TIMBER, P_WOOD_DKR, P_WOOD_LO)
    R(d, 2, 77, 157, 77, P_GOLD); R(d, 2, 78, 157, 78, P_GOLD_LO)
    for x in range(6, 156, 12):
        d.point((x, 77), fill=P_GOLD_HI)
    for x, full in ((24, True), (40, False), (116, True), (132, True)):  # pints waiting on the bar
        R(d, x, 39, x + 5, 46, P_GOLD if full else P_S2); R(d, x, 39, x, 46, P_GOLD_HI if full else P_W1)
        R(d, x, 36, x + 5, 38, P_W)
        d.point((x + 6, 40), fill=P_W1); R(d, x + 7, 41, x + 7, 43, P_W1); d.point((x + 6, 44), fill=P_W1)
    # the stools, pushed up to the rail
    for x in range(14, 150, 30):
        R(d, x + 2, 76, x + 11, 76, A_SEAT_HI); R(d, x, 77, x + 13, 77, A_SEAT_HI)
        R(d, x, 78, x + 13, 81, A_SEAT); R(d, x, 81, x + 13, 81, A_SEAT_LO); R(d, x + 2, 82, x + 11, 82, A_SEAT_LO)
        R(d, x + 6, 83, x + 6, 90, P_S3); R(d, x + 7, 83, x + 7, 90, P_S5)
        R(d, x + 2, 91, x + 11, 91, P_S3); R(d, x + 2, 92, x + 11, 92, P_S5)
    outline(im, NAVY)
    cast(im, [(4, 82, 155, 84)] + [(x + 1, 94, x + 12, 95) for x in range(14, 150, 30)])
    return im


def airport_trolley():
    im, d = canvas(1, 1)
    lit(d, 4, 22, 27, 24, P_S2, P_W1, P_S3)                              # the deck
    R(d, 26, 6, 26, 21, P_S2); R(d, 27, 6, 27, 21, P_S3)                 # the push bar
    R(d, 22, 5, 27, 6, P_S5)
    lit(d, 5, 10, 20, 21, P_BLUE, P_BLUE_HI, P_NAVY)                     # a case
    R(d, 10, 14, 15, 15, P_GOLD); R(d, 10, 15, 15, 15, P_GOLD_LO)
    luggage(d, 8, 4, 18, 9, P_RED, P_RED_HI, P_RED_DK)                   # ...and a bag on it
    for x in (5, 21):
        disc(d, x, 25, 6, P_S6); d.point((x + 2, 27), fill=P_S3)
    outline(im, NAVY)
    cast(im, [(11, 27, 20, 29), (4, 31, 27, 31)])
    return im


def airport_carpet():
    im, d = canvas(1, 1)                 # the floor: woven, flecked, flat
    R(d, 0, 0, 31, 31, A_RUG)
    for y in range(0, 32, 8):
        s = y // 8 % 2 * 4
        for x in range(0, 32, 8):
            R(d, (x + 1 + s) % 32, y + 2, (x + 1 + s) % 32 + 1, y + 2, A_RUG_HI)
            d.point(((x + 2 + s) % 32, y + 3), fill=A_RUG_LO)
            R(d, (x + 5 + s) % 32, y + 6, (x + 5 + s) % 32 + 1, y + 6, A_RUG_LO)
    return im


# ------------------------------------------------------------------------------ the flight
CABIN_W, CABIN_H = 364, 120              # the train interiors' size at 1x (drawn 1x, saved 2x)
WINDOW_BAND = (20, 46)                   # rows of the cabin wall the windows are cut through
WINDOW_STEP = 26
CABIN_CORNER = (5, 3, 2, 1, 1)           # how far each of the first rows is cut back at a corner
WINDOW_FRAME = (5, 3, 2, 1, 1)           # ...and the rows at the head and foot of a window's frame
WINDOW_HOLE = (3, 2, 1, 1)               # ...and of the hole in it


def rounded(d, x0, y0, x1, y1, insets, c):
    """A block with stepped corners, a row at a time."""
    for y in range(y0, y1 + 1):
        k = min(y - y0, y1 - y)
        n = insets[k] if k < len(insets) else 0
        R(d, x0 + n, y, x1 - n, y, c)


def plane_interior():
    """The cabin, seen from the aisle: the overhead bins, the window wall (the
    windows are holes: the sky is drawn behind this picture), a row of window
    seats under them, the aisle carpet, and the headrests of the near row."""
    im = Image.new('RGBA', (CABIN_W, CABIN_H), CLEAR)
    d = ImageDraw.Draw(im)
    px = im.load()
    W = CABIN_W
    # the ceiling and the overhead bins: a run of lockers with latches, the reading lamps under them
    R(d, 0, 0, W - 1, 14, P_W1)
    for x in range(5, W - 48, 51):
        rounded(d, x, 2, x + 47, 13, (1,), P_S3)
        rounded(d, x + 1, 3, x + 46, 12, (1,), P_W)
        R(d, x + 2, 11, x + 45, 11, P_W1); R(d, x + 2, 12, x + 45, 12, A_S2)   # the door curves under
        R(d, x + 21, 9, x + 26, 10, P_S3); R(d, x + 21, 9, x + 26, 9, P_S2)   # the latch
    R(d, 0, 14, W - 1, 14, P_S2)
    R(d, 0, 15, W - 1, 16, A_S2)
    R(d, 0, 17, W - 1, 17, P_S3)
    # the wall: windows with their shades, a little way down on some
    R(d, 0, 18, W - 1, 52, P_W1)
    y0, y1 = WINDOW_BAND
    first = (W // 2 - WINDOW_STEP // 2) % WINDOW_STEP
    for i, cx in enumerate(range(first, W - 14, WINDOW_STEP)):
        R(d, cx - 1, 15, cx + 1, 15, P_GOLD); R(d, cx - 1, 16, cx + 1, 16, P_GOLD_LO)   # a reading lamp, off
        R(d, cx + 13, 18, cx + 13, 51, A_S2)                             # the joint between wall panels
        rounded(d, cx - 8, y0 - 2, cx + 8, y1 + 2, WINDOW_FRAME, P_S2)
        rounded(d, cx - 7, y0 - 1, cx + 7, y1 + 1, WINDOW_FRAME[1:], P_W)
        shade = (0, 5, 0, 0, 9, 0, 0)[i % 7]                             # a pulled-down blind
        for yy in range(y0, y1 + 1):
            k = min(yy - y0, y1 - yy)
            n = WINDOW_HOLE[k] if k < len(WINDOW_HOLE) else 0
            if yy >= y0 + shade:
                c = CLEAR                                                # the hole: the sky shows through
            elif yy == y0 + shade - 1:
                c = P_S2                                                 # the blind's bottom rail
            else:
                c = A_S2 if (yy - y0) % 2 else P_W1                      # ...and its slats
            for xx in range(cx - 6 + n, cx + 7 - n):
                if xx != cx:             # the post's column is filled by hand below, never cut and refilled
                    px[xx, yy] = c
        # the post down the middle of each window, a pixel at a time: no library fill, so the
        # picture is the same on any Pillow
        for yy in range(y0 - 1, y1 + 2):
            px[cx, yy] = P_S2
    R(d, 0, 52, W - 1, 52, P_S2)
    R(d, 0, 53, W - 1, 58, A_S2); R(d, 0, 53, W - 1, 53, P_W1)
    R(d, 0, 59, W - 1, 59, P_S2)
    R(d, 0, 60, W - 1, 87, A_S2)
    # the aisle: carpet, the floor-path lamps
    R(d, 0, 88, W - 1, CABIN_H - 1, A_RUG)
    R(d, 0, 88, W - 1, 88, A_RUG_LO)
    for x in range(0, W, 8):
        d.point((x + 2, 93), fill=A_RUG_HI); d.point((x + 6, 99), fill=A_RUG_LO)
    for x in range(10, W, 20):
        R(d, x, 90, x + 2, 90, P_GOLD); d.point((x + 3, 90), fill=P_GOLD_LO)
    # the window seats, side on and facing the nose (right): back, headrest cover, cushion, armrest
    for x in range(8, W - 30, WINDOW_STEP):
        R(d, x + 6, 83, x + 7, 87, P_S4); R(d, x + 19, 83, x + 20, 87, P_S4)
        rounded(d, x, 44, x + 9, 81, (1,), P_NAVY)                       # the back
        R(d, x + 1, 45, x + 8, 80, P_BLUE_HI); R(d, x + 1, 52, x + 2, 80, A_SKY); R(d, x + 8, 52, x + 8, 80, P_BLUE)
        R(d, x + 1, 45, x + 8, 51, P_W); R(d, x + 1, 51, x + 8, 51, P_W1)   # its headrest cover
        R(d, x - 2, 55, x - 1, 65, P_S3); R(d, x - 2, 55, x - 2, 65, P_S2)   # the tray folded up behind it
        rounded(d, x + 4, 71, x + 23, 83, (1,), P_NAVY)                  # the cushion
        R(d, x + 5, 72, x + 22, 82, P_BLUE_HI); R(d, x + 5, 72, x + 22, 72, A_SKY); R(d, x + 5, 80, x + 22, 82, P_BLUE)
        R(d, x + 10, 66, x + 21, 68, P_S2); R(d, x + 10, 66, x + 21, 66, P_W1); R(d, x + 10, 68, x + 21, 68, P_S3)
    # the near row: only the tops of its seat backs show
    for x in range(-6, W, 30):
        rounded(d, x, 102, x + 24, 124, (2, 1), P_NAVY)
        rounded(d, x + 1, 103, x + 23, 124, (1,), P_BLUE_HI)
        R(d, x + 2, 103, x + 22, 103, A_SKY)
        R(d, x + 3, 105, x + 21, 110, P_W); R(d, x + 3, 110, x + 21, 110, P_W1)
        R(d, x + 4, 114, x + 20, 114, P_BLUE)
    # the cabin's own outline: its corners cut in steps, its rim in the pack's navy
    H = CABIN_H

    def cut(y):
        k = min(y, H - 1 - y)
        return W if k < 0 else CABIN_CORNER[k] if k < len(CABIN_CORNER) else 0
    for y in range(H):
        a, rim = cut(y), max(cut(y) + 1, cut(y - 1), cut(y + 1))
        for x in range(W):
            m = min(x, W - 1 - x)
            if m < a:
                px[x, y] = CLEAR
            elif m < rim:
                px[x, y] = P_NAVY
    return im


SKY_W, SKY_H = 640, 44
SKY_HORIZON = 31
SKY_CUTS = (0, 143, 341, 434, 517, 600, 640)     # each hour's panel: halfway between column f * 639 of one and the next
SUN_X = 448
# The six hours of the flight, as src/AirTravel.js has them (AirTravel.SKY: f, top, horizon,
# sea), each with the five bands under its top that step down to the horizon, the glint on
# its sea, and its cloud (top, underside; none at night). Every colour is a sheet colour.
SKY = (
    (0.00, '5a86de', 'acd4ff', '425faa', ('539ad7', '7db9fa', '8ec2fa', 'acd4ff', 'bbe9ff'), '588cc6', ('fafcfd', 'bbe9ff')),
    (0.45, '539ad7', 'b4e3f3', '425faa', ('7db9fa', '8ec2fa', 'acd4ff', 'bbe9ff', 'b4e3f3'), '588cc6', ('fafcfd', 'bbe9ff')),
    (0.62, '8085b1', 'f7ad8d', '595a85', ('8f72b6', 'bb6479', 'e78d7b', 'f6a583', 'f7ad8d'), '8085b1', ('ffe2e0', 'e78d7b')),
    (0.74, '5c527d', 'e77f6a', '554e62', ('595a85', '83374f', 'bb6479', 'd16b56', 'e77f6a'), '8e7366', ('e78d7b', 'bb6479')),
    (0.88, '2c2d51', '83374f', '232449', ('2e2f54', '3c396d', '3c396d', '5c527d', '5c527d'), '2e2f54', ('5c527d', '3c396d')),
    (1.00, '121832', '2e2f54', '121832', ('121832', '171831', '171831', '232449', '232449'), '171831', None),
)


def plane_sky():
    """What goes past the windows, left to right: a bright day over the sea,
    cloud tops, the sun going down, dusk and the first stars. Opaque. The game
    no longer draws it (the cabin's sky is painted from the same six hours as
    the flight goes), but it stays registered, and a test holds the two together."""
    im = Image.new('RGBA', (SKY_W, SKY_H), CLEAR)
    d = ImageDraw.Draw(im)
    px = im.load()
    cuts = SKY_CUTS
    hour = [0] * SKY_W
    for n, (f, top, hor, sea, bands, glint, cloud) in enumerate(SKY):
        x0, x1 = cuts[n], cuts[n + 1] - 1
        for x in range(x0, x1 + 1):
            hour[x] = n
        for b, c in enumerate((top,) + bands):
            R(d, x0, SKY_HORIZON * b // 6, x1, SKY_HORIZON * (b + 1) // 6 - 1, rgb(c))
        R(d, x0, SKY_HORIZON, x1, SKY_H - 1, rgb(sea))
        for y in range(SKY_HORIZON, SKY_H):
            for x in range(x0, x1 + 1):
                if (x * 7 + y * 13) % 23 == 0:
                    px[x, y] = rgb(glint)
    for x in cuts[1:-1]:                 # one hour meets the next on a dithered column, not a gradient
        for y in range(SKY_H):
            if y % 2:
                px[x, y] = px[x - 1, y]
    # the sun, low over the sea at the sunset hour, and its road on the water
    sx = SUN_X
    orb(d, sx, SKY_HORIZON - 3, 7, P_GOLD_HI)
    orb(d, sx, SKY_HORIZON - 3, 4, rgb('ffe2e0'))
    R(d, sx - 8, SKY_HORIZON, sx + 8, SKY_H - 1, rgb(SKY[3][3]))
    for y in range(SKY_HORIZON, SKY_H):
        for x in range(sx - 8 + (y - SKY_HORIZON) // 2, sx + 9 - (y - SKY_HORIZON) // 2, 2 + (y % 2)):
            px[x, y] = P_GOLD_HI
    # clouds: flat-bottomed heaps in the colours of their hour
    seed = 218
    for i in range(26):
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        cx = seed % SKY_W
        cy = 7 + (seed >> 8) % 19
        wdt = 10 + (seed >> 4) % 18
        cloud = SKY[hour[cx]][6]
        if cloud is None or cx - wdt < 0 or cx + wdt >= SKY_W:
            continue
        col, lo = rgb(cloud[0]), rgb(cloud[1])
        for j in range(-wdt + 3, wdt - 2, 5):
            orb(d, cx + j, cy - 1, 2 + ((seed >> (j % 9 + 3)) % 3), col)
        R(d, cx - wdt, cy, cx + wdt, cy + 3, col)
        R(d, cx - wdt + 1, cy + 3, cx + wdt - 1, cy + 3, lo)
        R(d, cx - wdt + 3, cy + 2, cx + wdt - 6, cy + 2, lo)
    for i in range(40):                  # the first stars, out past the dusk
        seed = (seed * 1103515245 + 12345) & 0x7fffffff
        x = 602 + seed % 37
        y = 1 + (seed >> 9) % 24
        px[x, y] = P_W
    return im
```

What each builder draws, for review against `332-sprites-before-and-prototype.png` (sizes are the
saved PNGs, unchanged):

| key | size | drawing | opaque colours |
|---|---|---|---|
| `airport-wall` | 64x128 | cornice, cream panels a cell wide with lit and shaded joints, skirting | 7 |
| `airport-window` | 128x128 | steel frame and sill on the wall, two `pane()`s, an airliner's tail and the apron dim behind them | 16 |
| `airport-gate` | 128x128 | blue sign (plane, GATE in gold), steel portal, bellows narrowing to the aircraft door, carpet with gold edge strips | 19 |
| `airport-board` | 128x128 | framed dark screen with a glare, blue header, four flight rows | 18 |
| `airport-seats` | 192x64 | six blue seats (back, seam, lit cushion, front) on a steel beam, armrests, two feet | 10 |
| `airport-security` | 64x128 | two lit posts and a lintel, one green lamp and one dark, sensor dots, feet | 11 |
| `airport-xray` | 192x128 | cabinet with panel seams, roller belt, tunnel with a lead curtain and a dark screen, two trays, two bags | 18 |
| `airport-checkin` | 192x128 | two desks (blue stripe, plane, kick, top, dark screen), slatted belt, a green suitcase | 18 |
| `airport-bar` | 320x192 | timber back bar with a mirror, bottles, PUB sign; brass taps; polished counter, sunk panels, brass rail; pints; five stools | 24 |
| `airport-trolley` | 64x64 | deck, push bar, blue case with a gold clasp, red bag, wheels | 13 |
| `airport-carpet` | 64x64 | woven flecks on `50577a`; tiles seamlessly | 3 |
| `plane-interior` | 728x240 | bins with latches, a steel strip with unlit reading lamps, wall panels, 13 windows (frame, reveal, hole, hand-filled post, two blinds in seven), window seats, carpet with floor lamps, near row; corners cut in steps with a `172459` rim | 15 |
| `plane-sky` | 1280x88 | six flat hours, sea with glints, a low sun and its road, flat-bottomed clouds, stars | 31 |

### `gamev2/src/AirTravel.js`

`AirTravel.SKY` only (lines 339-346); the values are the tool's `SKY` table:

```js
AirTravel.SKY = [
    { f: 0.00, top: [90, 134, 222], horizon: [172, 212, 255], sea: [66, 95, 170] },
    { f: 0.45, top: [83, 154, 215], horizon: [180, 227, 243], sea: [66, 95, 170] },
    { f: 0.62, top: [128, 133, 177], horizon: [247, 173, 141], sea: [89, 90, 133] },
    { f: 0.74, top: [92, 82, 125], horizon: [231, 127, 106], sea: [85, 78, 98] },
    { f: 0.88, top: [44, 45, 81], horizon: [131, 55, 79], sea: [35, 36, 73] },
    { f: 1.00, top: [18, 24, 50], horizon: [46, 47, 84], sea: [18, 24, 50] },
];
```

Add "(GuttyKreum sheet colours, #332)" to its doc comment. `skyAt`, the cloud tints and everything else
stay.

### `gamev2/tools/tests/airports.test.js`

1. In the #220 test, the picture samples become the stops (each is the middle of a flat panel now):
   `for (const f of [0, 0.2, 0.45, 0.62, 0.8]) {` → `for (const { f } of A.SKY) {`, and
   `at = plain(A.skyAt(x / 639))` → `at = plain(A.skyAt(f))`. Nothing else in #218 / #220 changes; they
   pass on the prototype (blue day, red-over-blue sunset horizon, dark night, no jump over 4 a frame, two
   holes a window round a 1-px post).
2. One new test after the #328 one, in its style (`png.decode`, a `SIZES` table, a `SHEET` set):
   "San Franbourne: the airport kit and the flight pictures are in the house look (#332)".
   - The 11 `airport-*_0_0` PNGs have the sizes above and `spriteMetadata`; every non-clear pixel is in
     `SHEET` and is opaque, or is `2a3151` at alpha 90; at most 24 opaque colours each.
   - `SHEET` for the sprites (45): `172459 1b1e2a 2a2636 2a3151 2c2d51 314b8e 395050 3c3a4c 3c3f79 425faa
     47485d 4b6396 50577a 506b6b 556a96 575f79 588cc6 594b45 5b283b 656e92 6c8e7f 7db9fa 7f513b 8085b1
     83374f 83af6f 848295 86624f 8a3a22 904a37 93c297 a4b0b5 a68777 a7843b aa4d31 bb8971 bcc7cc be9e8c
     c6a663 d16b56 d7b6ab dae2e4 e4cecc f3d890 fafcfd`; the pictures add (22): `121832 171831 232449
     2e2f54 3c396d 539ad7 554e62 595a85 5a86de 5c527d 8e7366 8ec2fa 8f72b6 acd4ff b4e3f3 bb6479 bbe9ff
     e77f6a e78d7b f6a583 f7ad8d ffe2e0`.
   - Dark glass: the window has at least 2,500 px of `2c2d51` and 500 of `4b6396`, the bar 2,500 and 200;
     the gate, x-ray and check-in have both. Unlit gold `c6a663` is in the gate, the board and the bar.
   - Silhouette: seats, security, xray, checkin, bar and trolley each contain `172459` and no `0a1627`.
   - `plane-interior` is 728x240, alpha 0 or 255 only, in the two sets; pixel (0,0) is clear and (10,0)
     is `172459`; for every `A.windows()` x, the pixel (2x, 2y) is opaque `a4b0b5` for y = 19..43 (the
     hand-filled post, down to the seat back).
   - `plane-sky` is 1280x88, fully opaque, in the two sets; every `top`, `horizon` and `sea` of
     `A.SKY` is in them too.

### Docs

- `gamev2/docs/landmarks-and-towns.md`, San Franbourne's **Art** bullet (line 951 on): one sentence after
  the #328 one - the airport kit and the two flight pictures are in the house look (#332: a `172459`
  silhouette, `pane` glass, screens off, unlit gold; the wall and the carpet flat on purpose;
  `plane-sky` six flat hours).
- `gamev2/docs/trains-and-stations.md`, "The flight": after "`AirTravel.SKY`;" add that the stops are
  sheet colours and the picture paints each as a flat panel (#332).

### Generated files (from `gamev2/`)

`python3 tools/generate_sanfranbourne_art.py` rewrites the 11 `assets/sprites/airport-*_0_0.png`,
`plane-interior.png` and `plane-sky.png` and nothing else (`save_png` leaves unchanged pictures alone,
#390; `config.json` comes out byte for byte). Do **not** rerun `generate_airports.py` or
`generate_sanfranbourne.py`. The airports are interiors and not on the world map: `make_worldmap.py`
reproduced the committed map on the prototype, so no rerun is needed (`check_generators.py` proves it).

## Data and interfaces

No key, size, anchor, `spriteMetadata`, `tileNames` or room changes; `config.json`, `tiled/` and
`devhouse.world` are untouched (rooms edited: none; rooms that look different: `HanedaAirport`,
`SanFranbourneAirport`). `Seats.js` (`airport-seats`), `Interactions.js` (`airport-bar`,
`airport-gate|board`) match by key and are unaffected. The one data change is the 18 colour values of
`AirTravel.SKY`.

## Tests

From `gamev2/`:

1. Before editing: `node tools/play.js render HanedaAirport <out>/332-haneda-before.png` and the same
   for `SanFranbourneAirport`; after: both again, and `python3 tools/generate_sanfranbourne_art.py
   --preview <outside the repo>.png`. Look at them. The summary says which sprites still read flat
   (expected: `airport-carpet` and `airport-wall` by function; the x-ray cabinet's face is plain).
2. `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
   `python3 tools/check_generators.py` (no DRIFT), `python3 tools/sync_cities.py --check`.
3. Browser regression per `tools/browser/README.md` (`REGRESS_TIME_SCALE=2` in the container). It has
   no flight, so also play it at 1280x720 and 390x844: take the train to Haneda, walk the hall, sit on a
   lounge seat, bump the pub and the board, pass the arch, fly out and back and watch day, sunset, dusk
   and night in the windows (holes clear, post in every window, nothing squeezed on the phone). The halls
   are `interior` rooms with no day/night grade, so `?tod=night` changes nothing there; say so rather
   than skip it. Screenshots to `/work/media/`. If the regression cannot run, say so.
4. Commit: `gamev2: <what changed> (#292)`.

Prototype results (Pillow 11.3.0): every pixel of the 13 images is a sheet colour; sizes unchanged;
`check_generators.py` all `ok` including the world map; `play.js check` and `sync_cities.py --check`
clean; all of `airports.test.js` passes with the two-line #220 change, including the #390 rerun test.

## Risks and open questions

- **Outline colour differs from the rest of the file** (`172459` here, ink for `sfb-*`), by the reasoning
  above. If the owner wants one colour for the whole file it is the `NAVY` argument in six calls.
  Until #327 lands, the station kit beside these sprites is still in its old `262b44`.
- **The runtime sky's colours move** (18 values). If that is unwanted, leave `AirTravel.SKY` alone,
  keep the tool's table, and drop the #220 test's picture samples and the docs' "painted from" sentence
  instead: the picture is not drawn by the game, so nothing else depends on it.
- **The hall is darker at the back wall**: eight sky-blue windows become dark glass. It is the look, and
  the biggest change in the room; look at the after render for it. The airliner behind the glass is
  deliberately dim; if it reads as noise at game scale, delete the `behind_glass` calls and keep the panes.
- **The departures board and the cabin screens are off**, so the board reads by its rows and header, not
  by glow. The `flights` interaction is by key and unaffected.
- `plane_icon` and `label` are still library-drawn (a polygon and a font), as in #328; they have not
  moved between the Pillow versions the checks run.
- `C` and `T_SAGE` in this file are already unused on master; leave them.
