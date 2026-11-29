#!/usr/bin/env python3
"""generate_route12.py — "Route 12", the road between Sapporo and Asahikawa.

National Route 12 is the real road from Sapporo to Asahikawa. Here it is the
middle district of the stitched `HokkaidoCity` (tools/hokkaido.py has the
layout): a trodden path through a snow wood, walked from one town to the
other. It has no station, no building and no door.

  north   the rail line, on from Sapporo's and into Asahikawa's (the passing
          train crosses all three)
  west    Minami-Odori runs on out of Sapporo (rows 31-33) between ploughed
          banks; over its last four cells the asphalt runs out on top of
          the path, which is already under it at the same width
          (road-path-snow, drawn by generate_hokkaido.py), and the path
          carries on under the route's marker
  lamps   Odori Park's lamp posts light the trailhead, the lay-by, the bends,
          the pond and the last corner by night
  middle  the path bends north, east along a snow fence, and south again. Off
          its first bend a lay-by with two vending machines and a bench; in
          the pocket inside the bends a frozen pond with a fishing tent on it,
          reached from the north
  east    the path leaves on rows 28-29, past a second marker, and is
          Asahikawa's own path on to Asahibashi; Asahikawa's frozen river
          runs in on rows 17-19 and ends among the trees

Everything that is not the path, its one-cell verge, the lay-by or the pond's
clearing is wood, solid throughout: nobody gets lost behind a tree, and the
only ways out are the two seams. A tree is planted only where its crown stays
off the path.

Art: the marker is tools/generate_hokkaido.py's `route12-sign`; everything
else is Sapporo's and Asahikawa's kit. Deterministic and idempotent: rebuilds
rooms.Route12 from scratch each run, keeping any NPCs the blog pipeline has
placed there.

Run from gamev2/:
    python3 tools/generate_hokkaido.py            # the marker (needs Pillow)
    python3 tools/make_prefabs.py
    python3 tools/generate_route12.py
    node tools/play.js lint Route12
    python3 tools/config_to_tiled.py Route12
"""
import random

import hokkaido as hk
import roomgen as rg
from hokuriku import Kit
from roomgen import rect


class SnowKit(Kit):
    SHRUB = 'shrub-small-circle-snow_0_0'


cfg = rg.load_config()

W, H = hk.SIZE['Route12']
b = rg.Builder(W, H)
k = SnowKit(b)
rng = random.Random(12)

b.fill('snow-autotile')

# ---- rail corridor across the north: the same rows as both neighbours, no end either side ----
b.autotile('gravel-snow-autotile', rect(0, 3, W - 1, 5))
for x in (0, W - 1):
    for y, role in zip(hk.RAIL, ('edge-n', 'center', 'edge-s')):
        b.put('Floor', x, y, 'gravel-snow-autotile_' + role)
for x in range(W):
    b.put('Over Floor', x, 4, 'train-track_0_0')
    b.fence(x, 2, x)
    b.fence(x, 6, x)
for x in range(3, W - 3, 6):                          # drifts beyond the tracks, as Sapporo has them
    b.stamp('shrub-large-snow', x, 0)

# ---- the path: in from Minami-Odori's end, north, east, south, out to Asahikawa ---------------
R0, R1 = hk.ROAD[0], hk.ROAD[-1]                      # 31-33: the trailhead, at x = 0
P0, P1 = hk.PATH                                      # 28-29: the way out, at x = W - 1
WX, EX, TOP = 7, 20, 20                               # the two legs' west columns; the top stretch's first row
STUB, JOIN = 6, 4                                     # Minami-Odori's cells out of town; over the last JOIN it runs out
ROADWAY = set(rect(0, R0, STUB - 1, R1))
PATH = set(rect(STUB, R0, WX + 1, R1) + rect(WX, TOP, WX + 1, R1)
           + rect(WX, TOP, EX + 1, TOP + 1) + rect(EX, TOP, EX + 1, P1) + rect(EX, P0, W - 1, P1))
b.autotile('dirt-snow-autotile', PATH)
for x, rows in ((STUB, hk.ROAD), (W - 1, hk.PATH)):   # square against the road's end, and on over the east seam
    for y in rows:
        role = 'edge-n' if y == rows[0] else 'edge-s' if y == rows[-1] else 'center'
        b.put('Floor', x, y, 'dirt-snow-autotile_' + role)
for x in range(STUB):                                 # the road, on from Sapporo's; over its last cells the asphalt
    c = x - (STUB - JOIN)                             # runs out on top of the path (road-path-snow)
    for r, (y, piece) in enumerate(zip(hk.ROAD, ('edge-top', 'div-horizontal', 'edge-bottom'))):
        b.put('Floor', x, y, f'road-path-snow_{c}_{r}' if c >= 0 else f'road-{piece}_0_0')
TRAIL = PATH | ROADWAY

LAYBY = rect(3, 22, 5, 25)                            # west of the first leg
POND = (13, 25, 15, 28)                               # the ice
CLEARING = rect(12, 23, 16, 30)                       # round it, open to the top stretch's verge
SEAMS = {(0, y) for y in hk.ROAD} | {(W - 1, y) for y in hk.PATH}
OPEN = {(x + dx, y + dy) for x, y in TRAIL for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
OPEN = {(x, y) for x, y in OPEN if 0 < x < W - 1} | SEAMS | set(LAYBY) | set(CLEARING)

# ---- the markers, the ploughed heaps at both ends, the snow fence along the top stretch --------
SIGNS = ((4, 29), (24, 26))                        # feet on the north verge, rows 30 and 27
for at in SIGNS:
    b.stamp('route12-sign', *at)
for x in range(1, STUB - JOIN + 1):                   # ploughed banks along the road's last whole cells
    b.stamp('snowbank-h', x, R0 - 1); b.stamp('snowbank-h', x, R1 + 1)
for at in ((STUB - JOIN + 1, R1 + 1), (W - 2, P0 - 1), (W - 2, P1 + 1)):
    b.stamp('snowbank-pile', *at)
for x in range(10, 19):
    b.stamp('snow-fence-h', x, TOP - 3)               # feet on row 18, behind the verge

# ---- lamps: Odori Park's, at the trailhead, the lay-by, the bends, the pond and the last corner ----
LAMPS = ((6, 29), (3, 22), (6, 18), (22, 18), (16, 22), (19, 29))   # each one's foot is the cell below, on the verge
for at in LAMPS:
    b.stamp('odori-lamp', *at)

# ---- the lay-by: two vending machines against the wood, a bench ---------------------------------
b.stamp('vending-red', 4, 22)
b.stamp('vending-white', 5, 22)
b.stamp('odori-bench', 3, 25)

# ---- the frozen pond, and somebody's fishing tent on it -----------------------------------------
x0, y0, x1, y1 = POND
for x, y in rect(*POND):
    role = {(True, True): 'corner-nw', (True, False): 'corner-sw'}.get((x == x0, y == y0)) if x == x0 and y in (y0, y1) \
        else {(True, True): 'corner-ne', (True, False): 'corner-se'}.get((x == x1, y == y0)) if x == x1 and y in (y0, y1) \
        else 'edge-n' if y == y0 else 'edge-s' if y == y1 else 'edge-w' if x == x0 else 'edge-e' if x == x1 else 'center'
    b.put('Water', x, y, f'ice-pond-autotile_{role}')
    b.solid(x, y)
b.stamp('ice-fishing-tent', x0, y0)
b.put('Non-Collidables', x1, y1 - 1, 'ice-fishing-hole_0_0')
b.put('Non-Collidables', x0 + 1, y1, 'ice-crack-a_0_0')

# ---- Asahikawa's frozen river runs in from the east and ends in the wood ---------------------------
RIVER = (24, 17, W - 1, 19)
for x, y in rect(*RIVER):
    head = x == RIVER[0]
    role = {17: 'corner-nw' if head else 'edge-n', 18: 'edge-w' if head else 'center', 19: 'corner-sw' if head else 'edge-s'}[y]
    b.put('Water', x, y, f'ice-pond-autotile_{role}')
    b.solid(x, y)
b.put('Non-Collidables', W - 2, 18, 'ice-crack-b_0_0')

# ---- the wood: every other cell south of the line, solid --------------------------------------
WOOD = {(x, y) for x, y in rect(0, 7, W - 1, H - 1) if (x, y) not in OPEN}
trunks = set()                                        # (x, y) of each tree's west trunk cell
for y in range(H - 1, 7, -1):                         # trunk rows, from the south edge up
    for x in range(y % 2, W - 1):
        crown = rect(x, y - 2, x + 1, y - 1)
        if (x, y) not in WOOD or (x + 1, y) not in WOOD or k.taken(x, y) or k.taken(x + 1, y):
            continue
        if any(c in TRAIL or c in CLEARING or c in LAYBY for c in crown) or any(k.taken(*c) for c in crown):
            continue
        if any((x + dx, y + dy) in trunks for dx in (-1, 0, 1) for dy in (1, -1)) or (x, y + 2) in trunks:
            continue                                  # staggered: never trunk to trunk, never in files
        if rng.random() < 0.1:                        # a gap now and then: not a plantation
            continue
        b.stamp('tree-snow', x, y - 2)
        trunks.add((x, y))
for x, y in sorted(WOOD):
    if not k.taken(x, y) and rng.random() < 0.3:
        b.stamp('shrub-small-snow', x, y)
    b.solid(x, y)

# ---- write ----------------------------------------------------------------------------------
# the ways out are the two seams (tools/hokkaido.py: stitched you just walk; its hidden transporters
# are for ?stitch=0). NPCs are placed here by the blog pipeline (tools/blog_to_npc.py) - keep them.
prev = cfg['rooms'].get('Route12', {})
k.dress()
b.finish()      # picket fences + solid tracks: the room is complete without a post-pass
for x in (0, W - 1):                                  # both fences run on over both seams: no end post
    for y in (2, 6):
        b.put('Collidables', x, y, rg.PICKET_MID, replace=True)
cfg['rooms']['Route12'] = b.room('Route 12', npcs=prev.get('npcs', []),
                                 transporters=rg.kept_order(prev, hk.seams('Route12')))
rg.save_config(cfg)
print(f'Route12 {W}x{H}; markers at {SIGNS}, pond at {POND[:2]}')
