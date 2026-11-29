# Don Quijote: the store's real name, and the penguin (#442)

Checked against `origin/master` at `7708d3c2`; paths are under `gamev2/` unless they start with `docs/workshop`.

## Context

The discount store behind every `discount-store` facade (Market, Osaka, Sapporo) is the game's stand-in for
Don Quijote. It was deliberately not the real thing: the name is the invented Dan Takote (ダン・タコーテ, #430),
the mascot a red octopus, the tagline an invented `なんでも激安  24h` (pictures on the ticket:
`442-before-signs.png`). The owner wants the real one, "the same one in japan, with the penguin too", spelled
the Japanese way, and says they never asked for fake names.

Outcome: everywhere a player, or the blog pipeline's placement model, reads the store's name it is
**Don Quijote** (the chain's own romanisation), `DON QUIJOTE` over the checkout's list, and **ドン・キホーテ**
on the street sign and the sign indoors, in ink on the yellow board with the chain's tagline 驚安の殿堂 under
it. The mascot on both signs and on the wall card is the chain's blue penguin in its red nightcap.

## Approach

**The name changes, the identifiers do not** (as in #430, and as the sizing comment says). Kept: the room keys
`DonTakote<Host>` (a stamp card is saved by room key: `gamev2_shop.stamps.DonTakoteOsaka`), the sprite keys
`don-takote-*` (`tilePalette` is positional, the PNGs are named by key), the file names
(`don-takote.test.js`, `generate_discount_*.py`), and `docs/workshop/*` (history). No save data changes.

**The signs keep their build, three things on them change.** The board stays what #346 and #313 drew (steel
housing, gold face, marquee bulbs, blue band; house look, pack colours, the game's PixelMplus12): this ticket
asks for the name and the mascot, not a redraw. On it:

1. the name is `ドン・キホーテ` (81 px of ink where `ダン・タコーテ` had 82: it fits and stays centred), set in
   ink with a gold shadow instead of blue with an ink shadow: the chain's black on yellow;
2. the band reads `驚安の殿堂`, the chain's own tagline (59 px; the font has all five glyphs), instead of the
   invented one. #430 kept 驚安 out only because the store was not to be the real one;
3. the octopus is a penguin, hand-set as a pixmap (`house_look.pixmap`, as the octopus is): blue, a white face
   and belly, a red nightcap with a white brim and bobble, orange beak and feet. One drawing serves the
   facade and the sign indoors; a smaller one the wall card. No letter on the cap: at 20 px it is noise.

The sign indoors already takes its lettering from the facade sprite as a mask, so it follows once the tools
are re-run in order; only its mascot and one clipped row need code.

Nothing was built. Checked by a quick command: the text widths above, that the font sets all of
`驚安の殿堂ドン・キホーテ`, the sign's colour count, and the two pixmaps below drawn alone to see that they read
as a penguin (`442-design-penguin-sketch.png` on the ticket). The signs themselves are for the implementer to
look at.

## Changes

### 1. The name: a replace in strings, comments, test names and docs

`Dan Takote` -> `Don Quijote` (and `Dan Takotes` -> `Don Quijotes`), `DAN TAKOTE` -> `DON QUIJOTE`,
`dan takote` -> `don quijote` (test names), `ダン・タコーテ` -> `ドン・キホーテ`, in:

- **What a player reads**: `tools/generate_discount_stores.py` (`NAME, TITLE = 'Don Quijote', 'DON QUIJOTE'`,
  and the docstring); `src/Shop.js` (`VENUES.discount.title: 'DON QUIJOTE'`, three comments).
- **What the placement model reads**: `tools/blog_to_npc.py` `LANDMARKS` (`'the Don Quijote discount store'`);
  `tools/districts.py` (three descriptions); `tools/rehearse_blog.py` (one spot id). The label sorts where the
  old one did in each district's `spots` (before `the Dotonbori arch`).
- **Comments**: `src/DayNight.js`, `src/utils/Interactions.js`, `src/utils/NpcStates.js`,
  `tools/generate_office_art.py`, `tools/check_generators.py`, `tools/generate_discount_art.py`.
- **Tests** (strings and names): `tools/test_blog_to_npc.py`, `tools/tests/don-takote.test.js`,
  `shop.test.js`, `shop-art.test.js`, `house-look.test.js`, `hud-phone-layout.test.js`, `energy.test.js`,
  `map-data.test.js`, `office-art.test.js`, `osaka.test.js`.
- **Docs**: `CLAUDE.md` (the index row), `docs/shop-and-economy.md`, `buildings-and-street-props.md`,
  `landmarks-and-towns.md`, `generators-and-checks.md`, `hud-input-touch.md`, `maps-and-rooms.md`,
  `fonts-and-japanese.md`, `blog-pipeline.md`.

Three places break the name over a line and one still has the spelling before #430; fix them by hand:
`tools/generate_devhouses.py:13` ("beside Don / Takote"), `tools/test_blog_to_npc.py:1281`,
`docs/buildings-and-street-props.md:154`.

Lines that describe the store as a parody are reworded, not just replaced:

- `tools/extract_city.py`: the docstring (lines 10-12: "under its yellow sign", no "parody"; lines 31-34: the
  sign is the real chain's by the owner's decision in #442, ドン・キホーテ, its penguin and 驚安の殿堂, drawn here
  in the house look; drop "carries no real branding"), `store_sign`'s docstring.
- `tools/generate_discount_art.py`: the docstring (the card is "the penguin on gold"; "the penguin" where it
  lists what is drawn).
- `tools/make_prefabs.py:174` (`# the discount store (Don Quijote): its sign drawn over the facade`),
  `tools/generate_osaka.py:178` (`ドン・キホーテ - Dotonbori's Don Quijote`).
- `tools/generate_osaka_art.py:3741`: drop "(Dan Takote's is a small red one on a sign)"; the rest of that
  note is about Osaka's own fronts and stays.
- `docs/buildings-and-street-props.md`: the table row (`discount-store` (Don Quijote)), and the bullet at line
  43: the store is the real chain by the owner's decision (#442), unlike the ad pool; what the sign shows now.
- `docs/shop-and-economy.md:119`: the keys `DonTakote<Host>` and `don-takote-*` keep the parody name the
  store had until #442; the name a player reads is Don Quijote. `don-takote.test.js`'s header says the same.

Done when, from the repository root, both print nothing:

```bash
grep -rnE "D[ao]n Takote|DAN TAKOTE|dan takote|タコーテ|^\s*Takote" gamev2 --exclude-dir=node_modules
grep -rnil octopus gamev2/tools/extract_city.py gamev2/tools/generate_discount_art.py gamev2/tools/tests/shop-art.test.js gamev2/docs/buildings-and-street-props.md
```

### 2. `tools/extract_city.py`: the street sign

```python
SIGN = dict(text='ドン・キホーテ', sub='驚安の殿堂')
# the penguin in its red nightcap, one character a pixel (house_look.pixmap): H h R the cap lit, base and
# shaded; W w white and its shade; B b d the blue lit, base and shaded; k the eyes; O o the beak and feet
PENGUIN = ['........HHhh........',
           '......HHhhhhhR......',
           '.....HhhhhhhhhRR.WW.',
           '....HhhhhhhhhhhRRWWw',
           '...WWWWWWWWWWWWWwWw.',
           '...wWWWWWWWWWWWww...',
           '..BBbbbbbbbbbbbbdd..',
           '.BBbbWWWbbbbWWWbbdd.',
           '.BbbWWWWWbbWWWWWbbd.',
           '.BbWWkkWWWWWWkkWWbd.',
           '.BbWWkkWWOOWWkkWWbd.',
           '.BbWWWWWOOOOWWWWWbd.',
           '.BbbWWWWWooWWWWWbbd.',
           'BBbbbWWWWWWWWWWbbbdd',
           'BbdbbWWWWWWWWWWbbdbd',
           'Bd.bbWWWWWWWWWwbb.dd',
           '...bbbWWWWWWWwwbd...',
           '...dbbbWWWWWwwbbd...',
           '....dbbbbbbbbbdd....',
           '...OOOOo....OOOOo...',
           '...ooooo....ooooo...']
```

In `store_sign`:

- the mascot's colours: `H, h, R` = `red` 3, 2, 1; `W` = `cream` 3; `w` = `steel` 5; `B, b, d` = `blue` 3, 2, 1;
  `k` = `hl.INK`; `O, o` = `orange` 3, 2. Stamped and outlined exactly as the octopus is (rename `octo`).
- the name: `for colour, dy in ((hl.tone('gold', 1), 1), (hl.INK, 0))`. The shadow must not be darker than
  `gold` 1: `generate_discount_art.lettering()` reads the name as the pixels under luminance 110.
- nothing else moves. The pixmap is a start: tune it by eye, but keep it at most 20 columns (its right edge
  stays left of x 38 of the half-size sign, where `lettering()` starts reading the name) and at most 30 rows.

The sign has 18 colours today and 18 after (two reds out, two oranges in); the test allows 8 to 24.

### 3. `tools/generate_discount_art.py`: the sign indoors and the wall card

- `import house_look as hl` moves to the top; `from extract_city import PENGUIN` (importing it runs nothing).
  Two constants: `ORANGE_HI, ORANGE = rgb('f6a583'), rgb('ce6a42')`.
- `octopus()` goes. In its place:

  ```python
  PENGUIN_SMALL = ['..........WW..',
                   '....HHhh.WWw..',
                   '...HhhhhhhR...',
                   '..WWWWWWWWWw..',
                   '..Bbbbbbbbbd..',
                   '.BbWWWbbWWWbd.',
                   '.BWkWWWWWWkWd.',
                   '.BWWWWOOWWWWd.',
                   '.BbWWWooWWWbd.',
                   'BBbWWWWWWWWbdd',
                   'Bd.bWWWWWWwb.d',
                   '...bWWWWWwwd..',
                   '...dbbbbbbdd..',
                   '..OOOo..OOOo..',
                   '..oooo..oooo..']


  def penguin(im, rows, x, y):
      """The store's penguin (the facade's drawing, or the small one) in this module's tones, edged in navy,
      the edge's top left at (x, y)."""
      colours = dict(H=RED_LIT, h=RED_HI, R=RED, W=WHITE, w=WHITE_LO, B=BLUE_HI, b=BLUE, d=BLUE_LO, k=INK,
                     O=ORANGE_HI, o=ORANGE)
      layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
      layer.alpha_composite(hl.pixmap(rows, colours), (x + 1, y + 1))
      outline(layer, EDGE)
      im.alpha_composite(layer)
  ```
- `sign()`: `penguin(im, PENGUIN, 10, 15)` (x 10..31, y 15..37 of the 160x64 board: under the studs, left of
  the name).
- `pop_sale()`: a blue penguin is lost on the blue card, so the card is the store's yellow with a blue rule:
  `card(GOLD_HI, GOLD_LIT, GOLD, BLUE, BLUE_LO)`, then `penguin(im, PENGUIN_SMALL, 8, 8)` (x 8..23, y 8..24:
  the inside of the card's rule is x 7..24, y 8..24).
- `lettering()` and the band: the facade sets the tagline on rows 50..61 and the hook is read from
  `range(47, 61)`, so its last row is dropped today. That takes the foot off 驚 and 堂. Read
  `range(47, 62)`, and in `sign()` do not draw a hook shade pixel below the band (`y + 1 > 61` is the frame).
- `math` is still used (`_burst`); nothing else in the file changes. `GLOW` and `ON_WALL` are unchanged.

### 4. Regenerated, not hand-edited (from `gamev2/`, in this order)

```bash
python3 tools/extract_city.py                 # the facade's sign
python3 tools/generate_discount_art.py        # the sign indoors (reads the facade), the card
python3 tools/generate_discount_stores.py     # the three rooms' name and shopTitle
python3 tools/districts.py                    # config `districts`: the spot label and the descriptions
python3 tools/config_to_tiled.py DonTakoteMarket DonTakoteOsaka DonTakoteSapporo
python3 tools/make_worldmap.py --pil          # the facade is on the map
node tools/play.js lint DonTakoteMarket DonTakoteOsaka DonTakoteSapporo
python3 tools/house_look.py --sheet /tmp/signs.png --scale 2 assets/sprites/discount-store_0_0.png \
    assets/sprites/don-takote-sign_0_0.png assets/sprites/don-takote-pop-sale_0_0.png     # look at it
```

`git diff --stat` then shows `config.json` (three names, three `shopTitle`s, three district descriptions,
three spot labels; no tile, no key), `discount-store_0_0.png`, `don-takote-sign_0_0.png`,
`don-takote-pop-sale_0_0.png`, and `assets/map` if the map's picture changed. No `.tmj` should change (a room's
name is not in its map); no host room does.

## Data and interfaces

- `config.rooms.DonTakote{Market,Osaka,Sapporo}`: `name` `Don Quijote · <host>` (HUD: `Don Quijote | Osaka`,
  short form `Don Quijote`, 11 characters: it still counts down on both phone bars, whose limits are 13 and
  11), `shopTitle` `DON QUIJOTE`. Keys, layers, transporters unchanged.
- `Shop.VENUES.discount.title` `DON QUIJOTE`. Items, prices and the save blob unchanged.
- Blog spot `the Don Quijote discount store` in `config.districts` of Market, Osaka and Sapporo, and in the
  three descriptions the placement model is offered.
- Three PNGs redrawn at the same sizes, keys, anchors and `depthBias`.

## Tests

`tools/tests/shop-art.test.js`:

- `PALETTE` gains `f6a583` and `ce6a42` (sheet colours: the `orange` ramp of `house_look`).
- The two octopus lines become, with `BLUE = ['588cc6', '425faa', '314b8e']`: in the sign's box
  `(12, 20, 70, 90)` at least 3 of `BLUE` ("the penguin on the sign is lit and shaded"), at least 3 of `RED`
  (its cap) and `fafcfd` (its face); in the card's box `(14, 14, 50, 50)` at least 3 of `BLUE`, at least 2 of
  `RED` and `fafcfd`.

`tools/tests/don-takote.test.js`, one new case, `don quijote: the store goes by its real name and its
penguin (#442)`:

- every store's `name` starts `Don Quijote · ` and its `shopTitle` is `DON QUIJOTE`; `titleFor('discount')`
  is `DON QUIJOTE`;
- `JSON.stringify(config)` matches neither `/D[ao]n Takote/i` nor `タコーテ` (the keys have no space, so they
  pass);
- the districts of Market, Osaka and Sapporo hold `the Don Quijote discount store` in one `spots` list each;
- `tools/extract_city.py` contains `text='ドン・キホーテ'` and `sub='驚安の殿堂'` (the sign is a picture: the
  test cannot read it);
- on `discount-store_0_0.png`, in the box x 16..60, y 34..80 (where the mascot stands), the pixels of
  `5a86de`, `425faa` and `314b8e` together outnumber those of the four reds, and `fafcfd` is there: a blue
  penguin, not a red octopus.

Existing cases change only in the strings of section 1 (`shop.test.js`, `hud-phone-layout.test.js`,
`osaka.test.js`'s sorted spots, `test_blog_to_npc.py`, the rest are names and comments).
`house-look.test.js` holds the new street sign to the sheets' colours, the 2x2 grid and 8 to 24 colours
unedited.

Run, from `gamev2/`: while working `node tools/test_game.js takote shop house-look hud osaka`; before
committing, once each: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
`node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`,
`python3 tools/rehearse_blog.py`, `node tools/browser/regress.js` (it asserts nothing about the store: no
assertion should need a change).

Played in the browser (`node tools/browser/serve.js start`, then `stop`), at 1280x800, 844x390 and 390x844
with `?touch=1`, screenshots to `/work/media/`: the facade in Osaka (13,9), Market (46,22) and Sapporo
(16,11), by day and with `?tod=night`: the sign reads ドン・キホーテ over 驚安の殿堂 and the penguin reads as a
penguin at the game's zoom; in through a door: the HUD says `Don Quijote | <host>`; up to the back wall: the
sign indoors and the penguin card; bump the checkout: the list is titled `DON QUIJOTE`, buy a Dagashi and see
the stamp; the Map; no console errors.

## Risks and open questions

- **A real company's name, mascot and tagline in a public game**: the owner's decision, asked and answered on
  the ticket. Nothing here is copied artwork: the sign is drawn in the game's font and the pack's colours.
- **The tagline** was not asked for by name. It is read as part of "the same one in japan"; if the owner
  wants only the name and the penguin, it is one string back (`SIGN['sub']`).
- **Unverified by eye**: the two pixmaps were looked at alone, not on the board, at the game's zoom or under
  the night grade. The implementer tunes them; the tests fix the colours, the sizes and where the mascot is.
- **The blog pipeline** offers spot labels at run time, so the renamed spot needs no change in `www-jp`; a
  prompt there that quotes the old label would be stale. Not visible from this repository.
- **Other invented names stay.** Every town's art tool says its sign names are look-alikes (ASAHI ZOO, the
  Osaka fronts and their mascots, Sapporo's and Kanazawa's shops). The owner's "I want REAL names" may reach
  further than this store; this ticket changes only the store it names. Reported for a ticket of its own.
- Rooms touched: `DonTakoteMarket`, `DonTakoteOsaka`, `DonTakoteSapporo` (name and `shopTitle` in config
  only) and `config.districts`. The facade sprite changes in Market, Osaka and Sapporo; their room data does
  not.
