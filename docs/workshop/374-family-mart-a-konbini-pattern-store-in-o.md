# Family Mart: a konbini-pattern store in Osaka (#374)

Commit the implementation as `gamev2: ... (#374)`. Paths below are under `gamev2/`. Cells are Osaka's own,
measured on master `da025dbb`. Rooms touched: **`Osaka`** (rebuilt) and the new **`KonbiniOsaka1`**.
Everything here was built and played on a scratch copy of master and of #397's branch; the pictures are on
the ticket (`374_*.png`).

## Context

The game has one convenience-store chain: a `seven-eleven` building on the street whose door
`tools/generate_konbinis.py` wires to a `Konbini<Host><n>` interior built from the `konbini-*` kit. The
ticket adds a Family Mart on that pattern, in one town (default Osaka): a new front and sign, the same
interior, the same shop rules, no new mechanism.

Outcome: a Family Mart stands at the top of Shinsekai in Osaka; its door leads into `KonbiniOsaka1`
("Family Mart · Osaka"), where the till, coolers, chillers and shelves sell exactly as a 7-Eleven's do, on
desktop and on a phone.

## Approach

- **A chain is a second building key in `generate_konbinis.py`**, not a second generator. A table maps each
  chain's street sprite to its name and to the one interior piece that carries a logo. Room keys stay
  `Konbini<Host><n>`, numbered per host over both chains in the existing (y, x) order, so `rg.kept_door(...,
  'Konbini')`, `rg.drop_stale`, the stamp card, the HUD's short name and every rule in
  `src/utils/Interactions.js` work unchanged, and the 14 existing stores come out byte-identical (checked).
  **No JavaScript changes.**
- **The front is the 7-Eleven's building under another fascia**: `tools/generate_family_mart_art.py` calls
  `generate_seven_eleven_art`'s `roof`, `shopfront` and `step` and draws only its own fascia (white,
  `FamilyMart` in blue, a green band over a blue one), so size, anchor and door are the 7-Eleven's and the
  prefab is a copy. A 1x2 pole sign (`FM`) stands beside it.
- **Inside, one sprite is new**: the kit's tobacco wall carries the 7-Eleven's "7" plate, which would be
  wrong in a Family Mart. `konbini-wall-tobacco-fm` is the same wall and rack with an `FM` plate. The rest
  of the kit, including its orange/green/red stripes, is shared as the ticket asks (see Risks).
- **Site**: the top of Shinsekai, back to the avenue's south pavement. Building at **(11,29)** (cells
  11..13 x 29..32), door **(12,32)**, the cell in front **(12,33)**; pole sign stamped at **(14,30)** (board
  over (14,30), solid foot (14,31)). The north bank and the station row are full or claimed by #397, #377
  and #376; these cells are free on master and on #397, where the door opens onto the paving between the
  shogi parlour and the gyoza izakaya and #397's lantern at (10,30) stands clear beside the west wall.
- No `LANDMARKS` row, district spot, glow, `shopTitle` or `OWNED_DOORS` row: the till is titled KONBINI
  like every store's, and #397 pins Osaka's district spots.

### Other tickets on the same ground

Osaka is serial map data. #397 (fronts) and #377 (MOS, front (45,13)) are at merge, #376 (CoCo, (30,6)) is
being implemented, #398 follows. None uses these cells. Build on whatever master holds: the edits to
`generate_osaka.py` below apply as written to #397's version (insert the stamp after its
`b.stamp('osaka-fugu-lantern', 38, 39)` line; verified there: lint clean, all tests including
`osaka.test.js` pass). The `kansai.test.js` change below is already made by #377; if it is there, leave it.

## Changes

**`tools/generate_family_mart_art.py`** (new; run from `gamev2/`, `[--preview out.png]`). Docstring in
the style of `generate_seven_eleven_art.py`: the two sprites, that it is the 7-Eleven's building, house look.

```python
import os, sys
from PIL import Image, ImageDraw
import art_register
import generate_seven_eleven_art as seven
import house_look as hl
from generate_seven_eleven_art import C, W, H, EAVE, FASCIA, rgb

SPRITES = seven.SPRITES
EDGE, WHITE, WHITE_SHADE, GREY = seven.EDGE, seven.WHITE, seven.WHITE_SHADE, seven.GREY
STEEL, STEEL_LIGHT, STEEL_DARK = seven.STEEL, seven.STEEL_LIGHT, seven.STEEL_DARK
GREEN, GREEN_DARK = rgb('83af6f'), rgb('508582')        # the band: the pack's leaf green, not the 7-Eleven's teal
BLUE, BLUE_DARK, LETTER = rgb('5a86de'), rgb('425faa'), rgb('314b8e')


def band(d, x0, x1, y):
    """The chain's two stripes from row `y`: four rows of green over three of blue."""
    d.rectangle([x0, y, x1, y + 3], fill=GREEN)
    d.rectangle([x0, y + 3, x1, y + 3], fill=GREEN_DARK)
    d.rectangle([x0, y + 4, x1, y + 6], fill=BLUE)
    d.rectangle([x0, y + 6, x1, y + 6], fill=BLUE_DARK)


def fascia(im):
    d = ImageDraw.Draw(im)
    d.rectangle([0, EAVE, W - 1, EAVE], fill=STEEL_LIGHT)
    d.rectangle([0, EAVE + 1, W - 1, EAVE + 2], fill=GREY)
    d.rectangle([0, EAVE + 3, W - 1, EAVE + 3], fill=EDGE)
    y = FASCIA
    d.rectangle([0, y, W - 1, y + 19], fill=WHITE)
    band(d, 1, W - 2, y + 13)
    d.rectangle([0, y, 0, y + 19], fill=EDGE)
    d.rectangle([W - 1, y, W - 1, y + 19], fill=EDGE)
    d.rectangle([0, y + 20, W - 1, y + 22], fill=seven.GLASS_DARK)   # the fascia's shade on the glass
    d.rectangle([0, y + 23, W - 1, y + 23], fill=EDGE)
    w, _ = hl.text_size('FamilyMart')
    hl.text(im, (W - w) // 2, y + 1, 'FamilyMart', LETTER)           # 59x12: its y's tail ends on the row above the band


def store():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    seven.roof(d)
    seven.shopfront(d)
    fascia(im)
    seven.step(d)
    return hl.double(im)


def sign():
    """1x2: a board in the top cell, its pole's foot in the bottom one."""
    im = hl.canvas(C, 2 * C)
    d = ImageDraw.Draw(im)
    d.rectangle([14, 26, 17, 2 * C - 5], fill=STEEL)                 # the pole
    d.rectangle([14, 26, 14, 2 * C - 5], fill=STEEL_LIGHT)
    d.rectangle([17, 26, 17, 2 * C - 5], fill=STEEL_DARK)
    d.rectangle([14, 26, 17, 27], fill=STEEL_DARK)                   # the board's shade on it
    d.rectangle([11, 2 * C - 4, 20, 2 * C - 2], fill=STEEL)          # its foot
    d.rectangle([11, 2 * C - 4, 20, 2 * C - 4], fill=STEEL_LIGHT)
    d.rectangle([11, 2 * C - 2, 20, 2 * C - 2], fill=STEEL_DARK)
    d.rectangle([2, 2, C - 3, 25], fill=WHITE)                       # the board
    d.rectangle([2, 24, C - 3, 25], fill=WHITE_SHADE)
    band(d, 2, C - 3, 16)
    w, _ = hl.text_size('FM')
    hl.text(im, (C - w) // 2, 5, 'FM', LETTER)
    hl.outline(im, EDGE)
    return hl.double(im)


def build():
    return {'family-mart_0_0': store(), 'family-mart-sign_0_0': sign()}
```

`main()`: save each of `build()` to `SPRITES/<key>.png`, print it, `art_register.register(built)`; with
`--preview`, paste the sign, the front and the committed `seven-eleven_0_0.png` side by side on `#a9b4bb`
at 3x. Guard with `if __name__ == '__main__'`. Expected on Pillow 11.3.0: `family-mart_0_0.png` md5
`0cf45e644098367b60902ad74d715e50`, `family-mart-sign_0_0.png` `d0c7eb761ee2ab721128931d4066fb50`.

**`tools/generate_konbini_art.py`** (three edits; the other 26 PNGs must not change):

```python
def logo_fm(d, x, y):
    """Family Mart's plate, the 7's size: FM over the chain's green and blue band (issue #374)."""
    box(d, x, y, x + 20, y + 21, WHITE)
    text(d, x + 3, y + 4, 'FM', latin(), BLUE_DARK)
    d.rectangle([x + 1, y + 14, x + 19, y + 16], fill=LEAF)
    d.rectangle([x + 1, y + 17, x + 19, y + 19], fill=BLUE)
```

- after `logo`; `def wall_tobacco():` becomes `def wall_tobacco(plate=logo):` and its `logo(d, 22, 3)`
  becomes `plate(d, 22, 3)`;
- `SPRITES` gains, after `'konbini-wall-tobacco'`:
  `'konbini-wall-tobacco-fm': (lambda: wall_tobacco(logo_fm), 'konbini-wall-tobacco'),`.
- Its docstring's piece list and count name the new piece. Expected md5 `73dc12cea0cb908f1b03103c57650d8f`.

**`tools/make_prefabs.py`**, after `'sign-7-11'`:

```python
    # the second konbini chain (issue #374; tools/generate_family_mart_art.py): the 7-Eleven's footprint and door
    'family-mart':  dict(w=3, h=4, sprites=[('Collidables', 0, 0, 'family-mart_0_0')],
                         colliders=[(x, y) for x in range(3) for y in range(4) if (x, y) != (1, 3)], doors=[(1, 3)]),
    'sign-family-mart': dict(w=1, h=2, sprites=[('Tops', 0, 0, 'family-mart-sign_0_0')], colliders=[(0, 1)], doors=[]),
```

**`tools/generate_konbinis.py`**:

```python
ALL_HOSTS += ['Osaka']             # Shinsekai's Family Mart (issue #374)
...
# The chains: a store's building on the street -> the name its rooms go by, and its plate over the
# tobacco rack. Every chain's building is the 7-Eleven's (3x4, the door the middle cell of its bottom
# row) and every store is the same kit inside; a host's stores are numbered together, whatever their chain.
CHAINS = {'seven-eleven_0_0': ('7-Eleven', 'konbini-wall-tobacco_0_0'),
          'family-mart_0_0': ('Family Mart', 'konbini-wall-tobacco-fm_0_0')}
```

- `CHAINS` replaces `SEVEN`. In `find_stores`: `found = rg.find_sprites(cfg['rooms'][host], tuple(CHAINS))`,
  `for n, (x, y, building) in enumerate(found, start=1)`, name
  `interiors.named(cfg, CHAINS[building][0], host, n if len(found) > 1 else None)`, and a new field
  `'rack': CHAINS[building][1]`.
- In `build_interior`:
  `it.back_wall([(c, store['rack'] if ch == 'T' else WALLS[ch][0], w) for ch, c, w in walls], 2, view=True)`.
- Docstring: "every 7-Eleven" becomes every konbini of either chain; name `generate_family_mart_art.py`.

**`tools/generate_osaka.py`**:

```python
# after the Shinsekai block (master: before `b.stamp('lantern-red', 19, 35 + S)`)
# ---- the Family Mart (issue #374) at the top of Shinsekai, its back to the avenue: the
#      door (12, 32) opens south onto the paving, and tools/generate_konbinis.py wires
#      it to KonbiniOsaka1 (kept below, the way every 7-Eleven town keeps its store's) --
KONBINI = (11, 29)
konbini_door = b.stamp('family-mart', *KONBINI, seal=False)[0]
b.stamp('sign-family-mart', KONBINI[0] + 3, KONBINI[1] + 1)   # the pole sign: its foot on (14, 31)

# after `prev = cfg['rooms'].get('Osaka', {})`, before `b.finish()`
konbini_entry = rg.kept_door(prev, konbini_door, 'Konbini')
if not konbini_entry:
    b.solid(*konbini_door)      # sealed until generate_konbinis.py has built the store
```

and the transporter list ends `] + ks.seams('Osaka') + ([konbini_entry] if konbini_entry else []))`: last,
where `rg.open_door` appends it (this generator writes its list as given, without `kept_order`). The
docstring's layout text and run order gain the store, `generate_family_mart_art.py` and
`generate_konbinis.py Osaka`.

**`tools/check_generators.py`**: after the `generate_seven_eleven_art` line,
`ART_TOOLS += ['generate_family_mart_art']    # the Family Mart on the street and its pole sign (issue #374)`.

**`tools/check_distinct.py`**: `KIT` gains `family-mart|` after `7-11-sign|` (a chain's front is shared
kit, not Kansai's own art; Kansai stays a pass and no city is worse than the baseline).

**Build** (from `gamev2/`, in this order):

```bash
python3 tools/generate_family_mart_art.py
python3 tools/generate_konbini_art.py
python3 tools/make_prefabs.py
python3 tools/generate_osaka.py            # the store stands, its door sealed
python3 tools/generate_konbinis.py Osaka   # builds KonbiniOsaka1, opens and wires the door
python3 tools/generate_osaka.py            # keeps the door; a further run of both changes nothing
python3 tools/config_to_tiled.py Osaka KonbiniOsaka1
node tools/play.js lint Osaka KonbiniOsaka1          # 0 errors, 0 warnings
python3 tools/make_worldmap.py --pil
```

Generated files that change: `config.json`, `tiled/osaka.tmj`, new `tiled/konbiniosaka1.tmj`,
`tiled/prefabs/family-mart.tmj`, `tiled/prefabs/sign-family-mart.tmj`, three new PNGs in `assets/sprites/`,
`assets/map/world-map.png`. No other room's map and not `devhouse.world`.

**Docs**: `docs/landmarks-and-towns.md` (Osaka: the store, its cells, room and build steps; "Konbini
interiors per host": Osaka is a host, the `CHAINS` table, the kit is 27 sprites), `docs/shop-and-economy.md`
(the rows that say "a 7-Eleven's" cover a konbini of either chain), `docs/generators-and-checks.md` (the new
art tool beside `generate_seven_eleven_art.py`; the kit count), `docs/buildings-and-street-props.md` and
`.claude/skills/generate-room/SKILL.md` (the two prefabs), `tools/browser/README.md` (the new checks).

## Data and interfaces

- `config.json`: `tilePalette` appends `family-mart_0_0`, `family-mart-sign_0_0`,
  `konbini-wall-tobacco-fm_0_0`; `spriteMetadata` and `tileNames` gain them (front: anchors 0.1667 / 0.125,
  name `family-mart`; sign: 0.5 / 0.25, `family-mart-sign`; plate wall: 0.25 / 0.25, `konbini-wall-tobacco`).
- `rooms.Osaka`: the sprites, colliders and one more transporter, `(12,32) -> KonbiniOsaka1 (9,9)`, hidden.
- `rooms.KonbiniOsaka1`: 20x15, `interior: true`, no `shopEnabled` or `shopTitle`, name
  `Family Mart · Osaka` (HUD "Family Mart | Osaka", phones "Family Mart"), its mat's two cells leading to
  Osaka (12,33).
- The stamp card and Konbini Pilgrim count stores from config: 17 becomes 18.
- No API, save-blob or `index.html` change.

## Tests

Existing tests that change (the only four that fail after the build):

1. `tools/tests/konbini.test.js`
   - store count 14 -> 15; the name check becomes `/^(7-Eleven|Family Mart) · /`;
   - `CELLS` gains `'konbini-wall-tobacco-fm': [2, 2]`; kit count 26 -> 27; the stripes list gains
     `'konbini-wall-tobacco-fm'`;
   - the kit-only test no longer requires `konbini-wall-tobacco_0_0` of every store: a store whose name
     starts `Family Mart` places `konbini-wall-tobacco-fm_0_0` and not the other, every other store the
     reverse.
2. `tools/tests/kansai.test.js`: Osaka's ten seams are no longer its last ten transporters. Replace
   `transporters.slice(-10)` with the ten starting at the first transporter into `Himeji`
   (`const first = ...findIndex((t) => t.targetRoom === 'Himeji')`, `slice(first, first + 10)`).

New tests:

3. `konbini.test.js`, the front: `family-mart_0_0` is 192x256 with the 7-Eleven's metadata; the
   `family-mart` prefab is 3x4 with door `[[1, 3]]`; fully opaque, no `ffffff` / `000000`; every pixel
   outside rows 88..143 equals `seven-eleven_0_0`'s; in those rows more than 500 px each of `83af6f` and
   `5a86de` and none of `e78d7b` / `aa4d31`; the sign is 64x128 with metadata `[1, 0.5, 0.25]`, its prefab
   1x2 with no door; `check_generators.py` lists `generate_family_mart_art`.
4. `konbini.test.js`, the store: the only `family-mart_0_0` in the world is Osaka's at `11,29`;
   `family-mart-sign_0_0` on `Tops` at `14,30`, `14,31` solid and `14,30` not; exactly one Osaka
   transporter into `KonbiniOsaka1`, at (12,32), with (12,32) and (12,33) free of colliders; the room's
   name is `Family Mart · Osaka` and `hudBrief(hudName(name)) === 'Family Mart'`; it has no `shopTitle`;
   `Interactions.match('konbini-counter-w_0_0', room).group === 'shop'`; `generate_konbinis.py` holds the
   `family-mart_0_0` row of `CHAINS` and `ALL_HOSTS += ['Osaka']`.
5. `tools/tests/house-look.test.js` (it has the `sheets()` helper): every colour of `family-mart`,
   `family-mart-sign` and `konbini-wall-tobacco-fm` is a GuttyKreum sheet colour, and no pixel is
   half-transparent.
6. Browser regression, `tools/browser/regress.js`: `family-mart` in `desktop()` and
   `phone-landscape-family-mart` in the landscape phone profile (d-pad and A, as
   `phone-landscape-devhouse` does). Each: place the player on `rm.resolve('Osaka', 12, 33)`, step up,
   arrive in `KonbiniOsaka1` on the door's target with the bar's room including `Family Mart`; stand beside
   the `counter` fixture and bump it: the shop is open, `kind === 'counter'`, `rowCount() > 0`; close it;
   step onto the mat and be back on Osaka (12,33); no console errors. Screenshots
   `regress_family_mart.png` and `regress_phone_family_mart.png`, looked at.

Run, from `gamev2/` (all must pass; `test_game.js` takes about 8 minutes here):

```bash
node tools/test_game.js
python3 tools/test_blog_to_npc.py
node tools/play.js check
python3 tools/check_generators.py
python3 tools/check_distinct.py
python3 tools/sync_cities.py --check
REGRESS_TIME_SCALE=2 PORT=8000 node tools/browser/regress.js   # tools/browser/README.md
```

On the scratch build: 645 unit tests pass with the edits above (597 on #397's branch), `play.js check`
finds no problems, `check_generators.py` and `sync_cities.py --check` pass, and in Chromium at 1280x960 and
844x390 the door leads in, the till lists ten rows under KONBINI, and there are no console errors.

## Risks and open questions

- **Town**: Osaka is the ticket's default. Another town needs only the three `generate_osaka.py` edits moved
  to that town's generator, its name in `ALL_HOSTS` (if not there) and in tests 2 and 4.
- **Osaka moves under this ticket**: #397, #377 and #376 all rebuild it. Rebase, re-run the build list,
  and expect `config.json`, `tiled/osaka.tmj` and the world map to be regenerated rather than merged. If a
  later Osaka puts something on cells 11..14 x 29..33, move `KONBINI` along row 29 and update test 4.
- **The interior keeps the kit's orange/green/red stripes** (back wall, till, clerk's tunic): only the
  plate says which chain it is. A full Family Mart livery would be a recoloured wall, till and clerk
  (five more sprites); not done here because the ticket limits new art to the sign and front.
- `generate_family_mart_art.py` draws on `generate_seven_eleven_art.py`: a redraw of the 7-Eleven's body
  changes this front with it. That is intended (test 3 holds the two together) but means re-running this
  tool then; `check_generators.py` fails until it is. #298 (konbini sprites on the 2x2 grid) will touch
  `generate_konbini_art.py` near the `wall_tobacco` edit.
- The stamp card's total rises to 18: a player who had every stamp has one more to collect.
