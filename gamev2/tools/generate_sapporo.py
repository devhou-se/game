#!/usr/bin/env python3
"""generate_sapporo.py — "Sapporo", Hokkaido's city, in winter (issue #43).

A generated room (roomgen + prefabs, the generate_osaka.py recipe). Reachable
by train: the doors under the station's star clock on the north side lead
into the SapporoStation interior (built by generate_stations.py); and on foot
along Route 12, its neighbour in the stitched HokkaidoCity (issue #444,
tools/hokkaido.py): Minami-Odori ends at the east edge (rows 31-33), where the
route's path to Asahikawa starts, and the rail corridor runs on across the seam. Unlike the other towns it
is laid out on a street GRID, the way Sapporo is.

It was rebuilt district by district (issue #219, four stages) into five
districts with ground and buildings of their own:

  SAPPORO STATION FRONT   grey stone slabs (brown-brick-autotile; it stood on
          the arcade's red brick until stage 3 gave that to Tanukikoji alone).
          The station front with the star clock stands across the rail line; its
          plaza runs down to Kita-Odori west of the avenue. West of the plaza,
          on the same slabs, the red-brick government hall (Akarenga; its door opens into a history
          hall, issue #518) and the glass KITA office block, then the discount store.
  CLOCK TOWER BLOCK       dark setts (flat-grey-brick-autotile), east of the
          avenue: the SAPPORO CLOCK TOWER where it always stood (its door opens
          into the clock's hall, issue #518) and the red-brick office block in
          the north-east corner.
  ODORI PARK              the snow festival on a packed-snow path (stage 2).
  TANUKIKOJI              the covered shopping arcade south of Minami-Odori, on
          red basket-weave brick (arcade-brick-autotile, its alone): two
          stretches of one street, west and east of the station avenue. Its
          north row (rows 34-37) is shopfronts under one glass roof - the
          souvenir shop, the TANUKI KOJI gate you walk through from
          Minami-Odori, the crab shop; across the avenue the drugstore and the
          town's 7-Eleven - with an upright sign at each end; its south row
          (rows 40-42) is the backs of the next street's shops, whose roof
          overhangs the street's southern row (you walk under it and it
          fades). The three shops open into shop interiors
          (tools/generate_houses.py --shops Sapporo; roomgen.SHOP_DOORS).
          No townhouse is left in Sapporo, so it has no House interior.
  SUSUKINO                the neon crossing, south of the arcade's back row
          (stage 4; the room grew eight rows south for it, 56x43 -> 56x51). Its
          ground is dark wet asphalt with the neon lying in it
          (susukino-asphalt-autotile, its alone) and the streetcar's rails:
          one east-west street (rows 47-49) with the track down its middle (tram-rail-h on row 48, tram-rail-cross where
          the station avenue meets it). The three north-south streets run down
          to it. East of the avenue, on its corner, the neon building with the
          Nikka board (a lobby: roomgen.TOWER_DOORS) and the karaoke bar (a shop
          floor whose counter is a bar: roomgen.SHOP_DOORS); west of it the
          ramen alley - one row (45) behind a ploughed bank, three counters
          under noren against the arcade's back wall, entered under the ramen
          gate from the street. A bump on a counter sells (Shop.VENUES.ramen).
          The streetcar is declared, not placed: rooms.Sapporo.tramways, run by
          src/AmbientTrams.js - a shuttle you can ride (issue #550) along
          row 48 between the hedges, with a stop outside the alley (the bench
          and sign on the south kerb), and back mirrored.

  The two office blocks open into lobbies (tools/generate_houses.py --lobbies
  Sapporo; their doors are in roomgen.TOWER_DOORS, and roomgen.save_config
  keeps them through a rebuild). No generic townhouse stands in the north.

The south-west and south-east corners beside the arcade are plain snow with
trees, fenced along row 42.

Streets: two east-west (rows 20-22 and 31-33) and three north-south (columns
14-16, 30-32 the station avenue, and 44-46), plain asphalt where they cross,
and Susukino's tram street across the south.
You can walk on them - there is no traffic.

Nobody gets lost behind a building: the west row is closed by a shrub in each
gap between its buildings and a hedge behind them; the station front, the
government hall and the office blocks collide up to their roof lines and the
Clock Tower and the TV Tower along their silhouettes (tools/make_prefabs.py),
so only a roof tip, a rooftop board or the TV Tower's thin mast is ever
between the player and the camera.

Landmark art is drawn by tools/generate_hokkaido.py (the two towers) and
tools/generate_sapporo_art.py (everything else of Sapporo's own). Deterministic and
idempotent: rebuilds rooms.Sapporo from scratch each run, keeping any NPCs the
blog pipeline has placed there and the konbini door generate_konbinis.py wired
(on a first build there is none to keep: the door is sealed until that runs).
Fences and tracks are finished here (b.finish()), so a re-run on an unchanged
world changes nothing - tools/check_generators.py (issue #107).

Run from gamev2/:
    python3 tools/generate_hokkaido.py            # sprites (needs Pillow)
    python3 tools/generate_sapporo_art.py         # sprites + their spriteMetadata (needs Pillow)
    python3 tools/make_prefabs.py
    python3 tools/generate_sapporo.py
    python3 tools/generate_konbinis.py Sapporo    # KonbiniSapporo_39_37 + its door (first build, or the store moved)
    python3 tools/generate_discount_stores.py Sapporo   # DonTakoteSapporo_18_18 (door wired here)
    python3 tools/generate_stations.py            # builds SapporoStation + registry
    python3 tools/generate_houses.py Sapporo            # removes the House interiors of townhouses that are gone
    python3 tools/generate_houses.py --shops Sapporo    # ShopSapporo_<x>_<y> (Tanukikoji's three shops, the karaoke bar, the Akarenga, the Clock Tower)
    python3 tools/generate_houses.py --lobbies Sapporo  # LobbySapporo_<x>_<y> (the two office blocks, the neon corner)
    python3 tools/generate_chikagai.py Sapporo          # ChikagaiSapporo (the underground arcade) + its four entrances
    node tools/play.js lint Sapporo            (and SapporoStation, KonbiniSapporo_39_37)
    python3 tools/config_to_tiled.py Sapporo SapporoStation KonbiniSapporo_39_37 DonTakoteSapporo_18_18
"""
import chikagai
import hokkaido as hk
import roomgen as rg
from roomgen import rect
import generate_discount_stores as don

cfg = rg.load_config()

W, H = 56, 51            # 43 rows until stage 4 added Susukino's eight
assert (W, H) == hk.SIZE['Sapporo']
b = rg.Builder(W, H)

b.fill('snow-autotile')


# ---- streets ---------------------------------------------------------------------
def hroad(y, x0, x1):
    """The cells of a three-row road along rows y..y+2."""
    return rect(x0, y, x1, y + 2)


def vroad(x, y0, y1):
    """The cells of a three-column road down columns x..x+2."""
    return rect(x, y0, x + 2, y1)


KITA, MINAMI = 20, 31                 # the two east-west streets (top rows)
WEST, AVENUE, EAST = 14, 30, 44       # the three north-south streets (left columns)

# ---- rail corridor across the north (ambient trains run along the track) ------
# gravel with a snow bank, not a grass fringe; the east end runs on into Route 12 (tools/hokkaido.py)
b.paint('gravel-snow', rect(0, hk.RAIL[0], W - 1, hk.RAIL[-1]), joined=[(W, y) for y in hk.RAIL])
for x in range(W):
    b.put('Over Floor', x, 4, 'train-track_0_0')
for x in range(1, W):
    b.fence(x, 2, x)                                  # north fence line, on into Route 12's
for x in list(range(1, 24)) + list(range(34, W)):
    b.fence(x, 6, x)                                  # south fence, up to the station's wings, and on into Route 12's
for y in (3, 4, 5):                                   # snowy caps at the corridor's west end
    b.stamp('shrub-small-snow', 0, y)
for x in range(3, W - 3, 6):                          # drifts beyond the tracks
    b.stamp('shrub-large-snow', x, 0)

# ---- the two northern districts' own ground (issue #219, stage 1) ---------------
STATION_BRICK = 'brown-brick-autotile'        # Sapporo Station front: grey stone slabs (the red brick is Tanukikoji's)
ARCADE_BRICK = 'arcade-brick-autotile'        # Tanukikoji: red basket-weave brick, nowhere else
CLOCK_SETTS = 'flat-grey-brick-autotile'      # Clock Tower block: dark setts
STATION = (24, 4)                             # the station front, 10x7: its feet on row 10
# Station front: the strip the station stands on and the yard east of it, the
# plaza down to Kita-Odori, and the forecourt of the row west of the plaza
b.autotile(STATION_BRICK, set(rect(23, 7, 38, 10)) | set(rect(23, 11, 29, 18)))
b.autotile(STATION_BRICK, rect(2, 17, 15, 18))
# Clock Tower block: one square from the avenue to the east hedge
b.autotile(CLOCK_SETTS, rect(34, 12, 53, 18))

# ---- the station front, across the rail line: the track runs behind it and the
#      doors under the star clock (a pair) open onto the plaza -> SapporoStation --
station_doors = b.stamp('sapporo-station-front', *STATION, seal=False)

# ---- paving: the pavements, Odori's path, the TV Tower's plaza -------------------
b.autotile('light-concrete-autotile', rect(2, 19, 53, 19))       # north pavement of Kita-Odori
# Tanukikoji (issue #219, stage 3): two stretches of one east-west street, either
# side of the station avenue. The arcade's north row stands on Minami-Odori's
# kerb, so the street's south pavement and the lane along the south fence stop
# at the arcade and go on beyond it
ARCADE = ((17, 29), (33, 43))         # each stretch's first and last column
NORTH_ROW, STREET, SOUTH_ROW = 34, (38, 40), 40      # shopfronts' top row; the street's rows; the south row's top row
GATE = (21, NORTH_ROW)                # the TANUKI KOJI gate, 4x4: you walk through columns 22-23
in_arcade = lambda x: any(x0 <= x <= x1 for x0, x1 in ARCADE)
for row in (34, 41):                  # the south pavement of Minami-Odori; the lane along the south fence
    b.autotile('light-concrete-autotile', [(x, row) for x in range(2, 54) if not in_arcade(x)])
b.autotile(ARCADE_BRICK, set().union(*(rect(x0, STREET[0], x1, STREET[1]) for x0, x1 in ARCADE))
           | set(rect(GATE[0] + 1, NORTH_ROW, GATE[0] + 2, NORTH_ROW + 3)))     # ...and the way in under the gate
# Odori Park's own ground (issue #219, stage 2): a path of packed snow down the
# middle of the boulevard, opening into a court, a plaza and four ways in
ODORI_PATH = 'snow-path-autotile'
b.autotile(ODORI_PATH, set(rect(9, 26, 46, 27))                      # the path, block to block
           | set(rect(3, 27, 10, 29)) | set(rect(9, 23, 10, 25)) | set(rect(6, 30, 7, 30))    # west: the sculpture court
           | set(rect(20, 24, 26, 29)) | set(rect(22, 23, 24, 23)) | set(rect(22, 30, 24, 30))   # middle: the fountain's plaza
           | set(rect(35, 23, 36, 25)) | set(rect(38, 28, 39, 30)))                           # east: the lawn's two ways in
b.autotile('grey-brick-autotile', rect(47, 23, 53, 30))          # the TV Tower's plaza

assert tuple(range(MINAMI, MINAMI + 3)) == hk.ROAD
# Susukino (issue #219, stage 4): the rows the room grew by. BACK is the strip
# behind its buildings (closed), FEET the row they stand on, then the tram
# street: asphalt, the rails, asphalt, and the kerb that closes the town
BACK, FEET, TRAM_STREET, RAIL, KERB = 43, 46, 47, 48, 50
# the streets are painted (tools/terrain.py: kerbs, lane lines and the bare boxes where they cross are
# worked out). Kita-Odori, and Minami-Odori on to the east edge, where it runs out into Route 12; the
# station avenue the whole town down to the tram street, the west and east streets from Kita-Odori down.
# No road here has a cap: each runs on under the hedge, the station's forecourt, the tram street or the seam
STREETS = (hroad(KITA, 2, 53) + hroad(MINAMI, 2, W - 1)
           + vroad(AVENUE, 11, FEET) + vroad(WEST, KITA, FEET) + vroad(EAST, KITA, FEET))
b.paint('road', STREETS, joined=[(x, y) for y in range(KITA, KITA + 3) for x in (1, 54)]
        + [(x, y) for y in range(MINAMI, MINAMI + 3) for x in (1, W)]
        + [(x, 10) for x in range(AVENUE, AVENUE + 3)]
        + [(x, FEET + 1) for sx in (WEST, AVENUE, EAST) for x in range(sx, sx + 3)])
# the tram street, edge to edge (the car comes in from off the map): the rails
# and the slush of the south kerb. Its north side is Susukino's own ground, laid
# below with the district
for x in range(W):
    b.put('Floor', x, TRAM_STREET, 'road-edge-top_0_0')
    b.put('Floor', x, RAIL, 'tram-rail-cross_0_0' if AVENUE <= x <= AVENUE + 2 else 'tram-rail-h_0_0')
    b.put('Floor', x, RAIL + 1, 'road-edge-bottom_0_0')

# ---- west of the plaza, still Station front: the red-brick government hall
#      (its door, the prefab's, is opened into Akarenga · Sapporo by
#      generate_houses.py --shops: roomgen.SHOP_DOORS, issue #518) and the glass KITA office block (its lobby is opened
#      by generate_houses.py --lobbies), feet on row 16 behind a brick forecourt;
#      then the discount store, which opens into DonTakoteSapporo_18_18 (issue #91;
#      tools/generate_discount_stores.py builds the shop floor). A shrub closes
#      each gap in the row -----------------------------------------------------
AKARENGA = (2, 11)
b.stamp('sapporo-akarenga', *AKARENGA)
b.stamp('shrub-small-snow', 9, 16)
b.stamp('sapporo-office-glass', 10, 11)
b.stamp('shrub-small-snow', 15, 16)
store_door = b.stamp('discount-store', 16, 11, seal=False)[0]
# a hedge from the platform fence down to the store's shoulder: the ground behind
# the towers (and under their roof lines) is not somewhere to wander
for y in (7, 9, 11):
    b.stamp('shrub-large-snow', 21, y)
for x in (4, 9, 13, 17):                              # ...so it is planted instead
    b.stamp('shrub-small-snow', x, 7)

# the station plaza, between the store and the avenue
b.stamp('tree-snow', 21, 14)
b.stamp('tree-snow', 26, 13)
b.stamp('vending-white', 24, 11); b.stamp('vending-red', 25, 11)
b.stamp('lantern-red', 23, 17); b.stamp('lantern-red', 29, 17)

# ---- east of the avenue, the Clock Tower block: the Clock Tower (its door, the
#      prefab's, opened into Clock Tower · Sapporo by generate_houses.py --shops:
#      roomgen.SHOP_DOORS, issue #518), the konbini and the red-brick office block
#      (a lobby, as the glass one) ------------------------------------------------
CLOCK = (37, 11)
b.stamp('sapporo-clock-tower', *CLOCK)
b.stamp('lantern-red', 36, 17); b.stamp('lantern-red', 42, 17)
b.stamp('shrub-small-snow', 34, 12); b.stamp('shrub-small-snow', 43, 12)
b.stamp('tree-snow', 34, 13)
b.stamp('tree-snow', 45, 15)                          # where the konbini stood until it moved to the arcade (stage 3)
b.stamp('sapporo-office-brick', 49, 9)
b.stamp('tree-snow', 45, 9); b.stamp('tree-snow', 40, 7)
b.stamp('shrub-small-snow', 48, 13)

# lamps along the pavements (clear of the konbini door and the crossings)
for x in (3, 8, 15, 22, 28, 34, 42, 52):                # 52: clear of the TV Tower's mast
    b.stamp('lamp-blue', x, 19)
for x in (5, 11, 50):                                   # (the arcade's roof stands on the kerb between them)
    b.stamp('lamp-blue', x, 34)

# ---- Odori Park: rows 23-30, cut into three blocks by the north-south streets
#      (issue #219, stage 2). Ploughed snowbanks close its edges - you come in by
#      the path at a block's ends or by a gap in the bank - and no two blocks are
#      alike. Everything a visitor looks at faces south, onto the path ------------
def bank(row=None, col=None, cells=(), heaps=()):
    """Snowbank: `cells` of row `row` (the east-west piece) or of column `col`
    (the north-south piece), and a shovelled heap on each of `heaps`."""
    for c in cells:
        b.stamp('snowbank-h' if col is None else 'snowbank-v', *((c, row) if col is None else (col, c)))
    for x, y in heaps:
        b.stamp('snowbank-pile', x, y)


# west block, the SCULPTURE COURT: the snow castle (the festival's big sculpture)
# with its court in front, the snow tanuki beside the way in from Kita-Odori
CASTLE, TANUKI = (4, 23), (12, 23)
b.stamp('snow-sculpture-castle', *CASTLE)             # feet on row 26, the court on rows 27-29
b.stamp('snow-sculpture-tanuki', *TANUKI)             # feet on row 25, facing the path
b.stamp('tree-snow', 2, 23)                           # trunk on row 25
b.stamp('tree-snow', 11, 28)                          # trunk on row 30
b.stamp('odori-lamp', 2, 26); b.stamp('odori-lamp', 11, 24)     # either side of the castle (feet on rows 27, 25)
b.stamp('odori-lamp', 3, 28); b.stamp('odori-lamp', 10, 28)     # the court's south corners
b.stamp('odori-bench', 4, 29); b.stamp('odori-bench', 8, 29)    # either side of the way in from Minami-Odori
bank(row=30, cells=(3, 4, 5, 8, 9, 10), heaps=[(2, 30), (13, 30)])
bank(col=13, cells=(28, 29))

# middle block, the FOUNTAIN AND THE STALLS: the frozen fountain in the middle of
# a plaza the path runs round, a festival tent either side of it (grilled corn,
# hot drinks), their counters on the path
FOUNTAIN, CORN, DRINKS = (22, 25), (17, 23), (27, 23)
b.stamp('odori-fountain', *FOUNTAIN)                  # basin on rows 26-27
b.stamp('snowfest-stall-corn', *CORN)                 # counters on row 25: you stand on the path
b.stamp('snowfest-stall-drinks', *DRINKS)
b.stamp('odori-bench', 20, 24); b.stamp('odori-bench', 25, 24)   # under the north bank, facing the fountain
b.stamp('odori-lamp', 20, 28); b.stamp('odori-lamp', 26, 28)     # the plaza's south corners
b.stamp('tree-snow', 18, 28); b.stamp('tree-snow', 27, 28)       # trunks on row 30
bank(row=23, cells=(20, 21, 25, 26))
bank(row=30, cells=(20, 21, 25, 26), heaps=[(17, 30), (29, 30)])
bank(col=17, cells=(28, 29)); bank(col=29, cells=(28, 29))

# east block, the TV TOWER LAWN: open snow towards the tower, the snow bear north
# of the path between two lamps, benches on the lawn, children's heaps of snow
BEAR = (38, 24)
b.stamp('snow-sculpture-bear', *BEAR)                 # feet on row 25
b.stamp('tree-snow', 42, 23)                          # trunk on row 25 (the arcade's Odori entrance stands in the other corner)
b.stamp('tree-snow', 33, 28)                          # trunk on row 30
b.stamp('odori-lamp', 37, 24); b.stamp('odori-lamp', 41, 24)     # either side of the bear
b.stamp('odori-lamp', 37, 28); b.stamp('odori-lamp', 40, 28)     # either side of the way in from Minami-Odori
b.stamp('odori-bench', 35, 28); b.stamp('odori-bench', 41, 28)
bank(row=23, cells=(37, 38, 39, 40, 41))
bank(row=30, cells=(35, 36, 37, 40, 41, 42), heaps=[(43, 30), (42, 29), (43, 29)])

# ---- the TV Tower, closing the east end of the park. Its upper shaft and mast
#      rise over Kita-Odori: the shaft blocks the roadway there (columns 49-50),
#      and you pass on the north pavement, behind the thin mast -----------------
TOWER = (47, 17)
b.stamp('sapporo-tv-tower', *TOWER)
b.stamp('lamp-blue', 47, 30); b.stamp('lamp-blue', 52, 30)

# ---- Tanukikoji, the covered arcade (issue #219, stage 3). North row, rows 34-37,
#      feet on row 37: shopfronts under one glass roof, solid from the roof down
#      (nobody walks behind a shopfront), an upright sign closing each end and a
#      ploughed bank between the sign and the kerb. West stretch: the souvenir
#      shop, the gate (the way in from Minami-Odori and Odori Park), the crab
#      shop. East stretch: the drugstore and the town's 7-Eleven. The three shops'
#      doors are opened by generate_houses.py --shops; the konbini's by
#      generate_konbinis.py (kept below) ---------------------------------------
SOUVENIR, CRAB, DRUG, KONBINI = (18, NORTH_ROW), (25, NORTH_ROW), (35, NORTH_ROW), (38, NORTH_ROW)
b.stamp('tanukikoji-end-sign', 17, NORTH_ROW)
b.stamp('tanukikoji-shop-souvenir', *SOUVENIR)
b.stamp('tanukikoji-gate', *GATE)
b.stamp('tanukikoji-shop-crab', *CRAB)
b.stamp('tanukikoji-end-sign', 28, NORTH_ROW)
b.stamp('tanukikoji-end-sign', 34, NORTH_ROW)
b.stamp('tanukikoji-shop-drug', *DRUG)
konbini_door = b.stamp('seven-eleven', *KONBINI, seal=False)[0]   # wired by generate_konbinis.py; kept below
b.stamp('tanukikoji-end-sign', 41, NORTH_ROW)
b.stamp('sign-7-11', 42, NORTH_ROW + 2)                 # foot on row 37, at the arcade's east end; the bank closes in behind it
bank(col=29, cells=range(NORTH_ROW, NORTH_ROW + 4)); bank(col=33, cells=range(NORTH_ROW, NORTH_ROW + 4))
bank(col=43, cells=range(NORTH_ROW, NORTH_ROW + 4)); bank(col=42, cells=(NORTH_ROW, NORTH_ROW + 1))
# South row, rows 40-42: the backs of the next street's shops under the same
# roof. The top row is roof only and overhangs the street's southern row; the
# two rows under it are solid and stand where the south fence did
for i, x in enumerate(range(17, 29, 3)):
    b.stamp('tanukikoji-south-row-' + 'ab'[i % 2], x, SOUTH_ROW)
for i, x in enumerate(range(34, 43, 3)):
    b.stamp('tanukikoji-south-row-' + 'ba'[i % 2], x, SOUTH_ROW)
for x in (29, 33, 43):                                  # the odd cell at a stretch's end, down to Susukino's back strip
    b.stamp('shrub-small-snow', x, 41); b.stamp('shrub-small-snow', x, 42)

# the two south corners beside the arcade: snow, trees, a lantern, and the
# vending machines in the south-east one. No townhouse stands anywhere
b.stamp('tree-snow', 2, 34); b.stamp('tree-snow', 12, 34)
b.stamp('lantern-red', 7, 35)
b.stamp('shrub-small-snow', 3, 39); b.stamp('shrub-small-snow', 12, 39)
b.stamp('shrub-small-snow', 5, 36); b.stamp('shrub-small-snow', 10, 36)
b.stamp('tree-snow', 52, 36); b.stamp('tree-snow', 48, 34)
b.stamp('vending-red', 49, 38); b.stamp('vending-white', 50, 38)

# ---- the stairs down to the underground arcade (tools/chikagai.py says where; its
#      doors are opened by tools/generate_chikagai.py and kept by roomgen.save_config):
#      beside the station's doors, in Odori Park on the path, tucked in by the TV
#      Tower (reached up the plaza's east side), and east of Tanukikoji ---------------
for e in chikagai.TOWNS['Sapporo']['exits'].values():
    b.stamp(chikagai.ENTRANCE, *e['street'])

# ---- Susukino (issue #219, stage 4): the neon crossing, on dark wet asphalt
#      and the streetcar's rails. Everything stands on row FEET and faces the
#      tram street; the strip behind (BACK) is closed, so nobody gets between
#      Susukino and the arcade's back wall ---------------------------------------
WET_ASPHALT = 'susukino-asphalt-autotile'      # dark wet asphalt with the neon lying in it: Susukino's alone
b.autotile(WET_ASPHALT, set(rect(2, TRAM_STREET, W - 3, TRAM_STREET))
           | set().union(*(rect(x0, BACK, x1, FEET) for x0, x1 in ARCADE)))
# east of the avenue: the neon building on the corner (its lobby is opened by
# generate_houses.py --lobbies), the karaoke bar (a shop floor: --shops), a pole
# of neon signs after each. The top of the Nikka board rises over the arcade's
# back row; everything under it is solid
NEON, KARAOKE = (33, FEET - 6), (39, FEET - 4)
b.stamp('susukino-neon-corner', *NEON)
b.stamp('susukino-karaoke', *KARAOKE)
for x in (38, 43):                                      # ...in the gap after it, on a ploughed bank
    b.stamp('susukino-neon-lanterns', x, FEET - 1)
    bank(col=x, cells=(BACK, BACK + 1)); b.solid(x, FEET - 1)
for x in list(range(NEON[0], NEON[0] + 5)) + list(range(KARAOKE[0], KARAOKE[0] + 4)):
    b.solid(x, BACK)
# west of the avenue: the ramen alley. Three counters under noren stand against
# the arcade's back wall (feet on row 44); the alley is row 45, one cell wide,
# closed from the street by a ploughed bank with lantern posts and at its ends
# by banks, and entered under the ramen gate at its east end (28,46 -> 28,45)
ALLEY = FEET - 1
RAMEN_GATE = (27, FEET - 2)
for i, x in enumerate((18, 21, 24)):
    b.stamp('susukino-ramen-stall-' + 'aba'[i], x, ALLEY - 3)
b.stamp('susukino-ramen-gate', *RAMEN_GATE)
for x in (27, 28, 29):                                  # behind the gate's board: the bank the plough left
    b.stamp('snowbank-h', x, BACK); b.solid(x, BACK + 1)
bank(col=17, cells=(BACK, BACK + 1, ALLEY)); bank(col=29, cells=(ALLEY,))
POSTS = (21, 26)                                        # lantern posts on the bank: they light the alley
for x in range(17, 27):
    if x in POSTS:
        b.stamp('ramen-alley-lanterns', x, FEET - 1)
    else:
        b.stamp('snowbank-pile' if x == 17 else 'snowbank-h', x, FEET)
# the streetcar: overhead-wire poles along the south kerb (the arm reaches over
# the rails), and the stop outside the alley - a strip of platform on the south
# side of the track, a bench and the stop sign on the kerb behind it
TRAM_STOP = 22                  # the car (five cells) stands on 20-24, clear of Khoi on the street at 25
POLES = (6, 18, 34, 48)
STOP_BENCH, STOP_SIGN = (21, KERB), (25, KERB)
b.autotile('light-concrete-autotile', rect(20, RAIL + 1, 26, RAIL + 1))
for x in POLES:
    b.stamp('tram-pole', x, KERB - 2)
b.stamp('odori-bench', *STOP_BENCH)
b.stamp('bus-stop', *STOP_SIGN)
# the two ends of the new rows, west of the west street and east of the east
# one: snow under trees, a bank along the kerb with a way through
for trees, banks, heaps, pole in (((3, 9), (2, 3, 4, 8, 9, 10), (5, 11), 12),
                                  ((48, 51), (47, 48, 52, 53), (49,), 50)):
    for x in trees:
        b.stamp('tree-snow', x, BACK)                 # trunk on row 45
    bank(row=FEET, cells=banks, heaps=[(x, FEET) for x in heaps])
    b.stamp('susukino-neon-lanterns', pole, FEET - 1)

# ---- borders: snowy hedges west / east, broken by the tram track (the rails
#      run out of town through the hedge: those cells are closed) and on the east
#      by the way onto Route 12, rows 31-33 (Minami-Odori's end); a fence
#      along the south kerb, and along row 42 beside the arcade (continuous with
#      its south row - a gap would let the player slip round behind) ------------
SEAM_GAP = (31, 33)                                    # the east hedge's shrubs that would close the way east
for y in list(range(7, 41, 2)) + [BACK, BACK + 2]:
    b.stamp('shrub-large-snow', 0, y)
    if y not in SEAM_GAP:                               # the east edge is the wood's first trees, not a hedge:
        b.stamp('tree-snow', W - 2, y - 1)              # the town runs out into Route 12's wood (trunk on row y + 1)
        for x in (W - 2, W - 1):
            b.stamp('shrub-small-snow', x, y)
for x in (W - 2, W - 1):                               # ...and the hedge closed again either side of it
    b.stamp('shrub-small-snow', x, SEAM_GAP[-1] + 1)
for x in (0, 1, W - 2, W - 1):
    b.stamp('shrub-small-snow', x, 41)
    b.stamp('shrub-small-snow', x, TRAM_STREET); b.stamp('shrub-small-snow', x, RAIL + 1)
    b.solid(x, RAIL)
for x in (0, W - 1):
    b.stamp('shrub-small-snow', x, 42); b.stamp('shrub-small-snow', x, KERB)
b.stamp('shrub-small-snow', 0, 6)                      # the west end of the line's south fence; its east end runs on
for i, x in enumerate(range(1, W - 1)):
    if x <= 13 or x >= 47:                            # the corners' fence; the arcade's south row and the streets are between
        b.fence(x, 42, i)
    if x not in POLES and x not in (STOP_BENCH[0], STOP_BENCH[0] + 1, STOP_SIGN[0]):
        b.fence(x, KERB, i)

# the ways out are the station's doors into SapporoStation and, on foot, the
# seam onto Route 12 (tools/hokkaido.py: stitched you just walk; its hidden
# transporters are for ?stitch=0). The konbini, the discount store and the
# underground arcade lead to their own interiors and back.
# NPCs are placed here by the blog pipeline (tools/blog_to_npc.py) - keep them.
prev = cfg['rooms'].get('Sapporo', {})
# The devhouse 3 base cast of the park stands at its named spots (issue #219,
# stage 2): Sam beside the corn tent ("the snow festival stalls"), Julia at the
# foot of the snow castle's steps ("the snow castle"). Two more stand in the
# arcade (stage 3): Xander inside the gate ("Tanukikoji arcade"), Khoi beside
# the crab shop's door ("the crab shop"); neither's lines say where they stand.
# Each is moved only from the cell they had before, so a later edit stays. Julia's
# line pointed at the Clock Tower she stood by: at the castle it names the castle
# (only that exact line, and only while she stands at the castle).
# Stage 4 stood two in Susukino: Dylan beside the neon corner's door ("Susukino
# crossing", from the station plaza) and Khoi on the street by the ramen gate
# ("ramen alley", from the crab shop - a stage 3 move, so his are two steps):
# two cells west of the gate's mouth, which a wanderer (two cells from home)
# therefore never stands in - the alley is one cell wide and has no other way out.
# Bailey stays at the station and Damian at the Clock Tower.
PARK_CAST = [('Sam', (21, 27), (CORN[0] + 3, CORN[1] + 3)), ('Julia', (39, 19), (CASTLE[0] + 2, CASTLE[1] + 4)),
             ('Xander', (35, 17), (GATE[0], GATE[1] + 4)), ('Khoi', (38, 8), (CRAB[0] + 2, CRAB[1] + 4)),
             ('Khoi', (CRAB[0] + 2, CRAB[1] + 4), (RAMEN_GATE[0] - 2, TRAM_STREET)),
             ('Dylan', (24, 15), (NEON[0] + 3, TRAM_STREET))]
PARK_AT = {'Julia': (CASTLE[0] + 2, CASTLE[1] + 4)}
PARK_LINES = {'Julia': ("That's the Sapporo Clock Tower behind me.", "That's the snow castle behind me. Three storeys of it.")}
for npc in prev.get('npcs', []):
    if npc.get('trip') != 'devhouse3' or npc.get('stay') != 'Sapporo':
        continue
    for who, was, now in PARK_CAST:
        if who == npc.get('name') and (npc['gridX'], npc['gridY']) == was:
            npc['gridX'], npc['gridY'] = now
    said, says = PARK_LINES.get(npc['name'], (None, None))
    if (npc['gridX'], npc['gridY']) == PARK_AT.get(npc['name']) and said in npc.get('dialogue', []):
        npc['dialogue'] = [says if line == said else line for line in npc['dialogue']]
# the konbini door keeps the transporter generate_konbinis.py wired onto it;
# with none to keep (a first build) it is sealed until that runs
konbini_entry = rg.kept_door(prev, konbini_door, 'Konbini')
if not konbini_entry:
    b.solid(*konbini_door)
b.finish()      # picket fences + solid tracks: the room is complete without a post-pass
for y in (2, 6):
    b.put('Collidables', W - 1, y, rg.PICKET_MID, replace=True)   # the line's fences run on over the seam: no end post
# (listed in the order they already are: generate_konbinis.py appends its door)
room = b.room('Sapporo', npcs=prev.get('npcs', []), transporters=rg.kept_order(prev, [
    # into the station at its entry cell (generate_stations.py: a large station's is not 11,11)
    rg.transporter(x, y, 'SapporoStation',
                   *cfg.get('stations', {}).get('SapporoStation', {}).get('entry', [11, 11]), hidden=True)
    for x, y in station_doors
] + ([konbini_entry] if konbini_entry else []) + [
    don.door_transporter('Sapporo', store_door),
] + hk.seams('Sapporo')))
# the streetcar (src/AmbientTrams.js, a shuttle, issue #550: one car, always in the
# street, solid while it stands and ridden by bumping it): it runs the rails between
# the hedges (the rails under them are closed) and stops at the platform outside the
# ramen alley. Its art is three rows tall but only its body and wheels, rows 47-48,
# stand in the street (`rows`): the roof is over the kerb's snowbanks, so at the stop
# the north side is walled and a rider gets off onto the platform.
room['tramways'] = [{'row': RAIL, 'from': 2, 'to': W - 3, 'sprite': 'sapporo-streetcar_0_0', 'shuttle': True,
                     'name': 'streetcar', 'rows': 2, 'walled': 'north', 'stops': [TRAM_STOP],
                     'speed': 160, 'dwell': 5, 'headway': 8}]
cfg['rooms']['Sapporo'] = room

rg.save_config(cfg)
print(f'Sapporo {W}x{H}; station doors at {station_doors} -> SapporoStation; '
      f'Clock Tower at {CLOCK}, TV Tower at {TOWER}, Tanukikoji gate at {GATE}, konbini at {KONBINI}; '
      f'Susukino: neon corner at {NEON}, karaoke at {KARAOKE}, ramen gate at {RAMEN_GATE}, streetcar stop at column {TRAM_STOP}')
