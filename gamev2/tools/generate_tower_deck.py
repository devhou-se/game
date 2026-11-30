#!/usr/bin/env python3
"""generate_tower_deck.py — the observation decks up Fukuoka Tower (issue #242) and
Tsutenkaku in Osaka (issue #519).

Fukuoka Tower is one sprite on the map (`fukuoka-tower`, 4x12), sealed until
now. The two leaves of the door in its foot open into this room, 123 m up, and
each cell of the lift's sill inside puts you back on the cell in front of the
leaf above it. The ride between the two is not this tool's: a door into a room
that carries the `deck` marker is a lift (RoomManager.liftFor), and the game
plays the way up and the way down (src/ViewRide.js).

As tools/generate_mall.py does for Canal City, the tower is found by its sprite
(roomgen.DECK_DOORS), wherever the town's generator stands it: the collider on
each door cell is removed and a hidden transporter is wired onto it (replaced
in place, so a re-run leaves config.json byte-identical).
tools/generate_fukuoka.py is not edited and knows nothing about the doors:
roomgen.OWNED_DOORS keeps them through a rebuild of the town for as long as
the tower stands where it stood. If the town's rebuild moves it, the town
generator leaves it sealed and this tool must be run again (then
config_to_tiled): it finds the tower and wires the doors anew.
rooms.DeckFukuoka1 is rebuilt from scratch (any NPCs it holds are kept).

Inside (20x15; art: tools/generate_tower_deck_art.py) is one long room:
  * the back wall, five rows tall, is glass from the floor up: six panes of
    one view north over Hakata Bay, the view the lift came up through (bump a
    pane for a line about it). It is inside the room's boundary (view=True),
    so a phone's camera shows all of it;
  * three coin-operated binoculars and the lovers' fence of padlocks along
    the glass, a brass map of the bay on a plinth, the sign by the lift (bump
    any of them), and two benches;
  * pendant lamps over the middle of the floor;
  * the lift in the front wall: its sill is the doorway, two cells wide.
The room is `interior` (never offered to the blog pipeline) and `daylight`:
its light is the sky's, so it is graded by the hour as the street is and its
lamps and the lights of the town below come on at night (DayNight.gradeFor).

TSUTENKAKU (issue #519) is the second row of TOWERS. Its lift is not on the
street: it is `tsutenkaku-in-lift` (roomgen.DECK_DOORS), on the back wall of
the tower's lift lobby, the shop room `generate_houses.py --shops Osaka`
builds behind the archway (ShopOsaka_24_40). That builder stamps the lift
sealed; this tool finds it by sprite as it finds Fukuoka Tower, opens its two
cells into rooms.DeckOsaka1 ("Golden Deck", named for the town the lobby is
in), and roomgen keeps them open through a rebuild of the lobby. Run this
tool after generate_houses.py, always: a lobby rebuilt under a new key leaves
the deck's way down pointing at the old one until this runs (play.js check
reports it). With no lift standing anywhere no deck is built, and a deck
whose lift is gone is removed. Inside (20x15; art:
tools/generate_tsutenkaku_deck_art.py) is the Fukuoka deck's kit on a 9x5
floor: three panes of the view north over Osaka, Billiken on his plinth in
the middle (bump him), two benches, two lamps, the sign and the lift. Its
marker names its ride, `deck.ride` (ViewRide.liftRide): the lift up shows
Osaka and counts to 87 m.

Run from gamev2/:  python3 tools/generate_tower_deck.py     (--help: this text, nothing run)
Then:  python3 tools/config_to_tiled.py DeckFukuoka1 Fukuoka DeckOsaka1 ShopOsaka_24_40
       node tools/play.js lint DeckFukuoka1 Fukuoka DeckOsaka1 ShopOsaka_24_40
"""
import sys

import roomgen as rg
from interiors import Interior

rg.cli(__doc__, sys.argv[1:])           # --help: usage, nothing run
cfg = rg.load_config()

HOST = 'Fukuoka'
KEY = f'{rg.DECK_PREFIX}{HOST}1'
NAME = 'Tower Deck'       # under 12 characters: a phone's one-row HUD bar still fits the countdown beside it
FW, FH = 18, 6            # the floor, in cells
OX, OY = 1, 6             # room cell of floor cell (0, 0): a 5-row back wall under one row of dark
WALL = 5                  # the back wall's rows: glass, floor to ceiling
PANES = 6                 # of the back wall, each three cells wide
DOOR_X = 8                # the lift: floor columns 8 and 9
BINOCULARS = (2, 6, 11)   # each viewer's column, against the glass
LOCKS = 15                # the padlock fence's west column; two cells wide, against the glass
COMPASS = (1, 3)          # the brass map's plinth; two cells wide
BENCHES = ((5, 3), (11, 3))                                        # two cells wide each, facing the glass
SIGN = DOOR_X + 2         # the sign's column, beside the lift
LAMPS = ((3, 3), (7, 3), (10, 3), (14, 3))                         # the cell under each pendant lamp


def build_fukuoka(host, key, name, doors):
    it = Interior(FW, FH, OX, OY)
    s = lambda piece: f'deck-in-{piece}_0_0'

    # ---- the floor and the side walls ---------------------------------------------------
    it.floor(lambda fx, fy: s('floor-a' if (fx + fy) % 2 == 0 else 'floor-b'))
    it.side_walls(s('side-w'), s('side-e'), WALL)

    # ---- the front wall and the lift in it ------------------------------------------------
    it.front_wall(s('wall-front'), (DOOR_X, DOOR_X + 1), (s('lift-w'), s('lift-e')))
    it.put('Non-Collidables', DOOR_X, FH - 3, s('doorlight'))
    it.stand(s('lift-sign'), SIGN, FH - 1)

    # ---- the back wall: six panes of one view, inside the boundary so a phone shows all of it ----
    it.back_wall([(n * 3, s(f'window-{n + 1}'), 3) for n in range(PANES)], WALL, view=True)

    # ---- along the glass: the viewers and the padlocks; on the floor: the map, the benches ------
    for fx in BINOCULARS:
        it.stand(s('binoculars'), fx, 0)
    it.stand(s('locks'), LOCKS, 0, w=2)
    it.prop(s('compass'), *COMPASS, 2, 1)
    for fx, fy in BENCHES:
        it.prop(s('bench'), fx, fy, 2, 1)
    for fx, fy in LAMPS:
        it.put('Tops', fx, fy - 2, s('downlight'))

    # ---- the lift: each cell of its sill leads down to the cell in front of the leaf above it ----
    inside = it.doorway(DOOR_X, host, [front for _, front in doors])
    room = it.room(
        name, npcs=cfg['rooms'].get(key, {}).get('npcs', []),
        # whose room this is: the marker roomgen.owned_door reads, as a house's `house` is - and
        # what makes the door into it a lift (RoomManager.liftFor)
        deck={'host': host, 'doors': [list(door) for door, _ in doors]},
        # its light is the sky's: graded by the hour as the street is (DayNight.gradeFor).
        # Nothing is sold here: what stands on the floor is flavour (Interactions)
        daylight=True, shopEnabled=False)
    return room, inside


# Tsutenkaku's Golden Deck (issue #519): the Fukuoka deck's kit on a floor TW x TH, under three panes of the view
# north over Osaka (art: tools/generate_tsutenkaku_deck_art.py). Billiken stands in the middle of the floor
TW, TH = 9, 5
T_OY = 6                  # room row of floor row 0 (the floor centred across the room: column 0 is room 5)
T_PANES = 3               # of the back wall, each three cells wide
T_DOOR_X = 3              # the lift: floor columns 3 and 4
BILLIKEN = (4, 1)         # his plinth: the middle column
T_BENCHES = ((1, 3), (6, 3))
T_SIGN = (5, 4)           # beside the lift
T_LAMPS = ((1, 2), (7, 2))


def build_tsutenkaku(host, key, name, doors):
    it = Interior(TW, TH, oy=T_OY)
    d = lambda piece: f'deck-in-{piece}_0_0'
    t = lambda piece: f'tsutenkaku-in-{piece}_0_0'
    it.floor(lambda fx, fy: d('floor-a' if (fx + fy) % 2 == 0 else 'floor-b'))
    it.side_walls(d('side-w'), d('side-e'), WALL)
    it.front_wall(d('wall-front'), (T_DOOR_X, T_DOOR_X + 1), (d('lift-w'), d('lift-e')))
    it.put('Non-Collidables', T_DOOR_X, TH - 3, d('doorlight'))
    it.stand(t('sign'), *T_SIGN)
    it.back_wall([(n * 3, t(f'window-{n + 1}'), 3) for n in range(T_PANES)], WALL, view=True)
    it.stand(t('billiken'), *BILLIKEN)
    for fx, fy in T_BENCHES:
        it.prop(d('bench'), fx, fy, 2, 1)
    for fx, fy in T_LAMPS:
        it.put('Tops', fx, fy - 2, d('downlight'))
    inside = it.doorway(T_DOOR_X, host, [front for _, front in doors])
    room = it.room(
        name, npcs=cfg['rooms'].get(key, {}).get('npcs', []),
        # `ride`: which of ViewRide.RIDES the lift up to it plays (Fukuoka's deck has none: RIDES.lift)
        deck={'host': host, 'doors': [list(door) for door, _ in doors], 'ride': 'tsutenkaku'},
        daylight=True, shopEnabled=False)
    return room, inside


# the sprite that carries a lift's doors (roomgen.DECK_DOORS) -> the deck's name, what builds it
TOWERS = {'fukuoka-tower_0_0': ('Tower Deck', build_fukuoka),
          'tsutenkaku-in-lift_0_0': ('Golden Deck', build_tsutenkaku)}
assert set(TOWERS) == set(rg.DECK_DOORS), 'a lift in roomgen.DECK_DOORS with no deck here, or a deck with no lift'

built = set()
for sprite, (name, build) in TOWERS.items():
    hosts = [k for k, r in cfg['rooms'].items() if rg.find_sprites(r, sprite, rg.DOOR_LAYERS)]
    if sprite == 'fukuoka-tower_0_0':
        assert hosts == [HOST], f'expected exactly one Fukuoka Tower, in {HOST}; found it in {hosts}'
    if not hosts:
        print(f'no {sprite} stands anywhere: no deck built for it')
        continue
    assert len(hosts) == 1, f'{sprite} stands in {hosts}: one deck per lift'
    host = hosts[0]
    shop = cfg['rooms'][host].get('shop')
    town = shop['host'] if shop else host                # Tsutenkaku's lift stands in a shop room, its lobby
    key = f'{rg.DECK_PREFIX}{town}1'
    doors = rg.sprite_doors(cfg, host, {sprite: rg.DECK_DOORS[sprite]})
    assert len(doors) == 2 and doors[1][0][0] == doors[0][0][0] + 1, f'{host}: expected the two leaves of one {sprite}, found {doors}'
    room, arrive = build(host, key, name, doors)
    cfg['rooms'][key] = room
    built.add(key)
    for (door, front), cell in zip(doors, arrive):
        rg.open_door(cfg['rooms'][host], door, key, cell)   # unsealed, wired in place: a re-run changes nothing
        print(f'door   {host} {door} -> {key} {cell}, back out on {front}')
    print(f"built  {key} - {name}: {room['worldWidth'] // 64}x{room['worldHeight'] // 64}. Now run config_to_tiled, then play.js lint, for:")
    print(f'  {key} {host}')

for key in [k for k, r in cfg['rooms'].items() if r.get('deck') and k not in built]:
    del cfg['rooms'][key]                                # its lift is gone: save_config deletes its map
    print(f'removed  {key}')
rg.save_config(cfg)
