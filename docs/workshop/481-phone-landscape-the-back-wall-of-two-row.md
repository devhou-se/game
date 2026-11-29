# 481: on a landscape phone a room taller than the view stops at its door

All paths are under `gamev2/`; commands run from `gamev2/`. Line numbers are at `663e8ade`. Read from the
code; the numbers were measured in a 844x390 touch page (`cameras.main.worldView`, `scene.hudCover()`) and
counted on the committed world with a throwaway script. Nothing was built: the two "after" framings were
looked at by setting the camera's bounds from the page.

## Context

On a landscape phone the world is zoomed 2x: the view is 480 world px tall (7.5 rows) and its top 34.4 px
are behind the HUD bar (`hudCover()`; the bar is 80% opaque, what is behind it shows dimly).

`GameScene.applyRoomBounds` (`src/GameScene.js:496`) asks `RoomManager.heldRows(rows, viewH, bar)`
(`src/systems/RoomManager.js:798`) for the camera's bounds down the screen. A room whose outline (`boundary`)
is no taller than the view is held to it. A taller one gets `null`, and the camera's bounds are the whole map
(20x15 cells for an interior, the room in the middle of void).

Susukino's karaoke bar, `ShopSapporo4`, has its two-row back wall inside the outline
(`back_wall(view=True)`): rows 3..10, 512 px, 32 px more than the view. So it is not held. You arrive at
(9,9), the camera is centred on you (`applyRoomSwap`, `centerOn`) and the view is y 368..848: the wall and the
bar counter (rows 3-5) are off the top, and the bottom 144 px of the screen are void under the mat
(`481-before-karaoke-bar-844x390.png` in the ticket's media; `481-design-karaoke-bar-door-foot-bound.png` is
the same spot with the bound below). The wall shows only from the top row of floor. In the ramen bars of
#441 (`ShopAsahikawa4`, `ShopOsaka4`, the same outline; not on this branch) you stand on rows 8-9 only, so
the wall and the kitchen never show.

The same void shows in every interior taller than the view when you stand near its door: 18 houses and
Devhouse floors (view 432..912 at the genkan), the 15 konbinis (368..848 just inside the mat), MOS, CoCo, Don
Takote, the shrine halls and so on.

Outcome: in a zoomed view the camera never scrolls below the foot of a room's outline. Nothing else about the
camera changes.

## Approach

**For a room taller than the view, `heldRows` returns the map's top to the outline's foot** instead of
`null`: `{ y: 0, height: rows.y1 }`. The camera follows the player as before and stops with the room's last
row (the mat) at the foot of the view.

Why this and not more:

- **The foot is safe for every room.** 106 rooms have an outline that ends above the bottom of their map. In
  all of them every tile below the outline's foot, on every drawn layer, is the void tile
  `office-void-autotile_center` (7283 tiles, no exception), and no door is there. A room whose
  outline reaches the bottom of its map (every town and station) gets `{0, worldHeight}`, which is what it
  has today. A stitched city has no outline and still gets `null`.
- **The top is not.** "Hold the room to its boundary" at the top would be `y0 - bar`. But most interiors
  draw their back wall *above* the outline: a house's and a Devhouse floor's two rows, the Distillery's
  three, a pagoda's eight. Only the rooms built with `view=True` (konbinis, MOS, CoCo, the Izakaya, the deck,
  the karaoke bar) have it inside. The outline alone cannot tell the two apart, so a top bound, or any bias
  towards the top, would take the wall of 18 houses off the screen. The top stays the map's top; walking up to
  a `view=True` wall the camera stops 16 px above it anyway (you cannot stand closer than two rows under its
  top, and the camera trails you by 176 px).
- **A room 8 rows tall cannot show whole.** 7 rows fit under the bar. With the foot bound the camera shows
  the 7 rows around the player: at the door, rows 4-10 (the wall's lower row, everything on the floor, the
  mat); from the top row of floor, the whole wall. Preferring the wall's top row to the mat while you stand
  beside the mat was rejected: the mat is the way out, and at the top position the player on row 9 touches the
  bottom edge of the screen.

What a 844x390 phone shows after the change (`viewH` 480):

| room | where | view y today | after |
|---|---|---|---|
| `ShopSapporo4` | arriving (9,9) | 368..848 | 224..704 |
| `ShopSapporo4` | walked up to (9,5) | 176..656 | 176..656 (unchanged: whole wall, its top 18 px behind the bar) |
| ramen bars (#441) | rows 8-9 | 368..848 | 224..704 always |
| `HouseAsahikawa1` | genkan (10,10) | 432..912 | 288..768 |
| `KonbiniPark1` | (10,9) | 368..848 | 224..704 |

Known limit, by design: in the ramen bars the wall's upper row (y 192..256) is half behind the bar and half
off the top, always; the kitchen and the wall's lower row show. Portrait phones, tablets at zoom 1 and
desktop are untouched (`viewH < this.scale.height` guards the call, as now).

## Changes

1. **`src/systems/RoomManager.js`, `heldRows`**:

   ```js
   static heldRows(rows, viewH, bar) {
       if (!rows) return null;
       if (rows.y1 - rows.y0 > viewH) return { y: 0, height: rows.y1 };
       const height = Math.max(viewH, rows.y1 - rows.y0 + bar);
       return { y: (rows.y0 + rows.y1 - bar - height) / 2, height };
   }
   ```

   Rewrite the end of its doc comment: a room taller than the view is followed as ever, from the top of its
   map (a back wall drawn above the outline stays in reach) down to the foot of its outline and no further,
   since nothing is drawn below a room's door (#481); `null` only for a room with no outline.

2. **`src/GameScene.js`, `applyRoomBounds`**: no code change (`if (held) { by = held.y; bh = held.height; }`
   already applies it; `hud-phone-layout.test.js` holds that line by regex). Extend the comment above it
   with one clause: a taller room is followed, down to its door and no further.

3. **`tools/tests/hud-phone-layout.test.js`**
   - In `'a room shorter than a zoomed view is held under the HUD bar (#205)'`, line 73:
     `RM.heldRows(rows, 400, 50)` is no longer `null`; assert `[held.y, held.height]` is `[0, 704]`
     (compare as arrays, as the lines above do: the object is from the game's vm context). The `null` for no
     outline stays.
   - New test `'a room taller than a zoomed view is followed down to its door and no further (#481)'`:
     - `contentRows` of the real `ShopSapporo4` (`realConfig()`, a stub `rm` as the tests above) is
       `{y0: 192, y1: 704}`; `heldRows(rows, 480, 34.4)` is `[0, 704]`; the lowest view, `704 - 480 = 224`,
       starts above the wall's lower row (`<= rows.y0 + 64`).
     - a house's rows `{y0: 256, y1: 768}` give `[0, 768]`: the top is the map's, not the outline's.
     - for every real room with an outline that reaches the foot of its map
       (`max y * 64 === (room.worldHeight || 960)`), `heldRows(rows, 480, 34.4)` is `[0, worldHeight]`
       (towns and stations are as they were); assert there are some.
     - the fact it rests on, over every real room with an outline: no tile at a row `>=` the outline's
       largest y on a layer that is not a collision layer has a name other than `office-void-autotile…`
       (name through `cfg.tilePalette`, as `konbini.test.js`'s `name`), and no transporter is on such a row.
       Assert at least 100 rooms had rows below their foot to check.
     - a view that is not zoomed is not bounded: the `#205` regex on `viewH < this.scale.height` already
       says so; do not repeat it.

4. **`tools/tests/konbini.test.js`**, lines 76-82: the last assertion expected `null`. Now
   `[held.y, held.height]` is `[0, (left.gridY + 1) * 64]`. Reword the comment: the outline is taller than a
   landscape phone's view, so the room is not held under the bar; the camera follows you up to the wall and
   stops at the mat.

5. **`tools/browser/regress.js`**, in `phones()`'s `phone-landscape` profile, a new
   `cleanly('phone-landscape-room-foot', …)` after `phone-landscape-mos`, built from the helpers the
   `phone-landscape-atrium-wall` check uses (`__t.place`, `idle`, the d-pad's `▲` through CDP touch events,
   `until`, `__t.onScreen()`, `__t.home()`):
   - `mat = rm.rooms.ShopSapporo4.transporters[0]`; `__t.place('ShopSapporo4', mat.gridX, mat.gridY - 1)`;
     `rows = rm.contentRows('ShopSapporo4')`, `G = GRID_SIZE`, `v = cameras.main.worldView`, `bar = hudCover()`.
   - On arrival: `|v.bottom - rows.y1| < 0.5` (no void under the mat), `v.y <= rows.y0 + G` (the wall's lower
     row starts in view), the player `inView`, `inWindow` and `visible`. Screenshot `regress_phone_bar.png`.
   - Hold `▲` until `__t.at(mat.gridX, 5) && __t.idle()` (column 9 is open floor from row 9 to row 5, where
     the wall stops you), release, wait for the pad to lift as that check does. Then `v.y <= rows.y0` and
     `v.y + bar < rows.y0 + G` (the whole wall in view, no more than part of its top row behind the bar).
   - A house: place at `HouseAsahikawa1`'s mat cell less one row; `|v.bottom - contentRows.y1| < 0.5`.
   - `__t.home()`; `need(errors.length === 0, …)`.
   Add the check to the list in the first paragraph of `tools/browser/README.md`.

6. **Docs**
   - `docs/hud-input-touch.md:198-204`: a room taller than the view is not held; the camera follows the
     player through it, from the top of its map down to the foot of its outline and no further (#481), so no
     void shows under its door. Say why the top is left alone (walls above the outline) and that a
     `view=True` room 8 rows tall shows its 7 rows around the player. Keep the #221 sentence.
   - `docs/generators-and-checks.md:236-238` and the `back_wall` docstring in `tools/interiors.py:143`: add
     that with the wall inside it a room of 8 rows or more is taller than a landscape phone's view: the camera
     then follows you and stops at the door, so the wall shows whole only from floor you can walk to near it.
     (A docstring only: no generator output changes.)
   - `docs/landmarks-and-towns.md:980-982` (konbini): after "the camera follows you", add "down to the mat
     and no further".

## Data and interfaces

`RoomManager.heldRows(rows, viewH, bar)` keeps its signature; it now returns `{y: 0, height: rows.y1}` where
it returned `null` for a room taller than the view, and `null` only for no outline. Its one caller is
`applyRoomBounds`. No config, map, save or art change; no room is rebuilt.

## Tests

- While working: `node tools/test_game.js hud-phone konbini`.
- Once before committing: `node tools/test_game.js`, `python3 tools/test_blog_to_npc.py`,
  `node tools/play.js check`, `python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`.
- `node tools/browser/regress.js` once (in the Workshop container with `REGRESS_TIME_SCALE=3`, see
  `tools/browser/README.md`): the new check passes and no other phone check changes its answer.
- As a player, `node tools/browser/serve.js start`, a touch page (`?notitle=1&nointro=1&touch=1`) at 844x390
  and at 667x375 (controls over the canvas's bottom corners): walk into the karaoke bar from Sapporo (door
  (40,46)), up to the counter and back out; into a house and a konbini. Look at the screenshots: no void under
  the mat, the player and the mat clear of the controls, the wall whole from the bar's top row. Then 390x844
  and desktop 1280x960: the same rooms look as on `master`. `node tools/browser/serve.js stop`. Save the
  screenshots to `/work/media/`.

## Risks and open questions

- **Art below an outline's foot.** A future room that draws something under its door would lose it on a
  zoomed view. The new data test fails on such a room, which is the place to decide.
- **The ramen bars' top wall row** stays out of view on a landscape phone (above). Showing it needs either the
  runtime to know where a room's drawn top is (to bias the camera safely) or the wall marked in
  `game.lookUp.sprites` for `LandmarkView`, whose two rows of view kept under the player would still not show
  it whole from rows 8-9. Neither is in this change; say so in the summary so the owner can decide after
  seeing #441's rooms on a phone.
- **#441**: when it lands, `ShopAsahikawa4` and `ShopOsaka4` take this rule with no
  further edit; nothing here depends on the order.
- **667x375**: the room's bottom rows now sit at the foot of the view, where the touch controls reach over the
  canvas's corners, as they already do in every held room (lobbies, shops). Measured margins leave the
  player's cell clear in the karaoke bar and the houses; the play-through above is the check.
