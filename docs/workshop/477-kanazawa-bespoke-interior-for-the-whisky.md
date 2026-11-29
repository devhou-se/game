# 477: Kanazawa, a whisky bar behind the whisky bar's door

All paths are under `gamev2/`; commands run from `gamev2/`. Part 2 of 4 of #458. Commit the implementation as
`gamev2: ... (#477)`. Read from the code; the door was confirmed to open with a read-only call of
`find_houses`, nothing was built. `/work/media/477-design-before-whisky-bar-front.png` is the front today.

**Base.** Written for `origin/master` at `f143452d`; line numbers are there. This branch was cut 16 commits
before it and lacks what the design builds on (`build_shop`'s two-row wall, tall kit pieces and `_`, #441).
If `git merge-base --is-ancestor origin/master HEAD` fails, `git merge origin/master` first (only this file
is ahead, so it merges clean). If a sibling lands while you work (#475 above all), merge again and re-run
the "Regenerate" block; never merge `config.json` or a `.tmj` by hand.

## Context

`kanazawa-whisky-bar` stands at Kanazawa (9,25), 4x4, its lattice door at (10,28) over the avenue's north
pavement (row 29). The door is solid: `tools/shopfronts.py` `FRONTS` says `shut='no interior yet (#458)'`
and it has no `roomgen.SHOP_DOORS` row. The prefab already carries the door (`make_prefabs.py`,
`building(4, 4, door=1)`: cell (1,3) of the sprite). Damian (2025-11-05) and Julia (2025-11-06) stand at
(11,29), the blog spot "the whisky bar", beside the door's front cell (10,29), not on it.

Outcome: the door opens into `Whisky bar · Kanazawa`, a dim bar in the house look: a timber back-bar of
bottles in front of a dark mirror, a counter that is the till, five stools facing it, casks, two brass lamps
hung over the bar; at night the room dims and the lamps and bottles glow. Not the `SHOP` floor, not the
karaoke `bar`. The teahouses (#475), the station and `generate_kanazawa.py` are not touched.

## Approach

- **A `SHOP_LAYOUTS` row, `whisky` (`WHISKY`), built by `build_shop`**, as #472 and #474 did; no builder in
  `SHOP_BUILDERS`. Since #441 `build_shop` lays a two-row wall inside the boundary, tall pieces and its own
  kit, which is all this room needs but two things, added as optional layout keys: `hung` (pieces hung from
  the ceiling, on `Tops`, as the pub's lamps are) and `flags` (room flags). Same floor (7x5), origin and
  door column as every shop floor.
- **The plan is the pub's in small** (`PubSendai1`): the back-bar stands against the wall, the counter right
  in front of it, the lamps hang in front of the back-bar's cupboards, stools on the customer's side, open at
  the east end. Two free rows and the east column stay open (the ramen bar's closed aisle would leave one).
- **Dim lamps are real light**: the room is `lanternLight` (the pub, the distillery's tasting bar and the
  Izakaya are): by day untouched, at night `DayNight.LANTERN_NIGHT` and the glow spots of the lamp and the
  back-bar (`Glows.SPRITES`; `generate_house_art.py` rewrites `spriteMetadata`, so not a `glow` list there).
- **Six new sprites, `whisky-in-*`**, in `generate_house_art.py` with the #371 section's helpers. The floor
  is the Izakaya's boards (`izakaya-in-floor-a/-b`, as the ramen bar) and the mat the lobby's
  (`build_shop`'s); both are in the house look already.
- **The stool is a seat** (`Seats.js`, the karaoke stool's pose: it is the same pixel map in other colours);
  up from a stool bumps the counter. `check_interior` learns the new stool.
- **A list of its own, `whisky`: WHISKY BAR, the Highball** (the one whisky in the catalogue; precedent:
  `tasting`). No new item. The casks say a line; the back-bar cannot (the counter is in front of all of it).

## Changes

### `tools/generate_house_art.py`

A section after the okonomiyaki house (after `okonomi_till`, L2209), "Kanazawa's whisky bar (issue #477)",
six builders, six rows at the end of `SPRITES`, and a block in the module docstring. Drawn at 32px a cell
with `hl` and the #371 helpers (`f`, `dot`, `lit`, `glass`, `TIMBER`, `CR`..`NT`): rectangles and pixels
only, every colour a tone of `hl.RAMPS`, `TIMBER` or `hl.INK` (none a `SWAP` key), lit from the upper left,
no `f3d890`. Everything but the wall keeps its outer pixel clear and ends with `hl.outline(im)`.

| key (`_0_0`), builder | cells | what it is |
|---|---|---|
| `whisky-in-wall`, `whisky_wall` | 1x2 | tiles sideways, fills its cells, no outline. Rows 0-3 a timber beam; 4-37 dark green plaster (`hl.scanlines` of `2e4040` / `395050`, the beam's shadow on row 4); 38-39 a brass rail (`a7843b`, `86624f`); 40-60 a timber wainscot, a seam every 8px; 61-63 the skirting |
| `whisky-in-backbar`, `whisky_backbar` | 6x2 | a dark timber frame, three bays. Upper cell: the pack's dark glass as a mirror (`glass`), two shelf boards, a row of whisky bottles on each (body, neck, cap, a cream label; amber, gold, orange, green and brown glass, varied by formula as `karaoke_bottles` does). Lower cell: a worktop with decanters, upturned tumblers and an ice bucket standing on it, cupboard doors with brass knobs below, a kick board. The proportions of `izakaya-in-backbar_0_0` (same size) |
| `whisky-in-counter`, `whisky_counter` | 6x1 | the counter, the till. `okonomi_counter`'s section (top on rows 8-17, its shadow on 18, panelled front 19-26, a rail 27-29) in darker `TIMBER` with a brass foot rail (gold ramp). On it: a bottle and two tumblers of whisky on coasters, an ice bucket and tongs, a dish of nuts, a small brass till at the east end |
| `whisky-in-stool`, `whisky_stool` | 1x1 | `karaoke_stool` with `K_STOOL` in other colours: oxblood leather (`d16b56`, `aa4d31`, `8a3a22` for `h`, `p`, `l`), brass (`c6a663`, `a7843b`, `86624f` for `g`, `d`, `s`), a dark shadow row under it; stamped at (8, 11) |
| `whisky-in-cask`, `whisky_cask` | 1x1 | a cask stood on end: the head seen from above, staves, three steel hoops, a bung; stepped rows, no ellipse |
| `whisky-in-lamp`, `whisky_lamp` | 1x2 | hung: a cord down the middle (x 15-16) to row 37, a brass cap, a brass shade widening over rows 40-49 (about x 7-24), a dim bulb under it on rows 50-52 (`e4cecc`, not yellow) |

`tileNames` labels are the keys without `_0_0`. `main()` is unchanged. Look at them beside the Izakaya's bar
and the front: `python3 tools/generate_house_art.py --preview /tmp/house-art.png`.

### `tools/generate_houses.py`

After `GALLERY` (L311-320):

```python
# Kanazawa's whisky bar (issue #477): the back-bar against the wall, the counter (the till) in front of it,
# open at its east end, five stools, a cask at the bar's end and in each front corner, two lamps over the bar
WHISKY = dict(wall='wwwwwww',          # two rows of panelled wall
              floor=['AaaaaaQ',     # the back-bar (6x2, standing on this row), a cask
                     'Kkkkkk.',     # the counter
                     'HHHHH..',     # a stool at five places; the sixth is stood at
                     '.......',
                     'Q.....Q'],
              door=3, back='whisky-in-wall_0_0',
              ground=lambda c, r: f"izakaya-in-floor-{'ab'[(c + r) % 2]}_0_0",
              kit={'A': ('whisky-in-backbar_0_0', 6, 2), 'K': ('whisky-in-counter_0_0', 6),
                   'H': ('whisky-in-stool_0_0', 1), 'Q': ('whisky-in-cask_0_0', 1)},
              hung=[('whisky-in-lamp_0_0', 1, -1), ('whisky-in-lamp_0_0', 4, -1)],
              flags=dict(lanternLight=True))        # at night it dims and its lamps glow (DayNight, Glows)
```

- `SHOP_LAYOUTS` (L322): add `'whisky': WHISKY`.
- `SHOP_TYPES` (L325): `'kanazawa-whisky-bar': ('Whisky bar', 'whisky', 'office-shelf-drinks_0_0'),` under a
  `# Kanazawa (issue #477)` comment, `# its layout has no S`.
- `SHOP_FLAVOUR` (L348): add `'whisky-in-counter'`.
- The layout comment above `SW, SH` (L232-241): a layout may also bring `hung`, `(sprite, column, row)` of
  pieces hung from the ceiling (the sprite's top-left floor cell, on `Tops`, nothing solid), and `flags`,
  room flags on top of `shopEnabled` / `shopMenu`.
- `build_shop` (L508): after the floor loop, `for key, c, r in layout.get('hung', ()): it.put('Tops', c, r, key)`;
  and `it.room(name, shopEnabled=False, shopMenu=menu, **layout.get('flags', {}))`.
- `check_interior` (L592): `STOOLS = ('izakaya-stool', 'whisky-in-stool')` beside `SHOP_FLAVOUR`, with the
  comment that these are the seats a till is ordered from (`Seats.js`); the lambda tests `.startswith(STOOLS)`.
- Module docstring, the third-kind paragraph: Kanazawa's whisky bar in the list of fronts, and a `WHISKY`
  sentence beside `GALLERY`'s.

What that places, in room cells (floor (6..12, 5..9), wall rows 3 and 4, exit (9,10)):

| Piece | Layer, tile at | Solid |
|---|---|---|
| `whisky-in-wall_0_0` x7 | Collidables (6..12, 3) | (6..12, 3..4) |
| `whisky-in-backbar_0_0` | Collidables (6,4) | (6..11, 5) |
| `whisky-in-cask_0_0` x3 | Collidables (12,5), (6,9), (12,9) | the same cells |
| `whisky-in-counter_0_0` | Collidables (6,6) | (6..11, 6) |
| `whisky-in-stool_0_0` x5 | Collidables (6..10, 7) | the same cells |
| `whisky-in-lamp_0_0` x2 | Tops (7,4), (10,4) | - |
| `izakaya-in-floor-a/-b_0_0` | Floor, `'ab'[(x - 6 + y - 5) % 2]`; (9,10) is `-a` | - |
| `lobby-mat_0_0` | Over Floor (9,10) | - |

34 collider cells; boundary `[[6,3],[13,3],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`; `Other` empty.
Free: (12,6), (11,7), (12,7), row 8, (7..11, 9), the exit. The counter is bumped from a stool or from (12,6);
the casks from (12,6), (6,8) / (7,9), (12,8) / (11,9).

### `tools/roomgen.py`, `tools/shopfronts.py`

- `SHOP_DOORS` (L73): add `'kanazawa-whisky-bar_0_0': [(1, 3)]`; name it (#477) in the comment above.
- `FRONTS` (L75): `'kanazawa-whisky-bar': dict(interior='whisky'),`.

### `src/utils/Interactions.js`, `src/utils/Seats.js`, `src/Shop.js`, `src/utils/Glows.js`

- `Interactions.RULES`: add `whisky-in-counter` to the first `venue` pattern (L30). With the flavour rules,
  under a `// Kanazawa's whisky bar (issue #477)` comment:
  `{ kind: 'whisky-cask', group: 'flavour', pattern: /^whisky-in-cask/, footprint: true, say: 'a sherry cask, long since emptied. lean in close and it still smells of raisins' },`
- `Seats.RULES` (L50): the karaoke stool's row becomes `/^(karaoke|whisky)-in-stool_/`, its comment naming
  both bars. Look at the pose in the browser; give the whisky stool its own row only if `dy` must differ.
- `Shop.VENUES`, after `lounge` (L1054; after `teahouse` if #475 has landed):
  `whisky: { title: 'WHISKY BAR', sells: i => i.id === 'highball' },` with a comment (Kanazawa's whisky bar,
  a `Shop<Town><n>` room's `shopMenu`, over the counter; no stamp, no fish bought).
- `Glows.SPRITES`, after the distillery's rows (L262-264), under a comment (issue #477, art:
  `tools/generate_house_art.py`; the room is `lanternLight`):
  `'whisky-in-lamp_0_0': [{ x: 0.5, y: 1.6, r: 1.6, color: 0xffb860 }]` (the bulb), and
  `'whisky-in-backbar_0_0': [{ x: 1.5, y: 0.6, r: 1.8, ry: 0.8, color: Glows.WARM, a: 0.5 }, { x: 4.5, y: 0.6, r: 1.8, ry: 0.8, color: Glows.WARM, a: 0.5 }]`.
  Move a spot if the art moved; keep it on the sprite and `r` at most 2.5 (`glows-trams.test.js`).

### Regenerate (in this order)

```bash
python3 tools/generate_house_art.py
python3 tools/generate_houses.py --shops Kanazawa     # prints: built Shop<Kanazawa><n> "Whisky bar · Kanazawa" ... door (10, 28)
python3 tools/config_to_tiled.py <that key> Kanazawa
node tools/play.js lint Kanazawa <that key>            # 0 errors, 0 warnings
node tools/play.js render <that key> /work/media/477-room.png
```

The key is `ShopKanazawa1` on today's master and `ShopKanazawa5` once #475 has landed (rooms are numbered in
door order and the teahouses' doors, row 18, sort first). Use the one the generator prints. Expected
`git status`: `config.json`, `tiled/kanazawa.tmj`, one new `tiled/shopkanazawa<n>.tmj`, six new PNGs, the
hand edits. If an existing PNG shows as modified (same pixels, other bytes), restore it. In `config.json`
only `rooms.Kanazawa` (one transporter more, the collider at `10,28` gone), the new room, the six
`spriteMetadata` / `tileNames` entries and the tail of `tilePalette` change; `ShopKanazawa1..4` (if they
exist), `KanazawaStation` and every other room must show no diff. Nothing outdoors changes to the eye; if
`check_generators.py` says `make_worldmap` drifted, run `python3 tools/make_worldmap.py --pil`.

### Tests

New `tools/tests/kanazawa-whisky-bar.test.js`, on the model of `shooting-gallery.test.js`. The room is found
by its marker, never by key: `Object.entries(cfg.rooms).filter(([, r]) => r.shop && r.shop.host === 'Kanazawa' && r.shop.type === 'whisky')`
is exactly one.

1. **The door.** `shopfronts.py` holds `'kanazawa-whisky-bar': dict(interior='whisky'),`, `roomgen.py`
   `'kanazawa-whisky-bar_0_0': [(1, 3)]`, `generate_houses.py` `'whisky': WHISKY` and no `whisky` in
   `SHOP_BUILDERS`. In `Kanazawa`: no collider at `10,28`, a hidden transporter there into the room at (9,9);
   `9,28`, `11,28`, `12,28` and (9..12, 27) still solid.
2. **The room.** Name `Whisky bar · Kanazawa`; `interior`, `shopEnabled === false`, `shopMenu === 'whisky'`,
   `lanternLight === true`, no `daylight`; marker `{host: 'Kanazawa', door: [10, 28], type: 'whisky'}`; the
   boundary; one transporter `[9, 10, 'Kanazawa', 10, 29, hidden]`; `Collidables`, `Tops`, `Other`,
   `Over Floor`, the 36 non-void `Floor` tiles and the 34 `Colliders` exactly as the table above.
3. **Bumps, seats, the list.** `Interactions.match('whisky-in-counter_0_0', room, Shop.VENUES)` is
   `{kind: 'whisky', group: 'shop', footprint: true}`, and `null` in `cfg.rooms.Kanazawa`; the cask is
   `flavour`, kind `whisky-cask`, its line lower case and at most 100 characters; the wall, back-bar, stool
   and lamp match nothing. `Seats.match('whisky-in-stool_0_0')` is kind `stool`, `pose.face === 'up'`; every
   stool has a counter cell above it and a free cell below. `VENUES.whisky`: title `WHISKY BAR`, sells
   `['highball']`, no `buys`, no `grills`; a Highball bought with `shopWith` in the room (the purchase test
   of `karaoke-bar.test.js`) costs 500, is saved and gives no stamp.
4. **Light.** `DayNight.gradeFor(room, 'night')` is `DayNight.LANTERN_NIGHT` and `null` for `day` (loaded as
   `views.test.js` does); `Glows.spotsFor` gives the lamp one spot and the back-bar two.
5. **Art** (the last test of `shooting-gallery.test.js`, same `PALETTE`). `[cells wide, cells tall, colours
   at least, at most]`: wall `[1, 2, 4, 16]`, backbar `[6, 2, 8, 24]`, counter `[6, 1, 8, 24]`, stool
   `[1, 1, 6, 16]`, cask `[1, 1, 8, 16]`, lamp `[1, 2, 5, 16]`. Size x64, metadata
   `{frameCount: 1, anchorX: 32 / w, anchorY: 32 / h}`, `tileNames`, pixel-doubled, alpha 0 or 255, every
   colour in the palette, none `f3d890`, no colour over half the opaque pixels; the wall has no clear
   pixel, the rest an ink silhouette. The `whisky-in-*` keys of `spriteMetadata` are exactly the six.

Existing tests to edit:

- `kanazawa.test.js`, "buildings are solid" (L226-254): the whisky bar's door is one more opened cell. If
  #475's `teahouseDoor` is there, widen its pattern to `/^kanazawa-(chaya|whisky-bar)/` (the cell is
  `(x + 1, y + h - 1)` for both) and its comment; otherwise add that exception as #475 words it (a hidden
  door into a room whose `shop.host` is this room, the street walkable below). Add
  `'Kanazawa kanazawa-whisky-bar_0_0 10,28'` to the expected list, compared sorted.
- `houses.test.js` (L398): the bar's room key, found by marker as above, joins the expected `others`,
  compared sorted; the comment names #477.
- Nothing else is expected to change: "Whisky bar" is 10 characters, so the HUD counts down on both phones
  (`hud-phone-layout.test.js`); `shopfronts.test.js` reads the tables. Fix what the full run shows, strictly.

### Docs

- `docs/landmarks-and-towns.md`: the Kanazawa bullet (the whisky bar is entered, its room, `generate_houses.py
  --shops Kanazawa`); the Hokuriku build order (the `--shops` run and the room in the `config_to_tiled.py`
  list, if #475 has not added them); "Shop floors": an "And to Kanazawa" sentence for the bar, `WHISKY` in
  the layouts bullet (what is in it, the `hung` and `flags` keys, the stool a seat, the cask's line,
  `lanternLight`), and `whisky` in the `shopMenu` list.
- `docs/shop-and-economy.md`: `whisky-in-counter` and `"whisky"` (#477) in the shop-floor counter row (L23),
  and the WHISKY BAR list.
- `docs/buildings-and-street-props.md`, the indoor glow sentence (L151-153): the whisky bar's lamp and back-bar.

## Data and interfaces

- `config.json`: one new room (marker `shop: {host: 'Kanazawa', door: [10, 28], type: 'whisky'}`,
  `lanternLight: true`); in `Kanazawa` one hidden transporter more and one collider fewer; six
  `spriteMetadata` / `tileNames` entries; the new keys appended to `tilePalette` (nothing reordered).
- `tiled/shopkanazawa<n>.tmj` new, `tiled/kanazawa.tmj` re-seeded; six PNGs in `assets/sprites/`.
- New layout key `whisky`, list id `whisky`, interaction kind `whisky-cask`; two optional `SHOP_LAYOUTS`
  keys, `hung` and `flags`. No save-file change, no new item, no new source file.
- Rooms touched, for the summary: `Kanazawa` (the door only) and the new room. Say that Kanazawa was rebuilt
  with `generate_houses.py --shops Kanazawa`.

## Tests

While working: `node tools/test_game.js whisky kanazawa houses shopfronts karaoke ramen-bar shooting glows seats stale-interiors`.
Once, before the commit:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check                   # the wanderers too: Damian and Julia stand at (11,29), beside the new doorway
python3 tools/check_generators.py          # includes shopfronts
python3 tools/sync_cities.py --check
python3 tools/shopfronts.py                # kanazawa-whisky-bar: open -> the room (whisky); 0 problems
node tools/play.js lint Kanazawa <the room>
node tools/browser/regress.js              # REGRESS_TIME_SCALE=3 in the container (tools/browser/README.md)
```

In a browser (`node tools/browser/serve.js start`, a throwaway script on `tools/browser/browser.js`,
`serve.js stop` after), at 1280x720 with keys and at 844x390 and 390x844 with touch
(`?notitle=1&nointro=1&date=2025-11-05` opens in Kanazawa): stand on (10,29), walk up through the door, walk
the free cells, step up onto a stool and press up again (WHISKY BAR opens; buy a Highball), bump the counter
from (12,6) and each cask, leave by the mat and land on (10,29) with Damian beside you. Once more with
`&tod=night`: the room is dimmer and the two lamps and the bottles glow. Save a screenshot of the room at
each size, the open list, a seat and the night room to `/work/media/` and look at them: the back-bar joins
the wall and the counter, the lamps hang clear of the bottles' labels, the seated player sits on the stool
and under the counter's edge, nothing is cut off, the HUD reads "Whisky bar".

## Risks and open questions

- **#475 touches the same lines and the same town** (`SHOP_TYPES`, `SHOP_DOORS`, `FRONTS`, `VENUES`,
  `Interactions`, the two tests above, the tail of `tilePalette`). Whichever lands second merges and
  regenerates. If this lands first as `ShopKanazawa1`, #475's run renames the room to `5`; nothing here
  names the key (#487 is about that).
- **Phones**: a two-row wall inside the boundary does not show at 844x390 from the lower rows (#481), and a
  portrait phone may shrink to a band after a shop door (#509). Both are open and not this room's; report
  what the screenshots show, do not work round them.
- **Art is the bulk** and is judged by eye against the front, the Izakaya's bar and the pub; the test holds
  only the recipe. The back-bar and counter are 24 colours at most: amber bottles in many shades eat that.
- **`lanternLight` on a `build_shop` room is new.** It comes only from this layout's `flags`; the karaoke
  bar's and ramen bars' tests still hold theirs ungraded.
- **A list of one item.** Widening it (a beer, a snack) is one line in `Shop.VENUES` if the owner wants it.
- **No aisle behind the counter**: a clerk for #466 has nowhere to stand here, as in the karaoke bar and the
  okonomiyaki house. That is #466's to decide.
- No open question blocks this.
