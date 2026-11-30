#!/usr/bin/env python3
"""generate_shinjuku.py — "Shinjuku", the skyscraper district west of the
Imperial Palace (issue #94; rebuilt there by #505, part 3 of #484).

A district of the stitched `TokyoCity` (config `cities`,
src/systems/CityStitcher.js), directly west of `Tokyo` on Tokyo's rows: its
row n is Tokyo's row n, and its last three columns lie over Tokyo's first
three (tools/tokyo.py has the table and the seams; docs/tokyo-redesign.md is
the plan). Shinjuku is last in cities.TokyoCity.rooms, so it owns them.

  east      columns 34-35 are Tokyo's west pavement and column 36 the west
            road's kerb, drawn here because the overlap hides Tokyo's own
            (and its signal at the west zebra, and its gate lanterns and fence)
  avenue    rows 41-43: Tokyo's south road carried west, past a zebra
            crossing under two signals, to a turning box with a bus bay
            beside it and the Karuizawa gate (x = 0, rows 41-42). Tokyo's
            lantern pair and its barrier are laid again on this side: down
            column 0 and along row 45, the city's edge
  promenade rows 21-24, from Tokyo's west zebra, under small cherry trees:
            four towers stand on row 20, wood behind them, and at its east end
            the KITA DEVHOUSE (#552), a narrow house whose door (32, 20) is
            opened by tools/generate_devhouses.py and kept through a rebuild
  block     five towers standing on row 38 on the avenue's north pavement,
            vending machines between them, wood behind; a two-cell walk down
            the west side (columns 2-3) joins the promenade to the avenue, so
            the block is ringed by pavement

Every tower opens into a lobby (the nine LobbyShinjuku_<x>_<y> rooms): tools/generate_houses.py
--lobbies Shinjuku finds them and wires their doors, and roomgen.save_config
keeps those doors when this generator rebuilds the room.

There is no new art: the towers are the prefabs of tools/make_prefabs.py, the
road, the pavement and the wood are what the rest of the city is made of.
Deterministic and idempotent: rebuilds rooms.Shinjuku from scratch each run,
keeping any NPCs the blog pipeline has placed there. It also pins the seams
of the ported districts that tools/tokyo.py lists, for `?stitch=0`: Tokyo's
five (its two gate cells onto the avenue, and the three under the palace
crossing into Park, #507), Park's six
(the palace crossing into Tokyo, Marunouchi's south street into Palace) and
Palace's three (the south street into Park); nothing else of those ported
maps is touched (#506). It also adds the
district to cities.TokyoCity.rooms when it is not there; where it sits is
../devhouse.world's to say (tools/sync_cities.py). Do not run
tools/fix_fences.py on it: the barrier is put on after Builder.finish(),
which would make garden pickets of it.

Run from gamev2/:  python3 tools/generate_shinjuku.py
Build order for a first build, or after moving a tower:
    python3 tools/generate_shinjuku.py
    python3 tools/generate_karuizawa.py             # its seams lead into Shinjuku
    python3 tools/sync_cities.py                    # before generate_houses: it judges the doors in the city
    python3 tools/generate_houses.py --lobbies Shinjuku
    python3 tools/districts.py
    python3 tools/config_to_tiled.py Shinjuku Tokyo Park Palace Karuizawa LobbyShinjuku_9_20 ... LobbyShinjuku_29_38
    python3 tools/make_worldmap.py --pil            (needs Pillow)
"""
import random
import roomgen as rg
from roomgen import rect
import hokuriku as hk
import tokyo as tk

cfg = rg.load_config()

W, H = tk.SIZE['Shinjuku']
KERB = W - 1                      # Tokyo's west kerb (its column 2)
AVE = tk.AVENUE[0]                # the avenue: rows 41-43, Tokyo's south road carried on west
PROM = (21, 24)                   # the promenade's rows, from Tokyo's west zebra (Tokyo (2..4, 22..23))
FRONT_P, FRONT_A = 20, 38         # the rows the promenade's and the avenue's towers stand on
PROMENADE = [('highrise-apartment', 7, 5, 8), ('highrise-glass', 14, 4, 10), ('highrise-blue', 20, 5, 11),
             ('highrise-yellow', 27, 4, 8)]                                     # prefab, x, w, h
AVENUE = [('midrise-apartment', 5, 5, 6), ('highrise-blue', 11, 5, 11), ('highrise-glass', 17, 4, 10),
          ('highrise-apartment', 22, 5, 8), ('highrise-yellow', 28, 4, 8)]
CROSSING = (22, 23)               # the zebra crossing's columns
SAKURA = range(5, 30, 4)          # the promenade's trees, feet on its south row
BRICK = 'flat-grey-brick-autotile'

b = rg.Builder(W, H)
k = hk.Kit(b)
rng = random.Random(505)

b.fill('grass-autotile')

# ---- the pavements: either side of the avenue round to the gate, the promenade, the west walk, -------
# ---- Tokyo's west pavement (not on the avenue's rows: the road runs through there) -------------------
b.autotile(BRICK, sorted(set(rect(0, AVE - 2, KERB - 1, AVE - 1) + rect(0, AVE + 3, KERB - 1, AVE + 4)
                             + rect(0, AVE, 1, AVE + 2)                          # the gate end
                             + rect(2, PROM[0], KERB - 1, PROM[1])               # the promenade
                             + rect(2, PROM[1] + 1, 3, FRONT_A)                  # the west walk
                             + rect(KERB - 2, 0, KERB - 1, AVE - 1) + rect(KERB - 2, AVE + 3, KERB - 1, H - 1)
                             + rect(KERB, 0, KERB, 1))))
b.put('Floor', KERB, 0, f'{BRICK}_edge-n')        # the pavement runs on into Tokyo
b.put('Floor', KERB, 1, f'{BRICK}_edge-s')
for y in tk.GATE:
    b.put('Floor', 0, y, f'{BRICK}_center')       # the same brick as Karuizawa's gate cells

# ---- the avenue, and the kerb of Tokyo's west road it runs on through ----------------------------------
k.road_h(2, KERB - 1, AVE, cap_w=True)
for x in (3, 4) + CROSSING:       # the turning box at the west end, and no centre line under the zebra
    b.put('Floor', x, AVE + 1, 'road-plain_0_0')
for y in range(2, H):
    b.put('Floor', KERB, y, 'road-corner-nw_0_0' if y == 2 else 'road-plain_0_0' if y in tk.AVENUE
          else 'road-edge-left_0_0')
for y in (22, 23):                # Tokyo's west zebra, its first column
    b.put('Over Floor', KERB, y, 'crossing-v-left_0_0')
for x in CROSSING:
    b.stamp('crossing-h', x, AVE)
b.stamp('traffic-light', CROSSING[0] - 1, AVE - 3)        # feet on the north pavement
b.stamp('traffic-light', CROSSING[1] + 1, AVE + 2)        # feet in the barrier's row: row 44 stays open
b.stamp('traffic-light', KERB - 1, PROM[0] - 2)           # Tokyo's west-crossing signal, which the overlap hides

# ---- the towers -------------------------------------------------------------------------------------
for name, x, w, h in PROMENADE:
    k.building(name, x, FRONT_P - h + 1, w)
for name, x, w, h in AVENUE:
    k.building(name, x, FRONT_A - h + 1, w)
# the Kita Devhouse (#552): a narrow house on the lot at the promenade row's east end, sealed (its
# floors are tools/generate_devhouses.py's, which opens the door). The wood is planted round it, so
# its seeded shrubs fall elsewhere than they did before it stood here
b.stamp('devhouse-kita', 31, FRONT_P - 4)                 # door 32,20
b.stamp('vending-white', 10, FRONT_A - 1); b.stamp('vending-red', 16, FRONT_A - 1)
b.stamp('utility-pole', 27, FRONT_A - 2)
BUS = (4, AVE - 1)
b.stamp('bus-stop', *BUS); b.solid(*BUS)                  # the bus bay beside the turning box

# ---- the gate: Tokyo's lantern pair, on this side of it now ------------------------------------------
b.stamp('lantern-red', 1, AVE - 2); b.stamp('lantern-red', 1, AVE + 2)
for x in SAKURA:
    b.stamp('sakura-small', x, PROM[1] - 1)

# ---- wood: behind the promenade's towers, west of the walk, inside the block ---------------------------
k.woods(0, 0, KERB - 3, FRONT_P, ['tree-green'], rng)
k.woods(0, PROM[0], 1, FRONT_A, ['tree-green'], rng)
k.woods(4, PROM[1] + 1, KERB - 3, FRONT_A, ['tree-green'], rng, over=0)   # no crown over the promenade's sakura

# NPCs are placed here by the blog pipeline (tools/blog_to_npc.py) - keep them.
prev = cfg['rooms'].get('Shinjuku', {})
k.dress()         # no invisible walls: a bare collider beside open ground becomes a shrub
b.finish()

# ---- the city's edge: Tokyo's barrier, down column 0 and along row 45 (after finish(): not pickets) -----
fence = [((0, y), 'fence-barriers_0_2') for y in (AVE - 2, AVE - 1, AVE + 2, AVE + 3)] + [((0, H - 1), 'fence-barriers_0_3')]
fence += [((x, H - 1), 'fence-barriers_1_2') for x in range(1, KERB) if x != CROSSING[1] + 1]   # but the signal's foot
for (x, y), key in fence:
    b.put('Collidables', x, y, key)
    b.solid(x, y)

seams = tk.seams('Shinjuku')
cfg['rooms']['Shinjuku'] = b.room('Shinjuku', npcs=prev.get('npcs', []), transporters=rg.kept_order(prev, seams))
for district in ('Tokyo', 'Park', 'Palace'):     # ported maps: their seams are pinned, nothing else touched
    for t in tk.seams(district):
        rg.pin(cfg['rooms'][district]['transporters'], t)
if not any(m['room'] == 'Shinjuku' for m in cfg['cities'][tk.CITY]['rooms']):
    x, y = tk.AT['Shinjuku']
    cfg['cities'][tk.CITY]['rooms'].append({'room': 'Shinjuku', 'x': x + tk.ORIGIN[0], 'y': y + tk.ORIGIN[1]})
rg.save_config(cfg)
print(f'Shinjuku {W}x{H}; the avenue on rows {AVE}-{AVE + 2} to the gate (x=0, rows {tk.GATE}), '
      f'{len(PROMENADE)} towers on the promenade (row {FRONT_P}) and {len(AVENUE)} on the avenue (row {FRONT_A}), '
      f'the crossing on columns {CROSSING}, the bus bay at {BUS}')
