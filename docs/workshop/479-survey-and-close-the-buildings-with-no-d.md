# 479: the buildings with no door, town by town — surveyed, and the three kinds found closed

All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `663e8ade` (this branch's
base), which is 27 commits behind `origin/master` (`5ed5788d`) at review: **rebase onto `origin/master` before
the first commit** and place every addition by the names given here, not by line number (`generate_houses.py`,
`generate_house_art.py`, `shopfronts.py`, `roomgen.py` and `Interactions.js` all grew there with #470-#477's
layouts and #498's landmark rows). The survey below was made on the committed world with a throwaway script, `node tools/play.js render` /
`inspect` / `reach` and the sprites themselves; nothing was built. The rooms surveyed are the same on
`origin/master` (`f143452d`) but for the Sapporo/Asahikawa seam, Toyama's opened machiya and Asahikawa's shut
station hall, none of which changes a row. Pictures: `/work/media/479-*.png`.

## Context

`tools/shopfronts.py` audits fronts that carry a door sprite. A building with no door at all is invisible to
it (its docstring, L23-26, says to give such a building a row by hand). This ticket is the sweep for those, in
Sapporo, Asahikawa, Sendai, Karuizawa, Kanazawa, Toyama, Shirakawa-go and the Tokyo districts (Tokyo, Market,
Park, Palace, Shinjuku), leaving out houses and towers, ramen shops, landmarks and Toyama's houses.

**The survey.** Looked at: every sprite two cells or more each way on a layer above the floor, every
building laid from single tiles (the ported Tokyo maps), whether a transporter stands in its footprint, and
whether the cell under its face can be walked to. Coordinates are the room's own; a sprite is named by its
top-left cell.

| Town | Building | Where | What it is | Decision |
|---|---|---|---|---|
| Market (Asakusa) | the two stall halls either side of the approach (Nakamise) | roofs (20..24, 27..36) and (31..35, 27..36), a three-cell wall under each on row 37 (`shrine-walls_4_1`, `_6_1`, `_7_1`), (22,38) and (33,38) walkable | real buildings, laid from tiles, no door drawn | **opened**: a door at (22,37) and (33,37) into a Nakamise stall room each |
| Sapporo | the arcade's south row, `tanukikoji-south-row-a` x3, `-b` x4 | 3x3 at (17 \| 20 \| 23 \| 26 \| 34 \| 37 \| 40, 40) | the backs of the next street's shops (service doors, shutters): the top row is roof, walked under from the arcade; the face is on row 43, a closed strip no cell of which can be walked to; their fronts are Susukino's ramen counters, neon building and karaoke bar, all open | **shut, with a lasting reason** |
| Asahikawa | `zoo-ticket-booth` | 2x3 at (34,23), walked up to at (34,26) | a ticket window with the clerk drawn in it, no door | **shut, with a lasting reason** |
| Shirakawa-go | `shirakawa-gassho-small` x3 | 4x4 at (17,15), (26,7), (28,14) | farmhouses, door drawn, no door point | a landmark: not this ticket. Its `shut=LANDMARK` row is already on `origin/master` (#498); #499 opens it |
| Sapporo, Park | `sapporo-tv-tower`, `tokyo-tower` | | | landmarks: rows already on `origin/master` (#498); #499 / #500 open them |
| Sendai, Karuizawa, Kanazawa, Toyama, Tokyo, Park, Shinjuku | none | | | nothing to do |

Looked at and left out, with no row (they are not buildings; say so in the summary so the owner can overrule):

- **Gateways walked through**: Market's temple gate and its two wings (20..24 and 31..35, 21..25; the blog
  spot `the temple gate`), the Tanukikoji, ramen-alley and Nagamachi gates, Kanazawa's Ishikawa gate, the
  Asahiyama Zoo gate (#498 leaves a zoo to the owner).
- **Stalls and counters that answer a bump**: Sapporo's two festival tents and three ramen counters,
  Karuizawa's corn stall.
- **Shrine furniture, two cells wide**: the wayside shrine behind the blue torii in Tokyo (45,13; a bell roof
  on a platform base) and Park's closed bell house (46,9; `the temple bell` of the district's description).
- **Open or unreachable**: Toyama's tram shelter (walked under), Asahikawa's fishing tent (on the ice).
- Statues, sculptures, the ferry, the rice racks, the lookout.

Outcome: the two Nakamise halls open into a room of their own kind; the two shut kinds have a declared reason
the audit lists; the survey and how to repeat it are in the docs; three commits, one per town.

## Approach

**Nakamise is the only door to build, so it is built here** (two buildings, one kind: not "more than a
handful"). It goes through the foundation mechanism unchanged:

- The halls are pack tiles (`shrine-walls`), which every hall of that set shares, so the door is **one new
  1x1 sprite of its own, `nakamise-door_0_0`**, in place of the middle wall tile. It gets a `SHOP_DOORS` row
  `[(0, 0)]`, a `SHOP_TYPES` row and `FRONTS['nakamise-door'] = dict(interior='nakamise')`;
  `generate_houses.py --shops Market` then finds, opens and re-runs it like any front. (The pack's own door
  leaf, `shrine-walls_2_2`, is `TEMPLE_DOORS`': another kind's sprite, which the audit skips.)
- The interior is **a `SHOP_LAYOUTS` row, `NAKAMISE`, built by `build_shop`** with its own `ground`, `back`
  and `kit`, exactly as `CRAB` is (L248-259): seven new `nakamise-in-*` sprites in the house look, one row
  tall, so no builder change. Both halls get the same room.
- The counter sells the existing `souvenirs` list (OMIYAGE: Melon Pan, Ramune, Green Tea; "the other towns'
  souvenir shops'", `Shop.js` L970-971). No `Shop.js` change, no new item.
- Market is a ported map: `config.json` is its source and nothing regenerates the door tile. It is placed by
  a one-off snippet (below), as the `adjust-game` skill prescribes for ported rooms.

**The two shut kinds get by-hand `shut` rows** with a lasting reason that starts `no door drawn:` (the
prefix the table already uses for Osaka's gacha rows, and the docs' rule's wording). The audit
accepts a row for a sprite that carries no door (it prints it as `no door drawn`). A test holds the reasons
to the world: if Susukino's back strip is ever opened, or a door point is added, it fails.

**No survey tool.** A list of "big sprites with no transporter" is mostly trees, gates and statues and
needs a judgment per row; the method goes in the docs instead, as #498 does for landmarks.

## Changes

One commit per town, in this order. Each commit adds its own rows to the docs table and its own test.

### Commit 1, Sapporo — `tools/shopfronts.py`, docs, test

- `FRONTS`, in the Sapporo group (after its landmark rows):
  ```python
  # no door drawn: the back of the next street's shops, whose fronts are Susukino's (issue #479)
  'tanukikoji-south-row-a': dict(shut=BACK_WALL),
  'tanukikoji-south-row-b': dict(shut=BACK_WALL),
  ```
  with, beside `LANDMARK`,
  `BACK_WALL = "no door drawn: the back wall of the next street's shops, which open on Susukino; the strip it faces cannot be walked to"`.
- `docs/generators-and-checks.md`, "Shopfronts", a paragraph after "An open front with no row passes ...":
  **"Buildings with no door (the #479 survey)"**. Say: the audit cannot see them; how the survey
  was made (the "Looked at" sentence above, with the three commands); the table above, without the two
  landmark rows' detail (point to "Sealed landmarks" if #498 has landed, else to #498); the left-out list;
  and the rule for the next one: a building gets a door sprite and an `interior` row, something that is not
  one gets `shut='no door drawn: ...'` only if it could be mistaken for one. This commit writes the section with the
  Sapporo row and the "none" row; commits 2 and 3 add theirs. The landmarks
  point to `landmarks-and-towns.md` "Sealed landmarks" (#498 is on `origin/master`).
- `tools/tests/shopfronts.test.js`, a new test **`shopfronts: the doorless buildings of the survey are declared,
  and their reasons hold (#479)`** (the file's `python` helper; `import blog_to_npc as bn`):
  the two families have a `shut` row starting `no door drawn:`; neither `<family>_0_0` is in `sf.door_sprites()`;
  the seven sprites stand at the cells in the table; with `reach = bn.reachable_cells(cfg, 'Sapporo')`, no
  cell `(x..x+2, 43)` under any of them is in `reach`, and `(x+1, 40)` is (the roof is walked under).

### Commit 2, Asahikawa — `tools/shopfronts.py`, docs, test

- `FRONTS`, in the Asahikawa group: `'zoo-ticket-booth': dict(shut='no door drawn: a ticket window, served through the glass')`,
  under a comment naming #479.
- The docs table's Asahikawa row; in the test above: the row starts `no door drawn:`, the sprite is not in
  `door_sprites()`, it stands at (34,23) and no transporter of Asahikawa is in (34..35, 23..25).

### Commit 3, Market — the Nakamise doors and rooms

**`tools/generate_house_art.py`**: a section after the last shop interior's (immediately before `SPRITES`), "the Nakamise
stalls of Asakusa (issue #479)", eight builders and eight `SPRITES` rows (label = key without `_0_0`); list
them in the module docstring after the last shop interior's. Drawn at 32px a cell with `hl`, rectangles and
pixels only. The seven `nakamise-in-*` use `hl.RAMPS` tones and the ink only; what stands keeps its outer
pixel free and ends with `hl.outline(im)`, as the crab shop's pieces do.

| key (`_0_0`) | cells | what it is |
|---|---|---|
| `nakamise-door` | 1x1 | the doorway in a hall's street wall, between the pack's `shrine-walls_4_1` and `_7_1`. Rows 0-4 and 29-31 are `shrine-walls_6_1`'s own colours, so the beam and the sill run through: `080d16`, `3c3f79`, `86624f`, `1f1f3b`, `4b6396`, and `86624f`, `86624f`, `080d16`. Between them: a timber jamb three pixels wide each side (`86624f`, inner line `1f1f3b`), the opening dark (`night` 0 and 2 in scanlines), a stone threshold on rows 27-28 (`steel` 3 over 2), and a noren across rows 5-16: three indigo panels (`blue` 1, right edge `blue` 0, top row `blue` 2) one pixel apart, a cream roundel (`cream` 3) on the middle one. Fills its cell, no outline |
| `nakamise-in-floor` | 1x1 | stone flags: two courses of 16px slabs, the lower half a slab along, `steel` 4 with a `steel` 5 top-left edge and `steel` 3 joints (the shape of `crab_floor`). Tiles in both directions |
| `nakamise-in-wall` | 1x1 | solid, tiles sideways: a vermilion beam (rows 0-3: `red` 2, `red` 1, `red` 1, `red` 0), cream plaster (`cream` 3, a `cream` 2 row under the beam), a vermilion post three pixels wide at x 0-2 the full height, a timber wainscot on rows 24-31 (`gold` 1 / `gold` 0 scanlines under a `gold` 2 rail) |
| `nakamise-in-sign` | 3x1 | on the wall: a cream board in a red frame with 仲見世 in ink (`hl.text`, centred), a round red paper lantern at each end with black bands top and bottom, unlit |
| `nakamise-in-stall-fans` | 2x1 | a stepped timber stall under a red-and-white striped valance: open folding fans (gold, blue, red), a white fox mask with red ears, pinwheels on sticks |
| `nakamise-in-stall-cats` | 2x1 | three steps under a red cloth: white lucky cats with a red collar and one paw up on the upper steps, red daruma with cream faces on the lower |
| `nakamise-in-counter` | 2x1 | the till: a timber counter (the body of `crab_counter`), on it an iron ningyo-yaki mould (`steel` 0 / 1) with a row of small brown cakes (`gold` 1 / 2), a paper bag, an old till at the right |
| `nakamise-in-senbei` | 1x1 | two glass jars of round rice crackers on a low timber stand, a price card |

Look at them with `--preview <file>` and the room with `play.js render`.

**`tools/generate_houses.py`**

- After the last layout (`WHISKY` on `origin/master`), with a comment (the Nakamise stall halls of Asakusa, #479: a stall of fans and masks
  and one of lucky cats against the back wall, the counter with its cake mould in the middle row, jars of
  rice crackers):
  ```python
  NAKAMISE = dict(wall='wwNnnww',
                  floor=['Ff...Mm',
                         '.......',
                         '.Kk..J.',
                         '.......',
                         'J.....J'],
                  door=3, ground=lambda c, r: 'nakamise-in-floor_0_0', back='nakamise-in-wall_0_0',
                  kit={'N': ('nakamise-in-sign_0_0', 3), 'F': ('nakamise-in-stall-fans_0_0', 2),
                       'M': ('nakamise-in-stall-cats_0_0', 2), 'K': ('nakamise-in-counter_0_0', 2),
                       'J': ('nakamise-in-senbei_0_0', 1)})
  ```
- `SHOP_LAYOUTS`: add `'nakamise': NAKAMISE`.
- `SHOP_TYPES` (at the end), under `# Asakusa (issue #479): the two stall halls of Nakamise`:
  `'nakamise-door': ('Nakamise', 'souvenirs', 'office-shelf-snacks_0_0'),    # its layout has no S`.
- `SHOP_FLAVOUR`: add `'nakamise-in-counter'` and `'nakamise-in-stall'` (both stalls), so `check_interior`
  proves the till and the two stalls can be bumped from the cell in front, as the crab shop's tanks are. Not the
  jars: the two in the front corners are bumped from the side and the check looks only below (the crab shop's
  crates are left out the same way).
- Module docstring, the third-kind paragraph: Asakusa's two Nakamise halls in the list of fronts, and
  one sentence on `NAKAMISE` beside `CRAB`.

**`tools/roomgen.py`, `tools/shopfronts.py`**

- `SHOP_DOORS`: add `'nakamise-door_0_0': [(0, 0)]`; the comment above gains "and the two Nakamise
  halls of Asakusa, whose door is a sprite of its own in a wall of pack tiles (issue #479)".
- `FRONTS`: a new group before Osaka's, `# Tokyo: Asakusa's two Nakamise stall halls (the door is the sprite)`,
  `'nakamise-door': dict(interior='nakamise')`.

**`src/utils/Interactions.js`**, after the last shop `venue` rule (Kanazawa's whisky bar on `origin/master`):

```js
// the Nakamise stall halls of Asakusa (issue #479; tools/generate_houses.py NAKAMISE): the counter is the till
{ kind: 'venue', group: 'shop', pattern: /^nakamise-in-counter/, footprint: true, room: 'venue' },
{ kind: 'nakamise-fans', group: 'flavour', pattern: /^nakamise-in-stall-fans/, footprint: true, say: 'folding fans, fox masks and pinwheels. every one of them says asakusa on the back' },
{ kind: 'nakamise-cats', group: 'flavour', pattern: /^nakamise-in-stall-cats/, footprint: true, say: 'a hundred lucky cats wave at you at once. the daruma just stare, one eye still blank' },
{ kind: 'nakamise-senbei', group: 'flavour', pattern: /^nakamise-in-senbei/, footprint: true, say: 'rice crackers in glass jars, brushed with soy sauce. the smell follows you down the street' },
```

**The map, then the rooms** (in this order):

```bash
python3 tools/generate_house_art.py
python3 - <<'EOF'          # one-off: Market is a ported map, config.json is its source
import sys; sys.path.insert(0, 'tools')
import roomgen as rg
cfg = rg.load_config()
L = {l['name']: l['tiles'] for l in cfg['rooms']['Market']['layers']}
for xy in ('22,37', '33,37'):
    assert rg._pal[L['Collidables'][xy]] == 'shrine-walls_6_1' and rg._pal[L['Non-Collidables'][xy]] == 'shrine-walls_3_1', xy
    L['Collidables'][xy] = rg.pidx('nakamise-door_0_0')
    del L['Non-Collidables'][xy]          # the lattice drawn over the wall tile
rg.save_config(cfg)
EOF
python3 tools/generate_houses.py --shops Market
python3 tools/config_to_tiled.py Market ShopMarket1 ShopMarket2
node tools/play.js lint Market ShopMarket1 ShopMarket2
python3 tools/make_worldmap.py --pil
```

Expected from `--shops Market`: two `built` lines, `ShopMarket1 "Nakamise · Asakusa 1"` (door (22,37)) and
`ShopMarket2 "Nakamise · Asakusa 2"` (door (33,37)), none skipped (no NPC position and no blog spot is on
either door or on (22,38) / (33,38): checked). `git diff --stat` must show, in `config.json`, only Market's
two tiles, two colliders and two transporters, the two rooms, the palette tail and the eight sprites'
`spriteMetadata` / `tileNames`. If the base has moved to hold #487's keys, the two room keys are whatever
that scheme gives; use them throughout.

**Docs**

- `docs/generators-and-checks.md`: the Market row of the survey table.
- `docs/landmarks-and-towns.md`, "Shop floors": after the last "And to ..." paragraph, **"And to Asakusa (#479)"**: the
  two halls, their door sprite and cells, `ShopMarket1` / `2`, `generate_houses.py --shops Market`, the
  `NAKAMISE` floor and its eight sprites, the list, the three pieces that say a line, and that the door tile
  is a hand edit of a ported map. One sentence in "The temple's main hall": the two halls on the stall
  street are entered.
- `docs/shop-and-economy.md`: the bump table's counter row gains `nakamise-in-counter` (`souvenirs`),
  and the three flavour pieces where the crab shop's are described.

**Tests**: new `tools/tests/nakamise.test.js`, on the model of `crab-shop.test.js`:

1. **Rooms.** The rooms whose `shop.host` is `Market` are exactly the two, named `Nakamise · Asakusa 1` / `2`,
   `interior`, `shopEnabled === false`, `shopMenu === 'souvenirs'`, marker
   `{host: 'Market', door: [22, 37] | [33, 37], type: 'souvenirs'}`, boundary
   `[[6,5],[13,5],[13,10],[10,10],[10,11],[9,11],[9,10],[6,10]]`, one transporter `[9, 10, 'Market', 22 | 33, 38, hidden]`.
   Each room's `Collidables` is exactly: `nakamise-in-wall_0_0` on (6..12, 4), `-stall-fans` (6,5),
   `-stall-cats` (11,5), `-counter` (7,7), `-senbei` (11,7), (6,9), (12,9); `Other` is `[['8,4', 'nakamise-in-sign_0_0']]`;
   `Over Floor` is the mat at `9,10`; `nakamise-in-floor_0_0` on (6..12, 5..9) and `9,10`; the two rooms'
   layers are equal.
2. **The street.** Market's `Collidables` holds `nakamise-door_0_0` at exactly `22,37` and `33,37`, nothing on
   `Non-Collidables` there, `shrine-walls_4_1` / `_7_1` still either side with their colliders, no collider on
   the two door cells, a hidden transporter on each to `(9, 9)` of its room; the temple's two leaves still
   lead to `TempleMarket1`.
3. **Bumps.** `nakamise-in-counter_0_0` matches `{kind: 'souvenirs', group: 'shop', footprint: true}` in the
   room (`{ souvenirs: {} }`) and `null` in `cfg.rooms.Market`; the two stalls and the jars are `flavour` with
   a lower-case line of at most 100 characters; the wall, sign, floor and door match nothing. A Ramune bought
   with `shopWith` in `ShopMarket1` (kind `souvenirs`) is paid for, saved, and gives no stamp.
4. **Art.** The eight PNGs: size (cells x 64), metadata `{frameCount: 1, anchorX: 32 / w, anchorY: 32 / h}`,
   `tileNames`, pixels doubled, alpha 0 or 255. The seven `nakamise-in-*`: every colour in `house_look.RAMPS`
   or the ink (read as `crab-shop.test.js` L92-95 reads them), at most 24 colours; the floor and
   wall have no clear pixel, the four that stand have an ink silhouette. The door: no clear pixel, every
   colour in the ramps or in `shrine-walls_6_1.png`, and its rows 0-9 and 58-63 equal that tile's.
5. **Tables.** `FRONTS['nakamise-door']`, the `SHOP_DOORS` row and `SHOP_LAYOUTS['nakamise']` are there (read
   through `python`, as `shopfronts.test.js` does); `sf.audit('.') == []`.

`shopfronts.test.js`'s "table and generate_houses.py agree" test, `hud-phone-layout.test.js` ("Nakamise" is 8
characters: it counts down on both phones), `stitched-city.test.js`, `temple.test.js` and
`stale-interiors.test.js` need no edit and must still pass.

## Data and interfaces

- `tools/shopfronts.py`: `BACK_WALL`; four new `FRONTS` rows (three `shut`, one `interior='nakamise'`).
- `roomgen.SHOP_DOORS`, `generate_houses.SHOP_TYPES` / `SHOP_LAYOUTS` / `SHOP_FLAVOUR`: one entry each. New
  layout key `nakamise`; no new list id (`souvenirs`); new interaction kinds `nakamise-fans`, `nakamise-cats`,
  `nakamise-senbei`.
- `config.json`: rooms `ShopMarket1`, `ShopMarket2`; in `Market` two `Collidables` tiles changed, two
  `Non-Collidables` tiles and two colliders removed, two hidden transporters added; eight `spriteMetadata` and
  `tileNames` entries; the new keys appended to `tilePalette`.
- `tiled/shopmarket1.tmj`, `shopmarket2.tmj` new, `tiled/market.tmj` re-seeded, eight PNGs, `assets/map`
  rebuilt. `devhouse.world` is not touched (interiors stay out of it). No save-file change.
- Rooms touched, for the summary: `Market` (two cells), `ShopMarket1`, `ShopMarket2`. Sapporo and Asahikawa
  maps are not touched.

## Tests

Commits 1 and 2 change one table, a doc and a test: `node tools/test_game.js shopfronts` and
`python3 tools/check_generators.py shopfronts` are enough for them. While working on commit 3:
`node tools/test_game.js nakamise shopfronts crab-shop temple stitched hud-phone stale-interiors`. Once, on
the final state, before commit 3:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py          # every generator ok, `ok    shopfronts.py`, the world map not stale
python3 tools/sync_cities.py --check
python3 tools/shopfronts.py                # ShopMarket1 / 2 open (nakamise); the three shut rows as `no door drawn`
node tools/play.js lint Market ShopMarket1 ShopMarket2 Sapporo Asahikawa
node tools/browser/regress.js              # REGRESS_TIME_SCALE=3 in the container (tools/browser/README.md)
```

In a browser (`node tools/browser/serve.js start`, a throwaway script, `stop` after), at 1280x720 with keys
and at 844x390 and 390x844 with touch (`?touch=1&notitle=1&nointro=1`): stand on Market (22,38), walk up
through the west door, walk the room's free rows, bump the counter (OMIYAGE opens; buy one thing), the two
stalls and a jar, leave by the mat and land on (22,38); the same through the east door from (33,38). Look at
a screenshot of the street front and of the room at each size, saved to `/work/media/`: the door's beam and
sill line up with the wall tiles either side, the roof above still covers row 36, the sign sits on the wall,
nothing is cut off, the HUD reads "Nakamise". Sapporo and Asahikawa change nothing a player sees and need no
browser run; say so.

The summary lists the survey table (town, building, decision), the left-out list, the rooms touched and what
was not checked.

## Risks and open questions

- **Four calls the owner may not share**, all cheap to flip and all named in the summary: the arcade's south
  row as a back wall; the ticket booth as a window; the wayside shrine and the bell house as furniture; the
  temple gate's wings as part of a gateway.
- **Both halls get the same room.** One family, one layout. A second dress would be a second door sprite and
  layout key (as the two teahouse rooms of #475); not asked for.
- **A drawn door between pack tiles.** It copies the wall tile's beam and sill rows so the lines run through;
  the browser check looks at exactly that. If it reads wrong, redraw the door, do not touch the pack tiles.
- **Market is a ported map**: the door tile is a hand edit and no generator restores it. #507 keeps Market's
  buildings and changes its edges only; `generate_houses.py` finds the door by its sprite, so a moved hall
  needs only a re-run.
- **Overlap**: #498 is on `origin/master`: it added rows to `FRONTS` (the three landmarks above among them),
  reworded `LANDMARK` and added failure 6 (a row whose sprite is another kind's door); none of the four rows here
  is one. #470-#477 landed layouts, sprites and rules next to these; everything here is a new line or section, and a `config.json`
  conflict is settled by re-running the "map, then the rooms" block on the merged tree.
- **Portrait phones after a shop door** have an open bug (#509). If the 390x844 walk shows it, report it and
  do not fix it here.
- The `souvenirs` list is titled OMIYAGE and is shared with Asahikawa's woodcraft shop and Karuizawa's jam
  shop. A list of Asakusa's own (ningyo-yaki, senbei) is new items, icons and effects: not this ticket.

## Review

Design review, read against `origin/master` at `5ed5788d` (27 commits ahead of this branch's base); nothing was
built. Confirmed on master: the seven south-row sprites at (17..40, 40) with none of (x..x+2, 43) reachable and
(x+1, 40) reachable (Sapporo is now a district of `HokkaidoCity`; `reachable_cells` floods the city, same
answer); `zoo-ticket-booth` at (34,23); Market's (22,37) / (33,37) are `shrine-walls_6_1` under a
`shrine-walls_3_1` lattice with a `gk_blank` collider, (22,38) / (33,38) reachable, no NPC or blog spot on any of
the four cells, no `Shop*` room for Market yet; `rg.open_door` takes the door collider off (so the one-off
snippet need not); `find_houses` names the rooms `Nakamise · Asakusa 1` / `2` from Market's `name`; `SX, SY = 6, 5`
so the test's cells are right; `build_shop` takes `ground` / `back` / `kit` unchanged; `Interactions.match` turns a
`room: 'venue'` rule into the room's `shopMenu` (`souvenirs`); every ramp tone named exists in `house_look.RAMPS`.
No new building appeared on master in any surveyed town (only roads and snowbanks moved in Sapporo/Asahikawa).

| # | Criticism | Fix | Adopted |
|---|---|---|---|
| 1 | The branch is 27 commits behind; every line number in Changes is stale on master (`CRAB` is L302 there, `SHOP_FLAVOUR` L416, many layouts and venue rules follow the crab shop's). Placing by line number would put rows in the middle of other tickets' blocks. | Rebase first; anchor each addition by name (after the last layout, the last `venue` rule, the last art section before `SPRITES`, the end of `SHOP_TYPES`). | Yes, in the header and Changes |
| 2 | #498 has landed: `shirakawa-gassho-small`, `sapporo-tv-tower` and `tokyo-tower` already have `shut=LANDMARK` rows, and "Sealed landmarks" exists. The table said #498 "gives" them, and the docs paragraph hedged on it. Tokyo Tower stands in Park, not Palace. | Table rows say the rows are already there; the docs paragraph points to "Sealed landmarks"; the overlap note says #498 is landed. | Yes |
| 3 | The new reasons start `no door:`, a third wording beside the table's `no door drawn:` (Osaka's gacha) and the docs' rule "(a sign tower, no door drawn)". | Use `no door drawn:` for both rows, the test and the docs rule. | Yes |
| 4 | Only the counter goes into `SHOP_FLAVOUR`, so nothing in the generator proves the two stalls, which say a line, can be bumped; the crab shop puts its tanks there. | Add `'nakamise-in-stall'`. Not the jars: `check_interior` looks only below a piece, and the corner jars are bumped from the side (as the crab shop's crates, also left out). | Yes |
| 5 | The south row's drawn face has two grey service doors a player can see from the alley; a player may read them as doors. | None needed: the face's row cannot be walked to, which the test holds; the reason says so. Named in the summary as one of the owner's calls (already in Risks). | No change |
| 6 | The temple gate's west wing has a vending machine and a small booth at its base, which reads as a shop front. | It is part of the gateway the player walks through and the vending machine already answers a bump; the design lists it as an overrulable call. | No change |
| 7 | The shut rows are not seen by the audit (which only checks the sprite exists), so a stale reason would pass `check_generators.py`. | Already covered: the new `shopfronts.test.js` test holds each reason to the world. | No change |
| 8 | A tool to repeat the survey was considered and dropped. | Agreed: a list of big sprites with no transporter is mostly trees, gates and statues; the method in the docs is the right weight. | No change |

Nothing here needs the owner's decision before implementation.
