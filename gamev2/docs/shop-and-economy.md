# Shop, food and drink, fishing, the drinking game stake

The wallet, konbini / vending machines / Don Quijote, items and effects, the energy meter and the stamp card, selling fish, the save blob (`src/Shop.js` and friends).

A "see X" in the text names a section; if it is not in this file, the index in [`../CLAUDE.md`](../CLAUDE.md) says which file has it.

### Shop, Food and Drink (issues #12, #46, #82, #83, #84)

`src/Shop.js` owns the yen wallet, the inventory, the buy/items overlays and the
food & drink effects. Everything starts with a bump (`GameScene.checkNPCInteraction`
→ `Shop.checkShopInteraction`, which only fires on BLOCKED cells):

| Bump | Opens (`Shop.VENUES`) |
|------|-----------------------|
| any `vending-machine*` tile, any room (bump the machine's foot from the cell in front) | `vending` — items with `where: 'vending'` |
| the till in a konbini: a 7-Eleven's or a Family Mart's `konbini-counter*` (any cell of the counter nook; the clerk in it, a staff NPC, says a line as it opens: #540) | `counter` — every vending + counter item (the Fishing Rod and the Bicycle among them) |
| the 7-Eleven kiosk inside a station (`station-kiosk*`, any cell of the booth; see "The station interior") | `counter` — the same list |
| the 7-Eleven kiosk in an airport hall (the same booth and rule) | `counter` — the same list; no stamp |
| the 7-Eleven kiosk in Asahikawa Station's hall, where no train stops (`ShopAsahikawa_32_9`, the same booth and rule; #502) | `counter` — the same list; no stamp |
| the pub's bar in an airport lounge (`airport-bar*`, issue #218) | `pub` — the izakaya's drinks and food, titled AIRPORT PUB; buys no fish, no stamp |
| the bar of the pub in Sendai (`pub-in-bar*`, any cell of it, bumped from the stools' side; `tools/generate_pub.py`, issue #217) | `taproom` — THE PUB: Highball, Nama Beer, Edamame, Karaage (the izakaya's list); buys no fish, no stamp. `pub` is the airport's bar, so each keeps its own title |
| the tasting counter of the Nikka distillery in Sendai (`distillery-in-counter*`, any cell of it, bumped from the stools' side; `tools/generate_distillery.py`, issue #217) | `tasting` — TASTING BAR: a Highball and nothing else; buys no fish, no stamp |
| the bar of Arbory Afloat on San Franbourne's river (`sfb-afloat-bar*`, any cell of it, bumped from the deck; `tools/generate_sanfranbourne.py`) | `afloat` — ARBORY AFLOAT: Nama Beer, Spritz, Pizza; buys no fish, no stamp |
| the hot-drinks tent in Sapporo's Odori Park (`snowfest-stall-drinks*`, any cell of the tent, issue #219) | `stall` — Canned Coffee and Green Tea, titled HOT DRINKS; no stamp |
| the counter (`office-counter2*`, `karaoke-in-bar*` in the karaoke bar, or Tanukikoji's own `omiyage-in-counter` / `drugstore-in-counter`, issue #371, and `crabshop-counter`, issue #370, and Osaka's `okonomiyaki-in-counter*`, issue #472, and `shateki-in-counter`, issue #474, and `shogi-in-desk`, issue #473, and Shinsekai's gyoza izakaya's `gyoza-in-counter*`, issue #471, and Kanazawa's `whisky-in-counter`, issue #477, and the Asahikawa bookshop's `bookshop-in-counter`, issue #478, and Asakusa's `nakamise-in-counter`, issue #479, and Kyu-Karuizawa Ginza's `karuizawa-bakery-in-counter` / `karuizawa-jam-in-counter` / `karuizawa-lounge-in-counter`, issue #562) of a shop floor (`Shop<Town>_<x>_<y>`, `"shopMenu": "souvenirs"` / `"crab"` / `"drugstore"` / `"bar"`, issue #219; `"lounge"`, issue #261; `"omiyage"`, issue #371; `"standbar"` / `"kushikatsu"`, issue #398; `"gyoza"`, issue #471; `"okonomiyaki"`, issue #472; `"shateki"`, issue #474; `"shogi"`, issue #473; `"whisky"`, issue #477; `"books"`, issue #478) | that list — OMIYAGE (Asahikawa's woodcraft, Karuizawa's jam shop and Asakusa's two Nakamise halls): Green Tea, Ramune, Melon Pan; SAPPORO OMIYAGE (Tanukikoji's souvenir shop): Shiroi Biscuit, Butter Sand, Melon Jelly; CRAB SHOP (Tanukikoji's crab shop and Osaka's crab house, `ShopOsaka_30_16`): its own seafood, items with `where: 'crab'` (Crab Bento ¥880, Sushi ¥560, Grilled Squid ¥420, Kaisen Don ¥1100, issue #370); DRUGSTORE: Zone Energy, Green Tea, Canned Coffee, Ukon Tonic; KARAOKE BAR (Susukino's karaoke bar): Highball, Nama Beer, Edamame; LOUNGE (Kyu-Karuizawa Ginza's cocktail lounge): Highball, Vodka Redbull, Nama Beer; STAND BAR (Asahikawa's sake bar and Osaka's tachinomi, `ShopOsaka_41_37`): Highball, Nama Beer, Edamame, Karaage; KUSHIKATSU (Shinsekai's kushikatsu counter, `ShopOsaka_6_37`): Highball, Nama Beer, Edamame, Karaage; SHATEKI (Shinsekai's shooting gallery, `ShopOsaka_39_37`): Zone Energy, Ramune, Melon Pan; SHOGI PARLOUR (Shinsekai's shogi parlour, `ShopOsaka_10_37`, the keeper's desk): Green Tea, Canned Coffee, Onigiri; OKONOMIYAKI (Osaka's okonomiyaki house, `ShopOsaka_19_16`, any length of its counter): Nama Beer, Highball, Ramune, Edamame; WHISKY BAR (Kanazawa's whisky bar, from a stool or the counter's east end): Highball; USED BOOKS (Heiwa-dori's bookshop, `ShopAsahikawa_17_9`): items with `where: 'books'`, Used Paperback ¥300, Road Atlas ¥650, Manga Vol. 1 ¥420, each `permanent` (bought once and kept, read from Items for its line, no effect, no energy, not counted by Taste Tester); no stamp, buys no fish |
| a counter of Susukino's ramen alley in Sapporo (`susukino-ramen-stall-a*` / `-b*`, any cell of the counter, bumped from the alley or from its middle stool, issue #219, #367) | `ramen` — RAMEN ALLEY: Miso Ramen (eaten there), Nama Beer, Edamame, Karaage; no stamp, buys no fish |
| the counter (`ramenya-in-counter`, any of its six cells) of the ramen bars, Asahikawa's three, Toyama's and Osaka's (`ShopAsahikawa_5_13`, `ShopAsahikawa_7_13`, `ShopAsahikawa_9_13`, `ShopToyama_28_14`, `ShopOsaka_45_37`, `"shopMenu": "ramenya"`, reached only from one of its six stools, issues #367, #398, #441, #443, #524) | `ramenya` — RAMEN SHOP: Shoyu Ramen (eaten there), Nama Beer, Karaage; no stamp, buys no fish |
| the counter of CoCo Ichibanya in Osaka (`coco-in-counter*`, the full width of `CocoOsaka1`, `"shopMenu": "curry"`, reached only from its stools; `tools/generate_coco.py`, issue #376) | `curry` — COCO ICHIBANYA: Katsu Curry, Cheese Curry, Level 6 Curry (all eaten there); no stamp, buys no fish |
| the low table of a Higashi Chaya teahouse in Kanazawa (`chaya-in-table*`, `ShopKanazawa_5_18, ShopKanazawa_9_18, ShopKanazawa_13_18, ShopKanazawa_17_18`, `"shopMenu": "teahouse"`; `tools/generate_houses.py` CHAYA, issue #475) | `teahouse` — TEAHOUSE: Green Tea; no stamp, buys no fish. The hearth (`chaya-in-ro`), the gold screen (`chaya-in-byobu`) and the shamisen (`chaya-in-shamisen`) say a line; the tea shelf and the lamp do nothing; the cushions are seats (#488) |
| a ramen yatai on Fukuoka's river street (`yatai-ramen*`, any cell of it, bumped from the promenade or from its middle stool, issue #367; the yakitori and oden carts sell nothing) | `yatai` — YATAI: Tonkotsu Ramen (eaten there), Nama Beer, Edamame; no stamp, buys no fish |
| the counter of MOS Burger in Osaka, or any of its five tables, bumped from the floor or from the chair you sit on (`mos-in-counter*` / `mos-in-table*`; `tools/generate_mos.py`, issue #377) | `mos` — MOS BURGER: MOS Burger, Teriyaki Burger, Rice Burger (eaten there), Green Tea, Canned Coffee; no stamp, buys no fish |
| the checkout of every Don Quijote (`don-takote-till*`, `"shopMenu": "discount"`, issues #373, #430) | `discount` — DON QUIJOTE: Green Tea, Canned Coffee, Melon Pan, Dagashi (sold nowhere else), Fishing Rod, Bicycle; still a store, so a purchase stamps the card, and it buys fish. Its gondolas and racks (`don-takote-goods-*`), bargain wagons (`don-takote-wagon`), pallets (`don-takote-pallet`) and patrol lamps (`don-takote-beacon`) say a line; the baskets, banners, stickers and posters do nothing |
| three shopfronts of an underground arcade (`chika-shop-bakery*` / `-kissa*` / `-bar*`, any cell of the front, `tools/generate_chikagai.py`) | `bakery` — BAKERY: Melon Pan, Nikuman, Canned Coffee; `kissa` — KISSATEN: Canned Coffee, Green Tea, Melon Pan; `standbar` — STAND BAR: Highball, Nama Beer, Edamame, Karaage; no stamp, buys no fish |
| a 7-Eleven's drinks coolers (`office-fridge`) and coffee machine (`konbini-coffee`) | `drinks` — the drinks only |
| a 7-Eleven's open chillers (`konbini-chiller-a` / `-b`) and its snack, noodle and bread shelf blocks (`konbini-gondola-snacks` / `-noodles` / `-bread`) | `snacks` — the food only |
| the rest of a 7-Eleven, or of a Family Mart: the same kit (issues #221, #374) | the dispenser on the back wall (`konbini-water`) pours a cup of water; the wall clock (`konbini-wall-clock`, bumped from the floor under it) opens Time Travel; the cash machine, the copier, the magazine rack, the ice-cream chest and the sundries shelf block (`konbini-gondola-daily`) say a line; the baskets and the plain wall do nothing |
| an office floor up a tower (`Office<Town>_<x>_<y>`, issue #551) | the water cooler (`office-watercooler`) pours a cup of water; the beer fridge (`openplan-beer-fridge`), the kitchenette (`home-kitchen`, only here: silent in the homes), a window (`openplan-window-*`) and the ping-pong table (`openplan-pingpong`) say a line; the desks' computers are the job (Career); nothing is sold |
| `izakaya-in-bar` (the bar, any cell of it, bumped from between the stools) in a room with `"shopMenu": "izakaya"` | `izakaya` — items with `where: 'izakaya'` |
| the rest of the Izakaya (issue #286) | the wall clock (`izakaya-in-wall-clock`, bumped from the floor under it) opens Time Travel; the menu strips (`izakaya-in-wall-menu`) say a line; the back bar, the tables, the lanterns and the casks do nothing |

- A generated shop floor's counter is its till. Where a clerk stands behind it (issues #466 and #528, fourteen shops: Shop
  floors in `landmarks-and-towns.md`), they tend it (#540): a bump on the clerk or the counter is their line in the
  toast and the list, one thing.
- **Every till inside a room has staff** (#540), who tend it the same way: the konbini clerk in the nook, a
  cashier behind each Don Quijote's checkout (`generate_discount_stores.py`), MOS Burger's crew member, CoCo's cook
  and the pub's, the distillery's and the Izakaya's bartender, tour guide and master on the back wall's lower row
  behind their counter (`generate_coco.py`, `generate_pub.py`, `generate_distillery.py`, `generate_izakaya.py`,
  kept beside any blog visitor by `roomgen.with_staff`), and the shop floors' cooks, bartenders, keepers and
  servers (`landmarks-and-towns.md`). Vending machines, the konbini's self-service shelves and coolers, the
  station kiosks, the airports' bars, the Chikagai's shops and the street stalls (yatai, Susukino's ramen
  stalls, the snow festival's drinks) have nobody: the stalls and kiosks are drawn whole with the space behind
  their counter inside the sprite, and staffing them would mean cutting that art. `tools/tests/extras.test.js`
  holds the list.
- A "konbini" is any room with `interior: true` and `shopEnabled !== false` — the
  7-Eleven interiors and the Don Quijote discount stores (below). The
  Izakaya is `shopEnabled: false` + `shopMenu: "izakaya"` (set in
  `tools/generate_izakaya.py`): its shelves and tables stay furniture, only the bar
  sells, and the drinking game's `triggerCells` are checked first so they never
  open a menu.
- **Where the Izakaya is** (issue #68): in Tokyo, in Market - the red townhouse in the
  south-west corner of the temple precinct, west of the big torii (house front at Market
  `(6..8, 37)`). The door is `(7,37)`, entered from the paving at `(7,38)`, and a red
  lantern stands either side of the house (feet at `(5,37)` and `(9,37)`) - the only
  house on the row with a pair. Both exit mats (`Izakaya (9,13)` / `(10,13)`) land on
  `(7,38)`. It used to be behind the lakeside farmhouse of Inaka, a made-up town that is
  deleted (issue #68). `tools/generate_izakaya.py` owns the interior, the door it opens in Market
  (collider off, hidden transporter, replaced in place) and the two lanterns, the way
  `generate_konbinis.py` owns a 7-Eleven's door; Market is otherwise a ported map.
  The house's two ad boards are its sign: their `signage` spots carry `"ad"` — `ad-wide-03`
  (飲み放題, all you can drink) at `(6,36)` and `ad-square-01` (酒) at `(8,36)` — and a spot
  with an `ad` always shows that one, where every other board draws a random ad of its shape
  on each visit (`RoomManager.adFor`). The generator's `SIGNS` owns the pins; the keys are the
  pool's own (`assets/ads/manifest.json`, numbered in `generate_ads.py` `SPECS` order: a unit
  test ties the two keys to those two specs).
  The opponents at the table (Damian; Bailey when you play as Damian) are fixtures
  kept from the room as it stands. Tests: `tools/tests/izakaya.test.js`.
- **What the Izakaya is drawn with** (issue #286): its own kit, the 15 `izakaya-in-*`
  sprites that `tools/generate_izakaya_art.py` draws in the house look (timber boards, a
  two-row plaster and timber back wall with three menu strips and a pendulum clock, a back
  bar of bottles, the 6-cell bar on `(11..16, 5)`, low tables, hung paper lanterns, sake
  casks); the stools are `izakaya-stool`. No `office-*` sprite is in it but the void. It is
  `lanternLight`: at night the room dims and the six hung lanterns glow, as the pub's lamps do.
- **Vending machines are solid down to their foot** (issue #101). A machine is a cabinet
  tile over a foot tile (`*-vending-machine-top*` over `-bottom` / `-base*`; the tall ones
  are a 1x2 cabinet sprite over a base), and the foot is only the last 14-18px of the
  cabinet - with the foot cell walkable the player stood on the machine's lower half. Both
  the foot and the cabinet cell above it collide (the empty top cell of a tall machine
  stays walk-behind); the vending rule matches both tiles, so the bump that opens the shop
  is on the foot, from the cell in front - which must be walkable and lead somewhere (issue
  #137: lint error `vending-no-front`; the roof-top row 27 in front of Market's (22,26) and
  (23,26) is a walk-behind strip for that, the roof is solid from row 28). The
  `vending-white` / `vending-red` prefabs carry both colliders; `node tools/play.js lint`
  fails a room with `vending-walkable` otherwise, and `python3 tools/seal_vending.py [Room ...] [--dry-run]` repairs room data
  (it refuses to seal a cell holding a transporter or a dated NPC). The same goes for the fixtures
  INSIDE a store (issue #152): a shelf or cooler is bumped from the cell below it, so lint fails with
  `shop-no-front` when any column of a konbini / Don Quijote shelf or cooler has no walkable cell under
  it that the door leads to (the till, against the front wall, needs any reachable side), and with
  `shop-sealed-floor` when a store has bare floor the door does not lead to (issue #182: a corner
  water dispenser once stood a row below the back wall and boxed in the cell above it; nothing in a
  7-Eleven stands off the wall like that now, and `generate_konbinis.py` refuses a plan that leaves
  floor the door does not reach: `Interior.room()` in `tools/interiors.py`, for every interior on it).
  `play.js check` reports every room's lint errors too (`WorldModel.lintProblems`, issue #178), so a
  store cut off from its door shows up there as `KonbiniMarket_38_23: lint shop-no-front: ...`.
  `check` exits 1 when it lists any problem, like `lint` (issue #188), so a script or CI step can gate on it.
  The Tokyo city has no open cell that cannot be walked to (issue #196): the yard behind the Tokyo
  shrine hall, the floor under Market's wing roofs and the odd cell boxed in by bushes or lanterns carry
  a `gk_blank` collider, so nothing can place anyone there (unit-tested on the stitched city). Lint's
  `stray-collision` skips a bare collider that no walkable cell touches, which is what those are.
  `generate_konbinis.py` lays a 7-Eleven out like a Pokémon Mart (issue #221): everything that sells
  from its front stands against the back wall or is a shelf block with an aisle below it, the till is
  a nook in a back corner, and the bottom row is open but for the baskets and the magazines by the
  door - see "Konbini interiors" in `landmarks-and-towns.md`. Keep NPC spots and
  door arrivals off the cell in front of a machine's cabinet.
- **Don Quijote** (issue #91): every `discount-store` facade has a shop floor -
  `DonTakoteMarket_48_29`, `DonTakoteOsaka_15_16`, `DonTakoteSapporo_18_18` (HUD: `Don Quijote | Osaka`, name `Don Quijote · Osaka`; the room's
  `shopTitle: "DON QUIJOTE"` titles the till's list instead of `KONBINI` - `Shop.titleFor`), built
  by `tools/generate_discount_stores.py [Host ...]` on the konbini pattern. 27x19 room, one
  fixed box (so a town generator can wire its door without running it first): the facade's own
  sign on a gold back wall papered with posters, and one loud floor for every store (issue #430),
  laid from the text grids `PLAN` and `OVER`: goods two rows deep along aisles one cell wide, a spine
  down the middle splitting the shop into two wings, six kinds of gondola (`don-takote-goods-snacks` /
  `-home` / `-toys` / `-beauty` / `-drinks` / `-party`), racks to the ceiling (`don-takote-goods-tower`,
  1x2, solid on both cells), pallets of tea, bargain wagons (`don-takote-wagon`: not `-bin`, which the
  lint reads as a rubbish bin), red patrol lamps (`don-takote-beacon`), one checkout (`don-takote-till`)
  and baskets by the three-cell door mat; sale banners (`don-takote-banner-sale` / `-yasui`, on `Tops`,
  laid on the two cells of goods behind an aisle and drawn in their lower half, strings to the ceiling, so
  they hang over the aisle and no one can stand behind one) hang over the aisles, stickers (`don-takote-sticker`, `Over Floor`) lie on them, and posters
  (`don-takote-poster-geki` / `-tokka`, 2x2) cover the back wall. About 87 of the 190 floor cells are
  free. What is seeded per store (host + door cell) is whether the plan is mirrored and how the six shelf
  kinds are turned, so no two stores are the same picture. Every piece is drawn by
  `tools/generate_discount_art.py` in the house look (`tools/house_look.py`); only the sign's lettering
  is taken from the facade sprite, as a mask (Pillow, no font needed). The room has
  `shopMenu: "discount"`, so the checkout opens the chain's one list (above) and the goods are flavour;
  it is `neonLight`, so the glow spots its sign, posters, lamps, wagons and till declare
  (`spriteMetadata` `glow`, `src/utils/Glows.js`) pulse and flicker at every hour under a light dimming
  grade (`DayNight.NEON`). The room keys (`DonTakote<Host>_<x>_<y>`, the door cell, issue #531: a stamp card is saved by them) and the sprite
  keys (`don-takote-*`) keep the parody name the store had until #442; the name a player reads is Don Quijote.
  **Doors**: `generate_osaka.py` and `generate_sapporo.py` stamp the facade with
  `seal=False` and add `don.door_transporter(host, door)` themselves, so regenerating the
  town keeps the shop open; Market is ported, so `generate_discount_stores.py` lifts the
  one door collider and adds the transporter there (and does the same, idempotently, for
  the generated hosts). The cell in front of the door must be free - the script asserts it.
  A new host: stamp the facade, add the host to `ALL_HOSTS`, run the script, then
  `config_to_tiled.py` for the store room and the host.
- **Catalogue**: `Shop.DEFAULT_ITEMS` (or `config.json` `shop.items`, which replaces
  it wholesale). Each item: `id` (a save-file key — don't rename), `name`, `price`,
  `where` (`vending`, `counter`, or a venue id: `izakaya`, `crab`, `omiyage`, `drugstore`, `books`), `category` (`drink` | `food` | `gear`), `desc`, `icon`, and `effect` or
  `permanent`, and optionally `eatIn: true` (below), on a drink `music: <track>` (a `Music.TRACKS` key played
  while its effect lasts, #579: `discotek` on Zone Energy and Vodka Redbull, `drunk` on Highball, Nama Beer and
  Spritz; "Music" in `voice.md`) or, on gear, `ride: { speed, sprite }` (the Bicycle, below). Keep `desc` truthful (and at most 66
  characters, the width of the panel: `career.test.js` holds it) — the use toast is generated from the `effect`
  numbers by `effectSummary()`, so the two are read side by side. The fish
  (`category: 'fish'`, see below) are appended to whichever catalogue is in use.
- **Eaten where it is sold** (`eatIn: true`, issue #367): an item served at the counter, never
  carried. Its row reads `×1` and `[ order & eat ]` (no `[ buy ]`, the hint `ENTER order & eat`:
  `Shop.buyLabels`), `maxQty` is 1, and ENTER, SHIFT+ENTER or a click buys one and eats it there
  through the same `use()` path as "buy & use now" (`Shop.eatsIn`): money, toast, energy, effect,
  achievements, the gulp. It never rests in `items`, so the Items screen never shows it. Any venue
  that lists one serves it. The three bowls of ramen are the first; each is the first row of its
  list and sold at one venue only:

  | id | where | price | effect (5 min) |
  |---|---|---|---|
  | `miso-ramen` | `ramen` (Susukino's stalls) | ¥950 | speed +20% |
  | `shoyu-ramen` | `ramenya` (the ramen shops of Asahikawa, Toyama and Osaka) | ¥900 | speed +15%, work clock +8s |
  | `tonkotsu-ramen` | `yatai` (Fukuoka's ramen yatai) | ¥850 | steady, showdown winnings +50% |

  All three are food with `energy: 100` and the `bowl` icon shape, and `slurp: true` (issue #445,
  `Shop.slurps`): ordering one closes the list, and instead of the gulp the bowl is slurped at the counter,
  about 2.7 s (`src/Slurp.js`): a bowl appears on the counter, the player leans in, slurps three times as it
  goes down, wolfs the rest and sits back, still on the stool and free to walk. Ordered standing at a stall or
  a yatai, the player slides onto its stool first; with no stool to eat on it is gulped as before. Money,
  energy, the effect, the toast and the save are all done at the order, exactly as for any eat-in item. The
  direction keys do nothing while it plays; the menu and the HUD work. The curries and burgers are not
  slurped: the gulp, and the list stays open. CoCo Ichibanya's three curries
  (issue #376) are the second set, all at `curry` (the room `CocoOsaka1`), food with `energy: 100` and the
  `plate` icon shape:

  | id | where | price | effect |
  |---|---|---|---|
  | `katsu-curry` | `curry` | ¥1,050 | work clock +10s, speed +10% (5 min) |
  | `cheese-curry` | `curry` | ¥900 | steady, fishing strike window +50% (5 min) |
  | `level-6-curry` | `curry` | ¥950 | speed +40%, 15% wobble (3 min; blog post 625) |

  All three are food with `energy: 100` and the `bowl` icon shape. MOS Burger's three (issue #377) come
  next, all sold at `mos` only and eaten in, with the `burger` icon shape and a 4 min effect:

  | id | where | price | energy | effect (4 min) |
  |---|---|---|---|---|
  | `mos-burger` | `mos` (MOS Burger, Osaka) | ¥480 | 80 | speed +15% |
  | `teriyaki-burger` | `mos` | ¥460 | 80 | work clock +6s |
  | `rice-burger` | `mos` | ¥520 | 90 | steady |

  Arbory Afloat's two are sold at `afloat` only, carried like anything else, at Melbourne prices: the `spritz`
  (drink, ¥1,800, energy 5, speed +40% and 10% wobble for 60s, the `glass` shape in orange) and the `pizza`
  (food, ¥2,600, energy 80, steady for 3 min, the `pizza` icon shape drawn for it).

  The restaurant's chairs are seats (`Seats.js`), so you sit, press towards the table and order there.
  A new eat-in item (#376 or #377)
  needs only the flag, a venue that lists it and, if it is eaten sitting, seats in front of what
  opens the venue (a `Seats` row with `at`, or a `SHOP_LAYOUTS` entry for a generated shop floor).
- **Icons** (`src/ItemIcons.js`, issue #82): every item has a 16x16 pixel icon, shown
  at 2x on a small slot square in the buy / sell lists, the Items screen and the HUD
  effect chips. They are drawn in code, data-first: `icon: { shape, colors }` names
  a pixel map in `ItemIcons.SHAPES` (16 strings of 16 characters: `.` transparent,
  `o` outline, `w` white, `e` silver, `k` grey, and the item's own `a` body / `b`
  shade / `c` `d` accents) and fills in its colours. An item with no `icon` gets
  `ItemIcons.DEFAULTS[category]`. Textures are made once, keyed `item-<id>`.
  **Real art needs no code change**: drop `<id>.png` in `assets/items/` and list the
  id in `assets/items/manifest.json` — it is preloaded under the same key and
  `ItemIcons.ensure()` only draws what is missing (see `assets/items/README.md`).
  `node tools/test_game.js` checks every item has a distinct, well-formed icon; look
  at new ones in a list before shipping them — the panels are dark, which is what
  the slot square is for. Tanukikoji's four (issue #371) brought `biscuit` (Shiroi Biscuit), `jelly`
  (Melon Jelly) and `tonic` (Ukon Tonic); Butter Sand is the first item drawn with `box`.
- **Effects are additive buffs only** (the energy meter below is separate, and the only
  thing it ever takes away is the sprint). The keys an `effect` may carry are listed in `Shop.EFFECT_KINDS`:
  `speed`, `scramble`, `steady` (read by `InputHandler` via `movementModifier()`),
  `fishBite`, `fishWindow`, `fishLuck` (read by `Fishing` via `shop.buff(key)`),
  `headStart`, `prizeBonus` (read by `DrinkingGame`, locked in when a round
  starts; Bailey mirrors the head start, so his +10 gimmick survives),
  `focus` (seconds on the work clock, read by `Career`, locked in when a shift
  starts; Canned Coffee carries 5), plus `secs`.
  To add a new kind: add it to `EFFECT_KINDS` with a `describe`, then read it with
  `shop.buff('key')` where it applies.
- **Slots**: one `drink` effect and one `food` effect at a time (`Shop.SLOTS`, slot
  = the item's category). The same item refreshes its timer; a different item in
  the slot replaces it and the toast says which. Active effects show as chips
  under the right end of the HUD bar with the time left, and in the Items screen.
- **Buying**: ↑/↓ pick, ←/→ quantity (1-9, capped by the wallet), ENTER/SPACE buy,
  SHIFT+ENTER/SPACE "buy & use now" (touch: hold the sprint pill and tap A; mouse:
  the `‹ ›`, `[ buy ]` and `[ buy & use now ]` buttons; an eat-in row has one way, `[ order & eat ]`). Buy-list rows do NOT select on
  hover (the stepper sits under them, so a mouse heading for it would drag the
  selection down): a click/tap picks a row, clicking the picked row buys it. Rows
  show `have ×N` and dim the price you cannot afford. Hint lines switch to A / B /
  sprint wording when touch controls are on (`Hints.text`). No extra key bindings.
- Expired effects are queued in `shop.woreOff` and toasted ("X wore off") by the
  250ms chip timer once no other toast or shop overlay is up, so the message is
  never lost. Against Bailey the showdown banner says he matches the head start.
- **Fish are items** (issue #83). `Fishing.CATCHES` is the one table: `id`, `name`,
  `odds`, `value`, plus `desc`, `icon` and `grilled` (an effect). `Shop.fishItems()`
  turns every catch worth something into a catalogue item (`category: 'fish'`,
  `sell: value`, `effect: grilled`, `effectName: 'Grilled <name>'`, sold nowhere).
  A landed fish goes into the bag through `shop.addCatch(c)` — the wallet is not
  touched — and the toast says what it was, that it is in the bag and what it sells
  for. A catch worth nothing (the old boot) is thrown back with a toast and never
  becomes an item. `shop.caught` counts landings per species and feeds the
  **Big Catch** achievement (`AchievementManager.fishingProgress()`: land a rare
  fish, `Fishing.isRare` = worth `Fishing.RARE_VALUE` or more).
- **Selling**: a venue with `buys: true` in `Shop.VENUES` (the konbini `counter`, the
  `izakaya` bar — not vending machines or the shelves) gets one more row under its
  items, `sell your catch ›`. ENTER on it flips the same panel to the SELL list (the
  fish held, their price, ←/→ quantity up to what is held, ENTER sells, the row
  `‹ back to the menu` returns); `shop.mode` is `'buy'` or `'sell'` and
  `refreshStock()` rebuilds the list for it. A venue with `grills: true` (the
  izakaya) also offers SHIFT+ENTER / `[ grill & eat ]`: one fish is eaten for its
  `grilled` effect in the FOOD slot. A raw fish cannot be used from the Items screen
  (the toast says where to take it). `Shop.sellValue(item, qty)` is the price; items
  without `sell` are worth nothing, so a shop never buys its own stock back. No new
  key bindings.
- **Save blob** `localStorage.gamev2_shop`:
  `{ v: 4, money, items: {id: count}, effects: {drink|food: {id, until}}, used: {id: count}, caught: {id: count},
  energy, stamps: {place: 1}, hints: {low: 1} }`
  (a stamp is saved by room key; `Shop.load` moves one saved under an old key to its new one through
  `config.json` `roomRenames`, `Stamps.renamed`, issue #531),
  plus `rally: { got: { <stamp id>: count }, last: { <stamp id>: 'YYYY-MM-DD' } }` once a stamp of the stamp
  rally has been taken (#561, `Rally.clean`; below),
  plus `omikuji: {date, i}` once a fortune has been drawn at a shrine or in the temple's fortune drawers (one field for both: `ShrineVisit`, see "Shrine worship
  halls" in `landmarks-and-towns.md`; `Shop.omikujiOf` drops anything that is not one). The wallet also pays
  the shrine's offering (¥5; the temple's box and a pagoda's are the same offering) and fortune (¥100): neither is a purchase, so neither feeds the energy meter
  nor stamps the Stamp Card. And `guestbook: {date, n}` once the palace's visitors' book has been signed
  (`PalaceVisit`, see "The palace's audience hall" there; `Shop.guestbookOf`): the day it was last signed and
  how many times in all. And `career: { job, jobs: { <id>: {merged, shifts, earned} } }` once the reception
  desk of a tower lobby has signed you on (`Career`, see "Career" below): `job` is the job held and `jobs` a
  record for every job ever taken (lifetime tickets merged, shifts worked and yen earned in it).
  `Shop.careerOf` keeps every whole record of a job in `Career.JOBS` and drops anything else (an unknown job, a
  record without a usable `merged`), so a dented field is no job, never a crash; a held `job` with no record
  falls to the first job kept. A save from before #459 has one record, `{merged, shifts, earned}`: it loads as
  the Software Engineer's and is written in the new shape on the next save (`v` stays 4).
  And `riding: '<item id>'` while a bicycle is ridden (see "The Bicycle" below; it loads only for an owned
  item with a `ride`, else as not riding).
  All four fields are absent until used, and a blob without them loads and saves unchanged.
  `until` is an absolute epoch-ms expiry, so buffs survive reloads and room changes
  and lapse on time; on load it is clamped to the item's own duration and effects
  for unknown items are dropped. Older blobs load as-is and are rewritten as v4 on
  the next save: the issue #12 one (`{money, items}`), v2 (no `caught`, no fish) and v3
  (no `energy`: the meter starts full, as it does for a new player; no `stamps`, no `hints`)
  — the wallet is never changed by loading.
  `used` counts consumption and feeds two achievements in
  `AchievementManager.consumptionProgress()`: **Taste Tester** (use every
  consumable: 22 of them since the bowls of ramen, issue #367, which need Sapporo, Asahikawa, Osaka and Fukuoka,
  Tanukikoji's tonic and three sweets, issue #371, and MOS Burger's three, issue #377, and CoCo Ichibanya's three curries, issue #376, which need Osaka) and **Regular Customer** (25 uses), both listed in the Achievements
  overlay.
- Test hook: `scene.shop.clockOffset` (ms) fast-forwards the shop's clock so a
  test can expire a buff without waiting.
- **Nomikai showdown stake** (`src/DrinkingGame.js`, issue #84). The ready screen has
  a stake row from `DrinkingGame.STAKES` — `FRIENDLY` (stake 0, wins ¥100 on the
  house), `SMALL TAB` (¥500) and `BIG TAB` (¥2,000), each `{ id, label, stake,
  winnings }` — picked with ←/→ (A/D, the touch d-pad) or a click/tap. A stake the
  wallet does not cover is greyed and cannot be picked — trying to (→ or a tap) toasts
  what it needs and what the wallet holds; the last pick is remembered
  while it is still affordable. The line under it says what is at risk and what the
  pool is. Money moves like this, and nowhere else: the stake leaves the wallet in
  `begin()`; a win pays `DrinkingGame.pool(option, prizeBonus)` = stake +
  winnings × bonus (so Karaage's +50% applies to the winnings, never the stake); a
  draw returns the stake; a loss pays nothing more, so it costs exactly the stake;
  ESC mid-round (`leave()`) forfeits the stake with a toast; ESC on the ready screen
  or the result costs nothing. The result screen leaves on ENTER / ESC, and on
  SPACE (the touch A button) once `DrinkingGame.RESULT_GRACE_MS` has passed, so the
  last mashes of a round do not dismiss it. The effect hooks are unchanged (`headStart` and
  `prizeBonus` are locked in when the round starts) and so is the Bailey rule: when
  the player is Damian, Bailey mirrors every press and the head start and wins by
  his ten bonus gulps, so any stake put up against him is lost.
- **The Bicycle** (issue #438, `src/Bicycle.js`): gear, ¥4,800, bought once at any konbini `counter`
  (tills, station and airport kiosks) and at every Don Quijote; nobody starts with one. Its catalogue row carries
  `ride: { speed: 1.5, sprite: 'bicycle-blue_0_0' }`.
  - **On and off** is using it from Items (`Shop.toggleRide`, called from `use()` for any item with a `ride`):
    `shop.riding` flips between its id and `null`, is saved, and a toast says which. Nothing is used up and
    `used` does not count it. Its Items row reads `riding` (green) or `parked` (grey). No new key.
  - **Mounted** this frame is one rule, `Bicycle.isMounted`: riding, the room not `interior` (`Bicycle.indoors`;
    a stitched city counts as outdoors), not on a seat (the cell stepped from or to, as Seating reads), the
    player's sprite shown (a streetcar hides it) and not on a train. So a konbini, a bench, a train and a tram
    take you off it and you are back on afterwards without a trip to Items. Station platforms are outdoors.
  - **Speed**: while mounted, `Shop.movementModifier` multiplies every step by `ride.speed` (`Shop.rideSpeed`),
    on top of the sprint and any drink or food; it works on an empty meter. A cell ridden costs the energy a
    cell walked does.
  - **The picture** (`scene.bicycle`, updated in `GameScene.update` between `updateCharacterDepths()` and
    `seating.update()`): one image following the player, half a depth step behind them (in front for the front
    view). Left and right are `ride.sprite` (flipped for left), pushed `Bicycle.LEAD` px ahead so its saddle is
    under the rider; down and up are `bicycle-ride-front` / `bicycle-ride-back`, 64x64 canvas textures drawn
    once from `Bicycle.SHAPES` (2px blocks, the pack sprite's colours, `Bicycle.PALETTE`). Seating lifts the
    rider `Bicycle.LIFT` px onto the saddle.
  - **A second one** (`bicycle-orange_0_0` exists) is a catalogue row with its own `id`, `icon` and
    `ride.sprite`, and a `VENUES` list entry; the front and back views would want a palette per bicycle.
- `node tools/test_game.js` covers the pure parts of all of this without a browser:
  icons, sell values, catches into the bag, save migration, stake / pool maths and a
  whole stubbed round at every stake (win, lose, draw, walk-out, vs Bailey).

### Career: a job in the office towers (issue #226)

A way to earn that is not fishing: a software job in the office towers, hired in the lobby and worked
upstairs at an office desk (`src/Career.js`; the lobbies and office floors are in "Tower lobbies" in
`landmarks-and-towns.md`). Code only: the desk, the lifts and the office computers were already there,
in every tower, and a tower built later has the job without an edit. One go at it is a
**shift**, in the code, the copy and here - never a sprint, because SHIFT sprints.

- **The loop**: bump the **reception desk**, or the receptionist who tends it (#540: their line in the toast
  as it opens), and it asks which job you would like (#459): the Career
  overlay opens on its `desk` screen, one row a job (`Career.desk`: its name, and its title and tickets
  if you have held it, or what it starts as if not), the cursor on the job held. ↑/↓ (the d-pad) move
  it, SPACE/ENTER (A) take the job, a click or tap on a row takes that one at once, ESC (B) leaves with
  nothing changed. Taking a job is `Career.signOn(career, id)`: the first time it starts a record at
  zero beside any others and toasts the hire line (`Staff pass: Design Intern. Take the lift up and sit at a
  computer.`); every other time it goes back to that job's record as it was left and toasts its status
  (`Career.status`). Nothing is ever reset; taking the job you already hold saves nothing. The saved
  `career` is the staff pass. **Every tower lift asks which floor** (#452): a bump on the lobby's
  right-hand lift and a step into the doors of its left one or the office's (`RoomManager.checkTransporter`
  hands the door to `Career.boardLift`) both end in `Career.callLift`. Without the pass, on the lobby, a toast
  points at the desk and nothing opens; upstairs the lift answers anyone, so nobody is shut in. Otherwise
  the overlay opens on its `lift` screen, a 560-wide panel (`LIFT`, `which floor?`): one row a floor of the
  tower (`RoomManager.liftFloors`), top floor first, named `2F  Office`, `1F  Lobby` (`Career.floorName`),
  the floor you are on greyed and marked `· you are here`, the cursor on the first floor you are not on.
  ↑/↓ (the d-pad) move it, SPACE/ENTER (A) or a click or tap on a row go there (`Career.go`: an ordinary
  door fade to the floor's lift stop, `RoomManager.liftStop`), ESC (B) leaves. Leaving, or choosing the
  floor you are on, does nothing. A step into the doors leaves you standing in the doorway with the list up.
  **No shift starts at a lift: the office computer does** (#454). Every desk of an office floor is an
  `office-desk-computer`, with an office chair facing it on the cell below. A bump on it is
  `Career.computer(career, seated)`, `seated` being whether the player is on a seat (`RoomManager.seatAt`;
  in an office the only seat beside a desk is its own chair): without the pass a toast points at the
  reception desk downstairs; with it, standing (from behind the screen, or beside the desk), a toast says to
  sit down; sitting on the chair, `Career.clockOn()` opens the shift's ready screen, its one way in. So
  walk onto a chair and press ↑ (the d-pad's ▲); a key held from the floor below a chair sits you down and
  then bumps the desk, so it sits and logs on in one go. The building directory says who is hiring. All
  four are rules in `Interactions.RULES` (the desk, the lift and the computer in group `career`, kinds
  `desk`, `lift` and `computer`; the directory is still `flavour`).
  One answer per bump: a key held against the desk is the same bump until it is let go
  (`ShrineVisit.fresh` / `.held`, the offering box's rule). The lift's bump waits while the overlay is
  open (`Career.hold`): left with the lift's direction still down, it is not opened again. A step into the
  doors is remembered as a bump on the cell ahead (`Career.boardLift`), so the key that walked in, held on
  against the lift's back wall, does not open the list again either.
- **A shift** is `Career.TICKETS` (5) tickets against a clock. In the row game (the Engineer's and the
  Architect's) a ticket is a commit line (`Career.TICKET_NAMES`, five different ones a shift) and a row of
  arrows (`Career.sequence`: never three the same running); press them in order with the arrows, WASD or the d-pad. A wrong press
  flashes BUILD FAILED and the row starts again, which costs time and nothing else. Every ticket
  merged pays the level's `pay`; all five before the clock runs out is a **clean shift**, which ends
  there and pays the level's `bonus` on top. ESC clocks off and keeps what was merged; so does the
  clock running out. The money reaches the wallet once, when the shift ends (`Career.settle`, one
  `shop.save()`), and nothing is saved while it runs. It costs nothing to start and nothing to fail:
  no energy, no stake.
- **The jobs** (`Career.JOBS`, in the desk's order): **Software Engineer** (floor `engineering`, the
  ladder `Career.LEVELS` below), **Designer** (`design`: Design Intern, Junior Designer, Designer, Senior
  Designer, Lead Designer, Art Director) and **Software Architect** (`architecture`: Trainee Architect,
  Junior Architect, Architect, Senior Architect, Principal Architect, Chief Architect). The Engineer
  types arrow rows; the Designer lines up layouts (below) and the Architect fixes diagrams (see "The
  Software Architect's shift" below). A `Career.JOBS` row's `game` says which: none is the row,
  `'layout'` the Designer's grid, `'diagram'` the Architect's board. Each job's
  record is its own: a shift pays into the record of the job held, locked in as it starts with the
  level (`Career.recordOf`, `Career.booked`).
- **The ladder** (a job's `levels`; `Career.levelOf(merged, levels)` is the row, `Career.next` the
  promotion ahead). Lifetime tickets merged in that job decide its title; the title is locked in as a
  shift starts, so a promotion earned mid-shift shows on the result (`PROMOTED: ...`) and pays from the
  next one. The engineer's:

  | Title | from tickets | row | clock | a ticket | clean bonus | a clean shift |
  |---|---|---|---|---|---|---|
  | Intern | 0 | 3 | 20 s | ¥10 | ¥30 | ¥80 |
  | Junior Engineer | 10 | 4 | 20 s | ¥20 | ¥50 | ¥150 |
  | Engineer | 25 | 5 | 25 s | ¥35 | ¥75 | ¥250 |
  | Senior Engineer | 50 | 6 | 30 s | ¥55 | ¥100 | ¥375 |
  | Staff Engineer | 90 | 7 | 35 s | ¥80 | ¥125 | ¥525 |
  | Principal Engineer | 150 | 8 | 40 s | ¥110 | ¥200 | ¥750 |

  The other two have the same thresholds, rows and clocks, and a clean shift pays the same at each
  step (¥80 to ¥750); what differs is the split between the ticket and the clean bonus:

  | step | Designer: a ticket / bonus | Architect: a ticket / bonus |
  |---|---|---|
  | 1 | ¥8 / ¥40 | ¥12 / ¥20 |
  | 2 | ¥16 / ¥70 | ¥24 / ¥30 |
  | 3 | ¥30 / ¥100 | ¥40 / ¥50 |
  | 4 | ¥45 / ¥150 | ¥62 / ¥65 |
  | 5 | ¥65 / ¥200 | ¥90 / ¥75 |
  | 6 | ¥90 / ¥300 | ¥125 / ¥125 |

  The Designer is paid mostly for the clean shift, the Architect mostly by the ticket: a shift that runs
  out of clock pays most as an Architect and least as a Designer.

- **The clock** is one second an arrow, never under twenty: `Career.clockMs(len, focus)` =
  max(`MIN_CLOCK_MS`, `TICKETS` x `len` x `ARROW_MS`) + `focus` seconds. Every level asks the same
  pace; what gets harder is how much a miss throws away. **Canned Coffee** adds 5 s (the `focus`
  effect kind, beside its speed; locked in as the shift starts, and the ready screen says so).
- **Judging** is on directions, not keys, and is one pure function, `Career.press(seq, at, dirs,
  held)`, where `dirs` went down this frame and `held` were down already:
  1. no direction: nothing;
  2. more than two, or two opposite ones: a miss (slapping every key is not an answer; a
     perpendicular pair is what the d-pad sends for a touch on a diagonal);
  3. the one wanted is among them: a step, and the last step of a row merges the ticket;
  4. the arrow just typed is still held and every direction is across it: nothing (a thumb rolling
     off the arrow it pressed into the next diagonal - the d-pad sends a keydown for it and it was
     never a press);
  5. anything else: a miss.

  All the overlay's keys are read in one place, every frame it is up (`Career.read`, the only
  `JustDown` in the file), so no press outlives its screen (#220): an arrow tapped on the ready
  screen is not the first press of the shift, and the SPACE that starts one is not read again.
- **The Designer's shift** (#460) is the same shift, clock and pay with a game of its own: a ticket is
  a layout, a 5 x 3 grid (`DesignerLayout.COLS`, `ROWS`) with a yellow block and one to three guides.
  The guide wanted is lit white (the arrow row's "wanted" box), the ones after it are grey and the ones
  snapped green; they are not numbered, as only the lit one matters. The arrows, WASD or the d-pad move
  the block a cell a press (the edge stops it); SPACE / ENTER (A) snaps it. On the lit guide that
  snaps it, and the last one merges the ticket (MERGED, as in the row); anywhere else, a guide already
  snapped or a later one included, it flashes **MISALIGNED**, the block goes back to its start and
  every guide comes off: time lost, nothing else. Only a snap can miss, so the game is "get there, then
  commit", and any shortest way does. ESC (B) clocks off.

  A layout costs exactly the presses of the level's row: `targets` guides and `steps` moves along
  the shortest way through them (`DesignerLayout.SHAPES`), with `targets + steps = len`, so the clock,
  the pay and the balance below hold press for press:

  | row (`len`) | guides | steps |
  |---|---|---|
  | 3 | 1 | 2 |
  | 4 | 1 | 3 |
  | 5 | 2 | 3 |
  | 6 | 2 | 4 |
  | 7 | 3 | 4 |
  | 8 | 3 | 5 |

  Generation (`DesignerLayout.shift` / `layout`) has no retries: each leg (steps between guides) is
  one, the steps left over each added to a leg at random, the start is any cell, and each guide is a
  cell exactly its leg on from the one before that is not a guide already (every cell of the grid has
  two or more at each distance 1 to 3). A frame's directions go through `DesignerLayout.step(layout,
  dirs, held)`, which moves the block one cell at most, so the d-pad never costs a step it did not mean:
  1. no direction: nothing;
  2. more than two, or two opposite ones: nothing (slapping every key moves nothing);
  3. one of them brings the block nearer the lit guide: the first that does (a touch on a diagonal
     moves one cell, the useful way);
  4. two, and neither helps: nothing;
  5. one that does not help, with a direction across it held: nothing (a thumb rolling round the pad);
  6. anything else: that one (the block may wander).

  A snap and a step in one frame count in the order in which the snap scores: on the lit guide the
  snap first, then the step toward the next; off it the step first, then the snap
  (`DesignerLayout.frame`). The rules are pure functions in `src/DesignerLayout.js` (with
  `DesignerLayout.solve`, the inputs that finish a layout, for the tests and the browser run); the
  overlay is `Career.actLayout` and `Career.paintLayout`, branched from `act` and `paintRow` when the
  shift has a `layout`. To tune it, change `SHAPES` (a pin in the tests holds `targets + steps === len`:
  lower `steps` with a reason there) or `TICKET_NAMES`; leave the clock, which the Engineer shares.
  Tests: `tools/tests/career-designer.test.js` (generation under any rand, the worked examples, the
  six rules, snap and frame, every layout solved in `len` presses), the Designer's overlay cases in
  `career.test.js` (a clean shift, MISALIGNED, ESC, the clock, no press outliving its screen, the
  hints), and the browser regression's `career-designer` (a whole shift with real keys, a wrong snap)
  and `phone-landscape-designer` (a ticket on the d-pad with a thumb rolled into a diagonal, A, B).
- **Balance**, by the model the ladder was priced from: a clean shift is `5 x len` presses, at 3 a
  second on a keyboard or 1.5 a second with a thumb on the d-pad, plus 2 s for the result and ready
  screens.

  | Title | a clean shift | keyboard | thumb | per minute, keyboard | per minute, thumb |
  |---|---|---|---|---|---|
  | Intern | ¥80 | 7 s | 12 s | about ¥700 | about ¥400 |
  | Junior Engineer | ¥150 | 9 s | 15 s | about ¥1,050 | about ¥600 |
  | Engineer | ¥250 | 10 s | 19 s | about ¥1,450 | about ¥800 |
  | Senior Engineer | ¥375 | 12 s | 22 s | about ¥1,900 | about ¥1,000 |
  | Staff Engineer | ¥525 | 14 s | 25 s | about ¥2,300 | about ¥1,250 |
  | Principal Engineer | ¥750 | 15 s | 29 s | about ¥2,900 | about ¥1,550 |

  The whole ladder is 150 tickets: 30 clean shifts, about 6 minutes on a keyboard and 11 with a
  thumb, and ¥11,160 earned on the way up. For scale: a FRIENDLY nomikai round is about ¥300 a
  minute, fishing about ¥2,500 a minute once you are at a pond with bait, and a BIG TAB win ¥2,000
  for a 15 s round with ¥2,000 at risk. So an Intern earns more than the free round and less than
  half of fishing, and only a Principal on a keyboard passes it. Pay per key press rises with
  every step, with and without the bonus, so a promotion is never a pay cut; `career.test.js` holds
  the table to that and pins its two ends and the ¥11,160. A clean shift pays the same in every job, so
  the table holds for all three; only the split differs. A Designer's layout is `len` presses too, so
  the table holds for it press for press.
- **Where it shows**: the menu's **Career** row (`GameScene.showCareer`, the achievements
  overlay's panel, as the Stamp Card is) - before you are hired, the towns with a tower that is
  hiring (`Career.where(config)`: every room with a `lobby`, named by its town); after, the job held,
  its title, tickets merged, shifts worked, yen earned, what is left to the next title and its whole
  ladder with your step picked out. Two achievements (`AchievementManager.careerProgress()`, listed in
  the Achievements overlay): **First Paycheck** (merge a ticket, in any job) and **Principal Engineer**
  (reach the top of the engineer's ladder, whatever job is held), toasted once from the shift that
  earns them.
- **Phones**: the row is at most 8 arrows of `Career.CELL` (56) canvas px, 448 of the panel's 760;
  the Designer's grid is 5 x 3 cells of `DesignerLayout.CELL` (48), 240 x 144, on the row's spot, its
  lines 2 px so they survive the overlay drawn smaller; every hint goes through `Hints.text` (`d-pad to
  choose    A to take the job    B to leave`, `d-pad to choose    A to go    B to leave`, `A to start    B to leave`,
  `d-pad to type    B to clock off`, and the Designer's `d-pad to move    A to snap    B to clock off`).
- **To add a job**: a row in `Career.JOBS` (`id`, `name`, `floor`, `levels`), its ladder on the same
  thresholds and rows with a clean shift paying the same (`career.test.js` holds every job to the
  invariants). The desk lists it, `Shop.careerOf` keeps its record, and the lift, the shift and the
  Career card read it from the job held. A job's own game instead of the arrows is a `game` on its
  row and a branch in `Career`'s `begin`, `act`, `paint` and `paintRow`; the Architect's is described
  below. To take the job out again, the list is at the top of `src/Career.js`.
- Tests: `tools/tests/career.test.js` (the three ladders and the balance model, the desk's choice
  and its records - kept apart, never reset by a re-pick - the clock, the five judging rules, the key
  reader, whole stubbed shifts - clean, a miss, clocked off, time up, promoted, a designer's - the save
  blob and the old single record read as the engineer's, the coffee, the card, the achievements, every
  lobby's desk and lifts in the world model, the lift's list - `Career.lift` on made-up floors, every
  tower's floors and stops, a bump and a step in with and without the pass, the held key, the lift only
  ever opening the list - the computer: `Career.computer`'s three answers, a bump with and without the pass,
  standing and seated, the held key, and every office's twelve desks sat at from their chairs in the world
  model);
  `tools/tests/office-floor.test.js` (`liftStop` / `liftFloors`, the walk up and down every tower with
  `takeLift`, the survey's lift lines); the browser regression's `career-desk` (the choice with
  real keys), `career-shift` (the floor list with real keys, up to the office and back by its walked-into
  lift, the computer without the pass and bumped standing, a whole shift sat at an office desk, and back
  down by the lift), `career-designer` and `career-architect` (a shift each, sat at a desk), `menu-entries`
  (the Career card) and `phone-landscape-touch` (the desk on the d-pad and A and B, the list on the d-pad, B
  and a tapped row, the d-pad onto a chair and ▲ on its computer, a ticket typed on the d-pad, a thumb rolled
  into a diagonal, B clocks off), with `phone-landscape-designer` and `phone-landscape-architect` sitting
  down the same way. The harness's `__t.workstation()` finds the desk.

#### The Software Architect's shift: a diagram to fix (issues #461, #490, #491)

The Architect's job plays its own game, `src/ArchitectDiagram.js` (pure rules, no Phaser), in the same
Career overlay: the same ready screen, clock, ticket counter, pay, bonus, result and single save.

- **A ticket** is a **spec** (boxes, each a kind like `api` or `db`, and the links between them) and a
  **board** that draws it nearly right. The overlay draws the spec small and grey on the left and the
  board on the right in the same cells (the ticket's `plan`, where each box was grown), so a defect is a
  difference you can see. The board is a 4 x 3 grid with a cursor, and under it a **tray** of boxes
  still to place. A defect is one of three: a link of the spec not drawn, a link drawn that the spec
  does not have, or a box still in the tray (its one link not drawn). How big a ticket is follows the
  level's row length (`ArchitectDiagram.SHAPES`): 3 boxes and 1 defect (a missing link) for a Trainee,
  up to 7 boxes and 2 defects of any kind for a Chief Architect. A shift's five tickets are all
  different, and generation never retries.
- **The moves**: the arrows move the cursor; the action key (`ArchitectDiagram.act`) depends on what is
  under the cursor and what is held:

  | held | under the cursor | the action key |
  |---|---|---|
  | nothing | a box | holds it (drawn gold) |
  | nothing | an empty cell | places the tray's next box there and holds it (nothing with the tray empty) |
  | a box | the same box | lets it go |
  | a box | another box | draws the link between them, or cuts it if it is drawn |
  | a box | an empty cell | moves the box there |

  The ticket is **judged** after every change (`ArchitectDiagram.judge`): the same boxes and the same
  links as the spec, wherever the boxes stand. A match merges the ticket, flashes MERGED and brings the
  next one.
- **Nothing is a miss.** A wrong link costs the presses it takes to cut it again and nothing else. The
  line under the board (`ArchitectDiagram.progress`) says how far it has got: `4 of 5 drawn`, and
  `· 1 too many` while a link the spec does not have is drawn.
- **The clock, pay and bonus** are the shift's own: `Career.clockMs` for the level's `len` (20 s to
  40 s, a coffee's seconds on top), the Architect's ladder above (¥12 a ticket and ¥20 for a clean
  shift as a Trainee). Five merges before the clock is a clean shift and pays the bonus; the clock
  running out or ESC pays the tickets merged and no bonus. The wallet is written once, as the shift
  ends.
- **Keys and touch**: arrows / WASD (the d-pad) move the cursor, SPACE / ENTER (A) acts, ESC (B) clocks
  off; still read only in `Career.read`. A click or tap on a board cell moves the cursor there and acts
  (`ArchitectDiagram.tap`), so a link is two taps; one invisible rectangle a cell takes it, as the
  desk's rows do. One frame of keys goes through `ArchitectDiagram.frame`: the cursor steps from
  `ArchitectDiagram.steps(dirs, held, pad)`, then the action key, so a step and SPACE on one frame act
  on the new cell. `steps`:
  1. no direction: none;
  2. more than two, or two opposite ones: none;
  3. on the touch pad (`Hints.touch`), a direction pressed while one across it is still held is
     dropped: a thumb rolling round the pad. On a keyboard it counts (fast typing overlaps keys);
  4. what is left: one step, or two for a perpendicular pair (a diagonal on the d-pad moves the
     cursor diagonally).

  The hint is `arrows to move    SPACE or click two boxes to link or cut    ESC to clock off`
  (`d-pad to move    A or tap two boxes to link or cut    B to clock off` on the touch pad); the ready
  screen's rules line is `ArchitectDiagram.RULES`, which names no key.
- **Pace**: a one-defect ticket takes at most 6 inputs with the keys (`ArchitectDiagram.solve`, the
  reference player) and two taps for a missing link; a two-defect one at most 18. `career-architect.test.js`
  holds a shift to at most 2 inputs a second of its clock. The Balance table above is the arrow
  game's times; a clean shift pays the same here.
- **Layout**: in the 760 x 490 panel, the spec at `Career.SPEC` (68 x 44 a cell, 272 x 132) with the
  clock and MERGED under it, the board at `Career.BOARD` (88 x 64 a cell, 352 x 192: about 59 x 43 CSS
  px on an 844 x 390 phone, 43 x 31 in portrait), the tray under the board and the progress line under
  both.
- **To tune it**: `ArchitectDiagram.SHAPES` (boxes, defects and the kinds of defect for each row
  length). Leave the clock and the ladder, which every job shares.
- Tests: `tools/tests/career-architect.test.js` (the rules: generation, the plan, the moves, `steps`,
  `frame`, `tap`, `progress`, the pace), the architect's cases in `tools/tests/career.test.js` (a
  clean shift, a wrong link, the touch pad, taps on cells, ESC and the clock, no press outliving its
  screen), and the browser regression's `career-architect` (a whole shift with real keys and a mouse
  click, then the clock running out) and `phone-landscape-architect` (taps on the board, the d-pad and
  A, a thumb rolled into a diagonal, B clocks off).

### The stamp rally (#561)

Japan's eki stamps: every station has a stamp stand on its concourse (`trains-and-stations.md`) and each
landmark of `config.json` `rally.landmarks` (`{ id, room, sprite, label, ja }`: Tokyo Tower, Tsutenkaku,
Fukuoka Tower, Todai-ji, Himeji, Okayama and Hikone castles, Shirakawa-go, Zuihoden, the Sapporo Clock Tower
and the Akarenga) a fixture you already bump (its `sprite`, in its `room`). A bump takes one of that place's
stamp, once a **real** day (`todayIso()`, not the game date), so coming back another day gives a duplicate
(`src/Rally.js`: `stamps`, `collect`, `at`, `bump`, called from `GameScene.checkNPCInteraction` before the
flavour lines, which a landmark's fixture then says only once its stamp is taken). The toast says a new
stamp, a duplicate (×n), or at a stand that today's is taken. Rally stamps are kept in the shop blob's `rally`,
pay nothing and are not the store card's stamps (they never count towards `Stamps.MILESTONES`), so they can
never become yen. **Menu → Stamp Card**'s second page (←/→, or a tap on the arrows) is the **stamp book**: a
ring for each place, inked with its Japanese name once its stamp is held, ×n on a duplicate. On the online
site duplicates are swapped face to face (`online.md`, Swapping stamps); a swap is `Rally.swap`, which only
ever gives away a stamp held twice or more. Also online, food and drink you carry can be given to a player
next to you, five a day (`online.md`, Gifts); nothing with a sell price can be, so gifts never become yen.

### Energy and the stamp card (issue #209)

A reason to stop at a konbini or a vending machine every few minutes, that never punishes. The rules
are pure functions in `src/Energy.js` (`Energy`, `Stamps`); `Shop` holds the state in its save blob,
draws the meter and pays the rewards; tests are `tools/tests/energy.test.js`.

**Energy** is a 0-100 meter. A new player and a save from before the meter start full.

| | |
|---|---|
| Drain | `Energy.CELLS` = 1800 cells of walking empty a full meter (`Energy.stepCost()` = 100/1800 a cell). A walked cell is 200 ms, so that is **6 minutes of walking, 3 of pure sprinting** (a sprint, or a speed drink, covers more cells a second and so drains faster by the clock). Standing, talking, menus, mini-games and train rides cost nothing; a bump that does not move you costs nothing (`InputHandler.handlePlayerMovement` calls `shop.walked()` only when the step started). |
| Well fed, `>= Energy.WELL_FED` (70) | sprint is x`Energy.WELL_FED_SPRINT` (2.25) instead of x2. Meter green. |
| Normal | sprint x2. Meter amber. |
| Low, `<= Energy.LOW` (25) | nothing changes; the meter is red. The first time ever it gets here a hint is toasted (`Energy.HINT`, remembered in the save as `hints.low`). |
| Peckish, 0 | **SHIFT / the sprint pill does nothing** and a toast says so (`Energy.PECKISH`, every time the meter empties, and again - at most once per `Energy.REMIND_MS`, 10 s - whenever sprint is held while walking on an empty meter: `Shop.sprintHeld`, so a save loaded at zero is told too). The touch sprint pill is dimmed with a dashed border while the meter is empty (`tc-nosprint` on the touch root, set by `Shop.updateEffectChip`; not while a shop list is open, where the pill is SHIFT). Walking speed is unchanged, speed drinks still work, and nothing else is ever blocked: you can walk, talk, shop, fish, play the drinking game and ride trains on an empty meter. |

- **Refilling**: using any food or drink adds its `energy` (`Energy.valueOf(item)`; the use toast ends
  `· energy +N`, the buy list and the Items screen show `energy +N` on the row). Food fills, a soft
  drink tops up, alcohol hardly counts:

  | Item | energy | | Item | energy |
  |---|---|---|---|---|
  | a bowl of ramen (all three), Kaisen Don, a plate of curry (all three) | 100 | | | |
  | Crab Bento, Rice Burger | 90 | | MOS Burger, Teriyaki Burger, Pizza | 80 |
  | Sushi | 55 | | | |
  | Nikuman, Karaage | 60 | | Zone Energy | 30 |
  | a grilled fish, Grilled Squid | 50 | | Canned Coffee, Ramune | 20 |
  | Onigiri, Butter Sand | 45 | | Green Tea, Ukon Tonic | 15 |
  | Melon Pan | 40 | | Vodka Redbull | 10 |
  | Shiroi Biscuit | 35 | | Highball, Nama Beer, Spritz | 5 |
  | Edamame, Melon Jelly, Dagashi | 30 | | | |

  An item in a config catalogue with no `energy` gets `Energy.DEFAULTS[category]`. Gear gives none.
  Buying does not fill the meter; eating does (so SHIFT+ENTER "buy & use now" is the quick way).
- **The meter** is on the HUD layer at the right end just under the bar, first in the stack the
  effect chips are in (`Shop.drawMeter`, `Shop.METER`): an onigiri and `Energy.SEGMENTS` (5)
  segments on a dark backdrop, as tall as a chip. It is not part of the bar, so the bar's one row
  (desktop, landscape phone) and two rows (portrait) are as they were. Tapping the onigiri opens Items.
- **Lines wait their turn**: the hint, the peckish line and a stamp earned by "buy & use now" go
  into `shop.notices` and are toasted by the same 250 ms timer as "X wore off", never over another
  toast or an open list. Eating or a cup of water drops a queued peckish line.
- **A toast is one line, except where a phone cannot show that line at 10 CSS px** (#220): `Shop.toast`
  breaks a message too long for the gap between a small landscape phone's touch controls into even
  lines (`Shop.toastLines`, asked of `uiScale.floatWidth`; the toast's font, padding and height above
  the bottom edge are `Shop.TOAST`). At 667x375 that is any message of more than 81 characters: the
  energy hint, the "not that thirsty" water line, a fish's sell line, the longer shrine lines. The
  peckish line fits on one. `shop.toastText()` returns the message as it was said, without the line
  breaks. See [hud-input-touch.md](hud-input-touch.md).
- **The safety net** (a player cannot be left unable to eat): an empty meter costs only the sprint;
  a 7-Eleven's **water dispenser** (`konbini-water`, the `water` rule in `Interactions.js`; every
  7-Eleven has one on its back wall, issue #221), and the water cooler on every tower's office floor
  (`office-watercooler`, the `water` rule with `room: 'office'`, issue #551), gives a free cup on a bump, `+Energy.WATER` (20)
  up to `Energy.WATER_CAP` (40) - enough to sprint again, never enough to be well fed; the
  cheapest thing sold is a ¥160 Green Tea; and money comes back from the stamp card, a friendly
  nomikai round (¥100, no stake) and selling fish.
- **Debug**: debug mode's `fast hunger` checkbox multiplies the drain by `Energy.DEBUG_FACTOR` (30;
  `shop.energyDrain`). It is not saved.

**The stamp card** (menu -> Stamp Card, `GameScene.showStampCard`; it is the achievements overlay's
kind of panel and closes the same way). Buying anything stamps the place, once:

- a store - any konbini or Don Quijote, by room key (`Stamps.isStore`, the same test as
  `Interactions`' konbini; the till and the shelves both count);
- the vending machines of an area - `vending:<room>`, the district underfoot in the stitched city
  (so Market's machines are one stamp, Park's another);
- the izakaya bar gives no stamp.

A room that is renamed takes its stamp along: `Shop.load` reads the saved card through `config.json`
`roomRenames` (`Stamps.renamed`, the chain rule of `AchievementManager.renamedKey`; `vending:<room>` too),
and the next save writes the new keys (issue #531).

The card lists every store from config (`Stamps.stores(config)`), so a new town's konbini is on it
with no code change. Rewards are paid when the count of stamps reaches a milestone
(`Stamps.MILESTONES`; stamps only add up, so there is no "claimed" record) and the purchase toast
says so:

| Stamps | Reward |
|---|---|
| 2 | ¥200 back |
| 5 | a free Onigiri |
| 8 | ¥500 back |
| 12 | ¥1,000 back and a free Nikuman |

**Konbini Pilgrim** (`AchievementManager.stampProgress()`, listed in the Achievements overlay) is a
stamp from every store in config; vending areas do not count towards it.
