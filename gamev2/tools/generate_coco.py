#!/usr/bin/env python3
"""generate_coco.py — inside CoCo Ichibanya, the curry house in Osaka (issue #376).

The restaurant is one sprite on the map (`coco-ichibanya`, 3x4), stamped
sealed by tools/generate_osaka.py in the station row east of the arch. Its
door, the middle of its bottom row, opens into this room, and the mat inside
puts you back on the cell in front of the door.

As tools/generate_distillery.py does for the kiln, the building is found by
its sprite (roomgen.COCO_DOORS), wherever the town's generator stands it: the
collider on the door cell is removed and a hidden transporter is wired onto it
(replaced in place, so a re-run leaves config.json byte-identical).
generate_osaka.py knows nothing about the door: roomgen.OWNED_DOORS keeps it
through a rebuild of the town for as long as the building stands where it
stood. If the town's rebuild moves it, run this tool again (then
config_to_tiled). rooms.CocoOsaka1 is rebuilt from scratch (any NPCs it holds
are kept).

Inside (20x15; art: tools/generate_coco_art.py, the frame is the Izakaya's):
  * the back wall: a menu board, then the kitchen pass with the pots behind it;
  * the counter, the full width of the room under the pass, with a stool on
    every cell in front of it: it is only reached from a stool. Sit down and
    bump it to order (Shop.VENUES.curry: three curries, eaten there, #367's
    eat-in mechanic);
  * two tables for four, a stool north and south of each cell.
The room is `interior` (never offered to the blog pipeline) and lit: no
lanternLight, a curry house keeps its lights on.

Run from gamev2/:  python3 tools/generate_coco.py     (--help: this text, nothing run)
Then:  python3 tools/config_to_tiled.py CocoOsaka1 Osaka
       node tools/play.js lint CocoOsaka1 Osaka KansaiCity
"""
import sys

import interiors
import roomgen as rg
from interiors import Interior

rg.cli(__doc__, sys.argv[1:])           # --help: usage, nothing run
cfg = rg.load_config()

HOST = 'Osaka'
KEY = f'{rg.COCO_PREFIX}{HOST}1'
LABEL = 'CoCo Ichi'       # "CoCo Ichi · Osaka": the short form, 9 characters, counts down on a phone's HUD bar
FW, FH = 8, 7             # the floor, in cells: room cells (6..13, 3..9)
DOOR_X = 3                # the doorway: floor columns 3 and 4
TABLES = (1, 5)           # the tables' west columns, on floor row 4
STOOL = 'izakaya-stool_0_0'


def build(door, front):
    it = Interior(FW, FH)
    s = lambda piece: f'coco-in-{piece}_0_0'
    frame = lambda piece: f'izakaya-in-{piece}_0_0'

    # ---- the floor and the frame -------------------------------------------------------
    it.floor(lambda fx, fy: s('floor-a' if (fx + fy) % 2 == 0 else 'floor-b'))
    it.side_walls(frame('side-w'), frame('side-e'), 2)
    it.front_wall(frame('wall-front'), (DOOR_X, DOOR_X + 1), (frame('threshold-w'), frame('threshold-e')))

    # ---- the back wall: the menu board and the kitchen pass ----------------------------
    it.back_wall([(0, s('wall'), 1), (1, s('wall-menu'), 2), (3, s('wall-pass'), 4), (7, s('wall'), 1)], 2, view=True)

    # ---- the counter, wall to wall, with a stool on every cell in front of it ------------
    for fx in range(0, FW, 2):
        it.prop(s('counter'), fx, 0, 2)
    for fx in range(FW):
        it.prop(STOOL, fx, 1)

    # ---- two tables for four ---------------------------------------------------------------
    for tx in TABLES:
        it.prop(s('table'), tx, 4, 2)
        for fx in (tx, tx + 1):
            for fy in (3, 5):
                it.prop(STOOL, fx, fy)

    # ---- the cook, on the wall's lower row east of the kitchen pass, tending the counter (issue #540) -----
    cook = rg.make_npc('Cook', 'khoi', *it.cell(FW - 1, -1), ['Irasshaimase! How spicy? One to ten.',
                       'Ten is not a dare. It is a warning.'], staff=True, stationary=True, tends=it.cell(FW - 1, 0))

    # ---- the door: a mat two cells wide, both back out to the cell in front of the door ---------
    inside = it.doorway(DOOR_X, HOST, front)
    room = it.room(
        interiors.named(cfg, LABEL, HOST), npcs=rg.with_staff(cfg['rooms'].get(KEY, {}).get('npcs', []), [cook]),
        # whose room this is: the marker roomgen.owned_door reads, as a house's `house` is
        coco={'host': HOST, 'doors': [list(door)]},
        shopEnabled=False,           # not a konbini: the counter is the room's venue...
        shopMenu='curry')            # ...and sells the curries (Interactions, Shop.VENUES.curry)
    return room, inside[0]


doors = rg.sprite_doors(cfg, HOST, rg.COCO_DOORS)
assert len(doors) == 1, f'{HOST}: expected exactly one CoCo Ichibanya ({list(rg.COCO_DOORS)}), found {len(doors)}'
(door, front), = doors
room, arrive = build(door, front)
cfg['rooms'][KEY] = room
rg.open_door(cfg['rooms'][HOST], door, KEY, arrive)         # unsealed, wired in place: a re-run changes nothing
print(f'door   {HOST} {door} -> {KEY} {arrive}, back out on {front}')

rg.save_config(cfg)
print(f"built  {KEY} - {room['name']}: {room['worldWidth'] // 64}x{room['worldHeight'] // 64}. Now run config_to_tiled, then play.js lint, for:")
print(f'  {KEY} {HOST}')
