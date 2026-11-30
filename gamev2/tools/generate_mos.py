#!/usr/bin/env python3
"""generate_mos.py — the inside of MOS Burger in Osaka (issue #377).

The restaurant is one sprite on the map (`mos-front`, 3x4) at the east end of
Dotonbori's north bank, beside the wheel. Its glass door, in the middle of
its bottom row, opens into this room, and the mat inside puts you back on the
cell in front of the door.

The front is found by its sprite (roomgen.MOS_DOORS), wherever the town's
generator stands it: the collider on the door cell is removed and a hidden
transporter is wired onto it (roomgen.open_door: replaced in place, so a
re-run leaves config.json byte-identical). tools/generate_osaka.py knows
nothing about the door: roomgen.OWNED_DOORS keeps it through a rebuild of the
town for as long as the front stands where it stood. If the rebuild moves it,
the town generator leaves it sealed and this tool must be run again (then
config_to_tiled). rooms.MosOsaka1 is rebuilt from scratch on the shared shell,
tools/interiors.py (any NPCs it holds are kept).

Inside (20x15; art: tools/generate_mos_art.py) is a burger restaurant:
  * the counter in the north-west corner under the menu boards: the staff's
    aisle, the grill and the fryer behind it. Bump it to order
    (Shop.VENUES.mos: three burgers, eaten here, and two drinks; no stamp);
  * five tables with a red chair either side. A chair is a seat
    (src/utils/Seats.js): sit, press towards the table and the same list
    opens while you are seated - you order and eat at the table (issue #367's
    eat-in items, nothing carried);
  * a potted plant in the north-east corner.
The room is `interior` (never offered to the blog pipeline) and lit as a konbini
is, at any hour; it has no NPCs of its own.

Run from gamev2/:  python3 tools/generate_mos.py     (--help: this text, nothing run)
Then:  python3 tools/config_to_tiled.py MosOsaka1 Osaka
       node tools/play.js lint MosOsaka1 Osaka
"""
import sys

import roomgen as rg
from interiors import Interior

rg.cli(__doc__, sys.argv[1:])           # --help: usage, nothing run
cfg = rg.load_config()

HOST = 'Osaka'
KEY = f'{rg.MOS_PREFIX}{HOST}1'
NAME = 'MOS Burger'       # under 12 characters: a phone's one-row HUD bar still fits the countdown beside it
FW, FH = 12, 7            # the floor, in cells
DOOR_X = 5                # the doorway: floor columns 5 and 6
COUNTER = 4               # the counter's length, from the west wall
TABLES = ((2, 3), (2, 5), (8, 1), (8, 3), (8, 5))     # the west cell of each table
CREW_LINES = ('Welcome to MOS Burger!', 'Made to order. It takes a minute.')


def build(door, front):
    it = Interior(FW, FH, oy=3)
    s = lambda piece: f'mos-in-{piece}_0_0'

    # ---- the floor, the side walls and the front wall with its doorway ---------------------
    it.floor(lambda fx, fy: s('floor-a' if (fx + fy) % 2 == 0 else 'floor-b'))
    it.side_walls(s('side-w'), s('side-e'), 2)
    it.front_wall(s('wall-front'), (DOOR_X, DOOR_X + 1), (s('threshold-w'), s('threshold-e')))

    # ---- the back wall: the menu boards over the counter, plain tile on ------------------------
    it.back_wall([(0, s('wall-menu'), COUNTER)] + [(fx, s('wall'), 1) for fx in range(COUNTER, FW)], 2, view=True)

    # ---- the counter: flush to the west wall, so nobody gets behind it ---------------------------
    it.prop(s('counter'), 0, 0, COUNTER, 2)

    # ---- tables, a chair each side (the chairs are seats: Seats.js) -------------------------------
    for fx, fy in TABLES:
        it.prop(s('table'), fx, fy, 2)
        it.prop(s('chair-w'), fx - 1, fy)
        it.prop(s('chair-e'), fx + 2, fy)

    # ---- the plant in the north-east corner: its leaves are walked behind --------------------------
    it.stand(s('plant'), FW - 1, 0)

    # ---- the door: a mat two cells wide, both back out to the cell in front of the door ------------
    inside = it.doorway(DOOR_X, HOST, front)
    # ---- one of the staff, in the aisle behind the counter, tending it (issue #540). The aisle is part of the
    # counter's opaque picture, so they are sorted a row nearer, in front of it --------------------------------
    crew = rg.make_npc('Crew', None, *it.cell(1, 0), list(CREW_LINES), staff=True, stationary=True,
                       sprite='mos-in-crew_0_0', tends=it.cell(1, 1), depth_rows=1)
    room = it.room(
        NAME, npcs=rg.with_staff(cfg['rooms'].get(KEY, {}).get('npcs', []), [crew]),
        # whose room this is: the marker roomgen.owned_door reads, as a house's `house` is
        mos={'host': HOST, 'doors': [list(door)]},
        shopEnabled=False)           # not a konbini: the counter and the tables are their own rule (Interactions, Shop.VENUES.mos)
    return room, inside[0]


doors = rg.sprite_doors(cfg, HOST, rg.MOS_DOORS)
assert len(doors) == 1, f'{HOST}: expected exactly one MOS Burger ({list(rg.MOS_DOORS)}), found {len(doors)}'
(door, front), = doors
room, arrive = build(door, front)
cfg['rooms'][KEY] = room
rg.open_door(cfg['rooms'][HOST], door, KEY, arrive)         # unsealed, wired in place: a re-run changes nothing
print(f'door   {HOST} {door} -> {KEY} {arrive}, back out on {front}')

rg.save_config(cfg)
print(f"built  {KEY} - {NAME}: {room['worldWidth'] // 64}x{room['worldHeight'] // 64}. Now run config_to_tiled, then play.js lint, for:")
print(f'  {KEY} {HOST}')
