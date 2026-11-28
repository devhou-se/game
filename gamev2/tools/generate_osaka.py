#!/usr/bin/env python3
"""generate_osaka.py — "Osaka", the second city: Dotonbori and Shinsekai.

A generated room (roomgen + prefabs, the roomgen recipe), NOT a
port: the Osaka scene of the legacy Godot project turned out to be
an older copy of the Tokyo overworld (same garden / market / park, even the
Tokyo Station placeholder) with no Osaka content, so there was nothing to port.

Reached by train: the station house door on the north side leads into the
OsakaStation interior (built by generate_stations.py). It is also the town of
the stitched `KansaiCity` (issue #255; tools/kansai.py has the layout): its
west edge meets Himeji's east edge, so you walk out along Canal-side Avenue
(rows 24-28) to the castle, and the canal (rows 20-22) runs on as the castle
moat. Its east edge meets Nara's west edge (issue #268): the avenue walks on to
the Great Buddha Hall and the canal runs on as Nara's river. A later Osaka must
keep those rows at both edges.
From the station you walk south down the main street:

  north   the rail line, the platform and the station house
          the Dotonbori entrance ARCH over the street (walk under it); to the
          west an office block, a townhouse and the DISCOUNT STORE (the "Don
          Quijote", issue #18 - its door leads into DonTakoteOsaka, issue #91);
          the oval FERRIS WHEEL to the east, a gondola at its foot to board
          (issue #242: bump it for one turn and the view, src/ViewRide.js)
  middle  the Dotonbori CANAL (issue #61): three rows of water from one edge
          of the map to the other, under the street's bridge. It is declared
          as the room's one `waterways` entry, which is what gives it ambient
          boats (src/AmbientBoats.js): they sail in from off the map, pass
          UNDER the bridge deck (the `under` columns) and out the other side.
          The deck has a stone parapet each side and throws a shadow on the
          water (issue #180).
          South of it, CANAL-SIDE AVENUE runs east-west across the whole town.

The ROAD (issues #106, #151, #396): Canal-side Avenue (road rows 25-27,
pavements 24 and 28) is the room's one road, the standard three-cell road
(kerb, centre line, kerb), and leaves town through the hedge at both ends. The
main street (columns 22-27) is paving you walk, under the arch and over the
bridge, and crosses the avenue on a signalled zebra crossing (columns 23-26) in
front of the tower's garden. Roads are ordinary walkable floor - there is no
traffic. The ground is in bands: grey brick to row 16, boardwalk on rows 17-19
and the one-row quay on row 23, retro paving on rows 29-43.

  south   Shinsekai: TSUTENKAKU TOWER on the street's axis, on open retro
          paving (the fronts come with #397). A garden thicket fills the ground
          behind the tower, so you walk round it (nobody walks hidden
          behind a 13-cell sprite). The city buildings follow the same rule
          through their prefabs: solid from the ground up, only the top two
          rows (the roof line) are walk-behind

The three landmarks are prefabs (tools/make_prefabs.py) whose art comes from
tools/extract_dotonbori.py (real GuttyKreum Dotonbori art) and
tools/generate_tsutenkaku.py (the line drawing, painted: issues #70, #271). Deterministic and
idempotent: rebuilds rooms.Osaka from scratch each run, keeping any NPCs the
blog pipeline has placed there.

Run from gamev2/:
    python3 tools/extract_dotonbori.py
    python3 tools/extract_city.py                 # high-rises + discount store
    python3 tools/generate_tsutenkaku.py
    python3 tools/extract_street.py               # traffic light, crossing, kerb props
    python3 tools/make_road_tiles.py              # lane + corner road pieces, no longer placed here
    python3 tools/make_bridge_tiles.py            # the bridge's parapet + shadow (Pillow)
    python3 tools/generate_discount_art.py        # the discount store's interior signage
    python3 tools/generate_osaka_art.py           # the boardwalk and retro paving (Pillow)
    python3 tools/make_prefabs.py
    python3 tools/generate_osaka.py
    python3 tools/generate_houses.py Osaka
    python3 tools/generate_houses.py --lobbies Osaka   # prints the interiors to re-seed and lint below
    python3 tools/districts.py
    python3 tools/generate_discount_stores.py Osaka   # DonTakoteOsaka (the door is wired here)
    python3 tools/generate_stations.py            # builds OsakaStation + registry
    python3 tools/config_to_tiled.py Osaka OsakaStation DonTakoteOsaka   # and those interiors
    node tools/play.js lint Osaka OsakaStation DonTakoteOsaka            # and those interiors
    python3 tools/make_worldmap.py --pil
"""
import roomgen as rg
from roomgen import rect
import generate_discount_stores as don
import kansai as ks

cfg = rg.load_config()

W, H = 50, 46
# Rows, north to south: rail 3-5, station 6-8, the north bank's paving 9-16,
# boardwalk 17-19, CANAL 20-22, the quay 23, the AVENUE (pavement 24, road 25-27,
# pavement 28), Shinsekai from 29. S is how far Shinsekai sits below where it was
# drawn before the avenue went in (issue #151): its rows below are written as
# their old numbers + S.
CANAL_Y0, CANAL_Y1 = 20, 22
AVENUE_Y = 25                    # top kerb row of the three-cell avenue
S = 6
b = rg.Builder(W, H)

b.fill('grass-autotile')

# ---- rail corridor across the north (ambient trains run along the track) ------
b.autotile('gravel-autotile', rect(0, 3, W - 1, 5))
for x in range(W):
    b.put('Over Floor', x, 4, 'train-track_0_0')
for x in range(1, W - 1):
    b.fence(x, 2, x)                                  # north fence line
for x in list(range(1, 10)) + list(range(27, W - 1)):
    b.fence(x, 6, x)                                  # south fence, gap at the platform
for y in (3, 4, 5):                                   # caps at the corridor ends
    if not ks.is_open('Osaka', 'w'):                  # not where the line carries on west (or east)
        b.stamp('shrub-small', 0, y)                  # across the stitched city: bushes on the track there
    if not ks.is_open('Osaka', 'e'):
        b.stamp('shrub-small', W - 1, y)

# ---- station platform + station house -----------------------------------------
b.autotile('light-concrete-autotile', rect(10, 6, 22, 8))
b.stamp('lamp-blue', 11, 7); b.stamp('lamp-blue', 21, 7)
b.stamp('vending-white', 15, 6); b.stamp('vending-red', 17, 6)
for i, px in enumerate((12, 16, 19)):
    b.paver(px, 8, i)
station_door = b.stamp('house-blue', 23, 4, seal=False)[0]   # door -> OsakaStation

# ---- ground (issue #396): paved from hedge to hedge, in bands. Grey brick under the
#      north fronts, the canal's boardwalk on both banks (three rows north, the
#      one-row quay south), Shinsekai's retro paving from the avenue to the fence -
b.autotile('grey-brick-autotile', rect(2, 9, 47, 16))
b.autotile('osaka-boardwalk-autotile', rect(2, 17, 47, CANAL_Y0 - 1))
b.autotile('osaka-boardwalk-autotile', rect(2, CANAL_Y1 + 1, 47, AVENUE_Y - 1))   # row 24 is repainted below
b.autotile('osaka-retro-paving-autotile', rect(2, AVENUE_Y + 4, 47, H - 3))
# the main street (columns 22-27, station to avenue) and the bridge deck (two cells
# wider, rows 19-24) are the darker brick, and so are the avenue's two pavements,
# which run out to the map's edge with it. One region, so the paving has no seam
# where the street meets the avenue. The street has no roadway (#396): you walk it.
STREET_X0, STREET_X1 = 23, 26
DECK_X0, DECK_X1 = 21, 28
b.autotile('flat-grey-brick-autotile',
           rect(STREET_X0 - 1, 10, STREET_X1 + 1, AVENUE_Y - 1) + rect(DECK_X0, 19, DECK_X1, AVENUE_Y - 1)
           + rect(0, AVENUE_Y - 1, W - 1, AVENUE_Y + 3))

# ---- Canal-side Avenue, the room's one road: the standard three-cell road (kerb,
#      centre line, kerb) from one edge of the map to the other. The main street
#      crosses it on a signalled zebra crossing, as wide as the street
#      (TrafficLights.js runs the lamps); the centre line stops for the stripes -----
for x in range(W):
    crossing = STREET_X0 <= x <= STREET_X1
    b.put('Floor', x, AVENUE_Y, 'road-edge-top_0_0')
    b.put('Floor', x, AVENUE_Y + 1, 'road-plain_0_0' if crossing else 'road-div-horizontal_0_0')
    b.put('Floor', x, AVENUE_Y + 2, 'road-edge-bottom_0_0')
for x in range(STREET_X0, STREET_X1 + 1):
    b.stamp('crossing-h', x, AVENUE_Y)
b.stamp('traffic-light', STREET_X0 - 1, AVENUE_Y - 3)     # 1x3: base on the north pavement (22,24)
b.stamp('traffic-light', STREET_X1 + 1, AVENUE_Y + 1)     # base on the south pavement (27,28)

# ---- Dotonbori: the entrance arch astride the main street ---------------------
ARCH = (21, 12)
b.stamp('dotonbori-arch', *ARCH)
b.stamp('lantern-red', 20, 10); b.stamp('lantern-red', 29, 10)

# ---- west of the street: an office block, the trips' own four-storey house and
#      the discount store (ドン・タコーテ — Dotonbori's Don Quijote, by the arch
#      and across from its ferris wheel). City buildings come from
#      tools/extract_city.py; all feet on row 16-17 so the row reads as one
#      street front. Doors sealed here: the discount store's opens into
#      DonTakoteOsaka (tools/generate_discount_stores.py builds the shop floor;
#      issue #91), and the house's is opened, and kept through a rebuild of this
#      room, by the tool that builds its floors (issue #69; roomgen.OWNED_DOORS). -----
b.stamp('highrise-blue', 3, 7); b.stamp('devhouse-osaka', 9, 10)
store_door = b.stamp('discount-store', 13, 9, seal=False)[0]
b.stamp('lantern-red', 8, 16); b.stamp('lantern-red', 12, 16)
b.stamp('vending-white', 18, 13); b.stamp('vending-red', 19, 13)
for x in (11, 16):                                # (none at 6: the office block's feet are on
    b.stamp('lamp-blue', x, 18)                   #  row 17, a lamp there stood beside its door)

# ---- east of the street: the oval ferris wheel on the canal bank --------------
WHEEL = (33, 7)
b.stamp('dotonbori-wheel', *WHEEL)
# the gondola you board (issue #242): down at the ground under the three that hang on the wheel's
# west side, outside the legs - the gap between them stays empty and open (#241). Bumping it is
# one turn of the wheel (src/ViewRide.js); the art is tools/generate_wheel_art.py's
BOARDING = (WHEEL[0], WHEEL[1] + 10)
b.prop('wheel-boarding_0_0', *BOARDING, 2, 2)
b.stamp('lamp-blue', 31, 18); b.stamp('lamp-blue', 46, 18)
b.stamp('shrub-small', 46, 10); b.stamp('shrub-small', 46, 13)

# ---- the Dotonbori canal (issue #61): open water three rows wide, from one
#      edge of the map to the other - rock rim along both banks, no end caps -
#      interrupted only by the bridge deck (eight cells: the road and two cells
#      of pavement each side, #139). The water tiles stop at the deck's edge;
#      the `waterways` entry at the bottom of this file tells AmbientBoats the
#      channel carries on under it.
for x in [x for x in range(W) if not DECK_X0 <= x <= DECK_X1]:
    for y in range(CANAL_Y0, CANAL_Y1 + 1):
        role = 'edge-n' if y == CANAL_Y0 else 'edge-s' if y == CANAL_Y1 else 'center'
        b.put('Water', x, y, f'pond-autotile_{role}'); b.solid(x, y)
# the deck reads as a bridge (issue #180; tools/make_bridge_tiles.py): a stone
# parapet down each side of it over the water - a strip on the outer edge of
# the pavement cell, not solid, so the two-cell pavement (#139) keeps its width -
# and the deck's shadow on the water against it. A boat sails into the shadow
# before it goes under.
for y in range(CANAL_Y0, CANAL_Y1 + 1):
    b.put('Non-Collidables', DECK_X0, y, 'bridge-parapet-w_0_0')
    b.put('Non-Collidables', DECK_X1, y, 'bridge-parapet-e_0_0')
    b.put('Non-Collidables', DECK_X0 - 1, y, 'bridge-shade-w_0_0')
    b.put('Non-Collidables', DECK_X1 + 1, y, 'bridge-shade-e_0_0')
# south bridgehead: the lanterns stand on the bank, their heads against the water
b.stamp('lantern-red', DECK_X0 - 1, CANAL_Y1); b.stamp('lantern-red', DECK_X1 + 1, CANAL_Y1)

# ---- Shinsekai: Tsutenkaku on the axis of the street, on open paving ---------
TOWER = (21, 23 + S)
b.stamp('tsutenkaku', *TOWER)
# The tower garden: the tower is 13 cells tall and stands on the street's axis,
# so without this the main street would run BEHIND it and hide the player for
# ten cells. A thicket fills the ground behind the shaft and deck; the street
# crosses the avenue and you walk round it down to the plaza (rows 38-43).
for gy in range(24 + S, 32 + S, 2):
    for gx in range(22, 28, 2):
        for cx, cy in rect(gx, gy, gx + 1, gy + 1):
            b.put('Floor', cx, cy, 'grass-autotile_center')
        b.stamp('shrub-large', gx, gy)
b.stamp('lantern-red', 19, 35 + S); b.stamp('lantern-red', 30, 35 + S)
for x in (8, 13, 36, 41):
    b.stamp('lamp-blue', x, 36 + S)

# ---- street accessories (issue #19; tools/extract_street.py): bikes and a
#      scooter on the north bank, outside the discount store (clear of its door
#      at column 15), and a utility pole. The zebra crossing and its signals are
#      with the avenue, above. -------------------------------------------------
b.stamp('bicycle-blue', 13, 17); b.stamp('bicycle-orange', 14, 17); b.stamp('scooter-grey', 18, 17)
b.stamp('utility-pole', 19, 16)

# ---- borders: hedges west / east, a fence along the south ---------------------
#      (continuous — a gap would let the player slip round behind the fences)
#      The hedge is two cells deep and solid on every row except the canal's
#      (water, solid anyway) and the avenue's five (pavement, road, pavement),
#      where the street leaves town: you can walk it to the edge of the map.
for y in list(range(8, CANAL_Y0, 2)) + list(range(AVENUE_Y + 5, H - 2, 2)):
    b.stamp('shrub-large', 0, y); b.stamp('shrub-large', W - 2, y)
for y in (CANAL_Y1 + 1, AVENUE_Y + 4):                # the bank row, and the odd row below the avenue
    for x in (0, 1, W - 2, W - 1):
        b.stamp('shrub-small', x, y)
b.stamp('shrub-small', 0, H - 2); b.stamp('shrub-small', W - 1, H - 2)
for y in (6, 7):
    b.stamp('shrub-small', 0, y); b.stamp('shrub-small', W - 1, y)
for i, x in enumerate(range(1, W - 1)):
    b.fence(x, H - 2, i)

# ---- keep the player off the ballast: the south fence has a gap at the
#      platform, so a platform-edge fence closes the gravel row behind it -------
for x in range(10, 27):
    if f'{x},5' not in b.L['Colliders']:
        b.fence(x, 5, x)

# ---- the seam with Himeji (tools/kansai.py): the avenue's pavement runs on west,
#      so its end tiles are straight edges, not the rounded corners of a town's
#      end; a fingerpost beside it says what is each way ---------------------------
if ks.is_open('Osaka', 'w'):
    b.put('Floor', 0, ks.O_AVENUE[0], 'flat-grey-brick-autotile_edge-n')
    b.put('Floor', 0, ks.O_AVENUE[-1], 'flat-grey-brick-autotile_edge-s')
    b.stamp('kansai-fingerpost', 2, ks.O_AVENUE[-1])  # feet on (2, 29), beside the pavement
# ...and the seam with Nara (issue #268), the same at the east end of the avenue
if ks.is_open('Osaka', 'e'):
    b.put('Floor', W - 1, ks.O_AVENUE[0], 'flat-grey-brick-autotile_edge-n')
    b.put('Floor', W - 1, ks.O_AVENUE[-1], 'flat-grey-brick-autotile_edge-s')
    b.stamp('nara-fingerpost', W - 3, ks.O_AVENUE[-1])   # feet on (47, 29)

# The ways out: the station house door into OsakaStation, and the avenue west
# into Himeji and east into Nara (the seam cells carry hidden transporters for
# ?stitch=0; stitched, you just walk: west five, then east five, in the row order
# of ks.JOINS). The discount store's door leads to its own interior and back.
# NPCs are placed here by the blog pipeline (tools/blog_to_npc.py) — keep them.
prev = cfg['rooms'].get('Osaka', {})
b.finish()      # picket fences + solid tracks: the room is complete without a post-pass
cfg['rooms']['Osaka'] = b.room('Osaka', npcs=prev.get('npcs', []), transporters=[
    # into the station at its entry cell (generate_stations.py: a large station's is not 11,11)
    rg.transporter(station_door[0], station_door[1], 'OsakaStation',
                   *cfg.get('stations', {}).get('OsakaStation', {}).get('entry', [11, 11]), hidden=True),
    don.door_transporter('Osaka', store_door),
] + ks.seams('Osaka'))
# the canal is navigable (src/AmbientBoats.js): cells, inclusive. `under` is the
# bridge deck - a boat is not drawn there, so it passes beneath the street.
cfg['rooms']['Osaka']['waterways'] = [
    {'axis': 'h', 'row': CANAL_Y0, 'rows': CANAL_Y1 - CANAL_Y0 + 1, 'from': 0, 'to': W - 1,
     'under': [[DECK_X0, DECK_X1]]},
]

rg.save_config(cfg)
print(f'Osaka {W}x{H}; station house door at {station_door} -> OsakaStation; '
      f'arch at {ARCH}, ferris wheel at {WHEEL}, Tsutenkaku at {TOWER}')
