# The last three ramen fronts open into ramen bars (#524)

All paths under `gamev2/`. Read from the code on `origin/master` at `a3d49c30` (the ticket branch was 49
commits behind and held no commit of its own, so it was fast-forwarded first). The door rules were run once
in memory to confirm the keys, names and that nothing is skipped; nothing was written or built.

## Context

Three ramen shopfronts have a door drawn and a solid door cell, and their rows in `tools/shopfronts.py`
`FRONTS` say `no interior yet (#458)`. #458 was split and none of its parts covers them, so they would stay
shut for good, against the rule that every building a player can walk up to opens (#448).

| Front | Town | Sprite at | Door cell (sprite `+(1,3)`) | You stand in front on |
|---|---|---|---|---|
| `ramen-narrow-front` (2x4) | Asahikawa, ramen alley | (6,10) | (7,13) | (7,14) |
| `ramen-miso-front` (3x4) | Asahikawa, ramen alley | (8,10) | (9,13) | (9,14) |
| `toyama-ramen` (4x4) | Toyama, Iwase's old street | (27,11) | (28,14) | (28,15) |

Outcome: each door leads into a ramen bar, the `RAMEN` floor that `ramen-shoyu-front` and
`osaka-dragon-ramen` already have (now with the `ramenya-in-*` kit of #443), selling the `ramenya` list from
its stools. `python3 tools/shopfronts.py` lists no ramen front as shut and no row names #458.

## Approach

**Open all three through the existing shop mechanism with the existing layout**: a `roomgen.SHOP_DOORS` row,
a `SHOP_TYPES` row `('Ramen', 'ramenya', ...)` and `FRONTS[...] = dict(interior='ramenya')` each, then
`generate_houses.py --shops Asahikawa Toyama`. No new layout, art, venue, item, source file or game code:
`build_shop`, the `venue` rule for `ramenya-in-counter` (`Interactions.js`) and the stool's seat rule
(`Seats.js`) are generic. The town generators already stamp the three fronts sealed, and `save_config` keeps
a shop's door through a town rebuild (`OWNED_DOORS`), so they change in comments only.

What the generator gives (confirmed by `find_houses` with the three rows added in memory; none is skipped:
each front cell is floor, walked to, and no NPC base or dated cell, and no blog spot, is on a door or front
cell):

| Room | Front | Door, you leave onto | Name | `shopMenu` |
|---|---|---|---|---|
| `ShopAsahikawa_5_13` (exists) | `ramen-shoyu-front` | (5,13), (5,14) | `Ramen · Asahikawa` -> **`Ramen · Asahikawa 1`** | `ramenya` |
| **`ShopAsahikawa_7_13`** | `ramen-narrow-front` | (7,13), (7,14) | `Ramen · Asahikawa 2` | `ramenya` |
| **`ShopAsahikawa_9_13`** | `ramen-miso-front` | (9,13), (9,14) | `Ramen · Asahikawa 3` | `ramenya` |
| **`ShopToyama_28_14`** | `toyama-ramen` | (28,14), (28,15) | `Ramen · Toyama` | `ramenya` |

Decisions:

1. **One shared floor, not three new ones.** The ticket and its sizing ask for the existing ramen bar, and
   two fronts already share it; Asakusa's two Nakamise halls are the precedent for neighbours with one layout.
2. **Label `Ramen` for all three, so Asahikawa's are numbered** in door order by the generator's own rule
   (as `Teahouse · Kanazawa 1..4`). This renames the existing room's display name only; its key is unchanged
   and nothing saves a name. Labels like "Miso ramen" were rejected: every bar sells the same list, so a
   label naming a bowl it does not sell would be wrong.
3. **All sell `ramenya` (Shoyu Ramen, Nama Beer, Karaage).** `shop.test.js` holds #367's rule that each bowl
   is sold at one venue only, so the miso front does not get Susukino's Miso Ramen here (see open questions).
4. **Keeping them shut with a lasting reason** (the ticket's other option) is not taken: each has a door
   drawn and a free cell in front of it, so nothing justifies it.

Wanderers and the blog pipeline were checked by reading the rules against the map. Sam's base (7,15) is two
cells from the door (7,13), so it is no doorway; the cells Sam can wander to ((5..9,15), (5..9,16), (8,14))
each leave their neighbours joined, and (7,14) / (9,14) become doorway cells a wanderer never steps on. The
blog spot `ramen alley` is (14,14) and the district's stand cell is (8,15), neither a door front. In Toyama
the spot `the black ramen shop` is (29,15), beside the door front (28,15), not on it; nobody stands within
two cells. So `play.js wanderers` should gain nothing and `tools/wanderers_known.json` does not change.

## Changes

### 1. Tables (three files, in one commit with the regenerated data)

- `tools/roomgen.py` `SHOP_DOORS`: add `'ramen-narrow-front_0_0': [(1, 3)]`,
  `'ramen-miso-front_0_0': [(1, 3)]`, `'toyama-ramen_0_0': [(1, 3)]` (their prefabs' door points; the audit
  asserts the two agree). In the comment above, "one ramen front" becomes the alley's three ramen fronts, and
  Toyama's black-ramen shop is added (#524).
- `tools/generate_houses.py` `SHOP_TYPES`: beside `ramen-shoyu-front`, add
  `'ramen-narrow-front'` and `'ramen-miso-front'`, and under Toyama `'toyama-ramen'`, each
  `('Ramen', 'ramenya', 'office-shelf-drinks_0_0')` (the third field is unused: `RAMEN` has no `S`). In the
  module docstring's list of shopfronts, "five in Asahikawa" becomes seven and Toyama's black-ramen shop is
  named (#524).
- `tools/shopfronts.py` `FRONTS`: the three rows become `dict(interior='ramenya')`.
- Comments only (the rooms they build do not change): `tools/generate_asahikawa.py` (the docstring's "the
  other two ramen shops stay sealed" and the two `# sealed` comments on the stamps: all three are opened by
  `generate_houses.py --shops Asahikawa`); `tools/generate_toyama.py` (the `k.building('toyama-ramen', ...)`
  line and the docstring's BLACK-RAMEN SHOP line: sealed here, opened by `generate_houses.py --shops Toyama`,
  #524); `src/Shop.js`, the comment over `VENUES.ramenya` ("the ramen shops in Asahikawa, Toyama and Osaka").

### 2. Regenerate (from `gamev2/`; keep these as the replay script)

```bash
python3 tools/generate_houses.py --shops Asahikawa Toyama
python3 tools/config_to_tiled.py Asahikawa Toyama ShopAsahikawa_5_13 ShopAsahikawa_7_13 ShopAsahikawa_9_13 ShopToyama_28_14
node tools/play.js lint Asahikawa Toyama ShopAsahikawa_7_13 ShopAsahikawa_9_13 ShopToyama_28_14
```

The first prints, among Asahikawa's and Toyama's other shops, `built    ShopAsahikawa_7_13 "Ramen · Asahikawa
2" - ramen-narrow-front, door (7, 13), the ramenya shop floor` and the matching lines for
`ShopAsahikawa_9_13` and `ShopToyama_28_14`, and no `skipped` line. If one is skipped, stop and report why
rather than moving anybody.

Expected diff, and nothing else: in `config.json` three new rooms (each identical in layers to
`ShopAsahikawa_5_13`, with its own `name`, `shop` marker and exit), `ShopAsahikawa_5_13`'s `name`, the
colliders on Asahikawa (7,13) and (9,13) and Toyama (28,14) gone, and a hidden transporter appended to each
town for each new door; no `tilePalette` change; three new `tiled/shop*.tmj` and the re-seeded maps of the
two towns and `ShopAsahikawa_5_13`. Nothing visible moves in a town, so `assets/map` and `devhouse.world`
should not change (`check_generators.py` says if they do).

### 3. Tests (`tools/tests/`)

- `ramen-bar.test.js`: `ROOMS` gains the three rooms and `ShopAsahikawa_5_13`'s title becomes
  `Ramen · Asahikawa 1` (five rows: key -> `[title, host, door]`). Every loop over `ROOMS` then covers them;
  the "same room" assertion compares every room's layers with the first's, and the titles and header comment
  say five. Add to the walk test, for every row: `world.enter(host, dx, dy + 1)`, one step north is
  transported into that key at (9,9), a step south leaves onto `(dx, dy + 1)` of the host; and lint `Toyama`
  too. Add one test for #524: `shopfronts.py` holds `interior='ramenya'` for the three families and no
  `(#458)` for them; on each town the door cell has no collider and a hidden transporter into its room at
  (9,9), the other cells of the front's foot row are solid with no transporter ((6,13); (8,13), (10,13);
  (27,14), (29,14), (30,14)); and Toyama's blog stand (29,15) is neither a door nor the cell below one.
- `asahikawa.test.js`: in `shops`, `ShopAsahikawa_5_13`'s title becomes `Ramen · Asahikawa 1`, and add
  `ShopAsahikawa_7_13: [7, 13, 'Ramen · Asahikawa 2', 'ramenya']` and
  `ShopAsahikawa_9_13: [9, 13, 'Ramen · Asahikawa 3', 'ramenya']`.
- `houses.test.js`: the ordered list of Asahikawa's transporter targets gains the two rooms where the
  generator wrote them (appended last: read it from the regenerated config), and the set below it gains
  both; in "what is not a house", the two fronts move into `own` (`['ramen-narrow-front_0_0', 1, 3,
  'ShopAsahikawa_7_13']`, `['ramen-miso-front_0_0', 1, 3, 'ShopAsahikawa_9_13']`), the "sealed all over" block
  goes, and the counts become 13 doors that are not Route 12's and 15 in all.
- `kanazawa.test.js`, "nobody walks behind a building": `shopDoor` also takes
  `/^toyama-ramen/.test(key) && cx === x + 1`, and `opened` gains `'Toyama toyama-ramen_0_0 28,14'`.
- `slurp.test.js`, `osaka.test.js`, `shop-clerks.test.js` (the bars have no clerk, which it asserts) and
  `tools/browser/regress.js` (it uses `ShopAsahikawa_5_13` by key) need no change.

### 4. Docs

- `docs/landmarks-and-towns.md`: the Ramen alley bullet (all three fronts are shop floors,
  `ShopAsahikawa_5_13, ShopAsahikawa_7_13, ShopAsahikawa_9_13`, "Ramen · Asahikawa 1..3", none sealed); the
  Toyama paragraph (the black-ramen shop's door (28,14) opens into `Ramen · Toyama`, `ShopToyama_28_14`) and
  the Hokuriku build-order line's `config_to_tiled.py` list; under Shop floors, the Asahikawa and Toyama
  paragraphs (names, keys, list `ramenya`, #524).
- `docs/shop-and-economy.md`: the `ramenya-in-counter` row and the `shoyu-ramen` row of the bowls table name
  Asahikawa's three bars, Toyama's and Osaka's.
- `docs/generators-and-checks.md`, "Adding a building" item 1: after "under a new key", add that a front of
  a kind that already has its own floor takes that key (a ramen shop: `ramenya`), never `generic`.

## Data and interfaces

- `config.json`: rooms `ShopAsahikawa_7_13`, `ShopAsahikawa_9_13`, `ShopToyama_28_14`
  (`interior: true`, `shopEnabled: false`, `shopMenu: 'ramenya'`, `shop: {host, door, type: 'ramenya'}`, one
  exit at (9,10) onto the host's front cell, no NPC); one renamed display name; one transporter and one
  collider less per door in `Asahikawa` and `Toyama`. No `roomRenames` entry (no key changes), no palette,
  sprite, save or URL change.
- **Map data touched (serial): `Asahikawa`, `Toyama`** and the four `Shop` rooms above.

## Tests

From `gamev2/`. While working: `node tools/test_game.js "ramen bar" Asahikawa houses Hokuriku shopfronts`.
Before committing, once each:

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py
python3 tools/sync_cities.py --check
python3 tools/rehearse_blog.py                      # a Hokkaido map changed
REGRESS_TIME_SCALE=3 node tools/browser/regress.js  # a player can see it; no assertion should change
```

Play it in the browser (`node tools/browser/serve.js start`, a script that requires `tools/browser/browser`,
`?notitle=1&nointro=1`; `serve.js stop` after), at desktop size with keys and at a landscape and a portrait
phone size with the d-pad (`?touch=1`), for each of the three doors: stand on the front cell, walk up into
the bar, up onto a stool, up again to open RAMEN SHOP (first row Shoyu Ramen), close it, walk down twice
and land on the front cell. Look at screenshots of each front with the player at its door, of each room
with its name on the HUD, and of the alley at night (`&tod=night`); save them to `/work/media/`. Compare the
phone views with `ShopAsahikawa_5_13`: the same framing is the expected result.

## Risks and open questions

- **Master moving under the map data.** Take master's `config.json`, `tiled/` and `assets/map`, merge the
  three tables by hand, re-run section 2. #516's follow-ups and anything else that rebuilds Toyama or
  Asahikawa collide only there.
- **A door that later seals.** Anybody (a cast state, a local, a blog spot) put on (7,14), (9,14) or (28,15)
  makes the next `--shops` run skip that door, and the audit then fails for it. That is the generator's rule
  for every front; the fix is to move the person, not the row.
- **Blog placements in the alley**: (7,14) and (9,14) stop being offered to the `ramen-alley` district
  (doorway cells); (8,14) and row 15 remain. `test_blog_to_npc.py` and the rehearsal confirm it.
- **Open, not blocking: what the bowls are.** The miso front's sign says miso and Toyama's shop is the
  black-ramen shop, and both will sell Shoyu Ramen. A Miso Ramen at the miso front means relaxing #367's
  one-bowl-one-venue rule; a Toyama Black bowl means a new item and icon. Either is a follow-up for the
  owner to ask for; this change makes neither.
- **Three identical rooms on one alley.** Accepted for this ticket; a variant floor per front would be new
  layout work.
