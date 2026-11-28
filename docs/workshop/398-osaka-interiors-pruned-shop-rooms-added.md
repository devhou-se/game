# Osaka: shop rooms added, interiors, tests and docs closed out, and walked in a browser (#398)

## Context

Part 3 of 3 of #277 (Osaka to the Kansai plan: `gamev2/docs/landmarks-and-towns.md`, "Kansai: one plan",
over Stage E of `docs/workshop/219-city-redesign-plan-from-the-210-audit-ne.md`). #396 rebuilt the ground;
#397 placed Osaka's own fronts, every door sealed.

**What is already done.** #396 pruned `LobbyOsaka2`, `LobbyOsaka3`, `HouseOsaka1`, `HouseOsaka2` (config
entries and `.tmj`), renamed the one lobby `LobbyOsaka1` "Lobby · Osaka" and updated the tests the ticket
names (`lobbies`, `houses`, `devhouse`, `hud-phone-layout`, `madeup-towns`, `stitched-city`, `energy`,
`career`, `test_blog_to_npc.py`). Checked on this branch: none of them, no doc, `config.json`,
`devhouse.world` or `assets/map/world-map.json` names a pruned room; `generate_houses.py --dry-run Osaka`
builds 0 houses and `--dry-run --lobbies Osaka` one lobby. **Nothing is left to prune and none of those
tests needs an edit.**

**What is left**, and this design's outcome: four of Osaka's fronts open into shop rooms `ShopOsaka1..4`
whose tills sell; the other fronts stay sealed; Osaka's tests and docs say so; the distinctness baseline
records Kansai's gain; the town is walked in a browser at desktop and phone size.

## Approach

Use the shop generator as Sapporo, Asahikawa and Karuizawa do: four rows in `roomgen.SHOP_DOORS`, four in
`generate_houses.SHOP_TYPES`, one new row in `Shop.VENUES`, then `generate_houses.py --shops Osaka`.
`generate_osaka.py` keeps stamping every front sealed; the doors are opened by the shop generator and kept
through a town rebuild by `roomgen.OWNED_DOORS`, as the lobby's is. No new art, layout or code path.

| Room | Front (stamp) | Door, you leave onto | Name | `shopMenu` | Floor |
|---|---|---|---|---|---|
| `ShopOsaka1` | `osaka-crab-restaurant` (29,12) | (30,16), (30,17) | `Crab house · Osaka` | `crab` | `CRAB` (tanks, ice, the seafood counter) |
| `ShopOsaka2` | `osaka-oni-kushikatsu` (4,33) | (6,37), (6,38) | `Kushikatsu · Osaka` | `kushikatsu` (new) | `SHOP` |
| `ShopOsaka3` | `osaka-tachinomi` (40,34) | (41,37), (41,38) | `Stand bar · Osaka` | `standbar` | `SHOP` |
| `ShopOsaka4` | `osaka-dragon-ramen` (44,33) | (45,37), (45,38) | `Ramen · Osaka` | `ramenya` | `RAMEN` (counter and six stools) |

Sealed, with no table row: okonomiyaki (19,16), sign tower A (46,16), shogi (10,37), gyoza (15,37), arcade
(34,37). The shooting gallery has no door; the billboard and sign tower B are not placed.

**One departure from the ticket: the ramen front's list is `ramenya`, not `ramen`.** The ticket's `ramen`
is Stage E's, written before #367 split the lists. Today `ramen` is titled RAMEN ALLEY and is Susukino's
stalls (Miso Ramen), opened by a bump on a stall; `ramenya` is titled RAMEN SHOP, is the list
`shop-and-economy.md` and `Shop.js` give a `Shop<Town><n>` ramen room, and is the one with a layout
(`SHOP_LAYOUTS`: a counter you order at from a stool). The Shops rule asks for a venue "whose title fits",
and Asahikawa's front, which the plan also gave `ramen`, shipped as `ramenya`. So Osaka's ramen shop sells
Shoyu Ramen, Nama Beer and Karaage sitting down. To follow the ticket to the letter instead, change the one
word in `SHOP_TYPES` (and the test's table and the docs): the room then becomes the generic floor with a
standing till titled RAMEN ALLEY. Each bowl is still sold at one venue (`shop.test.js` holds that).

The rest is as the ticket says. `kushikatsu` sells the stand bar's four items, all in the catalogue already;
`crab` brings Sapporo's seafood list and title (CRAB SHOP) to the crab house.

**Blockout.** Every edit under Changes was made in a scratch copy and played in headless Chromium
(pictures on the pull request). There:

- `--dry-run --shops Osaka` builds exactly the four rooms above and skips none (no NPC, dated post or
  label stand is on a door or its front: 681 stands at (31,18), `the crab sign` at (29,17));
- the five checks pass (669 unit tests: today's 668 and the new one), `rehearse_blog.py` 313/313 and
  21/21, `play.js lint Osaka ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4` 0 errors, 0 warnings;
  `check_generators.py` shows the world map unchanged (interiors are not on it) and a rerun of
  `generate_osaka.py` leaves `config.json` as it is;
- the player's start cell on all 27 content days is unchanged (`play.js date <day>` then `start`);
- in the browser, at 1280x960 and at 844x390 with `?touch=1`: in through each door from the street, the
  till opens CRAB SHOP, KUSHIKATSU, STAND BAR and (from a stool, pressing up) RAMEN SHOP, out onto the
  cell in front of the door; no console error;
- three tests fail until edited, and only these: the two in `osaka.test.js` that hold every door sealed,
  and `kansai.test.js`'s seam test, which holds the ten seam transporters as the *last* ten of Osaka's
  (the shop doors are appended after them and keep that order through rebuilds).

## Changes

All paths under `gamev2/`. Rooms touched: `Osaka` (four doors), new `ShopOsaka1..4`.

1. **`tools/roomgen.py`** `SHOP_DOORS`: add `'osaka-crab-restaurant_0_0': [(1, 4)]`,
   `'osaka-oni-kushikatsu_0_0': [(2, 4)]`, `'osaka-tachinomi_0_0': [(1, 3)]`,
   `'osaka-dragon-ramen_0_0': [(1, 4)]`; extend the comment above it (Osaka's four, #398; the other Osaka
   fronts keep a solid door cell).
2. **`tools/generate_houses.py`** `SHOP_TYPES`, under a `# Osaka (issue #398)` comment:
   `'osaka-crab-restaurant': ('Crab house', 'crab', 'office-freezer_0_0')`,
   `'osaka-oni-kushikatsu': ('Kushikatsu', 'kushikatsu', 'office-shelf-drinks_0_0')`,
   `'osaka-tachinomi': ('Stand bar', 'standbar', 'office-shelf-drinks_0_0')`,
   `'osaka-dragon-ramen': ('Ramen', 'ramenya', 'office-shelf-drinks_0_0')`. Add Osaka's four to the
   docstring's list of shopfronts ("A THIRD KIND, THE SHOP").
3. **`src/Shop.js`** `Shop.VENUES`, after `ramenya`/`yatai`, with a comment (Shinsekai's kushikatsu
   counter, a `Shop<Town><n>` room's `shopMenu`, #398; no stamp, no fish bought):
   `kushikatsu: { title: 'KUSHIKATSU', sells: i => ['karaage', 'edamame', 'nama-beer', 'highball'].includes(i.id) },`
   Extend the comments on `crab`, `standbar` and `ramenya` to name Osaka's rooms.
4. **`tools/generate_osaka.py`**: comments only. Lines ~174 and ~254 ("Every front's door is sealed here;
   the shop rooms behind them are #398's"): sealed here, and four are opened by
   `generate_houses.py --shops Osaka` (name them). Add `python3 tools/generate_houses.py --shops Osaka` to
   the docstring's run list (after `--lobbies Osaka`).
5. **Generate**, from `gamev2/`:
   ```bash
   python3 tools/generate_houses.py --dry-run --shops Osaka      # the four rows of the table, none skipped
   python3 tools/generate_houses.py --shops Osaka
   python3 tools/config_to_tiled.py Osaka ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4
   node tools/play.js lint Osaka ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4 LobbyOsaka1
   python3 tools/make_worldmap.py --pil                          # expect no change
   ```
   Writes `config.json` (four rooms; four transporters appended to `rooms.Osaka.transporters`, four
   colliders off), `tiled/osaka.tmj` and new `tiled/shoposaka1..4.tmj`. If a door is skipped, or the
   rooms or doors differ from the table, stop and find out why; do not move anything to make it fit.
6. **`tools/tests/osaka.test.js`** (appendix): take `fs, path, GV2, load, worldWith` from the helpers; add
   the `SHOPS` table and `OPEN`; the "doors sealed" test holds a door sealed unless it is in `OPEN`
   (rename it); the "below its two-row roof is solid" loop skips `OPEN` cells; add the new test.
7. **`tools/tests/kansai.test.js`**, seam test: the seams are Osaka's last ten transporters *before its
   shop doors*:
   `cfg.rooms.Osaka.transporters.filter((t) => !/^ShopOsaka/.test(t.targetRoom)).slice(-10)`; adjust the
   comment above it.
8. **`tools/distinct_baseline.json`**: run `python3 tools/check_distinct.py`; if it prints "no city is
   worse", run it with `--update` and say so in the commit. Expected: Kansai 0.119 / 0.409 / 0.273 ->
   0.058 / 0.252 / 0.721 (buildings / sprites / own), and three gains that were never recorded: Fukuoka
   0.174 / 0.365, Sapporo buildings 0.016, Tokyo 0.167 / 0.313 / 0.600. If any number would get worse, do
   not update; report it.
9. **Docs**:
   - `docs/shop-and-economy.md`: the shop-floor row of the bump table gains `"kushikatsu"` (KUSHIKATSU:
     Highball, Nama Beer, Edamame, Karaage; Osaka's `ShopOsaka2`), Osaka's crab house under CRAB SHOP and
     `ShopOsaka3` under STAND BAR; the `ramenya` row and the eat-in table name `ShopOsaka4` beside
     Asahikawa's; the Taste Tester line ("which need Sapporo, Asahikawa and Fukuoka") says Shoyu Ramen is
     also served in Osaka.
   - `docs/landmarks-and-towns.md`: the Osaka bullet (line ~97, "every front's door sealed until #398")
     names the four that open and their rooms; "Shop floors" (line ~1188) gains "**And to Osaka** (#398)"
     with the table's names and lists; the seam note (line ~371) says the shop doors follow the ten seams
     in the list; line ~328 ("All four are to be rebuilt ... Himeji is") says Osaka is too; in "Kansai:
     one plan" delete the bullet "**Osaka (#277): a browse.**" (lines ~610-634, up to "Along the seams"),
     first moving into the Osaka bullet anything in it that is true of the built town and written nowhere
     else in the docs (the districts' bounds and stands, for one), and rewrite build-order item 3 (lines
     ~654-660) as built by #396, #397 and #398, in the words items 1 and 2 use.
   - `docs/buildings-and-street-props.md`: line ~110 ("its door sealed until #398") names the four open
     doors; line 18's list of shop floors gains Osaka's four. The other lines the ticket names (23-30, 43,
     81-83, 103) were brought up to date by #396 and #397: re-read them, change nothing that is true.
   - `docs/generators-and-checks.md`, "The baseline": the four cities' recorded numbers and that #398
     recorded them (Kansai's "passing, not recorded" history stays, ending "recorded by #398"). The
     ticket's lines 13 and 51 need nothing: `generate_tsutenkaku.py` is still an art tool (line 30 says
     why).

No change to `tools/kansai.py`, `devhouse.world`, `cities`, `districts`, any sprite, `tilePalette`,
`index.html` or `tools/browser/regress.js`.

## Data and interfaces

- `config.json`: `rooms.ShopOsaka1..4`, each `interior: true`, `shopEnabled: false`,
  `shopMenu: <venue>`, `shop: { host: 'Osaka', door: [x, y], type: <venue> }`, 20x15 cells, one
  transporter at (9,10) back to the cell below its door; you arrive on (9,9). `rooms.Osaka.transporters`
  gains four hidden doors after the ten seams: (30,16), (6,37), (41,37), (45,37).
- `Shop.VENUES.kushikatsu`: title `KUSHIKATSU`; no `buys`, no `grills`; no stamp. No new item, icon or
  save field.
- `tools/distinct_baseline.json`: numbers only.

## Tests

- Unit (appendix): the four rooms, doors, names, lists and tills; nobody stands in a doorway; the
  `kushikatsu` list and title; the ramen room's six stools; a walk from the station door to each shop, in
  and out, stitched and `?stitch=0`; the two generator tables hold the four fronts and no other Osaka
  front; one lobby and no house, konbini or shrine room in Osaka.
- From `gamev2/`, all must pass: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`;
  also `node tools/play.js lint Osaka ShopOsaka1 ShopOsaka2 ShopOsaka3 ShopOsaka4 LobbyOsaka1`,
  `python3 tools/rehearse_blog.py`, `python3 tools/check_distinct.py`.
- Browser regression (`tools/browser/README.md`; `REGRESS_TIME_SCALE=2` or more in the container). No
  assertion changes. It is unreliable here (#408) and `career-shift` fails on master (#410): if a check
  fails, run the suite on `origin/master` too and report which failures are on both.
- Played, with screenshots to `/work/media/` and looked at, at 1280x960 with the keys and at a landscape
  and a portrait phone with `?touch=1` and touches on the d-pad and A: station door -> arch -> boardwalk
  and bridge -> the crossing -> under the Shinsekai gate -> into one shop (buy at the till; in
  `ShopOsaka4` onto a stool, up, order and eat) -> out -> west along the avenue into Himeji and back ->
  east into Nara and back. Also `?stitch=0` once through a seam and a shop door, and once by night
  (`?tod=night`). Say what could not be checked.

## Risks and open questions

- **`ramenya` instead of the ticket's `ramen`** (above): the owner may prefer the ticket's word; it is a
  one-word change plus the test table and docs.
- The crab house shares Sapporo's CRAB SHOP title, seafood and the tanks' line ("hairy crabs"), and the
  kushikatsu counter and the stand bar are the same generic floor with the same four items, as the ticket
  asks. A layout or list of their own is new art and a new ticket.
- Map data is serial: this rewrites `rooms.Osaka` and `tiled/osaka.tmj`. #382 (Lake Biwa re-homes Dylan's
  posts out of Osaka) touches Osaka's NPC states; either order works, the second regenerates on the
  first's. A post later placed on a shop's door or its front would leave that door sealed on the next
  `--shops Osaka` run (the generator says so); the new test holds the doorways clear.
- `--update` writes every city's numbers. The three other gains are real and recorded nowhere; if the
  numbers differ from those above when the implementer runs it, record only if none is worse.

## Appendix: `tools/tests/osaka.test.js`

Helpers: `module.exports = ({ test, assert, fs, path, GV2, game, load, realConfig, worldWith }) => {`.
After `FRONTS` (whose comment becomes "sealed, but for the four with a shop room (#398)"):

```js
    // the four fronts you can walk into: the room, its front, its door, its name, what its till sells and the till
    const SHOPS = {
        ShopOsaka1: ['osaka-crab-restaurant', 30, 16, 'Crab house · Osaka', 'crab', 'crabshop-counter_0_0'],
        ShopOsaka2: ['osaka-oni-kushikatsu', 6, 37, 'Kushikatsu · Osaka', 'kushikatsu', 'office-counter2_0_0'],
        ShopOsaka3: ['osaka-tachinomi', 41, 37, 'Stand bar · Osaka', 'standbar', 'office-counter2_0_0'],
        ShopOsaka4: ['osaka-dragon-ramen', 45, 37, 'Ramen · Osaka', 'ramenya', 'office-counter2_0_0'],
    };
    const OPEN = Object.values(SHOPS).map(([, x, y]) => `${x},${y}`);
```

The fronts test is renamed and its door line becomes the first below; the roof test's inner loop gains
the second as its first line:

```js
    test('Osaka: the fronts stand on their rows, their doors sealed but the four shops\' (#397, #398)', () => {
            assert.strictEqual(`${door},${feet}` in colliders, !OPEN.includes(`${door},${feet}`), `${key}'s door ${door},${feet}`);
                if (OPEN.includes(`${x + dx},${y + dy}`)) continue;     // a shop's door (#398)
```

The new test:

```js
    test('Osaka: four fronts are shops you walk into - the crab house, the kushikatsu counter, the stand bar and the ramen shop (#398)', () => {
        const { name, colliders } = osaka();
        const cfg = JSON.parse(JSON.stringify(realConfig()));      // out of the game's realm
        if (game('typeof Interactions') === 'undefined') load('utils/Interactions.js');
        const Interactions = game('Interactions'), venues = game('Shop.VENUES'), items = Array.from(game('Shop.DEFAULT_ITEMS'));
        const keys = (re) => Object.keys(cfg.rooms).filter((k) => re.test(k)).sort();
        assert.deepStrictEqual(keys(/^ShopOsaka/), Object.keys(SHOPS));
        assert.deepStrictEqual(keys(/^(House|Lobby|Konbini|Shrine)Osaka/), ['LobbyOsaka1'], 'one lobby, no house: the rest were pruned (#396)');
        const stood = new Set(cfg.rooms.Osaka.npcs.flatMap((n) => [n, ...Object.values(n.states || {})].map((st) => `${st.gridX},${st.gridY}`)));
        for (const [key, [, x, y, title, menu, till]] of Object.entries(SHOPS)) {
            const r = cfg.rooms[key], d = cfg.rooms.Osaka.transporters.find((t) => t.gridX === x && t.gridY === y);
            assert.ok(d && d.targetRoom === key && d.hidden && !(`${x},${y}` in colliders), `${key}: its door at ${x},${y}`);
            assert.deepStrictEqual(r.transporters.map((t) => [t.targetRoom, t.targetX, t.targetY]), [['Osaka', x, y + 1]], key);
            assert.deepStrictEqual([d.targetX, d.targetY], [r.transporters[0].gridX, r.transporters[0].gridY - 1], `${key}: you land one above the way out`);
            assert.ok(!stood.has(`${x},${y}`) && !stood.has(`${x},${y + 1}`), `${key}: somebody stands in its doorway`);
            assert.strictEqual(r.name, title);
            assert.ok(r.interior === true && r.shopEnabled === false && r.shopMenu === menu, key);
            assert.deepStrictEqual(JSON.parse(JSON.stringify(r.shop)), { host: 'Osaka', door: [x, y], type: menu });
            assert.deepStrictEqual({ ...Interactions.match(till, r, venues) }, { kind: menu, group: 'shop', footprint: true }, `${key}: a bump on the till opens its list`);
        }
        // the kushikatsu counter is the one new list: fried things and what is drunk with them, all in the catalogue already
        const sells = (kind) => items.filter((i) => venues[kind].sells(i)).map((i) => i.id).sort();
        assert.deepStrictEqual(sells('kushikatsu'), ['edamame', 'highball', 'karaage', 'nama-beer']);
        assert.strictEqual(game('Shop.titleFor')('kushikatsu', cfg.rooms.ShopOsaka2), 'KUSHIKATSU');
        assert.ok(!venues.kushikatsu.buys && !venues.kushikatsu.grills, 'it buys no fish and grills none');
        // the ramen shop is the counter you sit at (#367): six stools under it
        const r4 = cfg.rooms.ShopOsaka4, coll = (r4.layers.find((l) => l.name === 'Collidables') || {}).tiles || {};
        const stools = Object.keys(coll).filter((xy) => name(coll[xy]) === 'izakaya-stool_0_0').sort();
        assert.deepStrictEqual(stools, ['10,7', '11,7', '6,7', '7,7', '8,7', '9,7']);
        // walking it: from the station's door front through the gate to each door, in and out, stitched and not
        for (const stitch of [true, false]) {
            const { world } = worldWith(stitch);
            const rm = world.roomManager, tag = stitch ? 'stitched' : '?stitch=0';
            const here = () => [world.here().room, world.here().x, world.here().y];
            world.enter('Osaka', 24, 10);
            for (const [key, [, x, y]] of Object.entries(SHOPS)) {
                const to = rm.resolve('Osaka', x, y + 1);
                const route = world.path(to.x, to.y);
                assert.ok(route, `${tag}: no way on foot to ${key}'s door from ${here()}`);
                for (const dir of route) assert.ok(world.step(dir).moved, `${tag}: blocked on the way to ${key}`);
                assert.deepStrictEqual(here(), ['Osaka', x, y + 1], tag);
                const into = world.step('n');
                assert.ok(into.moved && into.transported, `${tag}: ${key}'s door does not take you in`);
                assert.deepStrictEqual(here(), [key, 9, 9], tag);
                const out = world.step('s');
                assert.ok(out.moved && out.transported, `${tag}: ${key}'s mat does not take you out`);
                assert.deepStrictEqual(here(), ['Osaka', x, y + 1], tag);
            }
        }
        // the two tables the shop generator opens the doors from, and the fronts that stay shut have no row
        const doors = fs.readFileSync(path.join(GV2, 'tools', 'roomgen.py'), 'utf8'), types = fs.readFileSync(path.join(GV2, 'tools', 'generate_houses.py'), 'utf8');
        for (const [front, x, y] of Object.values(SHOPS)) {
            const [, fx, fy] = FRONTS.find(([k]) => k === front);
            assert.ok(doors.includes(`'${front}_0_0': [(${x - fx}, ${y - fy})]`), `roomgen.SHOP_DOORS has no ${front}`);
            assert.ok(types.includes(`'${front}': ('`), `generate_houses.SHOP_TYPES has no ${front}`);
        }
        for (const [front] of FRONTS.filter(([k]) => !Object.values(SHOPS).some(([f]) => f === k))) {
            assert.ok(!doors.includes(`'${front}_0_0'`) && !types.includes(`'${front}'`), `${front} keeps a sealed door`);
        }
    });
```
