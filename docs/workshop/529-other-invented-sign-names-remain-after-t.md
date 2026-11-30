# 529: real names on the signs that copy a real thing

All paths are under `gamev2/`; commands run from `gamev2/`. Coordinates are the art tools' half-size pixels
(32 a cell, y from the top, boxes inclusive). Line numbers are at `ef2edb07`. Read from the code; nothing
was drawn. Checked by a quick command only: the game's font sets every string below, the tools' 5x7 fonts
hold the capitals used, the widths quoted, and the six ad specs render (`529-design-ads.png`). Commit the
implementation as `gamev2: ... (#529)`.

Pictures in `/work/media/`: `529-before-placed.png` (the nine signs a player sees today),
`529-before-unplaced.png` (the five drawn but not on a map, and two that stay), `529-design-ads.png`.

## Context

The town art tools were written to a look-alike rule: "every name and mascot on a sign is invented". The
owner does not want that ("i never asked for fake names. i want REAL names", #442) and has given the rule
for the rest on this ticket:

> If the building/landmark/brand is a direct copy of an existing thing, use the real name. If it is a
> generic made-up brand for a generic product, fine made-up is okay - unless a better, real, product can
> fill in. Say a beer brand is better being a known one.

#442 (Don Quijote) and #485 (the Nikka board) fixed two signs. This ticket applies the rule to every other
sign the art tools and the ad pool draw, and rewrites the rule where the tools and docs state it.

Outcome: a sign that stands in for a famous real one reads the real name (and shows the real mascot where
ours was swapped for an invented one); generic shops keep generic words; the ad pool names known brands
where it imitated one or sells beer and whisky; no tool or doc says "look-alike" any more.

## Approach

**The art changes, nothing else does.** Each sign is redrawn in place in its tool: same sprite key, size,
anchor, door, prefab and palette slot (`tilePalette` is positional; as #442 kept `don-takote-*`, the keys
`osaka-oni-kushikatsu`, `osaka-lucky-idol` keep their old words). No room, map, transporter, room name,
blog spot label or save data changes, so no town is rebuilt and this cannot collide with the map tickets.
The only `config.json` change is one glow colour.

**How each case was decided** (the owner's rule, applied per sign):

- *A direct copy of a real thing* gets the real name, lettered in the tool's own font (PixelMplus12 through
  `house_look.text`, or the tool's 5x7 capitals), in the colours the sprite already has. Nothing is
  imported or traced, as with the Nikka king and the penguin.
- *A mascot that was swapped to avoid the real one*, on a sprite that is on a map, is redrawn as the real
  one (two: the kushikatsu chef and Billiken). Drawings that already are the thing (the crab, the gyoza
  plate, the dragon, the pufferfish) stay.
- *A generic word on a generic shop* (RAMEN, BAR, BOOKS, 牛タン, MALT BAR ...) stays. A made-up name that
  copies nothing in particular stays too (list below).
- *Sprites not on any map yet* get the word change only where it is one lettering call; the Glico board,
  which needs a whole new drawing nobody would see, is left for the ticket that places it.

Room names of the shop floors behind these fronts (`Crab house · Osaka`, `Kushikatsu · Osaka`, ...) are
descriptions, not invented names, and stay: renaming them means a shops rebuild of Osaka and the phone HUD
length table. See open questions.

## Changes

### 1. Signs a player sees today

Regenerate each sprite with its tool; look at it with `--sheet` and in `play.js render`.

| Sprite | Where | Copies | Now | Becomes |
|---|---|---|---|---|
| `zoo-gate_0_0` | `tools/generate_asahikawa_art.py` `zoo_gate` L1910-1915 | Asahiyama Zoo | `ASAHI`, a penguin badge, `ZOO` | `text(d, 'ASAHIYAMA', 7, 29, WHITE, scale=2)` (x 7..112) and `text(d, 'ZOO', 118, 29, LAMP, scale=2)` (x 118..151), inside the white rule at x 4 and 155. The badge (L1912-1915: the `ellipse` lines, the two eyes and the `polygon`) goes: it was an invented mark and there is no room. The bear and penguins on top stay. |
| `osaka-crab-restaurant_0_0` | `tools/generate_osaka_art.py` `crab_restaurant` L777-778 | Kani Doraku, Dotonbori | `カニ` `SEAFOOD` | `dt_spaced(im, 24, 70, 'かに道楽', DT_WHITE, DT_NAVY, 20)` (x 24..104 of the board's 13..114; above the waves, which start at y 85). |
| `osaka-gyoza-izakaya_0_0` | same, `gyoza_izakaya` L1595 | Osaka Ohsho, the Dotonbori store with the giant gyoza | `ＧＹＯＺＡ` | `dt_spaced(im, 33, 87, '大阪王将', DT_WHITE, DT_RED_DK, 16)`. |
| `osaka-dragon-ramen_0_0` | same, `dragon_ramen` L1816-1817 | Kinryu Ramen | `ラーメン` over `RAMEN` | `dt_spaced(im, 20, 58, '金龍', DT_RED_LO, None, 16)` and `hl.text(im, 13, 77, 'ラーメン', DT_RED_LO)`, both on the board's free west half (x 8..66; the claw starts near x 70). The dragon is not redrawn. |
| `osaka-oni-kushikatsu_0_0` | same, `oni` L2597, `oni_kushikatsu` L2666-2668 | Kushikatsu Daruma and its scowling chef | `串カツ` between two stars; a red oni on the roof | Board: `sk_text2(im, 26, 72, '串かつ だるま', SK_WHITE, shadow=SK_RED_DK)` (about 75 px of the face's 11..116); keep the stars only if they clear it by 3 px (x 13 and 107), else drop them. Mascot: section 2. |
| `osaka-lucky-idol_0_0` | same, `lucky_idol` L3037 | Billiken | a gold owl "Fuku-san", plaque `福` | Section 2. |
| `osaka-tsutenkaku_0_0` | same, `tsutenkaku` L2348-2349 | Tsutenkaku's Hitachi neon | `OSAKA` between two stars | `text(d, 'HITACHI', CX - 5, 121, WHITE, 2, vertical=True)` (y 121..230 inside the cyan frame 120..232); delete the two `star(...)` calls, which the letters now cover. |
| `susukino-ramen-gate_0_0` | `tools/generate_sapporo_art.py` `ramen_gate` L1184-1188 | the Ganso Sapporo Ramen Yokocho gate | `ラーメン`, a bowl each side | `spaced(im, 6, 18, 'ラーメン横丁', K_TEXT, None, 14)` (x 6..89 of the gold face 5..90); the two bowls and their steam (the `for x in (9, 76)` loop) go. |
| `sendai-kiln_0_0` | `tools/generate_sendai_art.py` `kiln` L856 | Nikka's Miyagikyo kiln (the game already calls it the Nikka distillery) | `WHISKY` | `'NIKKA'`, centred the same way. |

### 2. Two mascots redrawn (`tools/generate_osaka_art.py`, inside the #427 section)

Both are art by eye: draw, look at `--sheet` and a 4x enlargement, redraw. Rules of the section hold
(`osaka-shinsekai-art.test.js`): rectangles, pixels and pixmaps only (no `.ellipse(`, `.polygon(`,
`.line(`, `math.`), pack colours only, a navy outline, **at most 24 colours a sprite**. Use `sk_ball` /
`sk_limb` as the oni does, or a hand-set `hl.pixmap` as the penguin and the Nikka king are.

**The chef** (replace `oni()` with `chef(im, d, cx, cy)`, same call site, same footprint on the roof:
shoulders on the deck, a fist each side at about `cx ± 40`): Kushikatsu Daruma's angry cook, half-length,
facing you. A white cook's cap where the horns and curls were; a broad face with heavy black brows drawn
down to the nose, glaring eyes, a wide mouth turned down (no fangs); a white coat with a dark placket in
place of the bare shoulders and tiger skin; **a skewer of fried pieces in each fist** (the east one as it
is; the west one replaces the iron club: reuse the same loop mirrored). The sprite is at its 24-colour
cap today, so add no colour: whites from `SK_P_CREAM` (`fafcfd` / `e4cecc` / `be9e8c`), skin from the
ochres it already has (`e3c587` lit, `c6aa71`, `aa775f` shade) with `e78d7b` on the nose and cheeks,
`SK_CHAR` for brows, eyes and mouth. The fronts test also wants lamp gold (`c6a663` + `f3d890`) under 8%
of the sprite: two skewers must stay inside that (make the pieces `SK_OCHRE` tones if they do not).
In `PIECES` change the mascot's glow spot `L(2, 1.0, G_RED, 1.3, 0.3)` to `G_PAPER`: he is white now.
Running the tool writes that into `config.json` `spriteMetadata`.

**Billiken** (rewrite the figure in `lucky_idol()`, keep the stone plinth and red cloth): the seated gold
imp, facing you, about 44 x 56 px with his seat on the cloth (y 63): a pointed head with a small tuft,
pointed ears, slanted eyes that smile, a wide closed grin, a round belly, arms straight down at his sides,
legs straight out towards you so **the soles of both feet face the viewer**, rubbed bright (the highlight
the owl's belly had: `SK_WHITE` / `SK_GOLD_HI`). Gold as the owl was (`SK_P_GOLD`), features in
`SK_CHAR`. No beak, bib, wings or ear tufts. The plaque reads `ビリケン` (45 x 11 px): widen the plinth to
about x 5..58 and the plaque to x 8..55, `hl.text(..., 'ビリケン', SK_RED_DK)` centred. Solid cells and the
glow spot are unchanged.

### 3. Signs drawn but not on a map yet: the word only

| Sprite | Where | Copies | Now | Becomes |
|---|---|---|---|---|
| `osaka-wheel-mall_0_0` | `generate_osaka_art.py` L1514 | HEP FIVE (the red wheel in a mall's roof) | `ＷＨＥＥＬ　ＰＬＡＺＡ` | `ＨＥＰ　ＦＩＶＥ` (same `sf_name` call). |
| `chaya-gold-leaf-shop_0_0` | `tools/generate_kanazawa_art.py` L1688-1689 | Hakuichi, the gold-leaf soft-serve shop | `HAKU` | `hl.text(im, 53, 45, '箔一', H_LAMP, shadow=H_INK)` in place of the two `text` calls (23 x 12 px, centred on x 64 in the face 42..85 x 41..61). `HAKUICHI` in capitals is 47 px: too wide. |
| `sendai-arcade-gate_0_0` | `tools/generate_sendai_town_art.py` L1380-1385 | Clis Road, the tanabata arcade by the station | `KEYAKI`, a diamond each side | `クリスロード` in `SA_GOLD` on a `SA_NAVY` shadow, one PixelMplus12 glyph per 14 px with a 2 px stroke from x 22 (import `spaced` from `generate_sapporo_art`: the file already imports from it); the diamonds go. |
| `sendai-distillery-warehouse_0_0` | same, L2083 | Nikka Miyagikyo | `DISTILLERY` | `'NIKKA'`, centred the same way (`NIKKA WHISKY` is 71 px, the face 62). |
| `fukuoka-lattice-cafe_0_0` | `tools/generate_fukuoka_town_art.py` L2959-2964 | the Starbucks on Dazaifu's approach (the woven facade) | `CAFE` on a 37 px board | `STARBUCKS` (53 px): widen the hung board from x 10..46 to x 10..68 (face 11..67, the east hanger at x 64), `text(d, 'STARBUCKS', 13, 46, W[6])`. Add no colour. |

### 4. The ad pool (`tools/generate_ads.py` `SPECS`)

Same shapes, palettes and order, so file names and `manifest.json` do not change; six boards redraw.

| Line | Now | Becomes | Why |
|---|---|---|---|
| L99 tall | `ビール` / `¥290` | `アサヒ` / `¥290` (mug kept) | a beer is better a known one |
| L104 wide | `カラオケ星` | `カラオケ館` | a real chain fits |
| L105 wide | `電器のヤマ` | `ヤマダ電機` | it imitated Yamada Denki |
| L108 wide | `餃子の王` | `餃子の王将` | it imitated Gyoza no Ohsho (the title is now 5 glyphs: the flame motif drops, as the layout rule says) |
| L116 big | `ストロング` / `祭り開催中` | `ストロング` / `ゼロ -196` | the can imitated Strong Zero |
| L118 big | `ウイスキー` / `バー2F` | `ニッカ` / `ウイスキー` | the game's whisky is Nikka |

The rest (`麺屋一番`, `喫茶ローズ`, `サウナ富士`, `とんかつ勝`, `ノミカイ`, the one-word boards) are generic and
stay. Docstring: say the pool is generic trades in generic words, with real names where a board names a
chain or a drink (#529); keep "no konbini names: reserved for stores you can enter", and the same in the
`claude_specs` prompt.

### 5. What stays, and is said to stay

Write these into the tools' notes (section 6) so the next reader does not ask again:

- Generic words on generic shops, every town: `SAKAGURA`, `KAGU CRAFT`, `BOOKS`, `TICKET`, `YOKOCHO`,
  `OMIYAGE`, `KITA`, `MALT BAR`, `COFFEE`, `PHONO` (the real name does not fit its 9-row board), `AOBA`,
  `ZUNDA`, `CRUISE`, `OKONOMI`, `BOAT`, `GAME`, the tenants of the sign towers, `BEER` / `SAKE` neon.
- Made-up names that copy no one place: `THE OLD OAK` (Fukuoka's pub), `NANIWA DINER`, `NANIWA MARU`,
  `BAR TAKO`. Sendai's samurai-quarter mon and the Jozenji bronze are not names.
- Already the thing, no name needed: the pufferfish lantern, the takoyaki octopus, the Dotonbori wheel.
- **Still a stand-in, on purpose**: `osaka-sprinter-billboard_0_0` (a hurdler where the Glico runner is).
  It is on no map; note in its `PIECES` text that it is to be redrawn as the Glico board when it is placed.
- The temple's great lantern reads 観音 (a generic word, not a made-up name).

### 6. The rule's wording

Reword, do not just delete, so each tool says what it now draws. Done when
`grep -rn -i "look-alike\|no real brand\|not the real\|Fuku-san\|ASAHI ZOO\|WHEEL PLAZA" gamev2/tools gamev2/docs gamev2/src`
prints nothing but this ticket's test file, and every remaining `invented` is one of section 5's.

- `tools/generate_asahikawa_art.py`: docstring L12 and L57-58, `zoo_gate` docstring L1884, `PIECES` L2175,
  manifest note L2352-2354.
- `tools/generate_osaka_art.py`: docstring L14-17 (the real names it carries; the hurdler the one stand-in)
  and L70-71; the `PIECES` descriptions of the wheel mall, crab, gyoza, dragon, Tsutenkaku ("a neon band
  reading HITACHI"), kushikatsu, idol ("rub the soles of his feet") and billboard; the manifest note
  L3731-3742; docstrings of `oni_kushikatsu` and `lucky_idol`.
- `tools/generate_sapporo_art.py`: docstring L10-12 (two real names now: the Nikka board and the ramen
  alley's gate), the gate's `PIECES` text, the manifest note L3023-3026; `sapporo-konbini`'s "an invented
  mark, no brand" (L2238, L2837) becomes "a plain mark".
- `tools/generate_kanazawa_art.py` L13, L1685, L2795, L2975; `tools/generate_sendai_town_art.py` L3462,
  L3553, L3703-3707; `tools/generate_fukuoka_town_art.py` L53, L2890, L3957, L4083-4086 (the lattice cafe
  is the Starbucks; `THE OLD OAK` stays an invented pub name); `tools/generate_sendai_art.py` if it
  describes the kiln's board; `tools/generate_temple_art.py` L13 ("generic", not "invented or generic").
- `docs/generators-and-checks.md`: a new subsection **Names on signs** after the sign-board paragraph of
  "House look: GuttyKreum" (near L406), holding the rule as the owner gave it, how a real name is drawn
  (the tool's font and the sprite's colours, nothing imported or traced; the key keeps its old word), and
  the list of real names in the art today: 7-Eleven, Family Mart, MOS Burger, CoCo Ichibanya, Don Quijote,
  Nikka (Susukino, Sendai), and this ticket's. Also L487-496: "the four mascot fronts", "oni kushikatsu",
  "the lucky idol" name the chef and Billiken.
- `docs/buildings-and-street-props.md` L43-44 ("unlike the ad pool's invented brands" goes: point to Names
  on signs) and L108-113 (name the fronts as they now read; keys unchanged).
- `docs/landmarks-and-towns.md` L1087 ("the one real name in Sapporo's art" is no longer the only one).
- `CLAUDE.md` index row for `generators-and-checks.md`: add "Names on signs".

### 7. Generated files to commit

```bash
python3 tools/generate_asahikawa_art.py
python3 tools/generate_osaka_art.py          # also the one glow colour in config.json
python3 tools/generate_sapporo_art.py
python3 tools/generate_sendai_art.py
python3 tools/generate_kanazawa_art.py
python3 tools/generate_sendai_town_art.py
python3 tools/generate_fukuoka_town_art.py
python3 tools/generate_ads.py
python3 tools/make_worldmap.py --pil         # last: nine placed sprites changed
```

`git status` then shows only: the 14 sprites of sections 1 to 3, six `assets/ads/*.png`, `assets/map`,
and `config.json` with one glow colour. Any other PNG, or any room or palette change, is a mistake: find
out why before committing.

## Data and interfaces

`config.json`: `spriteMetadata['osaka-oni-kushikatsu_0_0'].glow`, one spot's colour. Nothing else: no key,
size, anchor, prefab, palette entry, room, name, spot label, shop title or save data.

## Tests

New file `tools/tests/real-names.test.js` (found by name), three tests:

1. `'signs: a sign that copies a real thing carries its name (#529)'`: each tool's source holds its new
   string and not the old one. `generate_asahikawa_art.py`: `'ASAHIYAMA'`, not `'ASAHI'`;
   `generate_osaka_art.py`: `かに道楽`, `大阪王将`, `金龍`, `串かつ だるま`, `ビリケン`, `'HITACHI'`,
   `ＨＥＰ　ＦＩＶＥ`, `def chef(`, and none of `SEAFOOD`, `ＧＹＯＺＡ`, `def oni(`, `'福'`;
   `generate_sapporo_art.py`: `ラーメン横丁`; `generate_sendai_art.py` and `generate_sendai_town_art.py`:
   `'NIKKA'`, not `'WHISKY'` / `'DISTILLERY'`, and `クリスロード`, not `'KEYAKI'`;
   `generate_kanazawa_art.py`: `箔一`; `generate_fukuoka_town_art.py`: `'STARBUCKS'`.
2. `'signs: no tool or doc states the look-alike rule (#529)'`: no file in `tools/*.py` or `docs/*.md`
   matches `/look-alike|no real brand/i`, and `docs/generators-and-checks.md` has the `Names on signs`
   heading.
3. `'ads: the boards that named a look-alike name the real one (#529)'`: `generate_ads.py` holds
   `アサヒ`, `カラオケ館`, `ヤマダ電機`, `餃子の王将`, `ゼロ -196`, `ニッカ`, and none of `電器のヤマ`, `カラオケ星`.

Add one pixel check where it is cheap and stable, to the first test, reading the PNG with `tools/png` as
`sapporo.test.js` does: on `zoo-gate_0_0.png`, in the lettering's rows (file y 58..85), `c6a663` (ZOO) is
there and only at file x 236 or more (today it starts at 220), and no `191c2a` (the badge's penguin; 284
pixels today) is left in the file box x 164..200, y 52..92.

Existing tests hold the redrawn sprites to their size, pack colours and colour caps and must pass
unedited: `asahikawa-art`, `osaka-dotonbori-art`, `osaka-shinsekai-art` (24 colours, gold under 8%),
`osaka-station-art`, `sapporo` (the gate: 22 colours), `kanazawa-art`, `sendai-*-art`, `fukuoka-dazaifu-art`,
`house-look` (the ads: 8 to 16 colours, a big 24; the pool rebuilds), `glows`. Do not raise a cap.

Run, from `gamev2/`:

```bash
node tools/test_game.js real-names art house-look sapporo osaka glows     # while working
# once, before committing:
node tools/test_game.js && python3 tools/test_blog_to_npc.py && node tools/play.js check \
  && python3 tools/check_generators.py && python3 tools/sync_cities.py --check
node tools/browser/regress.js
```

Looking at it: each tool's `--sheet /tmp/x.png`; `python3 tools/generate_ads.py --sheet /tmp/ads.png`;
`node tools/play.js render Osaka /tmp/osaka.png` (and `Asahikawa`, `Sapporo`, `Sendai`). In a browser
(`node tools/browser/serve.js start`, then `stop`), with `?notitle=1&nointro=1&date=` a day of each town's
stay (`config.trips`), walking with real keys and touches at desktop size and a phone size (`&touch=1`),
by day and `&tod=night`: the zoo gate at Asahikawa (29,22); in Osaka the crab house (29,12), Shinsekai's
row (feet on row 37: the chef at x 4, Osaka Ohsho at x 14, Kinryu at x 44), Billiken (10,39) and the
tower's band (21,29); Sapporo's ramen gate (27,44); Sendai's kiln (3,28); a street with ad boards. Each
name must read at the game's zoom, on the phone too. Save the screenshots and a 4x crop of the chef and of
Billiken to `/work/media/` as `529-after-*.png`.

## Risks and open questions

- **Real companies' names and two mascots in a public game**: the owner's rule, given on the ticket.
  Nothing is copied artwork.
- **Which signs count as copies is this design's reading.** The least certain: `HITACHI` on Tsutenkaku (a
  sponsor's neon, but it is what the tower says), `クリスロード` for Sendai's arcade (Sendai has several;
  this is the tanabata one by the station), `STARBUCKS` on the lattice cafe, `大阪王将` for the gyoza house
  (which stands in Shinsekai on the map, not Dotonbori). Each is one lettering call back if the owner
  disagrees.
- **Art by eye**: the chef and Billiken are tested for palette and size, not likeness. If one does not
  read at game zoom, simplify it (bigger head, fewer inner lines); keep the footprint.
- **Colour caps**: the kushikatsu sprite is at its cap (24) and the ramen gate at its (22). The colours
  named above are ones each sprite holds today.
- **Left as they are, for the owner to decide** (none blocks this work):
  1. Shop-floor room names (`Crab house · Osaka`, `Gyoza izakaya · Osaka`, `Kushikatsu · Osaka`,
     `Ramen · Osaka`) and the blog spot `the crab sign`: descriptions, kept. Real names there (Kani Doraku,
     Osaka Ohsho, Daruma, Kinryu Ramen) need the Osaka shops regenerated and the phone HUD name table redone.
  2. The Glico board: `osaka-sprinter-billboard_0_0` is still a hurdler and on no map. Redrawing and
     placing it is a ticket of its own, like the Nikka board was.
  3. The dragon is blue; Kinryu's is green. A material swap, not done.
  4. `THE OLD OAK`: kept as a made-up pub; if it stands for one real Fukuoka pub, its name goes there.
  5. Shop items that are look-alikes (`Shiroi Biscuit`, `Butter Sand` in `src/Shop.js`): not signs, not
     touched.
- **Other tickets**: #440 may touch ramen signs (the Sapporo gate, Kinryu's board): rebase and regenerate.
  `make_worldmap.py --pil` redraws the whole map picture; if a map ticket lands first, run it again.
- Rooms touched: none. Sprites seen in Asahikawa, Osaka, Sapporo and Sendai change; their room data does not.
