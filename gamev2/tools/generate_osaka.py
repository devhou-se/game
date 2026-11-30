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
          Quijote", issue #18 - its door leads into DonTakoteOsaka_15_16, issue #91);
          the oval FERRIS WHEEL to the east, a gondola at its foot to board
          (issue #242: bump it for one turn and the view, src/ViewRide.js).
          Osaka's own fronts (issue #397) fill the rest of the row: neon
          poles by the Devhouse, the okonomiyaki front, the crab restaurant,
          MOS BURGER (issue #377) at the east end, whose door opens into a
          restaurant of its own (tools/generate_mos.py); on the boardwalk the river
          cruise's BOAT PIER and a low canal rail, open under the wheel.
          CoCo Ichibanya (issue #376) stands in the station row east of the
          station house; its door is opened by tools/generate_coco.py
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

  south   Shinsekai, through the SHINSEKAI GATE at the foot of the crossing:
          TSUTENKAKU TOWER on the street's axis (the back of its archway is the
          door into its lift lobby and up to its deck, issue #519), a row of fronts either side
          of it with feet on row 37 (kushikatsu, shogi, gyoza, arcade,
          shooting gallery, standing bar, ramen) over a plaza lit by paper
          lanterns (issue #397), and a FAMILY MART at the top of it, its back to
          the avenue (issue #374: its door leads into KonbiniOsaka_12_32, built by
          generate_konbinis.py). A garden thicket fills the ground
          behind the tower, so you walk round it (nobody walks hidden
          behind a 13-cell sprite). The city buildings follow the same rule
          through their prefabs: solid from the ground up, only the top two
          rows (the roof line) are walk-behind

The landmarks and fronts are prefabs (tools/make_prefabs.py) whose art comes from
tools/extract_dotonbori.py (real GuttyKreum Dotonbori art: the arch, the wheel) and
tools/generate_osaka_art.py (everything else, Tsutenkaku included, issue #397;
tools/generate_tsutenkaku.py draws the old placeholder, no longer placed). Deterministic and
idempotent: rebuilds rooms.Osaka from scratch each run, keeping any NPCs the
blog pipeline has placed there.

Run from gamev2/:
    python3 tools/extract_dotonbori.py
    python3 tools/extract_city.py                 # high-rises + discount store
    python3 tools/generate_tsutenkaku.py
    python3 tools/generate_tsutenkaku_deck_art.py # the entrance seen through Tsutenkaku's archway (issue #519)
    python3 tools/extract_street.py               # traffic light, crossing, kerb props
    python3 tools/make_road_tiles.py              # lane + corner road pieces, no longer placed here
    python3 tools/make_bridge_tiles.py            # the bridge's parapet + shadow (Pillow)
    python3 tools/generate_discount_art.py        # the discount store's interior signage
    python3 tools/generate_osaka_art.py           # the fronts, props and ground (Pillow)
    python3 tools/generate_mos_art.py             # MOS Burger's front and its kit (Pillow)
    python3 tools/generate_family_mart_art.py     # the Family Mart and its pole sign (Pillow)
    python3 tools/generate_coco_art.py            # CoCo Ichibanya's front and its interior kit (Pillow)
    python3 tools/make_prefabs.py
    python3 tools/generate_osaka.py
    python3 tools/generate_houses.py Osaka
    python3 tools/generate_houses.py --lobbies Osaka   # prints the interiors to re-seed and lint below
    python3 tools/generate_houses.py --shops Osaka     # ShopOsaka_19_16, ShopOsaka_30_16, ShopOsaka_6_37, ShopOsaka_10_37, ShopOsaka_15_37, ShopOsaka_34_37, ShopOsaka_39_37, ShopOsaka_41_37, ShopOsaka_45_37 (issues #398, #474, #472, #473, #471, #470), likewise
    python3 tools/districts.py
    python3 tools/generate_discount_stores.py Osaka   # DonTakoteOsaka_15_16 (the door is wired here)
    python3 tools/generate_konbinis.py Osaka      # KonbiniOsaka_12_32, the Family Mart (then this tool again)
    python3 tools/generate_coco.py                # CoCo Ichibanya's room (and the door into it)
    python3 tools/generate_stations.py            # builds OsakaStation + registry
    python3 tools/generate_mos.py                 # MOS Burger's room (the door is wired there)
    python3 tools/config_to_tiled.py Osaka OsakaStation DonTakoteOsaka_15_16 KonbiniOsaka_12_32   # and those interiors
    node tools/play.js lint Osaka OsakaStation DonTakoteOsaka_15_16 KonbiniOsaka_12_32            # and those interiors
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
COCO = (30, 6)                   # CoCo Ichibanya's top-left (issue #376): 3x4, its back in the station row's fence
COCO_X = range(COCO[0], COCO[0] + 3)
b = rg.Builder(W, H)

b.fill('grass-autotile')

# ---- rail corridor across the north (ambient trains run along the track) ------
b.autotile('gravel-autotile', rect(0, 3, W - 1, 5))
for x in range(W):
    b.put('Over Floor', x, 4, 'train-track_0_0')
for x in range(1, W - 1):
    b.fence(x, 2, x)                                  # north fence line
for x in list(range(1, 10)) + list(range(27, W - 1)):
    if x not in COCO_X:                               # (CoCo Ichibanya's back stands in the line there)
        b.fence(x, 6, x)                              # south fence, gap at the platform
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
#      the discount store (ドン・キホーテ - Dotonbori's Don Quijote, by the arch
#      and across from its ferris wheel). City buildings come from
#      tools/extract_city.py; all feet on row 16-17 so the row reads as one
#      street front. Doors sealed here: the discount store's opens into
#      DonTakoteOsaka_15_16 (tools/generate_discount_stores.py builds the shop floor;
#      issue #91), and the house's is opened, and kept through a rebuild of this
#      room, by the tool that builds its floors (issue #69; roomgen.OWNED_DOORS). -----
b.stamp('highrise-blue', 3, 7); b.stamp('devhouse-osaka', 9, 10)
store_door = b.stamp('discount-store', 13, 9, seal=False)[0]
# Osaka's own fronts (issue #397; art by tools/generate_osaka_art.py): a pole of neon
# signs either side of the Devhouse, the okonomiyaki front between the store and the
# arch. Every front's door is sealed here; nine are opened, and kept through a
# rebuild, by `generate_houses.py --shops Osaka` (issues #398, #470, #471, #472, #473, #474), and so is
# Tsutenkaku's (issue #519, below): the okonomiyaki
# house (ShopOsaka_19_16), the crab house (ShopOsaka_30_16), the kushikatsu counter, the shogi parlour, the gyoza izakaya, the retro arcade, the
# shooting gallery, the stand bar and the dragon ramen shop (ShopOsaka_6_37, ShopOsaka_10_37, ShopOsaka_15_37, ShopOsaka_34_37, ShopOsaka_39_37, ShopOsaka_41_37, ShopOsaka_45_37, in Shinsekai). The others stay shut.
for x in (8, 12):
    b.stamp('osaka-neon-lanterns', x, 14)          # feet on row 16
b.stamp('osaka-okonomiyaki-front', 18, 13)         # door (19, 16)

# ---- east of the arch, the first front out of the station: CoCo Ichibanya (issue #376).
#      Sealed here: tools/generate_coco.py finds it by its sprite, opens its door (31,9)
#      into its own room, and roomgen.OWNED_DOORS keeps that door through a rebuild ------
b.stamp('coco-ichibanya', *COCO)

# ---- east of the street: the oval ferris wheel on the canal bank --------------
WHEEL = (33, 7)
b.stamp('dotonbori-wheel', *WHEEL)
# the gondola you board (issue #242): down at the ground under the three that hang on the wheel's
# west side, outside the legs - the gap between them stays empty and open (#241). Bumping it is
# one turn of the wheel (src/ViewRide.js); the art is tools/generate_wheel_art.py's
BOARDING = (WHEEL[0], WHEEL[1] + 10)
b.prop('wheel-boarding_0_0', *BOARDING, 2, 2)
# the crab restaurant between the arch and the wheel, and a tenant tower of bars at the
# east end of the row; feet on row 16 like the rest of the north bank
b.stamp('osaka-crab-restaurant', 29, 12)           # door (30, 16)
b.stamp('shrub-small', 46, 10)
b.stamp('mos-front', 45, 13)                       # MOS Burger (issue #377): door (46, 16)

# ---- the boardwalk (rows 17-19): blue lamps at either end (none between the crab and
#      the wheel: (32, 17-19) is the boardwalk's way east past the gondola), menu
#      boards, the river cruise's pier, and a low rail with lamp posts along the canal.
#      The pier's sign row (11-13, 17) is the one way from the street west to the
#      Devhouse door and the office block's: you walk behind it and the booth fades.
for x in (9, 47):
    b.stamp('lamp-blue', x, 18)
b.prop('osaka-menu-board_0_0', 20, 17)
PIER = (11, 17)
b.stamp('osaka-boat-pier', *PIER)                  # its gangway gate (13, 19) open
# the rail: a post on the first cell of a run, every third and the last; none on the
# pier, the bridge deck (21-28) or under the wheel (32-44), where the boardwalk's
# row 19 is the way round the gondola and onto the wheel's ground
for x0, x1 in ((2, 10), (14, 20), (29, 31), (45, 47)):
    for x in range(x0, x1 + 1):
        post = (x - x0) % 3 == 0 or x == x1
        b.prop('osaka-canal-rail-post_0_0' if post else 'osaka-canal-rail_0_0', x, 19)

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
# the lift hall's front, flat, seen through the archway (art: tools/generate_tsutenkaku_deck_art.py). The two
# door cells under it, the archway's back row, are opened by `generate_houses.py --shops Osaka` into the
# tower's lift lobby (issue #519); the stamp seals them and roomgen keeps them open through a rebuild
b.put('Over Floor', TOWER[0] + 3, TOWER[1] + 10, 'tsutenkaku-entrance_0_0')
# The tower garden: the tower is 13 cells tall and stands on the street's axis,
# so without this the main street would run BEHIND it and hide the player for
# ten cells. A thicket fills the ground behind the shaft and deck; the street
# crosses the avenue and you walk round it down to the plaza (rows 38-43).
for gy in range(24 + S, 32 + S, 2):
    for gx in range(22, 28, 2):
        for cx, cy in rect(gx, gy, gx + 1, gy + 1):
            b.put('Floor', cx, cy, 'grass-autotile_center')
        b.stamp('shrub-large', gx, gy)

# ---- the Shinsekai gate (issue #397) at the south end of the crossing: its posts on
#      the pavement (22, 28) and (26, 28), the gateway (23-25, 28) open, the sign over
#      the crossing (it fades over the player, the way the Dotonbori arch does) -----
GATE = (22, 25)
b.stamp('osaka-shinsekai-arch', *GATE)

# ---- Shinsekai's fronts, feet on row 37, either side of the tower's walks (columns
#      18-21 and 28-31): the west block on columns 4-18, the east block on 32-47.
#      Doors sealed here; the kushikatsu counter's, the gyoza izakaya's, the shogi parlour's, the shooting
#      gallery's, the tachinomi's and the dragon ramen shop's are opened by `generate_houses.py
#      --shops Osaka` (ShopOsaka_6_37, ShopOsaka_10_37, ShopOsaka_15_37, ShopOsaka_34_37, ShopOsaka_39_37, ShopOsaka_41_37, ShopOsaka_45_37, issues #398, #470, #471, #473 and #474), the rest stay shut. The plaza (rows 38-43) is open, lit
#      by paper lanterns, with the lucky idol and the pufferfish in it. -------------
FEET = 37
def front(name, x, h):
    b.stamp(name, x, FEET - h + 1)

front('osaka-oni-kushikatsu', 4, 5)                # door (6, 37)
b.prop('osaka-beer-crates_0_0', 8, FEET)
front('osaka-shogi-parlour', 9, 4)                 # door (10, 37)
front('osaka-gacha-row', 12, 2)
front('osaka-gyoza-izakaya', 14, 5)                # door (15, 37)
b.prop('osaka-menu-board_0_0', 18, FEET)
front('osaka-retro-arcade', 32, 5)                 # door (34, 37)
front('osaka-gacha-single', 36, 2)
front('osaka-shooting-gallery', 37, 4)              # door (39, 37)
front('osaka-tachinomi', 40, 4)                    # door (41, 37)
b.put('Tops', 42, 35, 'osaka-fugu-sign_0_0')       # hangs off the tachinomi's wall
b.prop('osaka-beer-crates_0_0', 43, FEET)
front('osaka-dragon-ramen', 44, 5)                 # door (45, 37)
b.prop('osaka-queue-rope_0_0', 46, FEET + 1)       # beside the ramen's door front (45, 38)
b.prop('osaka-queue-rope_0_0', 47, FEET + 1)
for y, xs in ((30, (10, 18, 31, 39)), (41, (8, 13, 19, 30, 36, 41))):
    for x in xs:
        b.stamp('osaka-shinsekai-lanterns', x, y)  # feet on rows 31 and 42
b.stamp('osaka-lucky-idol', 10, 39)                # feet on row 41
b.stamp('osaka-fugu-lantern', 38, 39)
# ---- the Family Mart (issue #374) at the top of Shinsekai, its back to the avenue: the
#      door (12, 32) opens south onto the paving between the shogi parlour and the gyoza
#      izakaya, and tools/generate_konbinis.py wires it to KonbiniOsaka_12_32 (kept below, the
#      way every 7-Eleven town keeps its store's) ----------------------------------------
KONBINI = (11, 29)
konbini_door = b.stamp('family-mart', *KONBINI, seal=False)[0]
b.stamp('sign-family-mart', KONBINI[0] + 3, KONBINI[1] + 1)   # the pole sign: its foot on (14, 31)

# ---- street accessories (issue #19; tools/extract_street.py): a scooter on the
#      boardwalk by the okonomiyaki front. The zebra crossing and its signals are
#      with the avenue, above. -------------------------------------------------
b.stamp('scooter-grey', 18, 17)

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
konbini_entry = rg.kept_door(prev, konbini_door, 'Konbini')
if not konbini_entry:
    b.solid(*konbini_door)      # sealed until generate_konbinis.py has built the store
b.finish()      # picket fences + solid tracks: the room is complete without a post-pass
cfg['rooms']['Osaka'] = b.room('Osaka', npcs=prev.get('npcs', []), transporters=[
    # into the station at its entry cell (generate_stations.py: a large station's is not 11,11)
    rg.transporter(station_door[0], station_door[1], 'OsakaStation',
                   *cfg.get('stations', {}).get('OsakaStation', {}).get('entry', [11, 11]), hidden=True),
    don.door_transporter('Osaka', store_door),
] + ks.seams('Osaka') + ([konbini_entry] if konbini_entry else []))
# the canal is navigable (src/AmbientBoats.js): cells, inclusive. `under` is the
# bridge deck - a boat is not drawn there, so it passes beneath the street.
cfg['rooms']['Osaka']['waterways'] = [
    {'axis': 'h', 'row': CANAL_Y0, 'rows': CANAL_Y1 - CANAL_Y0 + 1, 'from': 0, 'to': W - 1,
     'under': [[DECK_X0, DECK_X1]]},
]

rg.save_config(cfg)
print(f'Osaka {W}x{H}; station house door at {station_door} -> OsakaStation; '
      f'arch at {ARCH}, ferris wheel at {WHEEL}, Tsutenkaku at {TOWER}')
