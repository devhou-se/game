# Landmarks and the generated towns (Osaka, Sendai, Sapporo, Asahikawa)

Named landmark sprites, adding one, the generated towns of Osaka and Hokkaido (snow, konbini per host, build order), and house interiors.

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

### Featured locations / landmarks (issue #17)

Named landmarks are ordinary multi-cell sprites on a room's `Collidables` layer (Y-sorted by their feet:
solid at the base, walk-behind above), each wrapped in a prefab so generators can `b.stamp()` them:

| Landmark | Room | Sprite key | Art |
|---|---|---|---|
| Tokyo Tower | Park (Shiba Park, south of the palace across the avenue), 8x15 at (8,17), prefab `tokyo-tower`; its door is the waist's two middle cells, (11,29) and (12,29), into Foot Town and up to the Main Deck (#500) | `tokyo-tower_0_0` (one sprite; Park's copy of the feet, `tokyo-tower-feet`, is retired since #504), and the door drawn over it by `tokyo-tower-entrance_0_0` | the team's line drawing (`art-source/line-art/`) painted in the GuttyKreum house look by `tools/generate_tokyo_art.py` (#308); the team's art is still wanted (#70) |
| Tokyo Station | Palace (Marunouchi, south-east of the palace, across the avenue from Shiba Park), 41x8 at (7,2), door (27,9); the line ends under its west wing (#506) | `tokyo-station_0_0` | the team's line drawing (`art-source/line-art/`) painted in the GuttyKreum house look by `tools/generate_tokyo_art.py` (#308); the team's art is still wanted (#70) |
| Tsutenkaku Tower | Osaka | `osaka-tsutenkaku_0_0` (prefab `tsutenkaku`) | shaded pixel art on the placeholder's silhouette and cells, by `tools/generate_osaka_art.py` (#397); the old placeholder `tsutenkaku_0_0` (the line drawing painted by `tools/generate_tsutenkaku.py`) is still drawn but no longer placed |
| The Shinsekai gate | Osaka | `osaka-shinsekai-arch_0_0` | `tools/generate_osaka_art.py` (#397); label `the Shinsekai gate` |
| The Dotonbori boat pier | Osaka | `osaka-boat-pier_0_0` | `tools/generate_osaka_art.py` (#397); label `the Dotonbori boat pier` |
| The crab sign | Osaka | `osaka-crab-restaurant_0_0` | `tools/generate_osaka_art.py` (#397); label `the crab sign` |
| Dotonbori entrance arch | Osaka | `dotonbori-arch_0_0` | GuttyKreum Dotonbori pack via `tools/extract_dotonbori.py` |
| Dotonbori ferris wheel | Osaka | `dotonbori-wheel_0_0` | GuttyKreum Dotonbori pack via `tools/extract_dotonbori.py` |
| The gondola you board at the wheel's foot | Osaka | `wheel-boarding_0_0` | one of the wheel's own gondolas, cut from its sprite with the door open, by `tools/generate_wheel_art.py` (see "A turn on the Dotonbori wheel") |
| Sapporo Clock Tower | Sapporo | `sapporo-clock-tower_0_0` | drawn in the house look by `tools/generate_hokkaido.py` |
| Sapporo TV Tower | Sapporo | `sapporo-tv-tower_0_0` | drawn in the house look by `tools/generate_hokkaido.py` |
| Sapporo Station front (the star clock), the red-brick government hall (Akarenga) | Sapporo | `sapporo-station-front_0_0`, `sapporo-akarenga_0_0` | shaded pixel art drawn by `tools/generate_sapporo_art.py` |
| Asahikawa Station's glass hall, Asahibashi (the green arch bridge), the ramen alley gate, the Asahiyama Zoo gate | Asahikawa | `asahikawa-station-front_0_0`, `asahibashi-deck_0_0` (with `-arch-w`, `-arch-e`, `-brace`), `asahikawa-ramen-gate_0_0`, `zoo-gate_0_0` | shaded pixel art drawn by `tools/generate_asahikawa_art.py` |
| Date Masamune statue (Aoba Castle ruins) | Sendai | `sendai-masamune_0_0` | shaded pixel art drawn by `tools/generate_sendai_art.py` |
| Zuihoden | Sendai | `sendai-zuihoden_0_0` | shaded pixel art drawn by `tools/generate_sendai_art.py` |
| The pub (HUB) | Sendai | `sendai-pub_0_0` | shaded pixel art drawn by `tools/generate_sendai_art.py`; its door opens into `PubSendai1` (see "The Sendai pub") |
| Nikka distillery kiln house | Sendai | `sendai-kiln_0_0` | shaded pixel art drawn by `tools/generate_sendai_art.py`; its door opens into `DistillerySendai1` (see "The Nikka distillery's tasting bar") |
| Matsushima sightseeing boat, pier, islets | Sendai | `matsushima-*_0_0` | drawn by `tools/generate_sendai_art.py` in the house look (#329): grey-white faceted rock in the shore boulders' tones under ragged pines, the boat in three-quarter view, the pier's boards and posts in plan |
| Fukuoka Tower | Fukuoka | `fukuoka-tower_0_0` | shaded pixel art drawn by `tools/generate_fukuoka_art.py`; the doorway in its foot is a lift up to `DeckFukuoka1` (see "Fukuoka Tower's deck") |
| Yatai stalls (ramen, yakitori, oden) and their lantern posts | Fukuoka | `yatai-ramen_0_0`, `yatai-yakitori_0_0`, `yatai-oden_0_0`, `yatai-lanterns_0_0` | shaded pixel art drawn by `tools/generate_fukuoka_art.py` |
| Canal City and its fountain | Fukuoka | `canal-city_0_0`, `canal-fountain_0_0` | shaded pixel art drawn by `tools/generate_fukuoka_art.py`; the mall's two door leaves open into `MallFukuoka1` (see "Canal City's atrium") |
| Kushida shrine's Yamakasa float | Fukuoka | `hakata-yamakasa_0_0` (beside a `shrine-red` hall) | shaded pixel art drawn by `tools/generate_fukuoka_art.py` |
| Dazaifu Tenmangu: hall, arched bridge, plum trees | Fukuoka | `dazaifu-hall_0_0`, `dazaifu-bridge_0_0`, `plum-tree_0_0` | shaded pixel art drawn by `tools/generate_fukuoka_art.py` |
| Kanazawa Castle's Ishikawa gate | Kanazawa | `kanazawa-ishikawa-gate_0_0` | shaded pixel art drawn by `tools/generate_hokuriku_art.py` |
| Kenrokuen's Kotoji lantern | Kanazawa | `kanazawa-kotoji_0_0` | shaded pixel art drawn by `tools/generate_hokuriku_art.py` |
| Higashi Chaya teahouses, the whisky bar | Kanazawa | `kanazawa-chaya-a/-b_0_0`, `kanazawa-whisky-bar_0_0` | shaded pixel art drawn by `tools/generate_hokuriku_art.py` |
| Gassho farmhouses, the suspension bridge, the viewpoint, the peaks | Shirakawago | `shirakawa-*_0_0` | shaded pixel art drawn by `tools/generate_hokuriku_art.py` |
| Glass Art Museum, tram and stop, black-ramen shop, port observation tower | Toyama | `toyama-*_0_0` | shaded pixel art drawn by `tools/generate_hokuriku_art.py` |
| Himeji Castle: the keep, a corner turret, the gatehouse, the white wall, the moat bridge | Himeji | `himeji-keep_0_0`, `himeji-turret_0_0`, `himeji-gate_0_0`, `himeji-wall_0_0`, `himeji-bridge_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` (see "Kansai") |
| Koko-en's roofed gate and its north-south walls | Himeji | `himeji-kokoen-gate_0_0`, `himeji-kokoen-wall-v_0_0`, `-v-top_0_0`, `-v-end_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` |
| Okayama Castle: the black "crow" keep | Okayama | `okayama-keep_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` (see "Kansai") |
| Korakuen: the Tsukimi bridge, the red-crowned cranes, Yuishinzan (the hill), the stones at the bend's inner corner | Okayama | `okayama-bridge_0_0`, `okayama-crane_0_0`, `okayama-mound_0_0`, `okayama-bank-rock_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` |
| The Momotaro statue, the Bizen-ware stall | Okayama | `okayama-momotaro_0_0`, `okayama-bizen-stall_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` |
| Todaiji: the Great Buddha Hall, the Nandaimon gate | Nara | `nara-daibutsuden_0_0`, `nara-nandaimon_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` (see "Kansai") |
| Kasuga Taisha: the torii, the stone lanterns (the hall is the stock `shrine-red`) | Nara | `nara-kasuga-torii_0_0`, `nara-stone-lantern_0_0` | in the house look, drawn by `tools/generate_kansai_art.py` |
| The deer of Nara Park, the deer cracker stall | Nara | `nara-deer-doe_0_0`, `nara-deer-stag_0_0` (cut from the UrbanAccessoriesv2 sheet by `tools/extract_street.py`), `nara-deer-bow_0_0`, `nara-senbei-stall_0_0` | the bowing deer and the stall drawn in the house look by `tools/generate_kansai_art.py` |

The three placeholders are line drawings with colour laid on (#271): the drawing is kept in
`../art-source/line-art/`, `tools/line_art.py` paints it by rule (regions of the drawing take a material, small
ones on a wall become window panes, the lines take a shade of what they cross; its docstring has the rules) and
the two tools only say which part is which material. The outline and every line are the drawing's own, and the
test below fails if a sprite's alpha differs from its drawing's by a pixel: to change a shape, change the drawing. The
two Tokyo ones bring the pack's materials (#308) and pass `paint` the pack's glass and a `texture` per
material, so the station's roof is kawara, its brick has courses and every window is dark glass with a glare;
Tsutenkaku is still in the old house palette until #296.

The three placeholders (and the team's art, when it replaces them: a PNG of the same size needs no map or code
change) have to fit a map that is not theirs to move, and `tools/tests/landmark-placeholders.test.js` holds them
to it: Tokyo Station's picture is clear over its forecourt (the cells (16..18, 7) and (22..24, 7) of its bottom
row; the small towers either side of the centre block come down to the foot of the row above), where Palace's
shrub gardens, lamp posts and a vending machine stand inside its
footprint, its pavilions' feet are as wide as the cells Palace keeps solid under them (see "Tokyo Station's
footprint" below), and it is clear in its top two rows outside the turrets, the domes and the centre gable, where
Palace's passing train runs behind the roof; the cells you walk through between Tokyo Tower's feet and under
Tsutenkaku's archway stay see-through (the lift hall's entrance, issue #519, is its own sprite on `Over Floor`
and shows through the arch; Tokyo Tower's door, issue #500, is in its waist above them, drawn by a sprite of its
own over the tower, so the tower's picture is untouched). (The towers themselves are solid, as their drawings are: the game fades
them over the player, see `occlusion.md`.)

- **Tokyo Station's footprint** (issue #259): the sprite is 41x8 cells at Palace (7,2), but only its two
  pavilions (columns 10..14 and 40..44) and the entrance (26..28) come down into its bottom row, row 9; the
  wings end in row 8. So Palace's `Colliders` are solid over rows 2..8 and, in row 9, only under those and
  under the forecourt (the gardens, lamps and vending machine at columns 23..31, which show where the sprite
  is clear); the door is (27,9). The rest of row 9 is paving the player walks on, drawn in front of the
  sprite (a character in its bottom row sorts past its feet). The whole rectangle used to be solid, and a
  player walking north stopped a cell and a half short of a wing with nothing in the way. Row 8 stays solid
  though the foot of it is paving: someone standing there would be drawn under the wall. A redrawn station keeps
  this ground line (#70) or moves the colliders with it: `map-data.test.js` fails on a solid bottom-row cell
  with nothing standing on it and on an open cell under the art.
- **Tokyo Tower's site** (issue #504): the tower stands in the round dirt plaza in Shiba Park's south-west,
  top-left Park (8,17), its feet on rows 30-31 with three plaza rows in front of them and its mast ending a row
  under the Devhouse. Park is a ported map, so it was stamped once, not generated:
  `stamp_prefab.py Park --remove sakura-small 7 31 --add shrub-large ...` (the bed, below), then
  `stamp_prefab.py Park --add tokyo-tower 8 17 --allow-overlap` (its picture covers the shrubs and trees
  behind it). The `tokyo-tower` prefab collides on the waist over the legs, Park (9..14, 29), and on the feet,
  (8, 30), (9, 30), (14, 30), (15, 30), (8, 31), (15, 31); the cells between the legs are open and see-through.
  The lattice above is not solid, so the plaza behind it is planted: eight `shrub-large` in a stepped bed at
  (10..13, 23..24) and (9..14, 25..28), the plaza cells where `Occlusion`'s sample points say a character would
  be hidden. Seven open cells are left under the upper decks, the one-cell path from the Devhouse lot and its
  mouth, (11..12, 19..20), (12, 21), (11..12, 22): the tower fades there, the game's rule for tall art
  (`occlusion.md`). The sakura at (7,31) was removed so the walk round the west foot stays open. A post about
  the tower stands at (12,32), in front of the feet (`LANDMARKS` in `blog_to_npc.py`). Since #500 the waist's
  two middle cells, (11,29) and (12,29), are the tower's door, drawn by `tokyo-tower-entrance_0_0` laid over the
  tower, and the Jogger, whose home was (12,30) under the east leaf, runs from (18,35) on the south walk
  ("Tokyo Tower's Foot Town and Main Deck").
  `tools/tests/tokyo-tower.test.js` holds all of it. Until #504 the tower stood at Palace (8,6), in the road in
  front of Tokyo Station, its feet in Park's rows 0-2 as a copy the stitched city dropped.
- **Osaka** (`tools/generate_osaka.py`, 50x46) is a generated town reached by train, and the town of the
  stitched city `KansaiCity` (see "Kansai": Himeji is walked to from its west edge, Okayama from Himeji's, and
  Nara from its east edge):
  station house -> arch over the main street -> boardwalk -> the canal bridge -> the crossing on Canal-side
  Avenue -> Tsutenkaku, with the ferris wheel on the north bank (a gondola at its foot is boarded for one turn and the view:
  see "A turn on the Dotonbori wheel", issue #242) and MOS Burger at the bank's east end (see "MOS Burger in
  Osaka", issue #377). The Dotonbori canal (rows 20-22) runs the whole width of
  the map under the bridge and carries the ambient boats (issue #61, see Ambient Traffic); the avenue is
  its one road and the main street meets it at a signalled crossing (#396, see Street accessories); the
  ground is banded - grey brick to row 16, boardwalk on rows 17-19 and the quay on row 23, retro paving on
  rows 29-43 (#396). On it (#397): the north bank's fronts with their feet on row 16 (the office block, the
  Devhouse with a neon pole either side, Don Quijote, the okonomiyaki front (18,13), the arch, the crab
  restaurant (29,12), the wheel, MOS Burger (45,13)); on the boardwalk the boat pier (11,17), whose sign row
  is the one way west to the Devhouse and the office block's doors, and a canal rail on row 19, open at the
  pier's gate, the deck and under the wheel (columns 32-44); the Shinsekai gate (22,25) at the south end of
  the crossing; in Shinsekai a row of fronts with feet on row 37 either side of the tower (kushikatsu, shogi,
  gacha, gyoza on columns 4-18; arcade, gacha, shooting gallery, standing bar, ramen on 32-47) over the
  lantern-lit plaza (rows 38-43). The fronts' doors are sealed but for eight that open into shop floors
  (#398, #470, #471, #472, #473, #474, `generate_houses.py --shops Osaka`, see Shop floors): the okonomiyaki front (19,16) into
  `ShopOsaka_19_16`, the crab house (30,16) into `ShopOsaka_30_16`, and in Shinsekai the kushikatsu counter (6,37), the
  shogi parlour (10,37), the gyoza izakaya (15,37), the retro arcade (34,37) into `Arcade · Osaka` (a room of its own: cabinets, crane
  machines and a prize counter, nothing sold), the shooting gallery (39,37), the tachinomi (41,37) and the dragon
  ramen shop (45,37) into `ShopOsaka_6_37, ShopOsaka_10_37, ShopOsaka_15_37, ShopOsaka_34_37, ShopOsaka_39_37, ShopOsaka_41_37, ShopOsaka_45_37`; Tsutenkaku's archway (24..25,40) opens into its lift lobby `ShopOsaka_24_40`
  and up to `DeckOsaka1` (#519, see "Tsutenkaku's lobby and deck"); sign tower A and the gacha fronts stay shut (see "Osaka's shopfronts" below). No takoyaki stand (the wheel's box can spare no cell), and the
  sprinter billboard, sign tower B and the wheel mall are drawn but not placed. Two districts, split at rows
  28/29 where the paving changes: `dotonbori` (2,9)-(47,28), its label stand (31,18), and `shinsekai`
  (2,29)-(47,44), stand (20,40); the boat pier's label stands at (14,18) and the gate's at (20,29), in
  Shinsekai. One lobby, `LobbyOsaka_5_17` "Lobby · Osaka", and no house room (#396). The discount store by the
  arch opens into `DonTakoteOsaka_15_16` (issue #91, see Shop). A **Family Mart**
  (issue #374), the world's one store of the second konbini chain, stands at the top of Shinsekai with its
  back to the avenue: building (11,29), door (12,32), its `FM` pole sign at (14,30), solid at its foot
  (14,31). The door leads into `KonbiniOsaka_12_32`, "Family Mart · Osaka", built by `generate_konbinis.py
  Osaka` as every konbini is (see "Konbini interiors per host"); `generate_osaka.py` keeps the door it
  wired (`rg.kept_door`) and seals it until the store exists, so build `generate_osaka.py`,
  `generate_konbinis.py Osaka`, then `generate_osaka.py` again. The tower stands on the street's axis, so a shrub garden fills the ground behind
  it and you walk round it (otherwise the player walks hidden behind the sprite for ten cells); the
  platform-edge fence and the continuous border hedges keep the player off the ballast and out from behind
  the fences. `OsakaStation` is registered in `tools/generate_stations.py`
  (`STATIONS` / `TOWN_DOORS`) and so in config `stations`; in `devhouse.world` Osaka sits where
  `tools/kansai.py` puts it, with Himeji against its west edge and Nara against its east edge (see "Kansai").
- **Osaka's shopfronts, entered or shut** (issue #476): the record is `tools/shopfronts.py` `FRONTS`, and
  `python3 tools/shopfronts.py` (or `check_generators.py shopfronts`) lists every front as the world has it;
  keep this list in step with it. Entered through an interior:
  - the okonomiyaki front (`osaka-okonomiyaki-front`, 19,16), on the Dotonbori bank, into `ShopOsaka_19_16`
    (`okonomiyaki`, #472); the crab house (`osaka-crab-restaurant`, 30,16) into `ShopOsaka_30_16` (`crab`); the
    discount store (15,16) into `DonTakoteOsaka_15_16`;
  - in Shinsekai: the Family Mart (12,32) into `KonbiniOsaka_12_32`, the kushikatsu counter (`osaka-oni-kushikatsu`,
    6,37) into `ShopOsaka_6_37` (`generic`), the shogi parlour (`osaka-shogi-parlour`, 10,37) into `ShopOsaka_10_37`
    (`shogi`, #470), the gyoza izakaya (`osaka-gyoza-izakaya`, 15,37) into `ShopOsaka_15_37` (`izakaya`, #471), the
    retro arcade (`osaka-retro-arcade`, 34,37) into `ShopOsaka_34_37` (`arcade`, #473), the shooting gallery
    (`osaka-shooting-gallery`, 39,37) into `ShopOsaka_39_37` (`shateki`, #474), the tachinomi (`osaka-tachinomi`,
    41,37) into `ShopOsaka_41_37` (`generic`) and the dragon ramen shop (`osaka-dragon-ramen`, 45,37) into
    `ShopOsaka_45_37` (`ramenya`); and Tsutenkaku (`osaka-tsutenkaku`, both leaves of 24,40 and 25,40, behind its
    archway) into its lift lobby `ShopOsaka_24_40` (`tsutenkaku`, #519), whose lift goes up to `DeckOsaka1`.

  Shut, and why:
  - the two gacha fronts, `osaka-gacha-row` (12,36) and `osaka-gacha-single` (36,36): capsule machines standing
    on the pavement, with no entrance (no door is drawn, so the audit lists them as `no door drawn`);
  - sign tower A (`osaka-sign-tower-a`): a sign tower, not a shop, and drawn but not placed (`stands nowhere`);
  - the Shinsekai gate (and the boat pier and the wheel on the bank): looked at, not entered; they draw no
    door, so they are not fronts and the audit does not list them.
- **Adding a landmark**: put a cell-aligned PNG in `assets/sprites/` (register `spriteMetadata` with
  `anchorX = 32/width`, `anchorY = 32/height`, plus `tileNames`), add a prefab spec to
  `tools/make_prefabs.py` (colliders = the base cells only), stamp it from the room generator, and add it to
  `LANDMARKS` in `tools/blog_to_npc.py` so blog NPCs can be placed there. If it is taller than about five
  rows and worth looking up at, add its sprite family to config `game.lookUp.sprites` (`0` for a landmark
  that is one sprite; see "Looking up at landmarks" in `hud-input-touch.md`). A landmark entry may carry a third
  element `(dx, dy)`: the cell, relative to the sprite's top-left, where a visitor stands (tall sprites'
  own cell is their tip, not their foot), and an options dict:
  - `{'rooms': ('Kanazawa',)}` — the label names one place, so only those rooms offer it. Use it whenever a
    label would be wrong in another town built from the same sprites (`the Nagamachi samurai lane` is
    Kanazawa's, though Sendai has the same gate — issue #100).
  - `{'not_rooms': ('Osaka',)}` — those rooms do not offer it, though they hold its sprite: for a spot that
    stands in no district and should not have one drawn round it (Osaka's vending machines, on its station
    front — issue #392).
  - `{'indoors': True}` — offered inside station rooms, and only there (issue #73).

### Sealed landmarks: the survey (issues #436, #498)

The rule changed (#436): a landmark opens too, each into an interior that fits it. This table is every
landmark building still shut, and what #499-#502 work from. A row leaves the table in the change that opens
its landmark; `FRONTS` in `tools/shopfronts.py` holds the same list (`shut=LANDMARK`), and
`tools/tests/shopfronts.test.js` holds the two together. Coordinates are the
room's own; `+(dx,dy)` is from the sprite's top-left cell and survives a town rebuild.

| Sprite | Room | Building, at | Door cells | Door today | Proposed interior | Part |
|---|---|---|---|---|---|---|
| `sapporo-tv-tower` | `Sapporo` | 6x13 at (47,17) | (49,29), (50,29) `+(2,12)`, `+(3,12)` | drawn, no door point. The blog spot `the Sapporo TV Tower` stands at (50,30), in front: move it | a lift up to an observation deck over Odori Park (as Fukuoka Tower's `Deck`), a souvenir counter | #499 |
| `shirakawa-gassho-small` | `Shirakawago` | 4x4 at (17,15), (26,7), (28,14) | (18,18) or (19,18); (27,10) or (28,10); (29,17) or (30,17) `+(1,3)` or `+(2,3)` | drawn across the two middle cells, no door point (also a doorless building for #479's sweep) | a lived-in farmhouse: a home round an irori (`home-irori`) | #499 |

Every door cell above is solid today and, but for the one flagged, the cell south of it can be walked to and
carries no blog spot other than the one named.

**How it was made** (re-run it when a town moves): the `shut=LANDMARK` rows of `python3 tools/shopfronts.py`;
every `LANDMARKS` row of `tools/blog_to_npc.py`, by what its sprite is; and, for every outdoor room, every
sprite two cells by three or larger on its layers, whether a transporter stands on or under it, and whether
the cell in front of its door can be walked to (`node tools/play.js reach <Room>`, `inspect <x> <y>`).

**Looked at and left out:**

- **Already open**: Tokyo Station, Senso-ji, the palace (its hall and shrine), every shrine and pagoda, the
  izakaya, Don Quijote, Sapporo Station, the Susukino tenant building, Sendai's pub and kiln and Zuihoden (#515), Shirakawa-go's big gassho farmhouse by the bridge (#517), Himeji Castle's keep (#520), Nara's Great Buddha Hall (#522), Fukuoka Tower, Tsutenkaku (#519), Tokyo Tower (#500, `ShopPark_11_29` and `DeckPark1`),
  Canal City, Dazaifu's hall (`ShrineFukuoka_47_48`), Hakata Station, the station with the clocks, the airport
  terminal. Fukuoka has no sealed landmark. Opened by #502: San Franbourne's pyramid (an office block,
  `LobbySanFranbourne_36_27`), its spire (the arts centre's foyer, `ShopSanFranbourne_42_27`) and Asahikawa
  Station's hall (a concourse with no platform, `ShopAsahikawa_32_9`). Opened by #521: Okayama Castle (a landing
  on the river, a display floor and its lookout in one room, `ShopOkayama_17_18`). Opened by #518:
  Sapporo's Akarenga (a history hall, `ShopSapporo_5_16`) and Clock Tower (the clock's hall, `ShopSapporo_39_18`).
  Opened by #523: Hikone's keep on Lake Biwa (a hall and its lookout in one room, `ShopLakeBiwa_35_11`).
- **Gateways you walk through, not buildings**: the Kaminarimon (Market), the Imperial Palace gate, the
  Dotonbori arch, the Shinsekai gate, the Tanukikoji and ramen-alley gates, the Nagamachi gate
  (`sendai-gate`), Kanazawa's Ishikawa gate, Himeji's gatehouse and Koko-en gate, the Nandaimon, the Biwa
  tunnel.
- **The Asahiyama Zoo gate** (`zoo-gate`, Asahikawa (29,22)): a gateway that is solid one cell in
  ((30..32,24)), with no zoo behind it. Not a building, so not in the table; a zoo would be a room of its own
  and the owner's call.
- **Nobody can walk up to its front**: Himeji's corner turret (`himeji-turret`, its foot is the castle wall),
  San Franbourne's painted ladies (`sfb-lady-*`, standing on the street-art wall), and Shirakawa-go's second big
  gassho farmhouse (`shirakawa-gassho` at (18,23), door (20,27): (20,28) is a maple of the south border; the one
  copy of an opened front that stays shut, declared in `shopfronts.SEALED`, #517).
- **Not buildings**: statues, snow sculptures, stalls and counters (they answer a bump), bridges and their
  towers, torii, the Yamakasa float, the ferris wheel (boarded for a turn), piers and boats.
- **Not landmarks**: shut shopfronts and houses are #458's and #479's.

### Districts: the named areas of every town (issue #219)

Every town is made of named areas, and the data says so: config `districts`, keyed by room.

```json
"districts": { "Market": [ { "key": "asakusa", "name": "Asakusa",
    "description": "Senso-ji temple and its five-storey pagoda, the lantern gate, ...",
    "bounds": [4, 2, 53, 41], "stand": [28, 27],
    "spots": ["Senso-ji temple", "the 7-Eleven", "the izakaya", "the temple gate", "..."] } ] }
```

- **One authored list**: `DISTRICTS` in `tools/districts.py`. `python3 tools/districts.py` writes config
  `districts` from it (and works out each district's `spots`: the `LANDMARKS` labels whose standing cell is
  inside its bounds); `--report` prints every district with its spots and where seven authors would stand,
  and what is in no district; `--coverage` prints where everyone the game shows stands on every trip day,
  and who is in no district (exit 1 on a stand `UNCOVERED` does not list, or a stale line there). It is a generator in `check_generators.py`: re-run it after an edit to the list
  or a map change that moves a landmark. Never edit config `districts` by hand.
- **Fields**: `bounds` is `[x0, y0, x1, y1]`, inclusive, in the room's OWN cells (district-local in Tokyo,
  like everything authored); `stand` the cell a visitor to "the district" stands nearest to; `description`
  one line of what is there, written for the blog placement model. Districts of one room never overlap; a
  room need not be covered edge to edge, but everyone the game shows on a trip day stands inside a district
  or on a station's platform (`test_shipped_coverage`, #383); `UNCOVERED` in `districts.py` lists the
  exceptions, each with the ticket that ends it.
- **What it is for today**: the blog pipeline (`blog-pipeline.md`, "Districts"). The game does not read
  `districts`; the HUD names the ROOM (`hudRoomName`), which for Tokyo's six rooms is the district.
- **Names are the redesign plan's, bounds are today's map.** A district the plan names that is not built yet
  has NO entry: Shirakawa-go's ryokan, Osaka's station front (a
  threshold, not a district: so Osaka does not offer `the vending machines`, whose first pair stands there,
  by the landmark row's `not_rooms`, issue #392). Add it in the change that builds it. San Franbourne (#218) was not on master when this landed: give it districts when it is.

| Room (key) | Districts today |
|---|---|
| Tokyo | Imperial Palace |
| Market | Asakusa |
| Palace | Marunouchi (south-east of the palace, across the avenue from Shiba Park; bounds from column 4 since #506) |
| Park | Shiba Park (directly south of the palace, across the avenue, since #506) |
| Shinjuku | Shinjuku |
| Karuizawa | Larch road |
| Sapporo | Sapporo Station front, Akarenga block, Clock Tower block, Odori Park, Tanukikoji, Susukino |
| Asahikawa | Station front and Heiwa-dori, Ramen alley, Asahibashi and the riverbank |
| Osaka | Dotonbori, Shinsekai |
| Himeji | Himeji Castle, Koko-en garden |
| Okayama | Okayama Castle, Momotaro Avenue, Korakuen garden |
| Nara | Todaiji, Nara Park, Kasuga Taisha |
| Sendai | Sendai Station front, Aoba Castle ruins, Downtown, Zuihoden, Nikka distillery, Samurai quarter, Matsushima bay |
| Fukuoka | Hakata Station, Tenjin, Momochi, Canal City, Old Hakata, Nakasu, Ohori Park, Dazaifu |
| Kanazawa | Station front, Higashi Chaya and the temple hill, Katamachi, Castle, Kenrokuen, Nagamachi, Teramachi |
| Shirakawago | Far bank and bridge, Village, Viewpoint |
| Toyama | Iwase port, Tram street |

- **Tokyo's display names**: the room keys are unchanged; see `name` in `maps-and-rooms.md`.
- **Shinjuku** is a room and a district of one name: "Shinjuku, Tokyo's street of high-rises" below.
- **Is a city its own?** `tools/check_distinct.py` (`generators-and-checks.md`) measures how much art each
  city shares with the others; a rebuild must not make a city worse.

### Shinjuku, Tokyo's street of high-rises (issues #94, #505)

Market and Palace are ported maps with no free street front, so two towers were all either could take. The
street of high-rises is a district of its own, `Shinjuku` (37x46), and the sixth district of the stitched Tokyo
("Shinjuku is a district" in `stitched-city.md`: where it sits, its seams, `?stitch=0`). #94 built it as a
dead-end street in the wood south-west of the palace; #505 (part 3 of the Tokyo redesign, `tokyo-redesign.md`)
rebuilt it **directly west of `Tokyo`, on Tokyo's rows** (its row n is Tokyo's row n), at city cell `(0,1)`,
between Karuizawa and the palace. It is generated: `tools/generate_shinjuku.py` (on `hokuriku.Kit`, in
`check_generators.py`; the layout and the seams are `tools/tokyo.py`), then `tools/generate_houses.py --lobbies
Shinjuku`. No art of its own and no palette entry: every sprite is the city kit's.

- **East: Tokyo's west road.** Shinjuku's last three columns lie over Tokyo's first three, and Shinjuku is last
  in `cities.TokyoCity.rooms`, so it owns them: columns 34-35 are Tokyo's west pavement and column 36 the west
  road's kerb (`road-corner-nw` at row 2, `road-edge-left`, plain road across the avenue, the first column of
  Tokyo's west zebra on rows 22-23). Tokyo's fence, gate lanterns and its west-crossing signal there drop out
  of the city, so Shinjuku draws that signal (`traffic-light` foot `(35,21)`).
- **The avenue** is rows 41-43, Tokyo's south road carried on west from column 36 to a capped turning box at
  column 2 (no centre line on columns 3-4), with a bus bay (`bus-stop` at `(4,40)`); pavements two cells deep
  either side (rows 39-40 and 44-45); a zebra on columns 22-23 under two signals, feet `(21,40)` and `(24,45)`
  (in the barrier's row, so row 44 stays open).
- **The Karuizawa gate** is the west end, `(0,41..42)` (`flat-grey-brick-autotile_center`, the only open cells
  of column 0): Tokyo's west gate moved 34 columns west, with the same dressing laid on Shinjuku's side
  because the overlap hides Tokyo's: a `lantern-red` either side (heads `(1,39)`, `(1,43)`) and the city's
  barrier (`fence-barriers_*`) down column 0 and along row 45, put on after `Builder.finish()` so it is not
  made into garden pickets (do not run `fix_fences.py` on Shinjuku).
- **The promenade** is rows 21-24 from Tokyo's west zebra to column 2, a row of `sakura-small` along its south
  side (feet on row 24, columns 5, 9, ..., 29). A two-cell **west walk** (columns 2-3, rows 25-38) joins it to
  the avenue's north pavement, so the avenue's towers stand in a block ringed by pavement.
- **Nine towers, every one with a lobby** (see Tower lobbies), numbered by their doors in (y, x) order and
  ordered so that every `LobbyShinjuku<n>` kept its kind of tower through the rebuild. Four stand on row 20
  facing the promenade: flats `(7,13)`, the glass tower `(14,11)`, the blue office block `(20,10)`, the ochre
  one `(27,13)`. Five stand on row 38 facing the avenue: the lower flats `(5,33)`, the blue block `(11,28)`,
  the glass tower `(17,29)`, flats `(22,31)`, the ochre block `(28,31)`. Two vending machines (`(10,37)`,
  `(16,37)`) and a utility pole stand between the avenue's towers; the rest is wood. No rubbish bins.
- **The Kita Devhouse** (#552, see "The Devhouses") is the narrow `devhouse-kita` on the three-cell lot at the
  east end of the promenade's row (31,16; door 32,20 onto the promenade). The woods are planted round it, so
  their seeded shrubs shifted when it was stamped (`woods(clear=...)` cannot hold them: it fells a tree by its
  Collidables top row, which `tree-green` does not have).
- **The district** (`districts.py`) is "Shinjuku", bounds `(2,21)-(33,40)` (the promenade, the west walk, the
  block and the avenue's north pavement), standing cell `(16,23)`; its one named spot is "the vending machines".
  The blog pipeline may place a Tokyo post there like in any district.
- **Is Tokyo still its own?** The towers are the kit's, which Osaka and Fukuoka also use, so Tokyo's numbers
  in `check_distinct.py` moved when #94 added them (buildings 0.16 to 0.19, own art 55% to 53%; it still
  passes all three targets) and its baseline entry records that (`generators-and-checks.md`).
- **Checks**: `tools/tests/shinjuku.test.js` (where it sits and `tokyo.py`'s table, the east columns and the
  kerb line, the avenue and its crossing, the gate and its dressing, the seams both ways, every tower's door
  and lobby, the walk from Karuizawa to Tokyo and from Tokyo's zebra round the block, stitched and
  `--stitch=0`); `shinjuku-avenue` and `phone-landscape-avenue` in the browser regression.

### Shiba Park and Marunouchi, south and south-east of the palace (#506)

Part 4 of the Tokyo redesign (`tokyo-redesign.md`). `Park` (Shiba Park, 59x44) moved by offset alone to world
`(37,42)`, directly south of `Tokyo`; not one of its cells changed coordinates. `Palace` (Marunouchi) stays at
`(92,47)`, now 59x23. The city is 199x86. Both are ported maps (no generator): they were edited once, as below.

- **What Park overlaps.** Park is fourth in `cities.TokyoCity.rooms`, after Tokyo, Market and Palace, so it owns
  what it covers: its rows 0-4 are Tokyo's rows 41-45 (its column n Tokyo's n + 3), its columns 55-58 Market's
  and Palace's columns 0-3 (its row 5 Palace's row 0). Its north road is the avenue in front of the palace, its
  west road Tokyo's west road carried south, its east road the avenue beside Marunouchi. Tokyo's fence, zebra
  and signal there drop out of the city, with a lantern each of Market `(2,45..46)` and Palace `(2,0..1)`.
- **The palace crossing** is Park's: the zebra on `(26..28, 0..2)` and the signal at `(29,1)` (foot `(29,3)`),
  on the city cells Tokyo's stood on, leading into the park between the 7-Eleven and the pagoda.
- **Park's ways in**: the crossing, its east zebra `(54..56,20..21)` to Tokyo Station's forecourt, the torii on
  the avenue `(36..38, 0..3)`, and the two crossroads of its north road, with Shinjuku's west road and Market's
  south road, opened in the city by `cities.TokyoCity.patch` (Park `Floor` (0,0), (1,0), (54..56, 0..2), the
  avenue's road rows on (57..58, 0..2) and the pavement corner (57,3), (58,3), (58,4)).
- **The T-junction**: Marunouchi's south street (Palace rows 18-20, Park's 23-25) ends on Park's east road in
  the box `(54..56, 23..25)`, closed on the west, with the street's two cells `(57..58, 23..25)` as road to
  Park's east edge and the pavement turning into it. It is in Park's own map (`square_junctions.py`).
- **Marunouchi**: the line is cut back to columns 7-58 of row 3, so it ends under Tokyo Station's west wing
  (the ambient train fades there) and only the east road crosses it; the cone at (2,4) went with it. Its south
  pavement is two rows, with `fence-barriers_1_2` on `(4..58, 22)`; the south-east box is a bend; the lanterns
  at `(37,20..21)` and `(40,20..21)`, which faced Park's old torii, are gone.
- **Tokyo Tower's door** (#500): Park (11,29) and (12,29), the waist's two middle cells, open into Foot Town;
  their transporters come after the seams in Park's list ("Tokyo Tower's Foot Town and Main Deck").
- **Seams** (`tools/tokyo.py`, pinned by `generate_shinjuku.py`): Palace `(0,18..20)` -> Park `(54,23..25)`,
  Park `(58,23..25)` -> Palace `(4,18..20)`, Park `(26..28,0)` -> Tokyo `(29..31,40)`, and Tokyo `(29..31,45)`
  -> Park `(26..28,3)` (#507: Tokyo's fence is open on those three cells under its zebra; the landing is Park's
  pavement at the zebra's foot, since Park `(26,4..6)` is the 7-Eleven's wall). The old torii pair
  (Palace `(38..39,21)`, Park `(38..39,0)`) is gone.
- **Districts**: Tokyo's bounds end at row 40 and Marunouchi's start at column 4 (Park owns the rest). The four
  devhouse 2 homes, which stood on Tokyo's row 42 (Park's cells in the city), are on Tokyo's pavement,
  `(16|21|24|26, 40)`, since #507; two stay within `Trips.NEAR` of the trip home, so the start is unchanged.
- **No fence down Park's east pavement** where it faces the wood south of Marunouchi (`(58, 28..42)`): the
  barrier set has no piece for an east edge.
- **How it was built**, from `gamev2/`, once: `devhouse.world` by hand (Park's `x`/`y`, Palace's `height`); a
  throwaway script for Palace's track cut, row 22, the fence, the torii seams and the patch; then
  `square_junctions.py`; `stamp_prefab.py Palace --remove traffic-cone 2 4 --remove lantern-red 37 20 --remove
  lantern-red 40 20`; `stamp_prefab.py Park --add crossing-h 26 0 --add crossing-h 27 0 --add crossing-h 28 0
  --add traffic-light 29 1`; `sync_cities.py`; `generate_shinjuku.py` (pins the seams, after the zebra);
  `districts.py`; `config_to_tiled.py Palace Park`; `make_worldmap.py --pil`. #507 then, once: a throwaway
  script for Tokyo's three fence cells and the four homes, the new seams in `tools/tokyo.py` placed before the
  hall's doors, `generate_shinjuku.py`, `districts.py`, `config_to_tiled.py Tokyo`.
- **Checks**: `tools/tests/park-marunouchi.test.js` (where they sit, the crossing, the T, Marunouchi's line and
  south edge, Park's insides unmoved, the seams, the patch and the line's end, walking from Tokyo to every door
  and district, what the overlaps drop, the districts' bounds), with the junction tests in
  `roads-waterways.test.js`; `tokyo-links.test.js` (#507: the fence gap and the crossing's seams both ways,
  every link of the six districts, both crossroads cell by cell, the walks, the four homes).

### Sendai, the samurai town (issue #66)

`tools/generate_sendai.py` (70x48) builds devhouse 2's first base (26-30 October 2025) from what its twelve
posts say happened. It is reachable only by train (`SendaiStation`, a city stop between Osaka and Sapporo on
the board) and sits detached, north-north-east of Tokyo, in `devhouse.world`.

- **Layout**: rail, platform and station house across the north; the main street runs south from the
  forecourt and crosses **Aoba-dori** (rows 22-24). North-west, the **Aoba Castle ruins**: a gravel terrace on
  a two-tier stone wall, up a seven-row flight of steps, with **Date Masamune** on his plinth on the steps'
  axis and the great hall's foundations laid out in paving. North, downtown: an office tower, the **pub** (its
  door opens: "The Sendai pub"), a
  7-Eleven (`KonbiniSendai_39_20`, `generate_konbinis.py Sendai`) under an apartment block, vending machines.
  North-east, **Zuihoden** on a two-row landing at the head of six steps, in a solid cedar grove behind an
  earthen wall; its door (50,12) opens into `Zuihoden · Sendai`, a worship room (see Shop floors, #515). South-west, the **Nikka distillery** kiln house with casks and autumn maples - one landmark
  for the Sakunami / Yamadera day trip; its door opens into the tasting bar ("The Nikka distillery's tasting
  bar"), the only room of the distillery. South, the **samurai quarter**: an earth lane (rows
  34-35) between earthen walls, machiya, a walled residence garden with a gate on the lane and an open side
  on Aoba-dori (a way through), and a gated courtyard house on the south side; in its south-east corner the
  **Shiogama Devhouse** (#552, `devhouse-shiogama` at 50,39, door 53,43) behind a gravel yard opened off the
  bay promenade (see "The Devhouses"). The whole east edge is **Matsushima bay**.
- **The bay** is `pond-autotile` water from column 59 (so it can be fished from the promenade or the pier):
  `pond-autotile_edge-w`, the set's missing west bank, is `edge-e` mirrored by `generate_sendai_art.py`. The
  **pier** is flat (`Non-Collidables` + `depthBias: -200`, the `asahibashi-deck` recipe) and its five cells
  are the only water cells left out of the colliders; the two-deck boat is moored along it. Islets (one is
  post 487's "rock with a ball on top") keep to columns 60-64; columns 66-68 are the room's one `waterways`
  entry (`axis: 'v'`, open at the south edge), which gives it ambient boats (see Ambient Traffic).
  The islets, the ball rock, the boat and the pier are in the house look, the pack's colours only (#329); for
  more bay rocks, pines and waterlines use `generate_sendai_art.py`'s `crag` (the pond set's boulder stone
  in lit facets with a sea-cut notch), `bay_pine` (a wind-bent pine of `NEEDLE` pads) and `surf` (the pale
  rim on the water, drawn after the outline). The old tan `rock` is kept only for the Godaido.
- **Nobody under a roof**: the generator makes every building solid over its roof rows too (`building()` /
  `house()`), and the cedar groves and the walled compounds are solid throughout. The south wall stands a row
  back from the lane so its gate's roof is over the verge, not over the lane.
- **Art**: `tools/generate_sendai_art.py` (needs Pillow; `--preview out.png`) draws everything above, half
  size, pixel-doubled, with a 1px ink outline. The landmarks (Masamune, the gate, the earthen wall, the kiln
  house and the casks; #324), the trees and the pub are in the house look (`generators-and-checks.md`);
  Zuihoden and the Matsushima pieces are still in the `generate_hokkaido.py` style. The wall's `coping`,
  `plaster` and `footing` are the courses `generate_kansai_art.py` imports for Himeji. The earthen wall is 1x2 and tiles side by side; the gate is 4x3 with a two-cell gateway and
  wing walls that meet the wall's coping.
- **Build order**: `generate_sendai_art.py`, `make_prefabs.py`, `generate_sendai.py`, `generate_konbinis.py
  Sendai`, `generate_stations.py`, `config_to_tiled.py Sendai SendaiStation KonbiniSendai_39_20`, `play.js lint`
  for the three, `make_worldmap.py`.
- Blog NPCs can be sent to `the Aoba Castle ruins`, `Zuihoden`, `the HUB pub`, `the Nikka distillery` and
  `Matsushima bay` (`LANDMARKS`, all `rooms: ('Sendai',)`), besides the generic 7-Eleven / vending / pond
  spots. Ten devhouse 2 placements that had been scattered over Tokyo were re-homed there with `--rehome`;
  post 480 stays on Tokyo Station's platform (its lines are spoken there: "straight here to catch a three
  hour train to Sendai").

### Hokuriku: Kanazawa, with Shirakawa-go and Toyama on foot (issue #68, stage 3)

Three generated rooms that the game stitches into ONE walkable room, **`HokurikuCity`** - the second stitched
city, built with the mechanism Tokyo's districts use (see `stitched-city.md`; nothing in the stitcher is
Tokyo-specific). Kanazawa is the full town and has the region's one station (`KanazawaStation`, a city stop on
the board after Tokyo's day trips: the Hokuriku line). Shirakawa-go and Toyama are small places with NO
station: the owner's rule is that small places are walked to from their town, not ridden to.

- **Layout** (`tools/hokuriku.py`, the one place the three generators agree on it; city cells, the union's
  top-left is 0,0): **Toyama** 44x34 at (66,0), the coast; **Kanazawa** 60x52 at (0,14); **Shirakawa-go**
  (room key `Shirakawago`, display name `Shirakawa-go`) 36x32 at (60,34), below Toyama. Kanazawa's avenue runs
  out of its east edge (rows 30-32) and is Shirakawa-go's road in (rows 10-12); Shirakawa-go's mountain path
  leaves its north edge (columns 24-25) and is Toyama's path in (columns 18-19); the **Sho river** runs down
  Shirakawa-go (columns 10-15) and on through Toyama (columns 4-9) to the sea. Toyama and Kanazawa do not
  touch - six columns of wood lie between them - and no district overlaps another. The gaps of the union are
  filled by the stitcher's woodland (`cities.HokurikuCity.backdrop`, Tokyo's wood and kerb rules plus `extend`, which
  carries Kanazawa's railway on into the wood). The city is 110x66, so its `depthScale` is 1.
- **Seams**: every seam cell (three road cells, two path cells, each way) carries a hidden transporter
  landing three cells in from the neighbour's edge (`hokuriku.seams`), which is what `?stitch=0` plays; the
  only cells open on a shared edge are those, so nothing can be walked across stitched that cannot be
  crossed unstitched. A dirt path that runs on into the neighbour ends in `edge-w` / `edge-e` pieces, not the
  autotile's rounded cap.
- **Kanazawa** (`tools/generate_kanazawa.py`): rail, platform and station house across the north; the main
  street comes down to **the avenue** (rows 30-32). North-west, **Higashi Chaya**: four teahouses and two
  shops over a paved lane. On the avenue's north side, downtown: a machiya, the **whisky bar**, an office
  tower, a 7-Eleven (`KonbiniKanazawa_20_28`, `generate_konbinis.py Kanazawa`). North-east, **Kanazawa Castle**:
  the **Ishikawa gate** (8x4; the gateway, columns 3-4 of the sprite, is open all the way through) and behind
  it grounds with the keep's foundations and nothing on them ("no castle", "under reconstruction" - the
  cones). Between the gate and the avenue, **Kenrokuen**: the pond with the two-legged **Kotoji lantern** on
  its bank. South-west, **Nagamachi**: an earth lane between earthen walls (Sendai's wall, gate and pine
  sprites), the canal along it, a flat stone bridge (`kanazawa-canal-bridge`, `depthBias: -200`) to a samurai
  gate and a house in its court; west of that court, through a two-cell gap in its hedge, the **Kanazawa
  Devhouse** (#552, the machiya `devhouse-kanazawa` at 14,44, door 15,48; see "The Devhouses"). South-east, a shrine in a cedar wood, the Teramachi district (post 707). Four of its
  houses can be walked into (`HouseKanazawa_23_18, HouseKanazawa_28_18, HouseKanazawa_5_28, HouseKanazawa_25_49`, `generate_houses.py Kanazawa`, see House interiors): the
  two machiya on Higashi Chaya's lane, the machiya downtown and the samurai's house; the town generator
  knows nothing of them (`roomgen.save_config` keeps their doors through a rebuild). The four teahouses of
  Higashi Chaya can be walked into too (issue #475, `generate_houses.py --shops Kanazawa`, see Shop floors):
  doors (5,18), (9,18), (13,18), (17,18) into `ShopKanazawa_5_18, ShopKanazawa_9_18, ShopKanazawa_13_18, ShopKanazawa_17_18`, "Teahouse · Kanazawa 1..4"; behind the indigo
  noren (`kanazawa-chaya-a`, 1 and 3) the blue room on gold tatami (`chaya-gunjo`), behind the cream ones
  (`kanazawa-chaya-b`, 2 and 4) the red room on green tatami (`chaya-bengara`). The **whisky bar** can be
  walked into too (issue #477): its door (10,28) opens into `Whisky bar · Kanazawa` (`ShopKanazawa_10_28`, the WHISKY
  floor, see Shop floors).
- **Shirakawa-go** (`tools/generate_shirakawago.py`): the road in ends at a bus bay under a bear warning; the
  **suspension footbridge** (`shirakawa-bridge`, 8x2: the lower row is the deck, flat with `depthBias: -200`,
  the upper row its far cable) is the only way over the river - the deck row's six water cells are the only
  ones left out of the colliders. On the east bank: gassho-zukuri farmhouses (solid over the whole thatch),
  harvested paddies (`shirakawa-paddy`, a Floor tile you can walk on) with drying racks, the **viewpoint** up
  a flight of steps, and the snow-capped peaks along the north with the pass to Toyama between them.
  The big farmhouse by the bridge opens at (19,10) into `Farmhouse · Shirakawa-go` (issue #517, a farmhouse
  museum, see Shop floors); the one at (18,23) faces the tree line and is only looked at.
- **Toyama** (`tools/generate_toyama.py`): the **sea** is the top of the map (`pond-autotile`, so it can be
  fished from the quay; rows 1-3 east of the river mouth are its `waterways` entry, open at the east edge,
  so ambient boats sail it). On the quay, the **port observation tower** (3x7; `game.lookUp.sprites` has it,
  so the camera looks up). Below: Iwase's old street with the **black-ramen shop**, and the tram street with
  the **Glass Art Museum**, the **tram stop** and `toyama-tram-rail` (plain Floor tiles, not `train-track`: no
  ambient train). The **tram** is not a tile: it runs the rails end to end, stops under the shelter and can be
  ridden (the room's `tramways` entry, issue #245; see "Shuttles" in `ambient-traffic.md`).
  Its three machiya on the old street can be walked into (`HouseToyama_14_14, HouseToyama_19_14, HouseToyama_24_14`, `generate_houses.py Toyama`,
  #469); the old house in the south woods stays sealed, as nobody can reach its door (see House interiors).
  The port tower's door (37,8) opens into `Port tower · Toyama`, a lobby whose lift goes up to `Lookout · Toyama`,
  and the museum's pair of doors (37,18), (38,18) into `Glass Art Museum · Toyama` (#516; see Shop floors).
  The black-ramen shop's door (28,14) opens into `Ramen · Toyama`, `ShopToyama_28_14`, the ramen bar (#524).
- **No invisible walls**: every generator ends with `Kit.dress()` (`hokuriku.py`), which gives any bare
  collider a walker can touch a shrub (what `play.js lint` reports as `stray-collision`).
- **The Map** (a map of Japan, `hud-input-touch.md`) has a dot for each of the three: `config.places` has
  `Kanazawa`, `Shirakawago` (label `Shirakawa-go`, as on the HUD) and `Toyama`, each a room key, so each
  district is its own dot although all three are one stitched city — friends in Shirakawa-go light
  Shirakawa-go's dot and the gold ring follows the district the player is standing in; Kanazawa Station and
  the 7-Eleven are in Kanazawa. Debug map-click travel lands outside Kanazawa Station, on Shirakawa-go's
  west road in from Kanazawa and on Toyama's south road in from Shirakawa-go (`Places.arrival`: a town
  with no station is entered from the side nearest a station).
- **Build order**: `generate_hokuriku_art.py`, `make_prefabs.py`, `generate_kanazawa.py`,
  `generate_shirakawago.py`, `generate_toyama.py`, `generate_konbinis.py Kanazawa`, `generate_houses.py Kanazawa Toyama`,
  `generate_house_art.py`, `generate_houses.py --shops Kanazawa Shirakawago Toyama`,
  `generate_stations.py`,
  the three maps in `../devhouse.world` (as `hokuriku.AT` places them), `config cities.HokurikuCity`,
  `sync_cities.py`, `config_to_tiled.py Kanazawa Shirakawago Toyama KanazawaStation KonbiniKanazawa_20_28 HouseKanazawa_23_18..4 HouseToyama_14_14..3
  ShopKanazawa_5_18..5 ShopToyama_37_8 LookoutToyama_37_8 ShopToyama_37_18 ShopToyama_28_14 ShopShirakawago_19_10`,
  `play.js lint` for those and `HokurikuCity`, `make_worldmap.py`. In `devhouse.world` the region stands
  north-west of Tokyo and west of Sapporo (its box is x -112..-2, y -100..-34 in world
  cells), east of Fukuoka's east edge - Fukuoka stays the westernmost map - and across Sendai's band of latitude.
- Blog NPCs can be sent to `Kanazawa Castle's Ishikawa gate`, `Kenrokuen garden`, `the Higashi Chaya teahouse
  row`, `the whisky bar`, `the Nagamachi samurai lane` (Kanazawa), `the suspension bridge`, `the Shirakawa-go
  viewpoint`, `the gassho farmhouses` (Shirakawago), `the Glass Art Museum`, `the tram stop`, `the black
  ramen shop` and `the port observation tower` (Toyama), each `rooms:`-scoped, besides the generic shrine /
  7-Eleven / vending / pond spots. Fourteen devhouse 2 placements were re-homed there with `--rehome`
  (see `blog-pipeline.md`).

### Kansai: Osaka, with Himeji, Okayama, Nara and Lake Biwa on foot (issues #255, #267, #268, #380; #68, runs 2, 4 and 5)

Osaka, **Himeji**, **Okayama**, **Nara** and **Lake Biwa** are five generated rooms the game stitches into
ONE walkable room, **`KansaiCity`** - the third stitched city, built as Hokuriku is (above; `stitched-city.md`).
Osaka is the town and has the region's one station. The other four are places with NO station: you
walk to Himeji from Osaka, west along Canal-side Avenue, and on along the same avenue to Okayama, where it
ends; east along it the other way to Nara, where it ends below the Nandaimon; and from Nara north up the
towpath to Lake Biwa. Devhouse 2's Damian was in
Okayama on 12 November 2025 (post 745), in Himeji on the 13th (post 754) and in Nara on the 14th (post 764).
All four are to be rebuilt to one plan, one at a time (Himeji is, by #275, Okayama by #276 and Osaka by
#396, #397 and #398): see "Kansai: one plan for Osaka,
Himeji and Okayama" below.

- **Layout** (`tools/kansai.py`, the one place the generators agree on it; city cells, the union's top-left
  is 0,0). Kansai is FIVE districts, built one ticket each, and `AT` / `SIZE` hold all five so that no
  ticket moved another: **Okayama** 44x40 at (0,36), **Himeji** 44x40 at (44,36), **Osaka** 50x46 at
  (88,30), **Nara** 52x40 at (138,36), **LakeBiwa** 46x36 at (152,0). **`BUILT`** names the ones that exist
  (all five: `('Himeji', 'LakeBiwa', 'Nara', 'Okayama', 'Osaka')`); config `cities.KansaiCity.rooms` is
  exactly those. A join (`JOINS`, four rows) is open only when both its districts are built: a generator asks
  `ks.is_open(district, side)` and closes its edge otherwise, so Himeji's west edge opened when Okayama was
  built (`generate_himeji.py` keeps the closed branch), Osaka's west and east rail caps and seam pieces are
  there only because Himeji and Nara are, and Nara's north edge opened when Lake Biwa was built (#380;
  `generate_nara.py` keeps the closed branch). **Okayama's own west edge has no join**, nor Nara's east and
  south ones, nor Lake Biwa's west, north and east ones: nothing is planned beyond them
  (`generate_lakebiwa.py` asserts that `is_open` is false there, so a join added later fails loudly instead
  of opening onto its woods).
  The city is 198x76 (`depthScale` 1): Himeji's, Okayama's and Nara's top row is six rows below Osaka's, and
  Lake Biwa stands on top of Nara, in the city's top rows; the gaps are the stitcher's woodland
  (`cities.KansaiCity.backdrop`, a copy of Hokuriku's), which also carries Osaka's railway (city row 34) on
  west to the city's edge, two rows above Himeji's keep's roof, and east above Nara on the bare strip the
  backdrop keeps clear of trees (`extendClear`). Since Lake Biwa the city is wider than Nara, so the line no
  longer runs off the city's east edge: it **stops in the wood at city (147,34) under a cap shrub**
  (`backdrop.extendStop: 4`). Every reachable cell, with every camera offset, was searched: at 5 the cap
  was half in view at the right edge from Osaka's north-east corner, at 2 it is seen from the towpath; at 4
  (or 3) it is never in view (the margin is half a cell on Osaka's side; a change to the camera's deadzone,
  `AT` or Osaka's north-east corner needs the search redone, and `kansai.test.js` holds the track's cells).
- **The seam**: Osaka's west edge meets Himeji's east edge. **Canal-side Avenue** (Osaka rows 24-28: a
  pavement, three rows of road, a pavement) is Himeji rows 18-22, and **Osaka's canal** (rows 20-22) runs on
  as the **castle moat** (Himeji rows 14-16): the same Floor and Water tiles either side of the edge, with
  `edge-n` / `edge-s` pavement pieces at the seam instead of the autotile's rounded corner. The five avenue
  cells each carry a hidden transporter landing three cells inside the neighbour (`kansai.seams`), which is
  what `?stitch=0` plays; they are the only open cells on the shared edge. A **fingerpost**
  (`kansai-fingerpost`, 1x2) stands beside the pavement on each side of the seam, and a bump reads it (one
  `flavour` row in `Interactions.js`).
- **The second seam** (issue #267): Himeji's west edge meets Okayama's east edge, and the avenue carries
  on, on the same rows either side (18-22), with the same seam pieces and five more hidden transporters each
  way (Himeji's ten are its east five, then its west five). Nothing else crosses it: the verges either side
  of the avenue are shrubs and wood. Its fingerposts are a second sprite key, **`okayama-fingerpost`** (the
  same drawing): a `flavour` rule is matched by sprite key alone, so one key cannot say two lines, and a
  key beginning `kansai-fingerpost` would be caught by the first rule. Himeji has one of each, by the seam
  it is for.
- **The third seam** (issue #268): Osaka's east edge meets Nara's west edge. The avenue carries on (Nara
  rows 18-22) and the canal runs on as Nara's **river** (rows 14-16), with the same seam pieces and five
  hidden transporters each way. Osaka's ten are its west five, then its east five: the row order of
  `JOINS`, which `generate_osaka.py` writes as it is (it does not call `kept_order`), so keep Osaka's west
  row first there; the doors of its shop floors (#398) follow the ten in the list. Its fingerposts are a third key, **`nara-fingerpost`**: Osaka (47,28), Nara (3,22).
- **Osaka** changed only at its two edges: no bushes cap the rail corridor on (0, 3..5) or (49, 3..5) - the
  line carries on west and east - the pavement's seam pieces on (0,24), (0,28), (49,24) and (49,28), the
  fingerposts at (2,28) and (47,28), and the ten seam transporters. A later Osaka must keep the avenue on
  rows 24-28 and the canal on rows 20-22 at both edges; #396 rebuilt the ground between them and did.
- **Himeji** (`tools/generate_himeji.py`; rebuilt to the plan below by #275): a climb. North,
  **Himeji Castle** on its hill - the white **keep** (`himeji-keep`, 10x8 at (8,0), on the district's top
  row, so its art is exactly its footprint: nothing may overhang into the row above, which is not Himeji's;
  `game.lookUp.sprites` has it, so the camera looks up from the court in front of it) - reached by a
  **hairpin through three courts** of swept `sand-autotile` (Fukuoka's beach; no `gravel-autotile` in
  Himeji). Over the timber **bridge** across the moat (`himeji-bridge`, 2x4 at (32,14), flat with
  `depthBias: -200`) and through the **gatehouse** (`himeji-gate`, 6x4 at (30,10); the gateway is its
  columns 2-3, with steps) in the white wall (rows 10-13: `himeji-wall` over a stone base, x 6..41) into
  **Sannomaru** (23..41, 6..9); east to the **steps** (38-39) in an inner stone wall (rows 4-5, x 20..41);
  back west along the **upper walk** (18..41, 2..3); down the **lane** on the keep's east flank (18..19,
  2..7) into **Honmaru** (6..19, 8..9), in front of the keep. The corner **turret** (`himeji-turret`, 3x4
  at (20,6), solid) stands against the inner wall down to the white wall and closes Honmaru from Sannomaru,
  so the hairpin is the only way: 51 steps from the bridge's landing to the keep's visitor at (12,8). Pines
  and stone lanterns stand in the courts, never on (9..16, 8..9). The **moat** ends at a bank at column 6
  and is Himeji's `waterways` entry, declared from column 7 (see "Boats" in `ambient-traffic.md`), so the
  canal's boats sail it; it is `pond-autotile`, so it can be fished. The avenue runs on out of the west
  edge to Okayama. South of it, **Koko-en**: behind an earthen wall on rows 24-25 (Sendai's wall sprite),
  entered through its roofed gate at the Okayama end (`himeji-kokoen-gate`, 4x3 at (8,23); the gateway is
  its columns 1-2, paved), it is **three walled rooms in a row** on rows 26-37 - A (x 6..17) pines and
  lanterns, B (19..30) the koi pond (`pond-autotile`, 8x3 at (21..28, 30..32), written by hand: `b.pond`
  makes two rows) under the same timber bridge at (24,30), C (32..40) maples. A north-south earthen wall
  one cell thick (`himeji-kokoen-wall-v` in a run, `-v-top` at a run's north end below an opening, `-v-end`
  1x2 at its south end, where the end face shows; each `b.prop`, solid) closes the west and east sides
  (columns 5 and 41, unbroken) and parts the rooms (column 18 open on rows 28-29, column 31 on rows 34-35),
  so the walk is a zigzag. Its paths are one cell of stepping stones (`b.paver`), not gravel. The border
  woods are pine and cedar; maples grow only in room C. A timber **gate** spans (13,7) and (14,7) in the keep’s stone base.
  Walk north from either (13,8) or (14,8) on Honmaru to enter `Castle · Himeji`. The stair in the hall's back wall
  is walked up to the lookout in the same room (#556), and the hall’s mat returns to Honmaru at (13,8) (see Shop floors, #520).
  The remaining keep cells and the turret are solid.
- **Okayama** (`tools/generate_okayama.py`, issues #267, #276) is a stroll: the garden is the district, the
  keep is scenery, and the road ends. The avenue comes in from Himeji (34..43, 18..22; road
  `k.road_h(38, 43, 19, cap_w=True)`, six cells, capped west) and stops in a paved **plaza** on the river's
  east bank (34..40, 14..22; row 23 is the grass verge the fingerpost's feet stand on, (39,23)): the bronze
  **Momotaro** and his dog, monkey and pheasant (`okayama-momotaro`, 2x3 at (35,16)) and a **stall of Bizen
  ware** (`okayama-bizen-stall`, 3x3 at (37,14), bumped from row 17; its top row (37..39, 14) is solid too, so
  nobody stands behind the awning). The **river** is one bend of solid `pond-autotile` written by hand on
  `Water`: an east-west reach (0..32, 19..21) in at the west edge, turning south as a reach (29..32,
  22..39) out of the bottom edge (row 19 `edge-n`, (32,19) `corner-ne`, column 32 below it `edge-e`, row 21
  west of 29 `edge-s`, column 29 from row 22 `edge-w`, the rest `center`). It can be fished; it is not a
  `waterways` run, and it has no `corner-nw`: keep it so. The pond set has no inner-corner piece, so a heap
  of the rim's own stones (`okayama-bank-rock`, 2x2, flat) is stamped at (28,21), over the bend's one inner
  corner at the garden's tip. North of it, **Okayama Castle**, the black "crow castle" (`okayama-keep`, 8x7
  at (14,12): black boarded walls with a white band under each eave, gold shachi on the ridge, a low stone
  base; solid over its whole footprint, roof rows too; `game.lookUp.sprites` has it), stands low at the
  water, its foot on row 18 and the river under it, beside a small gravel **court** (22..33, 14..18) that
  opens onto the plaza on all five rows, with one pine (trunk (31,15)). No terrace or wall. Its pair of
  doors, (17,18) and (18,18), are steps cut in its stone base (#521), up from its **landing**: the
  `okayama-landing` prefab at (17,19), one flat stone quay (`okayama-landing`, 5x1, on (17..21,19), walked
  on; those cells keep their `Water` tile and lose their collider, as the bridge's do) and boat steps
  (`okayama-landing-steps`, 2x1 on (17,20), (18,20): solid, and no `Water` tile, its sprite paints the
  river's flat water under the last tread). The steps carry no water because a room change does not let
  go of a held key: you leave the keep walking south, stop on the quay, and a bump on water would cast a
  line or toast the rod every time. The quay is reached from the bridge's north cell (22,19), whose west
  rail is drawn open onto it; the river is fished from the quay's other three cells. Beside
  the keep, the steel **Tsukimi bridge** (`okayama-bridge`, 2x4 at (22,19), flat with `depthBias: -200`;
  open cells (22..23, 19..21)) lands on row 22 and is the only way into **Korakuen**, the inside of the bend
  (3..28, 22..37; one column wider than the plan's 3..27, so column 28 is lawn on the bank and not wood):
  open lawn, one cranked two-cell gravel path ((22..23, 22..25), (10..23, 24..25), (10..11, 24..31): one
  gravel region with the court and the bridge's deck), the hill **Yuishinzan** (`okayama-mound`, 5x4 at
  (4,25), solid over all of it), the pond (6..13, 32..35, solid, corners and edges by position), two
  red-crowned **cranes** (`okayama-crane`, 1x2, feet (14,27) and (16,28)), three maples, two cedars, the
  pond's pine and one stone lantern (feet (12,31), where the path meets the pond). The woods round it all
  are solid maple and cedar (`AUTUMN`, no pine), and the only open edge cells are the five seam cells.
  **The look-up**, measured: from the garden's bank, row 22 under the keep's columns (x 14..21), four
  cells south of its foot, the weight is 0.83 and a desktop (1280x960, offset 207px) and a portrait phone
  (390x844, 228px) see the whole keep across the water (on desktop about 25px of its top row is behind the
  40px bar). A **landscape phone** (844x390, 101px, capped by `foot`) sees only its stone base and the foot
  of the first storey: its view is 7.5 cells tall and the keep's top is 10 rows north of the bank, the same
  limit Himeji's keep has. Row 23 gives 0.5, the bridge 0.75, the court beside the keep 0. Rows 22-23 west
  of the bridge stay clear: no tree or prop there. The statue, the stall, a crane and the hill each answer a
  bump (`flavour` rows; the hill's kind is `mound`). The keep's doors open into `Castle · Okayama` (see
  Shop floors, #521); there is no ordinary sealed building, and the stall is an open counter.
- **Nara** (`tools/generate_nara.py`, issue #268, 52x40). **Todaiji** stands on one north-south axis,
  columns 36-37: the **Great Buddha Hall** (`nara-daibutsuden`, 12x8 at (31,2): two broad hipped roofs, the
  gold horns on the ridge, white plaster between dark posts, the curved gable over the middle doors; solid
  over its whole footprint, roof rows too, but for its two door cells (36,9), (37,9), the steps, which open into
  `Daibutsuden · Nara` (see Shop floors), with wood on rows 0-1 behind it; `game.lookUp.sprites` has it, so
  the camera looks up from the court) over its gravel **court**, behind an earthen wall (rows 14-15,
  Sendai's) crossed only through the **Nandaimon** (`nara-nandaimon`, 6x4 at (34,12); the gateway is its
  columns 2-3, walked under like Koko-en's gate). The avenue in from Osaka ends below it in a paved **plaza**
  with a **deer cracker stall** (`nara-senbei-stall`, 2x2 at (41,16)). West, Osaka's canal runs on as a
  **river** (rows 14-16) that bends north up columns 20-22, with a gravel **towpath** (23-24) beside it; both
  run on to the north edge and into Lake Biwa (#380), the towpath's seam cells `edge-w` / `edge-e` with no
  rounded end, and a fingerpost (`biwa-fingerpost`) beside it at (25,2). An `okayama-bank-rock` lies over
  the inside of the bend: no `corner-nw`, which the blog pipeline would read as "the pond" (built with the
  north closed, the river's head is `edge-n` and a `corner-ne` with a heap over its west corner). Opening
  the edge kept Nara's seeded scatter: the open branch makes the closed branch's `woods()` draws on a
  throwaway builder, and the fingerpost is stamped after every wood, so Nara changed only in (19..25, 0..5). The river is Nara's `waterways` entry as far as the bend
  (columns 0-19), so the canal's boats sail on into it and fade out where it turns north. South, **Nara
  Park**'s lawn with maples and pines, and **deer** on the lawn, the court and the plaza: the two resting
  ones of the UrbanAccessoriesv2 sheet (`nara-deer-doe`, `nara-deer-stag`) and a drawn bowing one
  (`nara-deer-bow`), all 1x1 and solid. South-east, **Kasuga Taisha**: through a vermilion torii
  (`nara-kasuga-torii`, 4x4 at (31,24), its own art and not the kit's `torii-red`, which made Kansai worse
  than its distinctness baseline), up a gravel approach lined with **stone lanterns** (`nara-stone-lantern`,
  1x2, nineteen) round a cedar wood, to the stock `shrine-red` at (42,24), whose door (44,30) leads into its
  worship hall `ShrineNara_44_30`, named "Kasuga Taisha" (`generate_shrines.py` `NAMES`). The nineteenth
  lantern, at the plaza's south-east corner, closes the one cell behind the shrine's roof (42,24). The
  lanterns are unlit at night, like Sendai's (`DayNight.js` halos `-lanterns`, not `-lantern`: keep the key
  singular). Every Nara sprite answers a bump (`flavour` rows). No station, no railway, no bin, no building
  with a door but the hall and the shrine. The east and south edges are wood; the north edge is wood but for the towpath.
- **Lake Biwa** (`tools/generate_lakebiwa.py`, issue #380, part 1 of #269; art from
  `tools/generate_lakebiwa_art.py`, in the house look), 46x36, `sentenceName` "Shiga, by Lake Biwa". The
  river from Nara (columns 6-8) comes in at the south edge and widens into the **lake** (6..24, 7..22, and a
  basin (6..13, 23..29) by the quay): `pond-autotile`, solid, so a bump from the shore is fishing. Its
  north-west corner is `edge-n` under an `okayama-bank-rock`, and heaps lie over the two inside corners (no
  `corner-nw`). The **towpath** (9-10) runs north to the **Otsu quay** (paving, (9..17, 30..31) and
  (14..17, 23..29)) with the blue **Biwaichi** sign (`biwa-cycle-sign`, 1x2 at (18,26)) and a lawn of pines;
  a fingerpost (`biwa-fingerpost`, 1x2 at (11,31)) stands beside the towpath by the seam. The **Biwaichi**,
  gravel, runs east from the quay (rows 24-25) and up the **east shore** (columns 27-28) to the north
  shore (rows 4-5), with two spurs inland:
  - **Hikone Castle**: the white keep (`biwa-hikone-keep`, 6x6 at (33,6): a coursed stone base, three white
    tiers under dark tiled roofs, gables on the middle tier, bell windows, gilt ridge ends; all 36 cells
    solid but the two of the timber gate drawn in its base, (35,11) and (36,11), its pair of doors (#523) into
    `Hikone keep · Lake Biwa` (`ShopLakeBiwa_35_11`), whose lookout is up its stair in the same room (#556);
    `game.lookUp.sprites` has it) on a **wooded knoll**, reached from the spur on rows 18-19 up ONE
    flight of stone steps (35..36, 13..17) through the pines to a small paved apron (34..37, 12). No wall
    sprite, no terrace, no moat (see "Later districts" below for how it differs from Himeji and Okayama).
    From the apron the camera looks up and the whole keep is in view on desktop.
  - **The hill viewpoint**: a grass hilltop (31..41, 22..24) with a picket rail on its brow (row 25,
    33..41, Osaka's fence) over a solid slope, climbed by steps up its **west flank** (31..32, 25..27) from
    the spur on rows 28-29; below it, walkable **paddies** of harvested stubble (`biwa-paddy`, a 1x1 Floor
    tile, never Hokuriku's `shirakawa-paddy`), four plots parted by grass levees on column 37 and row 31.
  - **Takashima**, the north shore: the path runs into a **tunnel** mouth (`biwa-tunnel`, 4x3 at (26,0), all
    twelve cells solid), with **monkeys** on the verge (`biwa-monkey`, 1x1, three) and the station's
    nameboard (`biwa-station-sign`, 2x2 at (21,2), たかしま set in the game's own font) - a sign, not a stop.
    **Shirahige's torii** (`biwa-torii`, 2x3 at (9,8)) stands in the water a row off the shore.

  The keep, the tunnel, the monkeys, the two signs and the fingerpost answer a bump (`flavour` rows in
  `Interactions.js`); the torii has no line, because no cell beside it can be stood on. The only open edge
  cells are the towpath's two, (9,35) and (10,35), each a hidden seam to Nara (23|24, 3); Nara's (23|24, 0)
  land on (9|10, 32). No station, no railway and no bin; one building, the keep, whose pair of doors is the
  room's only door (#523): everything standing is `biwa-` art, a tree, a shrub or the rail. On the Map it is a small place of its own (`config.places.LakeBiwa`,
  `[136.10, 35.30]`, `"minor": true`, issue #381): the north basin between Takashima and Hikone, clear of
  Nara's and Osaka's dots. Debug map-click travel lands on (9,32), the towpath three cells in from Nara.
  On a landscape phone its dot takes the spot Shirakawa-go's label had, so on the two Karuizawa days
  Karuizawa's lit label stands off its dot on a leader there (desktop keeps it beside; `japan-map.test.js`).
  On 2 to 7 November 2025 its own dot is lit (Dylan is there, #382), and Osaka's is not.
- **The Map** has a dot each for Himeji, Okayama and Nara (`config.places.Himeji` / `.Okayama` / `.Nara`;
  Lake Biwa's is above,
  `"minor": true`: a small place, whose label gives way to the towns' - `hud-input-touch.md`). Nara's geo is
  Todaiji's, so its dot touches Osaka's (`Places.order`). Debug map-click travel lands on Himeji (40,18), on
  the avenue three cells in from Osaka, on Okayama (40,18), three cells in from Himeji, and on Nara (3,18),
  three cells in from Osaka's east end (`Places.arrival`).
- **Districts and the blog pipeline**: `districts.py` has `castle` and `kokoen`; `LANDMARKS` has `Himeji
  Castle` (the visitor stands at (12,8), on the terrace in front of the keep's middle, where the camera
  looks up) and `Koko-en garden`, both `rooms:`-scoped. "the pond" is a spot of Koko-en, not of the castle:
  the moat's bank tile is the same `pond-autotile_corner-nw` the pond's label looks for, and the garden's is
  found first (`kansai.test.js` holds it there). Damian's 13 November placement was re-homed from Osaka with
  `blog_to_npc.py --rehome Damian 2025-11-13 "Himeji · Himeji Castle"` (see `blog-pipeline.md`).
  Okayama has `castle`, `momotaro` (the avenue and the plaza) and `korakuen`, and four `rooms:`-scoped
  `LANDMARKS` rows: `Okayama Castle` (the visitor stands at (24,16), on the court beside the keep and off
  the bridge's columns; there is no look-up there, so a castle post gets the court and the view is from the
  garden), `Korakuen garden` (anchored on the first crane: (13,27), the lawn beside it), `the Momotaro
  statue` (35,19) and `the Bizen-ware stall` (38,17). "the pond" is a spot of Korakuen because the garden
  pond's `pond-autotile_corner-nw` (6,32) is the room's only one: the river has no `corner-nw`: keep it
  so. Damian's 12 November placement was re-homed from Hakata's platform with
  `blog_to_npc.py --rehome Damian 2025-11-12 "Okayama · Korakuen garden"`.
  Nara has `todaiji` (the hall, the court and the plaza), `nara-park` (the lawn, the river and the towpath)
  and `kasuga`, and five `rooms:`-scoped `LANDMARKS` rows: `the Great Buddha Hall` (35,10), in front of the
  hall and off the axis; `the Nandaimon gate` (35,16), the plaza below its west post; `the deer cracker
  stall` (41,18); `the deer of Nara Park` (anchored on the first stag in `"x,y"` order, (12,29): the lawn
  beside it, (13,29)); and `Kasuga Taisha` (45,32), the approach east of the door's column (the generic
  `the shrine` is there too). Damian's 14 November placement was re-homed from Osaka's canal bank with
  `blog_to_npc.py --rehome Damian 2025-11-14 "Nara · the Great Buddha Hall"`. No start room changed.
  Lake Biwa has `otsu` (the quay and its lawn), `hikone`, `viewpoint` (the hill and the paddies) and
  `takashima`, and four `rooms:`-scoped `LANDMARKS` rows: `the Otsu lakefront` (17,27), the quay beside the
  Biwaichi sign; `Hikone Castle` (34,12), the apron off the steps; `the lakeside tunnel` (25,3), beside the
  mouth; `the Shirahige torii` (10,6), the shore above it. Dylan's five Shiga posts stood on Osaka's
  streets until #382 re-homed them with one `blog_to_npc.py --rehome` run: 568 (2 Nov) and 681 (7 Nov) to
  `LakeBiwa · the Otsu lakefront` (17,27), 590 (3 Nov) to `LakeBiwa · Hill viewpoint (area)` (37,24), the
  hilltop at the rail, 615 (4 Nov) to `LakeBiwa · Hikone Castle` (34,12) and 636 (5 Nov) to `LakeBiwa · the
  lakeside tunnel` (25,3). On the 6th, with no post, Dylan stays at the tunnel; on the 8th they are on
  Hakata's platform. It moved three start rooms, to Shirakawa-go (Where the player starts in
  `trips-and-dates.md`); `kansai.test.js` pins the placements, the walk to each and the starts.
- **Build order** (art tools with a Pillow python): `extract_street.py` (the deer), `generate_kansai_art.py`,
  `generate_lakebiwa_art.py`, `generate_house_art.py` (the keep's rooms), `make_prefabs.py`, `generate_okayama.py`,
  `make_worldmap.py`, `check_distinct.py` (its row is `Kansai`). Every planned district is built; a new
  one would add its generator, add the district to `AT`, `SIZE`, `JOINS`, `BUILT` and
  `cities.KansaiCity.rooms`, re-run the neighbours' generators (their edge opens) and drop its stub from
  `japan-map.test.js` (none is left: Lake Biwa's went with its `config.places` dot, #381). In `devhouse.world` the five
  rectangles are x -258..-60, y 31..107 in world cells: south-west of Hokuriku, with Fukuoka moved west and
  south to (-330,90) to stay clear and stay the westernmost map. `kansai.test.js` checks that nothing else
  stands in any of the five.

### Kansai: one plan for Osaka, Himeji and Okayama (issue #273; the plan #274, built by #275, #276, #277)

**This is a plan, not what is built**: the section above describes the rooms as they are. Each of the three
tickets rebuilds one room to this plan, rewrites that room's bullet above, and deletes its part here.
**Fixed** means a ticket may not move it. A **target** is the cell the plan was drawn with: the ticket's own
design may shift it by blockout, but not change what it is or which side of what it stands on.

- **What repeated.** Himeji and Okayama were the same room twice as #274 found them. Neither is that room
  now (#275, #276): the list is history, kept so that a later district does not bring it back:
  1. *The same three bands on the same rows of a 44x40 room*: castle north (Himeji rows 0-13, Okayama
     3-14), the avenue straight through on rows 18-22, a garden south (rows 24-37).
  2. *The same castle*: a salmon `gravel-autotile` terrace as wide as the room (Himeji 6..41, Okayama
     13..40) above a retaining wall along its whole south side, with one two-column way up (the gateway on
     32-33, the steps on 21-22), four `sendai-pine` and two or three `sendai-stone-lantern` on the gravel,
     and a frontal grey-roofed keep on a stone base at the top with its visitor in front.
  3. *The same garden*: a rectangle entered on columns 21-22 in both (Koko-en's gate, the Tsukimi bridge)
     with lanterns flanking the entry, a rectangular two-cell gravel loop (8..38 x 27..35 and 9..36 x
     28..34) round a lawn with a two-row `b.pond`, three maples and some pines. Both gardens' district
     `stand` is (22,28).
  4. *The same water*: a three-row rock-rimmed `pond-autotile` band crossed north-south by one 2x4 deck.
  5. *The same edges*: the same `AUTUMN` list (`sendai-maple`, `-pine`, `-cedar`) as solid wood all round.
  6. *The same arrival*: in from the east on rows 18-22 along an empty three-lane road, a wall behind a
     verge to the north, the garden's boundary to the south, a fingerpost with its feet on (39,23).

  Osaka shares nothing with them and has little of its own: three generic towers, two generic houses and
  a house for a station on grey brick, and the same road.
- **The idea: one walk west along one road, from the city to where the road ends.** Each thing the three
  share changes role from district to district, so no two use it the same way:

  | | Osaka: the city on the canal | Himeji: the castle on its hill | Okayama: the garden in the river |
  |---|---|---|---|
  | You | browse | climb | stroll |
  | Shape | east-west strata crossed by one north-south street | a hairpin of walled courts north, a row of walled garden rooms south; everything square and enclosed | two banks of a river that bends; nothing on an axis, nothing walled |
  | The road | a city avenue: lights, a crossing, fronts and signs | a quiet road under the castle wall, passing through | stops at the river after ten cells |
  | Water | a straight canal between quays, with boats | the canal's west end as the moat, rock-rimmed under a white wall; the same boats | an open river, off the map by two edges; a garden pond |
  | Ground | paved edge to edge: grey brick, boardwalk, retro paving; no lawn | swept `sand-autotile` courts; lawn only inside Koko-en | lawn; `gravel-autotile` only as paths |
  | Skyline | towers and signs: Tsutenkaku, the wheel, sign towers | one white keep on the top row, one turret | low: trees, a mound, the black keep down at the water |
  | Trees | none but the tower's garden | pines; maples only inside Koko-en | maples and cedars; a pine only as a specimen |
  | Its own art | `osaka-*` (#219) | `himeji-*` | `okayama-*` |

- **Fixed for all three tickets.**
  - `tools/kansai.py` is not edited: `AT`, `SIZE`, the avenue and water rows, `JOINS` and `seams()` stay.
    (#268 and #269 edit it to add their districts.)
  - The seams, and the two columns inside each (x 0-1, x W-2..W-1), which hold only the avenue, water, a
    verge and wood or hedge:

    | Edge | Avenue (pavement, three road rows, pavement) | Water |
    |---|---|---|
    | Okayama x=43 = Himeji x=0 | rows 18-22 both | none |
    | Himeji x=43 = Osaka x=0 | Himeji 18-22 = Osaka 24-28 | Himeji 14-16 = Osaka 20-22, one `waterways` run |
    | Osaka x=49 (= Nara x=0, #268) | Osaka 24-28 | Osaka 20-22 |

    with `edge-n` / `edge-s` pavement pieces on the edge cells and the five hidden transporters each way.
  - The fingerposts, by the cell each is stamped at (1x2, feet one row below): Osaka (2,28); Himeji
    (39,22) and (4,22); Okayama (39,22). `Places.arrival` for Himeji and Okayama stays (40,18).
  - Himeji and Okayama each have one building entrance, the two-cell gate into the castle keep
    (#520, #521). Neither town has a station, a `train-track*` tile or an ordinary sealed building.
    No bins. Real places only.
  - "the pond" stays a spot of the garden in both: the first `pond-autotile_corner-nw` in `"x,y"` string
    order must be the garden pond's.
  - `check_distinct.py`: no ticket leaves Kansai worse than `tools/distinct_baseline.json`. It is "most
    like Sendai" through the `sendai-*` trees, lantern and wall: no ticket adds another `sendai-*` kind.

- **Along the seams.** *Osaka-Himeji*: the road and the water cross unchanged and everything else turns
  over within two columns - quay to rock rim, fronts to a white wall, paving to verge; the railway carries
  on west in the backdrop above Himeji, which has no track. *Himeji-Okayama*: only the road crosses, wood
  either side; west of it the road has ten cells left. *Osaka's east edge* is Nara's (#268): the avenue
  and the canal on their rows and nothing else.
- **Posts.** Every dated post keeps its room and its label. One changes cell:

  | Post | Today | After |
  |---|---|---|
  | Himeji: Damian 13 Nov (754), `Himeji Castle` | (12,8) | unchanged (fixed) |
  | Okayama: Damian 12 Nov (745), `Korakuen garden` | (13,27), beside the first crane (14,27) | unchanged (fixed) |
  | Osaka: 764 (Damian) at the wheel (39,19); 768 (Damian) at the arch (21,18); 769 (Bailey) at Tsutenkaku (26,43) | | unchanged (Stage E's fixed cells) |
  | Dylan's 568, 590, 615, 636 and 681 | stand-ins on Osaka's streets (590 and 681 re-homed there by #397) | moved to Lake Biwa by #382; no longer Osaka's |

  A stand-in that #268 or #269 has moved out of Osaka by then is no longer Osaka's.
- **Build order and rooms.** One at a time, because map data is serial; each leaves the city walkable end
  to end and the checks green.
  1. **#275 Himeji** - room `Himeji` only. **Built**: see the Himeji bullet in the section above.
  2. **#276 Okayama** - room `Okayama` only. **Built**: see the Okayama bullet in the section above.
  3. **#277 Osaka** (#396, #397, #398) - room `Osaka` and its interiors. **Built**: see the Osaka bullet
     in "Featured locations" above. #396 the ground, the road and the seams, and the pruned lobbies and
     houses; #397 the fronts, the gate, Tsutenkaku, the labels, the districts and the two re-homed posts;
     #398 the shop floors behind four of the fronts; #474 the shooting gallery's door and its range; #472 the
     okonomiyaki house's (`ShopOsaka_19_16`); #473 the shogi parlour's (`ShopOsaka_10_37`); #471 the gyoza
     izakaya's (`ShopOsaka_15_37`); #470 the retro arcade's room (`ShopOsaka_34_37`). (The rooms were numbered in
     door order then, so each of these moved the ones after it up one; since #487 a room is keyed by its door
     cell and opening a front renames no other.)

  Each ticket: its generator, `config.json` (`rooms.<Room>`, its `districts`), its `LANDMARKS` rows,
  `tiled/<Room>.tmj`, its tests in `kansai.test.js` (for Osaka, the files Stage E lists),
  `make_worldmap.py --pil`, `check_distinct.py`. Sizes and slots do not change, so `devhouse.world` and
  `cities.KansaiCity` should not: `sync_cities.py --check` says.
- **Later districts.** A castle added to the region later (Hikone, #269) says in its design how its
  ground, its approach and its water differ from Himeji's hairpin and Okayama's riverbank. The terrace
  above a full-width wall with one stair is not used again. Hikone (#380) is built so:

  | | Himeji | Okayama | Hikone |
  |---|---|---|---|
  | Ground | walled `sand-autotile` courts | riverbank lawn, gravel only as paths | a wooded knoll: grass under pines, no court; the only paving is a stone apron 4 cells wide under the keep |
  | Approach | a hairpin climb through the courts | a level stroll along the bank | one straight flight of stone steps, 2 wide and 5 rows long, up through the pines from a spur of the cycle path |
  | Water | a moat under a white wall | the river, the keep's stone base on its bank | none of its own: the open lake, below and west of the cycle path; no moat, bridge or bank |

### Karuizawa: out of the west gate, on foot (issues #68, #256; parts #260, #261, #262, #263; #505, #508)

The mountain resort devhouse 2's Damian and Julia went to on 1-2 November 2025. A small place with NO
station, walked to from its town like Shirakawa-go and Toyama: it is the **fifth district of `TokyoCity`**, a
48x40 generated room (`tools/generate_karuizawa.py`, art from `tools/generate_karuizawa_art.py`) at world cell
`(-48, 8)`, entered through the west gate at the end of Shinjuku's avenue (Shinjuku `(0, 41..42)`, which
#505 rebuilt between Karuizawa and the `Tokyo` room; see The west gate in `stitched-city.md`).

- **What is there now** (part 1: the room and the gate; part 2: the Ginza; room cells): the gate on the east edge, `(47, 34..35)`,
  the kerbed west end of Shinjuku's brick pavement (`flat-grey-brick-autotile_corner-nw` over `_corner-sw`,
  #508; Shinjuku's own gate cells are `_center`); a two-cell packed-dirt road (`dirt-outside-autotile`) west from it along rows 34-35 to
  column 14, then north up columns 14-15 to row 10 (the bay at its head is below). The **fingerpost**
  (`karuizawa-fingerpost_0_0`, 1x2) stands on the verge inside the gate, foot at `(44, 33)`, beside the cell
  the gate lands you on with `?stitch=0`; bumping it reads "east, through the gate: Shinjuku, then Tokyo.
  west, up the road through the larches: Karuizawa" (`Interactions.js`, kind `fingerpost`; #508 named
  Shinjuku).
- **Kyu-Karuizawa Ginza** (part 2, issue #261): three shopfronts side by side on the north side of the road
  in, where it turns north, each 3x4 with its top-left on row 29 and its door in the middle of its bottom
  row. Every shopfront in the game has its door in its bottom row, so they face south onto the road in, not
  onto the leg north; the dirt is one row wider there, `(16..28, 33)`, to meet the doors. The gaps between
  them, `(20 | 24, 29..32)`, are solid. Each door leads into a shop floor (see Shop floors:
  `generate_houses.py --shops Karuizawa`, which opens the doors the town generator places sealed):

  | front (`karuizawa-shop-*_0_0`) | at | door | room | name | `shopMenu` |
  |---|---|---|---|---|---|
  | `bakery`: a half-timbered boulangerie under a steep red-brown gable | `(17, 29)` | `(18, 32)` | `ShopKaruizawa_18_32` | `Bakery · Karuizawa` | `bakery` |
  | `jam`: the jam and souvenir shop, white clapboard under a green roof | `(21, 29)` | `(22, 32)` | `ShopKaruizawa_22_32` | `Souvenirs · Karuizawa` | `souvenirs` |
  | `lounge`: the cocktail lounge, dark boards over a stone dado | `(25, 29)` | `(26, 32)` | `ShopKaruizawa_26_32` | `Lounge · Karuizawa` | `lounge` |

  Behind each door is that building's inside (issue #562; see Shop floors), drawn by the same art tool in its
  front's colours: the bakery (`BOULANGERIE`) on terracotta under the half-timbering, the baker behind a pastry case
  with the wall of loaves behind them and a brick oven under the chimney; the jam shop (`JAMSHOP`) on boards under a
  back wall of jars, with a tasting table, a rack of postcards and a crate of apples; the lounge (`LOUNGE`) with a
  stone fireplace and two armchairs under the chimney and a short bar before a back-bar of bottles, dim at night.
  The lounge's list is its own row of `Shop.VENUES` (LOUNGE: Highball, Vodka Redbull, Nama Beer; see Shop).
  Each front's window and door are dark glass by day and glow spots in its `spriteMetadata` (`GLOW` in the
  art tool) at night, so the street is lit after dark. Nothing else is built: no sealed ordinary building, no bin. Keep the doors and the
  cells in front of them, `(18 | 22 | 26, 32..33)`, free of NPCs and blog spots: somebody standing there
  seals that shop on the next `generate_houses.py` run (`tools/tests/karuizawa.test.js` holds it). Moving
  the Ginza is `GINZA_Y`, the three columns of `GINZA` and the widened-dirt rectangle in the generator.
- **The head of the road** (#262), what the two of them came for:
  - **Shiraito Falls**: one static 8x3 sprite, `karuizawa-falls_0_0`, at `(12..19, 3..5)`, set into the north
    wood and solid all over. The two end cells of its bottom row, `(12, 5)` and `(19, 5)`, are rock arms on
    the bank: bump one (from `(12, 6)` or `(11, 5)`) for its line (kind `waterfall`).
  - **The pool**: the shared `pond-autotile` on the Water layer, `(13..18, 5..7)`, its top row under the
    falls. It has **no north rim on purpose** (`edge-w` / `center` / `edge-e` where a rim would be): the
    rim's white rocks would show through the falling water, and with no `pond-autotile_corner-nw` tile the
    pipeline's generic `the pond` spot is not added beside `Shiraito Falls`. Bumping it fishes, as any pond
    does. No cell that is both pool and falls has an open cell beside it, so no bump both fishes and talks.
  - **The bay**: packed dirt, `(11..20, 9..10)`, where the bus turns round; the shared **bus stop**
    (`bus-stop_0_0`, the one eleven other rooms have; no line, as in every town) at `(18, 8)` above it.
  - **The corn stall**: `karuizawa-corn-stall_0_0`, 3x2 at `(19..21, 6..7)`, a prop with a line (kind
    `corn-stall`), not a shop: its counter is row 7, bumped from row 8.
  - Open ground: `(10..11, 5)`, `(10..12, 6..7)`, row 8 but for the stop, and rows 9..11 of columns 10..21.
- **The woods** are solid everywhere else, so the gate cells are the only open cells on the room's edge.
  They are `karuizawa-larch`, a November larch drawn as a 2x3 (`_0_0`) and a 2x4 (`_0_1`) sprite of one
  family (prefabs `karuizawa-larch`, `karuizawa-larch-tall`; `Kit.TALL` in `tools/hokuriku.py`), so the wood
  has a skyline. No sprite in the room is one other town's: its Collidables are `karuizawa-*`, the common
  shrub and the common bus stop (`karuizawa.test.js`).
- **The house look** (#317): `generate_karuizawa_art.py` holds its own palette, every colour a GuttyKreum sheet
  colour, and imports only functions from `generate_hokkaido.py` and `generate_sendai_art.py`, so a redraw of
  another town's tool does not repaint Karuizawa. The larches are ragged `foliage` clumps of the pack's dim
  gold shading through green and teal into blue and purple, over the pack's ground shade; the falls' moss is
  `foliage` in the `LEAF` ramp; every window and door is the pack's dark glass (`pane`) with `GLOW` unchanged;
  bread, corn and brass are the pack's dim gold, and the jam shop's roof is the pack's tile in green.
  `tools/tests/karuizawa-art.test.js` holds it.
- **No track.** The room has no `train-track*` tile and must not get one: the city's ambient train runs on
  the topmost track row of the whole stitched room.
- **The Map**: `places.Karuizawa` (`geo [138.63, 36.35]`, `"minor": true`) is the first small place: a dot of
  its own north-west of Tokyo's, its label laid out after the towns' (`Places.layout`). A room that is its
  own place wins over the city it is stitched into, so the gold ring moves from Tokyo's dot to Karuizawa's
  as you walk through the gate. Debug map-click travel lands inside the gate, Karuizawa `(44, 34)`
  (`Places.arrival`). In the studio the city stays at Tokyo's own dot (`WorldModel.geoOf`).
- **Blog pipeline**: one district, `larch-road` (`tools/districts.py`), and three named spots, each
  `rooms:`-scoped in `LANDMARKS` (`tools/blog_to_npc.py`): `Shiraito Falls` (`(13, 8)`, the bank at the
  pool's south-west corner), `the corn stall` (`(21, 8)`, the east end of its counter) and `the road from
  Tokyo` (beside the fingerpost; the road does come from Tokyo, and shipped placements may hold the label).
  The district's description names the gate at the end of Shinjuku's avenue (#508).
- **The two posts told here** (part 4, issue #263; moved with `--rehome`, see Re-homing a placement in
  `blog-pipeline.md`): Damian's day at the falls (post 544, 1 November 2025) stands at `Shiraito Falls`,
  `(13, 8)`, and Julia's corn from the bus stop vendor (572, 2 November) at `the corn stall`, `(21, 8)`;
  both had been on Tokyo Station's platform, which now says absent on those days. Each is there for the
  one day (the next post puts Damian in Toyama on the 2nd and Julia there on the 3rd), so the room is empty
  on every other date. On those two days Karuizawa's dot on the Map is the friends' dot and its label is laid
  out with the towns' (not for the one being played); on desktop it stands beside its dot, and on a
  phone (since Lake Biwa's dot, #381, the landscape one too) it can still stand off on a leader line, as
  any label there (`japan-map.test.js`).
  **Bailey starts 2 November here**, at `(19, 10)` in the bay two cells from Julia: the three friends are
  one to a room that day (Julia here, Dylan at Lake Biwa, Damian in Toyama) and Karuizawa is one room from home
  (Where the player starts in `trips-and-dates.md`). `karuizawa.test.js` pins the placements, the walk
  from the gate to each and that start.
- **Build order**: `generate_karuizawa_art.py`, `make_prefabs.py` (the larches, the falls and the stall are
  stamped), `generate_karuizawa.py`,
  `generate_houses.py --shops Karuizawa`, `districts.py`,
  `config_to_tiled.py Karuizawa ShopKaruizawa_18_32 ShopKaruizawa_22_32 ShopKaruizawa_26_32`, `sync_cities.py`,
  `make_worldmap.py`, then `play.js lint Karuizawa Shinjuku TokyoCity ShopKaruizawa_18_32 ShopKaruizawa_22_32
  ShopKaruizawa_26_32` (the generator writes nothing outside Karuizawa since #505). Both tools are in `check_generators.py`, and so is `generate_houses.py`, which rebuilds
  the three shop floors.

### Hokkaido: Sapporo, with Asahikawa on foot (issues #43, #444, #446)

Two generated towns and the road between them, side by side to the north in `devhouse.world` and stitched
into one walkable city, `HokkaidoCity` (issue #444): you walk from one to the other along Route 12. Sapporo has a station (`SapporoStation` in
`tools/generate_stations.py`); Asahikawa's day-trip train from it is retired (issue #446), so walking is the
only way there. They are devhouse 3's
two bases: the trip's base cast stands in Sapporo on 18-24 Feb 2027 and in Asahikawa from the 25th (see
Trips; the generators keep a room's NPCs), and on any other date the rooms are empty unless the blog
pipeline has placed someone there.

- **Sapporo** (`tools/generate_sapporo.py`, 56x51) is the one town on a street GRID: two east-west streets
  (rows 20-22, 31-33) and three north-south (columns 14-16, 30-32 the station avenue, 44-46), `road-plain`
  asphalt where they cross (roads are ordinary walkable Floor tiles). It is being rebuilt district by
  district (issue #219); **stages 1 to 3, the north, Odori Park and Tanukikoji, are done**: four districts, each on
  ground of its own.
  **Sapporo Station front** (grey stone slabs, `brown-brick-autotile`; stage 1 had borrowed the arcade's red brick, which stage 3 gave back to Tanukikoji alone): the station front with the
  star clock (`sapporo-station-front`, 10x7 at (24,4), across the rail line; its pair of doors (28,10) and
  (29,10) both lead into `SapporoStation`, and you come out on (28,11)), the plaza below it, and west of
  the plaza on the same slabs the red-brick government hall (`sapporo-akarenga` at (2,11); its door (5,16)
  opens into `Akarenga · Sapporo`, #518, see Shop floors), the glass KITA office block (`sapporo-office-glass`) and the discount store. **Clock Tower
  block** (dark setts, `flat-grey-brick-autotile`, east of the avenue): the **Clock Tower** where it always
  stood (its door (39,18) opens into `Clock Tower · Sapporo`, #518, see Shop floors), and the red-brick office block (`sapporo-office-brick` at (49,9), door (51,15)); the konbini moved
  to the arcade with stage 3. The two
  office blocks open into lobbies (`LobbySapporo_51_15`, `LobbySapporo_12_16`, see Tower lobbies); no generic
  townhouse and no Osaka high-rise stands north of Kita-Odori. **Odori Park** (rows 23-30 between the two
  streets, a path of packed snow - `snow-path-autotile` - on snow, rows 26-27 from block to block) is the
  snow festival, and the three blocks the streets cut it into are not alike: west the **sculpture court**
  (the snow castle `snow-sculpture-castle` at (4,23) with a court in front of its steps, the snow tanuki at
  (12,23)), in the middle **the fountain and the stalls** (the frozen `odori-fountain` at (22,25) on a plaza
  the path runs round, the corn tent at (17,23) and the hot-drinks tent at (27,23), their counters on the
  path), east the **TV Tower lawn** (the snow bear at (38,24), open snow, children's heaps), closed at the
  east end by the **TV Tower** on its own plaza, exactly where it was. Ploughed snowbanks (`snowbank-h` /
  `-v` / `-pile`, one solid cell each) close a block's edges: you come in along the path or by a gap in the
  bank from either street. `odori-lamp-post` (1x2, lit at night by the lamp rule) and `odori-bench` (2x1)
  furnish all three. The sculptures collide along their silhouettes (the castle up its keep, the tanuki and
  the bear all over), a tent all over like a yatai, the fountain's basin and stem - nobody stands inside
  one, and each has free ground along its south side. A bump on the hot-drinks tent opens a shop list (HOT
  DRINKS: Canned Coffee and Green Tea, `Shop.VENUES.stall`); the corn tent, the three sculptures and the
  fountain each say one line (`Interactions.RULES`, group `flavour`). The frozen pond in the south-west
  corner went with stage 2 (Asahikawa keeps the frozen water), and the sakura with it. **Tanukikoji**
  (stage 3, south of Minami-Odori, on red basket-weave brick, `arcade-brick-autotile`, its alone) is the covered
  shopping arcade: one east-west street (rows 38-40) in two stretches, columns 17-29 and 33-43, either side of
  the station avenue, which it crosses in the open. Its north row (rows 34-37, feet on row 37, standing on
  Minami-Odori's kerb where the south pavement was) is shopfronts under one glass roof, solid from the roof
  down: west, an upright sign (`tanukikoji-end-sign`), the souvenir shop (18,34), the **TANUKI KOJI gate**
  (`tanukikoji-gate` at (21,34): you walk through its two middle columns, 22-23, from Minami-Odori; its outer
  columns are solid; the board fades while you are under it), the crab shop (25,34), a sign; east, a sign, the
  drugstore (35,34), the town's 7-Eleven (38,34, `KonbiniSapporo_39_37`, same name as before the move), a
  sign and the 7-Eleven's own. Its south row (rows 40-42, `tanukikoji-south-row-a` / `-b` alternating) is the
  backs of the next street's shops: the top row is roof only and overhangs the street's southern row (walked
  under; Occlusion fades the module), the two rows below are solid and stand where the south fence did. The
  three shops open into shop floors (`ShopSapporo_19_37, ShopSapporo_26_37, ShopSapporo_36_37`, see Shop floors) - no building of the arcade is sealed.
  The souvenir shop and the drugstore have floors and lists of their own (issue #371: `OMIYAGE`, list
  `omiyage`, SAPPORO OMIYAGE; `DRUGSTORE`, list `drugstore`).
  The six townhouses that stood here are gone and so are their six House rooms: Sapporo has no House interior.
  The gate and the shops' windows glow at night (`Glows.SPRITES`). **Susukino** (stage 4, the neon crossing,
  south of the arcade's back row; the room grew eight rows south for it, 56x43 to 56x51, and its
  `devhouse.world` slot grew northward) stands on dark wet asphalt with the neon lying in it
  (`susukino-asphalt-autotile`, its alone): one east-west tram street (rows 47-49) with the streetcar's rails
  down its middle (`tram-rail-h` on row 48, `tram-rail-cross` where the three north-south streets, which now run
  down to it, meet it). Everything stands with its feet on row 46 and faces the tram street; the strip behind
  (row 43 up to the arcade's back wall) is closed. East of the station avenue, on its corner, the **neon
  building** with the Nikka board (`susukino-neon-corner` at (33,40), door (35,46): a lobby, `LobbySapporo_35_46`) and
  the **karaoke bar** (`susukino-karaoke` at (39,42), door (40,46): its own bar interior, `ShopSapporo_40_46`, see
  Shop floors), a pole of neon signs (`susukino-neon-lanterns`) after each. West of it the **ramen alley**: three
  counters under noren (`susukino-ramen-stall-a` / `-b` at columns 18, 21 and 24, feet on row 44) against the
  arcade's back wall, the alley itself one row (45) behind a ploughed bank with lantern posts
  (`ramen-alley-lanterns`), entered under the ramen gate (`susukino-ramen-gate` at (27,44)) from the street. A
  bump on a counter opens its list (RAMEN ALLEY, `Shop.VENUES.ramen`, with a bowl of Miso Ramen eaten there,
  issue #367), and each counter's middle stool, (19 | 22 | 25, 44), is a seat to order from (`Seats`' `at`);
  nothing in Susukino is sealed. The
  **streetcar** is declared, not placed (`rooms.Sapporo.tramways`, run by `src/AmbientTrams.js`, see Ambient
  Traffic): a shuttle you can ride (#550) along row 48 between the hedges (columns 2-53), with a stop at column
  22 outside the alley (a strip of platform, a bench and the stop sign on the south kerb), standing there when
  you arrive; walk into it to board, and get off onto the platform; overhead-wire poles
  (`tram-pole`) stand along the south kerb. The two ends of the new rows (west of column 14, east of column 46)
  are snow under trees behind a bank with a way through; the south kerb (row 50) is fenced. The Nikka board, the
  karaoke front and the ramen gate glow at night (`Glows.SPRITES`). The two corners beside the arcade (rows
  34-42) are still snow and trees, fenced along row 42. The west row is closed by a shrub in each gap and a hedge behind it; the
  station front, the government hall and the office blocks collide up to their roof lines (nothing of the
  station is walk-behind; of an office block only its top row), and both towers collide along their
  silhouettes (see their prefab comments): the Clock
  Tower is solid up to its pyramid roof (only the roof tip is walk-behind) and the TV Tower up to the top
  of its lattice (only the thin mast is), so the tower's shaft closes Kita-Odori's roadway at columns
  49-50 and you pass it on the north pavement. Nobody is fully hidden behind either landmark (on the pavement at (49-50,19) the foot of the mast covers half the player).
- **Asahikawa** (`tools/generate_asahikawa.py`, 42x32) is the small river town east of Sapporo, rebuilt from its own art
  (issue #219, stage B; `tools/generate_asahikawa_art.py`): a small cold river city of timber and glass.
  - **The station** is `asahikawa-station-front` (10x5 at (28,5)) on the old station house's door cell. No train
    stops (issue #446: the `AsahikawaStation` interior went with its train; `RETIRED` in `generate_stations.py`),
    but the hall is open (#502): its pair of doors (32,9) and (33,9) lead into `ShopAsahikawa_32_9`, "Station ·
    Asahikawa", a concourse with no platform (`CONCOURSE`, see Shop floors): the town's name board at each end of
    a green-banded wall, a departures board that says 運休 NO SERVICE over a line of gates that are shut (a bump says
    so), the ticket machines, the 7-Eleven kiosk (which sells, as every station's), two benches and two planters.
    It is not a `config.stations` room and nothing there is a stop. The platform
    strip is gone; the rail corridor is fenced off (the row-6 fence runs only where no building's top row
    stands on it).
  - **Heiwa-dori** is the pedestrian street on `heiwa-paving-autotile` (rows 10-12 from the alley gate to the
    station's far end, with a leg down to the bridgehead). One row of fronts, feet on row 9: the town's
    **7-Eleven** ((12,6), door (13,9), `KonbiniAsahikawa_13_9`), a second-hand bookshop (door (17,9),
    `ShopAsahikawa_17_9`, the BOOKS floor, list `books`, issue #478), a sake shop, a bakery and a woodcraft shop
    (`ShopAsahikawa_19_9..4`, see Shop floors). Two ice
    sculptures, benches and the street's own lamps (`heiwa-lamp-post`) stand on the setts; a door front and a
    stand cell are never under one.
  - **Ramen alley** is two cells wide on `ramen-alley-autotile` (rows 14-15): `ramen-shoyu-front`,
    `ramen-narrow-front` and `ramen-miso-front`, all three shop floors (`ShopAsahikawa_5_13, ShopAsahikawa_7_13,
    ShopAsahikawa_9_13`, `Ramen · Asahikawa 1..3`, list `ramenya`: a ramen bar, a kitchen behind a bar with six
    stools, and Shoyu Ramen, issues #367, #441 and #524; none is sealed), feet on row
    13, behind `asahikawa-ramen-gate` (11,11) - through its middle cell (12,13) off Heiwa-dori, or round the
    alley's open east end. The asphalt reaches column 1 and turns along the river on row 16 through column 8.
    Somebody stood on row 15 is walked round along row 14 or along the bank (row 16), so
    **no prop's foot on row 14 stands within two columns of a bank shrub of row 16, and no single free cell is
    left between two feet**: anyone can be stood on any cell of row 15 (the old alley was one cell wide and the
    pipeline refused its stand cell). The
    grove behind the fronts lies between the shops and the rail fence. The shoyu shop's crates and a ploughed
    heap close its west end, and a hedge closes the east end on column 11.
  - **The frozen river** runs bank to bank (laid by hand: `ice-pond-autotile` edge-n / center / edge-s rows,
    solid, because `Builder.pond` is two rows tall) and **Asahibashi**, the green steel arch, is the only way
    over: `asahibashi-deck` (2x5 at (20,16), flat: `Non-Collidables` + `depthBias: -200`, its cells left out of
    the colliders), a rib each side (`-arch-w` / `-arch-e`, solid) and `-brace` on `Tops` over the deck's middle
    row. A fishing tent, holes and cracks are on the ice (`Non-Collidables`, over the Water layer).
  - **The south bank**: three Hokkaido houses (`hokkaido-house-red` / `-blue`, doors (5,26), (10,26), (15,26):
    `HouseAsahikawa_5_26, HouseAsahikawa_10_26, HouseAsahikawa_15_26`). Route 12's path (rows 28–29)
    widens to their doorsteps on row 27. At the lamp, a two-cell lane turns north and follows the river
    behind the houses' snow fence to Asahibashi. Farther east stands the **Asahiyama Zoo gate** (`zoo-gate` at (29,22)) with its
    ticket booth, fence, penguins and seal. The drawn gate has no back: its prefab seals the row behind the
    arch, so the arch is a porch one cell deep, and the wood behind it is closed (a hedge on column 26, the
    fence, the booth). The shrine, its foxes and the torii that stood there are gone, and `ShrineAsahikawa1`
    with them (`generate_shrines.py` prunes nothing of a town it is not run for: the room, its door and its
    map were deleted by hand).
  - **The art tool registers what it draws**: `generate_asahikawa_art.py` calls `art_register.register`
    (`tools/art_register.py`: `spriteMetadata`, `tileNames`, the `glow` spots of what is lit at night,
    `depthBias: -200` for a flat sprite) and is in `check_generators.ART_TOOLS`. `tools/tests/asahikawa.test.js`
    holds the town to all of the above.
  - **The house look** (#310): one finisher in the tool's `build()` puts every piece in the GuttyKreum look:
    sheet colours only, the pack's dark glass on every window and door (lit at night only by its glow spot),
    lamps the pack's dim gold, snow shaded in the pack's blues, and flat roofs seen from above on the bookshop
    and the woodcraft shop. The ground edge tiles copy the snow tile's pixels as they are, so rerun the tool
    (and the world map) when `snow-autotile` changes. `tools/tests/asahikawa-art.test.js` holds it.
- **Layout and seams** (issue #444, `tools/hokkaido.py`): `HokkaidoCity`, name `Hokkaido`, 126x51 cells.
  Sapporo is its top-left (a city cell is a Sapporo cell), Route 12 (`Route12`, 28x38) touches its east edge
  and Asahikawa touches Route 12's, all three tops level: in `devhouse.world` cells Sapporo is at (4,-59),
  Route 12 at (60,-59) and Asahikawa at (88,-59) (`config cities.HokkaidoCity.rooms`, written by
  `sync_cities.py`). The rail corridor is the same rows in all three (fence 2, gravel 3-5, track 4, fence 6),
  so it is one line across the top of the city, the passing train crosses it all, and both fences run
  straight through both seams. Minami-Odori (rows 31-33) runs out of Sapporo's east edge with no cap;
  Asahikawa's trodden path comes in through its west edge on rows 28-29. Each seam cell carries a hidden
  transporter for `?stitch=0` that lands three cells inside the neighbour. Snow trees and shrubs line
  Sapporo's edge. At Asahikawa, low ploughed banks border the wood and leave the house street visible
  from Route 12's marker. Asahikawa's frozen river (rows 17-19) runs on over the seam and ends among the
  trees. The joined streets of #494 and #513 (Minami-Odori turned north into Asahikawa, the ramen alley run
  into the Clock Tower block) are gone: the towns do not touch. The backdrop is a snow wood south of Route 12
  and Asahikawa, and its `extend` carries Susukino's tram street (rows 47-49) through it to the city's east
  edge, so the streetcar still comes in from and leaves off the map. A redesign of any of the three keeps
  rows 3-5 at both seams, 31-33 between Sapporo and Route 12, 17-19 and 28-29 between Route 12 and Asahikawa,
  and the tops level. `tools/tests/hokkaido.test.js` pins the offsets and walks it stitched and with
  `--stitch=0`. After a change to any of the generators: `config_to_tiled.py Sapporo Route12 Asahikawa`,
  `play.js lint Sapporo Route12 Asahikawa HokkaidoCity`, `make_worldmap.py --pil`, `check_distinct.py`.
- **Route 12** (`tools/generate_route12.py`): the road between the towns, named for the real national road
  from Sapporo to Asahikawa. It is a district, not a town: no station, no building, no door, no dot on the
  Map. Minami-Odori runs on into it for two cells between ploughed banks, and over the next four the asphalt
  runs out on top of the path (below); the path (`dirt-snow-autotile`) carries on three wide to its first
  bend, north up columns 7-8, east along rows 20-21 beside a snow fence, south down columns 20-21 and out on
  rows 28-29 as Asahikawa's path. Off the first leg a lay-by with two vending machines and a bench; inside
  the bends a frozen pond with a fishing tent, reached from the north down a one-cell track. A marker (`route12-sign`, the blue
  shield of a national road, drawn by `generate_hokkaido.py`) stands on the verge at each end and says where
  the road goes (an `Interactions` flavour rule); six of Odori Park's lamp posts light it by night; two
  locals wander the pond's clearing (#467). Everything that is not the way, its one-cell verge, the lay-by or
  the pond's clearing is wood, solid throughout, of the same `tree-snow` the backdrop is, so the route runs
  into the wood south of it with no edge. A tree is planted only where its crown stays off the way. It has
  one district for the blog pipeline (`tools/districts.py`).
- **Where the road becomes the path** (`road-path-snow_<c>_<r>`, twelve Floor tiles drawn by
  `generate_hokkaido.py` `road_to_path`, four columns by the road's three rows): the path is the bottom
  layer, its three ordinary rows already as wide as the road, and the road is the top layer and runs out
  over it, a tongue of asphalt whose sides wear in toward the lane line. Its edge is not a line: the asphalt
  is dusted with more and more of the path's own rim brown in an ordered dither, and the dust thins out over
  the path past the tongue's tip. Every pixel is the road tile's, the path tile's or that brown. The keys
  start `road-`, so the cells count as road wherever the tools ask.
- **Art**: `tools/generate_hokkaido.py` (needs Pillow) draws the Clock Tower, TV Tower, bridge, banner and
  `road-plain` - at half size, pixel-doubled, in the house look ("House look: GuttyKreum" in
  `docs/generators-and-checks.md`, #355: sheet colours only, a 1px ink silhouette, dark glass, red sheet
  roofs lit from the left), so they sit at the 2x scale of the building crops; the banner's ラーメン is
  PixelMplus12. `road-plain` is the pack's road pixels with the lane line painted out. They are not
  line-art placeholders. The LimeZu `Tileset_53_MV`
  clock tower was rejected (16px art - pixels twice the size - and more saturated). `--preview out.png`
  writes a contact sheet. It also derives the `dirt-snow-autotile` family (9 roles) from
  `dirt-outside-autotile` by turning the green grass fringe into a snow bank - the grass takes `snow-autotile_center`'s own pixels
  and its two edge tones become sheet colours, so the tool runs after `make_snow_tiles.py` and again
  whenever the snow field changes (`check_generators.py` reports it as DRIFT until it is) - use it for dirt paths on
  snow ground (Asahikawa does, #105) - and `gravel-snow-autotile` from
  `gravel-autotile` the same way (`SNOW_FAMILIES`), which the rail corridors of Sapporo and
  Asahikawa use (#125). A re-run writes only the
  pictures whose pixels changed and names them (`, redrawn`). `test_game.js` fails a snow-ground room that lays either grass-fringed family.
- **Sapporo's own art**: `tools/generate_sapporo_art.py` (needs Pillow, in `check_generators` `ART_TOOLS`)
  draws everything else that is Sapporo's - the station front, the government hall, the two office blocks,
  and the pieces the later stages will place (Tanukikoji's arcade, Susukino's neon, Odori's snow sculptures
  and stalls, the streetcar, `arcade-brick-autotile` and `snow-path-autotile`) - and registers every sprite
  in `spriteMetadata` / `tileNames`. A piece gets a prefab in `make_prefabs.py` when a stage places it
  (stage 1: `sapporo-station-front`, `sapporo-akarenga`, `sapporo-office-brick`, `sapporo-office-glass`;
  stage 2: the three `snow-sculpture-*`, the two `snowfest-stall-*`, `odori-fountain`, `odori-lamp`,
  `odori-bench`, the three `snowbank-*`; stage 3: the three `tanukikoji-shop-*`, `tanukikoji-gate`,
  `tanukikoji-end-sign`, `tanukikoji-south-row-a` / `-b`; stage 4: `susukino-neon-corner`, `susukino-karaoke`,
  `susukino-ramen-gate`, `susukino-ramen-stall-a` / `-b`, `susukino-neon-lanterns`, `ramen-alley-lanterns`,
  `tram-pole`; `tanukikoji-rib` and `sapporo-konbini` are drawn and not placed).
  `--sheet`, `--scenes` and `--manifest` write a contact sheet, mock scenes and the door / footprint table.
  Tanukikoji's three shop modules and two south-row backs are in the house look below the eaves (#365): the
  arcade's `T_*` tones (#364's, plus `T_WOOD`, `T_CREAM` and the goods' colours), `generate_sendai_art.pane`'s
  dark glass with the goods seen through it, nothing lit, the props in front on a layer of their own edged in
  ink, the crab's shell lit by `form()`; the roof band over them is `arcade_roof`'s.
  Odori's pieces (the sculptures, the two tents, now ridge tents seen from above, the fountain, the lamp,
  now a dim gold `c6a663` globe, the bench) and `ramen-alley-lanterns` are in the house look: each ends in
  `odori_finish`, which shades the snow onto the pack's blues (`form()`), swaps every off-pack colour
  (`O_SWAP`) and inks with the pack's `080d16` (#302); the shared snow helpers (`snow_cap`, `drift`, the
  `SNOW*` colours) are untouched until #285, so they still draw the old whites elsewhere.
  Susukino's six night pieces (`susukino-neon-corner`, `-karaoke`, `-ramen-gate`, `-ramen-stall-a` / `-b`,
  `-neon-lanterns`) end in `odori_finish` too, and are drawn in the pack's colours directly (the `K_*`
  constants, #366): windows are dark glass with a slanted glare (Sendai's `pane`), a lit room shows as a 1px
  neon tube; neon and lit boards keep their pink, cyan and gold as the signs' own light, built as the ad
  pool's boards; the only lamps are dim gold `c6a663` / `f3d890`; the two buildings have flat roofs seen from
  above, the gate and the counters the pack's kawara (`roof_tile`); every word is PixelMplus12 at 12px through
  `house_look`, so the corner's uprights read カラオケ / すし / スナック. The big board is the Nikka king (#485): a
  hand-set pixmap of the king on gold stained glass over NIKKA in orange-red slab capitals, between a ススキノ and a
  やきとり upright (asked for by name; drawn by hand, nothing traced). The ramen alley's gate reads ラーメン横丁, the
  real gate's name (#529; "Names on signs" in `generators-and-checks.md`).
  The station front, the Akarenga, the konbini and the streetcar are in the house look too (#289): redrawn
  from the pack ramps `S_*` and ending in `s_finish` (the snow by `form()`, the ink `0a1627`), every window
  dark glass with a slanted glare, never lit yellow, drawn with rectangles and integer tests only.
  Tanukikoji's gate, rib and end sign, the arcade roof (`arcade_roof`, so the roof band of the three shop
  modules and the two south-row sprites too) and `arcade-brick-autotile` are in the house look (#364): dark
  `2c2d51` glass with a slanted `4b6396` glare, lit at the crown, steel and boards in the `T_*` tones lit
  from the upper left, dim gold bulbs, snow on `O_SNOW`, inked in `0a1627`.
- **Flat sprites over water**: `Over Floor` and `Water` share one fixed depth, so a multi-cell sprite on
  `Over Floor` is drawn UNDER water tiles. The bridge therefore sits on `Non-Collidables` with
  `spriteMetadata.depthBias: -200` (written by `generate_hokkaido.py`'s `FLAT` table): above every ground
  layer, below everything Y-sorted, so the player walks on it. Its cells are simply left out of the
  river's colliders.
- **Konbini interiors per host**: `tools/generate_konbinis.py [Host ...]` - the hosts are `ALL_HOSTS`
  (Osaka among them for its Family Mart). A store is any building of a chain in its `CHAINS` table: the
  street sprite (`seven-eleven_0_0`, `family-mart_0_0`) gives the name its room goes by ("7-Eleven ·
  Shiba Park 1", "Family Mart · Osaka") and the tobacco wall carrying the chain's plate; every chain's building
  is the 7-Eleven's footprint and door, and every store the same kit inside, so the shop rules do not
  know the chains apart. A store's room key is `Konbini<Host>_<x>_<y>`, its door cell in the host
  (`interiors.key_of`, issue #531), whatever its chain; only the number in a host's display names follows
  door order, and a host's stores are numbered together. With host names it (re)builds only those hosts' stores (`generate_konbinis.py Sapporo`), leaving every other konbini room untouched.
  `generate_sapporo.py` re-seals the konbini door, so run it after every Sapporo regeneration. (The
  discount store's door is wired by `generate_sapporo.py` itself and survives a regeneration; its
  interior is `generate_discount_stores.py Sapporo`.) **Removing a store** (issue #243): take the building
  out of the host, then run the generator for that host (`generate_konbinis.py Market`,
  `generate_discount_stores.py Sapporo`). The run deletes the removed store's own room
  (`removed  KonbiniMarket_48_34 ...`) and renames no other, its `tiled/` map and the door that led into
  it (`roomgen.drop_stale`, `generators-and-checks.md` "Interior building blocks"); there is nothing to
  delete by hand, and `check_generators.py` fails for a map left without a room.
- **Konbini interiors** (issue #221): a store is a Pokémon Mart's plan dressed as a 7-Eleven, a lit
  floor in the void of a 20x15 room like a house's. The back wall is two rows (`konbini-wall`, with the
  clock and the tobacco rack over the till) and the floor six: the clerk's counter nook in one back
  corner (`konbini-counter-w` / `-e`, 2x3; the clerk stands in the nook, a staff NPC of their own in
  `konbini-clerk_0_0` tending the till, so a bump on them or the counter is their line and the list, #540), then
  along the wall the drinks coolers (`office-fridge`), the open chillers, the coffee machine, the water
  dispenser, the copier and the cash machine; shelf blocks (`konbini-gondola-*`, 2x2) with an aisle on
  every side; the ice-cream chest; the baskets and the magazine rack in the bottom corners; the mat
  (`konbini-mat`, two cells, both of them the way out) at the bottom centre, the door landing you on the
  cell above its left half. The plans are the text grids in `LAYOUTS` (`aisles` and `freezer` 12 cells
  wide, `small` 10): one character a cell, a capital where a piece starts. `plan_of(store)` deals a
  store its plan, whether it is mirrored (the till in the east corner) and what its shelf blocks stock
  from its host and door cell, so a rebuild reproduces it. The room is built on the shared shell
  (`tools/interiors.py`, `generators-and-checks.md` "Interior building blocks"), whose `room()` fails
  the run if a plan leaves floor the door does not reach; `check_store()` fails it for a selling
  fixture with no free cell under one of its columns, or anything else you can bump with no free side.
  To add a plan, add a grid to `LAYOUTS` (a new piece
  also needs its letter in `AT_WALL` or `FURNITURE`, and a rule in `Interactions.js` if a bump on it
  does something, or a `Seats.RULES` row if it is something to sit on - "Sitting on furniture" in
  `architecture.md`). The room's `boundary` is the floor, the mat and the two wall rows
  (`back_wall(..., view=True)`): the wall is solid,
  and with it the outline is taller than a landscape phone's view, so the camera follows you, down to the mat and no further, instead of
  being held to the floor with the wall off the top of the screen. The art is the `konbini-*` kit,
  27 sprites drawn by `tools/generate_konbini_art.py [--preview out.png]` (procedural, needs Pillow, in
  `check_generators.py`, in the house look; `konbini-wall-tobacco-fm` is the tobacco wall with Family Mart's
  `FM` plate, issue #374): run it before `generate_konbinis.py` when the kit changes. The Tanukikoji
  shop floors keep the `office-*` furniture; no Don Quijote does: every store has the one loud sales floor of
  its own (issues #373, #430, see Shop). Tests: `tools/tests/konbini.test.js`.
- **Build order**: `make_snow_tiles.py`, `generate_hokkaido.py`, `generate_sapporo_art.py`, `generate_asahikawa_art.py`, `make_prefabs.py`, `generate_sapporo.py`,
  `generate_route12.py`, `generate_asahikawa.py` (then `generate_konbinis.py Asahikawa`, `generate_houses.py Asahikawa` and `--shops Asahikawa`), `generate_konbinis.py Sapporo`, `generate_discount_stores.py Sapporo`,
  `generate_stations.py` (the towns fence and seal themselves - `b.finish()`; the station's way out is
  `TOWN_DOORS` there), `generate_houses.py Sapporo` and `generate_houses.py --lobbies Sapporo`, `generate_chikagai.py Sapporo` (see Underground arcades), then
  `config_to_tiled.py Sapporo Asahikawa SapporoStation KonbiniSapporo_39_37 DonTakoteSapporo_18_18`
  and the House / Lobby rooms
  (it takes any number of rooms and fails, writing nothing, on a name that is not a room - #102) and
  `node tools/play.js lint <Room>` (lint reads the Tiled map).
- Blog NPCs can be sent to `the Sapporo Clock Tower` (beside its door, (38,19), #518), `the Sapporo TV Tower`, Odori Park's `Odori Park`
  (the plaza beside the fountain), `the snow castle`, `the snow tanuki`, `the snow bear`, `the snow festival
  stalls` and `the Odori fountain` (all scoped to Sapporo), `the bridge over the frozen river` and `ramen
  alley` (`LANDMARKS` in `tools/blog_to_npc.py`), besides the generic shrine / torii / 7-Eleven / vending
  spots. `the frozen pond` is no longer a row: Sapporo's pond went with stage 2 of its rebuild and the only other
  one was in Yukimura, a made-up town that is deleted (issue #68). A town that gets a frozen pond adds a row
  scoped to it.
- Asahikawa's three cottages were the first houses you could walk into (`HouseAsahikawa_5_26, HouseAsahikawa_10_26, HouseAsahikawa_15_26`, see House
  interiors below); the keys are the three Hokkaido houses of the riverside row now (#219, stage B).
- A room missing from `assets/map/world-map.json` is fine: `TrainTravel.dirTo` treats it as x=0. Re-run
  `tools/make_worldmap.py` to add new rooms (the studio lays the world out from it).
- **A new town needs its dot on the Map**: add `"<Room>": { "geo": [lon, lat], "label": "..." }` to
  config `places` (the Map is a map of Japan since #211, see `hud-input-touch.md`). `japan-map.test.js`
  fails for a station town with no entry, and for a geo that falls in the sea of the drawn outline.

### Fukuoka (issue #67)

A generated town reachable only by train (`FukuokaStation`, labelled **Hakata**, a main-line city stop listed
after the existing stations in `tools/generate_stations.py`); it sits detached, far south-west of Osaka, in
`devhouse.world`. It is where devhouse 2 ended (8-12 Nov 2025) and holds that week's eight posts.

- **Fukuoka** (`tools/generate_fukuoka.py`, 62x62). The west edge is the **sea** (columns 0-4, solid
  `pond-autotile_center`) with a waterline (`beach-shore-*`) and three columns of `sand-autotile` beach. A paved
  pedestrian **avenue** (columns 29-32) is the spine, north to south: the station house and its forecourt ->
  a signalled zebra crossing over the **downtown street** (rows 20-22, asphalt; high-rises and **Fukuoka Tower**
  on its plaza by the beach to the west - the door in its foot is a lift up to its observation deck,
  `DeckFukuoka1`: see "Fukuoka Tower's deck" - the station plaza with the 7-Eleven `KonbiniFukuoka_50_18` to the east,
  and on the lawn north of the plaza the one-storey **Fukuoka Devhouse**, #552, `devhouse-fukuoka` at 51,8, door 54,10:
  see "The Devhouses")
  -> between **Canal City** with its fountain (west; the mall's doors open into its atrium, `MallFukuoka1`:
  see "Canal City's atrium") and **Kushida shrine** - a `shrine-red` hall with a
  Yamakasa float beside it - the machiya and a pagoda (east) -> **the ramen river street** -> the bridge ->
  Ohori Park's pond (south-west) and **Dazaifu Tenmangu** (south-east) -> the south lane.
- **The ramen river street**: ten ramen **yatai** (rows 34-36: `yatai-ramen`, 3x3, solid all over; issue #437)
  face a two-row promenade and the bank; a hedge runs behind the row and behind every gap in it, so the stalls
  are only ever seen from the front. Between them stand `yatai-lanterns` posts: the key holds `-lanterns`, so
  `DayNight` lights them at night with the lanterns and lamp posts (no code change). A bump on any yatai
  opens YATAI (`Shop.VENUES.yatai`: Tonkotsu Ramen, eaten there; issue #367) and its middle stool, (x+1, 36),
  is a seat to order from. The `yatai-yakitori` and `yatai-oden` sprites are still drawn but placed nowhere,
  and sell nothing.
- **The Naka river** (rows 40-42, from the first column east of the waterline to the east edge of the map) is
  the room's one `waterways` entry, built exactly like Osaka's canal (`pond-autotile` edge-n / center / edge-s,
  parapet and shade tiles on the four-cell deck, `under` columns 29-32), so it carries the ambient boats and
  can be fished from the bank. Its west end, the river mouth, is a closed end (a boat fades in there): the run
  is measured on its first rimmed cross-section, and the open sea beside it has no rim to measure.
- **Dazaifu Tenmangu** is inside the town, not a room of its own, and is laid out the way a shrine is walked:
  from the south lane through a `torii-red`, over the arched `dazaifu-bridge` (flat, `Non-Collidables` +
  `depthBias: -200`, the `asahibashi-deck` recipe; the two pond cells under it are left out of the colliders),
  to the `dazaifu-hall` - the temporary hall of 2025 with a grove on its roof, as post 740 found it - between
  `plum-tree`s. All buildings face south, so a shrine approached from the north would show its back.
- **Art**: `tools/generate_fukuoka_art.py` (needs Pillow; `--preview out.png` writes a contact sheet) draws all
  of the above in `generate_hokkaido.py`'s way (half size, pixel-doubled, GuttyKreum palette, 1px ink
  outline; it imports that tool's palette and helpers), derives `sand-autotile` (9 roles) from
  `dirt-outside-autotile`, and adds `fukuoka-tower` to config `game.lookUp.sprites`.
- **Build order**: `generate_fukuoka_art.py`, `make_prefabs.py`, `generate_fukuoka.py`,
  `generate_konbinis.py Fukuoka`, `generate_stations.py`, then
  `config_to_tiled.py Fukuoka FukuokaStation KonbiniFukuoka_50_18`, `play.js lint` for the three, `make_worldmap.py`.
- Blog NPCs can be sent to `Fukuoka Tower`, `the yatai stalls`, `Kushida shrine`, `Canal City`,
  `Dazaifu Tenmangu` and `Hakata Station` (`LANDMARKS`, all `rooms: ('Fukuoka',)`, as Sendai's are - each
  label names one place; `Hakata Station` is the forecourt, anchored on the station house's doorway sprite,
  which every station house has), besides the generic shrine / torii / pond / pagoda / 7-Eleven / vending spots.

### San Franbourne, the home city, and its airport (issue #218)

devhouse people come from Melbourne or from San Francisco, so home is both at once: **one** city, played for
affection, not two halves. It is overseas - **reachable only by air** (see "Airports and flights" in
`trains-and-stations.md`): no station serves it, it is on no departures board, nobody is placed there by a trip
and the blog pipeline never offers it (`"blog": false` on the room, see `blog-pipeline.md`).

- **The name is written once.** `NAME` in `tools/generate_sanfranbourne.py` becomes `rooms.SanFranbourne.name`,
  and the Map label, the flights board, the flight's caption and the Map footer all read it from there (config
  `places.SanFranbourne` and `airports.SanFranbourneAirport` carry no label). The room key stays
  `SanFranbourne`. To rename the city: change `NAME` and re-run `generate_sanfranbourne.py` and
  `generate_konbinis.py SanFranbourne` (its 7-Eleven's room name, `7-Eleven · <name>`, is derived by that
  generator like every konbini's). Its airport has a name of its own, **Tullafrisco Airport**, the way Hakata
  station serves Fukuoka. `airports.test.js` fails if the bare name appears a second time in `config.json`.
- **San Franbourne** (`tools/generate_sanfranbourne.py`, 60x60), north to south down the **avenue** (columns
  28-31): the **airport terminal** and control tower (north-west; its double doors lead into
  `SanFranbourneAirport`) and the **sports ground** (north-east: a flat oval you walk on, four posts at each
  end, light towers that glow at night, banks of fog on `Tops`); the **tram street** (rows 15-17), where a
  **cable car** and a **green-and-yellow tram** share one pair of rails and the avenue crosses on a signalled
  zebra crossing (neither is a tile: the cable car runs the rails west of the avenue and the tram those east of
  it, and both can be ridden - the room's `tramways`, issue #245; "Shuttles" in `ambient-traffic.md`); the **painted ladies** (six terraces, each on a higher footing than the last) standing on a
  bluestone wall of **street art** with two **coffee windows** let into it, the **laneway** along its foot;
  the plaza with the **pointy pyramid** beside the **arts-centre spire** (both in `game.lookUp.sprites`), a glass
  tower, vending machines and the 7-Eleven `KonbiniSanFranbourne_53_27`; the **brown river** (solid, rowers on it)
  under the **red suspension bridge** - the deck is the avenue, and you walk between the legs of both towers
  (only the leg cells collide); the yellow **station with the clocks** over its door, drawn as Flinders Street
  Station seen from its corner (yellow render and red brick, the copper dome, `FLINDERS ST` and the nine
  clocks over an open arch, the striped clock tower; #483) (nobody catches a train there, a bump says so - you meet under the clocks; the two door cells under the clocks open into its
  concourse, see "Flinders Street's concourse"), townhouses and a palm garden; the boardwalk, the
  **pier** (flat, walked on to its end) with the raft of **sea lions** beside it (a bump from the pier says a
  line), and the island with the lighthouse out in the bay. Four **leaners** (`sfb-lean-{a,b,c,d}`, `LEANERS`
  in the generator) stand folded double at the waist by the tram stop, on the pavement between the two towers,
  in the laneway and beside the 7-Eleven: one solid cell each, off the avenue and every door, and a bump says
  that figure's one line (`Interactions.RULES`, kind `leaner`).
- **Art**: `tools/generate_sanfranbourne_art.py` (Pillow, in `ART_TOOLS`; `--preview out.png`) draws every
  `sfb-*` sprite, the `airport-*` furniture and the two flight pictures as shaded pixel art in the GuttyKreum
  palette - no brand marks but the 7-Eleven the game already has. The oval and the pier are flat
  (`Non-Collidables` with a `depthBias`, the `asahibashi-deck` recipe); the river is `pond-autotile`
  recoloured (`sfb-river_*`, so it is not a fishing spot); the light towers are named `...lamp-post` so
  `DayNight` lights them. The bridge, the station, the painted ladies, the lane and the two towers are in the
  house look (#322: sheet colours only, `generate_sendai_art`'s `pane` for dark glass with a glare, roofs seen
  from above, gold only as the unlit `c6a663`, integer drawing only); the cable rails and the lane wall are
  drawn flat on purpose (a rail tiled down the deck, a wall face the murals are painted on).
  The transport, sports, terrain and creature sprites (cable car, tram, rail, oval,
  goalposts, light towers, fog, terminal, pier, sea lions, palm, rock and the leaners) are in the house look
  (#328: `generate_sendai_art`'s `foliage` and `pane`; roofs from above, dark glass, unlit gold lamps), and
  the oval, pier, rail and fog are drawn flat on purpose. The airport kit and the two flight pictures are in
  the house look (#332: a `172459` silhouette, `pane` glass, screens off, unlit gold; the wall and the carpet
  flat on purpose; `plane-sky` six flat hours).
- **The two townhouses on the south row** (4,45) and (8,45) open into `HouseSanFranbourne_4_45, HouseSanFranbourne_8_45` (see House
  interiors; `generate_houses.py SanFranbourne`, #469), and there are no rubbish bins. The glass tower's pair of doors (47,27) and (48,27) open into `LobbySanFranbourne_47_27` (see Tower
  lobbies; `generate_houses.py --lobbies SanFranbourne`, kept through a rebuild of the town).
- **The pyramid and the spire open** (#502). The pyramid is an office block: its pair of doors (36,27) and
  (37,27), the two middle cells of its bottom row, open into `LobbySanFranbourne_36_27`, "Lobby · San
  Franbourne 1", with the receptionist, the job and `OfficeSanFranbourne_36_27` up its lift, as every tower's
  (`roomgen.TOWER_DOORS`; see Tower lobbies). It comes first in door order, so the glass tower's lobby is
  "Lobby · San Franbourne 2". The spire is the arts centre: its pair of doors (42,27) and (43,27) open into
  its foyer, `ShopSanFranbourne_42_27`, "Theatre · San Franbourne" (`FOYER`, see Shop floors): a plum wall
  with the box office's arched window, the padded red doors to the theatre and two show posters, a red carpet
  up the middle of the lobby's marble, a rope for the queue at the box office, a sofa and two palms. Nothing
  is sold; the box office, the doors and the posters each say a line (`Interactions.RULES`). ("Arts centre ·
  San Franbourne" is half a character too long for the desktop HUD bar on a countdown day.)
- **Built by** `generate_sanfranbourne_art.py` -> `generate_airports.py` -> `generate_sanfranbourne.py` ->
  `generate_konbinis.py SanFranbourne` -> `generate_stations.py` (the Haneda stop) ->
  `generate_houses.py SanFranbourne` -> `generate_houses.py --lobbies SanFranbourne` ->
  `generate_houses.py --shops SanFranbourne` -> `config_to_tiled.py` ->
  `make_worldmap.py`. `devhouse.world` has it far to the south-east of every Japan map.
- **On the Map** it is the one `overseas` place: a little plane in the sea south-east of Honshu on a dashed
  course off the corner of the picture (config `places.SanFranbourne`: `overseas: true`, and a `geo` that is a
  position on the picture, not a real longitude / latitude). The ring and the red dot work there as anywhere;
  the footer reads `San Franbourne (overseas)`. `HanedaAirport` and its rail stop belong to Tokyo's dot
  (`Places.of` follows `airports.<key>.serves`).
- **Arbory Afloat**, the floating bar, is moored on the river's south side behind the station (the real one
  floats beside Flinders Street). The deck (`sfb-afloat-deck`, 18x3 at (8,35), flat as the pier is) has its two
  front rows walked on, their river colliders taken off; its back row is the furniture, each piece a 2-row
  sprite whose top row is canopy over the water: the bar under a striped awning (`sfb-afloat-bar`, a bump opens
  `Shop.VENUES.afloat`, see `shop-and-economy.md`), three cabanas (`sfb-afloat-cabana-a` / `-b`, the daybed is
  sat on), two umbrella tables (`sfb-afloat-table-a` / `-b`, a stool on each cell) and three potted trees. The
  bank row (38) is railing (`sfb-afloat-rail`, solid) but for the two gangways (`sfb-afloat-gangway`, flat) at
  columns 11 and 25, the only way on. A string of bulbs (`sfb-afloat-festoon`, on `Tops`) and the bar glow at
  night (`GLOW` in the art tool, written to `spriteMetadata.glow`). The west crew of rowers is upstream of it.
  Nothing on it moves: the player stands on cells. Tests: `tools/tests/afloat.test.js`.
- **Tests**: `tools/tests/airports.test.js`.

### House interiors: a generic home for every house (issue #208)

One home has something of its own (`EXTRAS` in `generate_houses.py`: a sprite, a first-row floor column and a
width, asserted free in its layout): the player's home in San Franbourne, `HouseSanFranbourne_4_45`, has the
souvenir shelf of the progression's ending (#564, `home-souvenir-shelf`, drawn by `generate_house_art.py`)
against the back wall in front of the shoji. `src/Souvenirs.js` puts one thing per region on it in the game
(`journey.regions.<id>.souvenir`, `progression.md`), and a bump says what is there (Interactions `souvenirs`).

`tools/generate_houses.py <Town> [<Town> ...]` is the konbini recipe for homes: it finds a town's houses in
the town's map data, builds one `House<Town>_<x>_<y>` room per house (display name `House · Asahikawa 2`, formed
like a konbini's; the key is the kind, the town and the front's first door cell, `generate_houses.key_of`, #487,
so opening or removing another house renames no room, and only the number in the display name follows door order; the HUD writes the dot as a pipe, and where the bar is short it reads `Asahikawa house`,
`hudBrief`), opens the house's door (collider off, a hidden
transporter on the door cell, replaced in place) and puts the way out on the cell in front of it. With no
arguments it rebuilds every town that already has houses, and a re-run on an unchanged world is a no-op.
A town is given its houses by `.agent-queue/items/houses_apply.sh <Town> ...`, which runs the art tools,
the generator, `config_to_tiled` and lint for the rooms touched, then the five checks.

**Which towns have them** (23 houses; asserted by `houses.test.js`, "the roll-out"):

| Town | Houses | Stay sealed |
|---|---|---|
| Asahikawa | `HouseAsahikawa_5_26, HouseAsahikawa_10_26, HouseAsahikawa_15_26` (the riverside row of Hokkaido houses, `hokkaido-house-red` / `-blue`, door at the sprite's (1, 3)) | - (the ramen fronts and Heiwa-dori's shops are shop floors, not houses) |
| Fukuoka | `HouseFukuoka_44_18, HouseFukuoka_56_18, HouseFukuoka_48_31, HouseFukuoka_53_31` (two townhouses by the avenue, two machiya) | - |
| Kanazawa (a district of Hokuriku) | `HouseKanazawa_23_18, HouseKanazawa_28_18, HouseKanazawa_5_28, HouseKanazawa_25_49`: the two machiya at the east end of Higashi Chaya's lane, the machiya downtown beside the whisky bar, the samurai's house in its court behind the Nagamachi gate | 5..7: the three roofs seen over Nagamachi's walls stand in compounds that are solid throughout - nobody can stand at their doors, so the numbers are kept and unused |
| Market (a Tokyo district) | `HouseMarket_12_37, HouseMarket_38_37, HouseMarket_43_37` (the shopfront townhouses on the south street) | the Izakaya's house keeps its own door |
| Osaka | none: Shinsekai's two townhouses went when its ground was rebuilt (#396) | - (the black townhouse's lot on Dotonbori is the Devhouse now, see "The Devhouses") |
| Sapporo | none: its last six townhouses went when Tanukikoji was built (#219, stage 3) | - |
| San Franbourne | `HouseSanFranbourne_4_45, HouseSanFranbourne_8_45` (the two townhouses on the south row, #469) | - |
| Sendai | `HouseSendai_17_33, HouseSendai_22_33, HouseSendai_27_33, HouseSendai_26_44` (the machiya row, one townhouse on the south lane) | 1: the courtyard house behind its earthen wall; 6..10: the row behind the south wall - nobody can stand at their doors, so the numbers are kept and unused |
| Toyama (a district of Hokuriku) | `HouseToyama_14_14, HouseToyama_19_14, HouseToyama_24_14`: the three machiya on Iwase's old street (#469) | 4: the old house (the Airbnb) in the south woods, which are solid throughout - nobody can stand at its door (25,30), so the number is kept and unused |

Palace, Park, Tokyo and Shirakawa-go have no
houses. A door in a district of a stitched city (Market
in Tokyo, Kanazawa and Toyama in Hokuriku) is like a konbini's there: the transporter and the way
back are in the district's own cells (`RoomManager.resolve`), with stitching on or `?stitch=0`.
A machiya's doorway is the one cell of its footprint you can step onto (`sendai.test.js` and
`kanazawa.test.js` allow exactly that cell, for a machiya that is a house).

- **What is a house** (`roomgen.HOUSE_DOORS`): the three townhouse prefabs `house-blue` / `-red` / `-black`,
  found by their ground floor (`building-entrance-1/2/3`, door in the middle), and the machiya
  (`machiya-black` / `-red` / `-blue`, door in the middle of the front). **Not** a house: one whose door
  already leads somewhere (the station houses, the Izakaya in Market), and one with a shop sign at its
  front (`SHOP_SIGNS`: the ramen nobori - no town has one since Asahikawa's ramen alley got fronts of its own, #219). 7-Elevens, the discount
  store, high-rises and apartment blocks, shrine halls, pagodas, temple halls, landmark buildings and
  stations are never houses: each wants an interior of its own (a pagoda has one: see "Pagodas").
- **A house is skipped, and stays sealed, rather than anything being moved**: when the cell in front of its
  door cannot be stood on or walked to, when an NPC's base or dated position (any content date) is on the
  door or on that cell, or when a blog landmark's stand cell (`blog_to_npc.find_spots`) is. The run prints
  each one and why. A skipped house keeps its number in the town's door order (the number in the others'
  display names), and it is opened
  again by the next run once the reason is gone.
- **The interior** is one lit room in the void, like a konbini's (20x15, `interior: true`,
  `shopEnabled: false`, `house: {host, door, layout}`): a two-row back wall (plaster, shoji, fusuma, a
  window, the tokonoma with its scroll), nine by six cells of floor, and the **genkan** below it - three
  cells of stone a step down, shoes on one side and the shoe cupboard on the other - with the mat you leave
  by under its middle cell. You arrive in the genkan. Four layouts (`LAYOUTS`, drawn as text in the
  generator): `kotatsu` (everyone under one quilt facing the television), `futon` (beds by the closet, tea
  at the low table), `flat` (a bed on bare boards, a tatami corner) and `hearth` (boards round the sunken
  irori, a tatami room beside it). Each has tatami, a low table or hearth with cushions, a futon or bed, the
  tokonoma, a shoji or fusuma, a kitchen corner and a television or bookshelf. Furniture that stands
  against the wall (`AT_WALL`) is a 1x2 sprite whose top half is drawn over the wall's lower half.
- **Variety, and why a re-run is stable**: everything comes from the house's position. The layout is the
  house's own favourite (md5 of town and door) unless a house within twelve cells already has it - then
  the next one the neighbours lack, preferring the layout the town has used least (`pick_layouts`), so
  neighbours never match and a small town shows as many layouts as it has houses. The same hash mirrors the
  room or not and picks one of two tatami (green / sun-aged), two plasters (sand / moss), two sets of cloth
  (kotatsu quilt, futon, cushions) and the shoes in the genkan.
- **Nobody lives there yet**, and nothing is sold. One flavour interaction: bumping the kotatsu, the
  hearth, the stove, the television or the bookshelf says one line as a toast (the `flavour` rules in
  `src/utils/Interactions.js`, each with its `say`; `GameScene.checkNPCInteraction` shows it and does not
  restart it while it is up). `interior` keeps the blog pipeline out: a post is never placed in someone's
  house unless a landmark opts in.
- **A town generator needs no edit.** It rebuilds its room from scratch with every house sealed, so
  `roomgen.save_config` puts back the house doors the room had on load (`keep_house_doors`: a transporter
  into a `House...` room that still exists, where the house still stands and the rebuild put no other door),
  in the order they were in. The same function keeps every kind of interior listed in `roomgen.OWNED_DOORS`
  (a tower's lobby and a shrine's worship hall are the other two). A house the generator moved or removed stays sealed until `generate_houses.py`
  is run for the town, which also deletes the rooms no house claims any more, their `tiled/` maps and, in a
  ported town where the map still carries it, the door that led into them (issue #243: `roomgen.drop_stale`,
  the same for lobbies, shop floors, pagodas, shrine halls, 7-Elevens and discount stores; the run prints
  `removed`, `deleted` and `shut` lines, and `--dry-run` deletes nothing). The old doorway is sealed only if
  a house still stands on it: where the building is gone the cell stays as the town left it.
- **Art**: none of the GuttyKreum packs has a home interior (they are exteriors and a train car;
  there is no `Modern_Interiors`). `tools/extract_house_interior.py` takes what fits - floorboards from the
  Train Interiors car floor (`home-wood-floor`), a potted plant from the Japanese City pack (`home-plant`) -
  and `tools/generate_house_art.py` draws the other 34 `home-*` sprites in the house look (#330): half size,
  pixel-doubled, drawn with the file's own colours and repainted to GuttyKreum sheet colours by `SWAP` as each
  is saved, a 1px navy outline on what stands, the pack's dark glass in the windows, nothing lit yellow
  (`--preview out.png` on both). The colour constants and `box` / `speckle` / `wall_frame` / `plaster` are
  shared with `generate_devhouse_art.py`, so change a colour of the home kit in `SWAP`, not in the constant. The Devhouse tool starts its own `SWAP` from
  that table, so after a change to it rerun `generate_devhouse_art.py` as well (`check_generators.py` reports the
  drift otherwise). The wall
  pieces share one beam / rail / skirting (`wall_frame`) so they join side by side; shoji, fusuma and the
  tokonoma show no plaster, so they sit in a wall of either colour.
- **Lint** (`play.js lint`, and so `play.js check`): a home with floor its furniture has sealed off is
  `house-sealed-floor`, and a flavour object with no reachable side is `flavour-no-front`; the shop rules
  (`shop-no-front`, `shop-sealed-floor`) do not apply to a house. The generator asserts the same before it
  writes a room.
- **Build order**: `extract_house_interior.py`, `generate_house_art.py`, `generate_houses.py <Town>`,
  `config_to_tiled.py <House rooms> <Town>`, `play.js lint` for each. Nothing outdoors changes to the eye,
  so the world map is not rebuilt. To see a layout that no town has yet: `generate_houses.py --variants`
  prints all four, plain and mirrored, as JSON (what `tools/tests/houses.test.js` checks).

### Shop floors: a door into a shopfront (issue #219)

A third row of the same generator's `KINDS` table: `tools/generate_houses.py --shops <Town> [<Town> ...]` gives
every shopfront in `roomgen.SHOP_DOORS` a `Shop<Town>_<x>_<y>` room, found, skipped, sealed,
re-run and kept through a town rebuild exactly as a house or a lobby is. **Applied to Sapporo**: Tanukikoji's
souvenir shop, crab shop and drugstore are `ShopSapporo_19_37, ShopSapporo_26_37, ShopSapporo_36_37`, and Susukino's karaoke bar is `ShopSapporo_40_46`;
the Akarenga (`Akarenga · Sapporo`, the AKARENGA floor, no list; #518) is `ShopSapporo_5_16`, and the Clock Tower
(`Clock Tower · Sapporo`, the TOKEIDAI floor, no list; #518) is `ShopSapporo_39_18`.
**And to Asahikawa** (stage B): Heiwa-dori's second-hand bookshop (`Bookshop · Asahikawa`, list `books`, the
BOOKS floor, issue #478) is `ShopAsahikawa_17_9`, its sake shop (`Sake bar · Asahikawa`, list `standbar`), bakery
(`bakery`) and woodcraft shop (`Woodcraft · Asahikawa`, list `souvenirs`) are `ShopAsahikawa_19_9, ShopAsahikawa_22_9, ShopAsahikawa_27_9`, and ramen
alley's three counters, the shoyu, narrow and miso fronts (`Ramen · Asahikawa 1..3`, list `ramenya`, #524), are
`ShopAsahikawa_5_13, ShopAsahikawa_7_13, ShopAsahikawa_9_13`, and the station hall
(`Station · Asahikawa`, the CONCOURSE room, no list; #502) is `ShopAsahikawa_32_9`.
**And to San Franbourne** (#502): the spire, the arts centre (`Theatre · San Franbourne`, the FOYER floor, no list),
is `ShopSanFranbourne_42_27`.
**And to Karuizawa** (issue #261): Kyu-Karuizawa Ginza's bakery (`Bakery · Karuizawa`, list `bakery`), jam
shop (`Souvenirs · Karuizawa`, list `souvenirs`) and cocktail lounge (`Lounge · Karuizawa`, list `lounge`)
are `ShopKaruizawa_18_32, ShopKaruizawa_22_32, ShopKaruizawa_26_32` (see Karuizawa), on the `BOULANGERIE`,
`JAMSHOP` and `LOUNGE` floors (issue #562).
**And to Osaka** (#398, #471, #472, #473, #474): the okonomiyaki front on the north bank (`Okonomiyaki · Osaka`, list
`okonomiyaki`, the OKONOMIYAKI floor) is `ShopOsaka_19_16`, the crab house on the boardwalk (`Crab house · Osaka`, list
`crab`, the CRAB floor) is `ShopOsaka_30_16`, and Shinsekai's kushikatsu counter (`Kushikatsu · Osaka`, list
`kushikatsu`), shogi parlour (`Shogi parlour · Osaka`, list `shogi`, the SHOGI floor), gyoza izakaya (`Gyoza izakaya · Osaka`, list `gyoza`, the IZAKAYA floor), shooting gallery
(`Shooting gallery · Osaka`, list `shateki`, the GALLERY floor), tachinomi (`Stand bar · Osaka`, list `standbar`)
and dragon ramen shop (`Ramen · Osaka`, list `ramenya`, the RAMEN floor) are `ShopOsaka_6_37, ShopOsaka_10_37, ShopOsaka_15_37` and `ShopOsaka_39_37, ShopOsaka_41_37, ShopOsaka_45_37` around
the retro arcade (`Arcade · Osaka`, #470, the ARCADE room, no list), `ShopOsaka_34_37`. The ramen shop sells `ramenya`, not `ramen`: that is Susukino's stall list, and a ramen room
sits you at its bar (as Asahikawa's).
**And to Kanazawa** (#475): Higashi Chaya's four teahouses (`Teahouse · Kanazawa 1..4`, list `teahouse`, a room of
their own, CHAYA) are `ShopKanazawa_5_18, ShopKanazawa_9_18, ShopKanazawa_13_18, ShopKanazawa_17_18` (see Kanazawa). The whisky bar downtown (#477, `Whisky bar · Kanazawa`, list
`whisky`, the WHISKY floor) is `ShopKanazawa_10_28` (tests find it by its `shop` marker, not its key).

**And to Sendai** (#515): Zuihoden's door at (50,12) (a `SHOP_DOORS` row `[(3, 4)]`, `FRONTS['sendai-zuihoden'] =
dict(interior='zuihoden')`) opens into `Zuihoden · Sendai`, the ZUIHODEN room of its own, no list; it is
`ShopSendai_50_12` (tests find it by its `shop` marker, not its key).

**And to Okayama** (#521): the castle's keep, its pair of doors at (17,18) and (18,18) up steps from its landing
on the river (a `SHOP_DOORS` row `[(3, 6), (4, 6)]`, `FRONTS['okayama-keep'] = dict(interior='okayama-keep')`),
opens into `Castle · Okayama`, `ShopOkayama_17_18`, whose lookout is up its stair in the same room (#556);
nothing is sold (tests find it by its `shop` marker).
**And to Shirakawa-go** (#517): the big gassho farmhouse's door at (19,10) (a `SHOP_DOORS` row `[(2, 4)]`,
`FRONTS['shirakawa-gassho'] = dict(interior='gassho')`) opens into `Farmhouse · Shirakawa-go`, the GASSHO room of
its own, no list; it is `ShopShirakawago_19_10` (tests find it by its `shop` marker, not its key). The second big
house, door (20,27), is skipped (nobody can stand in front of it) and has a `shopfronts.SEALED` row.

**And to Nara** (#522): the Great Buddha Hall's pair of doors at (36,9) and (37,9), the steps (a `SHOP_DOORS` row
`[(5, 7), (6, 7)]`, `FRONTS['nara-daibutsuden'] = dict(interior='daibutsuden')`), opens into `Daibutsuden · Nara`,
the DAIBUTSUDEN room of its own, no list; it is `ShopNara_36_9` (tests find it by its `shop` marker, not its key).

**Himeji's keep** (#520) opens at (13,7) and (14,7). Its `SHOP_DOORS` offsets are `[(5, 7), (6, 7)]`,
and its `FRONTS` row selects the `himeji-keep` interior. Both cells lead to `Castle · Himeji`
(`ShopHimeji_13_7`), where the stair is walked up to the lookout in the same room (#556).

**And to Asakusa** (#479): the two Nakamise stall halls either side of the temple approach in `Market`, laid from
`shrine-walls` tiles, had no door drawn. Each now has `nakamise-door_0_0`, a door sprite of its own in place of the
middle tile of its street wall, at (22,37) and (33,37) (a `SHOP_DOORS` row `[(0, 0)]`, `FRONTS['nakamise-door'] =
dict(interior='nakamise')`), into `ShopMarket_22_37` / `ShopMarket_33_37` (`Nakamise · Asakusa 1` / `2`, list `souvenirs`:
OMIYAGE), built by `generate_houses.py --shops Market`. Both get the `NAKAMISE` floor, `build_shop` with eight
sprites of `generate_house_art.py`: stone flags under a vermilion-and-plaster wall and a 仲見世 sign, a stall of
fans, masks and pinwheels and one of lucky cats and daruma, a counter with a ningyo-yaki mould that is the till,
and jars of rice crackers; the two stalls and the jars say a line. Market is a ported map, so the door tile (and
the lattice taken off it) is a hand edit of `config.json` that no generator restores; `generate_houses.py` finds
the door by its sprite, so a moved hall needs only a re-run. Tests: `tools/tests/nakamise.test.js`.

**And to Toyama** (#516): two landmarks, each a room of its own that sells nothing. The port observation tower
(`Port tower · Toyama`) is `ShopToyama_37_8`, with its lookout `LookoutToyama_37_8` up the lift, and the Glass Art Museum
(`Glass Art Museum · Toyama`, both its doors) is `ShopToyama_37_18`. Its black-ramen shop (`Ramen · Toyama`, list
`ramenya`, #524) is `ShopToyama_28_14`.

- **A few layouts**. `SHOP`, for most: a white back wall with two posters, two shelves either side against it, seven
  by five cells of floor, a counter with a till, a plant in each front corner, the mat below the middle. `RAMEN`,
  for a front whose `tools/shopfronts.py` `FRONTS` row says `ramenya` (issues #367, #441 and #443), is a ramen bar, back to front: two rows of the
  Izakaya's `izakaya-in-wall` with the kitchen pass under its noren in the middle (`ramenya-in-wall-noren`, a length of
  the wall); a small kitchen on the crab shop's `crabshop-floor` tile (`ramenya-in-range` with its steaming stock pots,
  `ramenya-in-prep`, `home-fridge`); a closed cook's aisle; the counter (`ramenya-in-counter`, six cells, the till: the
  `venue` rule takes it in a room with a `shopMenu`) closed by a stack of `izakaya-in-casks`; six `ramenya-in-stool`
  seats in front of it that face the counter; one open row of the Izakaya's boards for customers, and the lobby's mat.
  The counter is only reached from a stool (`check_interior` and `play.js lint` allow that). The `ramenya-in-*` kit is
  `tools/generate_ramen_bar_art.py`'s. A `SHOP_LAYOUTS` row may
  also bring its own floor, wall and furniture (issue #371): `ground` (`key_of(c, r)`, the floor and the doorway's
  cell), `back` (the wall tile, or `key_of(c)` for a wall that changes along its length, issue #478: the wall is as many rows deep as the tile is tall, and a wall of two rows or more is
  inside the boundary, as the karaoke bar's, so a phone shows it whole) and `kit` (a layout character -> (sprite,
  cells wide[, rows tall]): on `wall` hung on the wall, on `floor` a prop, or with rows a tall piece standing on
  this, its foot cell, drawn over the rows above; on `wall`, an entry with rows is a length of the wall itself, as
  deep as it; a lower-case letter only shows the cells a wide piece covers);
  and `flat` (issue #473: a layout character -> a sprite laid on Over Floor and walked over, a cushion).
  `_` on `floor` is closed floor: a collider and nothing placed (#441). `OMIYAGE`, Tanukikoji's
  souvenir shop: `home-wood-floor` boards, the `omiyage-in-wall` plaster-and-timber wall, the `北海道みやげ` sign
  over the open middle, a rack of boxed sweets in each back corner, the counter left of centre, crates and gift
  boxes. `DRUGSTORE`, Tanukikoji's drugstore: the konbini's pale chequer, the white wall, the `クスリ` sign over a
  dispensary cabinet, two drinks shelves and two first-aid shelves, a pharmacy counter in front of the cabinet
  and a sale basket in each front corner. `CRAB`, Tanukikoji's crab shop (issue #370): `crabshop-floor` steel tile, a
  tiled `crabshop-wall` with a かに noren over the way to the back, a crab tank in each back corner, the seafood counter
  (`crabshop-counter`, the till: the `venue` rule takes it as it takes `office-counter2`) and an ice display in the
  middle row, styrofoam crates in the front corners; the tank and the ice display each say a line (`crab-tank`,
  `ice-display`), and it has no menu poster, so no Time Travel clock. Its seven `crabshop-*` sprites are in the house
  look too. `OKONOMIYAKI`, Osaka's okonomiyaki house (issue #472): `home-wood-floor` boards under a charred-board
  `okonomiyaki-in-wall`; the `お好み焼` sign, a copper hood and menu plaques hung on it; the cook's side (a dresser
  either side of the back range) shut behind a counter the width of the room, three lengths drawn as one (sauces,
  an iron teppan, the till); three `izakaya-stool` seats at the teppan, and the customer's side open but for a
  stack of `osaka-beer-crates`. The whole counter is the till (one `venue` rule for `okonomiyaki-in-counter*`),
  reached from the stools or on foot at either end; nothing else says a line, and it has no poster, so no Time
  Travel clock. Its nine `okonomiyaki-in-*` sprites are `generate_house_art.py`'s, in the house look. `GALLERY`, Shinsekai's
  shooting gallery (issue #474): `home-wood-floor` boards under a one-row `shateki-in-wall` of mint boards hung with a
  shelf of prizes, three paper targets and a rifle rack; two rows of lane; a six-cell counter (`shateki-in-counter`,
  the till) across the room, open at the keeper's east end; a crate of spare prizes in each front corner. Its six
  `shateki-in-*` sprites are in the house look; the targets, prizes, rack and crates each say a line. `SHOGI`,
  Shinsekai's shogi parlour (issue #473): a home's green tatami under a one-row `shogi-in-wall` of sand plaster
  between timber posts, hung with the club's name tags and a framed `王将`; the keeper's desk (`shogi-in-desk`, the
  till) and a shelf of folding boards in the back corners; three low boards on their legs (`shogi-in-board-a` /
  `-b`, two games) in the middle row with a `home-zabuton` cushion either side of each (`flat`: seats by the home
  cushion's rule in `Seats.js`, sat on where you stop); a strip of `home-wood-floor` boards inside the door. Its
  seven `shogi-in-*` sprites are in the house look; the boards, name tags, frame and shelf each say a line. `IZAKAYA`, Shinsekai's gyoza izakaya (issue #471): the Izakaya's boards as a chequer under a one-row
  `gyoza-in-wall` (beam, plaster, dark boards), four menu strips between two red lanterns and a blue `餃子` noren
  over the way to the kitchen hung on it; behind the counter a small gyoza grill and a back shelf, the rest closed
  floor; a counter the width of the room (`gyoza-in-counter-a` at each end, `gyoza-in-counter-b` between); five
  `izakaya-stool` seats in front of it (the Izakaya's stools, so `Seats.js` already seats them) and the street's
  beer crates in a front corner. The whole counter is the till (`venue` rule, list `gyoza`), reached from a stool or
  on foot at either end. Its seven `gyoza-in-*` sprites are `generate_house_art.py`'s, in the house look.
  `WHISKY`,
  Kanazawa's whisky bar (issue #477): the Izakaya's boards under a two-row `whisky-in-wall` of dark green plaster and a
  timber wainscot; a six-cell back-bar of bottles before a dark mirror (`whisky-in-backbar`, standing against the
  wall), the counter (`whisky-in-counter`, the till) right in front of it, open at its east end; five
  `whisky-in-stool` seats (the karaoke stool's rule in `Seats.js`; up from one opens the list); a cask
  (`whisky-in-cask`, says a line) at the bar's end and in each front corner; two `whisky-in-lamp`s `hung` over the
  bar (the layout key `hung`: pieces on `Tops`, nothing solid). Its `flags` (a second layout key: room flags on top
  of `shopEnabled` / `shopMenu`) make the room `lanternLight`, so at night it dims and the lamps and the back-bar
  glow (`Glows.SPRITES`). Its six `whisky-in-*` sprites are in the house look. `BOOKS`, Heiwa-dori's second-hand bookshop in Asahikawa (issue #478): a sage `bookshop-in-floor` carpet,
  a back wall that is itself the bookshelves (`bookshop-in-wall-a` / `-b`, alternating: `back` as a function of the
  column), two free-standing stacks (`bookshop-in-shelf`), the reading table (`bookshop-in-table`) with the
  Izakaya's stool at it, the till counter (`bookshop-in-counter`: the `venue` rule) and a box of hundred-yen
  paperbacks (`bookshop-in-pile`); the wall, a stack, the table and the box each say a line. Its seven
  `bookshop-in-*` sprites are in the house look. The twelve sprites (`omiyage-in-*`, `drugstore-in-*`) are
  `tools/generate_house_art.py`'s, in the house look; their counters open the list, and the sign, racks, boxes,
  shelves and baskets say a line (`Interactions.js`).
- **Two landmarks** (#502). `FOYER`, San Franbourne's arts centre (the spire), is a layout that sells nothing:
  `sells=False` (a layout key) leaves `shopMenu` off the room, so no bump opens a list. It is the lobby's
  marble (`lobby-floor`) with a red carpet up columns 2-4 (`foyer-in-carpet`) and onto the mat, under a plum
  wall (`foyer-in-wall`) with the box office (`foyer-in-wall-boxoffice`, 2x2), the padded doors to the theatre
  (`foyer-in-wall-doors`, 3x2, over the door's column) and two show posters (`foyer-in-wall-poster-a` / `-b`),
  each a length of the wall as deep as it (`kit` entries with rows); a rope (`foyer-in-rope`) makes the queue's
  lane at the box office, a lobby sofa (a seat) and a palm in each front corner. The box office, the doors and
  the posters each say a line. Its seven `foyer-in-*` sprites are `generate_house_art.py`'s, in the house look.
  Asahikawa Station's hall is `CONCOURSE`, a room of its own (`SHOP_BUILDERS['concourse']`, `build_concourse`)
  on the lobby's floor (11x6) in the station kit (`generate_station_art.py`): a green-banded wall with the
  town's name board at each end and `station-departures-none` (運休 NO SERVICE) on `Tops`; on the first row, the
  ticket machines, a line of gates that is solid from end to end (`station-gate-end-w`, two `station-gate-shut`,
  `station-gate-end-e`: a shut gate says a line, and no rule of a station's open gate matches it) and the
  7-Eleven kiosk (`station-kiosk`, the `counter` rule: the konbini's list, and no stamp, since the room is
  `shopEnabled: false`); a tactile path from the door to the gates, two benches (seats) and two planters. It is
  lit at night as Flinders Street's concourse (no `lanternLight`) and has no clerk (staff on a new floor wait on
  #528). Both fronts have a pair of doors: `apply` records both in the marker (`shop: {host, door, doors,
  type}`), so `roomgen.owned_door` keeps both through a town rebuild, as a lobby's pair.
- **Sapporo's two landmarks** (#518), two layouts that sell nothing (`sells=False`), built by `build_shop` as
  `FOYER` is. `AKARENGA`, the old government hall (`Akarenga · Sapporo`): a home's boards (`home-wood-floor`) with
  a red runner up the door's column (`akarenga-in-carpet`) to the grand stair in the back wall
  (`akarenga-in-wall-stair`, 3x2: furniture roped off at its foot, not a way up), two governors in oils either
  side (`akarenga-in-wall-portrait-a` / `-b`), white plaster over red brick (`akarenga-in-wall`), a case with an
  old map of Hokkaido (`akarenga-in-case`, 2x1), a model of the hall under glass (`akarenga-in-model`, 1x2,
  walked behind) and a palm in each front corner. `TOKEIDAI`, the Clock Tower (`Clock Tower · Sapporo`): white
  weatherboards over a green wainscot (`tokeidai-in-wall`), the movement behind glass over the door's column
  (`tokeidai-in-wall-works`, 3x2), a window onto the pendulum (`tokeidai-in-wall-window`), an exhibit board at
  each end (`tokeidai-in-wall-board-a` / `-b`), and four of the station's benches from behind
  (`station-bench-back`, 2x2 stood on its foot row: its top row is the open seat, `Seats.js`), facing the
  movement. The twelve sprites are `generate_house_art.py`'s, in the house look; the stair, the portraits, the
  case, the model, the movement, the window and the boards say seven lines (`Interactions.js`).
- **Kyu-Karuizawa Ginza's three** (issue #562), each the inside of its own front, built by `build_shop`; the 21
  `karuizawa-(bakery|jam|lounge)-in-*` sprites are `generate_karuizawa_art.py`'s, in the fronts' colours. Each
  counter is the till (one `venue` rule). `BOULANGERIE`, the bakery: terracotta tiles (`karuizawa-bakery-in-floor`)
  under the half-timbered wall (`-in-wall`), its west three cells the shelves of bread (`-in-wall-shelves`, 3x2),
  the brick oven under the front's chimney in the east (`-in-wall-oven`, 2x2); the pastry case (`-in-counter`, 3x1)
  with the baker on closed boards behind it, a table of baskets (`-in-breads`) and a stand of trays (`-in-trays`).
  The oven, the baskets and the trays say a line. `JAMSHOP`, the jam shop: a home's boards under a back wall that is
  the shelves of jars, two bays alternating (`karuizawa-jam-in-wall-a` / `-b`); the tasting table (`-in-table`), the
  counter (`-in-counter`) with the shopkeeper behind it on open floor, a rack of postcards (`-in-postcards`, 1x2,
  walked behind) and a crate of apples (`-in-apples`); the jars, the table, the postcards and the apples say a line.
  `LOUNGE`, the cocktail lounge: the Izakaya's boards and a rug (`karuizawa-lounge-in-rug`) under the fireplace
  (`-in-wall-fireplace`, 3x2) in the west of a dark-boarded wall on a stone dado (`-in-wall`); two wing chairs
  (`-in-armchair`, seats by the Devhouses' armchair rule in `Seats.js`) either side of a low table (`-in-table`);
  the back-bar (`-in-wall-backbar`, 3x2), the bar (`-in-counter`, 3x1) with the bartender on closed boards behind
  it, the whisky bar's two stools and two casks, and two lanterns `hung` over the bar (`-in-lantern`). Its `flags`
  make it `lanternLight`: at night it dims and the fire, the lanterns and the bottles glow. The fire and the table
  say a line.
- **A clerk at the counter** (issues #466, #528). Twelve shop floors have one: the five on the plain `SHOP` floor, the
  souvenir shop (`OMIYAGE`), the two crab shops (`CRAB`), the drugstore (`DRUGSTORE`), and, since #528, the
  bookshop (`BOOKS`) and the shooting gallery (`GALLERY`), and Karuizawa's jam shop (`JAMSHOP`, floor (5, 1), #562). Where they stand is the
  layout's `clerk=(column, row, the counter's letters)`: the free cell behind the till half of the counter, floor
  (2, 1), room (8, 6); in the drugstore, whose counter stands against the dispensary cabinet, its till end on its own
  row, floor (5, 1). The bookseller stands at the west end of the bookshop's till, floor (0, 3), room (6, 8): the
  one cell behind it, (2, 2), is the only way to the corner by the shelf; the gallery's keeper behind the counter's
  east end, floor (5, 1), room (11, 6), the counter's open end still the way to the lane. Who they are is the front's row in `SHOP_CLERKS` (sprite family -> the name over their head, a
  trade such as "Baker", one of the interim sets `khoi` / `sam` / `xander`, the next clerked door along a row
  different (Heiwa-dori has four, so one set comes twice), and two
  lines of greeting). `build_shop` writes them as staff NPCs (`staff`, `stationary`, see `maps-and-rooms.md`)
  who tend the counter (`tends`, the counter cell beside them, #540): a bump on the clerk or the counter is their
  line in the toast and the list. The pharmacist's cell is the only front of
  the drugstore's first-aid shelf at floor (5, 0), which goes quiet; its twin at (6, 0) says the same line. The
  generator refuses a clerk cell on free floor that is not behind or at the end of the counter or is in the door's
  column, and one that shuts any floor off from the door, and `check_interior` runs with the cell taken;
  `tools/tests/shop-clerks.test.js` holds that no kind of bump is lost.
- **Staff behind a closed counter, and servers** (issue #540). A `clerk` cell need not be free floor: on the closed
  floor of a kitchen (`_`), a fixture's cell or row -1 (the wall's lower row) the cell right below it must be one of
  the counter's letters, and nobody walks there (`play.js check` judges them by what they tend). A layout may also
  have a `server=(column, row, letters)`: free floor off the door's column, on the customers' side, tending the
  first cell of the letters (or nothing, with none). Who: `SHOP_CLERKS` for the clerk, `SHOP_SERVERS` for the
  server; a row's sprite set may be a tuple, one for each shop of the type in door order (the two Nakamise halls,
  the four teahouses), so neighbours do not look alike. `shop_staff` writes both, for `build_shop`, `build_bar`,
  `build_arcade` and `build_chaya`. Today: the ramen bars' cook in the aisle (3, 1) and server past the last stool
  (6, 3); the gyoza cook on the closed floor under the noren (5, 0); Karuizawa's baker (1, 0) and bartender (5, 0)
  on closed boards behind the pastry case and the bar (#562); the okonomiyaki server (0, 2); the whisky
  bartender on the back-bar's foot row (3, 0); the shogi keeper beside the desk (1, 0); the Nakamise stallkeeper
  (2, 1); the karaoke bartender on the bottle wall's lower row (1, -1); the teahouse hostess beside the hearth
  (bengara (1, 1), gunjo (5, 1)); the arcade attendant (0, 1), who tends nothing (it sells nothing). Each staffed
  room and its neighbours on a row wear different sets of the three, and no cast member on a content day stands in
  a room in the look of its staff (`tools/tests/extras.test.js`). Zuihoden has nobody. To give a layout staff: its
  `clerk=` / `server=` entry, a row for every front on it in the table (a missing row is an error); regenerate with
  `generate_houses.py --shops <Town>`.
- **A room of its own** (`SHOP_BUILDERS`: layout key -> builder, used instead of `build_shop`; the karaoke bar's
  key is `bar`). Susukino's
  karaoke bar (`susukino-karaoke`, issue #372) is `BAR`, built by `build_bar`: a dark bar with a two-row back wall
  (a wall of bottles, padded wall, a karaoke screen), a bar with the beer tap, drinks and the till, a stool, a
  microphone stand, a speaker, a low table and a sofa seen from behind, on a carpet chequer. It keeps the shop
  floor's size, origin and door column, so the host's door and the arrival cell do not change. Its
  `karaoke-in-*` art is drawn by `generate_house_art.py` in the house look (sheet colours, ink outline, no lit
  yellow). The bar is the till (the `venue` rule of `Interactions.js`); the screen and the microphone each say a
  line; the stool and the sofa are seats (`Seats.js`), and up from the stool opens the list. Kanazawa's Higashi
  Chaya teahouses (issue #475) are `CHAYA`, built by `build_chaya`, in two dresses of the same room mirrored:
  `chaya-gunjo` (`kanazawa-chaya-a`: ultramarine walls, gold tatami) and `chaya-bengara` (`kanazawa-chaya-b`: red
  walls, green tatami). A two-row back wall of earth with the tokonoma and a shoji, the tea shelf and a gold folding
  screen against it, the sunken hearth with its kettle, a low lacquer table with six cushions round it, a paper
  lamp and a shamisen on its stand; the step board above the genkan you arrive on, the doormat below it. The
  tatami, cushions, tokonoma, shoji, lamp, genkan, step and doormat are the home kit (`home-*`); seven
  `chaya-in-*` sprites are drawn by `generate_house_art.py` in the house look (the two walls take the home walls'
  `wall_frame`, so they join the tokonoma and shoji). The table is the till (TEAHOUSE: Green Tea); the hearth,
  the screen and the shamisen each say a line; the cushions are seats (#488). Shinsekai's retro
  arcade (`osaka-retro-arcade`, key `arcade`, issue #470) is `ARCADE`, built by `build_arcade` on the same floor,
  origin and door column: a two-row back wall (shelves of prizes, a GAME marquee, violet cladding under a pink
  neon tube), a prize counter, three upright cabinets (pink, blue, mint) and two crane machines standing against
  it, and two table cabinets with a stool each, on a confetti carpet chequer; fifteen `arcade-in-*` sprites by
  `generate_house_art.py` in the front's colours. Nothing is sold (no `shopMenu`): the counter, the cabinets,
  the cranes and the tables each say a line (`Interactions.js`), and the two stools are seats facing their table
  (`Seats.js`), from which a press towards the table says its line. Sendai's Zuihoden (`sendai-zuihoden`, key
  `zuihoden`, issue #515) is `ZUIHODEN`, built by `build_zuihoden` on the same floor, origin and door column: a
  two-row back wall of black lacquer under a gilt beam and painted brackets, two of its tiles with the Date crest,
  the altar in the middle (the seated statue of Date Masamune behind open gilt doors), a candle stand either side
  against the wall, the offering box on the door's column, a glass case of relics and his armour on its chest, on
  the Izakaya's dark boards; seven `zuihoden-in-*` sprites by `generate_house_art.py` in the house look. Nothing
  is sold (no `shopMenu`). The room is `lanternLight`, with two `Glows.SPRITES` rows (the candle stand, the
  altar); the offering box is the temple's rule (¥5, a blessing, `TempleVisit`), and the statue, the case and the
  armour each say a line. Okayama Castle's keep (`okayama-keep`, issue #521) is `KEEP`, one room built by
  `build_keep` (see Keeps, below): a display floor two columns wider than the shop's (9x5) on the Izakaya's dark
  boards under a two-row wall of black boards and white plaster, with a rack of spears and matchlocks on it, the
  stair up in it, the armour, the gilded roof fish and the palanquin standing on the floor; and over that wall the
  lookout, whose wall is four open windows over Korakuen (one view cut in four) and a plain bay. Twelve
  `okayama-keep-in-*` sprites by `generate_house_art.py`; the palanquin, the armour, the roof fish, the rack and
  the windows each say a line. A key held from the street stops at the palanquin, and out of the door on the
  quay, whose boat steps carry no water.
  A builder is called `(name, host, front, family, key)` and may return a third value, `{key: room}`, the rooms
  up from its own: each gets the marker `shop: {host, of: <the front's room>, type}` and no `door` (nobody's kept
  door), and is built, kept and dropped with its front's room. A front with a pair of doors lists both in its
  marker (`shop.doors`).
  armour each say a line. Shirakawa-go's big gassho farmhouse (`shirakawa-gassho`, key `gassho`, issue #517) is
  `GASSHO`, built by `build_gassho` on the same floor, origin and door column: a two-row back wall of earth
  between smoke-dark posts over a board wainscot, with the loft's hatch, farm tools on pegs (a hoe, a sickle, a
  two-man saw, snowshoes) and a straw raincoat under a sedge hat; a home's sunken hearth (`home-irori`) on a
  home's boards with four cushions round it (seats), a roped-off ladder standing under the hatch (furniture, a
  `stand`, not a stair), a rack of silkworm trays against the wall and rice bales in a corner; the way out is a
  home's (the step board, the genkan stone, the doormat). Seven `gassho-in-*` sprites by
  `generate_hokuriku_art.py` in the house look. Nothing is sold (no `shopMenu`): the hearth, the tools, the coat,
  the ladder, the trays and the bales each say a line. Himeji Castle's keep (`himeji-keep`, key `himeji-keep`,
  issue #520) is `HIMEJI_KEEP`, one room built by `build_keep` (see Keeps, below): a hall 9x5 (its door column
  the hall's middle), a two-row back wall of white plaster over dark boards between timber posts, two weapon racks
  on it (spears and matchlocks), two suits of armour laced in green and a model of the keep standing on the floor,
  on the Izakaya's dark boards; in the back wall, off the door's column, the steep stair up to the lookout, under
  four windows that are one view south over the white wall, the moat, the avenue and Koko-en, and a plain bay. A
  key held in from the street stops at the model. Eleven `himeji-keep-in-*` sprites by `generate_house_art.py` in
  the house look. Nothing is sold: the racks, the armour, the model and the windows each say a line.
  Nara's Great Buddha Hall (`nara-daibutsuden`, key
  `daibutsuden`, issue #522) is `DAIBUTSUDEN`, built by `build_daibutsuden` on the lobby's floor and door column
  (11x6): a back wall three rows deep inside the room's outline (white plaster between timber posts under a head
  beam, bracket blocks and a lintel), the Great Buddha one 5x4 wall piece in its middle (a gilt halo, the bronze
  figure, his lotus dais) whose last row, his stone platform, lies on the first floor row and is solid; the
  offering box before him on the door's column, the incense burner two cells up from the door, four great
  pillars of timber staves (`stand`s three rows tall), the one at the back on the east with the hole through its
  foot, on stone flags. Seven `daibutsuden-in-*` sprites by `generate_house_art.py` in the house look. Nothing
  is sold (no `shopMenu`). The room is `lanternLight`, with two `Glows.SPRITES` rows (the halo, the burner's
  embers); the box and the burner are the temple's rules (`offering`, `incense`, `TempleVisit`), and the Buddha
  and the pillars each say a line. The Buddha is in `game.lookUp.sprites`, so a landscape phone's camera lifts
  to his face from the cells before his dais. A further shopfront
  gets a room of its own the same way: a layout, a builder, a row in `SHOP_BUILDERS` and the
  front's `FRONTS` row naming its key. A builder is called `(name, host, front, family, key)`, `key` the room's
  key, and returns `(room, arrive)` or `(room, arrive, {key: room})` with the rooms up from it (the port tower's lookout), which
  `apply()` writes beside it. Toyama's two landmarks (#516) are built so: `build_museum` lays `MUSEUM`, the Glass
  Art Museum, on the lobby's 11x6 floor and chequer under two rows of cedar louvres (`toyama-museum-in-wall`,
  inside the boundary): a boat heaped with glass floats on a black dais, two clumps of glass reeds and two works on
  white plinths (each 1x2, walked behind), a reception desk, a `lobby-sofa-back` facing the boat and two palms.
  `build_port_tower` lays `TOWER`, a 6x3 lobby under its own wall (plaster over the podium's stone), a notice
  board and a lift (`toyama-tower-in-lift`, 2x2: its top row solid, its open doors walked into going north), and
  `LOOKOUT`, an 8x4 room of boards whose back is four window panes (`toyama-tower-in-window-1..4`, one view of the
  port, the bay and the Tateyama range cut in four), two sofas facing the glass, and the lift down as a sill
  (`toyama-tower-in-sill`) in its front edge, walked onto going south. A held key repeats the step after the fade,
  so each end of the lift lands on plain floor that leads away from it and nobody rides straight back. The
  lookout is `daylight` (graded with the street). The 14 `toyama-museum-in-*` / `toyama-tower-in-*` sprites are
  drawn by `generate_hokuriku_art.py` in the house look. The boat, reeds, works, desk, panes and board each say a
  line (`Interactions.js`); the lobby kit's desk, lift and directory are not used, because a bump on them is the
  job (Career) in any room, nor is the `deck` marker, which would make the door Fukuoka Tower's ride.
  Hikone's keep on Lake Biwa (#523) is `HIKONE`, one room built by `build_keep` (see Keeps, below): a small hall
  7x5, of pale bare boards (`home-wood-floor`) under a back wall of white plaster between posts
  (`biwa-keep-in-wall`, the same with a gun port, `-wall-loophole`, and one great bent pine beam, `-wall-beam`,
  3x2), the Ii clan's red armour with its two tall gold horns on the door's axis (`-armour`, 1x2) and their
  banner (`-banner`, 1x2), both on the hall's first row, and a steep stair up to a lookout of the same boards
  whose back is a plain bay and three bell windows (`-window-1..3`, one view west over the lake to the Hira range
  cut in three). The armour stands on the door's column, so a held key stops at it from the street. The eleven
  `biwa-keep-in-*` sprites are drawn by `generate_lakebiwa_art.py`, which also draws the gate in the keep's base;
  the armour, banner, beam, gun port and windows each say a line.
- **Keeps** (#556): a castle keep is ONE room, as a pagoda is (`generate_pagodas.py`): never a second room up a
  transporter. `build_keep` builds all three (`HIMEJI_KEEP`, `KEEP`, `HIKONE`) from the `KEEPS` table, keyed by the
  interior key (`himeji-keep`, `okayama-keep`, `hikone-keep`). The room is 20x18 and the hall keeps its layout,
  its first board row on row 11 (`KEEP_Y`): rows 3-4 are the lookout's wall (its window panes and a plain wall
  bay, solid, in the boundary), rows 5-7 the lookout's boards, row 8 the lookout floor's cut edge (`<keep>-edge`,
  drawn on every column, walked only on the stair's), rows 9-10 the hall's back wall, rows 11-15 the hall, and
  the mat on row 16. The stair (`<keep>-stair-up`, 1x3, flat on Over Floor) covers rows 8-10 of its column and
  comes out of the hatch (`<keep>-stair-down`) on the lookout's last row: you walk up and down it, with no fade,
  and the boundary's notches either side of it hold you on the stair and on the lookout's boards. The lookout is
  as wide as the hall; the columns no pane starts on take the keep's plain `wall`. The room has no light flag: it
  is lit at every hour, the lookout's windows too (`daylight` would grade the hall as the street,
  `lanternLight` would dim it all at night). The HUD bar reads the keep's name throughout.
- **Named by what the front sells** (`SHOP_TYPES`: sprite family -> label, list, shelves): `Souvenirs · Sapporo`,
  `Crab shop · Sapporo`, `Drugstore · Sapporo`, `Karaoke bar · Sapporo` (numbered only where a town has several
  of one type that open: a front that is skipped takes no number and is not counted, #517).
- **It sells**: the room is `interior`, `shopEnabled: false` (not a store: no stamp, no Konbini Pilgrim, the
  shelves are only to look at) and `shopMenu: souvenirs | omiyage | crab | drugstore | bar | standbar | bakery | ramenya | lounge | kushikatsu | shateki | shogi | gyoza | teahouse | whisky`, so a bump on the counter opens that
  row of `Shop.VENUES` - a short list (the arcade, the arts centre's foyer, Asahikawa's concourse, Zuihoden, Toyama's museum and port tower (#516), Hikone's keep (#523) and Sapporo's Akarenga and Clock Tower (#518) have no `shopMenu`: nothing there is sold), mostly off the existing catalogue; `crab` sells four seafood foods of its own (issue #370); `omiyage` (Tanukikoji's souvenir
  shop, issue #371) sells three Hokkaido sweets of its own and the drugstore adds Ukon Tonic (see Shop). The room's `shop` marker is
  `{host, door, type}`, plus `doors` for a front with a pair (both kept through a town rebuild, #502), and a room up
  a lift or stair from it is marked `{host, of, type}` (no door of its own).
- A new shopfront elsewhere is a row in `roomgen.SHOP_DOORS`, one in `SHOP_TYPES` and one in `tools/shopfronts.py`
  `FRONTS` naming its layout key (and a `Shop.VENUES` row if it sells something else); a front that stays shut
  gets a `FRONTS` row saying why. See `generators-and-checks.md`, "Shopfronts".
- **A room whose key changes** (a front opened earlier in door order renumbers the rest; a konbini, discount
  store or worship hall that moves to another door cell, issue #531) gets a row in
  `config.json` `roomRenames` (old key -> new key, issue #486): `AchievementManager.load` moves a returning
  player's saved "Paint the board" cells (`gamev2_painted_tiles`) to the new key, merged with any it has, and
  saves, and `Shop.load` moves the stamp card's stamps the same way (`Stamps.renamed`, issue #531). It holds the 25 numbered konbini, discount-store and hall keys of #531; a unit test (`room-renames.test.js`) holds that every old key
  is no longer a room and every new one is.

### Tower lobbies: a door into every high-rise (issue #216)

The same generator opens a second kind of building: `tools/generate_houses.py --lobbies <Town> [<Town> ...]`
gives every high-rise, office tower and block of flats a `Lobby<Town>_<x>_<y>` room (`Lobby · Sapporo 2`). It is
the house code with another row in its `KINDS` table, so everything above holds - found in the town's map
data, keyed by its door cell, skipped and sealed by the same rules, a no-op on a re-run, kept through a
town rebuild by `roomgen.save_config`. **Applied to every town that has a tower**: twenty-five lobbies in nine
towns, no tower skipped. Asahikawa, Tokyo, Park, Shirakawa-go and Toyama have no towers.

| Town (display name) | Rooms | Tower and its door cell(s) in the town |
|---|---|---|
| Osaka | `LobbyOsaka_5_17` "Lobby · Osaka" | the blue office block (5,17) |
| Sapporo | `LobbySapporo_51_15..3` "Lobby · Sapporo 1..3" | its own office blocks (#219): the brick one in the Clock Tower block (51,15); the glass one west of the station plaza (12,16); Susukino's neon corner building (35,46) |
| Market (Asakusa) | `LobbyMarket_16_29` "Lobby · Asakusa" | highrise-yellow (16,29) |
| Palace (Marunouchi) | `LobbyPalace_49_13..2` "Lobby · Marunouchi 1..2" | highrise-yellow (49,13); midrise-apartment (42,15) |
| Shinjuku | `LobbyShinjuku_9_20..9` "Lobby · Shinjuku 1..9" | the street of high-rises (#94, rebuilt by #505). On the promenade: highrise-apartment (9,20); -glass (15,20)+(16,20); -blue (22,20); -yellow (28,20). On the avenue: midrise-apartment (7,38); highrise-blue (13,38); -glass (18,38)+(19,38); -apartment (24,38); -yellow (29,38) |
| Fukuoka | `LobbyFukuoka_17_18..4` "Lobby · Fukuoka 1..4" | highrise-glass (17,18)+(18,18); -blue (22,18); -yellow (26,18); midrise-apartment (38,18) |
| Sendai | `LobbySendai_23_20` "Lobby · Sendai" | highrise-yellow (23,20) |
| Kanazawa | `LobbyKanazawa_15_28..2` "Lobby · Kanazawa 1..2" | highrise-yellow (15,28); midrise-apartment (28,28) |
| SanFranbourne | `LobbySanFranbourne_36_27`, `LobbySanFranbourne_47_27` "Lobby · San Franbourne 1..2" | the pyramid, `sfb-pyramid` (36,27)+(37,27) (#502); highrise-glass (47,27)+(48,27) |

A town's only lobby has no number. The way out of each is the cell below its (first) door.

- **The roll-out for a town** (from `gamev2/`; check first with `--dry-run`, which must list nothing as skipped):
  `python3 tools/generate_houses.py --lobbies <Town> ...`, then `python3 tools/config_to_tiled.py <Town> ... <each
  Lobby room>`, then `node tools/play.js lint` for each of those rooms and the checks. Market and Palace are
  ported maps with no generator: their tower doors live only in `config.json` and their `.tmj`.
- **No sealed towers** (owner rule): where a prop stood in front of a tower's door, the prop moved rather than
  the tower staying shut. Fukuoka's two pavement lamps at (18,19) and (38,19) - in front of the glass tower's
  right door and the flats' - stand one cell aside, at (19,19) and (37,19) (`generate_fukuoka.py`).
- **A store's block is not a tower** (`STOREFRONTS` in `generate_houses.py`): Sendai's flats
  (`highrise-apartment` at (38,9), door (40,16)) have the town's 7-Eleven standing directly across their door on
  purpose ("the 7-Eleven under an apartment block", `generate_sendai.py`), so the building is entered through
  the store. A tower with a `seven-eleven` on the row in front of its door, across the door's column, is
  reported as "not a tower ... in use" - not as skipped - gets no lobby and no number, and its door stays shut.
- **On a phone's HUD bar** a lobby's short form is its town's, "Osaka lobby", as a house's and a shrine's
  (`hudBrief`, `src/utils/NpcStates.js`). A town whose name makes that longer than 15 characters
  (`HUD_BRIEF_MAX`: what one row holds with the short date, its year and the starting wallet at 667x375) keeps
  the kind and its number instead: Marunouchi's read "Lobby 1" and "Lobby 2" ("Marunouchi lobby" is 16), and
  so do San Franbourne's two (#502), and so count down on a lead-in day on both phones. The rule is the same
  for a house or a shrine of a long-named town ("House 3", "Shrine"): Asahikawa's worship hall (#212; gone
  with its shrine in #219) read "Shrine", because "Asahikawa shrine" is 16 and cost the bar its year at 667x375. The whole name still shows
  wherever the bar has room for it. A town-led form can still be too long for the countdown, as a house's can: "Kanazawa
  lobby" (14) shows the date at 844x390, and every town-led lobby but Osaka's does at 667x375.

- **What is a tower** (`roomgen.TOWER_DOORS`): the five generic building sprites `highrise-yellow`,
  `-blue`, `-glass`, `-apartment` and `midrise-apartment` and Sapporo's `sapporo-office-brick` and
  `sapporo-office-glass`, with the door cells of their prefabs, and San Franbourne's pyramid (`sfb-pyramid`,
  #502), the one landmark that is an office block: its prefab has no door point, so its row is the two middle
  cells of the sprite's bottom row, and it has no `FRONTS` row (`shopfronts.py` rejects a row for another kind's
  door). Landmark towers (Tokyo Tower, the Sapporo TV Tower, Tsutenkaku, castles) are not towers here: each gets an
  interior of its own, as Fukuoka Tower has (its door is a lift up to its observation deck, see "Fukuoka
  Tower's deck") and Tsutenkaku and Tokyo Tower have (a lift lobby, a shop room, and a deck: "Tsutenkaku's lobby
  and deck", "Tokyo Tower's Foot Town and Main Deck"),
  and the ones still shut are in "Sealed landmarks";
  the discount store has its own shop floor.
- **A pair of doors** (the glass tower's): each door that passes the skip rules opens into the same lobby
  and the way out is the cell in front of the first; one that does not stays shut, and the tower is skipped
  only when neither passes. The lobby records them (`lobby: {host, door, doors}`).
- **Which run touches what**: a town named without `--lobbies` has only its houses (re)built, with
  `--lobbies` only its towers; with no town, every town that already has houses or lobbies is rebuilt, each
  kind for the towns that have it (what `check_generators.py` runs). `--dry-run` prints what a run would
  build and skip and writes nothing.
- **The lobby** is one design, identical everywhere for now (`LOBBY`, drawn as text in the generator;
  20x15, `interior: true`, `shopEnabled: false`): a stone-panelled back wall with two lifts and the
  building directory, eleven by six cells of chequered polished floor, the reception desk, a sofa either
  side of a glass table, a palm in each corner, and the entrance mat one cell below the middle of the
  floor. You arrive just above the mat. **The left lift is walked into** and goes up to the tower's office
  floor (issue #464, `LOBBY['up']`). Both steel leaves fit within one column. The top cell is solid and
  the lower cell holds the hidden exit.
  **The right lift is the job's**: it is on the street door's column, so a key held from the street still
  ends against it and never rides up past the desk. **The lobby is where the job is** (issue #226, `src/Career.js`,
  see "Career" in `shop-and-economy.md`): a bump on the reception desk asks which of three jobs you want
  (Software Engineer, Designer, Software Architect; each keeps its own record). **Both lifts ask which
  floor** (#452): the left is still walked into and the right still bumped, and either opens the floor list
  (`Career.callLift`) once you hold the pass; without it, a line pointing at the desk. The office's lift
  asks too, pass or not. The floor picked is a door fade to its **lift stop** (`RoomManager.liftStop`: the
  cell the other floor's lift threshold leads to, `lift_exit`). **The shift is upstairs** (#454): sit on an office chair and bump the desk's
  computer (kind `computer`) for the ready screen. All three are rules in `Interactions.js`, group `career`; the directory is still a `flavour`
  line and says three teams are hiring. Every lobby has the job, and one built later has it without an edit.
- **A receptionist** (issue #468, `RECEPTIONIST` in the generator) stands behind the middle of the desk, on the floor row above it, so
  the desk is still walked up to from the row below: a staff NPC (`staff: true`, `stationary: true`, #492,
  see `maps-and-rooms.md`) in Sam's sprite with a two-line greeting, never counted as the cast. They tend the
  desk (`tends`, its first cell, #540): a bump on them or on the desk is one thing, their line in the toast and
  the desk's choice of jobs.
- **An office floor in every tower** (issues #463, #464, #551): `Office<Town>_<x>_<y>` above `Lobby<Town>_<x>_<y>`
  ("Office · Osaka", "Office · Fukuoka 2"), marked `office: {host, lobby, floor: 2}`, built with its lobby by
  every `--lobbies` run (and pruned with it: a tower that is skipped or gone loses both rooms and both maps).
  It has no town door and no world cell: the lift is the only way to it. Its lift is the same shaft as the
  lobby's left one (`OX + OFFICE['lift'] == LX + LOBBY['up']`, `OY == LY`: the same room column and row on both
  floors). Each threshold leads to `lift_exit` at (7,4), one tile to the right of the lift approach. Holding Up
  on arrival bumps the panelling. Its back wall is inside its outline (`view=True`), so on a landscape phone both
  rooms (8 rows each) are followed by the camera and the lifts come on screen.
  `OFFICE` and `build_office(name, host, front)` are in the same generator: **an open-plan floor** (#551) of
  timber boards (`home-wood-floor`), `OW` x `OH` = 16 x 7 at (`OX`, `OY`) = (2, 4), wider than the lobby's, in
  the same 20x15 map. The back wall is six columns of the lobby's panelling round the lift, then ten of glass:
  five panes of one view of the towers across the avenue (`openplan-window-1`..`-5`), which join the panelling
  with no step. Three zones, left to right: **kitchen and play** by the lift (a beer fridge and the home kit's
  kitchenette standing against the wall, the shop kit's `office-watercooler`, a ping-pong table); **the desks**,
  two benches of five (`office-desk-computer`, the computer is the desk's own sprite, and the job's shift: a
  `career` rule of kind `computer`, answered from the chair, #454) with an office chair, a seat facing up, on the
  cell in front of every desk, facing the glass, and a palm at the end of each bench; **the lounge** on a rug
  (`openplan-rug`, `OFFICE['rug']`), the lobby's two sofas and glass table with a beanbag at each end of it
  (seats). Rules in `Interactions.js` with `room: 'office'` (a room with an `office` marker) or keys of their
  own: the cooler pours the konbini's free cup of water (`water`); the fridge, the kitchenette, a pane and the
  table each say a line. Nothing is sold or given away. The room is not graded by the hour, so the panes show a
  day view at any time. The lift's lower cell holds the only exit, down to `front` in `host`. The generator's
  `--office` option prints the first tower's office as JSON (its own `size` and `origin`). The layout and lift
  are checked in `tools/tests/office-floor.test.js`, the bumps, seats and art in `open-plan-office.test.js`.
- **Art**: the eleven `lobby-*` sprites are drawn by `tools/generate_house_art.py`, in the same style, and so is the
  office floors' `openplan-*` kit (#551): the five panes, the beer fridge (the konbini cooler's cabinet,
  `generate_cooler_art.draw`, restocked), two beanbags, the ping-pong table and the rug.
- **Lint**: a lobby, and an office floor, is held to a home's two rules under the same names (`house-sealed-floor`,
  `flavour-no-front`; the desk and the lifts are furniture you bump as well, and are held to the second).
  Tests: `tools/tests/lobbies.test.js`, and `tools/tests/career.test.js` for the job.
- **A town redesign** that keeps a tower keeps its lobby door (`roomgen.save_config`); one that removes a
  tower leaves a `Lobby` room behind until `generate_houses.py --lobbies <Town>` is run again, which drops it
  and its `tiled/` map; the other lobbies keep their keys.

### Shrine worship halls (issue #212)

A shrine hall is enterable: its top step (the `shrine` / `shrine-red` prefab's door cell, building cell
`(1, 4)`) carries a hidden transporter into a worship hall of its own, `Shrine<Host>_<x>_<y>` by its door
cell (issue #531; HUD: `Shrine | Asakusa`, the host's display name).
Every hall in the world has one: **Tokyo** (`ShrineTokyo_30_20`, Palace Shrine), **Market** and **Park**
(`ShrineMarket_44_15`, `ShrinePark_41_13`), **Kanazawa** (`ShrineKanazawa_45_42`, blue, standard; Asahikawa's
`ShrineAsahikawa1` went when the zoo gate was built where its shrine stood, #219) and **Fukuoka**'s two, both red and large: Kushida Shrine (`ShrineFukuoka_38_30`) and Dazaifu Tenmangu
(`ShrineFukuoka_47_48`). Dazaifu's hall is its own sprite (`dazaifu-hall`, stamped sealed right across): its door is
building cell `(3, 4)`, the right half of its two-wide steps, in line with the bridge
(`roomgen.SHRINE_DOORS` has a row per hall tile).

- **`tools/generate_shrines.py [Host ...]`** owns the interior and the door it opens in the host, like
  `generate_konbinis.py`: the room is rebuilt from scratch (its NPCs kept), the door cell is unsealed and its
  transporter replaced in place, and the two exit mats lead to the cell in front of the door. With no host it
  rebuilds the halls already wired (what `check_generators.py` runs); a host is named the first time.
  `.agent-queue/items/shrines_apply.sh <Host> ...` is the whole roll-out for a town (art, generator,
  `config_to_tiled`, lint, the five gates).
- **Removing a hall** (issue #243): take it out of the host and re-run the generator, with the host or with
  no argument (a town named by a hall's `shrine` marker is visited even when its last door is gone). The
  removed hall's own room, its `tiled/` map and the door into it are deleted by the run, and no other hall
  is renamed (`roomgen.drop_stale`); nothing is deleted by hand.
- **A town generator keeps the door.** A generated town rebuilds its room and stamps the hall sealed;
  `roomgen.save_config` then puts the door back exactly as it does a house's (`keep_house_doors`, see House
  interiors): the hall's room carries `shrine: {host, door, look, size}`, and `'Shrine'` is a row of
  `roomgen.OWNED_DOORS` (room-key prefix -> that marker and the door sprites, `SHRINE_DOORS`), so a door
  the room had on load is restored where the hall still stands (cell unsealed, transporter back in its
  place in the list) and dropped where the hall moved or its room is gone. No town generator needs an edit
  for its shrine to stay open; `shrines.test.js` proves it on a scratch copy (Fukuoka and Kanazawa
  rebuilt, then Kanazawa's hall sealed and rolled out again), and `check_generators.py` for every wired
  town. Another kind of interior is one more row in `OWNED_DOORS`.
- **The steps stay open.** The prefab seals the hall and leaves its door and the three cells of its bottom
  step open; a town must not plant on them. Kanazawa's wood did (a cedar's trunk across the door, the step's
  east end solid), so `hokuriku.Kit.woods` takes `clear=`: cells that stay out of the wood, planted and
  cleared again rather than skipped so the rest of the seeded scatter does not move. `generate_kanazawa.py`
  passes the hall's bottom step; `shrines.test.js` holds the step open in every town.
- **What is inside** (20x16; the floor is 18x10): the inner sanctuary (`honden`, 6x3) on a raised floor
  at the back, its doors open on the mirror, offerings and paper wands in front of it; a see-through railing
  one row in front (drawn over the sanctuary: its feet are a row lower) with a standing lamp at each end; the
  thick straw rope (`shimenawa`, Tops) across the sanctuary's lintel; the offering box (`saisen`, 2x2, solid)
  with the bell and its braided rope over it (`bell`, Tops); a cloth runner from the door to the box;
  pillars 1x3 with only the foot solid, so the shaft is walked behind (Occlusion fades it); a garland of rope
  and paper (the pack's own, `shrine-in-rope`) between the front pair's heads; hanging paper lanterns; a
  tatami room with a taiko and cushions; the miko's counter (she is part of the sprite, not an NPC: a bump on it is her line, the `miko` flavour
  rule, #540); a rack
  of wishing plaques (`ema`); the fortune stand (`omikuji`) and its rail of tied fortunes; daylight through
  the door (`doorlight`, a flat sprite: Non-Collidables with a negative `depthBias`).
- **Three variants.** The look follows the roof: under `shrine-top` (blue) the hall is bare cypress, white
  plaster and indigo on a cool dark floor, the counter on the west side and standing lamps either side of
  the box; under `red-shrine-top` it is vermilion and gilt on a warm dark floor, the mirror image, with a
  second pair of pillars level with the box. `LARGE` in the generator (Kushida, Dazaifu Tenmangu) builds a
  26x18 hall with a third pair of pillars (two cells outside the nave's two, between them: in the nave's own
  columns its head would stand on the foot of the pair by the box), plaques and tied fortunes on both sides
  and twice the hanging lanterns. `HALLS` maps a hall's
  tile to its door cell, `NAMES` gives a hall its own name: Kushida, Dazaifu Tenmangu, and the hall inside the
  palace moat, "Palace Shrine" (`ShrineTokyo_30_20`) - "Shrine · Imperial Palace" would not fit a phone's one-row
  HUD bar at 667x375 (issue #219). A name of its own does not make a hall large: `LARGE` lists those.
- **Lantern light.** The room is `interior` (never offered to the blog pipeline, no day/night grade) and
  `lanternLight`: at night only, `DayNight.gradeFor` dims it warm (`LANTERN_NIGHT`) and every `*-lanterns*`
  tile gets its halo. `shopEnabled: false`: nothing in it is a konbini fixture.
- **Something to do** (`src/ShrineVisit.js`, two `shrine` rules in `Interactions.js`; proposed, not yet
  confirmed by the owner - the file's header says how to take it out): bump the offering box and ¥5 goes in,
  the bell rings (a toast: there are no sound effects) and a blessing is said; bump the fortune stand and
  ¥100 draws the day's omikuji, great blessing to great curse. One a game day, kept in the shop's save blob,
  read back free until the date changes. No overlay, no key: a bump, so touch works as it stands. One visit
  per bump (`ShrineVisit.fresh`): a key held against the box or the stand pays once, until it is let go - also
  across the menu or any overlay opened and closed with the key still down (`ShrineVisit.held`, fed
  `InputHandler.heading()` every frame: while the direction that bumped is held it is still that bump; let go
  or turned about it is over, so a key pressed again inside the menu is a new bump). The rule asks what is
  held and never the clock: a frame of any length with the key down is the same bump (#251).
- **The ema rack** (`shrine-in-ema`, in every hall): rule `ema`, group `social` (#561). On the online site a
  bump opens the shrine's wall of plaques other players hung, and hangs one for ¥300 (`online.md`, Ema);
  offline it says "wooden plaques, each one a wish. the ink on the newest is still wet".
- **Art**: `tools/generate_shrine_art.py` (needs Pillow; `--preview out.png`) draws every piece as shaded
  pixel art in the two looks (`shrine-in-<piece>-red|blue`, shared pieces `shrine-in-<piece>`), in the
  GuttyKreum pack's colours only (the tool's `PACK`, enforced by `settle()` and `shrines.test.js`), outlined
  in the temple sheets' navy `1f1f3b`, with the standing lamp in the pack's dim gold `c6a663` and the night
  glow left to the lantern halo (#314). The sanctuary (`honden`) and the runner are still in the tool's old
  colours until #299 redraws them; the temple
  packs are exteriors only, and `tools/extract_shrine.py` cuts the one interior piece they have, the garland.
  Both are in `check_generators.py`.
- **Doors and blog NPCs**: the door-front cell stays clear (`NPCManager.atDoorway`; `shrines.test.js` holds
  it for every dated position). `the shrine` LANDMARK stands its visitor at building cell `(1, 6)`, the foot
  of the two steps: two cells below the door, not in front of it, and walked round by the side of the
  bottom step. A base NPC is config data and is moved by hand when a door opens where it stood: Xander's
  Asahikawa cell was the one in front of the hall's door (31,27) and is (33,28) now (the hall is the zoo gate since #219, and he stands in front of it).

### Underground arcades (chikagai)

Japanese cities run a shopping arcade under their main streets, reached by stairs from the pavement. A town
gets one from three files: `tools/chikagai.py` (data only: the arcade's shape, its shopfronts, its exits and
where each exit's entrance stands on the street), `tools/generate_chikagai.py [Host ...]` (the room
`Chikagai<Host>` and the doors into it) and `tools/generate_chikagai_art.py` (the `chika-*` sprites and the
street entrance, `chikagai-entrance-snow`, 2x3: solid but for the foot of its steps, a pair of door cells).
The art is drawn in the house look, in the pack's colours only, and owns its palette: it takes only the canvas
and text helpers from `generate_station_art.py`, and `pane`, `foliage` from `generate_sendai_art.py` (#316).

- **The town's own generator stamps the entrances** where the table says (`chikagai.TOWNS[town]['exits'][slug]
  ['street']`), sealed; `generate_chikagai.py` opens them and wires both door cells of each, and
  `roomgen.save_config` keeps those doors through a town rebuild (`OWNED_DOORS`, marker `chikagai` on the room,
  as a house's or a lobby's). Walking onto the steps takes you down to the foot of the matching stairs; each
  exit brings you back up onto the cell in front of its entrance.
- **The room** is a cross of corridors: an east-west hall with 3x2 shopfronts set into its north wall behind a
  stone apron, and a stem north and south. Exits in a north wall are stairs under a gold exit sign with the
  place's name (`chika-exit-<slug>`, drawn from the table); one in a south wall is steps in the front wall under
  a hanging sign (`chika-sign-<slug>`). Tactile paving runs from every exit to a line down the hall; pillars,
  benches and planters stand south of it (the station interior's sprites); coin lockers and a floor map at the
  foot of the north stairs; capsule machines at the hall's west end. Movement is held by the room's `boundary`
  (the floor and the stairs), so the walls need no colliders.
- **What a bump does** (`Interactions.RULES`, `Shop.VENUES`): the bakery, the coffee counter and the standing
  bar sell a short list (see Shop); the bookshop, the florist, the shuttered front, the capsule machines and the
  map say one line. The room is `interior` and `shopEnabled: false`: no day/night grade, never offered to the
  blog pipeline, no stamp.
- **Sapporo** has the first: **Aurora Town** (`ChikagaiSapporo`, 42x21). Its four entrances are beside the
  station's doors (28,13), in Odori Park's east block on the path (33,23, where a tree stood), tucked in by the
  TV Tower (52,24, reached up the plaza's east side; the two shrubs there went) and east of Tanukikoji (47,37).
  Underground the station stairs are at the head of the north stem, Odori Park's and the TV Tower's at the two
  ends of the hall, Tanukikoji's at the foot of the south stem. Stage 4 built Susukino and left the south exit
  where it was (east of Tanukikoji, a short walk down the east street from the crossing); to move it to
  Susukino, change its `street` cell in the table and re-run both generators.
- **Another town**: add a row to `chikagai.TOWNS`, stamp `chikagai.ENTRANCE` at each exit's `street` cell in the
  town's generator, run `generate_chikagai_art.py` (exit signs), `generate_chikagai.py <Town>`, then
  `config_to_tiled.py Chikagai<Town> <Town>` and `play.js lint` for both. The entrance art has snow on its
  roof; a town without snow needs a second entrance sprite first.
- Tests: `tools/tests/chikagai.test.js`.

### The palace's audience hall (issue #215)

**What "the palace" is on the map.** Inside the moat of the Tokyo district `Tokyo` (display name "Imperial
Palace") stands one long blue-roofed building: a central hall, three `temple-hallway` pieces either side of
it and a three-storey tower (`pagoda-roof` over `pagoda-floor`) at each end. The central hall is the `shrine`
prefab and opens into its worship hall, "Palace Shrine" (`ShrineTokyo_30_20`, see above): that door is untouched.
The towers are the palace's own doors: the foot of each (building cell `(1, 2)` of its `pagoda-floor`:
`Tokyo` 19,22 and 41,22) carries a hidden transporter into ONE interior, `PalaceHallTokyo1` (HUD: `Palace
Hall`, the Map footer `Palace Hall (in Tokyo)`). You come in at the foot of a side corridor and go out by
either door: the west mats put you on 19,23, the east mats on 41,23, so the hall is also a way through.

- **`tools/generate_palace.py`** owns the interior and the two doors, in the shrine generator's pattern: the
  room is rebuilt from scratch (its NPCs kept); in the host, which is a ported map with no generator, it
  removes the one collider on each door cell and puts the transporter on it, replaced in place, and touches
  nothing else. A re-run is a no-op, and from a sealed palace it rebuilds the same world (`palace.test.js`).
  `.agent-queue/items/palace_apply.sh` is the whole thing for a checkout whose palette has moved on (art,
  generator, `config_to_tiled`, lint, the doorway check, the five gates).
- **Door keeping.** The room carries `palace: {host, doors}` and `'PalaceHall'` is a row of
  `roomgen.OWNED_DOORS` (`PALACE_DOORS`: the `pagoda-floor` sprite, on `Over Floor`, which is why
  `roomgen.DOOR_LAYERS` names two layers). A pagoda in another town is the same sprite and is not a palace: a
  door counts only when it leads into a room with the marker.
- **What is inside** (26x22; the floor is 24x15), an Edo audience hall (ohiroma):
  - the back wall, three rows tall, under the edge of a coffered ceiling: twelve cells of gold-leaf screens
    painted as one picture (`mural`: an old pine, cranes, gold cloud, water), staggered shelves
    (`alcove-shelves`) to their left and tasselled lacquer doors (`alcove-doors`) to their right;
  - the dais (`dais`, 12x3, solid): a matted floor one step up with the lord's empty seat, his arm rest and
    sword, two candle stands, two braziers; a suit of armour west of it, a rack of swords east;
  - a tatami hall, the retainers' cushions in two rows, six gilt lamps hung over it (`lamp-hang`, Tops);
  - a side corridor (engawa) of boards two cells wide down each side, daylight through its paper screens
    lying across it (`sun-w` / `sun-e`, flat), separated from the mats by vermilion-and-black pillars;
  - a long corridor across the front between the two doors, walled off from the hall by two runs of painted
    screens (`fusuma-tiger`, `fusuma-waves`, 6x2) with a four-cell way through between them;
  - in that corridor: the visitors' book and the guard's rack of polearms by the west door; a waiting room
    at the east end, a folding screen (`byobu`), tea on a low table, cushions.
- **Depth** (see `occlusion.md`): pillars are 1x3 with only the foot solid; the painted screens are two rows
  with only the foot row solid, so from the hall you walk behind their heads and they fade; the armour, the
  swords, the lamps, the folding screen and the book stand are solid at the foot only; the hung lamps are
  `Tops` with a `depthBias`.
- **Lantern light.** `interior` (never offered to the blog pipeline) and `lanternLight`: at night only the
  hall dims warm and its lights come on. They are not `*-lanterns*` tiles: each has its spots in
  `Glows.SPRITES` with numeric colours (`palace-in-andon`, `-lamp-hang`, `-guardpost`, and on `-dais` the two
  candles, which breathe, and the braziers' embers).
- **Something to do** (`src/PalaceVisit.js`, two `palace` rules and three `flavour` rules in
  `Interactions.js`; the orchestrator's proposal, not confirmed by the owner - the file's header says how to
  take it out): bump the dais and you request an audience; one of six dry answers, in turn. Bump the armour,
  the swords or the guard's post for a line. Bump the visitors' book and you sign it: free, once a game day,
  kept as `guestbook: {date, n}` in the shop's save blob (see `shop-and-economy.md`); a second bump that day
  reads it back. No overlay, no key; one answer per bump by the offering box's rule (`ShrineVisit.fresh` /
  `.held`).
- **Art**: `tools/generate_palace_art.py` (needs Pillow; `--preview out.png`) draws all 32 sprites
  (`palace-in-<piece>`) as shaded pixel art at the shrine kit's scale; every scatter is seeded, so a re-run
  is byte-identical. It and the generator are in `check_generators.py`. Every colour is one of the GuttyKreum
  sheets' (the tool's palette block; `palace.test.js` checks it), the outline is the navy `1f1f3b`, and the
  lamps and candles are the dim gold `c6a663` with a small `f3d890` core: the night glow is `Glows.js`'s
  alone (#341).
- **Doors and blog NPCs**: no dated position, district stand cell or landmark stand cell is on a tower door
  or the cell in front of it (`palace.test.js` holds it for every date); `the Imperial Palace gate` (28,34)
  and `the palace moat` (20,33) are far from both.

### The temple's main hall (issue #213)

**What "the temple" is on the map.** At the head of the stall street in the Tokyo district `Market` (display
name "Asakusa") stands one great red-roofed hall laid from tiles (`shrine-walls` under `red-shrine-top-parts`),
twelve cells wide, its double door at the top of four `castle-stairs`: the hall the `Senso-ji temple` landmark
hangs on. It is not the district's shrine: that is the smaller `shrine-red` prefab east of it (43,11), which
keeps its own door and worship hall (`ShrineMarket_44_15`, "Shrine · Asakusa", see "Shrine worship halls"). The
temple hall was sealed; its two door leaves (`shrine-walls_2_2` at `Market` 27,15 and 28,15) each carry a
hidden transporter into ONE interior, `TempleMarket1` (HUD: `Senso-ji`, the Map footer `Senso-ji (in Tokyo)`).
You arrive inside the leaf you walked through and leave onto the step below it (27,16 / 28,16).
The two stall halls on the stall street below it are entered too, into a Nakamise stall room each (see "Shop
floors", "And to Asakusa", #479).

**Senso-ji only, for now.** Any other temple gets its interior when its city is rebuilt (#219): the rebuild
moves those buildings, so a door wired today would be redone. Zuihoden in Sendai no longer waits: it is a room of
its own on the shop floor (see Shop floors, #515), not a second `generate_temple.py` hall, and its door is found by
its sprite, so a rebuild of Sendai reopens it wherever it stands. `tools/generate_temple.py` is written for one hall; a second one is a second host and layout there.

- **`tools/generate_temple.py`** owns the interior and the two door cells, in the palace generator's pattern:
  the room is rebuilt from scratch (its NPCs kept); in the host, a ported map with no generator, it removes the
  one collider on each leaf and puts the transporter on it, replaced in place, and touches nothing else. It
  finds the door as the two `shrine-walls_2_2` tiles side by side with a step below each (the gate and the side
  halls are laid from the same family and have no such pair). A re-run is a no-op, and from a sealed temple it
  rebuilds the same world (`temple.test.js`). `.agent-queue/items/temple_apply.sh` is the whole thing for a
  checkout whose palette has moved on (art, generator, `config_to_tiled`, lint, the doorway check, the gates).
- **Door keeping.** The room carries `temple: {host, doors}` and `'Temple'` is a row of `roomgen.OWNED_DOORS`
  (`TEMPLE_DOORS`: the `shrine-walls_2_2` leaf, the door cell itself). The same tile elsewhere is not a temple
  door: a door counts only when it leads into a room with the marker.
- **What is inside** (26x22; the floor is 24x15), a Buddhist main hall (hondo): dim, old gold and dark red
  lacquer on worn stone - not the shrine's bright hall and not the palace's mats and boards:
  - the back wall, three rows tall, one picture cut into five pieces, under the edge of a coffered painted
    ceiling and a frieze (clouds; over the sanctum two dragons either side of a flaming pearl): the charm
    counter (`wall-charms`) at the head of the west aisle; old gold panels with a heavenly maiden each, brocade
    banners and hung lanterns (`wall-tennin-l` / `-r`); between them the cabinet (`kuden`) - the golden canopy
    (tengai) hung with jewels, the seated Kannon half-hidden behind brocade curtains; the hundred-drawer
    fortune cabinet with its shaker cylinder (`omikuji`) at the head of the east aisle;
  - the inner sanctum (`naijin`, 16x4, solid): mats, the altar and its offerings, two banks of candles, gilt
    lotus stands, the monk's seat, all behind a gilt lattice drawn as a mesh you see through, open in the
    middle over a low rail under a brocade valance;
  - down the middle, on the door's two columns: the offering box (`saisen`, 4x2), the great bronze incense
    burner with its smoke (`jokoro`, 4x3), and inside the doors the great red paper lantern (`chochin`, 4x3,
    `Tops`; its lettering is 観音, "Kannon": no sponsor's name);
  - eight columns, the great drum and the bowl bell before the lattice, a rack of votive candles on the west
    wall, the rail of tied-up bad fortunes on the east, candle stands, vases of gilt lotus and a bench either
    side of the doors, hung gilt lanterns and a little incense haze (`haze`, `Tops`, nearly transparent).
- **Depth** (see `occlusion.md`): columns are 1x3 with only the foot solid; the burner's top row (its smoke)
  is walked behind; the great lantern and the hung lanterns are `Tops` under four rows tall with a
  `depthBias`, so you walk under the great lantern and it fades over you.
- **Lantern light.** `interior` (never offered to the blog pipeline) and `lanternLight`: at night only, the
  hall dims and its lights come on, each a row of `Glows.SPRITES` with numeric colours (`temple-in-toro-hang`,
  `-shokudai` and `-candles`, which breathe, `-chochin`, the embers of `-jokoro`, and on `-naijin` and `-kuden`
  the sanctum's candles and gold).
- **Something to do** (`src/TempleVisit.js`, three `temple` rules and six `flavour` rules in `Interactions.js`;
  the orchestrator's proposal, not confirmed by the owner - the file's header says how to take it out). Bump
  the burner and you waft the smoke over yourself: free, five lines in turn. Bump the offering box: the
  shrine's ¥5 and blessings (`ShrineVisit.offer`), worded for a temple (palms together, no bell). Bump the
  fortune drawers: you shake a numbered stick out of the cylinder - it is the shrines' omikuji, decided by
  `ShrineVisit.fortune` with the same ¥100, odds and save field (`omikuji: {date, i}`), so there is ONE
  fortune a game day across every shrine and the temple; only the wording is the temple's. The charm counter
  sells nothing (the catalogue has no charm and none was invented): it, the sanctum, the drum, the bowl bell,
  the candles and the tied fortunes say a line. No overlay, no key, nothing of its own in the save; one answer
  per bump by the offering box's rule (`ShrineVisit.fresh` / `.held`). A toast is one line, so every line is
  96 characters or fewer.
- **Art**: `tools/generate_temple_art.py` (needs Pillow; `--preview out.png`) draws all 29 sprites
  (`temple-in-<piece>`) as shaded pixel art at the shrine kit's scale, in the GuttyKreum pack's colours only
  (the tool's closed list `PACK`; `settle()` moves any other pixel to its nearest, and `temple.test.js` checks
  every pixel against the sheets in `art-source/GuttyKreum`), outlined in the pack's temple navy `1f1f3b`. Its
  lamps and candle flames are the pack's dim gold `c6a663` with a small `f3d890` core, never lit yellow: their
  night glow is left to `Glows.js` (#326). Every scatter is seeded, so a re-run is byte-identical. It and the
  generator are in `check_generators.py`.
- **Doors and blog NPCs**: no dated position or district stand cell is on a door leaf or the step in front of
  it (`temple.test.js` holds it for every date). The `Senso-ji temple` LANDMARK stands its visitor one cell
  below the WEST end of the steps (26,17: Bailey on 1 November 2025), beside the way up, not on it. He
  wanders (two cells either way) but cannot close the doors: a wanderer never steps onto a transporter or a
  cell beside one (`NPCManager.atDoorway`), so the step under each leaf stays free, and wherever else he
  stands both leaves are still walked into from the street, stitched or not (`temple.test.js`).

### The Sendai pub (issue #217)

**What "the pub" is on the map.** One sprite, `sendai-pub_0_0` (5x5), downtown in `Sendai`: the building the
trip watched the baseball in (post 505), and the `the HUB pub` landmark. It was sealed. The door drawn in the
middle of its front row (the sprite's cell + (2,4); `Sendai` 28,20 as the town stands) carries a hidden
transporter into `PubSendai1` (HUD: `The Pub`, the Map footer `The Pub (in Sendai)`). You arrive just inside
the doorway and the mat behind you (two cells wide) puts you back on the pavement in front of the door.

**Why it did not wait for the town's rebuild**, though "Senso-ji only, for now" above says temples do. The
temple's door is a pair of tiles at fixed cells; this door, the distillery's and Canal City's are **found by
sprite** (`roomgen.sprite_doors`: the building's cell plus an offset from `roomgen.PUB_DOORS`), so nothing
about them is written down as a coordinate, in the generator or in its tests. What the #219 rebuild owes them:
if it moves the building, the town generator leaves it sealed (`roomgen.owned_door` keeps a door only where
the building still stands), and `generate_pub.py` then `config_to_tiled.py PubSendai1 Sendai` must be run
again: it finds the building where it now is and wires the door anew. Nothing else needs an edit.

- **`tools/generate_pub.py`** owns the interior and the door cell. The room is rebuilt from scratch (its NPCs
  kept) on the shared shell, `tools/interiors.py` (`Interior`: the void, the floor, the walls, the mat and its
  exits, the boundary, and the check that every open floor cell is reached from the door); in the host it
  removes the one collider on the door and puts the transporter on it, replaced in place (`roomgen.open_door`),
  and touches nothing else. `generate_sendai.py` is not edited. A re-run is a no-op, and from a sealed
  building it rebuilds the same world (`pub.test.js`).
- **Door keeping.** The room carries `pub: {host, doors}` and `'Pub'` is a row of `roomgen.OWNED_DOORS`
  (`PUB_DOORS`), so a re-run of `generate_sendai.py` keeps the door (`check_generators.py` proves it).
- **What is inside** (20x17; the floor is 18x10), a proper pub in dark wood, green and brass:
  - the back wall, three rows tall: the back bar (`wall-backbar`, 7 wide: mirrors, shelves of bottles,
    cupboards), green wallpaper over panelling with framed prints (`wall-panel`, `wall-print`), the big screen
    with the baseball on (`wall-tv`, 4 wide: the diamond, the fielders, the score 3-2) and the dartboard in
    its cabinet (`wall-darts`);
  - the bar (`bar`, 7x2, solid) under the back bar and flush to the west wall, so nobody gets onto the
    staff's side: three sets of taps, the till, glasses; stools along its front with a gap between each to
    order through;
  - four tables with a chair either side (`table`, `chair-w` / `-e`), two booths back to back on the east
    wall (`booth`, 2x3, solid throughout), the specials on a chalkboard by the west wall (`chalkboard`, 1x2:
    its head is walked behind), green glass lamps (`lamp-hang`, `Tops`) over the bar and every table.
- **Lantern light.** `interior` (never offered to the blog pipeline) and `lanternLight`: at night only, the
  room dims and its lamps, the back bar and the screen glow (`Glows.SPRITES`: `pub-in-lamp-hang`,
  `-wall-backbar`, and `-wall-tv`, which swells slowly).
- **Something to do.** Bump the bar and it sells the izakaya's list as `Shop.VENUES.taproom`, titled THE PUB
  (see `shop-and-economy.md`): no stamp, no fish bought. The screen, the dartboard and the chalkboard say a
  line each (`flavour` rules in `Interactions.js`; the screen's is post 505's own words). No new overlay, key
  or save field.
- **Art**: `tools/generate_pub_art.py` (needs Pillow; `--preview out.png`) draws the 21 sprites
  (`pub-in-<piece>`) at the palace kit's scale, in the house look (#334): GuttyKreum colours only, a navy
  outline, dark glass behind the bottles, the lamps unlit in the pack's dim gold `c6a663` (night light is
  `Glows.js`), held by `pub.test.js`. Its frame (`wall_side`, `wall_front`, `threshold`, `doorlight`, each
  taking a palette), its helpers, its colour constants (pack colours too) and `register()` are imported by
  `generate_distillery_art.py`, `generate_mall_art.py`, `generate_tower_deck_art.py`, `generate_wheel_art.py`
  and `generate_flinders_art.py`: after changing a value, rerun those and look at their rooms. It and the
  generator are in `check_generators.py`.
- **Doors and blog NPCs**: no dated position or district stand cell is on the door or the cell in front of
  it, and a wanderer never steps there (`NPCManager.atDoorway`). The `the HUB pub` LANDMARK stands its
  visitor on the pavement beside the door (the sprite's cell + (3,5): Julia on 29 October 2025).
- **Build order**: `generate_pub_art.py`, `generate_pub.py`, `config_to_tiled.py PubSendai1 Sendai`,
  `play.js lint PubSendai1 Sendai`. Tests: `tools/tests/pub.test.js` (the checks the three interiors share
  are `tools/tests/interiors.js`).

### The Nikka distillery's tasting bar (issue #217)

**What "the distillery" is on the map.** One sprite, `sendai-kiln_0_0` (5x6), in the south-west of `Sendai`:
the red brick kiln house, the `the Nikka distillery` landmark of the Sakunami day out. It was sealed. The door
under its WHISKY sign (the sprite's cell + (2,5); `Sendai` 5,33 as the town stands) carries a hidden
transporter into `DistillerySendai1` (HUD: `Distillery`, the Map footer `Distillery (in Sendai)`). You arrive
just inside the doorway and the mat behind you (two cells wide) puts you back in the lane in front of the door.
Like the pub's, the door is found by sprite (`roomgen.DISTILLERY_DOORS`) and did not wait for the #219
rebuild; what the rebuild owes it is the same (see "The Sendai pub"): if the kiln moves, run
`generate_distillery.py` then `config_to_tiled.py DistillerySendai1 Sendai`. If the tasting bar should later
sit behind another building of the distillery, that is one row in `DISTILLERY_DOORS`.

- **`tools/generate_distillery.py`** owns the interior and the door cell, exactly as `generate_pub.py` does
  the pub's (`interiors.Interior`, `roomgen.sprite_doors`, `roomgen.open_door`); `generate_sendai.py` is not
  edited. A re-run is a no-op, and from a sealed kiln it rebuilds the same world (`distillery.test.js`).
- **Door keeping.** The room carries `distillery: {host, doors}` and `'Distillery'` is a row of
  `roomgen.OWNED_DOORS` (`DISTILLERY_DOORS`), so a re-run of `generate_sendai.py` keeps the door.
- **What is inside** (20x15; the floor is 18x8), a small tasting bar in brick, oak, copper and stone flags:
  - the back wall, three rows tall: casks racked three high (`wall-casks`, 4 wide), brick under a beam
    (`wall-brick`), the kiln's two arched windows (`wall-window`), and the bottles behind the counter under
    the sign (`wall-shelf`, 5 wide);
  - **one copper pot still** (`still`, 3x4) against the back wall: the pot on its brick hearth, the swan
    neck with the rope Nikka ties round it, the lyne arm down to the condenser. Its two lower rows are solid;
    the neck and the arm are walked behind;
  - the tasting counter (`counter`, 5x2, solid) under the bottles and flush to the east wall, so nobody gets
    onto the staff's side: three flights of drams poured on it; two stools along its front with a place to
    stand either side of each;
  - casks stood on end by the side walls (`cask`), copper lamps (`lamp-hang`, `Tops`) over the counter,
    either side of the still and in the middle of the floor.
- **Lantern light.** `interior` and `lanternLight`: at night only, the room dims and its lamps glow, and the
  windows faintly (`Glows.SPRITES`: `distillery-in-lamp-hang`, `-wall-window`).
- **Something to do.** Bump the counter and it pours a Highball as `Shop.VENUES.tasting`, titled TASTING BAR
  (see `shop-and-economy.md`): no stamp, no fish bought. The still says a line, and so do the casks, racked or
  on the floor (`flavour` rules `pot-still` and `casks` in `Interactions.js`). No new overlay, key or save
  field.
- **Art**: `tools/generate_distillery_art.py` (needs Pillow; `--preview out.png`) draws the 17 sprites
  (`distillery-in-<piece>`); the frame is the pub art tool's, in the kiln's own brick. They are in the house
  look (#337): GuttyKreum colours only, a navy outline, dark glass in the windows, the lamps and the sign
  unlit in the pack's dim gold `c6a663` (night light is `Glows.js`), the casks, the still and the counter
  shaded from the upper left, held by `distillery.test.js`. It and the generator are in `check_generators.py`.
- **Doors and blog NPCs**: no dated position or district stand cell is on the door or the cell in front of
  it, and a wanderer never steps there. The `the Nikka distillery` LANDMARK stands its visitor in the lane
  beside the door (the sprite's cell + (3,6): Damian on 29 October 2025, Julia on the 30th).
- **Build order**: `generate_distillery_art.py`, `generate_distillery.py`,
  `config_to_tiled.py DistillerySendai1 Sendai`, `play.js lint DistillerySendai1 Sendai`. Tests:
  `tools/tests/distillery.test.js` (on `tools/tests/interiors.js`).

### CoCo Ichibanya in Osaka (issue #376)

**What it is on the map.** One sprite, `coco-ichibanya_0_0` (3x4), stamped sealed by `generate_osaka.py`
(`COCO`, top-left `(30, 6)`) in the station row east of the arch: its back replaces three cells of the row-6
fence (the fence closes on it at 29 and 33), its front stands on the grey brick's north edge. The door, the
middle of its bottom row (`(31, 9)`; the cell in front `(31, 10)`), carries a hidden transporter into
`CocoOsaka1` (HUD: `CoCo Ichi · Osaka`, its short form `CoCo Ichi`); the mat behind you, two cells wide, puts
you back in front of the door. The prefab is solid to its roof, as the 7-Eleven's: `building(3, 4)` would walk
behind two roof rows and open the fence onto the ballast.

- **`tools/generate_coco.py`** owns the interior and the door cell, on the distillery's pattern
  (`interiors.Interior`, `roomgen.sprite_doors`, `roomgen.open_door`); `generate_osaka.py` knows nothing of
  the door. The room carries `coco: {host, doors}` and `'Coco'` is a row of `roomgen.OWNED_DOORS`
  (`COCO_DOORS`), so a re-run of `generate_osaka.py` keeps the door. A re-run is a no-op, and from a sealed
  front it rebuilds the same world (`coco.test.js`). Moving it to another town is `HOST` there and the stamp.
- **What is inside** (20x15; the floor is 8x7, room cells `(6..13, 3..9)`): a two-row back wall with the menu
  board (`wall-menu`) and the kitchen pass (`wall-pass`: the pots, the rice cooker, plates up); the counter
  (`counter`, four lengths) the full width of the room under it, with a stool (`izakaya-stool`) on every cell
  in front, so it is only bumped from a stool; two tables for four (`table`) with a stool north and south of
  each cell. The frame (wall tops, thresholds) is the Izakaya's. Lit: no `lanternLight`.
- **Something to do.** Sit on a stool, bump the counter: `Shop.VENUES.curry`, COCO ICHIBANYA, three curries
  eaten there (#367's `eatIn`; see `shop-and-economy.md`). No stamp, no new overlay, key or save field.
- **Art**: `tools/generate_coco_art.py` (needs Pillow; `--sheet out.png`) draws the front and the seven
  `coco-in-*` pieces in the house look. It and the generator are in `check_generators.py`.
- **Build order**: `generate_coco_art.py`, `make_prefabs.py`, `generate_osaka.py`, `generate_coco.py`,
  `districts.py`, `config_to_tiled.py Osaka CocoOsaka1`, `play.js lint Osaka CocoOsaka1 KansaiCity`,
  `make_worldmap.py --pil`. Tests: `tools/tests/coco.test.js` (on `tools/tests/interiors.js`).

### MOS Burger in Osaka (issue #377)

**On the map.** One sprite, `mos-front_0_0` (3x4, prefab `mos-front`: the top row, the parapet and roof sign,
is walked behind), stamped by `generate_osaka.py` at (45,13), at the east end of Dotonbori's north bank beside
the wheel. Its glass door (the sprite's cell + (1,3): `Osaka` 46,16) leads into `MosOsaka1` (HUD: `MOS Burger`,
the Map footer `MOS Burger (in Osaka)`); you step in from the boardwalk (46,17), and the lamp that stood on
(46,18) is on (47,18). As the pub's, the door is found by sprite (`roomgen.MOS_DOORS`, a row of
`OWNED_DOORS`), so `generate_osaka.py` knows nothing of it; if the front moves, run `generate_mos.py`, then
`config_to_tiled.py MosOsaka1 Osaka`.

- **`tools/generate_mos.py`** builds the room on `interiors.Interior`: a 12x7 tiled floor, the counter (4x2,
  the staff's aisle behind it) in the north-west corner under three menu boards, five tables with a red chair
  either side, a plant. One of the staff, `Crew` in `mos-in-crew_0_0`, stands in the aisle tending the counter
  (#540; `depthRows: 1`, so they are drawn in front of the aisle the counter's picture paints); kept beside
  any blog visitor by `roomgen.with_staff`. No `lanternLight` (lit at any hour, as a konbini).
- **Ordering**: the counter and every table are `Shop.VENUES.mos` (`Interactions.js`); the chairs are seats
  (`Seats.js`, the dining-chair rows), so sit and press towards the table to order and eat there (#367's
  eat-in items). See `shop-and-economy.md`.
- **Art**: `tools/generate_mos_art.py`, in the house look: the front and the `mos-in-*` kit (15 sprites, the crew member one of them). The
  roof sign, the windows, the door and the menu boards glow at night (`glow` in `spriteMetadata`).
- **Build order**: `generate_mos_art.py`, `make_prefabs.py`, `generate_osaka.py`, `generate_mos.py`,
  `config_to_tiled.py MosOsaka1 Osaka`, `make_worldmap.py --pil`. Tests: `tools/tests/mos.test.js` (on
  `tools/tests/interiors.js`); the browser checks `mos` and `phone-landscape-mos`.

### Canal City's atrium (issue #217)

**What "Canal City" is on the map.** One sprite, `canal-city_0_0` (8x6), west of the avenue in `Fukuoka`: the
`Canal City` landmark of post 727. It was sealed. The two leaves of the door under its arch (the sprite's cell
+ (3,5) and + (4,5); `Fukuoka` 15,29 and 16,29 as the town stands) each carry a hidden transporter into
`MallFukuoka1` (HUD: `Canal City`, the Map footer `Canal City (in Fukuoka)`). The west leaf puts you on the
west half of the doorway and the east on the east, and the mat behind you puts you back on the plaza in front
of the leaf above it. Like the pub's, the doors are found by sprite (`roomgen.MALL_DOORS`) and did not wait
for the #219 rebuild; what the rebuild owes them is the same (see "The Sendai pub"): if the mall moves, run
`generate_mall.py` then `config_to_tiled.py MallFukuoka1 Fukuoka`. (The mall's top two rows are roof and are
walked behind, as they always were; only the two door cells opened.)

- **`tools/generate_mall.py`** owns the interior and the two door cells, exactly as `generate_pub.py` does
  the pub's (`interiors.Interior`, `roomgen.sprite_doors`, `roomgen.open_door`); `generate_fukuoka.py` is not
  edited. A re-run is a no-op, and from a sealed building it rebuilds the same world (`mall.test.js`).
- **Door keeping.** The room carries `mall: {host, doors}` and `'Mall'` is a row of `roomgen.OWNED_DOORS`
  (`MALL_DOORS`), so a re-run of `generate_fukuoka.py` keeps both doors.
- **What is inside** (28x23; the floor is 26x14), a bright atrium in cream stone and terracotta. It is not a
  mall to shop in: nothing is sold.
  - the back wall, **five** rows tall (the pub's and the distillery's are three): six piers (`wall-pier`,
    1x5) and between them five shopfronts (`front-fashion`, `-toys`, `-okonomiyaki`, `-cafe`, `-ramen`, 4x5:
    one function, the `FRONTS` table). The top two rows of every piece are two gallery levels: small lit
    fronts, a glass rail, a terracotta balcony that bows out over each shop. Every piece is an entry of
    `game.lookUp.sprites` (0: the wall stands on the floor; written by the art tool's `LOOK_UP`, issue #258),
    so on the north bank the camera looks up at it ("Looking up at landmarks" in `hud-input-touch.md`). A
    landscape phone shows 7.5 rows and its ordinary camera showed a row and a half of the wall to somebody
    standing against it; now all five rows are in view from against the wall (the top one partly behind the
    bar, which is as far as the view goes with two rows kept under the player), one row fewer for each row
    you step back, and the reach has faded out by the canal. That is 844x390; a phone under 400 px tall
    (667x375) has its controls over the canvas's bottom corners, the look-up keeps that strip under the
    player clear as well, and so it only narrows the deadzone there: one row more of the wall than before,
    the galleries still off the top. A desktop window only narrows its deadzone too, which keeps the wall's
    top clear of the bar;
  - **the canal** through the middle of the floor, three rows from wall to wall (`canal-n-a/-b`, `canal-a/-b`,
    `canal-s-a/-b`): teal water under a red coping, a brick quay wall and a cream kerb, in the colours and
    pixel rules of the street canal (`fukuoka-canal*` in `generate_fukuoka_town_art.py`, #358), whose sprites
    are still not registered or placed here. It is drawn art on the `Water`
    layer over the paving, **not** `pond-autotile`: there is no `pond` rule on it and nobody fishes indoors.
    Solid, except under the bridges;
  - **two footbridges** (`bridge`, 2x3, `Non-Collidables`, `depthBias: -200`: the `dazaifu-bridge` recipe,
    written by the art tool), the only ways across, either side of **the fountain** (`fountain`, 4x3, solid,
    standing in the canal; it carries its own water and quays, so no canal piece lies under it);
  - benches facing the water on both banks (the station's `station-bench` on the north bank with a promenade
    between it and the quay, `station-bench-back` along the south), `station-planter-a/-b` at the ends of the
    south row and either side of the door, palms in tubs (`palm`, 1x2). Each bench and planter is 2x2 with only
    its lower row in the way; none stands in a bridge's columns.
- **No lantern light.** `interior` but not `lanternLight`, and no `Glows` rows: an atrium is as bright at
  night as by day.
- **Something to do.** Bump the fountain or a shopfront for a line (`flavour` rules `mall-fountain`,
  `mall-fashion`, `mall-toys`, `mall-okonomiyaki`, `mall-cafe`, `mall-ramen` in `Interactions.js`); cross the
  bridges. The water itself says nothing. No venue, no stamp, no new overlay, key or save field.
- **Art**: `tools/generate_mall_art.py` (needs Pillow; `--preview out.png`) draws the 23 sprites
  (`mall-in-<piece>`) and marks the back wall's pieces for the camera (`LOOK_UP`); the frame is the pub art
  tool's, in cream and terracotta. The sprites are in the house look (#315): GuttyKreum colours only, a navy
  `172459` outline, dark glass in every window, lamps and lanterns unlit in `c6a663`, `pane`/`speck` from
  `generate_sendai_art.py` and `rgb`/`outline` from `house_look.py`, held by `mall.test.js`. It and the
  generator are in `check_generators.py`.
- **Doors and blog NPCs**: no dated position or district stand cell is on a door or the cell in front of one,
  and a wanderer never steps there. The `Canal City` LANDMARK stands its visitor on the plaza beside the doors
  (the sprite's cell + (2,6): Julia on 10 November 2025). Post 727 stays outside: moving it into the atrium
  would need the blog pipeline to place into an `interior` room, which it never does.
- **Build order**: `generate_mall_art.py`, `generate_mall.py`, `config_to_tiled.py MallFukuoka1 Fukuoka`,
  `play.js lint MallFukuoka1 Fukuoka`. Tests: `tools/tests/mall.test.js` (on `tools/tests/interiors.js`).
### Flinders Street's concourse (issue #246)

**What the station is on the map.** One sprite, `sfb-clocks-station_0_0` (12x7), west of the avenue in
`SanFranbourne`: Flinders Street Station seen from its corner (#483), yellow render and red brick, the copper
dome over the pediment, `FLINDERS ST` and the board of nine clocks over the open arch of its door, the striped
clock tower at the east end. The art keeps x 230..250, y 0..33 (half size) clear for the street lamp behind it,
and the nine dials' hands are the ones the board inside copies (`tools/tests/airports.test.js` pins both). It
was sealed. The two door cells
under the clocks (the sprite's cell + (5,6) and + (6,6); `SanFranbourne` 18,45 and 19,45 as the town stands)
each carry a hidden transporter into `FlindersSanFranbourne1` (HUD: `Flinders St`, the Map footer
`Flinders St (in San Franbourne, overseas)`). The west door puts you on the west half of the doorway and the
east on the east, and the mat behind you puts you back on the boardwalk in front of the door above it. The
rest of the building still bumps its line from the street. Like the pub's, the doors are found by sprite
(`roomgen.FLINDERS_DOORS`); if a rebuild of the town moves the station, run `generate_flinders.py` then
`config_to_tiled.py FlindersSanFranbourne1 SanFranbourne`.

- **`tools/generate_flinders.py`** owns the interior and the two door cells, exactly as `generate_mall.py`
  does Canal City's (`interiors.Interior`, `roomgen.sprite_doors`, `roomgen.open_door`);
  `generate_sanfranbourne.py` is not edited. A re-run is a no-op, and from a sealed building it rebuilds the
  same world (`flinders.test.js`).
- **Door keeping.** The room carries `flinders: {host, doors}` and `'Flinders'` is a row of
  `roomgen.OWNED_DOORS` (`FLINDERS_DOORS`), so a re-run of `generate_sanfranbourne.py` keeps both doors.
- **What is inside** (24x18; the floor is 20x11), a station nobody catches a train from. It is not in
  `config.stations`, on no departures board, and San Franbourne is still reached only by air.
  - the back wall, three rows tall, in the building's mustard and maroon: a bay (`wall-bay`, 3x3), an arched
    window (`wall-arch`, 4x3), the name board (`wall-name`, 6x3: `FLINDERS ST`), a window, a bay;
  - **the track** under it, two rows of the station kit's rails over ballast (`station-track-n/-s`,
    `station-ballast`), solid from end to end and empty: no train is parked, and none passes;
  - **the platform**: the kit's yellow edge row, then two rows with two benches facing the track
    (`station-bench-back`);
  - **the gate line**, the last row of the platform's floor and the only way onto it: two banks of two
    ticket gates (`station-gate`, walked through, between `station-gate-end-w/-e`) either side of **the
    clocks** (`clocks`, 4x3: the nine dials from over the door outside, on two posts; only its foot row is in
    the way, and from the platform you walk behind its head), a cell of tube railing outside each bank, the
    **ticket machines** (`tickets`, 3x2) against the west wall and the **departures board** (`board`, 3x2)
    against the east one;
  - the concourse: terrazzo (`floor-a/-b`), two `station-pillar`s, two `station-bench`es,
    `station-planter-a/-b` either side of the doorway and the daylight through it (`doorlight`).
- **No lantern light.** `interior` but not `lanternLight`, and no `Glows` rows: a concourse is as bright at
  night as by day.
- **Something to do.** Bump the clocks from either side: they are a `clock` (`Interactions.js`), so Time Travel
  opens, as at every clock. Bump the board or the machines for a line (`flavour` rules `replacement-buses`,
  `ticket-machine`). Go through a gate and along the platform. No venue, no stamp, no new overlay, key or
  save field.
- **Looking up.** The room (18 rows) is taller than a phone's view (7.5 rows on a landscape phone), so
  `back_wall(view=True)` cannot hold it whole (`RoomManager.heldRows`), and from the platform the ordinary
  camera showed the track and not the wall. The wall's three pieces are in `game.lookUp.sprites` with `2`
  (the track's rows), written by the art tool as the pagoda's roof is: on the platform the camera sits as
  high as it goes with two rows kept under you, and the name board and the windows are in view. From the
  second concourse row south of the gates it is the ordinary camera.
- **Art**: `tools/generate_flinders_art.py` (needs Pillow; `--preview out.png`) draws the 14 sprites
  (`flinders-in-<piece>`) and their frame itself, in the house look (#309): GuttyKreum colours only, the
  pack's navy outline, dark glass with a slanted glare, unlit lamps in its dim gold; it imports only
  plumbing from `generate_pub_art.py`. The track, the gates, the railing, the benches, the pillars and
  the planters are the station kit's (`tools/generate_station_art.py`). It and the generator are in `check_generators.py`.
- **Doors and blog NPCs**: no dated position or district stand cell is on a door or the cell in front of one,
  and a wanderer never steps there. The blog stands nobody at the station, and never places into an
  `interior` room.
- **Build order**: `generate_flinders_art.py`, `generate_flinders.py`,
  `config_to_tiled.py FlindersSanFranbourne1 SanFranbourne`, `play.js lint FlindersSanFranbourne1 SanFranbourne`.
  Tests: `tools/tests/flinders.test.js` (on `tools/tests/interiors.js`).

### Fukuoka Tower's deck (issue #242)

**What the tower is on the map.** One sprite, `fukuoka-tower_0_0` (4x12), on its plaza by the beach in
`Fukuoka`: the `Fukuoka Tower` landmark. The entrance occupies one tile at sprite offset (2,11), currently
(12,18) in Fukuoka. Its hidden transporter leads to `DeckFukuoka1` (HUD: `Tower Deck`), the observation deck
123 m up. Stepping onto the sill inside returns you to the plaza directly in front of the entrance.
`roomgen.DECK_DOORS` locates the entrance by sprite. If the tower moves, run `generate_tower_deck.py`
then `config_to_tiled.py DeckFukuoka1 Fukuoka`.

- **The door is a lift.** A transporter into a room that carries the `deck` marker, or out of one, is a lift:
  `RoomManager.liftFor(config.rooms, from, to)` answers `'up'`, `'down'` or `null`, and
  `RoomManager.checkTransporter` hands such a door to `ViewRide.lift(dir, transporter)` instead of fading the
  room. Nothing names the tower: another deck needs only the marker, and names its ride with `deck.ride` (a
  row of `ViewRide.RIDES`, `ViewRide.liftRide`; none is Fukuoka's, `RIDES.lift`). `liftFor` also answers for a tower's
  office lift (`RoomManager.floorOf`: a lobby is floor 1, an office floor says its own), but only a lift
  to or from a deck has a view (`RoomManager.liftView`): a tower's lift is handed to `Career.board`, which
  asks which floor (#452), and the floor picked fades like any door.
- **The ride** (`src/ViewRide.js`, 4.5 s): the screen fades, the room is swapped under a black curtain, and the
  picture plays - the inside of the glass lift (`view-lift`, 640x640, with a hole for its window), the player
  seen from behind, and outside the town dropping away as the counter on the lift's panel climbs to `123 m`
  (`ViewRide.height` eases away from the ground and into the top; `metres`). The way down is the same ride
  backwards, the counter falling to 0. The view is two tall pictures behind the window, `view-fukuoka-far`
  (the bay, the islands and the day sky; opaque) and `view-fukuoka-near` (the plaza, the beach, Marizon and the
  town; transparent above its skyline), each bottom-aligned in the window on the ground and top-aligned at the
  top (`ViewRide.pan`): `far` is the shorter, so it moves less. The tower's own beams pass the glass on the
  way (`ViewRide.beams`: none in the window at either end).
- **The hour is the game's.** Both pictures are tinted with what the street outside is multiplied by
  (`ViewRide.tint(period)`, from `DayNight.GRADES`), and when that grade has lights `view-fukuoka-lights` (the
  lit pixels of `near` and nothing else) is drawn over them untinted. So the ride by night is the same art.
- **Skipping and input.** Input is locked for the ride like a flight (`InputHandler` hands every frame to
  `ViewRide.handleInput` while `riding`; `roomManager.isTransitioning` holds the player). SPACE / ENTER / ESC
  (A / B on touch) or a tap anywhere ends it from `ViewRide.SKIP_AFTER` (0.7 s) after the picture comes up
  (`ViewRide.canSkip`): a key still held from the walk in is not a skip. The keys are read through the
  handler's keydown latch (`InputHandler.pressed`), as the flight's are, so a tap that is down and up again
  inside one frame skips too (#253). The hint under the picture is worded by
  `Hints.text` (`SPACE: skip the ride` / the tap wording). No new key, overlay or save field.
- **On a phone** the picture is magnified as the world is, but never larger than the view less the room the
  hint needs under it (`ViewRide.layout`, `hintRoom`: `UIScale` draws the hint as large on the screen as on a
  desktop and keeps its margin, so on a phone it needs more canvas px). A portrait phone's view is narrower
  than the frame: the window and the counter's panel keep to the frame's middle `ViewRide.SAFE_W` (560) columns,
  which is `Viewport.MIN_VISIBLE`. The counter is part of the picture (it is sized with it and stays on its
  panel); the picture is a cover the size of the view to `UIScale`, drawn 1:1 like the plane's cabin.
- **`tools/generate_tower_deck.py`** owns the room and its plaza entrance, exactly as `generate_mall.py` does
  the mall's (`interiors.Interior`, `roomgen.sprite_doors`, `roomgen.open_door`); `generate_fukuoka.py` is not
  edited. A re-run is a no-op, and from a sealed tower it rebuilds the same world (`views.test.js`).
- **Door keeping.** The room carries `deck: {host, doors}` and `'Deck'` is a row of `roomgen.OWNED_DOORS`
  (`DECK_DOORS`), so a re-run of `generate_fukuoka.py` keeps the entrance open.
- **What is inside** (20x15; the floor is 18x6), one long room in dark carpet and steel:
  - the back wall, five rows tall, is glass from the floor up: six panes (`window-1..6`, 3x5) of one view north
    over Hakata Bay - the same canvases the lift shows, as they stand at the top - inside the room's boundary
    (`view=True`), so a phone's camera shows all of it;
  - three coin binoculars (`binoculars`, 1x2) and the lovers' fence of padlocks (`locks`, 2x2) along the glass,
    a brass map of the bay on a plinth (`compass`, 2x1), the sign by the lift (`lift-sign`, 1x2);
  - two benches facing the glass (`bench`, 2x1). They are seats (`Seats.RULES`, see Sitting on furniture in
    `architecture.md`): walk into one and you sit with your back to the room, its front drawn over your legs;
  - four pendant lamps over the floor (`downlight`, 1x2 on `Tops`);
  - the lift in the front wall, with both jambs on a single sill tile (`lift-sill`) and cabin light on the
    carpet directly ahead (`doorlight-single`).
- **Daylight.** `interior` (never offered to the blog pipeline) and `daylight`: the room's light is the sky's,
  so `DayNight.gradeFor` grades it by the hour exactly as it does the street (a `lanternLight` room dims only
  at night; every other interior is never graded). At dusk and at night the lamps glow and so do the lights of
  the town in the panes (`Glows.SPRITES` rows for `deck-in-downlight` and `deck-in-window-1..6`, placed where
  `view-fukuoka-lights` has its lights). What you rode up to is what you step out to.
- **Something to do.** Bump a pane, the binoculars, the brass map, the padlocks or the sign for a line
  (`flavour` rules `deck-window`, `binoculars`, `compass`, `padlocks`, `lift-sign` in `Interactions.js`); sit
  on a bench and look out. Nothing is sold (`shopEnabled: false`); no venue, no stamp.
- **Art**: `tools/generate_tower_deck_art.py` (needs Pillow; `--preview out.png`) draws the 19 sprites
  (`deck-in-<piece>`, registered as tiles) and the four pictures of the ride (`view-lift`, `view-fukuoka-near`,
  `-far`, `-lights`: whole images in `spriteMetadata`, no tile name). The view is drawn once, as three canvases
  as wide as the deck's wall; the panes and the ride's pictures are cut from them. The frame is the pub art
  tool's. It and the generator are in `check_generators.py`. The art is in the house look (#321): every pixel
  is a GuttyKreum sheet colour (`views.test.js` checks the sprites and ride pictures), roofs show from above, glass is dark with
  a slanted glare, and a helper makes a colour it was not given only through `tint()`/`settle()`, which move it
  to the nearest colour of a closed sheet list. The `rnd` calls are the view's layout: a redraw keeps their
  number and order (and the lengths of what `rnd.choice` picks from), or the lit windows of `view-fukuoka-lights`
  and the pane glows in `Glows.js` move.
- **Without a browser**: `WorldModel.step()` reports the door as `transported: { from, to, lift: 'up' | 'down' }`
  and `play.js` prints `(the lift goes up)`; the ride itself is not modelled. A tower's lift is not a
  transport there: `step()` reports `lift`, its floors (#452; `play.js floor <n>` takes it).
- **Doors and blog NPCs**: the `Fukuoka Tower` LANDMARK stands its visitor on the plaza, not on a door or the
  cell in front of one (`views.test.js` holds every dated position and stand cell off them), and nobody is
  placed on the deck: the pipeline never places into an `interior` room.
- **Build order**: `generate_tower_deck_art.py`, `generate_tower_deck.py`,
  `config_to_tiled.py DeckFukuoka1 Fukuoka`, `play.js lint DeckFukuoka1 Fukuoka`. Tests:
  `tools/tests/views.test.js` (on `tools/tests/interiors.js`); the browser regression rides it (`tower-lift`,
  `tower-lift-skip`, `tower-deck-night`, `phone-landscape-lift`, `phone-portrait-lift`).

### A turn on the Dotonbori wheel (issue #242)

**What it is on the map.** The wheel is one sprite, `dotonbori-wheel_0_0` (12x12, `generate_osaka.py` `WHEEL`):
two legs and a ring, nothing drawn or solid between the legs (issue #241), so you walk under it. One 2x2 prop,
`wheel-boarding_0_0`, stands at its foot: a gondola down at the ground under the three that hang on the wheel's
west side, outside the legs (`BOARDING = (WHEEL[0], WHEEL[1] + 10)`; `Osaka` 33..34, 17..18 as the town
stands), its door swung open, on a step. It is placed from `WHEEL`, so it moves with the wheel. It is solid; the
gap between the legs and the walk under the wheel are as they were, and so is the canal-bank cell under the
wheel where the blog pipeline stands the wheel's visitors.

- **Bumping it is the ride.** `Interactions.RULES` has one row for it, kind `wheel`, group `ride` (on the
  gondola, not on the wheel, whose footprint is 12x12). `GameScene.checkNPCInteraction` asks
  `ViewRide.check(x, y)` after the flights board; a fresh bump runs `ViewRide.wheel()`. One ride per bump: a key
  held against the gondola boards once, and when you step off with it still down it is still that bump. Let go
  and press again for another turn. The bump is kept by what is held, asked every frame
  (`ViewRide.hold(heading)`, `ViewRide.held`), and not by the clock as the offering box's is
  (`ShrineVisit.carried`, 250 ms): a long frame as the ride's pictures are cleared must not be a second
  14 s turn. Free; no save field.
- **The ride** (`ViewRide.RIDES.wheel`, 14 s) is the lift's sequence with no room behind the curtain: the
  screen fades, the picture plays, the screen comes back and you are on the cell you boarded from, facing the
  gondola. The picture is the inside of a gondola (`view-gondola`, 640x640, a wide window 512x320, a grab rail
  across it, two seats) with the player seen from behind, and through the glass Dotonbori: the billboards and
  the canal with its bridges and a boat at the foot, the rooftops as you climb, and at the top the sky over the
  whole town with Tsutenkaku on the skyline. A ride with `turn` goes up, over and down again
  (`ViewRide.height`: `(1 - cos 2πt) / 2`, 0 at both ends and 1 half-way, slow at the bottom and over the top
  as a wheel is), and the view slides sideways as the wheel carries you across (`ViewRide.drift`: `drift` px
  out on the way up, back through the middle at the top, out the other way coming down; `far` by a third,
  `ViewRide.FAR_DRIFT`). The layers are `drift` px wider than the window on each side. A gondola has no
  counter and no beams go by: those are the lift's (a ride with `top` and `panel`).
- **The hour, the skip, the phone** are the lift's (see "Fukuoka Tower's deck"): the same tint and lights
  layer (`view-dotonbori-far`, `-near`, `-lights`: the neon is the lights), SPACE / ENTER / ESC or a tap from
  0.7 s, the picture sized by `ViewRide.layout` with the window inside the frame's middle `SAFE_W` columns.
- **Art**: `tools/generate_wheel_art.py` (needs Pillow; `--preview out.png`; in `check_generators.py`) draws
  the prop - cropped from `assets/sprites/dotonbori-wheel_0_0.png`, so it is the wheel's own gondola in the
  wheel's own colours - and the four pictures, with the sky, water, buildings and lamps of
  `generate_tower_deck_art.py`. Tsutenkaku is drawn in `near`, not `far`, so that its lights come on at night.
  The four pictures are sheet colours throughout (#321 for those helpers, #433 for the tool's own drawing;
  `views.test.js`): named sheet hexes, `tint()` for anything worked out, ladders joined by a dithered row for
  distance, and rectangles, lines and points for shapes. The boards are painted in six paint and tube tones
  and lit in the same ones. A redraw keeps the `rnd` calls and everything drawn on the lights picture where
  they are (the test holds the lit pixels by a hash of its alpha). The boarding gondola keeps
  the wheel's 4 px grid, not the house look's 2 px one, because it hangs under three more of the pack's own; the
  shade under it (`2a3151` at alpha 90) and the lamp inside (`f3d890`) are sheet colours (#300).
- **Without a browser**: a step into the gondola is a bump whose `interaction` is `{ kind: 'wheel', group:
  'ride' }`; `world.describe` and `play.js` say `rides the wheel: one turn, the view over Dotonbori, and back on
  this cell`. On the map it is drawn `*`. The ride itself is not modelled.
- **Build order**: `generate_wheel_art.py`, `generate_osaka.py`, `config_to_tiled.py Osaka`,
  `make_worldmap.py`, `play.js lint Osaka`. Tests: `tools/tests/views.test.js` (the gondola's cells and the
  cells it is bumped from, free and reachable on every surveyed date; the turn, the drift, one ride per bump;
  the pictures) and `roads-waterways.test.js` (the wheel's solid cells: its legs and the gondola); the browser
  regression rides it (`wheel-ride`).

### Tsutenkaku's lobby and deck (issue #519)

**The door.** Tsutenkaku (`osaka-tsutenkaku_0_0`, 8x13, `generate_osaka.py` `TOWER`, `Osaka` 21,29 as the town
stands) had no door: its archway was see-through and only paving showed behind it. The archway's back row,
`+(3,11)` and `+(4,11)` (`Osaka` 24,40 and 25,40), is now the two leaves of a door, entered from the cells
under the arch (24,41) and (25,41). `generate_osaka.py` lays `tsutenkaku-entrance_0_0` (2x2, flat, on
`Over Floor`) at `TOWER` + (3,10): the lift hall's front, a red fascia with a gold arrow up over two open glass
leaves and a lit floor, which shows through the arch; the stamp seals the door cells, as it seals every front.

- **The lobby** is a shop room (`roomgen.SHOP_DOORS` row, `FRONTS` row `interior='tsutenkaku'`,
  `SHOP_TYPES` `('Tsutenkaku', 'tower', None)`), built by `generate_houses.py --shops Osaka` with its own
  builder, `build_tower_lobby` (`SHOP_BUILDERS['tsutenkaku']`, layout `TOWER_LOBBY`): an 8x5 floor of the tower
  lobby's marble under its panelling, two palms either end, queue rope either side, the sign by the lift
  (`tsutenkaku-in-sign`, bump it) and the lift up on the back wall. Its key is by door cell, `ShopOsaka_24_40`
  (HUD: `Tsutenkaku · Osaka`); nothing is sold (`shopEnabled: false`, no `shopMenu`), and it is not a tower
  lobby of the job's kind (no `lobby-lift`, desk or directory, no career interaction). Both leaves open, each
  with its own mat: `apply()` hands a front with a pair of doors a cell in front of each leaf and wires door
  `i` to arrival cell `i`, and the marker carries `doors` beside `door` so `roomgen.owned_door` keeps both
  through a rebuild of Osaka. Every other shop has one door and its room and marker are as they were.
- **The lift** is `tsutenkaku-in-lift_0_0` (2x2, `generate_house_art.py`: `lobby_lift`'s wall with its doors
  standing open in a gold surround, the lit cabin between them, the indicator pointing up). The lobby builder
  stamps it sealed, and its two lower cells are inside the room's outline. It is a `roomgen.DECK_DOORS` row
  (`[(0, 1), (1, 1)]`), so `generate_tower_deck.py` finds it by sprite and opens it into the deck, and
  `roomgen.keep_house_doors` puts it back whenever `generate_houses.py` rebuilds the lobby, exactly as a town
  keeps Fukuoka Tower's doors: the first deck door that stands in a shop room rather than on a street.
- **The deck**, `DeckOsaka1` (HUD: `Golden Deck`), is built by `generate_tower_deck.py`, now a table of two
  towers (`TOWERS`: the lift's sprite -> the deck's name and builder; a deck whose lift is gone is removed). It
  is Fukuoka's kit on a 9x5 floor: three panes of the view north over Osaka (`tsutenkaku-in-window-1..3`, 3x5,
  `view=True`) on the back wall, Billiken on his plinth in the middle of the floor (`tsutenkaku-in-billiken`,
  1x2), two benches (seats), two pendant lamps, the sign by the lift, and the lift's sill in the front wall. Its
  marker is `deck: {host: 'ShopOsaka_24_40', doors, ride: 'tsutenkaku'}`, `daylight` as Fukuoka's.
- **The ride** is the lift's (see "Fukuoka Tower's deck") in the same cabin, over Osaka: the deck names it with
  `deck.ride`, and `ViewRide.liftRide(deck)` returns that row of `ViewRide.RIDES` when it has a `top`, else
  `RIDES.lift`. `RIDES.tsutenkaku` is the lift's frame, window and panel with `view: 'view-tsutenkaku'` and
  `top: 87` (the fifth-floor deck of the 103 m tower): the counter ends at `87 m`.
- **Something to do.** Bump the glass, Billiken or the sign for a line (`flavour` rules `osaka-view`,
  `billiken`, `tower-sign` in `Interactions.js`); sit on a bench. At night the panes glow where
  `view-tsutenkaku-lights` is lit, and the entrance under the arch glows too (`Glows.js`).
- **Art**: `tools/generate_tsutenkaku_deck_art.py` (needs Pillow; `--preview out.png`; in `check_generators.py`)
  draws the view north from the tower as three canvases 288 px wide as drawn (`view-tsutenkaku-far`, the
  wheel's far layer turned round; `-near`, Shinsekai at your feet, the gate and the avenue, roofs up the
  street's axis, the canal and its bridge, the ferris wheel on the skyline; `-lights`), the three panes cut
  from them as the lift shows them at the top, Billiken, the sign (`lift_sign` under its own key) and the
  entrance. Same rules as the wheel's tool: sheet colours only, rectangles, level and upright lines and points.
- **Build order**: `generate_house_art.py`, `generate_tsutenkaku_deck_art.py`, `generate_osaka.py`,
  `generate_houses.py --shops Osaka`, then `generate_tower_deck.py` (always after it: a lobby rebuilt under a
  new key leaves the deck's way down stale until then; `play.js check` reports it), `config_to_tiled.py Osaka
  ShopOsaka_24_40 DeckOsaka1`, `make_worldmap.py --pil`. Tests: `views.test.js` (the Tsutenkaku block),
  `osaka.test.js`, `shopfronts.test.js`.

### Tokyo Tower's Foot Town and Main Deck (issue #500)

The third tower opened by Tsutenkaku's mechanism, with nothing new in it.

**The door.** Tokyo Tower (`tokyo-tower_0_0`, 8x15, Park (8,17), see "Tokyo Tower's site") opens in the two
middle cells of its waist, `+(3,12)` and `+(4,12)`: Park (11,29) and (12,29), entered from (11,30) and (12,30)
under it. The tower's picture is the team's line drawing and its prefab is untouched; the door is drawn by a
sprite of its own, `tokyo-tower-entrance_0_0` (2x1, opaque: a red canopy with a row of bulbs over two open glass
leaves and the lit hall), on Park's `Collidables` at (11,29). It is not on `Over Floor` as Tsutenkaku's is,
because these cells are behind the tower's opaque lattice: it sorts by its own feet, row 30 (300), plus its
`depthBias` of 25, over the tower, which sorts at its feet two rows lower (320). Stepping into the door, the
player is behind the tower for an instant and `Occlusion` starts to fade it as the room fades out, the game's
rule for tall art. The Jogger (a `local` wanderer, #467), whose home was (12,30) under the east leaf, runs from
(18,35) on the south walk.

- **Foot Town** is a shop room (`roomgen.SHOP_DOORS` row, `FRONTS` row `interior='tokyo-tower'`, `SHOP_TYPES`
  `('Tokyo Tower', 'souvenirs', None)`), built by `generate_houses.py --shops Park` with
  `build_tower_lobby` (`SHOP_BUILDERS['tokyo-tower']`), which now takes its layout from a table,
  `TOWER_LOBBIES` (the tower's family -> `TOWER_LOBBY` for Tsutenkaku, `FOOT_TOWN` for Tokyo Tower; the floor is
  as big as the layout, centred). `FOOT_TOWN` is a 10x5 floor of the lobby's marble: the lift in the middle of
  the back wall, a wall of tower souvenirs either side of it (`tokyo-tower-in-wall-gifts`, 2x2, bump them),
  the sign by the lift (`tokyo-tower-in-sign`), a gift counter (`omiyage-in-counter`, already a `venue` till),
  queue rope and four palms; the street door's two leaves are the lift's columns. Its key is `ShopPark_11_29`
  (HUD: `Tokyo Tower · Shiba Park`). A layout that `sells` gets the front's list as its `shopMenu`: the counter
  sells the `souvenirs` list (`Shop.VENUES`); `shopEnabled: false`. No clerk: `shop_clerk` is the 7x5 shop
  floor's.
- **The lift** is `tokyo-tower-in-lift_0_0` (`generate_house_art.py`: `tower_lift(RD)`, Tsutenkaku's lift with
  its surround in red, `tower_lift(GD)` drawing Tsutenkaku's as before), a third `roomgen.DECK_DOORS` row.
- **The deck**, `DeckPark1` (HUD: `Main Deck`), is built by `generate_tower_deck.py`: its two small decks are one
  builder, `build_small`, with what differs in a row of `SMALL` (the deck's own pieces' prefix, its ride, what
  stands and lies on the floor, the lamps). The Main Deck is the Golden Deck's 9x5 floor with three panes of the
  view north over the palace and Shinjuku (`tokyo-tower-in-window-1..3`), the window in the floor
  (`tokyo-tower-in-skywalk`, 2x1 at floor (1,1), solid), the deck's small shrine, Tower Daijingu
  (`tokyo-tower-in-shrine`, 1x2, foot at (7,1)), two benches, two lamps over (3,2) and (5,2), the sign and the
  lift. Marker `deck: {host: 'ShopPark_11_29', doors, ride: 'tokyo-tower'}`, `daylight`.
- **The ride**: `ViewRide.RIDES['tokyo-tower']`, the lift's frame, window and panel with
  `view: 'view-tokyo-tower'` and `top: 150` (the Main Deck of the 333 m tower): the counter ends at `150 m`.
- **Five lines** (`Interactions.js`, `flavour`): `tokyo-tower-sign`, `tower-gifts`, `tokyo-view`, `skywalk`,
  `tower-shrine`. At night the panes glow where `view-tokyo-tower-lights` is lit, and the entrance too
  (`Glows.js`).
- **Art**: `tools/generate_tokyo_tower_deck_art.py` (needs Pillow; `--preview out.png`; in
  `check_generators.py`), under the Tsutenkaku tool's rules: `view-tokyo-tower-far` (sky, the hills, Mount Fuji
  left of the axis, the plain), `-near` (Shiba Park at your feet and the tower's own legs, the avenue, roofs up
  the axis, the Imperial Palace across its moat with Tokyo Station to its right, Shinjuku's towers and the
  Skytree on the skyline; the palace is drawn higher than distance would put it so the panes take it in),
  `-lights`; the panes, the sign, the shrine, the skywalk window and the entrance (registered with its
  `depthBias`).
- **Park is a ported map**: the Jogger's move and the entrance tile were one scripted edit of `config.json`, then
  the build: `generate_house_art.py`, `generate_tokyo_tower_deck_art.py`, `generate_houses.py --shops Park`,
  `generate_tower_deck.py` (always after it), `config_to_tiled.py Park ShopPark_11_29 DeckPark1`,
  `make_worldmap.py --pil`. `stamp_prefab.py` would refuse to re-stamp the tower over its doors: shut them first
  if it ever moves. Tests: `views.test.js` (the Tokyo Tower block), `tokyo-tower.test.js`,
  `park-marunouchi.test.js` (the two doors come after the seams in Park's transporters), `shopfronts.test.js`,
  `house-art.test.js`.

### Pagodas (issue #214)

**What a pagoda is on the map, and the count.** A pagoda is its base sprite on the `Collidables` layer:
`pagoda-floor` (the foot of the five-roofed one) or `red-pagoda-small-base` (a small red one, the `pagoda-small`
prefab). There are five, and three can be walked into:

| Town | What stands there | Door cells -> where you come back out | Interior |
|---|---|---|---|
| `Market` (Asakusa) | the five-roofed pagoda west of Senso-ji (`pagoda-floor` at 10,10) | 11,12 -> 11,13 | `PagodaMarket_11_12`, "Pagoda · Asakusa", five storeys |
| `Park` | three small red pagodas in one column (34,7 / 34,11 / 34,15), drawn overlapping so they read as one tall tower | the two behind (doors 34,9+35,9 and 34,13+35,13) have the next one's roof across their doors: sealed, and they keep the numbers 1 and 2 in door order. The front one: 34,17 and 35,17 -> 34,18 | `PagodaPark_34_17`, "Pagoda · Shiba Park", five storeys |
| `Fukuoka` | the small red pagoda of old Hakata (57,29) | 57,31 and 58,31 -> 57,32 | `PagodaFukuoka_57_31`, "Pagoda · Fukuoka", three storeys |

The two `pagoda-floor` in `Tokyo` are not pagodas: they are the palace's end towers, laid flat on `Over Floor`,
and their doors are the audience hall's (see above). Fukuoka's pagoda is due to be replaced when that town is
rebuilt (#219): the door then goes with it (`keep_house_doors` keeps a door only on the sprite it was wired to)
and a `generate_pagodas.py` run deletes the room; whoever rebuilds runs it again.

- **One room per pagoda, holding every floor** (`W = 21`; `H = 7 + 8 * storeys`, so 21x47 or 21x31): the tower
  cut open and seen from the front. The storeys stand one above the other up the screen, the ground floor at the
  bottom, each narrower than the one below (`FLOORS`: 9, 9, 7, 7, 5 cells, or 9, 7, 5), the roofs' skirts
  flaring into the dark outside every floor and the top roof with its spire over the last. There is no door
  between storeys: you walk up each stair yourself and the camera climbs the tower with you. One room rather
  than one a floor, which would cost a fade per floor, ten more maps, and floor numbers a phone's bar has no
  room for.
- **A storey** is eight rows, `top(k) = 6 + 8 * (storeys - 1 - k)` for storey `k` (0 is the ground floor): two
  rows of back wall, five of boards, then the floor's cut edge (the stone base and the threshold on the ground
  floor). On it:
  - the heart pillar (`pillar`, 1x3, solid at its foot only: you walk behind it) in the middle of every floor;
    on the ground floor it rises out of a dais with four small Buddhas round it (`shumidan`, 3x3, its bottom
    row solid), the offering box (`saisen`) in front and a candle stand (`shokudai`) either side;
  - a steep stair (`stair`, 1x3, flat) on the back wall, on alternate sides (`stair_x`: column 12 from an even
    storey, 8 from an odd one), up through the floor above and out of a hatch in its boards (`hatch`), so on
    every floor you walk round the pillar to the next one;
  - on a middle storey, on the wall away from the stair, sutra chests (`kyozo`) or a wall of tiny gilt Buddhas
    (`senbutsu`) - which, in which order, comes from the pagoda's seed, so two towers are not the same; on the
    top storey a slatted window (`window`); one iron lantern (`toro-hang`, `Tops`) hung on every storey, never
    over a stair or a hatch.
- **Depth and movement.** The walls, the edges, the eaves, the roof and the stair are flat (`Floor` /
  `Over Floor`) with no colliders, so nothing is drawn over you on a stair. What holds you in is the room's
  `boundary`: the outline of the floors, the stairs and the mat. The room is built on the shared shell
  (`interiors.Interior`, "Interior building blocks" in `generators-and-checks.md`): the shell's floor is the
  ground floor's boards, the storeys above it and the stairs are added to its `walk`, and `Interior.room` draws
  the boundary round all of it. The colliders are the pillars' feet, the dais, the box, the candles and the
  fittings on the walls. Before anything is saved the shell fails on a floor, stair or hatch cell that cannot
  be reached from the mat, and the generator on anything with a line that cannot be bumped.
- **The roof and the look-up.** The top roof and the spire are ONE sprite (`pagoda-in-roof`, 9x6) and it is an
  entry of `game.lookUp.sprites` (2: the two rows of back wall under it; registered by the art tool, see
  "Looking up at landmarks" in `hud-input-touch.md`). The ordinary camera trails you by five rows, which on the
  top storey would cut the spire off; with the entry the camera looks up from the top storey's floor, stops
  against the room's top edge and shows the whole spire under the HUD bar, and is the ordinary camera again by
  the storey below. One sprite as wide as the roof, so the view does not slide sideways as you cross the floor.
  On a phone the view is too short to hold you and the spire at once: it shows as much of the roof as fits.
- **`tools/generate_pagodas.py [Host ...] [--dry-run]`** owns the rooms and their doors, in the shrine
  generator's pattern: `rooms.Pagoda<Host>_<x>_<y>` (its first door cell, #487) is rebuilt from scratch (the
  number in its name counts the town's pagodas by door, sealed ones too), each open door cell of the host loses its collider and carries a hidden transporter,
  replaced in place, and both doors of a pair arrive on the same cell inside; the mat puts you back in front of
  the first door. Finding pagodas and the stay-sealed rules are the houses' (`generate_houses.find_houses` with
  a kind of its own: front cell solid or unreachable, somebody standing there on any date, a blog stand cell).
  With no host it rebuilds the pagodas of the towns that have a `pagoda` marker, which is what
  `check_generators.py` runs; **to open a new town's pagodas name it** (`python3 tools/generate_pagodas.py
  Sendai`, after `--dry-run`), then `config_to_tiled.py` and `play.js lint` for the rooms it prints. Storeys
  come from the base sprite (`STOREYS`: 5 for `pagoda-floor`, 3 for the small red one); `TALLER` is the one
  exception, the Park's front pagoda, which stands for a tower of three.
- **Door keeping.** The room carries `pagoda: {host, door, doors, storeys}` and `'Pagoda'` is a row of
  `roomgen.OWNED_DOORS` (`PAGODA_DOORS`), so a rebuild of the town keeps the door (`pagodas.test.js` rebuilds
  Fukuoka on a scratch copy).
- **Lantern light.** `interior` (never offered to the blog pipeline) and `lanternLight`: at night the room dims
  and the lanterns and the candles glow, each a row of `Glows.SPRITES` (`pagoda-in-toro-hang`, `-shokudai`).
- **Something to do**: rules of `Interactions.js` only, no file, key or save field of its own. The offering box
  is the temple's rule (`/^(temple|pagoda|zuihoden|daibutsuden)-in-saisen/`, `TempleVisit`): the shrine's ¥5 and blessings, palms
  together. The pillar, the four Buddhas, the chests, the niches and the window say a line each (`flavour`,
  96 characters or fewer).
- **On the bar**: `Pagoda | Asakusa`; `'Pagoda'` is one of `HUD_KINDS`, so a phone abbreviates it to `Asakusa
  pagoda`, as it does a shrine.
- **Art**: `tools/generate_pagoda_art.py` (needs Pillow; `--preview out.png`) draws the 31 sprites
  (`pagoda-in-<piece>`): dark timber, vermilion posts, old gold. Seeded, so a re-run changes nothing. It and
  the generator are in `check_generators.py`. Every colour is one the GuttyKreum sheets use, in flat bands with
  no blends, the outline their navy `1f1f3b` and the reds the pack's red pagoda's; the lantern and the candles
  are the dim gold `c6a663` with a small `f3d890` core, and their glow at night is left to `Glows.js`. The ten
  corner and side pieces (`wall`, `wall-head`, `side`, `edge`, `base`, each `-w` / `-e`) carry the void tile's
  own `0c0c11` so they meet it with no seam (#335; `pagodas.test.js`).
- **Doors and blog NPCs**: no dated position or district stand cell is on a door or the cell in front of it,
  and the visitor of the spot `the pagoda` stands where they did before the doors opened (Market 9,4, Park
  33,10, Fukuoka 56,27; `pagodas.test.js`).

### The Devhouses (issues #69, #552, #558)

The houses the trips stayed in, built from their real floor plans, a room per floor: Tokyo and Osaka (#69,
the five images on that issue), and devhouse 2's four (#552: the owner's plans, squared off, "not too
spacious", at Tokyo's scale; #558 re-laid them from the owner's corrections). `tools/generate_devhouses.py` owns all nineteen rooms and the six street doors;
the art is the home kit plus `tools/generate_devhouse_art.py`.

| | Tokyo | Osaka |
|---|---|---|
| Where | Minato: the paved square north of Tokyo Tower's plaza, in the district `Park` | Dotonbori, beside Don Quijote, on the lot the black townhouse had |
| Outside | `devhouse-tokyo` (5x8, six storeys under a flat roof seen from above), stamped at `Park` 10,9 | `devhouse-osaka` (3x7, four storeys, the roof garden seen from above inside a tiled eave), `b.stamp('devhouse-osaka', 9, 10)` in `generate_osaka.py` |
| Street door | `Park` 13,16; you leave onto 13,17 | `Osaka` 10,16; you leave onto 10,17 |
| Rooms | `DevhouseTokyo1F..6F` | `DevhouseOsaka1F..4F` |
| Floors | 1F and 2F are not ours: a locked door and the stairs. 3F the kitchen, the long table and the sofa; 4F beds and a bunk; 5F the tatami room, the bath and the "Staff Only" door; 6F two beds, the small table, the washer | 1F the kitchen and the tall table; 2F two tatami bedrooms and the armchairs; 3F bedrooms and the washer; 4F a tatami room that opens onto a zen garden on the roof |

| | Shiogama | Kita | Kanazawa | Fukuoka |
|---|---|---|---|---|
| Where | `Sendai`, the samurai quarter's south-east corner, a gravel yard onto the bay promenade | `Shinjuku`, the east end of the promenade's tower row | `Kanazawa`, Nagamachi, west of the samurai house's court | `Fukuoka`, the lawn north of the station plaza |
| Outside | `devhouse-shiogama` 5x5 at 50,39: an old two-storey house, the engawa's glazed doors | `devhouse-kita` 3x5 at 31,16: a narrow three-storey box, charred boards and concrete | `devhouse-kanazawa` 4x5 at 14,44: a machiya | `devhouse-fukuoka` 5x3 at 51,8: three boxes, flat roofs at three heights |
| Street door | 53,43; out onto 53,44 | 32,20; out onto 32,21 | 15,48; out onto 15,49 | 54,10; out onto 54,11 |
| Rooms | `DevhouseShiogama1F, 2F` | `DevhouseKitaB1, 1F, 2F, 3F` | `DevhouseKanazawa1F, 2F` | `DevhouseFukuoka1F` |
| Floors | 1F 14x7: the three-bed room, WC and bath, the kitchen, a counter of appliances and the six-seat table, two tatami rooms behind paper screens, the engawa; 2F 9x4, two rooms three cells wide, bed-space-bed | B1 6x5, the chill-out room under the entrance end (TV, a couch facing it, beanbags, the shelf of games), its stair in the south-east corner; 1F 12x5, grey tile throughout, a two-bed room with the kitchenette down its west wall, the courtyard room, the wet room along the north wall of the entrance end (bath, basin, washer, WC), the hall under it with the entrance in the east wall, the stairs along the south wall (down at the west end, up at the east); 2F a two-bed room open to the void, the flight to 3F standing in the void and walked onto from the deck, the deck behind glass (couch and table) with the stair down on its south side, the void showing the floor below, the catwalk along the south; 3F the kitchen, the stair's opening in the middle row with its head at the DK end, three beds, the shower. Every flight runs east-west and climbs heading west | 1F 9x9: the living room, the tsuboniwa (gravel behind a fence), the bath, a Japanese room, the WC a room of its own (entered from the west, the toilet at its south end, walled west, north and south); 2F 9x8, the bedrooms and the big tatami room with its tokonoma | 14x7, one floor: the kitchen down the west wall and the living room, the bath under it, the library (its bed lying east-west along the back wall, the shelves under it, its floor open to the corridor), the corridor running into bedroom 2 (plant, two futons, the loft bed as a bunk, down the east wall), one WC, bedroom 1 (the lower bedroom) on boards; no stair |

- **A floor is #552's, with the owner's corrections (#558), and nothing else moves.** Where a correction needs
  a place or a direction (Kita's stairs, Fukuoka's library bed, the kitchens), it is read off the owner's floor
  plans (attached to #552), not chosen. A first #558 build that moved rooms to fit its corrections was rejected
  for drifting from the plans; `devhouse.test.js` pins each thing that drifted.
- **Floor labels and a basement.** A house lists its floors bottom to top (`CITIES`) and says which is the
  street floor; the room is `Devhouse<City><label>`, named `Devhouse <label> · <City>`. Kita's basement is
  `B1`, not `B1F`: `Devhouse B1` is the most a phone's one-row bar holds beside the countdown. The marker's
  `floor` counts from the street (1 there, -1 for B1). Places: `Devhouse 1F · Shiogama (in Sendai)`,
  `Devhouse B1 · Kita (in Tokyo)`; Kanazawa's and Fukuoka's names already hold their town, so no "(in ...)".
- **Void cells.** A space in a floor row is no floor: out of the room's walk and its boundary, nothing drawn
  on it, and no back-wall piece over a space in `wall`. Only Kita 2F has any (the owner's "rest of the gap was
  a void"); every void there is open to the floor's top edge, so the outline stays one piece. Its spec says
  `below='grey'`, so its void is laid with `devhouse-drop` (the floor below's tiles in the sheet's dark blues:
  the floor below, not its furniture) instead of the void tile; no band may stand on a line beside a void.
- **Walls on the lines between rows (#558).** The four #552 houses are `plan=` floors: rows and lines
  interleaved (`rows = plan[0::2]`, `lines = plan[1::2]`), `lines[i]` the line between rows `i` and `i + 1`,
  `-` a plaster band, `~` a paper one, a space none. A wall running east-west takes no row: it is a 1x2 band
  (`devhouse-wall-edge`, `devhouse-shoji-h`) on `Non-Collidables`, drawn from the cell north of the line
  across it, whose metadata says `edge: 's'` (it shuts that cell's south edge: `RoomManager.wallBetween`, see
  "Collision Detection" in `architecture.md`) and `depthBias: -3` (over whoever stands north of it, under
  anything south of it). The generator picks each piece from its neighbours (`bands()`): an authored band
  ends in a post at a doorway (`-cap-w`, `-cap-e`) and runs flush into the side of the floor; a line crossing
  a north-south wall beside an authored band is joined across it in that band's material (the whole band, or
  `-arm-e` / `-arm-w` where it stops at the wall); a piece the kit lacks is an assert naming it. No `BIG`
  footprint may lie across a band, no `TALL` piece stand on the row south of one (it would be drawn through
  the wall). Walls running north-south keep a cell: `|` plaster, `!` a paper screen, `/` glass
  (`devhouse-glass-v`, Kita 2F's landing), a run piece where a wall or a band on the line under it carries on,
  else its end piece; their sprites carry `depthBias: -4`, so a strip always sorts under a band on either line
  of its cell. Tokyo and Osaka are still `rows=` floors: `-` there is a wall on a row of its own
  (`devhouse-wall-h`), the face piece where it meets a `|`.
- **Floors run to the wall (#558).** A north-south wall's cell is laid with the floor of the room west of it
  (its own where that is void or off the floor); where the room east of it is laid differently, the east half
  of that floor (`devhouse-half-wood`, `-half-tile`, `-half-gravel`, `-half-tatami-w` / `-e`) goes on
  `Over Floor`, the seam under the strip. The halves are cut by `generate_devhouse_art.py` from the floor PNGs
  as saved (pixel for pixel, `devhouse.test.js`). This is the generator's rule, so Tokyo's and Osaka's wet
  rooms and tatami have it too.
- **Paper screens.** `~` on a line (a band, above) and `!` (one running north-south, `devhouse-shoji-v`, its
  last cell `-shoji-v-end`) close Shiogama's two tatami rooms. Also in the legend: `N` the low table, `O` the
  tokonoma (Kanazawa 2F), `V` a TV, `S` a bookshelf, and for #558 `E` the bed lying east-west
  (`devhouse-bed-h`, sat up in at its pillow end only), `W` a kitchen run down a west wall
  (`devhouse-kitchen-v`), `U` a couch seen from behind, `a` a beanbag, `/` glass.
- **The 60% rule.** Every #552 floor has at most 60% of its laid cells free to stand on, and all four are
  whole rectangles but for Kita 2F's void (`devhouse.test.js`): as for Tokyo, a new piece goes on the
  footprint, not on a wider floor. Simplified on purpose: a double bed is one `home-bed`, Fukuoka's loft bed
  the bunk, its library's bunk a single bed lying east-west along the back wall, with the shelves under it
  (`j`, the 1x1 `bookshop-in-wall-a`).
- **Sites.** Each is stamped sealed by its host's generator (`roof=0` prefabs, solid over the whole
  footprint) on ground that was scenery or lawn; the street door is kept through a rebuild like Osaka's. The
  houses are named in their districts' descriptions (`districts.py`) so the blog pipeline can place a post
  near one.

- **`Park` is a ported map with no generator**, so the Tokyo building was stamped once
  (`tools/stamp_prefab.py Park --add devhouse-tokyo 10 9`; a second run refuses, the cells are taken) and the
  map is the source of truth for it. Osaka's is stamped, sealed, by its town generator on every rebuild. In
  both hosts `generate_devhouses.py` finds the building by its sprite (exactly one), takes the collider off
  the door cell (`roomgen.DEVHOUSE_DOORS`: the door's offset on each sprite) and wires a hidden transporter
  onto it, replaced in place: a re-run leaves `config.json` byte-identical, and from two sealed houses it
  builds the same world (`devhouse.test.js`).
- **Names.** `Devhouse 3F · Tokyo`: the floor leads, so a phone's one-row bar, which has room only for the
  part before the dot (`hudBrief`), says `Devhouse 3F` beside the countdown. `Places.of` follows doors to find
  a room's town, and Tokyo's top floor is six stairs and a street door from its district: its hop limit is 8.
- **A floor is data**: `FLOORS` in the generator is a grid of characters per floor (the legend is beside it:
  `ONE` 1x1 pieces, `BIG` footprints with `+` for the rest of their cells, `TALL` pieces walked behind, `BACK`
  the wall pieces), `ZONES` what the floor is laid with where it is not boards (tile in the wet rooms, tatami,
  gravel), and each room is an `Interior` shell (`tools/interiors.py`) in a 20-wide room. Tokyo's 3F-6F are
  10x7 floors, centred in the room; its 1F and 2F are the stair hall of those floors, two cells wide, **on the
  same room cells**, so the stairs line up all the way down. Osaka's floors are 9x10. Tokyo's were 14x8 and
  mostly bare boards: #228 kept the furniture and halved the walking space, and `devhouse.test.js` holds a
  ceiling of 48 cells to stand on per floor, so a new piece goes on the existing footprint rather than a
  wider one. A `|` partition is drawn with `devhouse-wall-v`, its last cell with `-wall-v-end`, and where a
  `-` wall meets it with `-wall-h`.
  What each floor must hold (so many beds, chairs, the bath...) is counted from `config.json` by
  `devhouse.test.js`; a grid may move a piece by a cell, the counts stay.
- **Stairs are hidden exits laid with a stair tile**, the way a door mat is (`Interior.doorway(..., n=1, fy=,
  inward=, mat='devhouse-stairs-up_0_0')`): `u` leads to the floor above, `d` to the one below. Every stair
  cell has one **arrival cell**: with a stairwell `#` directly east or west of it (a flight run east-west,
  #558: Kita's, drawn with `devhouse-stairs-up-h` / `-down-h` / `devhouse-stairwell-h`; Kita 1F's `d#u` on its
  south wall arrives on 2F west of the `d` there, and is walked into heading west), the free cell on its
  other side; else the one free cell directly north or south of it with no band between. Taking `u` on floor N
  puts you on the arrival cell of `d` on floor N+1, and that `d` puts you on the arrival cell of `u` on
  floor N. An arrival cell is never an exit.
- **A street door in the east wall** (Kita, #558: "the entrance was to the right"): `east=` on a floor spec
  is the column right of the floor, `fh` characters; an `=` there is a mat at `(fw, fy)`, arrived at from the
  street on `(fw - 1, fy)`. Outside it is the same door on the building's south face.
- **The held-key rule.** A room change does not let go of a held key: after the fade the same step is taken
  again from the cell you arrived on. So for every stair and street door, and every direction it can be
  walked into from, that step repeated from the arrival cell at the other end must not land on another exit.
  (With `u` and `d` side by side on one row, holding DOWN on Tokyo's ground-floor stair took you up and
  straight back down for as long as you held it.) Tokyo's `d` is therefore inside the stair hall under a
  `devhouse-stairwell`, walked into heading north, and its `u` on the front row, walked into heading south.
  `devhouse.test.js` checks the rule from `config.json` for every exit, and `tools/browser/regress.js`
  (`devhouse-stair-held`, `devhouse-new`, `phone-landscape-devhouse`) holds a real key down through a flight in
  every house that has one. Move a stair only with
  those two open.
- **Door keeping.** Every floor carries `devhouse: {host, floor}` and only the ground floor also `door`:
  `'Devhouse'` is a row of `roomgen.OWNED_DOORS`, so a rebuild of Osaka puts the street door back
  (`keep_house_doors`), and because `owned_door` is asked about any transporter into a `Devhouse...` room,
  a stair is not a kept door only because 2F and up have no `door` in their marker.
- **The roof garden** (`DevhouseOsaka4F`, floor rows 0-3): raked gravel with stepping stones, a rock, shrubs,
  a stone lantern, two seats, a side table and the goldfish bowl, behind a bamboo fence for a back wall. It
  is the one floor with `lanternLight`: at night it dims and the stone lantern glows (its row in
  `Glows.SPRITES`); the other eighteen are lit rooms.
- **Something to bump** (five `flavour` rules in `Interactions.js`, each one dry line): the locked doors,
  the bath, the washers, the goldfish bowl, the bunk. Not the chairs and not the tables: twenty chairs ring
  tables you walk round, and a line on each would toast again and again. The bath and the bunk are also seats
  (issue #227, `Seats.js`): you get onto them instead of bumping them, and their line is said as you settle.
- **The house guestbook** (#561): `devhouse-guestbook` lies open on a table on one floor of each house, the one
  everyone passes through (`BOOKS` in `generate_devhouses.py`: Tokyo 3F, Osaka 1F, Shiogama 1F, Kita 1F on its
  side table, Kanazawa 1F, Fukuoka 1F), on the Other layer with `depthBias` 21 so it sorts over a tall table.
  Its rule is `house-book`, group `social`: on the online site a bump opens the house's signature book
  (`online.md`, The signature book); offline it says "the house guestbook, open on the table. the last page
  is still blank".
  Nobody lives there and nothing is
  sold; `interior` keeps the blog pipeline out, and the trips' `home` cells are where they were.
- **Lint**: a Devhouse floor is held to the house rules (`house-sealed-floor`, `flavour-no-front`) through
  its `devhouse` marker (`world-model.js`). The generator's shell asserts every free cell is reached from
  the exits before it writes a room.
- **Run order** (from `gamev2/`, Pillow needed; export `PYTHONDONTWRITEBYTECODE=1`, the tools' `.pyc`
  files are tracked):

  ```bash
  python3 tools/generate_devhouse_art.py && python3 tools/make_prefabs.py
  python3 tools/generate_osaka.py                 # stamps the Osaka building, sealed; keeps its door on a rebuild
  python3 tools/generate_houses.py Osaka          # only when Osaka's houses changed
  python3 tools/generate_sendai.py && python3 tools/generate_kanazawa.py   # the #552 hosts, likewise
  python3 tools/generate_fukuoka.py && python3 tools/generate_shinjuku.py
  python3 tools/generate_devhouses.py
  python3 tools/config_to_tiled.py <the hosts and the nineteen rooms the generator lists>
  node tools/play.js lint <the same>
  python3 tools/districts.py                      # after a host moved
  python3 tools/make_worldmap.py --pil            # when an outside moved
  ```

  Everything here can be re-run at will. The `Park` stamp is not in the list: it was a one-off edit of a
  ported room. After a rebase that lost it, stamp it again once, before `generate_devhouses.py`.
