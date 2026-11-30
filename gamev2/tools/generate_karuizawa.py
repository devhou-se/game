#!/usr/bin/env python3
"""generate_karuizawa.py — "Karuizawa", the mountain resort at the end of Shinjuku's avenue, out of its west
gate (issues #68, #256; #260 built the room and the gate, #261 the Ginza, #262 the falls, the
bus stop, the corn stall and the larches; #505 moved the gate to Shinjuku's west edge; #508
named Shinjuku on the fingerpost and kerbed the gate's brick).

devhouse 2's Damian and Julia were here on 1-2 November 2025. It is the fifth
district of the stitched `TokyoCity`, west of the `Shinjuku` room at world
cell (-48, 8), with NO station and no `train-track*` tile: you walk in through
Shinjuku's west gate, at the end of the avenue out of Tokyo.

  gate    the east edge, rows 34-35: the kerbed west end of Shinjuku's brick
          pavement, turning to a packed-dirt road. It is Shinjuku's west gate
          (Shinjuku x=0, rows 41-42; tools/tokyo.py has the seams)
  post    the fingerpost on the verge just inside the gate: Shinjuku and Tokyo
          one way, the road the other (src/utils/Interactions.js has its line)
  road    packed dirt, two cells wide: west from the gate to column 14, then
          north up columns 14-15 to row 10
  ginza   Kyu-Karuizawa Ginza, where the road in turns north: three 3x4
          shopfronts side by side on its north side, (17 | 21 | 25, 29), a
          bakery, a jam and souvenir shop and a cocktail lounge, the dirt
          widened one row, (16..28, 33), to meet their doors. Every shopfront
          in the game has its door in its bottom row, so the fronts face south
          onto the road in, not onto the leg north. They are placed sealed;
          tools/generate_houses.py --shops Karuizawa opens the door of each
          (roomgen.SHOP_DOORS) into a ShopKaruizawa_<x>_<y> shop floor, and
          save_config keeps those doors through a rebuild here
  head    what Damian and Julia came for, at the head of the road:
          falls  Shiraito Falls, one 8x3 sprite set into the north wood at
                 (12..19, 3..5), solid all over. The two end cells of its
                 bottom row, (12, 5) and (19, 5), are rock arms on the bank:
                 bumping one says its line (Interactions.js, `waterfall`)
          pool   the shared pond-autotile on the Water layer, (13..18, 5..7);
                 its top row lies under the falls. It has NO north rim (the
                 west and east edges and the centre where a rim would be):
                 the rim's white rocks would show through the falling water,
                 and with no `pond-autotile_corner-nw` tile the pipeline's
                 generic `the pond` spot is not added beside `Shiraito Falls`.
                 Bumping it fishes; no cell that is both pool and falls can
                 be reached, so no bump does both
          bay    packed dirt, (11..20, 9..10), where the bus turns round
          stop   the shared `bus-stop` at (18, 8), on the bank above the bay
          stall  the corn stall, 3x2 at (19..21, 6..7): a prop with a line
                 (`corn-stall`), not a shop. Its counter is row 7, bumped
                 from row 8
  woods   everywhere else, solid throughout: `karuizawa-larch`, a 2x3 and a
          2x4 sprite of one family, so the wood has a skyline

Every seam cell carries a hidden transporter to the cell three in from the
neighbour's edge, which is what `?stitch=0` (and `play.js --stitch=0`) plays;
stitched, the transporters are dropped and you just walk.

It writes nothing outside Karuizawa: Shinjuku's side of the gate is
generate_shinjuku.py's.

Art is drawn by tools/generate_karuizawa_art.py. Deterministic and idempotent:
rebuilds rooms.Karuizawa from scratch each run, keeping any NPCs the blog
pipeline has placed there.

Run from gamev2/:  python3 tools/generate_karuizawa.py

Build order:
    python3 tools/generate_karuizawa_art.py
    python3 tools/make_prefabs.py          # the larches, the falls and the stall are stamped
    python3 tools/generate_karuizawa.py
    python3 tools/generate_houses.py --shops Karuizawa
    python3 tools/districts.py
    python3 tools/config_to_tiled.py Karuizawa ShopKaruizawa_18_32 ShopKaruizawa_22_32 ShopKaruizawa_26_32
    python3 tools/sync_cities.py           # config `cities` from ../devhouse.world
    python3 tools/make_worldmap.py
"""
import random
import roomgen as rg
from roomgen import rect
from hokuriku import Kit
import tokyo as tk

W, H = tk.SIZE['Karuizawa']
GATE = tk.K_GATE                  # Karuizawa: the rows of the gate, at x = 47 (Shinjuku x=0, rows 41-42)
BRICK = 'flat-grey-brick-autotile'
POST = (44, 33)                   # the fingerpost's foot, on the verge north of the road
LARCH = ['karuizawa-larch', 'karuizawa-larch', 'karuizawa-larch-tall']
RX0, RX1 = 14, 15                 # the columns of the road north
FALLS = (12, 3)                   # the falls' tile cell: columns 12..19, rows 3..5
POOL = (13, 5, 18, 7)             # its pool; row 5 lies under the falls
BAY = (11, 9, 20, 10)             # where the bus turns, at the head of the road
STALL = (19, 6)                   # the corn stall's tile cell: its counter is row 7, bumped from row 8
STOP = (18, 8)                    # the bus stop
GINZA_Y = 29                      # Kyu-Karuizawa Ginza: the top row of its fronts, each 3x4, and their west columns
GINZA = [('karuizawa-shop-bakery_0_0', 17), ('karuizawa-shop-jam_0_0', 21), ('karuizawa-shop-lounge_0_0', 25)]

cfg = rg.load_config()

b = rg.Builder(W, H)
k = Kit(b)
rng = random.Random(260)

b.fill('grass-autotile')

# ---- the road: in from the gate, west, then north to the bay where the bus turns ------
# (and one row wider along the Ginza, up to its doors)
b.autotile('dirt-outside-autotile', sorted(set(rect(RX0, GATE[0], W - 2, GATE[1]) + rect(RX0, 10, RX1, GATE[0] - 1)
                                               + rect(*BAY)
                                               + rect(RX1 + 1, GATE[0] - 1, GINZA[-1][1] + 3, GATE[0] - 1))))
b.put('Floor', W - 2, GATE[0], 'dirt-outside-autotile_edge-n')    # open to the brick, not a closed end
b.put('Floor', W - 2, GATE[1], 'dirt-outside-autotile_edge-s')
for y, piece in zip(GATE, ('corner-nw', 'corner-sw')):          # the west end of Shinjuku's pavement:
    b.put('Floor', W - 1, y, f'{BRICK}_{piece}')                  # kerbed on the sides that are not brick (#508)
b.stand('karuizawa-fingerpost_0_0', *POST)

# ---- the head of the road: Shiraito Falls over its pool, the corn stall, the bus stop --
b.stamp('karuizawa-falls', *FALLS)
x0, y0, x1, y1 = POOL
for x, y in rect(*POOL):                                          # no north rim: see the docstring
    we = 'w' if x == x0 else 'e' if x == x1 else ''
    role = (f'corner-s{we}' if we else 'edge-s') if y == y1 else (f'edge-{we}' if we else 'center')
    b.put('Water', x, y, f'pond-autotile_{role}')
    b.solid(x, y)
b.stamp('karuizawa-corn-stall', *STALL)
b.stamp('bus-stop', *STOP)

# ---- Kyu-Karuizawa Ginza: three shopfronts on the north side of the road in ------------
# Sealed here, before the woods are scattered round them; generate_houses.py --shops opens the doors.
for key, x in GINZA:
    b.prop(key, x, GINZA_Y, 3, 4)

# ---- the woods: solid, everywhere but the road, its verges and the head ----------------
k.woods(0, 0, W - 1, 4, LARCH, rng)                               # north
k.woods(0, 5, 9, H - 1, LARCH, rng)                               # west
k.woods(20, 5, 21, 5, LARCH, rng, over=2)                         # the two cells east of the falls' arm, behind the stall
k.woods(22, 5, W - 1, GATE[0] - 2, LARCH, rng)                    # east, north of the road in
k.woods(10, 12, RX0 - 2, H - 1, LARCH, rng)                       # west of the road north
k.woods(RX1 + 2, 12, 21, GATE[0] - 2, LARCH, rng)                 # east of it, under the head of the road
k.woods(RX0 - 1, GATE[1] + 2, W - 1, H - 1, LARCH, rng)           # south
k.solid_rect(W - 1, GATE[0] - 1, W - 1, GATE[0] - 1)              # the verge cells on the edge: only the gate is open
k.solid_rect(W - 1, GATE[1] + 1, W - 1, GATE[1] + 1)
k.plants(rng, 40, 10, 5, 21, 11)                                  # the open ground at the head
k.plants(rng, 30, RX0 - 1, GATE[0] - 1, W - 2, GATE[1] + 1)       # the verges

# NPCs are placed here by the blog pipeline (tools/blog_to_npc.py) - keep them.
prev = cfg['rooms'].get('Karuizawa', {})
k.dress()         # no invisible walls: a bare collider beside open ground becomes a shrub
b.finish()
seams = tk.seams('Karuizawa')
cfg['rooms']['Karuizawa'] = b.room('Karuizawa', npcs=prev.get('npcs', []),
                                   transporters=rg.kept_order(prev, seams))
rg.save_config(cfg)
print(f'Karuizawa {W}x{H}; gate on rows {GATE} of its east edge (Shinjuku x=0, rows {tk.GATE}), '
      f'fingerpost at {POST}, road north on columns {(RX0, RX1)}, '
      f'Ginza fronts at columns {[x for _, x in GINZA]} of row {GINZA_Y}; Shiraito Falls at {FALLS} over its pool '
      f'{POOL}, corn stall at {STALL}, bus stop at {STOP}')
